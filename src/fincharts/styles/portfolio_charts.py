"""Optional PortfolioCharts keyword templates."""

from typing import Any

from . import charts


def portfolio_charts_style(name: str) -> dict[str, Any]:
    """Return fresh PortfolioCharts kwargs for a public chart function name.

    Pass the result with **kwargs. Each call creates independent blocks
    so applications can customize individual properties before plotting.
    """
    if not hasattr(charts, f"{name}_style") or name == "default":
        raise ValueError(f"Unknown chart name: {name!r}")

    blue, red, ink = "#4AACC5", "#C0504D", "#595959"
    orange = "#F49E0D"
    gray = "#DCDCDC"
    label = {"color": ink, "fontsize": 10, "fontweight": "bold"}
    ticks = {
        "which": "both",
        "color": gray,
        "labelcolor": ink,
        "labelsize": 8,
        "length": 0,
    }
    palette = {
        "positive": blue,
        "negative": red,
        "positive_secondary": "#85C6D6",
        "negative_secondary": "#E6B8B7",
        "neutral": "#9BBB59",
        "neutral_secondary": "#D7E4BD",
    }
    withdrawal = name == "withdrawal_rates_lines"
    if withdrawal:
        palette.update(negative="none", positive="#39879C")
    if name == "drawdowns_lines":
        palette.update(positive=red)
    if name == "withdrawal_rates_bars":
        palette.update(neutral=orange, positive="#39879C")
    guide = name.endswith("_bars") or name == "rolling_returns"
    accent = {"color": orange} if withdrawal else {}
    title = {"color": ink, "fontsize": 14, "fontweight": "bold"}
    if name == "drawdowns_lines":
        title.update(pad=26)
    box = {"facecolor": "white", "edgecolor": "#D9D9D9", "boxstyle": "square,pad=0.35"}
    stat: dict[str, Any] = {"fontsize": 9, "fontweight": "bold"}
    if name in ("drawdowns_lines", "withdrawal_rates_bars"):
        stat.update(
            color="white",
            bbox={
                "boxstyle": "square,pad=0.2",
                "facecolor": red if name.startswith("draw") else "#B97400",
                "edgecolor": "none",
            },
        )
    return {
        "use_default_style": False,
        "palette": palette,
        "title_kw": title.copy(),
        "suptitle_kw": title.copy(),
        "xlabel_kw": {**label, "labelpad": 9},
        "ylabel_kw": {
            **label,
            **({"labelpad": 52} if name == "drawdowns_bars" else {}),
        },
        "xtick_kw": ticks.copy(),
        "ytick_kw": ticks.copy(),
        "grid_kw": {"color": gray, "linewidth": 0.65, "linestyle": "-"},
        "spines_kw": {"color": gray, "linewidth": 0.7},
        "background_kw": {"facecolor": "white"},
        "plot_kw": {"linewidth": 0.92, "alpha": 0.82},
        "estimated_plot_kw": {"linestyle": "--", "alpha": 0.5},
        "highlight_kw": {**accent, "linewidth": 2.2, "alpha": 1},
        "scatter_kw": {"s": 18, "zorder": 3},
        "highlight_scatter_kw": {**accent, "s": 32, "zorder": 6},
        "bar_kw": {"width": 0.72, "alpha": 0.97, "zorder": 2.5},
        "estimated_bar_kw": {"hatch": "///", "alpha": 0.45},
        "barh_kw": {"height": 0.87},
        **({"fill_kw": {"alpha": 0.21}} if withdrawal else {}),
        "reference_kw": {"color": gray, "linewidth": 0.65}
        if guide
        else {**accent, "linewidth": 1.1, "linestyle": ":", "alpha": 0.85},
        "stat_text_kw": stat,
        "guide_text_kw": {"color": ink, "fontsize": 8},
        "summary_kw": {"fontsize": 8, "color": ink, "bbox": box},
        "annotation_kw": {"fontsize": 8},
        "inside_annotation_kw": {"color": "white"},
        "outside_annotation_kw": {"color": ink},
        "legend_kw": {"fontsize": 8, "labelcolor": ink, "frameon": False},
        "heatmap_kw": {"edgecolor": "white", "linewidth": 0.35, "snap": True},
        "cell_text_kw": {"fontsize": 6},
        "colorbar_kw": {"extendrect": True, "drawedges": True, "extendfrac": "auto"},
        "colorbar_label_kw": label,
        "colorbar_tick_kw": {**ticks, "labelsize": 7},
        "colorbar_outline_kw": {"edgecolor": "white"},
        "colorbar_dividers_kw": {"color": "white"},
    }
