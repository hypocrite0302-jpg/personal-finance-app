"""
Excel/CSV Statement Parser for Phase 2: Data Ingestion & Normalization

This module handles extraction of transaction data from Excel and CSV files.
It uses pandas to:
  1. Auto-detect sheet and header row
  2. Handle multiple sheets (e.g., checking, savings, credit card)
  3. Detect and skip metadata rows (account info, summary sections)
  4. Normalize column names (handles variations like "Transaction Date", "Trans Date", "Date Posted")
  5. Handle missing or misaligned columns gracefully
  6. Support various date formats (MM/DD/YYYY, DD/MM/YYYY, YYYY-MM-DD, etc.)
  7. Handle regional number formats (1,234.56 vs 1.234,56)

Output: List[Dict] with raw, unparsed transaction rows ready for normalization.

Example input:  bank_statements.xlsx with "Checking" sheet
Example output: [
    {"Transaction Date": "01/15/2024", "Description": "STARBUCKS", "Debit": "42.99", "Credit": "", "Balance": "2500.00"},
    {"Transaction Date": "01/15/2024", "Description": "DEPOSIT", "Debit": "", "Credit": "1500.00", "Balance": "4000.00"},
]
"""

import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import re
from datetime import datetime


class ExcelStatementParser:
    """
    Extract transactions from Excel/CSV bank statements.
    
    Automatically detects:
    - Sheet to read (skips summary/metadata sheets)
    - Header row (skips metadata rows at top)
    - Column names and types
    - Date and amount formats
    """
    
    # Common sheet name patterns (in priority order)
    SHEET_PATTERNS = [
        r'(?:checking|chk)',
        r'(?:savings|sav)',
        r'(?:credit\s*card|cc)',
        r'(?:transactions|txns)',
        r'(?:statement|stmt)',
        r'data',
    ]
    
    # Common column name variations for each field
    COLUMN_PATTERNS = {
        "date": [
            r"^(?:transaction|trans|posted|post|date|date_posted)$",
            r"^.*date.*$",
        ],
        "merchant": [
            r"^(?:description|desc|merchant|payee)$",
            r"^.*(?:description|merchant|payee).*$",
        ],
        "debit": [
            r"^(?:debit|withdrawal|out|expense|paid_out)$",
        ],
        "credit": [
            r"^(?:credit|deposit|in|income|paid_in)$",
        ],
        "amount": [
            r"^(?:amount|amt|\$)$",
        ],
        "balance": [
            r"^(?:balance|bal|running.*balance)$",
        ],
    }
    
    def __init__(self, file_path: str):
        """
        Initialize parser with Excel/CSV file.
        
        Args:
            file_path: Path to Excel (.xlsx, .xls) or CSV file
        
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
        """
        self.file_path = Path(file_path)
        
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        suffix = self.file_path.suffix.lower()
        if suffix not in ['.xlsx', '.xls', '.csv']:
            raise ValueError(f"Unsupported file type: {suffix}. Use .xlsx, .xls, or .csv")
    
    def parse(self) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Parse entire Excel/CSV file and extract transactions.
        
        Returns:
            Tuple of (transactions, metadata) where:
            - transactions: List of transaction dicts
            - metadata: Dict with sheet_name, header_row, column_mapping, etc.
        
        Example:
            >>> parser = ExcelStatementParser("statements/chase.csv")
            >>> txns, meta = parser.parse()
            >>> print(f"Found {len(txns)} transactions from sheet: {meta['sheet_name']}")
        """
        transactions = []
        metadata = {
            "sheet_name": None,
            "header_row": None,
            "column_mapping": {},
            "rows_skipped": 0,
        }
        
        try:
            # Detect best sheet to read
            sheet_name = self._detect_sheet()
            metadata["sheet_name"] = sheet_name
            
            # Read Excel/CSV with auto-detection
            df = self._read_file(sheet_name)
            
            if df is None or df.empty:
                raise ValueError("No data found in file")
            
            # Detect header row and normalize column names
            df, header_row, column_mapping = self._normalize_columns(df)
            metadata["header_row"] = header_row
            metadata["column_mapping"] = column_mapping
            
            # Extract transactions from rows
            for idx, row in df.iterrows():
                try:
                    transaction_dict = self._parse_row(row, column_mapping)
                    if transaction_dict:
                        transaction_dict["source_row"] = idx
                        transactions.append(transaction_dict)
                except Exception:
                    metadata["rows_skipped"] += 1
                    continue
        
        except Exception as e:
            raise Exception(f"Error parsing Excel/CSV: {str(e)}")
        
        return transactions, metadata
    
    def _detect_sheet(self) -> str:
        """
        Detect which sheet to read from Excel file.
        
        Returns best match based on common sheet name patterns.
        For CSV files, returns None (only one "sheet").
        """
        if self.file_path.suffix.lower() == '.csv':
            return None
        
        # Read sheet names from Excel file
        try:
            xls = pd.ExcelFile(self.file_path)
            sheet_names = xls.sheet_names
        except Exception:
            return None
        
        # Try to match sheet names against patterns
        for pattern in self.SHEET_PATTERNS:
            for sheet_name in sheet_names:
                if re.search(pattern, sheet_name, re.IGNORECASE):
                    return sheet_name
        
        # Fallback: first sheet
        return sheet_names[0] if sheet_names else None
    
    def _read_file(self, sheet_name: Optional[str] = None) -> Optional[pd.DataFrame]:
        """
        Read Excel or CSV file, attempting various encoding/format options.
        """
        try:
            if self.file_path.suffix.lower() == '.csv':
                # Try common encodings for CSV
                for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                    try:
                        df = pd.read_csv(self.file_path, encoding=encoding)
                        return df
                    except UnicodeDecodeError:
                        continue
                raise ValueError("Could not read CSV with any encoding")
            else:
                # Excel file
                df = pd.read_excel(self.file_path, sheet_name=sheet_name)
                return df
        
        except Exception as e:
            raise Exception(f"Failed to read file: {str(e)}")
    
    def _normalize_columns(
        self, df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, int, Dict[str, str]]:
        """
        Normalize column names and detect header row.
        
        Some statements have metadata rows at top (account info, summary).
        This detects and skips those rows.
        
        Returns:
            (dataframe with normalized columns, header_row_index, column_mapping dict)
        """
        header_row = 0
        column_mapping = {}
        
        # Try to detect if first rows are metadata (look for typical data columns)
        for start_row in range(min(10, len(df))):
            df_candidate = df.iloc[start_row:]
            df_candidate.columns = df.iloc[start_row]  # Use this row as header
            df_candidate = df_candidate.iloc[1:]  # Skip the header row itself
            
            # Check if this looks like it has transaction columns
            mapping = self._map_columns(df_candidate)
            if mapping and "date" in mapping and "merchant" in mapping:
                df = df_candidate.reset_index(drop=True)
                header_row = start_row
                column_mapping = mapping
                break
        
        # Use first row if nothing detected
        if not column_mapping:
            column_mapping = self._map_columns(df)
        
        return df, header_row, column_mapping
    
    def _map_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Map actual column names to standard transaction fields.
        
        Returns dict like: {"date": "Transaction Date", "merchant": "Description", ...}
        """
        mapping = {}
        
        # Normalize all column names for comparison
        normalized_cols = {col.lower().strip(): col for col in df.columns}
        
        # For each standard field, find matching column
        for field, patterns in self.COLUMN_PATTERNS.items():
            for pattern in patterns:
                for col_lower, col_original in normalized_cols.items():
                    if re.search(pattern, col_lower):
                        mapping[field] = col_original
                        break
                if field in mapping:
                    break
        
        return mapping
    
    def _parse_row(self, row: pd.Series, column_mapping: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """
        Parse single DataFrame row into transaction dict.
        
        Handles:
        - Missing columns (fills with None)
        - Split debit/credit columns
        - Various date and amount formats
        """
        transaction_dict = {}
        
        # Date
        if "date" in column_mapping:
            date_val = row.get(column_mapping["date"], "")
            if pd.isna(date_val) or date_val == "":
                return None  # Skip rows without date
            transaction_dict["date"] = str(date_val).strip()
        else:
            return None
        
        # Merchant/Description
        if "merchant" in column_mapping:
            merchant_val = row.get(column_mapping["merchant"], "")
            if pd.isna(merchant_val):
                return None  # Skip rows without merchant
            transaction_dict["merchant"] = str(merchant_val).strip()
        else:
            return None
        
        # Amount (try debit/credit columns first, then single amount column)
        amount_val = None
        direction = "debit"
        
        if "debit" in column_mapping and "credit" in column_mapping:
            # Have separate debit and credit columns
            debit = self._parse_amount(row.get(column_mapping["debit"], ""))
            credit = self._parse_amount(row.get(column_mapping["credit"], ""))
            
            if debit and debit > 0:
                amount_val = debit
                direction = "debit"
            elif credit and credit > 0:
                amount_val = credit
                direction = "credit"
        
        elif "amount" in column_mapping:
            # Single amount column (may contain sign)
            amount_str = str(row.get(column_mapping["amount"], "")).strip()
            
            # Check for sign
            if amount_str.startswith('(') or amount_str.startswith('-'):
                direction = "debit"
                amount_val = self._parse_amount(amount_str)
            else:
                direction = "credit"
                amount_val = self._parse_amount(amount_str)
        
        if not amount_val:
            return None  # Skip if no amount
        
        transaction_dict["amount"] = str(amount_val)
        transaction_dict["direction"] = direction
        
        # Balance (optional)
        if "balance" in column_mapping:
            balance = row.get(column_mapping["balance"], "")
            if not pd.isna(balance):
                transaction_dict["balance"] = str(balance).strip()
        
        return transaction_dict
    
    def _parse_amount(self, amount_str: Any) -> Optional[float]:
        """
        Parse amount string into float.
        
        Handles:
        - Currency symbols: $1,234.56
        - Negative formats: (1234.56) or -1234.56
        - Regional formats: 1.234,56 (EU) vs 1,234.56 (US)
        - Various whitespace
        """
        if pd.isna(amount_str):
            return None
        
        try:
            amount_str = str(amount_str).strip()
            
            # Remove currency symbols
            amount_str = amount_str.replace('$', '').replace('€', '').replace('£', '')
            
            # Check for negative indicators
            is_negative = False
            if amount_str.startswith('(') and amount_str.endswith(')'):
                is_negative = True
                amount_str = amount_str[1:-1]
            elif amount_str.startswith('-'):
                is_negative = True
                amount_str = amount_str[1:]
            
            # Handle regional decimals
            # If comma is thousands separator and period is decimal: 1,234.56 (US)
            # If period is thousands separator and comma is decimal: 1.234,56 (EU)
            
            # Heuristic: if there's a period, it's the decimal point
            if '.' in amount_str and ',' in amount_str:
                # Both present - determine which is decimal
                period_idx = amount_str.rfind('.')
                comma_idx = amount_str.rfind(',')
                if period_idx > comma_idx:
                    # 1,234.56 (US format)
                    amount_str = amount_str.replace(',', '')
                else:
                    # 1.234,56 (EU format)
                    amount_str = amount_str.replace('.', '').replace(',', '.')
            elif ',' in amount_str:
                # Only comma - might be thousands or decimal
                # Heuristic: if 2 digits after comma, it's decimal; otherwise thousands
                parts = amount_str.split(',')
                if len(parts[-1]) == 2:
                    # Likely decimal
                    amount_str = amount_str.replace('.', '').replace(',', '.')
                else:
                    # Likely thousands
                    amount_str = amount_str.replace(',', '')
            
            amount = float(amount_str)
            
            # Amount should be positive (direction is tracked separately)
            amount = abs(amount)
            
            return amount if amount > 0 else None
        
        except Exception:
            return None


def parse_excel_statement(file_path: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Convenience function to parse an Excel/CSV statement.
    
    Args:
        file_path: Path to Excel (.xlsx, .xls) or CSV file
    
    Returns:
        Tuple of (transactions, metadata)
    
    Example:
        >>> txns, meta = parse_excel_statement("statements/chase.csv")
        >>> print(f"Found {len(txns)} transactions from sheet: {meta['sheet_name']}")
    """
    parser = ExcelStatementParser(file_path)
    return parser.parse()
