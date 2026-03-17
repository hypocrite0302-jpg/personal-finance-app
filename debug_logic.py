"""
Debug the exact parsing logic
"""
from src.data_ingestion.pdf_parser import PDFStatementParser
import pdfplumber

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'

parser = PDFStatementParser(pdf_path)

# Test row 1 (the credit transaction)
row = ['28-Feb-2025', '28-Feb-2025', 'MONTHLY SAVINGS INTEREST CREDIT', '', '', '169.00', '73,315.07']

print("="*80)
print("🧪 DETAILED PARSING LOGIC TEST")
print("="*80)

print(f"\nOriginal row: {row}")
print(f"Row length: {len(row)}")

# Clean
cleaned_row = []
for cell in row:
    if cell is None:
        cleaned_row.append("")
    else:
        cell_str = str(cell).strip()
        cell_str = " ".join(cell_str.split())
        cleaned_row.append(cell_str)

row = cleaned_row
print(f"Cleaned row: {row}")

# Check Strategy 1: 7-column format
print(f"\nStrategy 1: 7-column check")
print(f"  len(row) >= 7: {len(row) >= 7}")

if len(row) >= 7:
    txn_date = row[0]
    particulars = row[2]
    debit_str = row[4]
    credit_str = row[5]
    balance_str = row[6] if len(row) > 6 else None
    
    print(f"  txn_date: '{txn_date}'")
    print(f"  particulars: '{particulars}'")
    print(f"  debit_str: '{debit_str}'")
    print(f"  credit_str: '{credit_str}'")
    print(f"  balance_str: '{balance_str}'")
    
    # Check date
    looks_like_date = parser._looks_like_date(txn_date)
    print(f"\n  _looks_like_date('{txn_date}'): {looks_like_date}")
    
    # Check debit or credit
    has_amount = bool(debit_str or credit_str)
    print(f"  (debit_str or credit_str): {has_amount}")
    
    # Check particulars
    print(f"  len(particulars): {len(particulars)}")
    print(f"  particulars valid: {particulars and len(particulars) > 2}")
    
    # All conditions
    print(f"\n  All conditions met:")
    print(f"    - looks_like_date: {looks_like_date}")
    print(f"    - has_amount: {has_amount}")
    print(f"    - valid_particulars: {particulars and len(particulars) > 2}")
    
    if looks_like_date and has_amount and (particulars and len(particulars) > 2):
        print(f"\n  ✅ Should parse!")
        amount = debit_str if debit_str else credit_str
        result = {
            "date": txn_date,
            "merchant": particulars,
            "amount": amount,
            "debit": debit_str if debit_str else None,
            "credit": credit_str if credit_str else None,
            "balance": balance_str,
            "source_page": 1,
        }
        print(f"  Result: {result}")
    else:
        print(f"\n  ❌ Conditions not met")
