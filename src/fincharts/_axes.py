from typing import Literal

import matplotlib.pyplot as plt
from matplotlib.axes import Axes


def resolve_axes(
    ax: Axes | None, *, layout: Literal["constrained"] | None = None
) -> Axes:
    """Select the plotting axes, creating a figure only when needed.

    Parameters
    ----------
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    layout
        Layout engine to use only when creating a figure.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Supplied axes, current pyplot axes, or axes on a new figure.
    """
    if ax is not None:
        return ax
    if plt.get_fignums():
        return plt.gca()
    return plt.subplots(figsize=(10, 6), layout=layout)[1]
