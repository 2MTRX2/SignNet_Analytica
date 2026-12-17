# bar_chart.py
import pandas as pd
from nicegui import ui

from app.ui.AppStyle import AppStyle


def render_top_abs_bar_chart(
    container: ui.column,
    df: pd.DataFrame | None,
    column: str | None = None,
    *,
    top_n: int = 20,
    decimals: int = 4,
    empty_text: str = 'Run analysis to view distribution chart.',
) -> None:
    """Rendert die Top-N-Einträge einer numerischen Spalte nach absolutem Wert als ECharts-Balken."""
    container.clear()
    if df is None or df.empty:
        with container:
            ui.label(empty_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
        return

    col = column if (column and column in df.columns) else df.columns[0]
    series = df[col].dropna()
    if series.empty:
        with container:
            ui.label(empty_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
        return

    top_series = series.reindex(series.abs().sort_values(ascending=False).index).head(top_n)
    categories = [str(idx) for idx in top_series.index]
    values = [
        {
            'value': round(float(v), decimals),
            'itemStyle': {
                'color': AppStyle.EDGE_POSITIVE_HEX if v >= 0 else AppStyle.EDGE_NEGATIVE_HEX,
                'borderRadius': [4, 4, 0, 0] if v >= 0 else list((0, 0, 4, 4)),
            },
        }
        for v in top_series.values
    ]

    with container:
        ui.echart({
            'tooltip': {'trigger': 'axis', 'axisPointer': {'type': 'shadow'}},
            'grid': {'left': '2%', 'right': '2%', 'top': '6%', 'bottom': '2%', 'containLabel': True},
            'xAxis': {
                'type': 'category',
                'data': categories,
                'axisLabel': {'rotate': 35, 'fontSize': 11, 'color': '#64748b'},
            },
            'yAxis': {
                'type': 'value',
                'axisLabel': {'fontSize': 11, 'color': '#64748b'},
                'splitLine': {'lineStyle': {'color': '#f1f5f9'}},
            },
            'series': [{'name': str(col), 'type': 'bar', 'data': values}],
        }).classes('w-full h-full')
