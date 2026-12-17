# structure_page.py
import numpy as np
from nicegui import run, ui

from app.ui.layout import shared_layout
from app.ui.AppStyle import AppStyle
from app.ui.components.no_network_selected import render_no_network_selected
from app.ui.components.centrality_param import render_centrality_parameter_inputs
from app.ui.components.data_table import render_dataframe_table
from app.ui.components.bar_chart import render_top_abs_bar_chart
from app.ui.components.collapsible_sidebar import bind_collapsible_column
from app.ui.components.table_download import add_table_download_button
from app.ui.components.scatter_chart import SCATTER_MODES, render_scatter_chart
from app.controller.AppState import get_session_state
from app.controller.CentralityController import CentralityController
from signnet.analysis.centrality.CentralityRegistry import CentralityRegistry
from signnet.services.GraphBuilderService import GraphBuilderService


# Streichen!!
def _compute_gini(values: np.ndarray) -> float:
    """Berechnet den Gini-Koeffizienten für ein 1D-Array."""
    arr = np.abs(np.asarray(values, dtype=float)).ravel()
    arr = arr[~np.isnan(arr)]
    if arr.size == 0 or np.all(arr == 0):
        return 0.0
    arr.sort()
    n = arr.size
    index = np.arange(1, n + 1, dtype=float)
    total = float(arr.sum())
    return float(((2.0 * index - n - 1.0) * arr).sum() / (n * total))






def init_structure_page():
    @ui.page('/structure')
    async def structure_page():
        await ui.context.client.connected()
        state = get_session_state()
        centrality_ctrl = CentralityController()
        graph_builder = GraphBuilderService()
        ui.add_css(AppStyle.THIN_SCROLL_CSS)

        with shared_layout(content_padding='p-0'):
            panel_state = {'left_collapsed': False, 'right_collapsed': False}

            # ==============================================================
            # GUARD: NO NETWORK SELECTED
            # ==============================================================
            if not state.selected or not state.selected.network:
                render_no_network_selected()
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
                    f'{AppStyle.STRUCTURE_PAGE_LEFT_OPEN} shrink-0 self-stretch min-h-0 gap-0 border-r {AppStyle.DIVIDER} '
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

                    def on_measures_change(e):
                        state.selected_measure_names = list(e.value) if e.value else []
                        render_centrality_parameter_inputs(params_container, state)

                    measure_select.on_value_change(on_measures_change)
                    render_centrality_parameter_inputs(params_container, state)

                    left_footer = ui.column().classes(f'w-full p-3 border-t {AppStyle.DIVIDER} shrink-0')
                    with left_footer:
                        run_btn = ui.button('Calculate').props('no-caps unelevated dense').classes(
                            f'w-full {AppStyle.ACCENT} text-white {AppStyle.HOVER_ACCENT} '
                            f'{AppStyle.ROUNDED_MEDIUM} py-1.5 font-medium'
                        )

                # ----------------------------------------------------------
                # COLUMN 2: CHART + TABLE
                # ----------------------------------------------------------
                def _panel_container(
                    title: str,
                    icon: str,
                    height_cls: str,
                    with_divider: bool = True,
                    centered: bool = True,
                    resizable: bool = True,
                ) -> tuple[ui.row, ui.column]:
                    """Erzeugt einen einheitlichen Sektionsrahmen und gibt (header_row, body_container) zurück."""
                    divider = f'border-b {AppStyle.DIVIDER}' if with_divider else ''
                    overflow_cls = 'resize-y overflow-auto min-h-[240px] max-h-[85vh]' if resizable else 'overflow-hidden'
                    panel = ui.column().classes(f'w-full {height_cls} shrink-0 p-3 gap-0 {divider} {overflow_cls} no-wrap')
                    if resizable:
                        panel.style('direction: rtl')

                    with panel:
                        header = ui.row().classes('w-full items-center justify-between mb-1 shrink-0 no-wrap')
                        if resizable:
                            header.style('direction: ltr')
                        with header:
                            with ui.row().classes('items-center gap-2 no-wrap'):
                                ui.icon(icon, size='xs').classes(AppStyle.ACCENT_TEXT)
                                ui.label(title).classes(f'text-sm font-medium {AppStyle.TEXT_MAIN}')
                        body_align = 'items-center justify-center' if centered else 'relative overflow-hidden'
                        body = ui.column().classes(f'w-full grow min-h-0 {body_align}')
                        if resizable:
                            body.style('direction: ltr')
                    return header, body

                center_col = ui.column().classes(
                    'flex-1 min-w-0 self-stretch min-h-0 gap-0 overflow-y-auto overflow-x-hidden thin-scroll no-wrap'
                )
                with center_col:
                    graph_header, centrality_graph_container = _panel_container(
                        'Graph', 'account_tree', AppStyle.STRUCTURE_PAGE_TABLE_HEIGHT
                    )
                    with graph_header:
                        chart_measure_select = ui.select(options=[], label='Metric').props(
                            'dense outlined'
                        ).classes('w-44')

                    _, centrality_distribution_container = _panel_container(
                        'Centrality Distribution', 'bar_chart', AppStyle.STRUCTURE_PAGE_CHART_HEIGHT
                    )

                    table_header, centrality_table_container = _panel_container(
                        'Centrality Table', 'table_chart', AppStyle.STRUCTURE_PAGE_TABLE_HEIGHT, centered=False
                    )



                    with table_header:
                        with ui.row().classes('items-center gap-1 no-wrap'):
                            centrality_search_input = ui.input(placeholder='Filter nodes...').props(
                                'dense outlined clearable'
                            ).classes('w-48')
                            add_table_download_button(
                                lambda: state.centrality_results,
                                filename='centrality_results.csv',
                                index_label='Node',
                                filter_input=centrality_search_input,
                            )



                    scatter_header, scatter_body = _panel_container(
                        'Scatter Plot', 'grain', AppStyle.STRUCTURE_PAGE_TABLE_HEIGHT
                    )
                    with scatter_header:
                        scatter_mode_toggle = ui.toggle(
                            SCATTER_MODES,
                            value='support',
                        ).props('dense unelevated size=sm')

                    with scatter_body:
                        scatter_plot_area = ui.column().classes('w-full grow min-h-0 items-center justify-center')
                        with ui.row().classes('w-full items-center justify-center gap-3 pt-1 shrink-0 no-wrap'):
                            scatter_x_select = ui.select(
                                options=[],
                                label='Centrality (X / Size)',
                            ).props('dense outlined').classes('w-48')
                            scatter_y_select = ui.select(
                                options=[],
                                label='Centrality (Y)',
                            ).props('dense outlined').classes('w-48')


                    corr_header, centrality_correlation_container = _panel_container(
                        'Correlation Table',
                        'view_module',
                        AppStyle.STRUCTURE_PAGE_TABLE_HEIGHT,
                        with_divider=False,
                        centered=False,
                    )


                # ----------------------------------------------------------
                # COLUMN 3: EXTREMES & GINI
                # ----------------------------------------------------------
                right_col = ui.column().classes(
                    f'{AppStyle.STRUCTURE_PAGE_RIGHT_OPEN} shrink-0 self-stretch min-h-0 gap-0 border-l {AppStyle.DIVIDER} '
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
            # RENDER FUNCTIONS
            # ==============================================================
            def render_centrality_graph(metric: str | None) -> None:
                centrality_graph_container.clear()
                bundle = state.selected
                df = state.centrality_results
                if not metric or bundle is None or df is None or df.empty:
                    return

                graph_html = graph_builder.build_centrality_network_html(
                    network=bundle.network,
                    centrality_df=df,
                    metric_name=metric,
                )
                with centrality_graph_container:
                    iframe = ui.element('iframe').classes('w-full h-full border-0')
                    iframe._props['srcdoc'] = graph_html


            def on_chart_measure_change(e) -> None:
                render_centrality_graph(e.value)
                render_top_abs_bar_chart(
                    centrality_distribution_container,
                    state.centrality_results,
                    e.value,
                    empty_text='Run centrality analysis to view distribution chart.',
                )

            chart_measure_select.on_value_change(on_chart_measure_change)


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

            def update_scatter_view() -> None:
                mode = str(scatter_mode_toggle.value or 'support')
                scatter_y_select.set_visibility(mode == 'compare')
                render_scatter_chart(
                    scatter_plot_area,
                    state.selected.network if state.selected else None,
                    state.centrality_results,
                    mode=mode,
                    x_col=scatter_x_select.value,
                    y_col=scatter_y_select.value,
                )

            scatter_mode_toggle.on_value_change(lambda _: update_scatter_view())
            scatter_x_select.on_value_change(lambda _: update_scatter_view())
            scatter_y_select.on_value_change(lambda _: update_scatter_view())

            def refresh_all_outputs():
                df = state.centrality_results
                if df is not None and not df.empty:
                    cols = list(df.columns)
                    default_x = chart_measure_select.value if chart_measure_select.value in cols else cols[0]
                    default_sx = scatter_x_select.value if scatter_x_select.value in cols else cols[0]
                    fallback_y = cols[1] if len(cols) > 1 else cols[0]
                    default_sy = scatter_y_select.value if scatter_y_select.value in cols else fallback_y

                    chart_measure_select.set_options(cols, value=default_x)
                    scatter_x_select.set_options(cols, value=default_sx)
                    scatter_y_select.set_options(cols, value=default_sy)

                    render_centrality_graph(default_x)
                    render_top_abs_bar_chart(
                        centrality_distribution_container,
                        df,
                        default_x,
                        empty_text='Run centrality analysis to view distribution chart.',
                    )
                else:
                    render_centrality_graph(None)
                    render_top_abs_bar_chart(
                        centrality_distribution_container,
                        None,
                        empty_text='Run centrality analysis to view distribution chart.',
                    )

                update_scatter_view()
                render_dataframe_table(
                    centrality_table_container,
                    df,
                    filter_input=centrality_search_input,
                    empty_text='No centrality results calculated yet.',
                )

                # render_benchmark_insights(right_body, state)

            # ==============================================================
            # COLLAPSE COL 1 AND 3
            # ==============================================================
            bind_collapsible_column(
                col=left_col,
                header=left_header,
                toggle_btn=left_toggle_btn,
                content_elements=(left_title, left_body, left_footer),
                open_classes=AppStyle.STRUCTURE_PAGE_LEFT_OPEN,
                closed_classes=AppStyle.STRUCTURE_PAGE_LEFT_CLOSED,
                side='left',
                state_dict=panel_state,
                state_key='left_collapsed',
            )
            bind_collapsible_column(
                col=right_col,
                header=right_header,
                toggle_btn=right_toggle_btn,
                content_elements=(right_title, right_body),
                open_classes=AppStyle.STRUCTURE_PAGE_RIGHT_OPEN,
                closed_classes=AppStyle.STRUCTURE_PAGE_RIGHT_CLOSED,
                side='right',
                state_dict=panel_state,
                state_key='right_collapsed',
            )

            # ==============================================================
            # EXECUTE ANALYSIS
            # ==============================================================
            async def handle_run_analysis():
                if not state.selected_measure_names:
                    ui.notify('Please select at least one centrality measure.', type='warning')
                    return

                run_btn.disable()
                run_btn.props('loading')
                try:
                    await run.io_bound(centrality_ctrl.run_analysis, state)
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