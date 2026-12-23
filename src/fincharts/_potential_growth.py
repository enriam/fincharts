from typing import Any

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.text import Text
from matplotlib.ticker import FormatStrFormatter
from matplotlib.transforms import ScaledTranslation, Transform

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import (
    BlockResolver,
    apply_axes,
    apply_grid,
    growth_line_style,
    resolve_style,
    uses_block,
)
from ._validation import complete_cohort_count
from .styles import size_growth_style, value_growth_style


def size_growth(
    data: pd.Series,
    ax: Axes | None = None,
    initial: float = 10_000,
    annual_in: float = 10_000,
    nyears: int = 15,
    **kwargs: Any,
) -> tuple[Axes, float | np.floating, float | np.floating]:
    """Plot cohort paths in multiples of initial capital.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    initial
        Positive starting capital in the same units as the contributions.
    annual_in
        Contribution added before each annual return from year two onward, in
        the same units as initial.
    nyears
        Investment horizon in years, from one through the length of the
        history.
    **kwargs
        Set title, xlabel and ylabel to customize the chart text.

        Use plot_kw for cohorts, highlight_kw for highlighted paths and
        stat_text_kw for labels. Set use_default_style=False for native styling.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    max_last_val : float
        Highest ending balance in multiples of initial capital.
    min_last_val : float
        Lowest ending balance in multiples of initial capital.
    """
    if initial <= 0:
        raise ValueError('argument "initial" must be positive')
    ini_val = 1.0
    contrib = annual_in / initial
    pf_growth = cal.growth_matrix(data, initial, annual_in) / initial
    growth_data = pf_growth.iloc[
        : nyears + 1, : complete_cohort_count(len(data), nyears)
    ]

    palette, block = resolve_style(size_growth_style, kwargs)
    ax, max_last_val, min_last_val, txt_max, txt_min = _potential_growth(
        growth_data,
        ax,
        ini_val,
        contrib,
        nyears,
        palette,
        block,
        kwargs,
    )

    # texts for max and min values
    if txt_min is None:
        txt_max.set_text(f" Max = Min: [x{round(max_last_val, 1)}]")
    else:
        txt_max.set_text(f" Max: [x{round(max_last_val, 1)}]")
        txt_min.set_text(f" Min: [x{round(min_last_val, 1)}]")

    # y axis
    ax.set_yscale("log")  # we want log axis to account for percent growth
    ax.yaxis.set_major_formatter(FormatStrFormatter("%0.1f"))

    # NOTE: removing axis limits will lead to weird behaviour of
    # ax.fill_between and will cause axis limits to move freely
    # based on y1
    ytop = round(max(10, ax.get_ylim()[1]), -1)
    ax.set_ylim(0.1, ytop)
    ax.axhline(1, **block("reference_kw"))
    if uses_block(kwargs, "fill_kw"):
        for bound, role in ((1000, "neutral"), (0.1, "negative_secondary")):
            ax.fill_between(
                growth_data.index,
                1,
                bound,
                **block("fill_kw", color=palette.get(role)),
            )

    return ax, max_last_val, min_last_val


def value_growth(
    data: pd.Series,
    ax: Axes | None = None,
    initial: float = 10_000,
    annual_in: float = 10_000,
    nyears: int = 15,
    **kwargs: Any,
) -> tuple[Axes, float | np.floating, float | np.floating]:
    """Plot cohort paths in thousands of monetary units.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    initial
        Positive starting capital in the same units as the contributions.
    annual_in
        Contribution added before each annual return from year two onward, in
        the same units as initial.
    nyears
        Investment horizon in years, from one through the length of the
        history.
    **kwargs
        Set title, xlabel and ylabel to customize the chart text.

        Use plot_kw for cohorts, highlight_kw for highlighted paths and
        stat_text_kw for labels. Set use_default_style=False for native styling.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    max_last_val : float
        Highest ending balance in thousands of monetary units.
    min_last_val : float
        Lowest ending balance in thousands of monetary units.
    """
    ini_val = initial / 1_000
    contrib = annual_in / 1_000
    pf_growth = cal.growth_matrix(data, initial, annual_in) / 1_000
    growth_data = pf_growth.iloc[
        : nyears + 1, : complete_cohort_count(len(data), nyears)
    ]

    palette, block = resolve_style(value_growth_style, kwargs)
    ax, max_last_val, min_last_val, txt_max, txt_min = _potential_growth(
        growth_data,
        ax,
        ini_val,
        contrib,
        nyears,
        palette,
        block,
        kwargs,
    )

    # texts for max and min values
    txt_max.set(text=f" {round(max_last_val):,.0f} K")
    if txt_min is not None:
        txt_min.set_text(f" {round(min_last_val):,.0f} K")

    # y axis
    ax.yaxis.set_major_formatter("{x:,.0f} K")

    # NOTE: removing axis limits will lead to weird behaviour of
    # ax.fill_between and will cause axis limits to move freely
    # based on y1
    bottom = 0  # portfolio can't go negative
    top = float(max_last_val) * 1.03
    ax.set_ylim(bottom, top)
    if uses_block(kwargs, "fill_kw"):
        ax.fill_between(
            growth_data.index,
            top * 10,
            ini_val,
            **block("fill_kw", color=palette.get("neutral")),
        )
        ax.fill_between(
            growth_data.index,
            ini_val,
            **block("fill_kw", color=palette.get("negative_secondary")),
        )

    return ax, max_last_val, min_last_val


class _MinimumLabel(Text):
    """Move only the lower label when the endpoints are close on screen."""

    def __init__(self, maximum: Text, **kwargs: Any) -> None:
        self.maximum = maximum
        super().__init__(**kwargs)

    def get_transform(self) -> Transform:
        transform = super().get_transform()
        if self.axes is None or transform is not self.axes.transData:
            return transform
        high = transform.transform(self.maximum.get_position())[1]
        low = transform.transform(self.get_position())[1]
        gap = (high - low) * 72 / self.axes.figure.dpi
        shift = gap - 1.4 * float(self.get_fontsize())
        if shift >= 0:
            return transform
        return transform + ScaledTranslation(
            0, shift / 72, self.axes.figure.dpi_scale_trans
        )


def _potential_growth(
    growth_data: pd.DataFrame,
    ax: Axes | None,
    initial: float,
    annual_in: float,
    nyears: int,
    palette: dict[str, Any],
    block: BlockResolver,
    kwargs: dict[str, Any],
) -> tuple[Axes, float | np.floating, float | np.floating, Text, Text | None]:
    """Plot paths in display units and return their extrema and label artists."""
    ax = resolve_axes(ax, layout="constrained")

    # check money quantities
    if initial <= 0:
        msg = 'argument "initial" must be positive'
        raise ValueError(msg)
    if annual_in < 0:
        msg = 'argument "annual_in" must be nonnegative'
        raise ValueError(msg)

    # kwargs
    title = kwargs.get("title", "Portfolio Growth")
    xlabel = kwargs.get("xlabel", "Years Invested")
    ylabel = kwargs.get("ylabel", "Portfolio Value")
    endings = growth_data.iloc[-1]
    x = growth_data.index[-1]
    ax.plot(
        growth_data.index,
        growth_data,
        **block("plot_kw", color=palette.get("positive_secondary")),
    )
    labels: list[Text] = []
    for year, value in (
        (endings.idxmax(), endings.max()),
        (endings.idxmin(), endings.min()),
    ):
        role = "negative" if value < initial else "positive"
        color = palette.get(role)
        ax.plot(
            growth_data[year], **growth_line_style(block, "highlight_kw", palette, role)
        )
        options = block(
            "stat_text_kw",
            color=color,
            horizontalalignment="left",
            verticalalignment="center",
        )
        if not labels:
            labels.append(ax.text(x * 1.01, value, "", **options))
        elif value != endings.max():
            minimum = _MinimumLabel(
                labels[0], x=x * 1.01, y=value, **{"clip_on": False, **options}
            )
            ax.add_artist(minimum)
            labels.append(minimum)
        ax.scatter(x, value, **block("scatter_kw", color=color, clip_on=False))

    ax.set_xlim(0, nyears)
    ax.set_xticks(range(nyears + 1))
    apply_axes(ax, block, title, xlabel, ylabel)
    apply_grid(ax, block("grid_kw"))
    return (
        ax,
        endings.max(),
        endings.min(),
        labels[0],
        labels[1] if len(labels) == 2 else None,
    )
