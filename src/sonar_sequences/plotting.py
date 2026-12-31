"""Plots of sonar sequences. This module needs matplotlib."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator

from .properties import correlation


def plot_correlation(a, b=None, ax=None):
    """Draw the correlation surface of a and b as 3D bars, as in the thesis.

    With ``b`` omitted, draw the autocorrelation of ``a``. The axes u (rows) and
    v (columns) are counted from 1. Return the matplotlib axes; call
    ``matplotlib.pyplot.show()`` to see the figure. Every cell is a 3D bar, so
    sequences longer than about 100 are slow to draw.
    """
    surface = correlation(a, a if b is None else b)
    if ax is None:
        ax = plt.figure().add_subplot(projection="3d")
    u, v = np.indices(surface.shape) + 1
    width = 0.8
    ax.bar3d(
        v.ravel() - width / 2,
        u.ravel() - width / 2,
        0,
        width,
        width,
        surface.ravel(),
        color="0.6",
        edgecolor="0.2",
        linewidth=0.3,
    )
    ax.set(xlabel="v", ylabel="u", zlabel=r"$\Psi$")
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    # Same viewpoint as MATLAB's bar3, where u grows towards the viewer.
    ax.invert_yaxis()
    ax.view_init(elev=30, azim=-127.5)
    return ax
