"""
Upload Statements Page - Streamlit UI for Phase 2

This page handles:
1. File upload (PDF, Excel, CSV)
2. Account selection (which account is this statement for?)
3. Region selection (US or EU date format hint)
4. Real-time parsing display
5. Import report showing results
6. Preview of parsed transactions
7. Import confirmation to database

Integration: Uses src.data_ingestion.pipeline.process_statement_file
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import tempfile
from datetime import date
import traceback

from src.database import get_session
from src.database import Account, Transaction as DBTransaction
from src.data_ingestion import (
    process_statement_file,
    TransactionStatus,
)
from src.ui.components import (
    create_empty_state,
    create_status_badge,
    create_feature_card,
    create_two_column_grid,
)
from src.ui.theme import (
    styled_title,
    styled_subtitle,
    styled_alert,
    styled_section_divider,
    get_message,
    COLORS,
)


def render_upload_page():
    """Render the upload statements page."""
    
    # Page header
    styled_title("📁 Upload Bank Statements", emoji="📁")
    styled_subtitle(
        "Import transactions from your bank. Supports PDF, Excel (.xlsx), and CSV files."
    )
    
    st.markdown("---")
    
    # Create tabs for different sections
    tab1, tab2 = st.tabs(["📤 Upload & Parse", "📖 Instructions"])
    
    with tab1:
        render_upload_section()
    
    with tab2:
        render_instructions_section()


def render_upload_section():
    """Main upload and parsing section."""
    
    # Step 1: Account selection
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']}; margin-top: 0;'>Step 1: Select Account</h3>", unsafe_allow_html=True)
    
    # Get existing accounts
    session = get_session()
    accounts = session.query(Account).all()
    session.close()
    
    if not accounts:
        styled_alert(
            "⚠️ No accounts found. Please create an account first in Settings.",
            "warning"
        )
        return
    
    account_options = {f"{acc.account_name} ({acc.account_type})" : acc.id for acc in accounts}
    selected_account_display = st.selectbox(
        "Which account is this statement for?",
        list(account_options.keys()),
        key="upload_account_selector"
    )
    selected_account_id = account_options[selected_account_display]
    
    # Step 2: Region selection
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>Step 2: Select Date Format Region</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        region_hint = st.radio(
            "Which region's date format? (helps parse ambiguous dates)",
            ["🇺🇸 US (MM/DD/YYYY)", "🇪🇺 EU (DD/MM/YYYY)"],
            index=0,
            key="upload_region_selector"
        )
        region = "US" if region_hint.startswith("🇺🇸") else "EU"
    
    with col2:
        st.info(
            "💡 **Example:**\n"
            "- US: 01/15/2024 = Jan 15\n"
            "- EU: 15/01/2024 = Jan 15"
        )
    
    # Step 3: File upload
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>Step 3: Upload Statement File</h3>", unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose a statement file (PDF, Excel, or CSV)",
        type=["pdf", "xlsx", "xls", "csv"],
        key="upload_file_uploader",
        help="Bank statement export from your bank's website"
    )
    
    if uploaded_file is not None:
        render_file_processing(
            uploaded_file,
            selected_account_id,
            region
        )


def render_file_processing(uploaded_file, account_id, region: str):
    """Process and display uploaded file."""
    
    # Save uploaded file to temp location
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir) / uploaded_file.name
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Process file with Phase 2 pipeline
        st.markdown("---")
        st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>Processing File...</h3>", unsafe_allow_html=True)
        
        # Spinner while processing
        with st.spinner("🔄 Parsing statement and normalizing transactions..."):
            try:
                transactions, report = process_statement_file(
                    str(temp_path),
                    f"account_{account_id}",
                    account_region=region,
                    skip_duplicate_check=False
                )
                
            except Exception as e:
                styled_alert(
                    f"❌ Error processing file: {str(e)}",
                    "error"
                )
                with st.expander("📋 Technical Details"):
                    st.code(traceback.format_exc())
                return
        
        # Display import report
        render_import_report(report, transactions, account_id)


def render_import_report(report, transactions, account_id):
    """Display comprehensive import report."""
    
    st.markdown("---")
    styled_section_divider("Import Summary")
    
    # Summary cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "✓ Rows Parsed",
            report.total_rows_parsed,
            delta=None
        )
    
    with col2:
        st.metric(
            "✅ Valid",
            report.total_transactions_valid,
            delta=f"+{report.total_transactions_valid}"
        )
    
    with col3:
        st.metric(
            "⚠️ Issues",
            report.problem_count,
            delta=None
        )
    
    with col4:
        st.metric(
            "✓ Success Rate",
            f"{report.success_rate:.1f}%",
            delta=None
        )
    
    # Details
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"**📅 Date Range**")
        if report.date_range_start:
            st.write(f"{report.date_range_start} → {report.date_range_end}")
        else:
            st.write("—")
        
        st.markdown(f"**💰 Total Amount**")
        st.write(f"${report.total_amount:,.2f}")
    
    with col2:
        st.markdown(f"**📊 Status Breakdown**")
        breakdown = f"""
- **Valid:** {report.total_transactions_valid} ✅
- **Errors:** {report.total_transactions_errors} ❌
- **Duplicates:** {report.total_transactions_duplicates} ⚠️
"""
        st.markdown(breakdown)
    
    st.markdown("---")
    
    # If there are issues, show them
    if report.total_transactions_errors > 0:
        with st.expander("🔍 Show Errors", expanded=True):
            st.warning("Some transactions had validation issues:")
            error_txns = [t for t in transactions if t.status == TransactionStatus.ERROR]
            for txn in error_txns[:10]:  # Show first 10
                st.write(f"- **{txn.date}:** {txn.merchant} - {', '.join(txn.validation_errors)}")
            if len(error_txns) > 10:
                st.write(f"... and {len(error_txns) - 10} more")
    
    if report.total_transactions_duplicates > 0:
        with st.expander("🔄 Show Potential Duplicates"):
            st.info("These transactions might already exist:")
            dup_txns = [t for t in transactions if t.status == TransactionStatus.DUPLICATE]
            for txn in dup_txns[:10]:  # Show first 10
                st.write(f"- **{txn.date}:** {txn.merchant} ${txn.amount}")
            if len(dup_txns) > 10:
                st.write(f"... and {len(dup_txns) - 10} more")
    
    st.markdown("---")
    styled_section_divider("Transaction Preview")
    
    # Show parsed transactions
    if transactions:
        # Prepare data for display
        display_data = []
        for txn in transactions[:20]:  # Show first 20
            display_data.append({
                "Date": str(txn.date),
                "Merchant": txn.merchant,
                "Amount": f"${txn.amount:.2f}",
                "Direction": "📤 OUT" if txn.direction.value == "debit" else "📥 IN",
                "Status": "✅" if txn.status == TransactionStatus.VALID else "⚠️"
            })
        
        df_display = pd.DataFrame(display_data)
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        if len(transactions) > 20:
            st.info(f"Showing 20 of {len(transactions)} transactions. Scroll right to see all columns.")
    else:
        create_empty_state(
            "No Valid Transactions",
            "All rows had errors or were duplicates. Check the error list above.",
            emoji="📭"
        )
    
    st.markdown("---")
    
    # Import to database
    if transactions and report.success_rate >= 80:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button(
                "✅ Import Valid Transactions to Database",
                key="import_button",
                use_container_width=True,
                type="primary"
            ):
                import_transactions_to_db(
                    [t for t in transactions if t.status == TransactionStatus.VALID],
                    account_id
                )
        
        with col2:
            if st.button(
                "📥 Import All (with warnings)",
                key="import_all_button",
                use_container_width=True
            ):
                import_transactions_to_db(transactions, account_id)
    
    elif transactions:
        styled_alert(
            "⚠️ Success rate is below 80%. Review errors before importing.",
            "warning"
        )
        if st.button("📥 Import Anyway", use_container_width=True):
            import_transactions_to_db(transactions, account_id)


def import_transactions_to_db(transactions, account_id):
    """Import transactions to database."""
    
    try:
        session = get_session()
        
        # Get account
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            st.error("Account not found")
            session.close()
            return
        
        # Add transactions
        count = 0
        for txn in transactions:
            try:
                db_txn = DBTransaction(
                    account_id=account.id,
                    date=txn.date,
                    amount=txn.amount,
                    description=txn.description,
                    merchant=txn.merchant,
                    category=None,  # Will be filled by Phase 3
                    direction=txn.direction.value,
                    source_file=txn.source_file,
                    ai_confidence_score=0.0,  # Will be filled by Phase 3
                )
                session.add(db_txn)
                count += 1
            except Exception as e:
                st.warning(f"Failed to add transaction: {str(e)}")
        
        session.commit()
        session.close()
        
        st.success(f"✅ Successfully imported {count} transactions to the database!")
        st.balloons()
        
        # Rerun to show updated dashboard
        st.rerun()
    
    except Exception as e:
        st.error(f"Error importing to database: {str(e)}")
        with st.expander("Technical Details"):
            st.code(traceback.format_exc())


def render_instructions_section():
    """Show instructions for uploading statements."""
    
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>How to Upload Your Statement</h3>", unsafe_allow_html=True)
    
    # Instructions
    create_feature_card(
        "Step 1: Export Your Statement",
        "Log into your bank's website and export your statement as **PDF**, **Excel** (.xlsx), or **CSV**. \n\n"
        "Most banks have a 'Download' or 'Export' button on the transaction history page.",
        emoji="📥"
    )
    
    create_feature_card(
        "Step 2: Select Your Account",
        "Choose which account this statement is for (Checking, Savings, Credit Card, etc.). "
        "The app will organize transactions by account.",
        emoji="🏦"
    )
    
    create_feature_card(
        "Step 3: Pick Your Date Format",
        "Choose **US** if your statement uses MM/DD/YYYY dates (Jan 15 = 01/15).\n\n"
        "Choose **EU** if your statement uses DD/MM/YYYY dates (Jan 15 = 15/01).",
        emoji="📅"
    )
    
    create_feature_card(
        "Step 4: Upload & Go!",
        "Upload your file. The app will automatically:\n\n"
        "✅ Parse transactions from any format\n"
        "✅ Clean merchant names\n"
        "✅ Detect and flag duplicates\n"
        "✅ Show you everything it found",
        emoji="🚀"
    )
    
    st.markdown("---")
    
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>Supported Formats</h3>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**📄 PDF**")
        st.write("Tables and text extraction. Multi-page statements supported.")
    
    with col2:
        st.markdown("**📊 Excel**")
        st.write("Auto-detects sheets and header rows. Handles merged cells.")
    
    with col3:
        st.markdown("**📋 CSV**")
        st.write("Any UTF-8 encoded file. Auto-detects column names.")
    
    st.markdown("---")
    
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>What Happens Next</h3>", unsafe_allow_html=True)
    
    st.markdown("""
    **1. Parsing** 🔄
       - Extracts raw transaction rows from your file
       - Handles tables, text, and various layouts
    
    **2. Normalization** 🧹
       - Cleans dates (detects format automatically)
       - Normalizes amounts (removes currency symbols, handles regional decimals)
       - Extracts merchant names (removes transaction codes, deduplicates)
    
    **3. Validation** ✓
       - Checks for errors (invalid dates, missing amounts, etc.)
       - Detects potential duplicates against existing data
       - Flags unusual transactions for review
    
    **4. Review** 👀
       - Shows you a preview of all parsed transactions
       - Displays any warnings or issues
       - Lets you confirm before importing to database
    
    **5. Import** 💾
       - Saves clean transactions to your local database
       - Ready for categorization in the next step
    """)
    
    st.markdown("---")
    
    st.markdown(f"<h3 style='color: {COLORS['accent_primary']};'>Tips & Tricks</h3>", unsafe_allow_html=True)
    
    with st.expander("💡 Best results with PDF statements"):
        st.markdown("""
        - Use statements directly from your bank (formatted PDFs work best)
        - Avoid screenshots or scanned images
        - If a PDF doesn't work, try exporting as CSV instead
        """)
    
    with st.expander("💡 Regional formats"):
        st.markdown("""
        - **US Banks:** Usually use MM/DD/YYYY and format amounts as $1,234.56
        - **EU Banks:** Usually use DD/MM/YYYY and format amounts as 1.234,56
        - The app auto-detects, but choose your region in Step 2 for ambiguous dates
        """)
    
    with st.expander("💡 Multiple accounts"):
        st.markdown("""
        - Upload checking, savings, and credit cards separately
        - Each statement will ask you to select the account
        - Transactions are organized by account for easy tracking
        """)
    
    with st.expander("💡 Privacy & Security"):
        st.markdown("""
        - 🔒 All processing happens locally on your machine
        - 🔒 No data is sent to the cloud
        - 🔒 Statements are not stored after upload (temp files auto-deleted)
        - 🔒 Your database stays on your computer
        """)
