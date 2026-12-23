import numpy as np
import pandas as pd

from fincharts.calculations import cagr_growth, calculate_growth


def test_annual_contributions_start_in_year_two():
    """Match projected and historical balances with contributions from year two."""
    projected = cagr_growth(0.10, initial=1000, years=3, annual_in=100)
    historical = calculate_growth(pd.Series([0.10] * 3), initial=1000, annual_in=100)

    np.testing.assert_allclose(projected, [1000, 1100, 1320, 1562])
    np.testing.assert_allclose(historical, projected.iloc[1:])


def test_zero_year_projection_contains_only_initial_capital():
    """Keep only the initial balance when the projection spans zero years."""
    projected = cagr_growth(0.10, initial=1000, years=0, annual_in=100)
    assert projected.to_dict() == {0: 1000}
