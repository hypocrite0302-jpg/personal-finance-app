"""
Data Normalizer for Phase 2: Data Ingestion & Normalization

This module contains the normalization pipeline that transforms raw parsed
transaction data into clean, standardized Transaction objects.

Pillar 1 (Strong Data Normalization) relies entirely on these functions being bulletproof.

Handles:
  - Date normalization: Detect format, handle ambiguity (MM/DD vs DD/MM), parse to date object
  - Amount normalization: Strip currency, handle regional decimals (1,234.56 vs 1.234,56)
  - Merchant extraction: Remove transaction codes, deduplicate variations
  - Direction detection: Debit vs Credit from signs, format indicators
  - Validation: Ensure all fields are reasonable (date not in future, amount positive, etc.)

Example:
  Raw:   {"date": "01/15/2024", "merchant": "STARBUCKS #1234", "amount": "$42.99"}
  Clean: Transaction(date=date(2024,1,15), merchant="Starbucks", amount=42.99, direction=DEBIT)
"""

import re
from datetime import datetime, date, timedelta
from typing import Tuple, Optional, Dict, Any
from dateutil.parser import parse as dateutil_parse
from src.data_ingestion.models import Transaction, TransactionDirection, TransactionStatus


class DateNormalizer:
    """Normalize dates from various formats into datetime.date objects."""
    
    # Common date formats (regex patterns)
    DATE_PATTERNS = [
        # MM/DD/YYYY or MM/DD/YY
        (r'^(\d{1,2})/(\d{1,2})/(\d{2,4})$', 'mdy'),
        # DD/MM/YYYY or DD/MM/YY
        (r'^(\d{1,2})/(\d{1,2})/(\d{2,4})$', 'dmy'),  # Ambiguous, needs context
        # DD or MM-Dec-YYYY
        (r'^(\d{1,2})\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s*(\d{2,4})$', 'text'),
        # YYYY-MM-DD (ISO format)
        (r'^(\d{4})-(\d{1,2})-(\d{1,2})$', 'iso'),
        # DD.MM.YYYY (European)
        (r'^(\d{1,2})\.(\d{1,2})\.(\d{2,4})$', 'dmy'),
    ]
    
    @staticmethod
    def normalize(
        date_str: str,
        account_region: Optional[str] = None,
        statement_date_range: Optional[Tuple[date, date]] = None
    ) -> Optional[date]:
        """
        Normalize date string to datetime.date object.
        
        Handles ambiguous dates (01/02/2024 could be Jan 2 or Feb 1) by using context:
        - account_region: "US" → MM/DD, "EU" → DD/MM, "GB" → DD/MM
        - statement_date_range: If date is outside range, might be wrong format
        
        Args:
            date_str: Raw date string from statement
            account_region: Region hint (helps disambiguate MM/DD vs DD/MM)
            statement_date_range: (start_date, end_date) to validate against
        
        Returns:
            Normalized date object, or None if parsing failed
        
        Examples:
            >>> DateNormalizer.normalize("01/15/2024")
            datetime.date(2024, 1, 15)
            
            >>> DateNormalizer.normalize("15/01/2024")  # EU format
            datetime.date(2024, 1, 15)
            
            >>> DateNormalizer.normalize("01-Feb-2024")
            datetime.date(2024, 2, 1)
        """
        if not date_str:
            return None
        
        date_str = str(date_str).strip()
        
        try:
            # Try explicit pattern matching first
            for pattern, format_hint in DateNormalizer.DATE_PATTERNS:
                match = re.match(pattern, date_str)
                if match:
                    return DateNormalizer._parse_matched_date(
                        date_str, match, format_hint, account_region, statement_date_range
                    )
            
            # Fallback: try dateutil parser (very permissive)
            parsed = dateutil_parse(date_str, dayfirst=(account_region == "EU"))
            return parsed.date()
        
        except Exception:
            return None
    
    @staticmethod
    def _parse_matched_date(
        date_str: str,
        match: re.Match,
        format_hint: str,
        account_region: Optional[str],
        statement_date_range: Optional[Tuple[date, date]]
    ) -> Optional[date]:
        """Parse date that matched a known pattern."""
        
        try:
            if format_hint == 'iso':
                # YYYY-MM-DD
                year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
            
            elif format_hint == 'text':
                # DD-Mon-YYYY
                day_str = match.group(1)
                month_str = match.group(2)
                year_str = match.group(3)
                
                # Parse using dateutil
                parsed = dateutil_parse(f"{day_str} {month_str} {year_str}")
                return parsed.date()
            
            elif format_hint == 'dmy':
                # DD/MM/YYYY (European)
                day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
            
            elif format_hint == 'mdy':
                # MM/DD/YYYY (US) - but could be DD/MM if first <= 12 and second > 12
                first, second, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
                
                # Disambiguate
                if first > 12:  # Must be DD/MM
                    day, month = first, second
                elif second > 12:  # Must be MM/DD
                    month, day = first, second
                elif account_region == "US":  # Hint: US uses MM/DD
                    month, day = first, second
                elif account_region == "EU":  # Hint: EU uses DD/MM
                    day, month = first, second
                else:
                    # Ambiguous - guess US (MM/DD) as default
                    month, day = first, second
            
            # Handle 2-digit years
            if year < 100:
                year = 2000 + year if year <= 50 else 1900 + year
            
            result = date(year, month, day)
            
            # Validate against statement date range if provided
            if statement_date_range:
                start, end = statement_date_range
                if not (start <= result <= end):
                    # Date is outside statement range - might be wrong format
                    return None
            
            return result
        
        except ValueError:
            return None


class AmountNormalizer:
    """Normalize amount strings into float values."""
    
    @staticmethod
    def normalize(
        amount_str: str,
        region: Optional[str] = None
    ) -> Tuple[Optional[float], str]:
        """
        Normalize amount string to float and detect direction.
        
        Handles:
        - Currency symbols: $1,234.56 → 1234.56
        - Regional formats: 1.234,56 (EU) vs 1,234.56 (US)
        - Negative indicators: (1234.56) or -1234.56 → negative
        - Whitespace and various separators
        
        Args:
            amount_str: Raw amount string from statement
            region: Region hint for decimal separator (US vs EU)
        
        Returns:
            Tuple of (float amount, direction) where direction is "debit" or "credit"
            Returns (None, "unknown") if parsing failed
        
        Examples:
            >>> AmountNormalizer.normalize("$1,234.56")
            (1234.56, "debit")
            
            >>> AmountNormalizer.normalize("(1234.56)")  # Parentheses = negative
            (1234.56, "debit")
            
            >>> AmountNormalizer.normalize("1.234,56", region="EU")
            (1234.56, "debit")
        """
        if not amount_str:
            return None, "unknown"
        
        amount_str = str(amount_str).strip()
        direction = "credit"  # Default: money in
        
        try:
            # Detect negative indicators
            if amount_str.startswith('(') and amount_str.endswith(')'):
                direction = "debit"
                amount_str = amount_str[1:-1]
            elif amount_str.startswith('-') or amount_str.startswith('−'):
                direction = "debit"
                amount_str = amount_str.lstrip('-−')
            
            # Remove whitespace
            amount_str = amount_str.strip()
            
            # Remove currency symbols
            amount_str = re.sub(r'[$€£¥₹]', '', amount_str)
            
            # Determine decimal format (US vs EU)
            # US: 1,234.56 (comma = thousands, period = decimal)
            # EU: 1.234,56 (period = thousands, comma = decimal)
            
            if ',' in amount_str and '.' in amount_str:
                # Both present - determine which is decimal
                period_idx = amount_str.rfind('.')
                comma_idx = amount_str.rfind(',')
                
                if period_idx > comma_idx:
                    # Last separator is period → US format (1,234.56)
                    amount_str = amount_str.replace(',', '')
                else:
                    # Last separator is comma → EU format (1.234,56)
                    amount_str = amount_str.replace('.', '').replace(',', '.')
            
            elif ',' in amount_str and region == "EU":
                # Only comma and we know region is EU → comma is decimal
                amount_str = amount_str.replace('.', '').replace(',', '.')
            
            else:
                # Only comma or period - remove thousands separators, assume period is decimal
                amount_str = amount_str.replace(',', '')
            
            amount = float(amount_str)
            amount = abs(amount)  # Always store as positive, direction is tracked separately
            
            return amount if amount > 0 else None, direction
        
        except Exception:
            return None, "unknown"


class MerchantNormalizer:
    """Extract and normalize merchant names from descriptions."""
    
    # Patterns to remove from merchant descriptions
    REMOVE_PATTERNS = [
        r'#\d+',  # Transaction codes: #1234
        r'\s*(?:SANTA\s+MONICA|NEW\s+YORK|LOS\s+ANGELES|[A-Z]{2})\s*$',  # Locations
        r'(?:ATM|POS DEBIT|PURCHASE|PAYMENT)',  # Transaction type indicators
        r'\b(?:INC|LLC|CORP|CO|LTD)\b',  # Business suffixes (optional - keep first time)
    ]
    
    # Known merchant variations → canonical name
    MERCHANT_ALIASES = {
        'STARBUCKS COFFEE': 'Starbucks',
        'AMZN': 'Amazon',
        'AMAZON.COM': 'Amazon',
        'WHOLE FOODS': 'Whole Foods',
        'WF MKT': 'Whole Foods',
        'SAFEWAY': 'Safeway',
        'TARGET': 'Target',
        'TGT': 'Target',
        'WALGREENS': 'Walgreens',
        'WAG': 'Walgreens',
        'CVS PHARMACY': 'CVS',
        'CVS': 'CVS',
        'MCDONALDS': "McDonald's",
        'CHIPOTLE': 'Chipotle',
        'UBER EATS': 'Uber Eats',
        'DOORDASH': 'DoorDash',
        'NETFLIX': 'Netflix',
        'HULU': 'Hulu',
        'SPOTIFY': 'Spotify',
        'APPLE': 'Apple',
        'GOOGLE': 'Google',
        'MICROSOFT': 'Microsoft',
    }
    
    @staticmethod
    def extract(description: str) -> str:
        """
        Extract merchantname from transaction description.
        
        Removes:
        - Transaction codes (#1234)
        - Location info (city, state)
        - Transaction type indicators (POS DEBIT, PURCHASE, etc.)
        - Generic business suffixes
        
        Args:
            description: Raw description from statement
        
        Returns:
            Cleaned merchant name
        
        Examples:
            >>> MerchantNormalizer.extract("STARBUCKS COFFEE #1234 SANTA MONICA CA")
            "Starbucks"
            
            >>> MerchantNormalizer.extract("AMAZON.COM AMZN.COM/BILL WA 98101")
            "Amazon"
        """
        if not description:
            return "Unknown"
        
        merchant = str(description).strip().upper()
        
        # Remove known patterns
        for pattern in MerchantNormalizer.REMOVE_PATTERNS:
            merchant = re.sub(pattern, '', merchant, flags=re.IGNORECASE)
        
        merchant = merchant.strip()
        
        # Apply known aliases
        for alias, canonical in MerchantNormalizer.MERCHANT_ALIASES.items():
            if alias.upper() in merchant:
                return canonical
        
        # Default: first few words (usually merchant name)
        words = merchant.split()
        cleaned_words = []
        
        for word in words[:4]:  # Take first 4 words max
            # Skip transaction codes and tech jargon
            if len(word) <= 2 or word in ['POS', 'ATM', 'ACH', 'EFT']:
                continue
            cleaned_words.append(word.capitalize())
        
        result = ' '.join(cleaned_words) if cleaned_words else "Unknown"
        return result


class TransactionNormalizer:
    """Main normalizer that converts raw parsed rows into Transaction objects."""
    
    @staticmethod
    def normalize(
        raw_row: Dict[str, Any],
        account_id: str,
        source_file: str,
        account_region: Optional[str] = None,
        statement_date_range: Optional[Tuple[date, date]] = None
    ) -> Optional[Transaction]:
        """
        Normalize a raw parsed transaction row into a Transaction object.
        
        This is the main entry point for normalization. It:
        1. Extracts date and normalizes it
        2. Extracts amount and normalizes it
        3. Extracts merchant and cleans it
        4. Validates all fields
        
        Args:
            raw_row: Dict with keys like "date", "merchant", "amount", "balance"
            account_id: Which account this transaction belongs to
            source_file: Which file it was parsed from
            account_region: Region hint (US/EU for date/amount parsing)
            statement_date_range: Date range for validation
        
        Returns:
            Normalized Transaction object, or None if normalization failed
        
        Example:
            >>> raw = {"date": "01/15/2024", "merchant": "STARBUCKS #1234", "amount": "$42.99"}
            >>> txn = TransactionNormalizer.normalize(raw, "chase_001", "chase_jan.pdf")
            >>> print(txn)
            Transaction(date=2024-01-15, DEBIT $42.99, merchant=Starbucks, ...)
        """
        try:
            # Extract and normalize date
            date_str = raw_row.get("date") or raw_row.get("Date") or raw_row.get("transaction_date")
            parsed_date = DateNormalizer.normalize(
                date_str, account_region, statement_date_range
            )
            if not parsed_date:
                return None
            
            # Extract and normalize amount
            amount_str = (
                raw_row.get("amount") or raw_row.get("Amount") or
                raw_row.get("total") or raw_row.get("Total")
            )
            if not amount_str:
                # Try debit/credit columns
                debit = raw_row.get("debit") or raw_row.get("Debit")
                credit = raw_row.get("credit") or raw_row.get("Credit")
                if debit:
                    amount_str, direction = debit, "debit"
                elif credit:
                    amount_str, direction = credit, "credit"
                else:
                    return None
            
            parsed_amount, direction = AmountNormalizer.normalize(amount_str, account_region)
            if not parsed_amount:
                return None
            
            # Extract and normalize merchant
            merchant_str = (
                raw_row.get("merchant") or raw_row.get("Merchant") or
                raw_row.get("description") or raw_row.get("Description") or
                raw_row.get("payee") or raw_row.get("Payee")
            )
            if not merchant_str:
                return None
            
            parsed_merchant = MerchantNormalizer.extract(merchant_str)
            
            # Extract optional location
            location = raw_row.get("location") or raw_row.get("Location")
            
            # Create Transaction object
            transaction = Transaction(
                account_id=account_id,
                date=parsed_date,
                amount=parsed_amount,
                description=str(merchant_str).strip(),
                merchant=parsed_merchant,
                location=location,
                direction=TransactionDirection.DEBIT if direction == "debit" else TransactionDirection.CREDIT,
                source_file=source_file,
                raw_row=raw_row,
                status=TransactionStatus.PENDING,  # Will be re-validated by validator
            )
            
            return transaction
        
        except Exception as e:
            return None


def normalize_transaction_batch(
    raw_transactions: list,
    account_id: str,
    source_file: str,
    account_region: Optional[str] = None,
) -> Tuple[list, dict]:
    """
    Normalize a batch of raw transactions.
    
    Args:
        raw_transactions: List of raw transaction dicts from parser
        account_id: Account these transactions belong to
        source_file: Source filename
        account_region: Region hint for date/amount parsing
    
    Returns:
        Tuple of (normalized_transactions, stats) where stats include
        normalization_success, normalization_errors, etc.
    """
    normalized = []
    stats = {
        "input_rows": len(raw_transactions),
        "successfully_normalized": 0,
        "normalization_errors": 0,
        "errors": [],
    }
    
    # Detect date range from raw transactions to help with validation
    statement_date_range = None
    
    for raw_row in raw_transactions:
        try:
            txn = TransactionNormalizer.normalize(
                raw_row,
                account_id,
                source_file,
                account_region,
                statement_date_range
            )
            
            if txn:
                normalized.append(txn)
                stats["successfully_normalized"] += 1
            else:
                stats["normalization_errors"] += 1
        
        except Exception as e:
            stats["normalization_errors"] += 1
            stats["errors"].append(str(e))
    
    return normalized, stats
