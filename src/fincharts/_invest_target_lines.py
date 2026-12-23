from typing import Any, cast

import pandas as pd
from matplotlib.axes import Axes

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import apply_axes, apply_grid, resolve_style, uses_block
from .styles import invest_target_lines_style


def invest_target_lines(
    data: pd.Series,
    ax: Axes | None = None,
    initial: float = 10_000,
    annual_in: float = 5_000,
    target: float = 250_000,
    **kwargs: Any,
) -> tuple[Axes, pd.DataFrame, int, int]:
    """Trace cohort balances up to their first target crossing.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    initial
        Capital invested at the start of year one.
    annual_in
        Contribution added before each annual return from year two onward, in
        the same units as initial.
    target
        Capital required to reach the objective, in the same units as initial.
    **kwargs
        Set title, xlabel and ylabel to customize the chart text.

        Use plot_kw for cohort paths, reference_kw for the target,
        scatter_kw for first hits and stat_text_kw for the cohort count.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    growth : pandas.DataFrame
        Balances in thousands by elapsed year and start year, including the
        initial balance at year zero.
    min_year : int
        Shortest time to the target, or 100 if no cohort succeeds.
    max_year : int
        Longest time to the target, or zero if no cohort succeeds.
    """
    # --- CHECK ARGUMENTS
    ax = resolve_axes(ax)

    # check money quantities
    if initial < 0:
        msg = 'argument "start_val" must be positive'
        raise ValueError(msg)
    if annual_in < 0:
        msg = 'argument "annual_contrib" must be positive'
        raise ValueError(msg)
    if target < 0:
        msg = 'argument "goal" must be positive'
        raise ValueError(msg)

    # kwargs
    title = kwargs.get("title", "Time to Target")
    xlabel = kwargs.get("xlabel", "Years Invested")
    ylabel = kwargs.get("ylabel", "Portfolio Value")
    palette, block = resolve_style(invest_target_lines_style, kwargs)

    growth = cal.growth_matrix(data, initial, annual_in)
    hits = cal.years_to_goal(growth, target)
    pf_growth = growth / 1_000
    pf_goal = target / 1_000
    min_year, max_year = (100, 0) if hits.empty else (int(hits.min()), int(hits.max()))
    chart_periods = max(30, max_year)
    max_val = pf_goal

    ax.axhline(
        pf_goal,
        **block("reference_kw", color=palette.get("neutral")),
    )
    plot_kw = block("plot_kw", color=palette.get("positive_secondary"))
    scatter_kw = block("scatter_kw", color=palette.get("positive_secondary"))
    for start, duration in hits.items():
        path = pf_growth.loc[:duration, cast(int, start)]
        final_value = path.iloc[-1]
        max_val = max(max_val, final_value)
        ax.plot(path, **plot_kw)
        ax.scatter(duration, final_value, **scatter_kw)

    ax.text(
        0.15,
        0.9,
        f"N = {len(hits)}",
        transform=ax.transAxes,
        **block(
            "stat_text_kw",
            color=palette.get("positive"),
            horizontalalignment="center",
            verticalalignment="center",
        ),
    )
    ax.set_xticks(range(chart_periods + 1))
    ax.tick_params(axis="x", bottom=False, top=False, labeltop=True)
    ax.set_xlim(0, chart_periods)
    top = max_val * 1.1 if max_val > 0 else 1
    ax.set_ylim(0, top)
    ax.yaxis.set_major_formatter("{x:,g} K")
    apply_axes(ax, block, title, xlabel, ylabel)
    if uses_block(kwargs, "fill_kw"):
        ax.fill_between(
            (0, chart_periods),
            pf_goal,
            top * 10,
            **block("fill_kw", color=palette.get("neutral")),
        )
    apply_grid(ax, block("grid_kw"))
    return ax, pf_growth, min_year, max_year
