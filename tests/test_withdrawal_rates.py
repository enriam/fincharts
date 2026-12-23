from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.collections import PolyCollection

from fincharts import withdrawal_rates_bars, withdrawal_rates_lines
from fincharts.calculations import safe_rates, withdrawal_rates


def annual(values):
    """Build an annual return series from values starting in 2000."""
    return pd.Series(
        values, index=pd.period_range("2000", periods=len(values), freq="Y")
    )


@pytest.mark.parametrize("preserve", [0, 50, 100])
def test_each_rate_reaches_terminal_balance(preserve):
    """Simulate withdrawals and verify the terminal balance at each horizon."""
    returns = np.tile([0.12, -0.15, 0.03, -0.05], 5)
    observed, estimated = withdrawal_rates(annual(returns), preserve)
    assert estimated.shape == observed.shape == (40, 6)
    projection = round(np.prod(1 + returns) ** (1 / len(returns)) - 1, 4)
    assert estimated.columns.tolist() == [str(y) for y in range(2000, 2006)]
    for start, year in enumerate(estimated):
        history = returns[start:]
        factors = 1 + np.r_[history, np.full(40 - len(history), projection)]
        assert observed[year].count() == len(history)
        pd.testing.assert_series_equal(
            observed[year].dropna(), estimated[year].iloc[: len(history)]
        )
        for horizon, rate in estimated[year].items():
            balance = 1.0
            for factor in factors[:horizon]:
                balance = (balance - rate) * factor
            assert balance == pytest.approx(preserve / 100, abs=1e-12)


def test_minimum_history_and_chart_inputs():
    """Render both rate charts with the minimum supported annual history."""
    real, est = withdrawal_rates(annual(np.zeros(15)), 0)
    np.testing.assert_allclose(est["2000"], 1 / np.arange(1, 41))
    assert real.loc[16:].isna().all().all()
    fig, axes = plt.subplots(2)
    try:
        assert withdrawal_rates_bars(est.loc[15], real.loc[15], axes[0]) is axes[0]
        _, minima = withdrawal_rates_lines(est, axes[1], wr_real=real)
        pd.testing.assert_series_equal(minima, est.min(axis=1))
        assert axes[1].get_xlim() == (15, 40)
        fig.canvas.draw()
    finally:
        plt.close(fig)


@pytest.mark.parametrize(
    "values", [[0] * 14, [0] * 15 + [np.nan, 0], [0] * 15 + [-1], [0] * 15 + [np.inf]]
)
def test_invalid_history(values):
    """Reject short histories and unsupported return values."""
    with pytest.raises(ValueError):
        withdrawal_rates(annual(values), 0)


def test_missing_calendar_year():
    """Reject an annual history with a gap in its calendar years."""
    with pytest.raises(ValueError, match="consecutive"):
        withdrawal_rates(annual([0] * 17).drop(pd.Period("2005", freq="Y")), 0)


def test_missing_return_invalidates_subsequent_single_path_rates():
    """Keep rates unknown from the first missing return onward."""
    rates = safe_rates(pd.Series([0.0, np.nan, 0.1]), 0.5)
    np.testing.assert_allclose(rates, [0.5, np.nan, np.nan])


def test_long_history_and_extended_projections() -> None:
    """Extending the horizon preserves existing rates and eligible starts."""
    data = annual(np.tile([0.1, -0.05, 0.02], 18))
    observed, estimated = withdrawal_rates(data, 25)
    assert estimated.shape == (54, 40)
    longer_observed, longer_estimated = withdrawal_rates(data, 25, max_years=60)
    pd.testing.assert_frame_equal(longer_observed.loc[:54], observed)
    pd.testing.assert_frame_equal(longer_estimated.loc[:54], estimated)
    assert longer_observed.loc[55:].isna().all().all()
    assert np.isfinite(longer_estimated.loc[60]).all()


@pytest.mark.parametrize("max_years", [0, -1, 15.5, True])
def test_invalid_projection_horizon(max_years: Any) -> None:
    with pytest.raises(ValueError, match="max_years"):
        withdrawal_rates(annual(np.zeros(15)), 0, max_years=max_years)


@pytest.mark.parametrize(
    ("options", "limits"),
    [
        ({}, (15, 40)),
        ({"xmax": 25}, (15, 25)),
        ({"xmin": 20, "xmax": 50}, (20, 50)),
        ({"xmin": 10}, (10, 40)),
    ],
)
def test_withdrawal_paths_and_bands_cover_axis(
    options: dict[str, int], limits: tuple[int, int]
) -> None:
    """Estimated paths and both background bands span the selected window."""
    data = annual(np.zeros(32))
    observed, estimated = withdrawal_rates(data, 0, max_years=limits[1])
    fig, ax = plt.subplots()
    try:
        _, minima = withdrawal_rates_lines(estimated, ax, wr_real=observed, **options)
        assert ax.get_xlim() == limits
        assert bool(ax.texts) == (limits[0] <= 30 <= limits[1])
        np.testing.assert_allclose(minima.loc[limits[1]], 1 / limits[1])
        for line in ax.lines[: estimated.shape[1]]:
            x, y = np.asarray(line.get_xydata()).T
            assert x[0] <= limits[0]
            assert x[-1] >= limits[1]
            assert np.isfinite(y).all()
        bands = [c for c in ax.collections if isinstance(c, PolyCollection)]
        assert len(bands) == 2
        for band in bands:
            (path,) = band.get_paths()
            assert path.get_extents().xmin <= limits[0]
            assert path.get_extents().xmax >= limits[1]
    finally:
        plt.close(fig)


def test_incomplete_withdrawal_estimates() -> None:
    _, estimated = withdrawal_rates(annual(np.zeros(32)), 0)
    with pytest.raises(ValueError, match="max_years=50"):
        withdrawal_rates_lines(estimated, xmax=50)
    with pytest.raises(ValueError, match="complete withdrawal estimates"):
        withdrawal_rates_lines(estimated.drop(index=20))
    with pytest.raises(ValueError, match="xmin < xmax"):
        withdrawal_rates_lines(estimated, xmin=40)
