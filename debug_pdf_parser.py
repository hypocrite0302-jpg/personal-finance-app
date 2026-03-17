"""
Debug script to analyze IDFC bank statement PDF structure
"""
import pdfplumber
import json

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'

print("="*80)
print("🔍 IDFC BANK STATEMENT PDF ANALYSIS")
print("="*80)

with pdfplumber.open(pdf_path) as pdf:
    print(f"\n📄 Total pages: {len(pdf.pages)}")
    
    # Analyze first 3 pages
    for page_idx in range(min(3, len(pdf.pages))):
        page = pdf.pages[page_idx]
        print(f"\n{'='*80}")
        print(f"📖 PAGE {page_idx + 1}:")
        print(f"{'='*80}")
        
        # Check for tables
        tables = page.extract_tables()
        print(f"\n  📊 Tables: {len(tables) if tables else 0}")
        
        if tables:
            for t_idx, table in enumerate(tables):
                print(f"\n    Table {t_idx + 1}:")
                print(f"      Rows: {len(table)}")
                print(f"      Cols: {len(table[0]) if table else 0}")
                
                # Show first 3 rows
                for row_idx, row in enumerate(table[:3]):
                    print(f"      Row {row_idx}: {row}")
        
        # Check text extraction
        text = page.extract_text()
        print(f"\n  📝 Text extraction: {'✅ Yes' if text else '❌ No'}")
        
        if text:
            lines = text.split('\n')
            print(f"      Total lines: {len(lines)}")
            print(f"\n      First 20 lines:")
            for line_idx, line in enumerate(lines[:20]):
                if line.strip():
                    print(f"      {line_idx}: {line}")
