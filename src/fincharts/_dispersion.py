from collections.abc import Iterable
from typing import Any

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import FormatStrFormatter

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import (
    apply_axes,
    apply_grid,
    growth_line_style,
    resolve_style,
    uses_block,
)
from ._validation import complete_cohort_count
from .styles import dispersion_style


def dispersion(
    data: pd.Series,
    cagr: float | None = None,
    ax: Axes | None = None,
    nyears: int = 10,
    show_years: Iterable[int | np.integer] | None = None,
    **kwargs: Any,
) -> tuple[Axes, pd.DataFrame]:
    """Show the spread of cohort growth around a constant growth path.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    cagr
        Reference annual growth rate in decimal units. With None, use the
        full-history CAGR.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    nyears
        Investment horizon in years, from one through the length of the
        history.
    show_years
        Start years to draw. With None, draw all eligible cohorts. The
        returned paths include every eligible cohort.
    **kwargs
        Set title, xlabel and ylabel for the axes and cagr_label for
        the reference growth rate.

        Use plot_kw for cohorts, highlight_kw for highlighted paths and
        stat_text_kw for labels. Set use_default_style=False for native styling.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    growth_data : pandas.DataFrame
        Growth multiples for complete cohorts, with elapsed years in rows and
        start years in columns.
    """
    return _plot_dispersion(
        data,
        ax,
        nyears,
        kwargs,
        template=dispersion_style,
        show_average=False,
        cagr=cagr,
        show_years=show_years,
    )


def _plot_dispersion(
    data: pd.Series,
    ax: Axes | None,
    nyears: int,
    kwargs: dict[str, Any],
    *,
    template: dict[str, dict[str, Any]],
    show_average: bool,
    cagr: float | None = None,
    show_years: Iterable[int | np.integer] | None = None,
) -> tuple[Axes, pd.DataFrame]:
    """Draw cohort paths and label either the average or the extreme start years."""
    palette, block = resolve_style(template, kwargs)
    ax = resolve_axes(ax)

    # kwargs
    title = kwargs.get("title", "Deviation from CAGR")
    xlabel = kwargs.get("xlabel", "Years Invested")
    ylabel = kwargs.get("ylabel", "Portfolio Growth")
    cagr_label = kwargs.get("cagr_label", "CAGR")

    # --- CALCULATIONS
    # Portfolios growths
    ini_val = 1  # initial value in thousands
    contrib = 0  # annual contribution in thousands
    pf_growth = cal.growth_matrix(data, ini_val, contrib)

    # CAGR growth
    cagr = cal.calculate_cagr(data) if cagr is None else cagr
    cagr_growth = cal.cagr_growth(cagr, ini_val, len(data))

    # --- CREATE CHART
    growth_data = pf_growth.iloc[
        : nyears + 1, : complete_cohort_count(len(data), nyears)
    ]
    cagr_growth = cagr_growth.iloc[: nyears + 1]
    columns = growth_data.columns if show_years is None else show_years

    def line_style(key: str, role: str) -> dict[str, Any]:
        if show_average:
            return block(key, color=palette.get(role))
        return growth_line_style(block, key, palette, role)

    for col in columns:
        path = growth_data[col]
        role = "positive_secondary" if path.iloc[-1] > 1 else "negative"
        ax.plot(
            path.index,
            path,
            **line_style("plot_kw", role),
        )

    yavg = round(cagr_growth.iloc[nyears], 1)
    reference_role = "negative" if yavg < 1 else "positive"
    reference_color = palette.get(reference_role)
    ax.plot(cagr_growth, **line_style("highlight_kw", reference_role))

    endings = growth_data.iloc[nyears]
    ymax, ymin = endings.max(), endings.min()
    if show_average:
        avg_label = kwargs.get("medianlabel", "Avg")
        xpos = 0.90
        labels = [
            (0.15, f"Max (x{round(ymax, 1)})", reference_color),
            (0.10, f"{avg_label} (x{yavg})", reference_color),
            (0.05, f"Min (x{round(ymin, 1)})", palette.get("positive")),
        ]
    else:
        xpos = 0.80
        labels = [
            (0.10, f"Max: {endings.idxmax()} (x{round(ymax, 1)})", reference_color),
            (
                0.05,
                f"Min: {endings.idxmin()} (x{round(ymin, 1)})",
                palette.get("positive"),
            ),
        ]
    for y, label, color in labels:
        ax.text(
            xpos,
            y,
            label,
            transform=ax.transAxes,
            **block(
                "stat_text_kw",
                color=color,
                horizontalalignment="left",
                verticalalignment="center",
            ),
        )
    ax.text(
        0.15,
        0.9,
        f"{cagr_label} = {round(cagr * 100, 1)}%",
        transform=ax.transAxes,
        **block(
            "stat_text_kw",
            color=palette.get("positive"),
            horizontalalignment="center",
            verticalalignment="center",
        ),
    )

    ax.set_xlim(0, nyears)
    ax.set_xticks(range(nyears + 1))
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FormatStrFormatter("%0.1f"))
    ax.set_ylim(0.1, max(10, round(ymax + 5, -1)))
    # Keep the logarithmic grid and scale labels without protruding ticks.
    if kwargs.get("use_default_style", True):
        ax.tick_params(axis="y", which="minor", length=template["ytick_kw"]["length"])
    apply_axes(ax, block, title, xlabel, ylabel)
    if uses_block(kwargs, "fill_kw"):
        for bound, role in ((100, "neutral"), (0.1, "negative_secondary")):
            ax.fill_between(
                growth_data.index,
                1,
                bound,
                **block("fill_kw", color=palette.get(role)),
            )
    apply_grid(ax, block("grid_kw"), minor_y=True)
    return ax, growth_data
