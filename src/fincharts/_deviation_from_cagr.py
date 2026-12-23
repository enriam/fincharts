from typing import Any

import pandas as pd
from matplotlib.axes import Axes

from ._dispersion import _plot_dispersion
from .styles import deviation_from_cagr_style


def deviation_from_cagr(
    data: pd.Series,
    ax: Axes | None = None,
    nyears: int = 15,
    **kwargs: Any,
) -> tuple[Axes, pd.DataFrame]:
    """Compare cohort growth with compounding at the full-history CAGR.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    nyears
        Investment horizon in years, from one through the length of the
        history.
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
        data, ax, nyears, kwargs, template=deviation_from_cagr_style, show_average=True
    )
