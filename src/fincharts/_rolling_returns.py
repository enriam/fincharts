from typing import Any, cast

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import MultipleLocator

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import apply_axes, resolve_style
from ._validation import finite_values, validate_annual_index
from .styles import rolling_returns_style


def rolling_returns(
    data: pd.Series,
    ax: Axes | None = None,
    periods: int = 10,
    *,
    isrolling: bool = False,
    **kwargs: Any,
) -> tuple[Axes, pd.Series]:
    """Plot annualized returns by rolling window start year.

    Parameters
    ----------
    data
        Annual decimal returns or, when isrolling is True, precomputed decimal
        CAGRs indexed by start year.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    periods
        Window length in years, bounded to the available history. Ignored for
        precomputed rates.
    isrolling
        Set to True when data already contains annualized returns by window
        start year.
    **kwargs
        Set title, xlabel and ylabel for labels. Use xmin and xmax
        for start years and ymin and ymax for decimal return limits. Pass
        bar_kw for bars, scatter_kw for endpoints and reference_kw for guides.

        Pass Matplotlib keyword blocks as described in fincharts.styles.
        Set use_default_style=False to omit ArcticGates defaults.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    rates : pandas.Series
        Plotted decimal CAGRs indexed by window start year.
    """
    if isrolling:
        validate_annual_index(data.index)
        finite_values(data)
    # --- CHECK ARGUMENTS
    ax = resolve_axes(ax, layout="constrained")

    title = kwargs.get("title", "Rolling CAGR")
    xlabel = kwargs.get("xlabel", "Start Year")
    ylabel = kwargs.get("ylabel", "CAGR")
    palette, block = resolve_style(rolling_returns_style, kwargs, signed_bars=True)

    # check input parameters
    nperiods = periods
    if nperiods > len(data):  # periods is too long
        nperiods = len(data)
    elif nperiods < 1:  # periods is invalid
        nperiods = 1

    # --- CALCULATIONS
    # convert data to rolling CAGR
    pf_cagr = data.copy() if isrolling else cal.rolling_cagr(data, nperiods)
    # Both paths have validated a temporal index. Keep the original index.
    index = cast(pd.DatetimeIndex | pd.PeriodIndex, pf_cagr.index)
    # extract kwargs
    xmin = kwargs.get("xmin", index.year[0] - 1)
    xmax = kwargs.get("xmax", index.year[-1] + 1)
    ymax = kwargs.get("ymax", pf_cagr.max()) + 0.02
    ymin = kwargs.get("ymin", pf_cagr.min())

    # Use the Matplotlib color cycle for signs when ArcticGates is disabled.
    positive = palette["positive"]
    negative = palette["negative"]
    bar_colors = [
        palette.get("positive_secondary", positive)
        if val >= 0
        else palette.get("negative_secondary", negative)
        for val in pf_cagr
    ]
    point_colors = [positive if val >= 0 else negative for val in pf_cagr]
    values = cast(Any, pf_cagr.values)
    ax.bar(index.year, values, **block("bar_kw", color=bar_colors))
    ax.scatter(index.year, values, **block("scatter_kw", color=point_colors))
    annual = periods == 1 and kwargs.get("use_default_style", True)
    rule_color = rolling_returns_style["grid_kw"]["color"] if annual else positive
    ax.axhline(0.0005, **block("reference_kw", color=rule_color))

    ax.set_xlim(left=xmin, right=xmax)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.tick_params(axis="y", which="both", left=False, labelleft=False)
    ax.spines[:].set_visible(False)
    apply_axes(
        ax,
        block,
        title,
        xlabel,
        ylabel,
    )

    # Percentage guides replace numeric y ticks.
    base, precision = 0.05, 2
    ytop = cal.round_to_multiple(ymax, base, precision)
    ybottom = cal.round_to_multiple(ymin, base, precision)
    for val in np.arange(ybottom, ytop + 0.05, 0.05):
        color = negative if val < 0 else positive
        ax.axhline(
            val,
            **block("reference_kw", color=rule_color if annual else color),
        )
        ax.text(
            cast(float, xmin) - 1,
            val,
            f"{round(val * 100)}%",
            **block(
                "guide_text_kw",
                color=rolling_returns_style["ytick_kw"]["labelcolor"]
                if annual
                else color,
                horizontalalignment="right",
                verticalalignment="center",
            ),
        )

    return ax, pf_cagr
