"""
Ultra-detailed debug of table row parsing
"""
from src.data_ingestion.pdf_parser import PDFStatementParser
import pdfplumber

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'

parser = PDFStatementParser(pdf_path)

with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[0]
    tables = page.extract_tables()
    
    print("="*80)
    print("📊 TABLE 0 (Summary table):")
    print("="*80)
    table0 = tables[0]
    print(f"Total rows: {len(table0)}")
    for row_idx, row in enumerate(table0):
        print(f"\nRow {row_idx}: {len(row)} columns")
        print(f"  Raw: {row}")
        print(f"  Looks like header?: {any(header in str(row[0]).lower() for header in ['date', 'transaction', 'posted'])}")
    
    print("\n" + "="*80)
    print("📊 TABLE 1 (Transaction table):")
    print("="*80)
    table1 = tables[1]
    print(f"Total rows: {len(table1)}")
    
    # Skip first row (header)
    data_rows = table1[1:] if len(table1) > 1 else table1
    
    for row_idx, row in enumerate(data_rows[:5]):  # First 5 data rows
        print(f"\nRow {row_idx}: {len(row)} columns")
        print(f"  Raw: {row}")
        print(f"  Length check: {len(row) >= 2}")
        
        # Clean row
        cleaned_row = []
        for cell in row:
            if cell is None:
                cleaned_row.append("")
            else:
                cell_str = str(cell).strip()
                cell_str = " ".join(cell_str.split())
                cleaned_row.append(cell_str)
        
        print(f"  Cleaned: {cleaned_row}")
        
        # Check header detection
        is_header = any(header in str(cleaned_row[0]).lower() for header in ["date", "transaction", "posted"])
        print(f"  Is header?: {is_header}")
        
        # Try parsing
        parsed = parser._parse_transaction_row(row, 1)
        print(f"  Parsed result: {parsed}")
