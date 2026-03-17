"""
Transaction data models for Phase 2: Data Ingestion & Normalization

This module defines the standardized Transaction dataclass that serves as
the universal data structure for all parsed, normalized, and validated transactions.
Every parser output, every normalizer input/output, and every database insert
goes through this model to ensure data consistency.

Pillar 1 (Strong Data Normalization) depends on this structure being bulletproof.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Dict, Any
from enum import Enum


class TransactionStatus(str, Enum):
    """Status of a transaction in the import pipeline."""
    PENDING = "pending"  # Parsed but not yet validated
    VALID = "valid"  # Passed validation, ready for import
    DUPLICATE = "duplicate"  # Matches existing transaction
    WARNING = "warning"  # Valid but has warnings (e.g., unusual amount)
    ERROR = "error"  # Failed validation, cannot import


class TransactionDirection(str, Enum):
    """Direction of money flow."""
    DEBIT = "debit"  # Money going out (expense)
    CREDIT = "credit"  # Money coming in (income)


@dataclass
class Transaction:
    """
    Standardized transaction representation.
    
    This is THE data structure for Phase 2-3. Every statement parser outputs this.
    Every normalizer cleans into this. Every validator checks this. Every database
    insert reads from this.
    
    Attributes:
        account_id (str): Foreign key to accounts table. Example: "chase_checking_001"
        date (date): Transaction date after normalization. Example: date(2024, 3, 15)
        amount (float): Transaction amount in dollars (or local currency).
                       ALWAYS positive. Use direction for ±. Example: 42.99
        description (str): Original description from statement. Used for merchant extraction.
                          Example: "STARBUCKS COFFEE #1234 SANTA MONICA CA"
        merchant (str): Extracted, cleaned merchant name. Example: "Starbucks"
        location (Optional[str]): Location if present. Example: "SANTA MONICA, CA"
        category (Optional[str]): AI-assigned category. None until Phase 3. Example: "Coffee Shops"
        direction (TransactionDirection): DEBIT (expense) or CREDIT (income).
        source_file (str): Original filename for audit trail. Example: "chase_statement_jan2024.pdf"
        import_timestamp (datetime): When this transaction was imported.
        status (TransactionStatus): Pipeline status (PENDING, VALID, DUPLICATE, WARNING, ERROR).
        raw_row (Dict[str, Any]): Original parsed row from PDF/Excel (for debugging/re-parsing).
        validation_errors (list): List of validation issues if status != VALID.
        duplicate_matches (list): List of potential duplicates if status == DUPLICATE.
        confidence_score (float): AI confidence when category assigned (0.0-1.0). Phase 3.
        notes (str): Internal notes (e.g., "User corrected merchant").
    
    Example:
        >>> txn = Transaction(
        ...     account_id="chase_001",
        ...     date=date(2024, 1, 15),
        ...     amount=42.99,
        ...     description="STARBUCKS #1234",
        ...     merchant="Starbucks",
        ...     direction=TransactionDirection.DEBIT,
        ...     source_file="statements/chase_jan2024.pdf"
        ... )
        >>> print(txn)
        # Output: Transaction(account_id='chase_001', date=2024-01-15, ...)
    """
    
    # Required fields (must be provided)
    account_id: str
    date: date
    amount: float
    description: str
    merchant: str
    direction: TransactionDirection
    source_file: str
    
    # Optional fields (defaults provided)
    location: Optional[str] = None
    category: Optional[str] = None
    import_timestamp: datetime = field(default_factory=datetime.now)
    status: TransactionStatus = TransactionStatus.PENDING
    raw_row: Dict[str, Any] = field(default_factory=dict)
    validation_errors: list = field(default_factory=list)
    duplicate_matches: list = field(default_factory=list)
    confidence_score: float = 0.0
    notes: str = ""
    
    def __post_init__(self):
        """Post-initialization validation."""
        # Ensure amount is always positive
        if self.amount < 0:
            raise ValueError(f"Amount must be positive. Got: {self.amount}")
        
        # Ensure date is a date object
        if not isinstance(self.date, date):
            raise TypeError(f"date must be datetime.date object. Got: {type(self.date)}")
        
        # Ensure confidence_score is in valid range
        if not 0.0 <= self.confidence_score <= 1.0:
            raise ValueError(f"confidence_score must be 0.0-1.0. Got: {self.confidence_score}")
    
    def mark_valid(self) -> None:
        """Mark transaction as valid and ready for import."""
        self.status = TransactionStatus.VALID
        self.validation_errors = []
    
    def mark_error(self, error_message: str) -> None:
        """Mark transaction as invalid with error message."""
        self.status = TransactionStatus.ERROR
        if error_message not in self.validation_errors:
            self.validation_errors.append(error_message)
    
    def mark_warning(self, warning_message: str) -> None:
        """Mark transaction with warning but still valid."""
        if self.status != TransactionStatus.ERROR:
            self.status = TransactionStatus.WARNING
        if warning_message not in self.validation_errors:
            self.validation_errors.append(warning_message)
    
    def mark_duplicate(self, duplicate_id: str, confidence: float = 0.95) -> None:
        """Mark transaction as potential duplicate."""
        self.status = TransactionStatus.DUPLICATE
        self.duplicate_matches.append({
            "duplicate_transaction_id": duplicate_id,
            "confidence": confidence
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database insertion."""
        return {
            "account_id": self.account_id,
            "date": self.date,
            "amount": self.amount,
            "description": self.description,
            "merchant": self.merchant,
            "location": self.location,
            "category": self.category,
            "direction": self.direction.value,
            "source_file": self.source_file,
            "import_timestamp": self.import_timestamp,
            "confidence_score": self.confidence_score,
            "notes": self.notes,
        }
    
    def __repr__(self) -> str:
        """Human-readable representation."""
        return (
            f"Transaction(date={self.date}, {self.direction.value.upper()} "
            f"${self.amount:.2f}, merchant={self.merchant}, status={self.status.value})"
        )


@dataclass
class ImportReport:
    """
    Summary report for a statement import operation.
    
    Used to communicate results back to the UI after importing a file.
    """
    
    source_file: str
    total_rows_parsed: int = 0
    total_transactions_valid: int = 0
    total_transactions_warnings: int = 0
    total_transactions_duplicates: int = 0
    total_transactions_errors: int = 0
    date_range_start: Optional[date] = None
    date_range_end: Optional[date] = None
    total_amount: float = 0.0
    parsing_errors: list = field(default_factory=list)
    normalization_errors: list = field(default_factory=list)
    
    @property
    def success_count(self) -> int:
        """Count of successfully importable transactions."""
        return self.total_transactions_valid
    
    @property
    def problem_count(self) -> int:
        """Count of transactions with issues."""
        return (
            self.total_transactions_warnings +
            self.total_transactions_duplicates +
            self.total_transactions_errors
        )
    
    @property
    def success_rate(self) -> float:
        """Percentage of rows that passed validation."""
        if self.total_rows_parsed == 0:
            return 0.0
        return (self.total_transactions_valid / self.total_rows_parsed) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/UI display."""
        return {
            "source_file": self.source_file,
            "total_rows": self.total_rows_parsed,
            "valid": self.total_transactions_valid,
            "warnings": self.total_transactions_warnings,
            "duplicates": self.total_transactions_duplicates,
            "errors": self.total_transactions_errors,
            "date_range": f"{self.date_range_start} to {self.date_range_end}",
            "total_amount": f"${self.total_amount:.2f}",
            "success_rate": f"{self.success_rate:.1f}%",
        }
    
    def __repr__(self) -> str:
        """Human-readable representation."""
        return (
            f"ImportReport(valid={self.total_transactions_valid}, "
            f"warnings={self.total_transactions_warnings}, "
            f"duplicates={self.total_transactions_duplicates}, "
            f"errors={self.total_transactions_errors})"
        )


@dataclass
class DuplicateMatch:
    """
    Potential duplicate transaction match.
    
    Used when the validator finds a transaction that might already exist in the database.
    Includes confidence score and reasoning for user review.
    """
    
    existing_transaction_id: int  # Database ID of existing transaction
    new_transaction: Transaction
    existing_transaction: Transaction
    match_score: float  # 0.0-1.0 confidence that these are the same transaction
    matching_criteria: list = field(default_factory=list)  # ["date_match", "amount_match", "merchant_match"]
    
    def __repr__(self) -> str:
        """Human-readable representation."""
        return (
            f"DuplicateMatch(score={self.match_score:.2f}, "
            f"criteria={', '.join(self.matching_criteria)})"
        )
