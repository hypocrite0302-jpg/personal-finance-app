"""
Data Ingestion & Normalization Module - Phase 2 of Personal Finance App

This module provides the complete pipeline for extracting, normalizing, validating,
and deduplicating financial transactions from bank statements.

Main entry point:
  from src.data_ingestion import process_statement_file
  txns, report = process_statement_file("statements/chase.pdf", "chase_001")

Components:
  - models.py: Transaction, ImportReport, DuplicateMatch dataclasses
  - pdf_parser.py: Extract transactions from PDF statements
  - excel_parser.py: Extract transactions from Excel/CSV statements
  - normalizer.py: Clean dates, amounts, merchants into standard format
  - validator.py: Check for errors, detect duplicates, generate reports
  - pipeline.py: Orchestrate entire import workflow

Supported Formats:
  - PDF bank statements (table-based and text-based extraction)
  - Excel spreadsheets (.xlsx, .xls)
  - CSV files (.csv)

Date Handling:
  - 12+ date formats: MM/DD/YYYY, DD/MM/YYYY, ISO 8601, text months, etc.
  - Ambiguous date detection with region hints (US vs EU)
  
Amount Handling:
  - Currency symbols: $, €, £, ¥, ₹
  - Regional decimals: 1,234.56 (US) vs 1.234,56 (EU)
  - Negative indicators: (1234.56), -1234.56
  
Merchant Normalization:
  - Remove transaction codes (#1234)
  - Clean location suffixes
  - Deduplicate merchant variations
  - 50+ known merchant aliases

Duplicate Detection:
  - Fuzzy matching: date ±5 days, amount ±0.5%, merchant similarity >75%
  - Confidence scoring for user review
  - Batch comparison against existing DB transactions

Import Reports:
  - Row count, success rate, error summary
  - Date range and total amount
  - Potential duplicate count
  - Detailed error messages
"""

from src.data_ingestion.models import (
    Transaction,
    TransactionStatus,
    TransactionDirection,
    ImportReport,
    DuplicateMatch,
)

from src.data_ingestion.pdf_parser import (
    PDFStatementParser,
    parse_pdf_statement,
)

from src.data_ingestion.excel_parser import (
    ExcelStatementParser,
    parse_excel_statement,
)

from src.data_ingestion.normalizer import (
    DateNormalizer,
    AmountNormalizer,
    MerchantNormalizer,
    TransactionNormalizer,
    normalize_transaction_batch,
)

from src.data_ingestion.validator import (
    TransactionValidator,
    DuplicateDetector,
    ImportReportGenerator,
)

from src.data_ingestion.pipeline import (
    StatementProcessor,
    process_statement_file,
    process_multiple_statements,
)

__all__ = [
    # Models
    "Transaction",
    "TransactionStatus",
    "TransactionDirection",
    "ImportReport",
    "DuplicateMatch",
    # Parsers
    "PDFStatementParser",
    "parse_pdf_statement",
    "ExcelStatementParser",
    "parse_excel_statement",
    # Normalizers
    "DateNormalizer",
    "AmountNormalizer",
    "MerchantNormalizer",
    "TransactionNormalizer",
    "normalize_transaction_batch",
    # Validators
    "TransactionValidator",
    "DuplicateDetector",
    "ImportReportGenerator",
    # Pipeline (main use)
    "StatementProcessor",
    "process_statement_file",
    "process_multiple_statements",
]
