"""Optional Aubergine keyword templates."""

from typing import Any

from matplotlib.colors import ListedColormap

from .charts import validate_chart_name


def aubergine_style(name: str) -> dict[str, Any]:
    """Build fresh Matplotlib kwargs for one fincharts function."""
    validate_chart_name(name)
    ink, plum, copper = "#302237", "#542B65", "#B4451D"
    paper, grid, muted = "#FCF9F3", "#DCD3CB", "#605462"
    palette = {
        "positive": plum,
        "positive_secondary": "#9473A3",
        "negative": copper,
        "negative_secondary": "#DA895A",
        "neutral": "#11726C",
        "neutral_secondary": "#9FCBC0",
    }
    if name == "drawdowns_lines":
        palette["positive"] = copper
    if name == "withdrawal_rates_lines":
        palette["negative"] = "none"
        palette["positive_secondary"] = "#468B81"
    title = {
        "fontsize": 18,
        "fontfamily": "DejaVu Serif",
        "fontweight": "bold",
        "color": ink,
    }
    ticks = {"which": "both", "length": 0, "labelsize": 8, "colors": muted}
    label = {"color": ink, "fontsize": 10, "fontweight": "normal"}
    guide = name.endswith("_bars") or name == "rolling_returns"
    stat: dict[str, Any] = {"fontsize": 9, "fontweight": "bold"}
    if name in ("drawdowns_lines", "withdrawal_rates_bars"):
        stat.update(
            color="white",
            bbox={
                "facecolor": copper
                if name == "drawdowns_lines"
                else palette["neutral"],
                "edgecolor": "none",
                "boxstyle": "round,pad=0.28",
            },
        )
    return {
        "use_default_style": False,
        "palette": palette,
        "title_kw": {
            **title,
            "loc": "left",
            "pad": 30 if name == "drawdowns_lines" else 15,
        },
        "suptitle_kw": {**title, "x": 0.025, "ha": "left"},
        "xlabel_kw": {**label, "labelpad": 9},
        "ylabel_kw": label.copy(),
        "xtick_kw": ticks.copy(),
        "ytick_kw": ticks.copy(),
        "background_kw": {"facecolor": paper},
        "spines_kw": {"visible": False},
        "grid_kw": {
            "axis": "y",
            "color": grid,
            "linewidth": 0.65,
            "linestyle": (0, (3, 3)),
        },
        "plot_kw": {
            "linewidth": 1.55 if name == "drawdowns_lines" else 0.95,
            "alpha": 0.87 if name == "drawdowns_lines" else 0.44,
            "solid_capstyle": "round",
        },
        "estimated_plot_kw": {"linestyle": "--", "alpha": 0.28},
        "highlight_kw": {"linewidth": 2.4, "solid_capstyle": "round", "zorder": 4},
        "scatter_kw": {"s": 25, "zorder": 4, "edgecolors": paper, "linewidths": 0.65},
        "highlight_scatter_kw": {
            "s": 50,
            "zorder": 6,
            "edgecolors": paper,
            "linewidths": 1.2,
        },
        "bar_kw": {"width": 0.36 if guide else 0.68, "zorder": 2.5},
        "estimated_bar_kw": {"hatch": "///", "alpha": 0.5},
        "barh_kw": {"height": 0.73},
        **(
            {"fill_kw": {"alpha": 0.12}}
            if name in ("withdrawal_rates_lines", "drawdowns_lines")
            else {}
        ),
        "reference_kw": {"color": grid, "linewidth": 0.7, "linestyle": (0, (3, 3))}
        if guide
        else {
            **({"color": palette["neutral"]} if name == "size_growth" else {}),
            "linewidth": 1.25,
            "linestyle": "--",
            "alpha": 0.82,
        },
        "guide_text_kw": {"color": muted, "fontsize": 8},
        "stat_text_kw": stat,
        "summary_kw": {
            "color": ink,
            "fontsize": 8,
            "fontweight": "bold",
            "bbox": {
                "facecolor": paper,
                "edgecolor": "none",
                "boxstyle": "round,pad=0.45",
            },
        },
        "annotation_kw": {"fontsize": 9, "fontweight": "bold"},
        "inside_annotation_kw": {"color": "white"},
        "outside_annotation_kw": {"color": ink},
        "legend_kw": {"fontsize": 8, "labelcolor": ink, "frameon": False},
        "heatmap_kw": {
            "cmap": ListedColormap(
                [
                    "#8B3219",
                    "#C75929",
                    "#E9965E",
                    "#F8D8B6",
                    "#E9DBEB",
                    "#C1A3CA",
                    "#92649F",
                    "#542B65",
                ]
            ),
            "edgecolor": paper,
            "linewidth": 0.32,
            "snap": True,
        },
        "cell_text_kw": {"fontsize": 6},
        "colorbar_kw": {"extendrect": True, "drawedges": True, "extendfrac": "auto"},
        "colorbar_label_kw": label.copy(),
        "colorbar_tick_kw": {**ticks, "labelsize": 7},
        "colorbar_outline_kw": {"visible": False},
        "colorbar_dividers_kw": {"color": paper},
    }
