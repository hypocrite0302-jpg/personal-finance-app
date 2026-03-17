"""
Batch Processing Pipeline for Phase 2: Data Ingestion & Normalization

This is the orchestrator that ties everything together:
  1. Detects file type (PDF vs Excel/CSV)
  2. Calls appropriate parser
  3. Normalizes all raw rows
  4. Validates all transactions
  5. Detects duplicates
  6. Generates comprehensive import report
  7. Returns clean transactions ready for database import

This is the PUBLIC API for Phase 2 - import this module to use Phase 2 functionality.

Usage:
  >>> from src.data_ingestion.pipeline import process_statement_file
  >>> txns, report = process_statement_file("statements/chase.pdf", "chase_001")
  >>> print(f"✓ Successfully parsed {report.total_transactions_valid} transactions")
"""

from pathlib import Path
from typing import List, Tuple, Optional
from datetime import date

from src.data_ingestion.models import Transaction, ImportReport, TransactionStatus
from src.data_ingestion.pdf_parser import parse_pdf_statement
from src.data_ingestion.excel_parser import parse_excel_statement
from src.data_ingestion.normalizer import normalize_transaction_batch
from src.data_ingestion.validator import (
    TransactionValidator, DuplicateDetector, ImportReportGenerator
)


class StatementProcessor:
    """
    Main processor that orchestrates the entire import pipeline.
    
    Pipeline stages:
    1. PARSE: Detect file type → call PDF or Excel parser
    2. NORMALIZE: Convert raw rows to Transaction objects
    3. VALIDATE: Check each transaction for errors
    4. DEDUPLICATE: Find potential duplicates against DB
    5. REPORT: Generate summary for user
    """
    
    @staticmethod
    def process_statement_file(
        file_path: str,
        account_id: str,
        account_region: Optional[str] = None,
        skip_duplicate_check: bool = False
    ) -> Tuple[List[Transaction], ImportReport]:
        """
        Process a statement file through the entire pipeline.
        
        Args:
            file_path: Path to PDF, Excel, or CSV statement file
            account_id: Which account this belongs to (e.g., "chase_001")
            account_region: Region hint for date/amount parsing ("US" or "EU")
            skip_duplicate_check: If True, don't query DB for duplicates (faster for large imports)
        
        Returns:
            Tuple of (clean_transactions, import_report)
        
        Example:
            >>> transactions, report = StatementProcessor.process_statement_file(
            ...     "statements/chase_jan2024.pdf",
            ...     "chase_001",
            ...     account_region="US"
            ... )
            >>> if report.success_rate >= 95:
            ...     print(f"✓ Import successful: {report.total_transactions_valid} transactions")
            ... else:
            ...     print(f"⚠ Issues found: {report.problem_count} transactions with problems")
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Statement file not found: {file_path}")
        
        # Stage 1: PARSE
        print(f"📖 PARSING: {file_path.name}...")
        raw_transactions, parse_metadata = StatementProcessor._parse_file(file_path)
        print(f"   ✓ Extracted {len(raw_transactions)} raw transaction rows")
        
        # Stage 2: NORMALIZE
        print(f"🔄 NORMALIZING: Converting raw rows to Transaction objects...")
        normalized_transactions, normalization_stats = normalize_transaction_batch(
            raw_transactions,
            account_id,
            str(file_path),
            account_region
        )
        print(f"   ✓ Successfully normalized {normalization_stats['successfully_normalized']} transactions")
        if normalization_stats["normalization_errors"] > 0:
            print(f"   ⚠ {normalization_stats['normalization_errors']} rows failed normalization")
        
        # Stage 3: VALIDATE
        print(f"✓ VALIDATING: Checking for errors...")
        validation_results = [
            TransactionValidator.validate(txn)
            for txn in normalized_transactions
        ]
        valid_count = sum(1 for is_valid, _ in validation_results if is_valid)
        print(f"   ✓ {valid_count} transactions passed validation")
        if valid_count < len(normalized_transactions):
            print(f"   ⚠ {len(normalized_transactions) - valid_count} transactions have issues")
        
        # Stage 4: DEDUPLICATE
        print(f"🔍 DEDUPLICATING: Checking against existing transactions...")
        if skip_duplicate_check:
            duplicate_results = []
            print(f"   ⊘ Duplicate check skipped")
        else:
            duplicate_results, duplicate_stats = DuplicateDetector.find_duplicates_in_batch(
                normalized_transactions
            )
            print(f"   ✓ Checked {duplicate_stats['pairs_checked']} transaction pairs")
            if duplicate_stats['potential_duplicates'] > 0:
                print(f"   ⚠ Found {duplicate_stats['potential_duplicates']} potential duplicates")
            elif duplicate_stats['existing_transactions'] > 0:
                print(f"   ✓ No duplicates found")
        
        # Stage 5: REPORT
        print(f"📋 GENERATING REPORT...")
        report = ImportReportGenerator.generate(
            str(file_path),
            raw_transactions,
            normalized_transactions,
            validation_results,
            duplicate_results
        )
        
        print(f"\n{'='*60}")
        print(f"IMPORT SUMMARY")
        print(f"{'='*60}")
        print(f"File: {file_path.name}")
        print(f"Rows parsed: {report.total_rows_parsed}")
        print(f"Valid: {report.total_transactions_valid} ✓")
        print(f"Errors: {report.total_transactions_errors} ✗")
        if report.total_transactions_duplicates > 0:
            print(f"Potential duplicates: {report.total_transactions_duplicates} ⚠")
        if report.date_range_start:
            print(f"Date range: {report.date_range_start} to {report.date_range_end}")
        print(f"Total amount: ${report.total_amount:,.2f}")
        print(f"Success rate: {report.success_rate:.1f}%")
        print(f"{'='*60}\n")
        
        # Return clean transactions ready for import
        clean_transactions = [
            txn for txn in normalized_transactions
            if txn.status == TransactionStatus.VALID
        ]
        
        return clean_transactions, report
    
    @staticmethod
    def _parse_file(file_path: Path) -> Tuple[List[dict], dict]:
        """
        Detect file type and call appropriate parser.
        
        Supports:
        - PDF (.pdf) → PDF statement parser
        - Excel (.xlsx, .xls) → Excel parser
        - CSV (.csv) → Excel parser (pandas handles CSV as sheet)
        """
        suffix = file_path.suffix.lower()
        
        if suffix == ".pdf":
            raw_data, metadata = parse_pdf_statement(str(file_path))
        elif suffix in [".xlsx", ".xls", ".csv"]:
            raw_data, metadata = parse_excel_statement(str(file_path))
        else:
            raise ValueError(
                f"Unsupported file type: {suffix}. "
                f"Supported formats: PDF, Excel (.xlsx/.xls), CSV"
            )
        
        return raw_data, metadata


# Public API functions (main entry points)

def process_statement_file(
    file_path: str,
    account_id: str,
    account_region: Optional[str] = None,
    skip_duplicate_check: bool = False
) -> Tuple[List[Transaction], ImportReport]:
    """
    Process a statement file through the entire normalization pipeline.
    
    This is the main function to call for importing statements.
    
    Args:
        file_path: Path to PDF, Excel, or CSV file from your bank
        account_id: Which account (e.g., "chase_checking_001")
        account_region: Optional region hint for parsing ("US" or "EU")
        skip_duplicate_check: Skip DB queries if doing bulk import (faster)
    
    Returns:
        Tuple of (transactions ready to import, summary report)
    
    Example:
        >>> # Basic usage
        >>> txns, report = process_statement_file("chase.pdf", "chase_001")
        >>> print(f"Ready to import {len(txns)} transactions")
        
        >>> # With region hint
        >>> txns, report = process_statement_file(
        ...     "statements/bank.csv",
        ...     "eu_bank_001",
        ...     account_region="EU"
        ... )
        
        >>> # Check results
        >>> if report.success_rate >= 95:
        ...     import_to_database(txns)
        ... else:
        ...     show_user_warnings(report)
    """
    return StatementProcessor.process_statement_file(
        file_path,
        account_id,
        account_region,
        skip_duplicate_check
    )


def process_multiple_statements(
    file_paths: List[str],
    account_ids: List[str],
    account_region: Optional[str] = None
) -> Tuple[List[Transaction], List[ImportReport]]:
    """
    Process multiple statement files in batch.
    
    Args:
        file_paths: List of file paths
        account_ids: Corresponding account IDs
        account_region: Region hint for all files
    
    Returns:
        Tuple of (all_transactions, all_reports)
    
    Example:
        >>> files = ["chase.pdf", "amex.csv", "wellsfargo.xlsx"]
        >>> accounts = ["chase_001", "amex_001", "wf_001"]
        >>> txns, reports = process_multiple_statements(files, accounts)
        >>> total_valid = sum(r.total_transactions_valid for r in reports)
        >>> print(f"Imported {total_valid} transactions from {len(files)} files")
    """
    all_transactions = []
    all_reports = []
    
    for file_path, account_id in zip(file_paths, account_ids):
        try:
            txns, report = process_statement_file(
                file_path,
                account_id,
                account_region,
                skip_duplicate_check=False  # Check for duplicates each time
            )
            all_transactions.extend(txns)
            all_reports.append(report)
        except Exception as e:
            print(f"✗ Error processing {file_path}: {str(e)}")
            continue
    
    return all_transactions, all_reports
