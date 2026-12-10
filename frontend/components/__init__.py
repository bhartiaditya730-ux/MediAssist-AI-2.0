"""
Reusable UI Components for the AI-Based Healthcare Assistance System.
"""

from frontend.components.style import inject_global_css, COLORS
from frontend.components.api_client import (
    BACKEND_URL,
    api_delete,
    api_get,
    api_patch,
    api_post,
    api_put,
    get_models_status,
)
from frontend.components.sidebar import render_sidebar, safe_page_link
from frontend.components.header import render_page_header
from frontend.components.metric_card import render_metric_card, render_empty_state
from frontend.components.prediction_card import render_model_overview_card
from frontend.components.result_card import render_prediction_result_card
from frontend.components.chart_components import (
    plot_model_metrics_chart,
    plot_prediction_distribution_chart,
    plot_prediction_timeline_chart,
    plot_health_records_trend_chart,
)

__all__ = [
    "inject_global_css",
    "COLORS",
    "BACKEND_URL",
    "api_delete",
    "api_get",
    "api_patch",
    "api_post",
    "api_put",
    "get_models_status",
    "render_sidebar",
    "safe_page_link",
    "render_page_header",
    "render_metric_card",
    "render_empty_state",
    "render_model_overview_card",
    "render_prediction_result_card",
    "plot_model_metrics_chart",
    "plot_prediction_distribution_chart",
    "plot_prediction_timeline_chart",
    "plot_health_records_trend_chart",
]
