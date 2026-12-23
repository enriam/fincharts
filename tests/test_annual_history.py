from functools import partial

import numpy as np
import pandas as pd
import pytest

from fincharts import calculations as cal
from fincharts import distribution_of_returns, rolling_returns


@pytest.mark.parametrize(
    "function",
    [
        cal.calculate_cagr,
        cal.cagr_matrix,
        partial(cal.rolling_cagr, periods=1),
        partial(cal.rolling_cumrets, periods=1),
        partial(cal.growth_matrix, initial=100, annual_in=0),
        partial(cal.calculate_growth, initial=100, annual_in=0),
        cal.length_depth_drawdowns,
        distribution_of_returns,
        partial(rolling_returns, isrolling=True),
    ],
)
@pytest.mark.parametrize(
    "history",
    [
        pd.Series(
            [0.21, pd.NA],
            index=pd.period_range("2020", periods=2, freq="Y"),
            dtype="Float64",
        ),
        pd.Series([0.21, np.inf], index=pd.date_range("2020", periods=2, freq="YS")),
        pd.Series([0.1, 0.2], index=pd.to_datetime(["2020", "2022"])),
        pd.Series([0.1, 0.2], index=pd.to_datetime(["2020", "2020"])),
        pd.Series([0.1, 0.2], index=pd.to_datetime(["2021", "2020"])),
        pd.Series([0.1, 0.2], index=pd.date_range("2020-12-01", periods=2, freq="MS")),
        pd.Series([0.1, 0.2], index=pd.PeriodIndex(["2020-12", "2021-12"], freq="M")),
        pd.Series([0.1, 0.2], index=pd.to_datetime(["2020", None])),
    ],
)
def test_invalid_annual_history(function, history):
    """Reject incomplete or incompatible histories in calendar-based entry points."""
    with pytest.raises(ValueError):
        function(history)


@pytest.mark.parametrize(
    "index",
    [
        pd.date_range("2000", periods=3, freq="YS"),
        pd.period_range("2000", periods=3, freq="Y-JUN"),
    ],
)
def test_annual_outputs(index):
    """Check CAGR values, annual index labels, and the rolling window bounds."""
    s = pd.Series([0.25, -0.2, 0.1], index=index)
    annual_index = index if isinstance(index, pd.PeriodIndex) else index.to_period("Y")
    m = cal.cagr_matrix(s)
    assert m.index.equals(annual_index)
    for period in (1, 2, 3):
        factors = np.array(
            [np.prod(1 + s.iloc[i : i + period]) for i in range(4 - period)]
        )
        rolling = cal.rolling_cagr(s, period)
        assert rolling.index.equals(annual_index[: len(factors)])
        np.testing.assert_allclose(cal.rolling_cumrets(s, period), factors)
        np.testing.assert_allclose(rolling, factors ** (1 / period) - 1)
        np.testing.assert_allclose(m[period].dropna(), (rolling * 100).round(2))
    assert m.isna().sum().tolist() == [0, 1, 2]
    assert cal.calculate_cagr(s) == pytest.approx(1.1 ** (1 / 3) - 1)
    assert cal.calculate_cagr(s.reset_index(drop=True)) == pytest.approx(
        cal.calculate_cagr(s)
    )
    with pytest.raises(ValueError, match="periods"):
        cal.rolling_cagr(s, 4)
