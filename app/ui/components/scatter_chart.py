# scatter_chart.py
import math
import pandas as pd
from nicegui import ui

from app.ui.AppStyle import AppStyle
from signnet.models.SignedNetwork import SignedNetwork

SCATTER_MODES: dict[str, str] = {
    'support': 'Influence vs. r⁺',
    'role': 'k⁺ vs. k⁻',
    'compare': 'Metric A vs. B',
}

def _compute_signed_degrees(network: SignedNetwork) -> dict[str, tuple[int, int]]:
    """Zählt (k_pos, k_neg) je Knoten-ID über alle inzidenten Kanten."""
    counts: dict[str, list[int]] = {str(n): [0, 0] for n in network.nodes}
    for row in network.edges.itertuples(index=False):
        s_id, t_id = str(row.source), str(row.target)
        is_pos = float(row.sign) > 0
        slot = 0 if is_pos else 1
        if s_id in counts:
            counts[s_id][slot] += 1
        if t_id in counts and t_id != s_id:
            counts[t_id][slot] += 1
    return {nid: (pair[0], pair[1]) for nid, pair in counts.items()}

def _point_color(pos_ratio: float | None) -> str:
    if pos_ratio is None:
        return '#94a3b8'
    if pos_ratio >= 0.6:
        return AppStyle.EDGE_POSITIVE_HEX
    if pos_ratio <= 0.4:
        return AppStyle.EDGE_NEGATIVE_HEX
    return '#64748b'

def render_scatter_chart(
    container: ui.column,
    network: SignedNetwork | None,
    df: pd.DataFrame | None,
    *,
    mode: str = 'support',
    x_col: str | None = None,
    y_col: str | None = None,
    decimals: int = 4,
    empty_text: str = 'Run analysis to view scatter plot.',
    min_cols_text: str = 'Select at least two measures to compare in a scatter plot.',
) -> None:
    """Rendert eines der drei Signed-Network-Achsenpaare als ECharts-Scatter-Plot."""
    container.clear()
    if network is None or df is None or df.empty:
        with container:
            ui.label(empty_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
        return

    cols = list(df.columns)
    col_x = x_col if (x_col and x_col in cols) else cols[0]
    degrees = _compute_signed_degrees(network)
    series_x = df[col_x].dropna()

    if series_x.empty:
        with container:
            ui.label(empty_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
        return

    mark_lines: list[dict] = []
    y_min: float | None = None
    y_max: float | None = None
    points: list[dict] = []

    if mode == 'role':
        x_label = 'Positive degree (k⁺)'
        y_label = 'Negative degree (k⁻)'
        abs_scores = {str(idx): abs(float(v)) for idx, v in series_x.items()}
        max_abs = max(abs_scores.values()) if abs_scores else 0.0

        for idx, raw_val in series_x.items():
            nid = str(idx)
            k_pos, k_neg = degrees.get(nid, (0, 0))
            total = k_pos + k_neg
            ratio = (k_pos / total) if total > 0 else None
            norm = math.sqrt(abs(float(raw_val)) / max_abs) if max_abs > 0 else 0.0
            symbol_size = round(7.0 + norm * 17.0, 1)
            ratio_txt = f'{ratio:.2f}' if ratio is not None else 'isolated'
            points.append({
                'value': [k_pos, k_neg],
                'symbolSize': symbol_size,
                'itemStyle': {'color': _point_color(ratio), 'opacity': 0.8},
                'tooltipText': (
                    f'<b>{nid}</b><br/>'
                    f'k⁺: {k_pos} | k⁻: {k_neg} (r⁺: {ratio_txt})<br/>'
                    f'{col_x}: {round(float(raw_val), decimals)}'
                ),
            })

    elif mode == 'compare':
        if len(cols) < 2:
            with container:
                ui.label(min_cols_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
            return

        if y_col and y_col in cols and y_col != col_x:
            col_y = y_col
        else:
            col_y = next(c for c in cols if c != col_x)

        valid_df = df[[col_x, col_y]].dropna()
        if valid_df.empty:
            with container:
                ui.label(empty_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
            return

        x_label = str(col_x)
        y_label = str(col_y)
        xs = valid_df[col_x].tolist()
        ys = valid_df[col_y].tolist()
        if float(min(xs)) < 0 < float(max(xs)):
            mark_lines.append({'xAxis': 0})
        if float(min(ys)) < 0 < float(max(ys)):
            mark_lines.append({'yAxis': 0})

        for idx, vx, vy in zip(valid_df.index.tolist(), xs, ys):
            nid = str(idx)
            k_pos, k_neg = degrees.get(nid, (0, 0))
            total = k_pos + k_neg
            ratio = (k_pos / total) if total > 0 else None
            points.append({
                'value': [round(float(vx), decimals), round(float(vy), decimals)],
                'symbolSize': 9,
                'itemStyle': {'color': _point_color(ratio), 'opacity': 0.8},
                'tooltipText': (
                    f'<b>{nid}</b><br/>'
                    f'{col_x}: {round(float(vx), decimals)}<br/>'
                    f'{col_y}: {round(float(vy), decimals)}'
                ),
            })

    else:
        # Default: 'support' -> X = gewählte Zentralität, Y = Positiv-Anteil r⁺ in [0, 1]
        x_label = str(col_x)
        y_label = 'Positive edge share (r⁺)'
        y_min, y_max = 0.0, 1.0
        mark_lines.append({'yAxis': 0.5})

        xs = series_x.tolist()
        if float(min(xs)) < 0 < float(max(xs)):
            mark_lines.append({'xAxis': 0})

        for idx, raw_val in series_x.items():
            nid = str(idx)
            k_pos, k_neg = degrees.get(nid, (0, 0))
            total = k_pos + k_neg
            if total == 0:
                continue  # isolierte Knoten haben keinen definierten Anteil r⁺
            ratio = k_pos / total
            points.append({
                'value': [round(float(raw_val), decimals), round(ratio, decimals)],
                'symbolSize': 9,
                'itemStyle': {'color': _point_color(ratio), 'opacity': 0.8},
                'tooltipText': (
                    f'<b>{nid}</b><br/>'
                    f'{col_x}: {round(float(raw_val), decimals)}<br/>'
                    f'r⁺: {ratio:.2f} (k⁺={k_pos}, k⁻={k_neg})'
                ),
            })

    y_axis_cfg: dict = {
        'type': 'value',
        'name': y_label,
        'nameTextStyle': {'fontSize': 11, 'color': '#64748b'},
        'axisLabel': {'fontSize': 11, 'color': '#64748b'},
        'splitLine': {'lineStyle': {'color': '#f1f5f9'}},
    }
    if y_min is not None:
        y_axis_cfg['min'] = y_min
    if y_max is not None:
        y_axis_cfg['max'] = y_max

    with container:
        ui.echart({
            'tooltip': {
                'trigger': 'item',
                ':formatter': 'function(params) { return params.data.tooltipText; }',
            },
            'grid': {'left': '4%', 'right': '4%', 'top': '10%', 'bottom': '12%', 'containLabel': True},
            'xAxis': {
                'type': 'value',
                'name': x_label,
                'nameLocation': 'middle',
                'nameGap': 24,
                'nameTextStyle': {'fontSize': 11, 'color': '#64748b'},
                'axisLabel': {'fontSize': 11, 'color': '#64748b'},
                'splitLine': {'lineStyle': {'color': '#f1f5f9'}},
            },
            'yAxis': y_axis_cfg,
            'series': [{
                'type': 'scatter',
                'markLine': {
                    'silent': True,
                    'symbol': 'none',
                    'lineStyle': {'type': 'dashed', 'color': '#94a3b8', 'width': 1},
                    'data': mark_lines,
                },
                'data': points,
            }],
        }).classes('w-full h-full')
