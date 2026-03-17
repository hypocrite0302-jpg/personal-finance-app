"""UI module - Streamlit theming and components"""

from src.ui.theme import (
    COLORS,
    apply_theme,
    styled_title,
    styled_subtitle,
    styled_metric,
    styled_alert,
    styled_section_divider,
    styled_stat_row,
    get_message,
)

from src.ui.components import (
    create_feature_card,
    create_stat_card,
    create_amount_input,
    create_category_selector,
    create_budget_progress_bar,
    create_status_badge,
    create_empty_state,
    create_loading_spinner,
    create_two_column_grid,
    create_timeline_item,
)

__all__ = [
    # Theme exports
    "COLORS",
    "apply_theme",
    "styled_title",
    "styled_subtitle",
    "styled_metric",
    "styled_alert",
    "styled_section_divider",
    "styled_stat_row",
    "get_message",
    # Component exports
    "create_feature_card",
    "create_stat_card",
    "create_amount_input",
    "create_category_selector",
    "create_budget_progress_bar",
    "create_status_badge",
    "create_empty_state",
    "create_loading_spinner",
    "create_two_column_grid",
    "create_timeline_item",
]
