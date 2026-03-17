"""
Test the complete pipeline (parse -> normalize -> validate) with real PDF
"""
from src.data_ingestion.pipeline import process_statement_file

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'
account_id = "IDFC_TEST_001"

print("="*80)
print("[*] TESTING COMPLETE PIPELINE WITH REAL IDFC PDF")
print("="*80)

try:
    print(f"\n[*] Processing: {pdf_path}")
    print(f"    Account ID: {account_id}")
    
    clean_transactions, report = process_statement_file(
        pdf_path, 
        account_id,
        account_region="IN"  # India
    )
    
    print(f"\n{'='*80}")
    print(f"[+] PIPELINE COMPLETE!")
    print(f"{'='*80}")
    
    print(f"\n[=] RESULTS:")
    total_parsed = report.total_transactions_valid + report.total_transactions_errors + report.total_transactions_warnings
    print(f"    Total rows parsed: {total_parsed}")
    print(f"    Valid transactions: {report.total_transactions_valid}")
    print(f"    Errors: {report.total_transactions_errors}")
    print(f"    Duplicates: {report.total_transactions_duplicates}")
    print(f"    Warnings: {report.total_transactions_warnings}")
    print(f"    Success rate: {report.success_rate:.1f}%")
    
    if report.date_range_start:
        print(f"\n    Date range: {report.date_range_start} -> {report.date_range_end}")
    print(f"    Total amount: Rs {report.total_amount:,.2f}")
    
    print(f"\n[=] Clean transactions: {len(clean_transactions)}")
    
    if clean_transactions:
        print(f"\n    First 5 valid transactions:")
        for i, txn in enumerate(clean_transactions[:5], 1):
            print(f"    {i}. {txn.date} | {txn.merchant[:40]} | Rs {txn.amount:,.2f}")
    
except Exception as e:
    print(f"\n[-] ERROR:")
    print(f"    {type(e).__name__}: {str(e)}")
    import traceback
    traceback.print_exc()
