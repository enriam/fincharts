import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from fincharts import invest_target_bars, invest_target_lines
from fincharts.calculations import years_to_goal


def test_first_hit_after_loss_and_repeated_crossings():
    """Count the first target hit even if the balance later falls below it."""
    growth = pd.DataFrame({2000: [90, 100, 80, 110], 2001: [95, 99.99, np.nan, np.nan]})
    assert years_to_goal(growth, 100).to_dict() == {2000: 1}


@pytest.mark.parametrize(
    ("target", "expected", "bounds"),
    [
        (900.25, {2000: 2, 2001: 2}, (2, 2)),
        (900.26, {2000: 3}, (3, 3)),
        (500.25, {2000: 0, 2001: 0, 2002: 0}, (0, 0)),
        (100, {2000: 0, 2001: 0, 2002: 0}, (0, 0)),
        (2000, {}, (100, 0)),
    ],
)
def test_target_views_agree(target, expected, bounds):
    """Check that both chart views report the same successful cohorts and durations."""
    returns = pd.Series(0.0, index=pd.period_range("2000", periods=3, freq="Y"))
    fig, axes = plt.subplots(2)
    try:
        args = {"initial": 500.25, "annual_in": 400, "target": target}
        _, hits = invest_target_bars(returns, axes[0], **args)
        _, growth, first, last = invest_target_lines(returns, axes[1], **args)
        assert hits.to_dict() == expected
        assert (first, last) == bounds
        np.testing.assert_allclose(growth[2000], [0.50025, 0.50025, 0.90025, 1.30025])
        for ax in axes:
            assert f"N = {len(expected)}" in ax.texts[0].get_text().splitlines()
        assert [line.get_xdata()[-1] for line in axes[1].lines[1:]] == list(
            expected.values()
        )
        fig.canvas.draw()
    finally:
        plt.close(fig)


def test_long_target_durations_start_at_zero():
    history = pd.Series(0.0, index=pd.period_range("2000", periods=25, freq="Y"))
    fig, ax = plt.subplots()
    try:
        _, hits = invest_target_bars(history, ax, initial=0, annual_in=1, target=10)
        assert hits.min() == 11
        assert ax.get_ylim()[0] == 0
        assert np.all(np.diff(ax.get_xticks()) == 5)
    finally:
        plt.close(fig)
