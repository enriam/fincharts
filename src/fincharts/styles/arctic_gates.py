"""Reusable Matplotlib keyword arguments for the ArcticGates style."""

from typing import Any

from ..colors import BLUE, LIGHT_BLUE, OLIVE, ORANGE, RED, VANILLA

_title = {"fontsize": 14, "fontweight": "bold"}
_label = {"fontsize": 10, "fontweight": "bold", "color": "grey"}
_ticks = {"labelsize": 8, "labelcolor": "grey", "length": 0}

arctic_gates_style: dict[str, dict[str, Any]] = {
    "palette": {
        "positive": BLUE,
        "positive_secondary": LIGHT_BLUE,
        "negative": RED,
        "negative_secondary": ORANGE,
        "neutral": OLIVE,
        "neutral_secondary": VANILLA,
    },
    "title_kw": _title.copy(),
    "suptitle_kw": _title.copy(),
    "xlabel_kw": {**_label, "labelpad": 10},
    "ylabel_kw": _label.copy(),
    "xtick_kw": _ticks.copy(),
    "ytick_kw": _ticks.copy(),
    "plot_kw": {"linewidth": 1, "linestyle": "solid", "alpha": 1},
    "estimated_plot_kw": {"linestyle": "--"},
    "observed_bar_kw": {"alpha": 1},
    "estimated_bar_kw": {"hatch": "///", "alpha": 0.5},
    "legend_kw": {
        "loc": "upper right",
        "fontsize": 8,
        "labelcolor": "grey",
        "framealpha": 1,
    },
    "highlight_scatter_kw": {"s": 30, "zorder": 6},
    "highlight_kw": {"linewidth": 1.5, "linestyle": "solid", "alpha": 1},
    "scatter_kw": {"s": 20, "alpha": 1, "zorder": 3},
    "fill_kw": {"alpha": 0.1},
    "grid_kw": {"color": "lightgrey", "linewidth": 0.7, "linestyle": "solid"},
    "spines_kw": {"color": "silver"},
    "background_kw": {"facecolor": "none"},
    "stat_text_kw": {"fontsize": 8, "fontweight": "bold"},
    "bar_kw": {"width": 0.5, "alpha": 0.8, "zorder": 2.5},
    "reference_kw": {"linewidth": 0.5, "alpha": 0.4},
    "guide_text_kw": {"fontsize": 8},
    "heatmap_kw": {"edgecolor": "white", "linewidth": 0.5, "snap": True},
    "cell_text_kw": {"color": "black", "fontsize": 6},
    "colorbar_kw": {"extendrect": True, "drawedges": True, "extendfrac": "auto"},
    "colorbar_label_kw": {"color": "grey"},
    "colorbar_tick_kw": {"color": "grey", "labelcolor": "dimgrey", "labelsize": 7},
    "colorbar_outline_kw": {"edgecolor": "white"},
    "colorbar_dividers_kw": {"color": "white"},
    "barh_kw": {"alpha": 0.7},
    "inside_annotation_kw": {"color": "white"},
    "outside_annotation_kw": {"color": "black"},
    "annotation_kw": {"fontsize": 8},
    "summary_kw": {"fontsize": 8},
}

default_style = arctic_gates_style
