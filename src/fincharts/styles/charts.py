"""ArcticGates templates for individual charts."""

from copy import deepcopy
from typing import Any

from .arctic_gates import default_style


def validate_chart_name(name: str) -> None:
    """Require a public chart with a matching keyword template."""
    if name == "default" or not isinstance(globals().get(f"{name}_style"), dict):
        raise ValueError(f"Unknown chart name: {name!r}")


def _chart_style(**blocks: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Copy the common template and overlay properties within each block."""
    style = deepcopy(default_style)
    for name, properties in blocks.items():
        style[name].update(deepcopy(properties))
    return style


def _stat_label(color: str) -> dict[str, Any]:
    """Use the same solid callout for drawdowns and minimum withdrawals."""
    return {
        "color": "white",
        "bbox": {"boxstyle": "square,pad=0.2", "facecolor": color, "edgecolor": color},
    }


_palette = default_style["palette"]
_vertical_years = {"labelrotation": 90}
_summary = {
    "fontweight": "bold",
    "bbox": {
        "boxstyle": "square,pad=0.4",
        "facecolor": "white",
        "edgecolor": _palette["positive"],
    },
}

cagr_trend_style = _chart_style()
size_growth_style = _chart_style()
value_growth_style = _chart_style()
dispersion_style = _chart_style()
cagr_map_style = _chart_style()

rolling_returns_style = _chart_style(
    xtick_kw=_vertical_years,
    ylabel_kw={"labelpad": 40},
)
distribution_of_returns_style = _chart_style(xtick_kw={"pad": 0})

drawdowns_lines_style = _chart_style(
    title_kw={"pad": 26},
    stat_text_kw=_stat_label(_palette["negative"]),
)
drawdowns_bars_style = _chart_style(
    bar_kw={"alpha": 0.5},
    xtick_kw=_vertical_years,
    ylabel_kw={"labelpad": 35},
    summary_kw=_summary,
)

invest_target_lines_style = _chart_style(
    reference_kw={"linewidth": 1.5, "alpha": 1, "zorder": 2.5}
)
invest_target_bars_style = _chart_style(
    xtick_kw=_vertical_years,
    ylabel_kw={"labelpad": 25},
    summary_kw=_summary,
)

withdrawal_rates_lines_style = _chart_style(
    xlabel_kw={"fontsize": 9},
    ylabel_kw={"fontsize": 9},
    xtick_kw={"which": "both"},
    ytick_kw={"which": "both"},
    reference_kw={
        "color": "#555555",
        "linestyle": ":",
        "linewidth": 1.5,
        "alpha": 1,
        "zorder": 4,
    },
    annotation_kw={
        "color": "#263747",
        "fontweight": "bold",
        "zorder": 7,
        "bbox": {
            "boxstyle": "square",
            "facecolor": "white",
            "edgecolor": _palette["neutral"],
        },
    },
    grid_kw={"which": "both", "alpha": 0.65},
)
withdrawal_rates_bars_style = _chart_style(
    xlabel_kw={"fontsize": 9},
    bar_kw={"width": 0.3},
    xtick_kw=_vertical_years,
    ylabel_kw={"fontsize": 9, "labelpad": 40},
    stat_text_kw=_stat_label(_palette["neutral"]),
)
