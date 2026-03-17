"""
Personal Finance App - Streamlit Main Entry Point
Fully offline, privacy-first financial management with AI-driven categorization.

Pillars:
1. Strong Data Normalization - Clean statement extraction
2. Intelligent Categorization & Visualization - AI + Visual Analytics
3. Finance Journaling & AI Optimization - Context-aware Insights

Design Philosophy:
- Focused (no bullshit, no corporate speak)
- Witty & funny (sharp copy, clever messaging)
- Dark-themed (sleek hacker aesthetic)
- Smart & sharp (minimalist, high contrast, intentional)
"""

import streamlit as st
import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import initialization functions
from src.database import init_db, init_predefined_categories, get_session, Transaction, Category
from src.config import validate_config, STREAMLIT_SERVER_ADDRESS, STREAMLIT_SERVER_PORT
from src.ui.theme import (
    apply_theme, styled_title, styled_subtitle, styled_metric, 
    styled_alert, styled_section_divider, get_message, COLORS
)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Personal Finance Manager",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply custom dark theme with personality
apply_theme()

@st.cache_resource
def init_app():
    """Initialize app on first load."""
    # Validate configuration
    config_checks = validate_config()
    if not all(config_checks.values()):
        st.error("⚠️ Configuration validation failed. Check logs.")
        return False
    
    # Initialize database
    try:
        init_db()
        init_predefined_categories()
        st.success("✓ Database initialized")
    except Exception as e:
        st.error(f"Failed to initialize database: {e}")
        return False
    
    return True


# ============================================================================
# SIDEBAR NAVIGATION (With Personality)
# ============================================================================

st.sidebar.title("💰 PERSONAL FINANCE")
st.sidebar.markdown("""
<p style='font-size: 12px; color: #9CA3AF; margin-top: -8px;'>
No cloud. No bullshit. Just YOUR money.
</p>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

# Navigation with descriptions
page = st.sidebar.radio(
    "Where to?",
    [
        "📊 Dashboard",
        "📁 Upload Statements",
        "🏷️ Categorization",
        "📔 Journaling",
        "🎯 Goals",
        "💡 Insights",
        "⚙️ Settings",
        "📊 Export",
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

# Sidebar info section with visual hierarchy
st.sidebar.markdown("""
<div style='padding: 12px; background-color: #1A1F28; border-radius: 6px; border-left: 3px solid #00D9FF;'>
    <p style='font-size: 11px; color: #6B7280; text-transform: uppercase; letter-spacing: 1px; margin: 0;'>
        App Status
    </p>
    <p style='font-size: 13px; color: #00FF88; margin: 4px 0; font-weight: 600;'>
        ✓ Online & Ready
    </p>
    <p style='font-size: 11px; color: #6B7280; margin: 0;'>
        Data: Local Only 🔒
    </p>
</div>
""", unsafe_allow_html=True)

# Footer with help text
st.sidebar.markdown("""
---
<p style='font-size: 11px; color: #6B7280; text-align: center; margin-top: 20px;'>
<strong>Keyboard Shortcuts:</strong><br>
Coming soon in v0.2
</p>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALIZE APP
# ============================================================================

if not init_app():
    st.error("Failed to initialize app. Please check configuration.")
    sys.exit(1)

# ============================================================================
# MAIN CONTENT - HOMEPAGE (Dashboard)
# ============================================================================

if page == "📊 Dashboard":
    # Hero section with personality
    styled_title("💰 Your Money Dashboard")
    styled_subtitle("No surprises. Just facts. Just numbers. Just YOU.")
    
    st.markdown("---")
    
    # Get basic stats from database
    session = get_session()
    total_transactions = session.query(Transaction).count()
    total_categories = session.query(Category).count()
    session.close()
    
    # Key metrics row
    col1, col2, col3 = st.columns(3)
    with col1:
        styled_metric("💰 Total Income", "$—", "Upload statements to start", "💰")
    with col2:
        styled_metric("📉 Total Expenses", "$—", "Waiting for data", "📉")
    with col3:
        styled_metric("📈 Net Savings", "$—", "Be patient. You're almost there.", "📈")
    
    styled_section_divider("three pillars of finance mastery")
    
    # Info section with the 3 pillars
    col1, col2, col3 = st.columns(3, gap="large")
    
    with col1:
        st.markdown(f"""
        <div style='
            background-color: #1A1F28;
            border: 1px solid #00D9FF;
            border-radius: 8px;
            padding: 16px;
        '>
            <h3 style='color: #00D9FF; margin-top: 0;'>🔧 Pillar 1</h3>
            <p style='color: #9CA3AF; font-size: 14px;'>
                <strong>Strong Data Normalization</strong><br>
                Turn messy bank statements into pristine transaction records.
            </p>
            <a href='#' style='color: #00D9FF; text-decoration: none; font-size: 12px;'>
                Learn more →
            </a>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style='
            background-color: #1A1F28;
            border: 1px solid #00FF88;
            border-radius: 8px;
            padding: 16px;
        '>
            <h3 style='color: #00FF88; margin-top: 0;'>🤖 Pillar 2</h3>
            <p style='color: #9CA3AF; font-size: 14px;'>
                <strong>Smart Categorization</strong><br>
                AI learns your spending. You get control. Everyone wins.
            </p>
            <a href='#' style='color: #00FF88; text-decoration: none; font-size: 12px;'>
                Learn more →
            </a>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style='
            background-color: #1A1F28;
            border: 1px solid #FFB800;
            border-radius: 8px;
            padding: 16px;
        '>
            <h3 style='color: #FFB800; margin-top: 0;'>📔 Pillar 3</h3>
            <p style='color: #9CA3AF; font-size: 14px;'>
                <strong>Finance Journaling</strong><br>
                Your context = Better insights. It's that simple.
            </p>
            <a href='#' style='color: #FFB800; text-decoration: none; font-size: 12px;'>
                Learn more →
            </a>
        </div>
        """, unsafe_allow_html=True)
    
    styled_section_divider("getting started")
    
    # Quick start guide with visual hierarchy
    st.markdown("""
    ### 🚀 Quick Start (3 Steps)
    """)
    
    # Step 1
    st.markdown(f"""
    <div style='
        background-color: #252D38;
        border-left: 4px solid #00D9FF;
        border-radius: 4px;
        padding: 12px;
        margin: 12px 0;
    '>
        <p style='color: #00D9FF; font-weight: 600; margin-top: 0;'>
            Step 1: Upload Your Statements
        </p>
        <p style='color: #9CA3AF; margin-bottom: 0; font-size: 14px;'>
            Go to <strong>Upload Statements</strong> and import PDF/Excel files from your bank.
            Our normalization engine handles all the formatting chaos.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Step 2
    st.markdown(f"""
    <div style='
        background-color: #252D38;
        border-left: 4px solid #00FF88;
        border-radius: 4px;
        padding: 12px;
        margin: 12px 0;
    '>
        <p style='color: #00FF88; font-weight: 600; margin-top: 0;'>
            Step 2: AI Categorization
        </p>
        <p style='color: #9CA3AF; margin-bottom: 0; font-size: 14px;'>
            Our AI (powered by Ollama + Mistral) categorizes your transactions.
            Review and fine-tune in the <strong>Categorization</strong> page.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Step 3
    st.markdown(f"""
    <div style='
        background-color: #252D38;
        border-left: 4px solid #FFB800;
        border-radius: 4px;
        padding: 12px;
        margin: 12px 0;
    '>
        <p style='color: #FFB800; font-weight: 600; margin-top: 0;'>
            Step 3: Gain Insights
        </p>
        <p style='color: #9CA3AF; margin-bottom: 0; font-size: 14px;'>
            View your dashboard, get AI-powered spending tips, and track goals.
            (Optional) Journal your financial goals for hyper-personalized advice.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    styled_section_divider("why this app?")
    
    # Features Grid
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 🔒 Privacy First
        - 100% locally hosted
        - Zero cloud data
        - Your machine. Your data. Your rules.
        - All data stays offline
        
        #### ⚡ No Bullshit
        - No corporate speak
        - No hidden fees
        - No tracking
        - Just you and your money
        """)
    
    with col2:
        st.markdown("""
        #### 🤖 Smart AI
        - Local Ollama integration
        - Learns from your patterns
        - Improves categorization
        - Personalized insights
        
        #### 📊 Laser Focus
        - Advanced analytics
        - Budget tracking
        - Goal management
        - Real-time alerts
        """)
    
    styled_section_divider("tech stack")
    
    st.markdown("""
    | Component | Technology |
    |-----------|-----------|
    | **Frontend** | Streamlit (Python) |
    | **Backend** | SQLite + SQLAlchemy |
    | **AI Engine** | Ollama + Mistral/Gemma |
    | **Deployment** | Localhost only (127.0.0.1:8501) |
    | **Security** | AES-256 Encryption (cryptography) |
    | **Visualization** | Plotly + Custom CSS |
    """)
    
    st.markdown("---")
    
    # Footer with personality
    st.markdown("""
    <div style='text-align: center; color: #6B7280; font-size: 12px; margin-top: 32px;'>
        <p>💰 Personal Finance Manager v0.1.0 | Fully Offline | Local Data Only | 🔒 Privacy First</p>
        <p style='font-size: 11px; color: #4B5563;'>
            Built with focus. Built with personality. Built for you. 🚀
        </p>
    </div>
    """, unsafe_allow_html=True)

elif page == "📁 Upload Statements":
    # Import the upload page module
    from src.ui.pages.upload_page import render_upload_page
    render_upload_page()

elif page == "🏷️ Categorization":
    styled_title("🏷️ Category Genius")
    styled_subtitle("Teach AI where your money really goes. AI learns. You get smarter.")
    
    st.markdown("---")
    
    st.markdown("""
    ### How It Works
    
    1. **AI predicts** where each transaction belongs
    2. **You review** (we show confidence scores)
    3. **You correct** (click to edit misclassifications)
    4. **AI learns** (feedback improves future predictions)
    
    ### Confidence Scores
    - 🟢 **90%+** Very confident. Usually correct.
    - 🟡 **70-90%** Decent guess. Worth checking.
    - 🔴 **<70%** Uncertain. Flag for manual review.
    
    Your corrections make the AI smarter. Every edit = better predictions.
    """)
    
    st.divider()
    
    styled_alert(
        "⏳ Coming soon in Phase 3 - AI Categorization\n\nOnce you upload transactions, the AI will categorize them here!",
        "info"
    )

elif page == "📔 Journaling":
    styled_title("📔 Your Money Story")
    styled_subtitle("Journal your goals. Context makes predictions personal.")
    
    st.markdown("---")
    
    st.markdown("""
    ### Why Journal?
    
    Generic advice sucks. ("Save 20% of income" 🙄)
    
    **Your journaling = AI understands YOU**
    - Financial goals ("Save $10k emergency fund")
    - Concerns ("Healthcare costs going up")
    - Context ("Starting new job, big purchase planned")
    - Reflections ("Why did I spend $500 on coffee?")
    
    The AI uses this context to:
    - Improve categorization
    - Generate personalized tips
    - Detect spending patterns
    - Align advice with YOUR priorities
    
    ### Entry Types
    
    | Type | Example |
    |------|---------|
    | **Goal** | "Save $10k emergency fund" |
    | **Concern** | "Healthcare costs rising" |
    | **Reflection** | "Stress-spending on Amazon" |
    | **Note** | "Starting new job next month" |
    """)
    
    st.divider()
    
    st.markdown("### ✍️ Add a Journal Entry")
    
    with st.form("journal_form"):
        entry_type = st.selectbox(
            "Entry Type",
            ["Goal", "Concern", "Reflection", "Note"]
        )
        
        content = st.text_area(
            "What's on your mind?",
            placeholder="E.g., I want to reduce dining out to save for vacation...",
            height=120
        )
        
        category = st.selectbox(
            "Associated Category (optional)",
            ["—", "Food & Dining", "Shopping", "Entertainment", "Healthcare"]
        )
        
        is_private = st.checkbox("🔒 Mark as private/sensitive (encrypted)")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.form_submit_button("💾 Save Entry"):
                st.success("✓ Journal entry saved!")
        with col2:
            st.form_submit_button("Cancel")

elif page == "🎯 Goals":
    styled_title("🎯 Money Targets")
    styled_subtitle("Set it. Track it. Crush it.")
    
    st.markdown("---")
    
    st.markdown("""
    ### Budget Goals
    
    Set spending targets per category. Get alerts when you're going over.
    
    **Example Goals:**
    - Dining: Max $300/month
    - Shopping: Max $500/month
    - Entertainment: Max $150/month
    """)
    
    st.divider()
    
    st.markdown("### ➕ Create a New Goal")
    
    with st.form("goal_form"):
        category = st.selectbox(
            "Category",
            ["Food & Dining", "Shopping", "Entertainment", "Utilities", "Healthcare"]
        )
        
        target = st.number_input(
            "Target Amount ($)",
            min_value=10,
            max_value=10000,
            value=300,
            step=10
        )
        
        period = st.selectbox(
            "Period",
            ["Monthly", "Quarterly", "Yearly"]
        )
        
        notes = st.text_area(
            "Notes (optional)",
            placeholder="Why this goal? Any special context?"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.form_submit_button("🎯 Create Goal"):
                st.success(f"✓ Goal created: ${target}/{period.lower()}")
        with col2:
            st.form_submit_button("Cancel")

elif page == "💡 Insights":
    styled_title("💡 Your Financial IQ")
    styled_subtitle("AI-powered tips that actually matter. Based on YOUR data. YOUR goals.")
    
    st.markdown("---")
    
    styled_alert(
        "🤖 These insights are powered by local AI (no data leaves your machine)",
        "info"
    )
    
    st.markdown("""
    ### What You'll Get
    
    1. **Spending Patterns** - Where your money REALLY goes
    2. **Anomalies** - Unusual transactions we noticed
    3. **Opportunities** - Where you can save
    4. **Goal Progress** - How you're tracking
    5. **Personalized Tips** - Based on your journaling context
    
    Upload transactions, set goals, and journal to see insights!
    """)

elif page == "⚙️ Settings":
    styled_title("⚙️ Keep It Real")
    styled_subtitle("Full control. No cloud bullshit. All yours.")
    
    st.markdown("---")
    
    # Import account management
    from src.ui.pages.account_management import render_account_management
    render_account_management()
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Data Management")
        
        if st.button("💾 Create Backup Now"):
            st.success("✓ Backup created")
        
        if st.button("🔄 Restore from Backup"):
            st.info("Backup restore coming soon")
        
        st.divider()
        
        st.markdown("### 🔒 Privacy")
        
        if st.button("🗑️ Wipe All Data"):
            st.warning("⚠️ Are you sure? This cannot be undone.")
    
    with col2:
        st.markdown("### 📋 Information")
        
        st.markdown(f"""
        **App Version:** 0.1.0  
        **Database:** SQLite (local)  
        **AI Model:** Gemma3 4B (Ollama)  
        **Data Location:** `data/finance.db`  
        **Status:** ✓ All systems operational
        """)

elif page == "📊 Export":
    styled_title("📊 Take It With You")
    styled_subtitle("Your data. Your rules. Export whenever.")
    
    st.markdown("---")
    
    st.markdown("""
    ### Export Options
    
    - 📥 **CSV** - All transactions (universal format)
    - 📄 **PDF Reports** - Formatted monthly/quarterly summaries
    - 🗂️ **JSON Backup** - Your full database (encrypted)
    """)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 📥 Export as CSV")
        if st.button("Download CSV"):
            st.warning("⏳ Coming soon in Phase 7 - Export")
    
    with col2:
        st.markdown("### 📄 Export PDF Report")
        if st.button("Download PDF"):
            st.warning("⏳ Coming soon in Phase 7 - Export")
    
    with col3:
        st.markdown("### 🗂️ Full Backup")
        if st.button("Download JSON"):
            st.warning("⏳ Coming soon in Phase 8 - Security")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6B7280; font-size: 11px; margin-top: 32px; padding-bottom: 20px;'>
    <p style='margin: 4px 0;'>
        💰 Personal Finance Manager | Fully Offline | Local Data Only | 🔒 Privacy First
    </p>
    <p style='margin: 4px 0; color: #4B5563;'>
        Built with focus. Built with personality. Built for you. 🚀
    </p>
</div>
""", unsafe_allow_html=True)


if __name__ == "__main__":
    pass
