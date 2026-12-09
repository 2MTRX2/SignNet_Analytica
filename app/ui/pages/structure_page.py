# structure_page.py
import inspect
import numpy as np
import pandas as pd
from nicegui import run, ui

from app.ui.layout import shared_layout
from app.ui.AppStyle import AppStyle
from app.controller.AppState import get_session_state
from app.controller.CentralityController import CentralityController
from signnet.analysis.centrality.CentralityRegistry import CentralityRegistry

# Column Widths 
LEFT_OPEN = 'w-[20%]'
LEFT_CLOSED = 'w-12 py-3 items-center'
RIGHT_OPEN = 'w-[25%]'
RIGHT_CLOSED = 'w-12 py-3 items-center'

CHART_HEIGHT = 'h-[320px]'
TABLE_HEIGHT = 'h-[440px]'

def _compute_gini(values: np.ndarray) -> float:
    """Berechnet den Gini-Koeffizienten für ein 1D-Array."""
    arr = np.abs(np.asarray(values, dtype=float))
    arr = arr[~np.isnan(arr)]
    if arr.size == 0 or np.all(arr == 0):
        return 0.0
    arr = np.sort(arr)
    n = arr.size
    index = np.arange(1, n + 1)
    return float(np.sum((2 * index - n - 1) * arr) / (n * np.sum(arr)))




def init_structure_page():
    @ui.page('/structure')
    async def structure_page():
        await ui.context.client.connected()
        state = get_session_state()
        controller = CentralityController()
        ui.add_css(AppStyle.THIN_SCROLL_CSS)

        with shared_layout(content_padding='p-0'):
            panel_state = {'left_collapsed': False, 'right_collapsed': False}

            # ==============================================================
            # GUARD: NO NETWORK SELECTED
            # ==============================================================
            if not state.selected or not state.selected.network:
                with ui.column().classes('w-full h-full items-center justify-center text-center gap-3'):
                    ui.icon('hub', size='xl').classes(AppStyle.ACCENT_TEXT)
                    ui.label('No Active Network Selected').classes(f'text-lg {AppStyle.TEXT_MAIN}')
                    ui.label('Please select or upload a signed network in the Network Library first.').classes(
                        f'text-sm {AppStyle.TEXT_MUTED}'
                    )
                    ui.button(
                        'Go to Network Library',
                        icon='local_library',
                        on_click=lambda: ui.navigate.to('/library'),
                    ).props('no-caps').classes(
                        f'{AppStyle.ACCENT} text-white {AppStyle.HOVER_ACCENT} {AppStyle.ROUNDED_MEDIUM} px-5 py-2 mt-2'
                    )
                return

            # ==============================================================
            # WORKSPACE
            # ==============================================================
            with ui.row().classes(
                f'w-full grow min-h-0 gap-0 no-wrap items-stretch overflow-hidden '
                f'{AppStyle.CARD_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_LARGE} {AppStyle.SHADOW_SMOOTH}'
            ):

                # ----------------------------------------------------------
                # COLUMN 1: PARAMETERS
                # ----------------------------------------------------------
                left_col = ui.column().classes(
                    f'{LEFT_OPEN} shrink-0 self-stretch min-h-0 gap-0 border-r {AppStyle.DIVIDER} '
                    f'transition-all duration-300 overflow-hidden no-wrap'
                )
                with left_col:
                    # Left Column Header (shrink-0)
                    left_header = ui.row().classes('w-full items-center justify-between mb-2 no-wrap shrink-0 px-3 pt-3')
                    with left_header:
                        left_title = ui.row().classes('items-center gap-2 overflow-hidden no-wrap')
                        with left_title:
                            ui.icon('tune', size='xs').classes(AppStyle.ACCENT_TEXT)
                            ui.label('Parameters').classes(f'text-sm font-medium {AppStyle.TEXT_MAIN} truncate')
                        left_toggle_btn = ui.button(icon='chevron_left').props(
                            f'flat round dense size=sm {AppStyle.HOVER_NAV}'
                        ).classes('shrink-0')

                    # Left Column Body
                    left_body = ui.column().classes(
                        'w-full grow min-h-0 overflow-y-auto overflow-x-hidden thin-scroll gap-3 px-3 pb-3 no-wrap'
                    )
                    with left_body:
                        ui.label('Centrality Measures').classes(AppStyle.SECTION_LABEL)
                        measure_select = ui.select(
                            options=CentralityRegistry.get_available_names(),
                            multiple=True,
                            value=list(state.selected_measure_names or []),
                            label='Select Measures',
                        ).props('outlined dense use-chips').classes('w-full')

                        params_container = ui.column().classes('w-full gap-0')

                    def set_param(measure: str, name: str, value, cast=None):
                        assert state.runtime_parameters is not None
                        params = state.runtime_parameters.setdefault(measure, {})
                        if value is None or value == '':
                            params.pop(name, None)
                        else:
                            params[name] = cast(value) if cast else value

                    def render_parameter_inputs():
                        params_container.clear()
                        with params_container:
                            if not state.selected_measure_names:
                                ui.label('Select centralitymeasures above to configure runtime parameters.').classes(
                                    f'text-xs {AppStyle.TEXT_MUTED} italic'
                                )
                                return

                            ui.label('Centrality Measure Parameters').classes(f'{AppStyle.SECTION_LABEL} pb-1')
                            for m_name in state.selected_measure_names:
                                try:
                                    m_cls = CentralityRegistry.get_measure_class(m_name)
                                    sig = inspect.signature(m_cls.__init__)
                                    init_params = [
                                        p for p in sig.parameters.values()
                                        if p.name != 'self'
                                        and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)
                                    ]
                                except Exception:
                                    continue
                                if not init_params:
                                    continue
                                assert state.runtime_parameters is not None
                                state.runtime_parameters.setdefault(m_name, {})
                                with ui.column().classes(f'w-full py-2 gap-1.5 {AppStyle.ROW_DIVIDED} border-t-0'):
                                    ui.label(m_name).classes(f'text-xs font-medium {AppStyle.TEXT_MAIN}')
                                    for param in init_params:
                                        default_val = None if param.default is inspect.Parameter.empty else param.default
                                        current_val = state.runtime_parameters[m_name].get(param.name, default_val)

                                        if isinstance(default_val, bool):
                                            ui.checkbox(
                                                param.name,
                                                value=bool(current_val),
                                                on_change=lambda e, mn=m_name, pn=param.name: set_param(mn, pn, e.value, bool),
                                            ).props('dense').classes('text-xs')
                                        elif isinstance(default_val, (int, float)):
                                            cast = int if isinstance(default_val, int) else float
                                            ui.number(
                                                label=param.name,
                                                value=current_val,
                                                step=1 if cast is int else 0.05,
                                                on_change=lambda e, mn=m_name, pn=param.name, c=cast: set_param(mn, pn, e.value, c),
                                            ).props('dense outlined').classes('w-full text-xs')
                                        else:
                                            ui.input(
                                                label=param.name,
                                                value='' if current_val is None else str(current_val),
                                                on_change=lambda e, mn=m_name, pn=param.name: set_param(mn, pn, e.value),
                                            ).props('dense outlined').classes('w-full text-xs')

                    def on_measures_change(e):
                        state.selected_measure_names = list(e.value) if e.value else []
                        render_parameter_inputs()

                    measure_select.on_value_change(on_measures_change)
                    render_parameter_inputs()

                    left_footer = ui.column().classes(f'w-full p-3 border-t {AppStyle.DIVIDER} shrink-0')
                    with left_footer:
                        run_btn = ui.button('Calculate').props('no-caps unelevated dense').classes(
                            f'w-full {AppStyle.ACCENT} text-white {AppStyle.HOVER_ACCENT} '
                            f'{AppStyle.ROUNDED_MEDIUM} py-1.5 font-medium'
                        )

                # ----------------------------------------------------------
                # COLUMN 2: CHART + TABLE
                # ----------------------------------------------------------
                center_col = ui.column().classes(
                    'flex-1 min-w-0 self-stretch min-h-0 gap-0 overflow-y-auto overflow-x-hidden thin-scroll no-wrap'
                )
                with center_col:
                    # Chart
                    with ui.column().classes(
                        f'w-full {CHART_HEIGHT} shrink-0 p-3 gap-0 border-b {AppStyle.DIVIDER} overflow-hidden no-wrap'
                    ):
                        with ui.row().classes('w-full items-center justify-between mb-1 shrink-0 no-wrap'):
                            with ui.row().classes('items-center gap-2 no-wrap'):
                                ui.icon('bar_chart', size='xs').classes(AppStyle.ACCENT_TEXT)
                                ui.label('Centrality Distribution').classes(
                                    f'text-sm font-medium {AppStyle.TEXT_MAIN}'
                                )
                            chart_measure_select = ui.select(options=[], label='Metric').props(
                                'dense outlined'
                            ).classes('w-44')
                        chart_container = ui.column().classes(
                            'w-full grow min-h-0 items-center justify-center'
                        )

                    # Table
                    with ui.column().classes(f'w-full {TABLE_HEIGHT} shrink-0 p-3 gap-0 overflow-hidden no-wrap'):
                        with ui.row().classes('w-full items-center justify-between mb-1 shrink-0 no-wrap'):
                            with ui.row().classes('items-center gap-2 no-wrap'):
                                ui.icon('table_chart', size='xs').classes(AppStyle.ACCENT_TEXT)
                                ui.label('Node Centrality Table').classes(
                                    f'text-sm font-medium {AppStyle.TEXT_MAIN}'
                                )
                            search_input = ui.input(placeholder='Filter nodes...').props(
                                'dense outlined clearable'
                            ).classes('w-48')
                        table_container = ui.column().classes('w-full grow min-h-0 relative overflow-hidden')

                # ----------------------------------------------------------
                # COLUMN 3: EXTREMES & GINI
                # ----------------------------------------------------------
                right_col = ui.column().classes(
                    f'{RIGHT_OPEN} shrink-0 self-stretch min-h-0 gap-0 border-l {AppStyle.DIVIDER} '
                    f'transition-all duration-300 overflow-hidden no-wrap'
                )
                with right_col:
                    # Right Column Header
                    right_header = ui.row().classes('w-full items-center justify-between mb-2 no-wrap shrink-0 px-3 pt-3')
                    with right_header:
                        right_toggle_btn = ui.button(icon='chevron_right').props(
                            f'flat round dense size=sm {AppStyle.HOVER_NAV}'
                        ).classes('shrink-0')
                        right_title = ui.row().classes('items-center gap-2 overflow-hidden no-wrap')
                        with right_title:

                            ui.label('Extremes & Gini').classes(
                                f'text-sm font-medium {AppStyle.TEXT_MAIN} truncate'
                            )
                            ui.icon('insights', size='xs').classes(AppStyle.ACCENT_TEXT)
                    # Right Column Body
                    right_body = ui.column().classes(
                        'w-full grow min-h-0 overflow-y-auto overflow-x-hidden thin-scroll gap-3 px-3 pb-3 no-wrap'
                    )

            # ==============================================================
            # RENDER-FUNKTIONEN
            # ==============================================================
            def render_chart(metric_col: str | None = None):
                chart_container.clear()
                df = state.centrality_results
                if df is None or df.empty:
                    with chart_container:
                        ui.label('Run centrality analysis to view distribution chart.').classes(
                            f'text-sm {AppStyle.TEXT_MUTED}'
                        )
                    return

                col = metric_col if (metric_col and metric_col in df.columns) else df.columns[0]
                series = df[col].dropna()
                # Top 20 Knoten nach absolutem Wert
                top_series = series.reindex(series.abs().sort_values(ascending=False).index).head(20)
                categories = [str(idx) for idx in top_series.index]
                values = [
                    {
                        'value': round(float(v), 4),
                        'itemStyle': {
                            'color': AppStyle.EDGE_POSITIVE_HEX if v >= 0 else AppStyle.EDGE_NEGATIVE_HEX,
                            'borderRadius': [4, 4, 0, 0] if v >= 0 else [0, 0, 4, 4],
                        },
                    }
                    for v in top_series.values
                ]
                with chart_container:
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
                        'series': [{'name': col, 'type': 'bar', 'data': values}],
                    }).classes('w-full h-full')

            chart_measure_select.on_value_change(lambda e: render_chart(e.value))

            def render_table():
                table_container.clear()
                df = state.centrality_results
                if df is None or df.empty:
                    with table_container:
                        with ui.column().classes('absolute inset-0 items-center justify-center'):
                            ui.label('No centrality results calculated yet.').classes(
                                f'text-sm {AppStyle.TEXT_MUTED}'
                            )
                    return

                df_display = df.copy()
                df_display.insert(0, 'Node', df_display.index.astype(str))
                for col in df.columns:
                    if pd.api.types.is_numeric_dtype(df_display[col]):
                        df_display[col] = df_display[col].round(5)

                columns = [
                    {
                        'name': col,
                        'label': col,
                        'field': col,
                        'sortable': True,
                        'align': 'left' if col == 'Node' else 'right',
                    }
                    for col in df_display.columns
                ]
                rows = df_display.to_dict(orient='records')

                with table_container:
                    tbl = ui.table(
                        columns=columns,
                        rows=rows,
                        row_key='Node',
                        pagination={'rowsPerPage': 15, 'sortBy': df.columns[0], 'descending': True},
                    ).props('flat dense sticky-header').classes('absolute inset-0 text-xs thin-scroll')
                    tbl.bind_filter_from(search_input, 'value')

            def render_right_insights():
                right_body.clear()
                df = state.centrality_results
                if df is None or df.empty:
                    with right_body:
                        with ui.column().classes('w-full py-10 items-center justify-center text-center gap-2'):
                            ui.icon('analytics', size='lg').classes(AppStyle.TEXT_MUTED)
                            ui.label('No Insights Available').classes(f'text-sm font-medium {AppStyle.TEXT_MAIN}')
                            ui.label(
                                'Extreme values and Gini inequality scores will appear here after computation.'
                            ).classes(f'text-xs {AppStyle.TEXT_MUTED}')
                    return

                with right_body:
                    # 1. Gini – schlanke Liste mit Haarlinien statt Boxen
                    ui.label('Gini Coefficients').classes(AppStyle.SECTION_LABEL)
                    with ui.column().classes('w-full gap-0'):
                        for col in df.columns:
                            gini_val = _compute_gini(df[col].to_numpy())
                            with ui.row().classes(
                                f'w-full items-center justify-between no-wrap py-1.5 {AppStyle.ROW_DIVIDED}'
                            ):
                                ui.label(col).classes(f'text-xs {AppStyle.TEXT_MAIN} truncate')
                                ui.label(f'{gini_val:.4f}').classes(
                                    f'{AppStyle.ACCENT_TEXT} font-mono text-xs font-medium'
                                )

                    ui.separator().classes(f'my-0 {AppStyle.DIVIDER}')

                    # 2. Extremwerte
                    ui.label('Extreme Values per Measure').classes(AppStyle.SECTION_LABEL)
                    with ui.column().classes('w-full gap-0'):
                        for col in df.columns:
                            series = df[col].dropna()
                            if series.empty:
                                continue
                            max_node = series.idxmax()
                            min_node = series.idxmin()
                            max_val = float(series.max())
                            min_val = float(series.min())

                            with ui.column().classes(f'w-full py-2 gap-1 {AppStyle.ROW_DIVIDED}'):
                                ui.label(col).classes(f'text-xs font-medium {AppStyle.TEXT_MAIN}')
                                with ui.row().classes('w-full items-center justify-between text-xs no-wrap'):
                                    with ui.row().classes('items-center gap-1.5 no-wrap'):
                                        ui.icon('arrow_upward', size='xs').classes(AppStyle.EDGE_POSITIVE_TEXT)
                                        ui.label(f'Max: {max_node}').classes(AppStyle.TEXT_MAIN)
                                    ui.label(f'{max_val:.4f}').classes(
                                        f'font-mono font-medium {AppStyle.EDGE_POSITIVE_TEXT}'
                                    )
                                with ui.row().classes('w-full items-center justify-between text-xs no-wrap'):
                                    with ui.row().classes('items-center gap-1.5 no-wrap'):
                                        ui.icon('arrow_downward', size='xs').classes(AppStyle.EDGE_NEGATIVE_TEXT)
                                        ui.label(f'Min: {min_node}').classes(AppStyle.TEXT_MAIN)
                                    ui.label(f'{min_val:.4f}').classes(
                                        f'font-mono font-medium {AppStyle.EDGE_NEGATIVE_TEXT}'
                                    )

            def refresh_all_outputs():
                df = state.centrality_results
                if df is not None and not df.empty:
                    cols = list(df.columns)
                    chart_measure_select.set_options(cols)
                    if chart_measure_select.value not in cols:
                        chart_measure_select.set_value(cols[0])
                    render_chart(chart_measure_select.value)
                else:
                    render_chart(None)
                render_table()
                render_right_insights()

            # ==============================================================
            # EINKLAPPEN VON SPALTE 1 UND 3
            # ==============================================================
            def apply_column_collapse():
                if panel_state['left_collapsed']:
                    left_col.classes(remove=LEFT_OPEN, add=LEFT_CLOSED)
                    left_header.classes(remove='justify-between px-3 pt-3', add='justify-center')
                    left_title.set_visibility(False)
                    left_body.set_visibility(False)
                    left_footer.set_visibility(False)
                    left_toggle_btn.props('icon=chevron_right')
                else:
                    left_col.classes(remove=LEFT_CLOSED, add=LEFT_OPEN)
                    left_header.classes(remove='justify-center', add='justify-between px-3 pt-3')
                    left_title.set_visibility(True)
                    left_body.set_visibility(True)
                    left_footer.set_visibility(True)
                    left_toggle_btn.props('icon=chevron_left')

                if panel_state['right_collapsed']:
                    right_col.classes(remove=RIGHT_OPEN, add=RIGHT_CLOSED)
                    right_header.classes(remove='justify-between px-3 pt-3', add='justify-center')
                    right_title.set_visibility(False)
                    right_body.set_visibility(False)
                    right_toggle_btn.props('icon=chevron_left')
                else:
                    right_col.classes(remove=RIGHT_CLOSED, add=RIGHT_OPEN)
                    right_header.classes(remove='justify-center', add='justify-between px-3 pt-3')
                    right_title.set_visibility(True)
                    right_body.set_visibility(True)
                    right_toggle_btn.props('icon=chevron_right')

            def toggle_left():
                panel_state['left_collapsed'] = not panel_state['left_collapsed']
                apply_column_collapse()
                ui.run_javascript('setTimeout(() => window.dispatchEvent(new Event("resize")), 350)')

            def toggle_right():
                panel_state['right_collapsed'] = not panel_state['right_collapsed']
                apply_column_collapse()
                ui.run_javascript('setTimeout(() => window.dispatchEvent(new Event("resize")), 350)')

            left_toggle_btn.on_click(toggle_left)
            right_toggle_btn.on_click(toggle_right)

            # ==============================================================
            # ANALYSE AUSFÜHREN
            # ==============================================================
            async def handle_run_analysis():
                if not state.selected_measure_names:
                    ui.notify('Please select at least one centrality measure.', type='warning')
                    return

                run_btn.disable()
                run_btn.props('loading')
                try:
                    await run.io_bound(controller.run_analysis, state)
                    refresh_all_outputs()
                    ui.notify('Centrality analysis completed.', type='positive')
                except ValueError as err:
                    ui.notify(str(err), type='warning')
                except Exception as ex:
                    ui.notify(f'Error computing centrality: {ex}', type='negative')
                finally:
                    run_btn.enable()
                    run_btn.props(remove='loading')

            run_btn.on_click(handle_run_analysis)

            # Initial rendering of outputs if results already exist in the state
            refresh_all_outputs()