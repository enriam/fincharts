from itertools import pairwise

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

import fincharts as fc


@pytest.mark.parametrize("active", [False, True])
@pytest.mark.parametrize(
    "chart",
    [
        fc.cagr_map,
        fc.cagr_trend,
        fc.deviation_from_cagr,
        fc.dispersion,
        fc.distribution_of_returns,
        fc.drawdowns_bars,
        fc.drawdowns_lines,
        fc.invest_target_bars,
        fc.invest_target_lines,
        fc.rolling_returns,
        fc.size_growth,
        fc.value_growth,
    ],
)
def test_embedded_axes(chart, active):
    """Render into the app's figure independently of pyplot's current figure."""
    plt.close("all")
    other = plt.figure() if active else None
    numbers = plt.get_fignums()
    fig = Figure()
    canvas = FigureCanvasAgg(fig)
    engine = fig.get_layout_engine()
    data = pd.Series(
        [0.1, -0.05] * 12, index=pd.period_range("2000", periods=24, freq="Y")
    )
    try:
        if chart is fc.drawdowns_bars:
            axes = fig.subplots(2)
            result = chart(axes, data)
            assert result[:2] == tuple(axes)
            assert fig.get_suptitle() == "Drawdown Duration and Depth"
        else:
            ax = fig.subplots()
            result = chart(data, ax=ax)
            assert (result[0] if isinstance(result, tuple) else result) is ax
            assert ax.has_data()
        canvas.draw()
        assert fig.get_layout_engine() is engine
        assert plt.get_fignums() == numbers
        if other is not None:
            assert not other.axes and not other.get_suptitle()
    finally:
        plt.close("all")


def test_pyplot_fallback():
    """Create a default figure once and reuse its current axes."""
    plt.close("all")
    data = pd.Series([0.1, -0.05])
    try:
        ax = fc.distribution_of_returns(data)
        assert tuple(ax.figure.get_size_inches()) == (10, 6)
        assert fc.distribution_of_returns(data) is ax
    finally:
        plt.close("all")


@pytest.mark.parametrize(
    "chart", [fc.rolling_returns, fc.invest_target_bars, fc.drawdowns_bars, fc.cagr_map]
)
@pytest.mark.parametrize("use_default_style", [True, False])
def test_compact_layout(chart, use_default_style):
    """Check renderer geometry after resizing a standalone figure."""
    plt.close("all")
    data = pd.Series(
        [0.1, -0.05] * 16, index=pd.period_range("1992", periods=32, freq="Y")
    )
    try:
        if chart is fc.drawdowns_bars:
            ax, lower, _ = chart(None, data, use_default_style=use_default_style)
        else:
            result = chart(data, use_default_style=use_default_style)
            ax = result[0] if isinstance(result, tuple) else result
        fig = ax.figure
        fig.set_size_inches(6.4, 4.2)
        FigureCanvasAgg(fig).draw()
        assert ax.title.get_window_extent().y1 <= fig.bbox.y1
        if chart in (fc.rolling_returns, fc.invest_target_bars):
            assert ax.xaxis.label.get_window_extent().y0 >= 0
        elif chart is fc.drawdowns_bars:
            years = [t for t in ax.get_xticklabels() if t.get_text()]
            assert min(t.get_window_extent().y0 for t in years) > lower.bbox.y1
        else:
            scale = ax.collections[0].colorbar.ax.get_xticklabels()
            assert len(scale) == 7
            years = ax.get_yticklabels()
            assert len(years) == len(data)
            for tick in years:
                row = int(tick.get_position()[1])
                assert tick.get_text() == str(data.index[row].year)
            for labels in (years, scale):
                for a, b in pairwise(labels):
                    assert not a.get_window_extent().overlaps(b.get_window_extent())
    finally:
        plt.close("all")
