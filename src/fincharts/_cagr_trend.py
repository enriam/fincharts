from typing import Any

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import PercentFormatter

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import apply_axes, apply_grid, resolve_style, uses_block
from ._validation import complete_cohort_count
from .styles import cagr_trend_style


def cagr_trend(
    data: pd.Series,
    ax: Axes | None = None,
    title: str = "Portfolio Growth",
    **kwargs: Any,
) -> tuple[Axes, pd.DataFrame]:
    """Show how annualized returns evolve for each investment cohort.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    title
        Heading above the chart.
    **kwargs
        Use nyears to select the horizon (default 20). Set xlabel and ylabel
        for the axes. Use plot_kw for cohort paths and
        highlight_kw for the two extremes.

        Pass Matplotlib keyword blocks as described in fincharts.styles.
        Set use_default_style=False to omit ArcticGates defaults.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    matrix : pandas.DataFrame
        Full CAGR matrix in percent, with durations in rows and start years in
        columns.
    """
    ax = resolve_axes(ax)

    # kwargs
    xlabel = kwargs.get("xlabel", "Years Invested")
    ylabel = kwargs.get("ylabel", "CAGR")
    palette, block = resolve_style(cagr_trend_style, kwargs)
    nyears = kwargs.get("nyears", 20)

    # --- CALCULATIONS
    # calculate CAGR matrix
    pf_cagr = cal.cagr_matrix(data)
    pf_cagr = pf_cagr.T
    # keep only data within nyears
    growth_data = pf_cagr.iloc[:nyears, : complete_cohort_count(len(data), nyears)]
    max_growth_year = growth_data.iloc[-1:, :].idxmax(axis=1)
    min_growth_year = growth_data.iloc[-1:, :].idxmin(axis=1)

    # Keep one-year cohorts visible even when there is no line segment.
    plot_kw = block("plot_kw", color=palette.get("positive_secondary"))
    if nyears == 1:
        plot_kw.setdefault("marker", "o")
    ax.plot(growth_data, **plot_kw)

    x = growth_data.index[-1]
    extremes = [("Max", max_growth_year, 0.95), ("Min", min_growth_year, 0.90)]
    for label, years, y in extremes:
        value = growth_data[years.iloc[0]].iloc[-1]
        color = palette.get("negative" if value < 0 else "positive")
        ax.plot(
            growth_data.loc[:, years],
            **block("highlight_kw", color=color),
        )
        ax.text(
            0.80,
            y,
            f"{label} = {round(value, 1)}%",
            transform=ax.transAxes,
            **block(
                "stat_text_kw",
                color=color,
                horizontalalignment="left",
                verticalalignment="center",
            ),
        )
        ax.scatter(x, value, **block("scatter_kw", color=color, clip_on=False))

    apply_axes(ax, block, title, xlabel, ylabel)
    ax.set_xlim((0.5, 1.5) if nyears == 1 else (1, nyears))
    ax.set_xticks(range(1, nyears + 1))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))

    # NOTE: removing axis limits will lead to weird behaviour of
    # ax.fill_between and will cause axis limits to move freely
    # based on y1
    bottom = growth_data.iloc[0, :].min()
    top = growth_data.iloc[0, :].max()
    if bottom == top:
        bottom, top = bottom - 1, top + 1
    ax.set_ylim(bottom, top)
    if uses_block(kwargs, "fill_kw"):
        for bound, role in ((100, "neutral"), (-100, "negative_secondary")):
            ax.fill_between(
                growth_data.index, bound, **block("fill_kw", color=palette.get(role))
            )

    apply_grid(ax, block("grid_kw"))

    return ax, pf_cagr
