import matplotlib as mpl
import numpy as np
from matplotlib import colors
from matplotlib.typing import ColorType

# --- DEFINITIONS
# base colors to create colormaps for positive and negative returns

# ArcticGates Palette
BLUE = "#678096FF"
LIGHT_BLUE = "#ACC2CFFF"
RED = "#A12A19FF"
ORANGE = "#CD5733FF"
OLIVE = "#979461FF"
VANILLA = "#F4E7C5FF"


# --- TOOLS
def sequential_cmap(base_clr: ColorType) -> colors.ListedColormap:
    """Create a linear color gradient from the supplied color to white.

    Parameters
    ----------
    base_clr
        Matplotlib color at the dark end of the gradient.

    Returns
    -------
    cmap : matplotlib.colors.ListedColormap
        A sequence of 256 opaque colors interpolated in RGB space.
    """

    # get RGB code for base_clr
    base_rgb = mpl.colors.to_rgb(base_clr)
    # create and populate np array [r, g, b, alpha]
    n = 256  # RGB spectrum
    vals = np.ones((n, 4))
    vals[:, 0] = np.linspace(base_rgb[0], 1, n)
    vals[:, 1] = np.linspace(base_rgb[1], 1, n)
    vals[:, 2] = np.linspace(base_rgb[2], 1, n)
    # Note: vals[:, 3] is the alpha channel and remains 1
    # create and return colormap
    return colors.ListedColormap(vals)


def cagr_colormap(negative: ColorType, positive: ColorType) -> colors.ListedColormap:
    """Combine the two return gradients while avoiding pure white at zero."""
    losses = sequential_cmap(negative)(np.linspace(0.1, 0.90, 128))
    gains = sequential_cmap(positive).reversed()(np.linspace(0.05, 1, 128))
    return colors.ListedColormap(np.vstack((losses, gains)), name="cagr_matrix")
