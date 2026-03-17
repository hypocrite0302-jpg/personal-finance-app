"""
Deep dive into why table extraction is failing
"""
import pdfplumber

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'

print("="*80)
print("🔬 DEBUGGING TABLE EXTRACTION")
print("="*80)

with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[0]  # First page
    
    print(f"\n📊 Page 1 - Table Detection:")
    print(f"  extract_tables() result: {page.extract_tables()}")
    
    # Try with settings
    print(f"\n📊 Trying with explicit table settings:")
    
    # Try default
    tables_default = page.extract_tables()
    print(f"  Default: {len(tables_default) if tables_default else 0} tables")
    
    # Try with table_settings
    table_settings = {
        "vertical_strategy": "lines",
        "horizontal_strategy": "lines",
    }
    tables_explicit = page.extract_tables(table_settings=table_settings)
    print(f"  With lines strategy: {len(tables_explicit) if tables_explicit else 0} tables")
    
    # Try another strategy
    table_settings2 = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
    }
    tables_text = page.extract_tables(table_settings=table_settings2)
    print(f"  With text strategy: {len(tables_text) if tables_text else 0} tables")
    
    # Try with all options disabled
    table_settings3 = {
        "vertical_strategy": "lines_strict",
        "horizontal_strategy": "lines_strict",
    }
    tables_strict = page.extract_tables(table_settings=table_settings3)
    print(f"  With lines_strict: {len(tables_strict) if tables_strict else 0} tables")
    
    # Check for actual table objects
    print(f"\n📍 Checking for table-like regions:")
    print(f"  Edges: {len(page.edges)}")
    print(f"  Rects: {len(page.rects)}")
    print(f"  Lines: {len(page.lines)}")
    
    # Try to manually find tables in the text
    print(f"\n📝 Checking raw text for transaction patterns:")
    text = page.extract_text()
    if text:
        lines = text.split('\n')
        transaction_count = 0
        for line in lines:
            # Look for lines with dates DD-Mmm-YYYY
            if any(month in line for month in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']):
                if any(char.isdigit() for char in line):
                    transaction_count += 1
                    if transaction_count <= 3:
                        print(f"    {line[:80]}")
        print(f"  Transaction-like lines found: {transaction_count}")
