"""
Debug normalization failure
"""
from src.data_ingestion.pipeline import StatementProcessor
from src.data_ingestion.normalizer import TransactionNormalizer
from pathlib import Path

pdf_path = Path(r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf')
account_id = "IDFC_TEST_001"

print("="*80)
print("[*] DEBUG NORMALIZATION FAILURE")
print("="*80)

# Parse
raw_data, metadata = StatementProcessor._parse_file(pdf_path)
print(f"\n[+] Raw data: {len(raw_data)} transactions")

if raw_data:
    print(f"\n[*] Sample raw transactions:")
    for i, raw in enumerate(raw_data[:3]):
        print(f"    {i+1}. {raw}")

# Try normalizing manually
print(f"\n[*] Normalizing first 5 raw transactions manually:")
for i, raw_row in enumerate(raw_data[:5]):
    try:
        txn = TransactionNormalizer.normalize(
            raw_row,
            account_id,
            pdf_path.name,
            account_region="IN"
        )
        if txn:
            print(f"    {i+1}. SUCCESS: {txn.date} | {txn.merchant[:30]} | Rs {txn.amount}")
        else:
            print(f"    {i+1}. NONE (normalizer returned None)")
    except Exception as e:
        print(f"    {i+1}. ERROR: {type(e).__name__}: {str(e)[:60]}")
