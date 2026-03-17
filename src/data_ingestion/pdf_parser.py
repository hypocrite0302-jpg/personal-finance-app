"""
PDF Statement Parser for Phase 2: Data Ingestion & Normalization

This module handles extraction of transaction data from PDF bank statements.
It uses pdfplumber to:
  1. Extract tables from PDFs (primary approach for well-formatted statements)
  2. Extract text lines (fallback for semi-structured statements)
  3. Detect statement metadata (account number, period, balance)
  4. Handle multi-page statements
  5. Gracefully handle scanned PDFs (user can retry with OCR or manual upload)

Output: List[Dict] with raw, unparsed transaction rows ready for normalization.

Example input:  chase_statement_jan2024.pdf (from bank website)
Example output: [
    {"date": "01/15/2024", "merchant": "STARBUCKS #1234", "amount": "42.99", "balance": "2500.00"},
    {"date": "01/15/2024", "merchant": "AMAZON PRIME", "amount": "14.99", "balance": "2485.01"},
]
"""

import pdfplumber
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import re
from datetime import datetime


class PDFStatementParser:
    """
    Extract transactions from PDF bank statements.
    
    Supports: Chase, Bank of America, Wells Fargo, Amex, Capital One, and generic formats.
    """
    
    def __init__(self, file_path: str):
        """
        Initialize parser with PDF file.
        
        Args:
            file_path: Path to PDF file to parse
        
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file is not a valid PDF
        """
        self.file_path = Path(file_path)
        
        if not self.file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        if self.file_path.suffix.lower() != ".pdf":
            raise ValueError(f"File must be PDF. Got: {self.file_path.suffix}")
    
    def parse(self) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Parse entire PDF statement and extract transactions.
        
        Returns:
            Tuple of (transactions, metadata) where:
            - transactions: List of transaction dicts with keys like date, merchant, amount
            - metadata: Dict with statement_period, account_number, starting_balance, etc.
        
        Example:
            >>> parser = PDFStatementParser("statements/chase.pdf")
            >>> txns, meta = parser.parse()
            >>> print(f"Found {len(txns)} transactions")
            >>> print(f"Period: {meta['statement_period']}")
        """
        transactions = []
        metadata = {"statement_period": None, "account_number": None}
        
        try:
            with pdfplumber.open(self.file_path) as pdf:
                # Extract metadata from first page
                metadata.update(self.extract_metadata(pdf))
                
                # Try table-based extraction first (most common for bank statements)
                print(f"[PDF Parser] 📄 Scanning {len(pdf.pages)} pages for statement tables...")
                transactions, table_metadata = self._extract_from_tables(pdf)
                metadata.update(table_metadata)
                
                if transactions:
                    print(f"[PDF Parser] ✅ Found {len(transactions)} transactions in tables")
                    return transactions, metadata
                
                print(f"[PDF Parser] ⚠️  No table found, trying text extraction...")
                # If no transactions found via tables, try text extraction (fallback)
                transactions, text_metadata = self._extract_from_text(pdf)
                metadata.update(text_metadata)
                
                if transactions:
                    print(f"[PDF Parser] ✅ Found {len(transactions)} transactions in text")
                    return transactions, metadata
                
                # If still nothing, provide helpful error message
                print(f"[PDF Parser] ❌ Could not extract any transactions")
                self._provide_helpful_error_message(pdf)
        
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
        
        return transactions, metadata
    
    def _provide_helpful_error_message(self, pdf):
        """
        Analyze the PDF and provide helpful suggestions for why extraction failed.
        """
        # Check if PDF is scanned/image-based
        first_page = pdf.pages[0] if pdf.pages else None
        if not first_page:
            raise ValueError("PDF appears to be empty")
        
        text = first_page.extract_text() or ""
        has_text = len(text.strip()) > 100
        
        if not has_text:
            raise ValueError(
                "This PDF appears to be scanned or image-based (no extractable text). "
                "Try exporting as CSV/Excel from your bank's website instead, or use a PDF with text content."
            )
        
        # Check if it's a non-English PDF
        if all(ord(c) > 127 for c in text.split()[0] if c.isprintable()):
            raise ValueError(
                "PDF may be in a non-English language. "
                "Please export a statement in English or CSV format from your bank."
            )
        
        # Check if it might be an invoice/bill instead of bank statement
        if any(word in text.lower() for word in ['invoice', 'receipt', 'bill', 'payment confirmation']):
            raise ValueError(
                "This appears to be an invoice or receipt, not a bank statement. "
                "Please upload a bank statement (checking, savings, or credit card statement)."
            )
        
        # Generic error with suggestions
        raise ValueError(
            "Could not extract transactions from this PDF format. "
            "This might be due to: "
            "1) Unusual PDF layout or formatting "
            "2) Handwritten or heavily formatted document "
            "3) Non-standard bank format\n"
            "Try exporting as CSV/Excel from your bank's website instead for better results."
        )
    
    def _extract_from_tables(self, pdf) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Extract transactions from tables in PDF.
        
        This is the primary method - most bank statements have formatted tables.
        Handles various table formats including Indian bank statements.
        """
        transactions = []
        metadata = {}
        
        for page_num, page in enumerate(pdf.pages, start=1):
            # Extract all tables on this page
            tables = page.extract_tables()
            
            if not tables:
                continue
            
            for table_idx, table in enumerate(tables):
                # Each table might be a transaction table
                rows = self._parse_table_rows(table, page_num)
                
                # If we found transactions in this table, it's likely the transaction table
                if rows:
                    print(f"[PDF Parser] Found table on page {page_num} (table #{table_idx}) with {len(rows)} rows")
                
                transactions.extend(rows)
        
        return transactions, metadata
    
    def _extract_from_text(self, pdf) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Extract transactions from text lines (fallback for semi-structured PDFs).
        
        This is critical for bank PDFs that don't use tables. Tests multiple patterns:
        1. Standard format: DATE | MERCHANT | AMOUNT | BALANCE
        2. Running balance: DATE | MERCHANT | DEBIT | CREDIT | BALANCE
        3. Simple format: DATE | MERCHANT | AMOUNT
        4. Indian bank format: DD/MM/YYYY | Description | Amount | Balance
        5. Format with symbols: 15-Mar | Shop Name | ₹1,234.56
        """
        transactions = []
        metadata = {}
        
        all_lines = []
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if not text:
                continue
            for line in text.split('\n'):
                all_lines.append((line, page_num))
        
        # Try multiple extraction strategies
        # Strategy 1: Date | Merchant | Amount | Balance (most common)
        transactions = self._extract_date_merchant_amount(all_lines)
        if transactions:
            return transactions, metadata
        
        # Strategy 2: Date | Description | Debit | Credit | Balance (running balance format)
        transactions = self._extract_debit_credit_format(all_lines)
        if transactions:
            return transactions, metadata
        
        # Strategy 3: Simpler formats with less strict parsing
        transactions = self._extract_flexible_format(all_lines)
        if transactions:
            return transactions, metadata
        
        return transactions, metadata
    
    def _extract_date_merchant_amount(self, lines: List[Tuple[str, int]]) -> List[Dict[str, Any]]:
        """
        Extract from format: DATE | MERCHANT | AMOUNT | [BALANCE]
        
        Common patterns:
        01/15/2024  STARBUCKS COFFEE        42.99      2500.00
        01-15-2024  Amazon Purchase      -14.99
        15/01/2024  RETAILER NAME          1234.56
        """
        transactions = []
        
        # Multiple date patterns to try
        patterns = [
            # Pattern 1: MM/DD/YYYY or DD/MM/YYYY with spaces/tabs, merchant, amount
            re.compile(
                r'^\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})\s+([A-Za-z0-9\s#\.\,\-\_\&]*?)\s+([\d,\.]+)\s*$',
                re.MULTILINE
            ),
            # Pattern 2: Similar but with rupee symbol or parens for negatives
            re.compile(
                r'^\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})\s+([A-Za-z0-9\s#\.\,\-\_\&]*?)\s+[\(₹\$]?([\d,\.]+)[\)]*\s*$',
                re.MULTILINE
            ),
            # Pattern 3: Date | 2-col format with running balance
            re.compile(
                r'^\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})\s+(.{10,50}?)\s+([\d,\.]+)\s+([\d,\.]+)\s*$',
                re.MULTILINE
            ),
        ]
        
        for pattern in patterns:
            for line, page_num in lines:
                # Skip headers and empty lines
                if not line.strip() or any(h in line.lower() for h in ['date', 'transaction', 'posted', 'total']):
                    continue
                
                match = pattern.search(line)
                if match:
                    try:
                        groups = match.groups()
                        date_str = groups[0].strip()
                        merchant = groups[1].strip()
                        amount = groups[2].strip()
                        
                        # Skip if merchant looks like a header
                        if any(h in merchant.lower() for h in ['transaction', 'date', 'balance', 'total']):
                            continue
                        
                        # Clean merchant text (remove extra spaces, special chars at edges)
                        merchant = re.sub(r'\s+', ' ', merchant).strip()
                        if len(merchant) > 3:  # Must be meaningful merchant name
                            transactions.append({
                                "date": date_str,
                                "merchant": merchant,
                                "amount": amount,
                                "balance": groups[3].strip() if len(groups) > 3 else None,
                                "raw_line": line,
                                "source_page": page_num,
                            })
                    except (ValueError, IndexError):
                        continue
        
        return transactions
    
    def _extract_debit_credit_format(self, lines: List[Tuple[str, int]]) -> List[Dict[str, Any]]:
        """
        Extract from running balance format with separate debit/credit columns.
        
        Common pattern:
        01/15/2024  STARBUCKS         42.99       -          2500.00
        01/15/2024  BANK DEPOSIT      -           500.00     3000.00
        """
        transactions = []
        
        # Pattern: Date | Merchant | Debit | Credit | Balance
        pattern = re.compile(
            r'^\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})\s+'  # Date
            r'([A-Za-z0-9\s#\.\,\-\_\&]{8,40}?)\s+'  # Merchant (8-40 chars)
            r'([\d,\.]+|\s+\-\s+)\s+'  # Debit or dash
            r'([\d,\.]+|\s+\-\s+)\s+'  # Credit or dash
            r'([\d,\.]+)\s*$',  # Balance
            re.MULTILINE
        )
        
        for line, page_num in lines:
            if not line.strip() or any(h in line.lower() for h in ['date', 'transaction', 'debit', 'credit']):
                continue
            
            match = pattern.search(line)
            if match:
                try:
                    date_str, merchant, debit, credit, balance = match.groups()
                    merchant = merchant.strip()
                    
                    if len(merchant) > 3:
                        # Determine which amount to use
                        amount = None
                        direction = "debit"
                        
                        debit = debit.strip()
                        credit = credit.strip()
                        
                        if debit and debit != '-':
                            amount = debit.replace(' ', '')
                            direction = "debit"
                        elif credit and credit != '-':
                            amount = credit.replace(' ', '')
                            direction = "credit"
                        
                        if amount:
                            transactions.append({
                                "date": date_str,
                                "merchant": merchant,
                                "amount": amount,
                                "direction": direction,
                                "balance": balance.strip(),
                                "raw_line": line,
                                "source_page": page_num,
                            })
                except (ValueError, IndexError):
                    continue
        
        return transactions
    
    def _extract_flexible_format(self, lines: List[Tuple[str, int]]) -> List[Dict[str, Any]]:
        """
        Extract using flexible parsing - very lenient pattern matching.
        
        Looks for lines with: date-like | text | number pattern
        Even if format doesn't perfectly match, try to extract what we can.
        """
        transactions = []
        
        date_pattern = re.compile(r'\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4}')
        amount_pattern = re.compile(r'₹?[\d,]+\.?\d*')
        
        for line, page_num in lines:
            line = line.strip()
            
            # Skip headers, empty lines, totals
            if not line or len(line) < 10:
                continue
            if any(h in line.lower() for h in ['date', 'transaction', 'total', 'balance', 'amount', 'opening', 'closing']):
                continue
            
            # Must have a date
            date_match = date_pattern.search(line)
            if not date_match:
                continue
            
            date_str = date_match.group(0)
            
            # Find amounts in the line
            amounts = amount_pattern.findall(line)
            if not amounts:
                continue
            
            # Use the last (or most likely) amount as transaction amount
            amount = amounts[-1]
            
            # Extract merchant from between date and amount
            before_amount = line[:line.rfind(amount)]
            merchant_text = before_amount.replace(date_str, '').strip()
            # Remove leading/trailing special chars
            merchant_text = re.sub(r'^[\s\|,\-\.]+|[\s\|,\-\.]+$', '', merchant_text)
            
            if len(merchant_text) > 2:
                transactions.append({
                    "date": date_str,
                    "merchant": merchant_text,
                    "amount": amount,
                    "raw_line": line,
                    "source_page": page_num,
                })
        
        return transactions
    
    def _parse_table_rows(self, table: List[List[str]], page_num: int) -> List[Dict[str, Any]]:
        """
        Parse rows from extracted table.
        
        Handles common bank statement table formats:
        - Header row detection (skips headers like "Date", "Transaction", "Amount")
        - Column alignment (date, description, amount, balance)
        - Multi-line transactions (merchant spans multiple rows)
        """
        transactions = []
        
        # Skip first row if it's a header
        data_rows = table[1:] if len(table) > 1 else table
        
        for row in data_rows:
            # Skip header-like rows and empty rows
            if not row or len(row) < 2:
                continue
            
            # Skip rows that look like headers (contain words like "Date" or "Transaction")
            if any(header in str(row[0]).lower() for header in ["date", "transaction", "posted"]):
                continue
            
            # Parse this row as a transaction
            transaction = self._parse_transaction_row(row, page_num)
            if transaction:
                transactions.append(transaction)
        
        return transactions
    
    def _parse_transaction_row(self, row: List[str], page_num: int) -> Optional[Dict[str, Any]]:
        """
        Parse single table row into transaction dict.
        
        Handles Indian bank format (IDFC, HDFC, etc):
        [Transaction Date, Value Date, Particulars, Cheque No, Debit, Credit, Balance]
        Example:
        ['28-Feb-2025', '28-Feb-2025', 'MONTHLY SAVINGS\nINTEREST', '', '', '169.00', '73,315.07']
        
        Also handles US formats:
        [01/15/2024, STARBUCKS #1234, 42.99, 2500.00]
        """
        try:
            # DON'T remove empty strings - keep column structure intact!
            # Just clean up the cells
            cleaned_row = []
            for cell in row:
                if cell is None:
                    cleaned_row.append("")
                else:
                    cell_str = str(cell).strip()
                    # Remove newlines from multi-line cells but keep the text
                    cell_str = " ".join(cell_str.split())
                    cleaned_row.append(cell_str)
            
            row = cleaned_row
            
            if len(row) < 2:
                return None
            
            # Strategy 1: Try Indian bank format (7 columns)
            # [Transaction Date, Value Date, Particulars, Cheque No, Debit, Credit, Balance]
            if len(row) >= 7:
                txn_date = row[0]
                particulars = row[2]
                debit_str = row[4]
                credit_str = row[5]
                balance_str = row[6] if len(row) > 6 else None
                
                # Check if row[0] looks like a date
                if self._looks_like_date(txn_date) and (debit_str or credit_str):
                    # At least one of debit or credit should exist
                    if particulars and len(particulars) > 2:  # Must have meaningful particulars
                        amount = debit_str if debit_str else credit_str
                        return {
                            "date": txn_date,
                            "merchant": particulars,
                            "amount": amount,
                            "debit": debit_str if debit_str else None,
                            "credit": credit_str if credit_str else None,
                            "balance": balance_str,
                            "source_page": page_num,
                        }
            
            # Strategy 2: Try simpler format (4+ columns)
            # [Date, Description, Amount, Balance]
            if len(row) >= 3:
                # Find date and first amount
                date_col = None
                amount_col = None
                
                for i, cell in enumerate(row):
                    if date_col is None and self._looks_like_date(cell):
                        date_col = i
                    elif date_col is not None and amount_col is None and self._looks_like_amount(cell):
                        amount_col = i
                        break
                
                if date_col is not None and amount_col is not None and date_col < amount_col:
                    date_str = row[date_col]
                    # Everything between date and amount is merchant
                    merchant_parts = row[date_col + 1:amount_col]
                    merchant = " ".join([p for p in merchant_parts if p]).strip()
                    amount = row[amount_col]
                    
                    if merchant and len(merchant) > 2:
                        return {
                            "date": date_str,
                            "merchant": merchant,
                            "amount": amount,
                            "source_page": page_num,
                        }
            
            return None
        
        except Exception:
            return None
    
    def _looks_like_date(self, text: str) -> bool:
        """
        Check if text looks like a date.
        
        Handles:
        - MM/DD/YYYY, MM/DD/YY (US)
        - DD/MM/YYYY, DD/MM/YY (EU/India)
        - YYYY-MM-DD (ISO)
        - DD-Mon-YYYY, Mon DD, etc (Text - Indian bank format!)
        - DD.MM.YYYY (European)
        - DD-Mmm-YY (IDFC format)
        """
        # Common formats: MM/DD/YYYY, DD/MM/YYYY, YYYY-MM-DD, Mon DD, etc.
        date_pattern = re.compile(
            r'(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})|'  # Numeric dates (all formats)
            r'(\d{1,2}[\s\-](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s\-]?\d{2,4})|'  # DD-Mon-YYYY or DD Mon YYYY or DD-Mon-YY
            r'(\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec))|'  # Text dates: DD Mon
            r'(\d{4}[/\-]\d{1,2}[/\-]\d{1,2})|'  # ISO dates: YYYY-MM-DD
            r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2})',  # Mon DD format
            re.IGNORECASE
        )
        return bool(date_pattern.search(text))
    
    def _looks_like_amount(self, text: str) -> bool:
        """
        Check if text looks like a currency amount.
        
        Handles:
        - $1,234.56, 1,234.56, 1234.56
        - ₹1,23,456.00 (Indian Lakhs format)
        - (1234.56) for negative
        - EUR, GBP, INR symbols
        - Indian comma format: 12,34,567
        """
        amount_pattern = re.compile(
            r'[\$\€\£\¥\₹\(]?'  # Optional currency symbol
            r'[\d,]+'  # Numbers and commas
            r'\.?\d*'  # Optional decimal
            r'[\)]?'  # Optional closing paren
        )
        
        text = text.strip()
        
        # Must start with currency symbol, digit, or paren
        if not text or text[0] not in '$€£¥₹0123456789(':
            return False
        
        # Check if it matches amount pattern
        if not amount_pattern.fullmatch(text):
            return False
        
        # Must have at least 1-2 digits
        digits = re.findall(r'\d', text)
        return len(digits) >= 1
        
    
    def extract_metadata(self, pdf) -> Dict[str, Any]:
        """
        Extract statement metadata from first page.
        
        Looks for: statement period, account number, starting balance, etc.
        """
        first_page_text = pdf.pages[0].extract_text() if pdf.pages else ""
        
        metadata = {
            "statement_period": None,
            "account_number": None,
            "starting_balance": None,
            "ending_balance": None,
        }
        
        # Try to find date range (e.g., "January 1 - January 31, 2024")
        date_range_pattern = re.compile(
            r'(?:Statement|Period).*?(\w+\s+\d+)\s*[-–]\s*(\w+\s+\d+,?\s+\d{4})',
            re.IGNORECASE
        )
        match = date_range_pattern.search(first_page_text)
        if match:
            metadata["statement_period"] = f"{match.group(1)} - {match.group(2)}"
        
        # Try to find account number
        account_pattern = re.compile(r'Account\s*(?:Number|#)?[\s:]*(\*+\d+|\d+)', re.IGNORECASE)
        match = account_pattern.search(first_page_text)
        if match:
            metadata["account_number"] = match.group(1)
        
        return metadata


def parse_pdf_statement(file_path: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Convenience function to parse a PDF statement.
    
    Args:
        file_path: Path to PDF file
    
    Returns:
        Tuple of (transactions, metadata)
    
    Example:
        >>> txns, meta = parse_pdf_statement("statements/chase.pdf")
        >>> print(f"Found {len(txns)} transactions")
    """
    parser = PDFStatementParser(file_path)
    return parser.parse()
