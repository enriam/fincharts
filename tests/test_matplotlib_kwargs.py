from copy import deepcopy

import matplotlib as mpl
import numpy as np
import pandas as pd
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_rgba
from matplotlib.figure import Figure

import fincharts as fc
from fincharts.styles import default_style

DATA = pd.Series(
    [0.1, -0.2, 0.3, -0.1], index=pd.period_range("2000", periods=4, freq="Y")
)


def axes():
    fig = Figure(figsize=(7, 5))
    FigureCanvasAgg(fig)
    return fig.subplots()


@pytest.mark.parametrize(
    ("chart", "options"),
    [
        (fc.cagr_trend, {"nyears": 2}),
        (fc.rolling_returns, {"isrolling": True}),
        (fc.distribution_of_returns, {}),
        (fc.invest_target_lines, {"target": 15000}),
    ],
)
def test_explicit_and_implicit_defaults_render_identically(chart, options):
    def render(style):
        ax = axes()
        chart(DATA, ax, **options, **style)
        ax.figure.canvas.draw()
        return bytes(ax.figure.canvas.buffer_rgba())

    assert render({}) == render(default_style)


def test_one_app_style_across_all_three_charts():
    style = {
        "plot_kw": {
            "lw": 2,
            "c": "teal",
            "marker": "D",
            "markevery": 2,
            "solid_capstyle": "round",
        },
        "highlight_kw": {"linestyle": ":"},
        "title_kw": {"size": 16, "fontstyle": "italic"},
        "xlabel_kw": {"fontfamily": "serif"},
        "bar_kw": {"width": 0.65, "hatch": "//"},
        "barh_kw": {"height": 0.5, "alpha": 0.4},
        "annotation_kw": {"bbox": {"facecolor": "gold"}},
        "scatter_kw": {"c": "navy", "marker": "s"},
    }
    original = deepcopy(style)
    defaults = deepcopy(default_style)
    trend, rolling, distribution = axes(), axes(), axes()
    _, matrix = fc.cagr_trend(DATA, trend, nyears=2, **style)
    _, rates = fc.rolling_returns(DATA, rolling, isrolling=True, **style)
    fc.distribution_of_returns(DATA, distribution, **style)
    for ax in (trend, rolling, distribution):
        ax.figure.canvas.draw()
        assert ax.title.get_fontsize() == 16
        assert ax.title.get_fontstyle() == "italic"
        assert ax.title.get_fontweight() == "bold"
        assert ax.xaxis.label.get_fontfamily() == ["serif"]
    assert trend.lines[0].get_linewidth() == 2
    assert trend.lines[0].get_color() == "teal"
    assert trend.lines[0].get_markevery() == 2
    assert trend.lines[-1].get_linestyle() == ":"
    assert matrix.shape == (4, 4)
    pd.testing.assert_series_equal(rates, DATA)
    assert rolling.patches[0].get_width() == pytest.approx(0.65)
    assert rolling.patches[0].get_hatch() == "//"
    assert rolling.collections[0].get_facecolors()[0] == pytest.approx(to_rgba("navy"))
    assert distribution.patches[0].get_height() == pytest.approx(0.5)
    assert distribution.texts[0].get_bbox_patch().get_facecolor() == to_rgba("gold")
    assert style == original
    assert default_style == defaults


def test_palette_and_explicit_overrides():
    ax = axes()
    fc.rolling_returns(
        DATA,
        ax,
        isrolling=True,
        xlabel_kw={"color": "red"},
        xtick_kw={"labelcolor": "blue"},
        palette={"negative_secondary": "purple"},
        bar_kw={"alpha": 0.5},
    )
    assert ax.patches[1].get_facecolor() == to_rgba("purple", 0.5)
    assert ax.patches[0].get_facecolor() == to_rgba(
        default_style["palette"]["positive_secondary"], 0.5
    )
    assert ax.xaxis.label.get_color() == "red"
    ax = axes()
    fc.distribution_of_returns(DATA, ax, barh_kw={"color": "navy", "alpha": 0.9})
    assert all(bar.get_facecolor() == to_rgba("navy", 0.9) for bar in ax.patches)


def test_native_style_without_arctic_gates():
    with mpl.rc_context({"lines.linewidth": 3.5, "axes.titlesize": 19}):
        ax = axes()
        fc.cagr_trend(
            DATA, ax, nyears=1, use_default_style=False, plot_kw={"marker": "x"}
        )
        assert ax.lines[0].get_linewidth() == 3.5
        assert ax.lines[0].get_marker() == "x"
        assert ax.title.get_fontsize() == 19
        assert ax.patch.get_alpha() != 0


def test_invalid_plot_property_reaches_matplotlib():
    with pytest.raises(AttributeError, match="invalid_property"):
        fc.cagr_trend(DATA, axes(), nyears=2, plot_kw={"invalid_property": 1})


def test_deferred_render_keeps_cycle_colors():
    with mpl.rc_context({"axes.prop_cycle": mpl.cycler(color=["teal", "purple"])}):
        ax = axes()
        fc.rolling_returns(DATA, ax, isrolling=True, use_default_style=False)
    ax.figure.canvas.draw()
    assert ax.patches[0].get_facecolor() == to_rgba("teal")
    assert ax.patches[1].get_facecolor() == to_rgba("purple")
    assert to_rgba(ax.lines[0].get_color()) == to_rgba("teal")
    assert to_rgba(ax.texts[0].get_color()) == to_rgba("purple")
    assert to_rgba(ax.texts[-1].get_color()) == to_rgba("teal")


@pytest.mark.parametrize(
    ("chart", "options"),
    [
        (fc.cagr_trend, {"nyears": 2}),
        (fc.rolling_returns, {"isrolling": True}),
        (fc.distribution_of_returns, {}),
    ],
)
def test_shared_blocks_and_unknown_name(chart, options):
    ax = axes()
    with pytest.warns(UserWarning, match="plto_kw") as caught:
        chart(DATA, ax, **options, **default_style, plto_kw={"lw": 2})
    assert len(caught) == 1
    assert ax.get_facecolor()[-1] == 0
    ax = axes()
    chart(DATA, ax, **options, background_kw={"fc": "orange"})
    assert ax.get_facecolor() == to_rgba("orange")


def test_background_alpha_only_keeps_existing_color():
    ax = axes()
    ax.set_facecolor("ivory")
    fc.cagr_trend(DATA, ax, nyears=2, background_kw={"alpha": 0.4})
    assert ax.get_facecolor() == to_rgba("ivory", 0.4)


def test_duplicate_aliases_in_one_block_are_rejected():
    with pytest.raises(TypeError, match="aliases"):
        fc.cagr_trend(DATA, axes(), nyears=2, plot_kw={"lw": 2, "linewidth": 1})


@pytest.mark.parametrize(
    "chart", [fc.size_growth, fc.value_growth, fc.dispersion, fc.deviation_from_cagr]
)
def test_growth_style_blocks_preserve_paths(chart):
    original = chart(DATA, ax=axes(), nyears=2)
    ax = axes()
    result = chart(
        DATA,
        ax=ax,
        nyears=2,
        xlabel_kw={"color": "purple"},
        plot_kw={"lw": 2, "marker": "D", "markevery": 2},
        highlight_kw={"ls": "--", "lw": 3},
        fill_kw={"alpha": 0.25},
        grid_kw={"color": "gold"},
        scatter_kw={"s": 45},
        reference_kw={"color": "navy"},
        stat_text_kw={"size": 11},
        title_kw={"fontstyle": "italic"},
    )
    ax.figure.canvas.draw()
    assert result[0] is ax
    assert ax.get_yscale() == ("linear" if chart is fc.value_growth else "log")
    for before, after in zip(original[0].lines, ax.lines, strict=True):
        assert after.get_xydata() == pytest.approx(before.get_xydata())
    assert ax.lines[0].get_markevery() == 2
    assert ax.lines[0].get_linewidth() == 2
    assert ax.lines[3].get_linewidth() == 3
    assert ax.lines[3].get_linestyle() == "--"
    assert ax.collections[-1].get_alpha() == 0.25
    assert ax.get_xgridlines()[0].get_color() == "gold"
    assert ax.texts[0].get_fontsize() == 11
    assert ax.xaxis.label.get_color() == "purple"
    assert ax.title.get_fontstyle() == "italic"
    if chart in (fc.size_growth, fc.value_growth):
        assert result[1:] == original[1:]
        assert ax.collections[0].get_sizes()[0] == 45
        if chart is fc.size_growth:
            assert ax.lines[-1].get_color() == "navy"
    else:
        pd.testing.assert_frame_equal(result[1], original[1])
        assert ax.yaxis.get_minor_ticks()[0].gridline.get_color() == "gold"


def test_dispersion_selected_cohorts_and_custom_reference():
    ax, paths = fc.dispersion(
        DATA,
        ax=axes(),
        nyears=2,
        show_years=[2002, 2000],
        cagr=0.1,
        palette={"negative": "crimson", "positive_secondary": "teal"},
        grid_kw={"visible": False},
    )
    assert list(paths.columns) == [2000, 2001, 2002]
    assert [line.get_color() for line in ax.lines[:2]] == ["teal", "crimson"]
    assert ax.lines[-1].get_ydata()[-1] == pytest.approx(1.21)
    assert not any(line.get_visible() for line in ax.get_ygridlines())


@pytest.mark.parametrize(
    "chart", [fc.size_growth, fc.value_growth, fc.dispersion, fc.deviation_from_cagr]
)
def test_growth_native_mode(chart):
    with mpl.rc_context({"lines.linewidth": 2.25}):
        ax = chart(DATA, ax=axes(), nyears=2, use_default_style=False)[0]
        assert ax.lines[0].get_linewidth() == 2.25
        assert not any(
            isinstance(artist, mpl.collections.PolyCollection)
            for artist in ax.collections
        )


def test_drawdown_lines_styles():
    ax = axes()
    assert (
        fc.drawdowns_lines(
            DATA,
            ax,
            plot_kw={"lw": 2, "marker": "D"},
            fill_kw={"alpha": 0.3},
            reference_kw={"c": "navy", "ls": ":"},
            stat_text_kw={"size": 12, "bbox": None},
            xlabel_kw={"color": "purple"},
            background_kw={"facecolor": "ivory"},
        )
        is ax
    )
    ax.figure.canvas.draw()
    assert ax.lines[0].get_marker() == "D"
    assert ax.lines[0].get_linewidth() == 2
    assert all(line.get_color() == "navy" for line in ax.lines[-2:])
    assert ax.collections[0].get_alpha() == 0.3
    assert ax.xaxis.label.get_color() == "purple"
    assert ax.get_facecolor() == to_rgba("ivory")
    assert all(
        text.get_fontsize() == 12 and text.get_bbox_patch() is None for text in ax.texts
    )


def test_drawdown_panels_preserve_figure_background():
    fig = Figure(facecolor="ivory")
    FigureCanvasAgg(fig)
    top, bottom, other = fig.subplots(3)
    original = other.get_facecolor()
    first, second, stats = fc.drawdowns_bars(
        [top, bottom],
        DATA,
        bar_kw={"width": 0.6},
        scatter_kw={"s": 40},
        summary_kw={"size": 10},
        ylabel_kw={"color": "red"},
        suptitle_kw={"size": 16, "color": "navy"},
    )
    fig.canvas.draw()
    assert (first, second) == (top, bottom)
    assert fig.get_facecolor() == to_rgba("ivory")
    assert other.get_facecolor() == original
    assert fig.texts[0].get_color() == "navy"
    assert top.texts[-1].get_fontsize() == 10
    assert stats["longest"] == max(bar.get_height() for bar in top.patches)
    assert stats["deepest"] == min(bar.get_height() for bar in bottom.patches)
    for ax in (top, bottom):
        assert ax.get_facecolor()[-1] == 0
        assert ax.patches[0].get_width() == pytest.approx(0.6)
        assert ax.collections[0].get_sizes()[0] == 40
        assert ax.yaxis.label.get_color() == "red"


@pytest.mark.parametrize(
    "options,alpha",
    [
        ({}, 0),
        ({"background_kw": {"fc": "orange"}}, 1),
        ({"use_default_style": False}, 1),
    ],
)
def test_drawdown_new_figure_background(options, alpha):
    import matplotlib.pyplot as plt

    top, bottom, _ = fc.drawdowns_bars(None, DATA, **options)
    try:
        top.figure.canvas.draw()
        for ax in (top, bottom):
            assert ax.get_facecolor()[-1] == alpha
            if "background_kw" in options:
                assert ax.get_facecolor() == to_rgba("orange")
    finally:
        plt.close(top.figure)


@pytest.mark.parametrize("target", [0, 15000, 1_000_000])
def test_target_chart_styles_preserve_first_hits(target):
    style = {
        "plot_kw": {"lw": 2, "marker": "D"},
        "reference_kw": {"color": "purple", "ls": ":"},
        "scatter_kw": {"s": 36, "c": "teal"},
        "bar_kw": {"width": 0.65, "hatch": "//"},
        "summary_kw": {"bbox": None, "size": 9},
        "guide_text_kw": {"color": "green"},
        "stat_text_kw": {"fontstyle": "italic"},
        "fill_kw": {"alpha": 0.2},
    }
    lines, _, first, last = fc.invest_target_lines(
        DATA, axes(), target=target, xlabel_kw={"color": "red"}, **style
    )
    bars, hits = fc.invest_target_bars(
        DATA, axes(), target=target, xlabel_kw={"color": "red"}, **style
    )
    for ax in (lines, bars):
        ax.figure.canvas.draw()
        assert ax.xaxis.label.get_color() == "red"
        assert ax.lines[0].get_color() == "purple"
        assert ax.lines[0].get_linestyle() == ":"
    assert (first, last) == ((100, 0) if hits.empty else (hits.min(), hits.max()))
    assert [line.get_xdata()[-1] for line in lines.lines[1:]] == list(hits)
    assert [bar.get_height() for bar in bars.patches] == list(hits)
    assert lines.texts[0].get_fontstyle() == "italic"
    assert lines.collections[-1].get_alpha() == 0.2
    assert bars.texts[0].get_bbox_patch() is None
    assert bars.texts[1].get_color() == "green"
    if not hits.empty:
        assert lines.lines[1].get_linewidth() == 2
        assert lines.collections[0].get_sizes()[0] == 36
        assert bars.patches[0].get_hatch() == "//"
        assert bars.patches[0].get_width() == pytest.approx(0.65)


def test_investment_target_stands_out_and_accepts_overrides():
    ax, *_ = fc.invest_target_lines(DATA, axes(), target=15000)
    target, path = ax.lines[:2]
    assert target.get_linewidth() > path.get_linewidth()
    assert target.get_alpha() > default_style["reference_kw"]["alpha"]
    assert path.get_zorder() < target.get_zorder() < ax.collections[0].get_zorder()
    custom, *_ = fc.invest_target_lines(
        DATA, axes(), target=15000, reference_kw={"lw": 0.6, "alpha": 0.3, "zorder": 1}
    )
    line = custom.lines[0]
    assert line.get_linewidth() == 0.6
    assert line.get_alpha() == 0.3
    assert line.get_zorder() == 1
    assert line.get_ydata() == target.get_ydata()


def test_native_investment_targets():
    with mpl.rc_context({"lines.linewidth": 2.25}):
        lines, *_ = fc.invest_target_lines(
            DATA, axes(), target=15000, use_default_style=False
        )
        bars, _ = fc.invest_target_bars(
            DATA, axes(), target=15000, use_default_style=False
        )
    assert lines.lines[0].get_linewidth() == 2.25
    assert lines.lines[0].get_alpha() is None
    assert lines.lines[1].get_linewidth() == 2.25
    assert bars.texts[0].get_bbox_patch() is None
    assert not any(
        isinstance(c, mpl.collections.PolyCollection) for c in lines.collections
    )


def test_withdrawal_bar_layers_and_legend():
    estimated = pd.Series([0.04, 0.05, 0.06], index=[2000, 2001, 2002])
    observed = estimated.copy()
    observed.iloc[-1] = float("nan")
    ax = fc.withdrawal_rates_bars(
        estimated,
        observed,
        axes(),
        xlabel_kw={"color": "red"},
        bar_kw={"width": 0.6},
        estimated_bar_kw={"hatch": "xx", "alpha": 0.35},
        legend_kw={"frameon": False},
        stat_text_kw={"size": 10},
        guide_text_kw={"color": "purple"},
    )
    ax.figure.canvas.draw()
    assert ax.patches[0].get_hatch() == "xx"
    assert ax.patches[0].get_alpha() == 0.35
    assert ax.patches[3].get_alpha() == 1
    assert ax.patches[3].get_width() == pytest.approx(0.6)
    assert ax.collections[0].get_offsets()[-1, 1] == 0.06
    assert ax.get_legend().get_patches()[1].get_hatch() == "xx"
    assert not ax.get_legend().get_frame_on()
    assert ax.texts[0].get_fontsize() == 10
    assert ax.texts[1].get_color() == "purple"
    assert ax.xaxis.label.get_color() == "red"


@pytest.mark.parametrize("compare", [True, False])
def test_withdrawal_lines_overrides(compare):
    data = pd.DataFrame(
        {2000: np.linspace(0.05, 0.04, 26), 2001: np.linspace(0.06, 0.05, 26)},
        index=range(15, 41),
    )
    observed = data if compare else None
    ax, mins = fc.withdrawal_rates_lines(
        data,
        axes(),
        wr_real=observed,
        plot_kw={"lw": 2},
        estimated_plot_kw={"ls": ":", "lw": 0.7},
        highlight_kw={"lw": 3},
        highlight_scatter_kw={"s": 55},
        palette={"neutral": "teal"},
        annotation_kw={"size": 10, "ha": "left"},
        xtick_kw={"labelsize": 9},
        ytick_kw={"labelsize": 11},
    )
    ax.figure.canvas.draw()
    pd.testing.assert_series_equal(mins, data.min(axis=1))
    assert [line.get_linewidth() for line in ax.lines[:-1]] == (
        [0.7, 0.7, 2, 2] if compare else [3]
    )
    if compare:
        assert ax.lines[0].get_linestyle() == ":"
    assert ax.get_xticklabels()[0].get_fontsize() == 9
    assert ax.get_yticklabels()[0].get_fontsize() == 11
    assert ax.collections[1].get_sizes()[0] == 55
    assert ax.texts[0].get_ha() == "left"
    assert ax.texts[0].get_fontsize() == 10
    native, _ = fc.withdrawal_rates_lines(
        data,
        axes(),
        wr_real=observed,
        plot_kw={"lw": 4},
        highlight_kw={"lw": 4},
        use_default_style=False,
    )
    assert all(line.get_linewidth() == 4 for line in native.lines[:-1])
    assert native.lines[-1].get_linewidth() != 4
    assert native.texts[0].get_bbox_patch() is None


def test_cagr_map_native_properties_and_fixed_intervals():
    ax = axes()
    _, original = fc.cagr_map(DATA, axes())
    result, matrix = fc.cagr_map(
        DATA,
        ax,
        nyears=2,
        show_data=True,
        xlabel_kw={"color": "red"},
        palette={"positive": "teal"},
        heatmap_kw={"cmap": "RdBu", "lw": 1.2, "ec": "pink", "rasterized": True},
        cell_text_kw={"size": 9, "weight": "bold"},
        colorbar_kw={"drawedges": False},
        colorbar_tick_kw={"labelsize": 9},
        colorbar_label_kw={"color": "purple"},
        colorbar_outline_kw={"lw": 2},
    )
    ax.figure.canvas.draw()
    assert result is ax
    pd.testing.assert_frame_equal(matrix, original)
    mesh = ax.collections[0]
    assert mesh.cmap.name == "RdBu"
    assert mesh.get_rasterized()
    assert mesh.get_linewidths()[0] == 1.2
    assert mesh.get_edgecolors()[0] == pytest.approx(to_rgba("pink"))
    scale = mesh.colorbar
    assert scale.norm is mesh.norm
    assert list(scale.get_ticks()) == [-15, -10, -5, 0, 5, 10, 15]
    assert scale.outline.get_linewidth() == 2
    assert scale.ax.xaxis.label.get_color() == "purple"
    assert scale.ax.get_xticklabels()[0].get_fontsize() == 9
    assert ax.xaxis.label.get_color() == "red"
    assert len(ax.texts) == 8
    assert ax.texts[0].get_fontsize() == 9
    assert ax.texts[-1].get_text() == ""


def test_cagr_map_palette_and_native_mode():
    ax = axes()
    fc.cagr_map(DATA, ax, palette={"positive": "teal", "negative": "purple"})
    assert ax.collections[0].cmap(1.0) == pytest.approx(to_rgba("teal"))
    assert not ax.texts
    with mpl.rc_context({"image.cmap": "coolwarm"}):
        native = axes()
        fc.cagr_map(DATA, native, use_default_style=False)
        assert native.collections[0].cmap.name == "coolwarm"


def test_cagr_map_discrete_colors_cover_both_tails():
    cmap = mpl.colormaps["RdBu"].resampled(8)
    ax = axes()
    fc.cagr_map(DATA, ax, heatmap_kw={"cmap": cmap})
    mesh = ax.collections[0]
    assert mesh.norm([-20, -12, -7, -2, 2, 7, 12, 20]).tolist() == [
        -1,
        1,
        2,
        3,
        4,
        5,
        6,
        8,
    ]
    with pytest.raises(ValueError, match="colors"):
        fc.cagr_map(DATA, axes(), heatmap_kw={"cmap": cmap.resampled(7)})


@pytest.mark.parametrize("chart", [fc.dispersion, fc.deviation_from_cagr])
def test_dispersion_preserves_log_labels_without_tick_marks(chart):
    ax, _ = chart(DATA, ax=axes(), nyears=2)
    ax.figure.canvas.draw()
    assert ax.get_yticklabels()
    for tick in ax.yaxis.get_major_ticks() + ax.yaxis.get_minor_ticks():
        assert tick.tick1line.get_markersize() == 0


@pytest.mark.parametrize("precomputed", [False, True])
def test_annual_guides_are_neutral_and_overridable(precomputed):
    ax, _ = fc.rolling_returns(DATA, axes(), periods=1, isrolling=precomputed)
    assert all(
        t.get_color() == default_style["ytick_kw"]["labelcolor"] for t in ax.texts
    )
    assert all(
        line.get_color() == default_style["grid_kw"]["color"] for line in ax.lines
    )
    assert ax.patches[0].get_facecolor() != ax.patches[1].get_facecolor()
    custom, _ = fc.rolling_returns(
        DATA,
        axes(),
        periods=1,
        isrolling=precomputed,
        reference_kw={"c": "navy"},
        guide_text_kw={"color": "purple"},
    )
    assert all(line.get_color() == "navy" for line in custom.lines)
    assert all(t.get_color() == "purple" for t in custom.texts)


def test_embedded_drawdown_heading_and_bars():
    fig = Figure(figsize=(10, 3.5))
    FigureCanvasAgg(fig)
    panels = fig.subplots(2)
    panels[0].set_title("Portfolio", size=10)
    fc.drawdowns_bars(panels, DATA, **default_style)
    fig.canvas.draw()
    heading = fig.texts[0].get_window_extent()
    assert panels[0].title.get_window_extent().y1 < heading.y0
    assert heading.y1 <= fig.bbox.y1
    assert all(bar.get_alpha() == 0.5 for panel in panels for bar in panel.patches)


def test_target_year_rotation_can_be_overridden():
    for style, rotation in [({}, 90), ({"xtick_kw": {"labelrotation": 30}}, 30)]:
        ax, _ = fc.invest_target_bars(DATA, axes(), target=15000, **style)
        assert {t.get_rotation() for t in ax.get_xticklabels()} == {rotation}


def test_withdrawal_bar_width_matches_on_both_layers():
    rates = pd.Series([0.04, 0.05, 0.06], index=[2000, 2001, 2002])
    ax = fc.withdrawal_rates_bars(rates, rates, axes(), **default_style)
    assert len(ax.patches) == 6
    assert all(p.get_width() == pytest.approx(0.3) for p in ax.patches)


def test_drawdown_title_clearance_and_override():
    def clearance(style):
        ax = fc.drawdowns_lines(DATA, axes(), **style)
        ax.figure.canvas.draw()
        return ax.title.get_window_extent().y0 - max(
            t.get_window_extent().y1 for t in ax.get_xticklabels()
        )

    assert clearance({}) > clearance({"title_kw": {"pad": 6}}) + 5


def test_withdrawal_minimum_uses_neutral_color():
    from fincharts.colors import OLIVE

    rates = pd.Series([0.05, 0.04, 0.06], index=[2000, 2001, 2002])
    ax = fc.withdrawal_rates_bars(rates, rates, axes())
    assert ax.texts[0].get_color() == "white"
    assert ax.texts[0].get_bbox_patch().get_facecolor() == to_rgba(OLIVE)
    assert ax.texts[0].get_bbox_patch().get_edgecolor() == to_rgba(OLIVE)
    assert ax.collections[0].get_facecolors()[1] == pytest.approx(to_rgba(OLIVE))
    for layer in ax.containers:
        bar = layer.patches[1]
        assert bar.get_facecolor() == to_rgba(OLIVE, bar.get_alpha())


def test_withdrawal_bar_year_rotation_can_be_overridden():
    rates = pd.Series([0.04, 0.05, 0.06], index=[2000, 2001, 2002])
    for style, rotation in [({}, 90), ({"xtick_kw": {"labelrotation": 30}}, 30)]:
        ax = fc.withdrawal_rates_bars(rates, rates, axes(), **style)
        assert {t.get_rotation() for t in ax.get_xticklabels()} == {rotation}
