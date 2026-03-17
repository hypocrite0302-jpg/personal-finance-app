"""
Debug transaction statuses after pipeline processing
"""
from src.data_ingestion.pipeline import StatementProcessor
from pathlib import Path

pdf_path = Path(r'C:\Users\mayan\Desktop\IDFCFIRSTBankstatement_72760995992 (1).pdf')
account_id = "IDFC_TEST_001"

print("="*80)
print("[*] DEBUG TRANSACTION STATUSES")
print("="*80)

# Parse
raw_data, metadata = StatementProcessor._parse_file(pdf_path)
print(f"\n[+] Parsed: {len(raw_data)} raw transactions")

# Normalize
from src.data_ingestion.normalizer import normalize_transaction_batch
from datetime import datetime

normalized = normalize_transaction_batch(
    raw_data,
    account_id,
    pdf_path.name,
    account_region="IN"
)
normalized = [t for t in normalized if t is not None]
print(f"[+] Normalized: {len(normalized)} transactions")

if normalized:
    print(f"\n    First normalized txn:")
    txn = normalized[0]
    print(f"      Date: {txn.date}")
    print(f"      Amount: {txn.amount}")
    print(f"      Status: {txn.status}")
    print(f"      Status type: {type(txn.status)}")

# Validate
from src.data_ingestion.validator import TransactionValidator, DuplicateDetector

validated = []
for txn in normalized:
    TransactionValidator.validate(txn)
    validated.append(txn)

print(f"\n[+] After validation: {len(validated)} transactions")

if validated:
    print(f"\n    Statuses breakdown:")
    from src.data_ingestion.models import TransactionStatus
    
    status_counts = {}
    for txn in validated:
        status = txn.status
        if status not in status_counts:
            status_counts[status] = 0
        status_counts[status] += 1
    
    for status, count in sorted(status_counts.items()):
        print(f"      {status}: {count}")
    
    print(f"\n    First 3 validated txns:")
    for i, txn in enumerate(validated[:3]):
        print(f"      {i+1}. Status={txn.status}, Amount={txn.amount}")
    
    # Try filtering
    from src.data_ingestion.models import TransactionStatus
    valid_txns = [t for t in validated if t.status == TransactionStatus.VALID]
    print(f"\n[=] Filtered VALID transactions: {len(valid_txns)}")
