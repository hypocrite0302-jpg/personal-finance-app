"""
Reusable Streamlit UI components with custom styling
Handles forms, cards, buttons, data tables, and more
"""

import streamlit as st
from typing import Optional, List, Dict, Any
from src.ui.theme import COLORS


# ============================================================================
# CARD COMPONENTS
# ============================================================================

def create_feature_card(
    title: str,
    description: str,
    emoji: str = "✨",
    accent_color: str = COLORS["accent_primary"],
    action_text: Optional[str] = None,
    action_key: Optional[str] = None
) -> None:
    """
    Create a styled feature/info card.
    
    Args:
        title: Card title
        description: Card description
        emoji: Emoji prefix
        accent_color: Border accent color
        action_text: Optional action button text
        action_key: Optional button key for tracking
    """
    col1, col2 = st.columns([3, 1]) if action_text else (st.columns([1])[0], None)
    
    st.markdown(f"""
    <div style='
        background-color: {COLORS['bg_secondary']};
        border: 1px solid {accent_color};
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
    '>
        <h3 style='
            color: {accent_color};
            margin-top: 0;
            margin-bottom: 8px;
        '>
            {emoji} {title}
        </h3>
        <p style='
            color: {COLORS['text_secondary']};
            font-size: 14px;
            margin: 0;
            line-height: 1.5;
        '>
            {description}
        </p>
    </div>
    """, unsafe_allow_html=True)


def create_stat_card(
    label: str,
    value: str,
    change: Optional[str] = None,
    emoji: str = "📊",
    accent_color: str = COLORS["accent_primary"]
) -> None:
    """
    Create a stat display card.
    
    Args:
        label: Stat label
        value: Stat value
        change: Optional change indicator
        emoji: Emoji prefix
        accent_color: Value text color
    """
    st.markdown(f"""
    <div style='
        background-color: {COLORS['bg_secondary']};
        border: 1px solid {accent_color};
        border-radius: 8px;
        padding: 16px;
        text-align: center;
    '>
        <p style='
            color: {COLORS['text_muted']};
            font-size: 12px;
            margin: 0 0 8px 0;
            text-transform: uppercase;
            letter-spacing: 1px;
        '>
            {emoji} {label}
        </p>
        <h2 style='
            color: {accent_color};
            font-size: 32px;
            margin: 0 0 4px 0;
            font-weight: 700;
        '>
            {value}
        </h2>
        {f'<p style="color: {COLORS["text_muted"]}; font-size: 12px; margin: 0;">{change}</p>' if change else ''}
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# TABLE COMPONENTS
# ============================================================================

def create_transaction_table(
    transactions: List[Dict[str, Any]],
    show_category_selector: bool = False,
    show_confidence: bool = False
) -> None:
    """
    Create a styled transaction table.
    
    Args:
        transactions: List of transaction dicts
        show_category_selector: Show category dropdown for editing
        show_confidence: Show AI confidence scores
    """
    st.markdown(f"""
    <div style='
        background-color: {COLORS['bg_secondary']};
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid {COLORS['accent_primary']};
    '>
    """, unsafe_allow_html=True)
    
    # Table header
    header_cols = ["Date", "Merchant", "Amount", "Category"]
    if show_confidence:
        header_cols.append("Confidence")
    
    st.write("Table implementation coming in Phase 2")
    
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================================
# FORM COMPONENTS
# ============================================================================

def create_amount_input(
    label: str,
    min_value: float = 0,
    max_value: float = 10000,
    default_value: float = 100,
    step: float = 10,
    currency: str = "₹",
    key: Optional[str] = None
) -> float:
    """
    Create a styled amount input field.
    
    Args:
        label: Input label
        min_value: Minimum amount
        max_value: Maximum amount
        default_value: Default amount
        step: Input step size
        currency: Currency symbol (₹ for Rupees)
        key: Streamlit key
    
    Returns:
        Input value as float
    """
    col1, col2 = st.columns([3, 1])
    
    with col1:
        value = st.number_input(
            label,
            min_value=min_value,
            max_value=max_value,
            value=default_value,
            step=step,
            key=key,
        )
    
    with col2:
        st.markdown(f"""
        <div style='
            display: flex;
            align-items: center;
            justify-content: center;
            height: 38px;
            color: {COLORS['accent_primary']};
            font-weight: 600;
            font-size: 18px;
        '>
            {currency}
        </div>
        """, unsafe_allow_html=True)
    
    return value


def create_category_selector(
    label: str,
    categories: List[str],
    default_index: int = 0,
    key: Optional[str] = None
) -> str:
    """
    Create a styled category selector.
    
    Args:
        label: Selector label
        categories: List of category options
        default_index: Default selection index
        key: Streamlit key
    
    Returns:
        Selected category
    """
    return st.selectbox(
        label,
        categories,
        index=default_index,
        key=key,
    )


# ============================================================================
# PROGRESS & STATUS COMPONENTS
# ============================================================================

def create_budget_progress_bar(
    label: str,
    spent: float,
    budget: float,
    currency: str = "₹"
) -> None:
    """
    Create a styled budget progress bar.
    
    Args:
        label: Budget label
        spent: Amount spent
        budget: Budget target
        currency: Currency symbol (₹ for Rupees)
    """
    percentage = (spent / budget) * 100 if budget > 0 else 0
    percentage = min(percentage, 100)  # Cap at 100%
    
    # Color based on progress
    if percentage >= 100:
        color = COLORS["danger"]  # Red for exceeded
    elif percentage >= 90:
        color = COLORS["warning"]  # Orange for critical
    elif percentage >= 70:
        color = COLORS["accent_gold"]  # Gold for warning
    else:
        color = COLORS["success"]  # Green for good
    
    st.markdown(f"""
    <div style='margin: 12px 0;'>
        <div style='
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        '>
            <span style='color: {COLORS['text_primary']}; font-size: 14px;'>
                {label}
            </span>
            <span style='color: {color}; font-weight: 600; font-size: 14px;'>
                {currency}{spent:.2f} / {currency}{budget:.2f}
            </span>
        </div>
        
        <div style='
            width: 100%;
            height: 8px;
            background-color: {COLORS['bg_secondary']};
            border-radius: 4px;
            overflow: hidden;
            border: 1px solid {COLORS['bg_hover']};
        '>
            <div style='
                width: {percentage}%;
                height: 100%;
                background: linear-gradient(90deg, {color}, {color}cc);
                transition: width 0.3s ease;
            '></div>
        </div>
        
        <p style='
            color: {COLORS['text_muted']};
            font-size: 12px;
            margin: 4px 0 0 0;
        '>
            {percentage:.0f}% used
        </p>
    </div>
    """, unsafe_allow_html=True)


def create_status_badge(
    text: str,
    status: str = "info",
    emoji: str = ""
) -> None:
    """
    Create a small status badge.
    
    Args:
        text: Badge text
        status: Status type (info, success, warning, error)
        emoji: Optional emoji
    """
    color_map = {
        "info": COLORS["info"],
        "success": COLORS["success"],
        "warning": COLORS["warning"],
        "error": COLORS["danger"],
    }
    
    color = color_map.get(status, COLORS["info"])
    
    st.markdown(f"""
    <span style='
        display: inline-block;
        background-color: rgba(0, 255, 136, 0.1);
        color: {color};
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        border: 1px solid {color};
    '>
        {emoji} {text}
    </span>
    """, unsafe_allow_html=True)


# ============================================================================
# LOADING & EMPTY STATE COMPONENTS
# ============================================================================

def create_empty_state(
    title: str,
    message: str,
    emoji: str = "📭",
    action_text: Optional[str] = None,
    action_key: Optional[str] = None
) -> bool:
    """
    Create an empty state display.
    
    Args:
        title: Empty state title
        message: Empty state message
        emoji: Emoji for visual interest
        action_text: Optional action button text
        action_key: Optional button key
    
    Returns:
        True if action button clicked
    """
    st.markdown(f"""
    <div style='
        text-align: center;
        padding: 40px 20px;
        background-color: {COLORS['bg_secondary']};
        border-radius: 8px;
        border: 1px dashed {COLORS['accent_primary']};
    '>
        <p style='font-size: 48px; margin: 0;'>{emoji}</p>
        <h3 style='color: {COLORS['text_primary']}; margin: 12px 0;'>
            {title}
        </h3>
        <p style='color: {COLORS['text_secondary']}; font-size: 14px; margin: 0;'>
            {message}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if action_text:
        return st.button(action_text, key=action_key, use_container_width=True)
    
    return False


def create_loading_spinner(message: str = "Loading...") -> None:
    """Create loading indicator with message."""
    st.markdown(f"""
    <div style='text-align: center; padding: 20px;'>
        <p style='color: {COLORS['accent_primary']}; font-size: 14px;'>
            ⏳ {message}
        </p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# DATA GRID COMPONENTS
# ============================================================================

def create_two_column_grid(
    left_items: List[Dict[str, str]],
    right_items: List[Dict[str, str]]
) -> None:
    """
    Create a two-column info grid.
    
    Args:
        left_items: List of {title, value} dicts for left column
        right_items: List of {title, value} dicts for right column
    """
    col1, col2 = st.columns(2)
    
    with col1:
        for item in left_items:
            st.markdown(f"""
            <div style='margin: 12px 0;'>
                <p style='color: {COLORS['text_secondary']}; font-size: 12px; margin: 0;'>
                    {item.get('title', '—')}
                </p>
                <p style='color: {COLORS['text_primary']}; font-size: 16px; font-weight: 600; margin: 4px 0;'>
                    {item.get('value', '—')}
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        for item in right_items:
            st.markdown(f"""
            <div style='margin: 12px 0;'>
                <p style='color: {COLORS['text_secondary']}; font-size: 12px; margin: 0;'>
                    {item.get('title', '—')}
                </p>
                <p style='color: {COLORS['text_primary']}; font-size: 16px; font-weight: 600; margin: 4px 0;'>
                    {item.get('value', '—')}
                </p>
            </div>
            """, unsafe_allow_html=True)


# ============================================================================
# TIMELINE COMPONENTS
# ============================================================================

def create_timeline_item(
    date: str,
    title: str,
    description: str,
    emoji: str = "•",
    accent_color: str = COLORS["accent_primary"]
) -> None:
    """Create a timeline item."""
    st.markdown(f"""
    <div style='
        display: flex;
        margin: 16px 0;
    '>
        <div style='
            width: 40px;
            text-align: center;
            color: {accent_color};
            font-size: 20px;
        '>
            {emoji}
        </div>
        <div style='flex: 1; padding-left: 12px;'>
            <p style='color: {COLORS['text_muted']}; font-size: 12px; margin: 0;'>
                {date}
            </p>
            <h4 style='color: {COLORS['text_primary']}; margin: 4px 0;'>
                {title}
            </h4>
            <p style='color: {COLORS['text_secondary']}; font-size: 13px; margin: 0;'>
                {description}
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)
