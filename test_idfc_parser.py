"""
Test script to parse IDFC FIRST Bank statement PDF.

This is a real-world test of the Phase 2 parser against your actual bank statement.
Tests both table extraction and text extraction methods.
"""

import sys
import os
from pathlib import Path

# Fix console encoding for Windows
if os.name == 'nt':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data_ingestion.pdf_parser import PDFStatementParser
from src.data_ingestion.pipeline import process_statement_file


def test_direct_pdf_parser():
    """Test the raw PDF parser directly to see what it extracts."""
    print("=" * 80)
    print("TEST 1: Direct PDF Parser (Low-level)")
    print("=" * 80)
    
    pdf_path = r"C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf"
    
    try:
        parser = PDFStatementParser(pdf_path)
        transactions, metadata = parser.parse()
        
        print("\n[OK] Parser succeeded!")
        print("\nMetadata:")
        for key, value in metadata.items():
            print(f"  {key}: {value}")
        
        print(f"\nTransactions extracted: {len(transactions)}")
        
        if transactions:
            print("\n[INFO] First 5 transactions (raw format):")
            for i, txn in enumerate(transactions[:5], 1):
                print(f"\n  Transaction {i}:")
                for key, value in txn.items():
                    print(f"    {key}: {value}")
        
        return transactions, metadata
        
    except Exception as e:
        print(f"\n[ERROR] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, None


def test_full_pipeline():
    """Test the full processing pipeline."""
    print("\n" + "=" * 80)
    print("TEST 2: Full Pipeline (With Normalization)")
    print("=" * 80)
    
    pdf_path = r"C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf"
    
    try:
        # Process the statement
        print("\nProcessing statement through full pipeline...")
        print("(Parsing -> Normalizing -> Validating -> Deduplicating)")
        
        transactions, report = process_statement_file(
            pdf_path,
            account_id="idfc_001",
            account_region="India"  # Tell normalizer this is an Indian bank
        )
        
        print("\n[OK] Pipeline succeeded!")
        
        print("\nImport Report:")
        print(f"  Total rows processed: {report.total_transactions}")
        print(f"  Valid transactions: {report.total_transactions_valid}")
        print(f"  Errors: {report.total_transactions_error}")
        print(f"  Duplicates: {report.total_transactions_duplicate}")
        print(f"  Success rate: {report.success_rate:.1f}%")
        print(f"  Date range: {report.date_range_start} to {report.date_range_end}")
        print(f"  Total amount: {report.total_amount:,.2f}")
        
        if transactions:
            print("\n[INFO] First 5 normalized transactions:")
            for i, txn in enumerate(transactions[:5], 1):
                print(f"\n  Transaction {i}:")
                print(f"    Date: {txn.date}")
                print(f"    Merchant: {txn.merchant}")
                print(f"    Amount: {txn.amount}")
                print(f"    Direction: {txn.direction}")
                print(f"    Status: {txn.status}")
        
        if report.errors:
            print(f"\n[WARNING] Errors found: {len(report.errors)}")
            for error in report.errors[:3]:  # Show first 3
                print(f"    - Row {error['row']}: {error['error']}")
        
        if report.duplicates:
            print(f"\n[INFO] Duplicates found: {len(report.duplicates)}")
            for dup in report.duplicates[:2]:  # Show first 2
                print(f"    - {dup['merchant']} on {dup['date']}")
        
        return transactions, report
        
    except Exception as e:
        print(f"\n[ERROR] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, None


def analyze_pdf_structure():
    """Analyze the PDF structure to understand the format."""
    print("\n" + "=" * 80)
    print("TEST 3: PDF Structure Analysis")
    print("=" * 80)
    
    pdf_path = r"C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf"
    
    try:
        import pdfplumber
        
        with pdfplumber.open(pdf_path) as pdf:
            print("\nPDF Info:")
            print(f"  Pages: {len(pdf.pages)}")
            print(f"  Metadata: {pdf.metadata}")
            
            # Analyze first page
            page = pdf.pages[0]
            print("\nFirst page analysis:")
            print(f"  Width x Height: {page.width} x {page.height}")
            
            # Check for tables
            tables = page.extract_tables()
            if tables:
                print(f"  Tables found: {len(tables)}")
                if tables[0]:
                    print(f"  First table dimensions: {len(tables[0])} rows x {len(tables[0][0])} cols")
                    print("  First table header (sample):")
                    for cell in tables[0][0][:3]:
                        print(f"    - {cell}")
            else:
                print("  Tables found: 0")
            
            # Check text
            text = page.extract_text()
            print(f"\n  Text length: {len(text)} chars")
            print("  First 500 chars of text:")
            print(f"  {text[:500]}")
            
    except Exception as e:
        print(f"\n[ERROR] Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\nIDFC Bank Statement Parser Test Suite")
    print("=" * 80)
    
    # Run tests
    analyze_pdf_structure()
    test_direct_pdf_parser()
    test_full_pipeline()
    
    print("\n" + "=" * 80)
    print("[OK] Test suite complete!")
    print("=" * 80)
