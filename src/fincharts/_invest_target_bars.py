import math
from typing import Any, cast

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import MultipleLocator

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import apply_axes, bar_summary_kwargs, resolve_style
from .styles import invest_target_bars_style


def invest_target_bars(
    data: pd.Series,
    ax: Axes | None = None,
    initial: float = 10_000,
    annual_in: float = 5_000,
    target: float = 250_000,
    **kwargs: Any,
) -> tuple[Axes, pd.Series]:
    """Plot the time each successful cohort takes to reach a capital target.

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
        Set title, xlabel, ylabel and meanlabel for labels. Use
        ymin and ymax to adjust the duration scale.

        Use bar_kw for durations, scatter_kw for endpoints, summary_kw
        for statistics and reference_kw for horizontal guides.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    years_to_goal : pandas.Series
        First elapsed year at or above the target by successful start year,
        including year zero.
    """
    # --- CHECK ARGUMENTS
    ax = resolve_axes(ax, layout="constrained")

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
    xlabel = kwargs.get("xlabel", "Start Year")
    ylabel = kwargs.get("ylabel", "Years Invested")
    meanlabel = kwargs.get("meanlabel", "Avg")
    palette, block = resolve_style(invest_target_bars_style, kwargs)

    # --- CALCULATIONS
    pf_growth = cal.growth_matrix(data, initial, annual_in)
    years_to_goal = cal.years_to_goal(pf_growth, target)

    if years_to_goal.empty:
        summary = "N = 0"
        ymax: float = len(data)
    else:
        years_min = years_to_goal.min()
        years_avg = math.ceil(years_to_goal.mean())
        years_max = years_to_goal.max()
        summary = (
            f"N = {len(years_to_goal)}\nMax = {years_max}\n"
            f"{meanlabel} = {years_avg}\nMin = {years_min}"
        )
        ymax = years_max

    ymin = kwargs.get("ymin", 0)
    ymax = kwargs.get("ymax", ymax)
    base, precision = 2, 0
    ymax = cal.round_to_multiple(ymax, base, precision) + base
    ymin = cal.round_to_multiple(ymin, base, precision) - base
    ymin = max(ymin, 0)  # avoid negative ymin

    positive = palette.get("positive")
    ax.bar(
        years_to_goal.index,
        years_to_goal,
        **block("bar_kw", color=palette.get("positive_secondary")),
    )
    ax.scatter(
        years_to_goal.index,
        years_to_goal,
        **block("scatter_kw", color=positive),
    )
    ax.text(
        0.96,
        1,
        summary,
        transform=ax.transAxes,
        **bar_summary_kwargs(block, positive, verticalalignment="top"),
    )

    first_year = cast(int, pf_growth.columns[0])
    last_year = cast(int, pf_growth.columns[-1])
    ax.set_xlim(first_year - 1, last_year + 1)
    ax.xaxis.set_major_locator(MultipleLocator(5 if len(data) >= 5 else 1))
    ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.tick_params(axis="x", which="both", bottom=False)
    ax.tick_params(axis="y", which="both", left=False, labelleft=False)
    ax.set_ylim(ymin, ymax)
    ax.spines[:].set_visible(False)
    apply_axes(
        ax,
        block,
        title,
        xlabel,
        ylabel,
    )

    reference = block("reference_kw", color=positive)
    guide = block(
        "guide_text_kw",
        color=positive,
        horizontalalignment="right",
        verticalalignment="center",
    )
    for val in np.arange(ymin, ymax, step=base):
        ax.axhline(val, **reference)
        ax.text(first_year - 2, val, str(round(val)), **guide)
    ax.axhline(ymin + 0.01, **reference)
    return ax, years_to_goal
