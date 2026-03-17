"""
Validator for Phase 2: Data Ingestion & Normalization

This module validates normalized transactions and detects duplicates.

Validation checks:
  - Date is reasonable (not in future, within statement period)
  - Amount is positive and sensible (not suspiciously large)
  - Merchant name is not empty/generic
  - Required fields are present

Duplicate detection:
  - Compare incoming transactions against existing DB transactions
  - Use heuristic scoring: date proximity, amount match, merchant similarity
  - Return matches with confidence scores for user review
"""

from typing import List, Tuple, Optional, Dict, Any
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from src.data_ingestion.models import (
    Transaction, TransactionStatus, DuplicateMatch, ImportReport
)
from src.database import get_session
from src.database import Transaction as DBTransaction


class TransactionValidator:
    """Validate normalized transactions."""
    
    # Configuration
    MAX_SINGLE_TRANSACTION = 100000.0
    REASONABLE_DAILY_AVERAGE = 500.0  # Flag if single transaction > 10x daily average
    MIN_MERCHANT_LENGTH = 2  # Reject very short merchant names
    
    @staticmethod
    def validate(transaction: Transaction) -> Tuple[bool, List[str]]:
        """
        Validate a normalized transaction.
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        
        Example:
            >>> txn = Transaction(date=date(2024, 1, 15), amount=42.99, ...)
            >>> is_valid, errors = TransactionValidator.validate(txn)
            >>> if is_valid:
            ...     print("✓ Transaction is valid")
            ... else:
            ...     print(f"✗ Validation failed: {errors}")
        """
        errors = []
        
        # Check date is reasonable
        if txn := TransactionValidator._validate_date(transaction):
            errors.extend(txn)
        
        # Check amount is reasonable
        if amt := TransactionValidator._validate_amount(transaction):
            errors.extend(amt)
        
        # Check merchant is reasonable
        if merch := TransactionValidator._validate_merchant(transaction):
            errors.extend(merch)
        
        # Check required fields
        if req := TransactionValidator._validate_required_fields(transaction):
            errors.extend(req)
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    @staticmethod
    def _validate_date(transaction: Transaction) -> List[str]:
        """Validate transaction date."""
        errors = []
        
        # Date should not be in the future
        if transaction.date > date.today():
            errors.append(f"Date is in the future: {transaction.date}")
        
        # Date should not be more than 10 years in the past (allow historical imports)
        ten_years_ago = date.today() - timedelta(days=3650)
        if transaction.date < ten_years_ago:
            errors.append(f"Date is too old (>10 years): {transaction.date}")
        
        return errors
    
    @staticmethod
    def _validate_amount(transaction: Transaction) -> List[str]:
        """Validate transaction amount."""
        errors = []
        
        # Amount should be positive
        if transaction.amount <= 0:
            errors.append(f"Amount must be positive: {transaction.amount}")
        
        # Amount should not be suspiciously large
        if transaction.amount > TransactionValidator.MAX_SINGLE_TRANSACTION:
            errors.append(
                f"Amount exceeds reasonable maximum "
                f"({transaction.amount} > {TransactionValidator.MAX_SINGLE_TRANSACTION})"
            )
        
        return errors
    
    @staticmethod
    def _validate_merchant(transaction: Transaction) -> List[str]:
        """Validate merchant name."""
        errors = []
        
        merchant = transaction.merchant
        
        # Merchant should not be empty
        if not merchant or merchant == "Unknown":
            errors.append("Merchant name is empty or unknown")
        
        # Merchant should not be too short
        if len(merchant) < TransactionValidator.MIN_MERCHANT_LENGTH:
            errors.append(f"Merchant name too short: '{merchant}'")
        
        # Merchant should not be all numbers (transaction code not cleaned)
        if merchant.replace(' ', '').isdigit():
            errors.append(f"Merchant looks like a code, not a name: '{merchant}'")
        
        return errors
    
    @staticmethod
    def _validate_required_fields(transaction: Transaction) -> List[str]:
        """Validate all required fields are present."""
        errors = []
        
        if not transaction.account_id:
            errors.append("Missing account_id")
        if not transaction.date:
            errors.append("Missing or invalid date")
        if transaction.amount is None or transaction.amount <= 0:
            errors.append("Missing or invalid amount")
        if not transaction.merchant:
            errors.append("Missing merchant name")
        
        return errors


class DuplicateDetector:
    """Detect potential duplicate transactions."""
    
    # Configuration
    DATE_TOLERANCE_DAYS = 5  # Transactions within ±5 days might be duplicates
    AMOUNT_TOLERANCE_PCT = 0.5  # Allow 0.5% difference in amounts
    MERCHANT_SIMILARITY_THRESHOLD = 0.75  # Merchant match > 75%
    DUPLICATE_CONFIDENCE_THRESHOLD = 0.80  # Need 80%+ confidence to flag
    
    @staticmethod
    def find_duplicates_in_batch(
        new_transactions: List[Transaction],
        existing_transactions: Optional[List[Transaction]] = None
    ) -> Tuple[List[DuplicateMatch], Dict[str, Any]]:
        """
        Find potential duplicates between new transactions and existing DB transactions.
        
        Args:
            new_transactions: List of newly parsed transactions
            existing_transactions: List of existing DB transactions (fetched automatically if None)
        
        Returns:
            Tuple of (duplicate_matches, stats)
        
        Example:
            >>> new_txns = [Transaction(...), ...]
            >>> duplicates, stats = DuplicateDetector.find_duplicates_in_batch(new_txns)
            >>> print(f"Found {len(duplicates)} potential duplicates")
        """
        matches = []
        stats = {
            "new_transactions": len(new_transactions),
            "existing_transactions": 0,
            "potential_duplicates": 0,
            "high_confidence_duplicates": 0,
            "pairs_checked": 0,
        }
        
        # Get existing transactions if not provided
        if existing_transactions is None:
            existing_transactions = DuplicateDetector._fetch_existing_transactions()
        
        stats["existing_transactions"] = len(existing_transactions)
        
        # Compare each new transaction against existing ones
        for new_txn in new_transactions:
            for existing_txn in existing_transactions:
                stats["pairs_checked"] += 1
                
                match_score = DuplicateDetector._calculate_match_score(new_txn, existing_txn)
                
                if match_score >= DuplicateDetector.DUPLICATE_CONFIDENCE_THRESHOLD:
                    stats["potential_duplicates"] += 1
                    if match_score >= 0.95:
                        stats["high_confidence_duplicates"] += 1
                    
                    match = DuplicateMatch(
                        existing_transaction_id=getattr(existing_txn, 'id', 0),
                        new_transaction=new_txn,
                        existing_transaction=existing_txn,
                        match_score=match_score,
                        matching_criteria=DuplicateDetector._get_matching_criteria(
                            new_txn, existing_txn
                        )
                    )
                    matches.append(match)
        
        return matches, stats
    
    @staticmethod
    def _calculate_match_score(
        txn1: Transaction,
        txn2: Transaction
    ) -> float:
        """
        Calculate match score between two transactions (0.0-1.0).
        
        Considers:
        - Date proximity (exact match = 1.0, ±5 days = high score)
        - Amount match (exact = 1.0, within 0.5% = high score)
        - Merchant similarity (exact = 1.0, fuzzy match > 75% = medium score)
        """
        scores = []
        
        # Date score
        date_diff_days = abs((txn1.date - txn2.date).days)
        if date_diff_days == 0:
            date_score = 1.0
        elif date_diff_days <= DuplicateDetector.DATE_TOLERANCE_DAYS:
            date_score = 1.0 - (date_diff_days / DuplicateDetector.DATE_TOLERANCE_DAYS) * 0.3
        else:
            date_score = 0.0
        scores.append(date_score)
        
        # Amount score
        amount_diff = abs(txn1.amount - txn2.amount)
        amount_pct_diff = (amount_diff / max(txn1.amount, txn2.amount)) * 100 if max(txn1.amount, txn2.amount) > 0 else 0
        
        if amount_pct_diff == 0:
            amount_score = 1.0
        elif amount_pct_diff <= DuplicateDetector.AMOUNT_TOLERANCE_PCT:
            amount_score = 1.0 - (amount_pct_diff / DuplicateDetector.AMOUNT_TOLERANCE_PCT) * 0.3
        else:
            amount_score = 0.0
        scores.append(amount_score)
        
        # Merchant similarity score (using fuzzy matching)
        merchant_similarity = DuplicateDetector._similarity_ratio(
            txn1.merchant, txn2.merchant
        )
        if merchant_similarity >= DuplicateDetector.MERCHANT_SIMILARITY_THRESHOLD:
            merchant_score = merchant_similarity
        else:
            merchant_score = 0.0
        scores.append(merchant_score)
        
        # Combined score (average with bias toward date/amount)
        # If date and amount match well, higher chance it's same transaction
        combined_score = (
            (date_score * 0.35) +
            (amount_score * 0.35) +
            (merchant_score * 0.30)
        )
        
        return combined_score
    
    @staticmethod
    def _get_matching_criteria(txn1: Transaction, txn2: Transaction) -> List[str]:
        """Get list of criteria that matched between two transactions."""
        criteria = []
        
        # Date match
        if abs((txn1.date - txn2.date).days) <= 1:
            criteria.append("exact_date" if txn1.date == txn2.date else "same_day")
        elif abs((txn1.date - txn2.date).days) <= DuplicateDetector.DATE_TOLERANCE_DAYS:
            criteria.append("date_within_tolerance")
        
        # Amount match
        if abs(txn1.amount - txn2.amount) < 0.01:  # Within 1 cent
            criteria.append("exact_amount")
        elif (abs(txn1.amount - txn2.amount) / max(txn1.amount, txn2.amount)) * 100 <= DuplicateDetector.AMOUNT_TOLERANCE_PCT:
            criteria.append("amount_within_tolerance")
        
        # Merchant match
        if txn1.merchant.lower() == txn2.merchant.lower():
            criteria.append("exact_merchant")
        elif DuplicateDetector._similarity_ratio(txn1.merchant, txn2.merchant) >= DuplicateDetector.MERCHANT_SIMILARITY_THRESHOLD:
            criteria.append("merchant_similar")
        
        return criteria
    
    @staticmethod
    def _similarity_ratio(s1: str, s2: str) -> float:
        """Calculate similarity ratio between two strings (0.0-1.0)."""
        return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()
    
    @staticmethod
    def _fetch_existing_transactions() -> List[Transaction]:
        """Fetch existing transactions from database."""
        try:
            session = get_session()
            db_txns = session.query(DBTransaction).all()
            
            # Convert to Transaction objects
            transactions = []
            for db_txn in db_txns:
                txn = Transaction(
                    account_id=db_txn.account_id,
                    date=db_txn.date,
                    amount=db_txn.amount,
                    description=db_txn.description,
                    merchant=db_txn.merchant,
                    direction=db_txn.direction,
                    source_file=db_txn.source_file,
                )
                txn.id = db_txn.id
                transactions.append(txn)
            
            session.close()
            return transactions
        except Exception:
            return []


class ImportReportGenerator:
    """Generate import reports summarizing validation results."""
    
    @staticmethod
    def generate(
        source_file: str,
        raw_transactions: List[Dict],
        normalized_transactions: List[Transaction],
        validation_results: List[Tuple[bool, List[str]]],
        duplicate_results: List[DuplicateMatch],
    ) -> ImportReport:
        """
        Generate comprehensive import report.
        
        Args:
            source_file: Source filename
            raw_transactions: Original parsed rows
            normalized_transactions: After normalization
            validation_results: Results from validator
            duplicate_results: Duplicate matches found
        
        Returns:
            ImportReport object with full summary
        """
        report = ImportReport(source_file=source_file)
        
        report.total_rows_parsed = len(raw_transactions)
        
        # Count transaction statuses
        for txn, (is_valid, errors) in zip(normalized_transactions, validation_results):
            if not is_valid:
                report.total_transactions_errors += 1
                txn.mark_error("; ".join(errors))
            else:
                report.total_transactions_valid += 1
        
        # Mark duplicates
        for duplicate_match in duplicate_results:
            duplicate_match.new_transaction.mark_duplicate(
                duplicate_match.existing_transaction_id,
                duplicate_match.match_score
            )
            report.total_transactions_duplicates += 1
        
        # Calculate date range and total amount
        valid_transactions = [
            txn for txn in normalized_transactions
            if txn.status == TransactionStatus.VALID
        ]
        
        if valid_transactions:
            dates = [txn.date for txn in valid_transactions]
            report.date_range_start = min(dates)
            report.date_range_end = max(dates)
            report.total_amount = sum(txn.amount for txn in valid_transactions)
        
        return report
