"""
Custom theme and styling for Personal Finance App
Dark, minimalist, personality-driven design
Reflects: focused, witty, sharp, no-bullshit energy
"""

import streamlit as st

# ============================================================================
# COLOR PALETTE (Dark Aesthetic + Neon Accents)
# ============================================================================

# Dark mode base colors
COLORS = {
    # Primary dark background
    "bg_primary": "#0F1419",      # Almost black (charcoal)
    "bg_secondary": "#1A1F28",    # Slightly lighter for containers
    "bg_hover": "#252D38",        # Hover state
    
    # Text colors
    "text_primary": "#E8EAED",    # Off-white (easy on eyes)
    "text_secondary": "#9CA3AF",  # Muted gray
    "text_muted": "#6B7280",      # Very muted
    
    # Accent colors (personality)
    "accent_primary": "#00D9FF",  # Neon cyan (growth, money flow)
    "accent_secondary": "#00FF88", # Neon green (wealth, gains)
    "accent_tertiary": "#FF006E",  # Neon pink (alerts, urgency)
    "accent_gold": "#FFB800",      # Gold (premium, important)
    
    # Semantic colors
    "success": "#00FF88",
    "warning": "#FFB800",
    "danger": "#FF006E",
    "info": "#00D9FF",
}

# ============================================================================
# CUSTOM CSS FOR DARK AESTHETIC
# ============================================================================

CUSTOM_CSS = f"""
<style>
    /* SCROLLBAR STYLING */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    ::-webkit-scrollbar-track {{
        background: {COLORS['bg_secondary']};
    }}
    ::-webkit-scrollbar-thumb {{
        background: {COLORS['accent_primary']};
        border-radius: 4px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {COLORS['accent_secondary']};
    }}
    
    /* MAIN BACKGROUND */
    .main {{
        background-color: {COLORS['bg_primary']};
    }}
    [data-testid="stVerticalBlock"] {{
        background-color: transparent;
    }}
    
    /* SIDEBAR */
    [data-testid="stSidebar"] {{
        background-color: {COLORS['bg_secondary']};
    }}
    
    /* TEXT STYLING */
    p, label, span {{
        color: {COLORS['text_primary']};
    }}
    
    /* HEADERS */
    h1, h2, h3, h4, h5, h6 {{
        color: {COLORS['text_primary']};
        font-weight: 700;
        letter-spacing: -0.5px;
    }}
    
    /* BUTTONS */
    .stButton > button {{
        background-color: {COLORS['accent_primary']};
        color: {COLORS['bg_primary']};
        border: none;
        border-radius: 6px;
        font-weight: 600;
        font-size: 14px;
        padding: 10px 20px;
        transition: all 0.2s ease;
    }}
    .stButton > button:hover {{
        background-color: {COLORS['accent_secondary']};
        transform: scale(1.02);
        box-shadow: 0 4px 12px rgba(0, 255, 136, 0.3);
    }}
    .stButton > button:active {{
        transform: scale(0.98);
    }}
    
    /* INPUT FIELDS */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['accent_primary']};
        border-radius: 6px;
        padding: 10px;
        font-size: 14px;
    }}
    
    /* CONTAINERS */
    .st-emotion-cache-1n56k5d {{
        background-color: {COLORS['bg_secondary']};
        border-radius: 8px;
        padding: 16px;
        border-left: 3px solid {COLORS['accent_primary']};
    }}
    
    /* METRIC CARDS */
    [data-testid="metric-container"] {{
        background-color: {COLORS['bg_secondary']};
        border-radius: 8px;
        padding: 16px;
        border: 1px solid {COLORS['accent_primary']};
    }}
    
    /* ALERTS / INFO BOXES */
    .stAlert {{
        border-radius: 6px;
        padding: 12px;
        font-size: 14px;
    }}
    .stAlert > div:first-child {{
        width: 100%;
    }}
    
    /* MARKDOWN */
    .stMarkdown {{
        color: {COLORS['text_primary']};
    }}
    
    /* DIVIDER */
    hr {{
        border-color: {COLORS['bg_hover']};
        margin: 24px 0;
    }}
</style>
"""

# ============================================================================
# WITTY MESSAGING & MICROCOPY
# ============================================================================

MESSAGING = {
    # Page titles with personality
    "dashboard_title": "💰 Your Money Dashboard",
    "dashboard_subtitle": "No surprises. Just facts. Just numbers. Just YOU.",
    
    "upload_title": "📁 Import Your Chaos",
    "upload_subtitle": "Turn bank statements into actual insight. (We handle the mess.)",
    
    "categorize_title": "🏷️ Category Genius",
    "categorize_subtitle": "Teach AI where your money really goes. AI learns. You get smarter.",
    
    "journaling_title": "📔 Your Money Story",
    "journaling_subtitle": "Journal your goals. Context makes predictions personal.",
    
    "goals_title": "🎯 Money Targets",
    "goals_subtitle": "Set it. Track it. Crush it.",
    
    "insights_title": "💡 Your Financial IQ",
    "insights_subtitle": "AI-powered tips that actually matter. Based on YOUR data. YOUR goals.",
    
    "settings_title": "⚙️ Keep It Real",
    "settings_subtitle": "Full control. No cloud bullshit. All yours.",
    
    "export_title": "📊 Take It With You",
    "export_subtitle": "Your data. Your rules. Export whenever.",
    
    # Action button text
    "btn_upload": "🚀 Upload Now",
    "btn_import": "✓ Confirm & Import",
    "btn_categorize": "🤖 Let AI Work",
    "btn_save": "💾 Save Changes",
    "btn_export": "📥 Download Report",
    
    # Empty state messages
    "empty_transactions": "No transactions yet. Upload a statement to get started.",
    "empty_categories": "No categorized transactions. Run the AI engine first.",
    "empty_insights": "Generate insights by uploading and categorizing your data first.",
    
    # Success messages
    "success_import": "✓ Nailed it. Transactions imported.",
    "success_categorize": "✓ AI did its thing. Everything categorized.",
    "success_goal_created": "✓ Target locked. Let's crush this.",
    
    # Error messages (with personality)
    "error_no_file": "❌ No file selected. Come on, don't leave me hanging.",
    "error_bad_format": "❌ That format didn't work. Try PDF or Excel.",
    "error_ollama_down": "⚠️ AI is taking a nap. Start Ollama: `ollama serve`",
    "error_db_error": "❌ Database hiccup. Check your connection.",
}

# ============================================================================
# HELPER FUNCTIONS FOR STYLED COMPONENTS
# ============================================================================

def apply_theme():
    """Apply custom theme CSS and styling to app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def styled_title(text: str, emoji: str = ""):
    """
    Create a styled title with emoji and personality.
    
    Args:
        text: Main title text
        emoji: Optional emoji prefix
    """
    if emoji:
        st.markdown(f"<h1 style='color: {COLORS['text_primary']};'>{emoji} {text}</h1>", 
                   unsafe_allow_html=True)
    else:
        st.markdown(f"<h1 style='color: {COLORS['text_primary']};'>{text}</h1>", 
                   unsafe_allow_html=True)


def styled_subtitle(text: str):
    """Create a styled subtitle with muted color."""
    st.markdown(f"<p style='color: {COLORS['text_secondary']}; font-size: 16px; margin-top: -16px;'>{text}</p>", 
               unsafe_allow_html=True)


def styled_metric(label: str, value: str, delta: str = "", emoji: str = ""):
    """
    Create a styled metric card with custom colors.
    
    Args:
        label: Metric name (e.g., "Total Income")
        value: Metric value (e.g., "$5,000")
        delta: Optional change indicator (e.g., "+5%")
        emoji: Optional emoji prefix
    """
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"""
        <div style='
            background-color: {COLORS['bg_secondary']};
            border: 1px solid {COLORS['accent_primary']};
            border-radius: 8px;
            padding: 16px;
            margin: 8px 0;
        '>
            <p style='color: {COLORS['text_secondary']}; font-size: 12px; margin: 0; text-transform: uppercase; letter-spacing: 1px;'>
                {emoji} {label}
            </p>
            <h2 style='color: {COLORS['accent_primary']}; font-size: 32px; margin: 8px 0; font-weight: 700;'>
                {value}
            </h2>
            {f'<p style="color: {COLORS["text_muted"]}; font-size: 12px; margin: 0;">{delta}</p>' if delta else ''}
        </div>
        """, unsafe_allow_html=True)


def styled_alert(message: str, alert_type: str = "info"):
    """
    Create a styled alert with custom colors.
    
    Args:
        message: Alert message
        alert_type: "info", "success", "warning", "error"
    """
    color_map = {
        "info": COLORS["info"],
        "success": COLORS["success"],
        "warning": COLORS["warning"],
        "error": COLORS["danger"],
    }
    
    icon_map = {
        "info": "ℹ️",
        "success": "✓",
        "warning": "⚠️",
        "error": "❌",
    }
    
    color = color_map.get(alert_type, COLORS["info"])
    icon = icon_map.get(alert_type, "ℹ️")
    
    st.markdown(f"""
    <div style='
        background-color: {COLORS['bg_secondary']};
        border-left: 4px solid {color};
        border-radius: 4px;
        padding: 12px;
        margin: 12px 0;
    '>
        <p style='color: {color}; font-size: 14px; margin: 0;'>
            {icon} {message}
        </p>
    </div>
    """, unsafe_allow_html=True)


def styled_stat_row(label: str, value: str, emoji: str = ""):
    """
    Create a single stat row for dashboard.
    
    Args:
        label: Stat name
        value: Stat value
        emoji: Optional emoji
    """
    st.markdown(f"""
    <div style='
        display: flex;
        justify-content: space-between;
        align-items: center;
        background-color: {COLORS['bg_secondary']};
        border-radius: 6px;
        padding: 12px;
        margin: 6px 0;
        border-left: 3px solid {COLORS['accent_secondary']};
    '>
        <span style='color: {COLORS['text_secondary']};'>{emoji} {label}</span>
        <span style='color: {COLORS['accent_primary']}; font-weight: 600; font-size: 16px;'>{value}</span>
    </div>
    """, unsafe_allow_html=True)


def styled_section_divider(text: str = ""):
    """Create a styled section divider."""
    if text:
        st.markdown(f"""
        <div style='
            display: flex;
            align-items: center;
            margin: 24px 0 16px 0;
        '>
            <div style='flex: 1; height: 1px; background-color: {COLORS['bg_hover']};'></div>
            <span style='
                color: {COLORS['text_secondary']};
                padding: 0 12px;
                font-size: 12px;
                text-transform: uppercase;
                letter-spacing: 1px;
            '>{text}</span>
            <div style='flex: 1; height: 1px; background-color: {COLORS['bg_hover']};'></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.divider()


def get_message(key: str, default: str = "") -> str:
    """Get witty message from MESSAGING dict."""
    return MESSAGING.get(key, default)


# ============================================================================
# THEME EXPORT
# ============================================================================

if __name__ == "__main__":
    # Demo the theme
    apply_theme()
    
    st.title("🎨 Personal Finance App - Theme Demo")
    st.write("Here's what your custom dark theme looks like:")
    
    styled_subtitle("Dark, minimalist, personality-driven design")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        styled_metric("Total Income", "$5,000", "+12%", "💰")
    with col2:
        styled_metric("Total Expense", "$2,500", "-8%", "📉")
    with col3:
        styled_metric("Net Savings", "$2,500", "+18%", "📈")
    
    styled_section_divider("alerts & messaging")
    
    styled_alert("✓ Nailed it. Transactions imported.", "success")
    styled_alert("⚠️ AI is taking a nap. Start Ollama: `ollama serve`", "warning")
    styled_alert("❌ That format didn't work. Try PDF or Excel.", "error")
    
    styled_section_divider("stat rows")
    
    styled_stat_row("Top Spending Category", "Food & Dining ($450)", "🍔")
    styled_stat_row("Shopping Frequency", "23 transactions", "🛒")
    styled_stat_row("Budget Status", "On Track (78% used)", "🎯")
