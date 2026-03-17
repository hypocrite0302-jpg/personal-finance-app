"""
Test table extraction debugging
"""
from src.data_ingestion.pdf_parser import PDFStatementParser

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'

print("="*80)
print("🔬 DEBUG TABLE EXTRACTION IN PARSER")
print("="*80)

parser = PDFStatementParser(pdf_path)

import pdfplumber
with pdfplumber.open(pdf_path) as pdf:
    print(f"\n📄 Pages: {len(pdf.pages)}")
    
    # Test _extract_from_tables
    print(f"\nCalling _extract_from_tables()...")
    transactions, metadata = parser._extract_from_tables(pdf)
    
    print(f"  Transactions found: {len(transactions)}")
    if transactions:
        print(f"  First 3:")
        for t in transactions[:3]:
            print(f"    {t}")
    else:
        print(f"  ❌ No transactions return from table extraction")
        
        # Debug: manually test first page
        print(f"\n  🔍 Manual test on page 1:")
        page = pdf.pages[0]
        tables = page.extract_tables()
        print(f"     Raw tables found: {len(tables) if tables else 0}")
        
        if tables:
            for t_idx, table in enumerate(tables):
                print(f"     Table {t_idx}: {len(table)} rows")
                rows = parser._parse_table_rows(table, 1)
                print(f"       Parsed into: {len(rows)} transactions")
                if rows:
                    print(f"       First row parsed: {rows[0]}")
