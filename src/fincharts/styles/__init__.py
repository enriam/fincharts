"""Common and chart-specific Matplotlib keyword templates."""

from .arctic_gates import arctic_gates_style, default_style
from .aubergine import aubergine_style
from .charts import (
    cagr_map_style,
    cagr_trend_style,
    dispersion_style,
    distribution_of_returns_style,
    drawdowns_bars_style,
    drawdowns_lines_style,
    invest_target_bars_style,
    invest_target_lines_style,
    rolling_returns_style,
    size_growth_style,
    value_growth_style,
    withdrawal_rates_bars_style,
    withdrawal_rates_lines_style,
)
from .portfolio_charts import portfolio_charts_style

__all__ = [
    "arctic_gates_style",
    "aubergine_style",
    "cagr_map_style",
    "cagr_trend_style",
    "default_style",
    "dispersion_style",
    "distribution_of_returns_style",
    "drawdowns_bars_style",
    "drawdowns_lines_style",
    "invest_target_bars_style",
    "invest_target_lines_style",
    "portfolio_charts_style",
    "rolling_returns_style",
    "size_growth_style",
    "value_growth_style",
    "withdrawal_rates_bars_style",
    "withdrawal_rates_lines_style",
]
