import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from fincharts import drawdowns_bars, drawdowns_lines
from fincharts.calculations import length_depth_drawdowns
from fincharts.styles import aubergine_style, portfolio_charts_style


def annual(values: list[float]) -> pd.Series:
    """Build an annual return series from values starting in 2000."""
    return pd.Series(
        values, index=pd.period_range("2000", periods=len(values), freq="Y")
    )


def test_later_cohort_keeps_full_loss_path():
    """Keep the full loss path even when an earlier cohort has a shorter path."""
    lengths, depths, paths = length_depth_drawdowns(annual([1, -0.1, -0.1, -0.5]))
    assert lengths.to_dict() == {2000: 1, 2001: 3, 2002: 2, 2003: 1}
    np.testing.assert_allclose(depths, [-0.19, -0.595, -0.55, -0.5])
    np.testing.assert_allclose(paths[2001], [-0.1, -0.19, -0.595])
    np.testing.assert_allclose(paths[2000], [-0.19, np.nan, np.nan])


def test_interim_recovery_and_total_loss():
    """Include temporary recovery and subsequent total loss in the duration."""
    lengths, depths, paths = length_depth_drawdowns(annual([-0.5, 1, -1, 1]))
    assert lengths.to_list() == [4, 2, 2, 0]
    assert depths.to_list() == [-1, -1, -1, 0]
    assert paths[2000].to_list() == [-0.5, 0, -1, -1]


@pytest.mark.parametrize(
    ("returns", "duration"),
    [
        ([-0.25, -0.25], 2),  # Still open
        ([-0.25, -0.25, 1.0, 0.1], 3),  # Recovery before the final observation
        ([-0.5, 1.0], 2),  # Exactly back to initial capital
        ([-0.5, 1.0, -0.5, 1.0], 4),  # Interim recovery
        ([0.25, -0.5, 1.0], 2),  # First loss after a gain
    ],
)
def test_duration_includes_observed_recovery(returns, duration):
    data = annual(returns)
    lengths, _, _ = length_depth_drawdowns(data)
    assert lengths.iloc[0] == duration
    fig, axes = plt.subplots(3)
    try:
        ax = drawdowns_lines(data, axes[0])
        np.testing.assert_array_equal(ax.lines[-2].get_xdata(), [duration, duration])
        bars, _, stats = drawdowns_bars(axes[1:], data)
        assert bars.patches[0].get_height() == stats["longest"] == duration
    finally:
        plt.close(fig)


def test_cohorts_without_losses():
    """Report zero statistics and no markers for a loss-free history."""
    data = annual([0.0, 0.125])
    lengths, depths, paths = length_depth_drawdowns(data)
    assert lengths.to_dict() == depths.to_dict() == {2000: 0, 2001: 0}
    assert paths.empty
    fig, axes = plt.subplots(3)
    try:
        assert drawdowns_lines(data, axes[0]) is axes[0]
        assert not axes[0].collections
        _, _, stats = drawdowns_bars(axes[1:], data)
        assert stats == {"longest": 0, "deepest": 0, "ulcer index": 0}
        assert all(ax.collections[0].get_offsets().size == 0 for ax in axes[1:])
        fig.canvas.draw()
    finally:
        plt.close(fig)


def test_bar_markers_only_for_start_years_with_losses():
    """Place duration and depth markers only on cohorts with losses."""
    fig, axes = plt.subplots(2)
    try:
        drawdowns_bars(axes, annual([1.0, -0.25, 0.5]))
        np.testing.assert_allclose(axes[0].collections[0].get_offsets(), [[2001, 2]])
        np.testing.assert_allclose(
            axes[1].collections[0].get_offsets(), [[2001, -0.25]]
        )
    finally:
        plt.close(fig)


@pytest.mark.parametrize(
    "data", [annual([]), annual([np.nan]), annual([0, 0, 0]).iloc[::2]]
)
def test_invalid_annual_history(data):
    """Reject empty, nonfinite, and nonconsecutive annual histories."""
    with pytest.raises(ValueError):
        length_depth_drawdowns(data)


@pytest.mark.parametrize("native", [False, True])
def test_duration_highlights_the_year_tick(native):
    fig, ax = plt.subplots(layout="constrained")
    try:
        drawdowns_lines(annual([-0.05] * 8), ax, use_default_style=not native)
        for size in [(10, 6), (6.4, 4.2)]:
            fig.set_size_inches(*size)
            fig.canvas.draw()
            years = ax.get_xticklabels()
            (duration,) = [t for t in years if t.get_text() == "8"]
            assert all(t.get_text() != "8" for t in ax.texts)
            assert (duration.get_bbox_patch() is None) == native
            box = duration.get_window_extent()
            assert box.y0 == pytest.approx(years[7].get_window_extent().y0)
            assert (box.x0 + box.x1) / 2 == pytest.approx(
                ax.transData.transform((8, 0))[0]
            )
            assert box.y1 < ax.title.get_window_extent().y0
    finally:
        plt.close(fig)


@pytest.mark.parametrize("style", [{}, aubergine_style("drawdowns_lines")])
def test_shading_stops_and_resumes_at_zero_crossings(style):
    fig, ax = plt.subplots()
    try:
        drawdowns_lines(annual([-0.5, 1.5, -0.5]), ax, **style)
        first, second = ax.collections[0].get_paths()
        assert first.vertices[:, 0].max() == pytest.approx(1 + 0.5 / 0.75)
        assert second.vertices[:, 0].min() == pytest.approx(2 + 0.25 / 0.625)
        assert second.vertices[:, 0].max() == 3
        assert all(path.vertices[:, 1].max() <= 1e-12 for path in (first, second))
    finally:
        plt.close(fig)


def test_shading_follows_crossing_paths_and_stops_at_missing_data():
    fig, axes = plt.subplots(2)
    try:
        drawdowns_lines(annual([-0.25, -0.5, 1.5]), axes[0])
        envelope = axes[0].collections[0].get_paths()[0]
        # At the intersection the lower boundary is -1/3, not the
        # straight line connecting the two annual minima.
        assert envelope.contains_point((1 + 2 / 9, -0.32))
        assert not envelope.contains_point((1 + 2 / 9, -0.35))

        drawdowns_lines(annual([-0.1, 1, -0.5]), axes[1])
        first = axes[1].collections[0].get_paths()[0]
        assert first.vertices[:, 0].max() == pytest.approx(1 + 0.1 / 0.9)
    finally:
        plt.close(fig)


def test_portfolio_charts_drawdowns_stay_unshaded():
    fig, ax = plt.subplots()
    try:
        drawdowns_lines(
            annual([-0.5, 1.5]), ax, **portfolio_charts_style("drawdowns_lines")
        )
        assert not ax.collections
    finally:
        plt.close(fig)
