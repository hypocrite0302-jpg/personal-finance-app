"""
Test current parser against IDFC bank statement
"""
from src.data_ingestion.pdf_parser import parse_pdf_statement

pdf_path = r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf'

print("="*80)
print("🧪 TESTING PARSER ON IDFC BANK STATEMENT")
print("="*80)

try:
    print(f"\n🔄 Parsing PDF...")
    transactions, metadata = parse_pdf_statement(pdf_path)
    
    print(f"\n✅ SUCCESS!")
    print(f"   Transactions found: {len(transactions)}")
    print(f"   Statement period: {metadata.get('statement_period', 'N/A')}")
    print(f"   Account: {metadata.get('account_number', 'N/A')}")
    
    if transactions:
        print(f"\n   First 5 transactions:")
        for i, txn in enumerate(transactions[:5]):
            print(f"   {i+1}. {txn}")
    
except Exception as e:
    print(f"\n❌ ERROR:")
    print(f"   Type: {type(e).__name__}")
    print(f"   Message: {str(e)}")
    
    import traceback
    print(f"\n   Full traceback:")
    traceback.print_exc()
