"""
Account Management Module

Handles creating, editing, and managing financial accounts.
"""

import streamlit as st
from datetime import datetime
from src.database import get_session, Account
from src.ui.theme import COLORS, styled_alert, styled_section_divider


def render_account_management():
    """Render account management section."""
    
    styled_section_divider("Account Management")
    
    # Create tabs for manage vs create
    tab1, tab2 = st.tabs(["📋 Your Accounts", "➕ Add New Account"])
    
    with tab1:
        render_account_list()
    
    with tab2:
        render_create_account_form()


def render_account_list():
    """Display list of existing accounts."""
    
    session = get_session()
    accounts = session.query(Account).all()
    session.close()
    
    if not accounts:
        st.info("📭 No accounts yet. Create one to get started!")
        return
    
    for account in accounts:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"""
            <div style='
                background-color: {COLORS['bg_secondary']};
                border: 1px solid {COLORS['accent_primary']};
                border-radius: 8px;
                padding: 12px;
                margin: 8px 0;
            '>
                <p style='margin: 0; font-weight: 600; color: {COLORS['text_primary']};'>
                    {account.account_name}
                </p>
                <p style='margin: 4px 0; font-size: 12px; color: {COLORS['text_secondary']};'>
                    Type: <strong>{account.account_type}</strong> | 
                    ₹ INR | 
                    Created: {account.created_at.strftime('%Y-%m-%d')}
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            if st.button("🗑️", key=f"delete_acct_{account.id}"):
                delete_account(account.id)
                st.rerun()


def render_create_account_form():
    """Render form to create new account."""
    
    with st.form(key="create_account_form"):
        st.markdown("**Create a New Account**")
        
        account_name = st.text_input(
            "Account Name",
            placeholder="e.g., Chase Checking, American Express",
            help="Friendly name for your account"
        )
        
        account_type = st.selectbox(
            "Account Type",
            ["Checking", "Savings", "Credit Card", "Investment", "Other"]
        )
        
        # Currency is always INR (Indian Rupees)
        currency_code = "INR"
        st.info("📍 All accounts use **Indian Rupees (₹)** by default")
        
        col1, col2 = st.columns(2)
        with col1:
            notes = st.text_area(
                "Notes (Optional)",
                placeholder="Bank name, last 4 digits, etc.",
                height=60
            )
        
        with col2:
            st.info("""
            **Tips:**
            - Use descriptive names
            - Check is case-sensitive
            - You can add multiple accounts
            """)
        
        if st.form_submit_button("✅ Create Account", use_container_width=True, type="primary"):
            if not account_name:
                st.error("Account name is required")
            else:
                create_new_account(account_name, account_type, currency_code, notes)
                st.success(f"✅ Account '{account_name}' created!")
                st.rerun()


def create_new_account(name: str, account_type: str, currency: str, notes: str = ""):
    """Create new account in database."""
    try:
        session = get_session()
        
        account = Account(
            account_name=name,
            account_type=account_type,
            currency=currency,
            notes=notes,
            created_at=datetime.now()
        )
        
        session.add(account)
        session.commit()
        session.close()
        
        return True
    except Exception as e:
        st.error(f"Error creating account: {e}")
        return False


def delete_account(account_id: int):
    """Delete account from database."""
    try:
        session = get_session()
        account = session.query(Account).filter(Account.id == account_id).first()
        
        if account:
            session.delete(account)
            session.commit()
            st.success(f"✅ Account '{account.account_name}' deleted")
        
        session.close()
    except Exception as e:
        st.error(f"Error deleting account: {e}")
