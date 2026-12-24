import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from fincharts import (
    cagr_trend,
    dispersion,
    size_growth,
    value_growth,
)

CHARTS = [cagr_trend, dispersion, size_growth, value_growth]


@pytest.mark.parametrize("chart", CHARTS)
@pytest.mark.parametrize(
    ("values", "years"), [([0.125], 1), ([-0.1, 0.2, 0.05], 1), ([0.1, 0.2], 2)]
)
def test_complete_cohorts(chart, values, years):
    """Include every complete window, even for one year or a single cohort."""
    history = pd.Series(
        values, index=pd.period_range("2000", periods=len(values), freq="Y")
    )
    factors = 1 + np.asarray(values)
    windows = np.lib.stride_tricks.sliding_window_view(factors, years)
    fig, ax = plt.subplots()
    try:
        if chart in (size_growth, value_growth):
            _, high, low = chart(
                history, ax=ax, initial=1000, annual_in=100, nyears=years
            )
            balances = np.ones(len(windows))
            for year, rates in enumerate(windows.T):
                balances = (balances + (0.1 if year else 0)) * rates
            np.testing.assert_allclose([low, high], [balances.min(), balances.max()])
        elif chart is cagr_trend:
            chart(history, ax=ax, nyears=years)
            plotted = [line.get_ydata()[-1] for line in ax.lines[: len(windows)]]
            np.testing.assert_allclose(
                plotted, np.round(100 * (windows.prod(axis=1) ** (1 / years) - 1), 2)
            )
        else:
            _, paths = chart(history, ax=ax, nyears=years)
            assert paths.columns.tolist() == history.index.year[: len(windows)].tolist()
            np.testing.assert_allclose(paths.iloc[-1], windows.prod(axis=1))
        fig.canvas.draw()
    finally:
        plt.close(fig)


@pytest.mark.parametrize("chart", CHARTS)
def test_horizon_beyond_history(chart):
    """Explain why no cohort can cover the requested horizon."""
    history = pd.Series([0.1], index=pd.period_range("2000", periods=1, freq="Y"))
    fig, ax = plt.subplots()
    try:
        with pytest.raises(ValueError, match="nyears"):
            chart(history, ax=ax, nyears=2)
    finally:
        plt.close(fig)


def test_dispersion_annotations_preserve_paths():
    history = pd.Series(
        [0.1, 0.2, -0.1], index=pd.period_range("2000", periods=3, freq="Y")
    )
    fig, axes = plt.subplots(2)
    try:
        options = {"nyears": 2, "cagr": 0.05, "show_years": [2000]}
        default, paths = dispersion(history, ax=axes[0], **options)
        reference, other = dispersion(
            history, ax=axes[1], annotations="reference", **options
        )
        pd.testing.assert_frame_equal(paths, other)
        for a, b in zip(default.lines, reference.lines, strict=True):
            np.testing.assert_array_equal(a.get_xydata(), b.get_xydata())
        assert [t.get_text() for t in default.texts][:2] == [
            "Max: 2000 (x1.3)",
            "Min: 2001 (x1.1)",
        ]
        assert [t.get_text() for t in reference.texts][:3] == [
            "Max (x1.3)",
            "Ref (x1.1)",
            "Min (x1.1)",
        ]
        with pytest.raises(ValueError, match="annotations"):
            dispersion(history, annotations="unknown")
    finally:
        plt.close(fig)
