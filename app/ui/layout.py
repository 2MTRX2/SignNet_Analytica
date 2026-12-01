# layout.py
from contextlib import contextmanager
from typing import Optional
from nicegui import ui

from app.ui.AppStyle import AppStyle
from app.controller.AppState import get_session_state
from app.controller.GraphBuilderController import GraphBuilderController

graph_ctrl = GraphBuilderController()


# ==================================================================
# NAVIGATION SELECTED NETWORK STATS
# ==================================================================
def _render_sidebar_stats():
    """Reactive Stat-Box for state.selected with click-to-open network preview popup."""
    state = get_session_state()

    def render_ratio_bar(title: str, ratio_percent: float, fill_class: str, text_class: str):
        pct = max(0.0, min(100.0, ratio_percent))
        with ui.column().classes('w-full gap-1 mt-2'):
            with ui.row().classes('w-full justify-between items-center'):
                ui.label(title).classes(f'text-base {AppStyle.TEXT_MAIN}')
                ui.label(f'{pct:.1f}%').classes(f'text-base {text_class}')
            with ui.element('div').classes('w-full h-2.5 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden'):
                ui.element('div').classes(f'h-full {fill_class} rounded-full transition-all duration-300').style(f'width: {pct}%')

    # Großer Preview-Dialog (analog zur library_page, ohne Select-Button)
    with ui.dialog() as stats_dialog, ui.card().classes(
        f'w-[90vw] max-w-none h-[85vh] p-6 flex flex-col justify-between {AppStyle.ROUNDED_LARGE} {AppStyle.MAIN_BG}'
    ):
        # Header
        with ui.row().classes('w-full justify-between items-center mb-4'):
            ui.label().classes(f'text-xl {AppStyle.TEXT_MAIN}').bind_text_from(
                state, 'selected',
                backward=lambda bundle: bundle.stats.filename if (bundle and bundle.stats) else 'Network Preview'
            )
            ui.button(icon='close', on_click=stats_dialog.close).props(f'flat round dense {AppStyle.HOVER_NAV}')

        # Container für Visualisierung & Eigenschaften
        preview_content = ui.row().classes('w-full flex-1 gap-6 overflow-hidden')

        # Footer (nur Close-Button)
        with ui.row().classes('w-full justify-end gap-2 mt-4'):
            ui.button('Close', on_click=stats_dialog.close).props('no-caps').classes(
                f'{AppStyle.ACCENT_TEXT} {AppStyle.ROUNDED_MEDIUM} text-white'
            )

    def open_preview_dialog():
        if not state.selected:
            ui.notify('No active network selected.', type='info')
            return

        # Falls noch kein HTML vorhanden ist, Visualisierung für state.selected generieren
        if not state.selected.visualization_html:
            graph_ctrl.generate_visualization(bundle=state.selected, app_state=state)

        preview_content.clear()
        with preview_content:
            # Linke Seite: HTML-Visualisierung des Netzwerks
            with ui.column().classes(f'flex-1 h-full {AppStyle.ROUNDED_LARGE} overflow-hidden'):
                if state.selected.visualization_html:
                    iframe = ui.element('iframe').classes('w-full h-full border-0')
                    iframe._props['srcdoc'] = state.selected.visualization_html
                else:
                    ui.label('No visualization available.').classes('p-4 text-gray-500')

            # Rechte Seite: Network Properties
            with ui.column().classes(f'w-1/4 h-full p-6 {AppStyle.MAIN_BG} {AppStyle.ROUNDED_LARGE} gap-1 overflow-y-auto'):
                if state.selected.stats:
                    stats = state.selected.stats
                    ui.label(f'Number of Nodes: {stats.num_nodes}').classes(f'text-base {AppStyle.TEXT_MAIN}')
                    ui.label(f'Number of Edges: {stats.num_edges}').classes(f'text-base {AppStyle.TEXT_MAIN}')
                    ui.label(f"Directed: {'Yes' if stats.is_directed else 'No'}").classes(f'text-base {AppStyle.TEXT_MAIN}')
                    ui.label(f'Number of Components: {stats.num_components}').classes(f'text-base {AppStyle.TEXT_MAIN}')
                    ui.label(f'Number of Isolated Nodes: {stats.num_isolated_nodes}').classes(f'text-base {AppStyle.TEXT_MAIN}')

                    render_ratio_bar(
                        title='Negative Edges Ratio',
                        ratio_percent=stats.negative_edge_ratio,
                        fill_class=AppStyle.EDGE_NEGATIVE,
                        text_class=AppStyle.EDGE_NEGATIVE_TEXT
                    )
                    render_ratio_bar(
                        title='Balanced Triad Ratio',
                        ratio_percent=stats.balanced_triad_ratio,
                        fill_class=AppStyle.EDGE_POSITIVE,
                        text_class=AppStyle.EDGE_POSITIVE_TEXT
                    )
                    render_ratio_bar(
                        title='Density',
                        ratio_percent=stats.density,
                        fill_class=AppStyle.EDGE_POSITIVE,
                        text_class=AppStyle.EDGE_POSITIVE_TEXT
                    )

        stats_dialog.open()

    # 2. Box, wenn KEIN Netzwerk ausgewählt ist
    with ui.column().classes(
        f'w-full mt-auto shrink-0 p-4 {AppStyle.MAIN_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_MEDIUM} gap-1'
    ).bind_visibility_from(state, 'selected', backward=lambda b: b is None or b.stats is None):
        ui.label('No Active Network').classes(f'text-xs {AppStyle.TEXT_MUTED}')
        ui.label('Select a network in the library.').classes(f'text-xs {AppStyle.TEXT_MUTED}')

    # 3. Klickbare Box, wenn ein Netzwerk ausgewählt ist
    with ui.column().classes(
        f'w-full mt-auto shrink-0 p-4 {AppStyle.MAIN_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_MEDIUM} gap-1.5 '
        f'cursor-pointer hover:bg-slate-200/50 transition-colors'
    ).on('click', open_preview_dialog).bind_visibility_from(
        state, 'selected', backward=lambda b: b is not None and b.stats is not None
    ):
        
        # Filename mit kleinem Hinweis-Icon
        with ui.row().classes('w-full justify-between items-center no-wrap'):
            ui.label().classes(f'text-sm truncate {AppStyle.TEXT_MAIN}').bind_text_from(
                state, 'selected', backward=lambda b: b.stats.filename if (b and b.stats) else ''
            )
            ui.icon('open_in_new', size='xs').classes(AppStyle.TEXT_MUTED)
            
        ui.separator().classes('my-1')

        # Key-Value Rows
        def stat_line(label: str, extractor):
            with ui.row().classes('w-full justify-between items-center no-wrap'):
                ui.label(label).classes(f'text-xs {AppStyle.TEXT_MUTED}')
                ui.label().classes(f'text-xs font-medium {AppStyle.TEXT_MAIN}').style(AppStyle.FONT_SANS).bind_text_from(
                    state, 'selected', backward=lambda b: str(extractor(b.stats)) if (b and b.stats) else '-'
                )

        stat_line('Nodes', lambda s: s.num_nodes)
        stat_line('Edges', lambda s: s.num_edges)
        stat_line('Directed', lambda s: 'Yes' if s.is_directed else 'No')
        stat_line('Components', lambda s: s.num_components)
        stat_line('Isolated', lambda s: s.num_isolated_nodes)

        # Ratio Bars
        def ratio_line(title: str, extractor, hex_color: str, text_class: str):
            with ui.column().classes('w-full gap-0.5 mt-1'):
                with ui.row().classes('w-full justify-between items-center'):
                    ui.label(title).classes(f'text-xs {AppStyle.TEXT_MUTED}')
                    ui.label().classes(f'text-xs {text_class}').style(AppStyle.FONT_SANS).bind_text_from(
                        state, 'selected', backward=lambda b: f'{extractor(b.stats):.1f}%' if (b and b.stats) else '0.0%'
                    )
                ui.linear_progress(show_value=False).props('rounded track-color="grey-3"').classes(
                    'h-1.5 rounded-full'
                ).style(f'--q-primary: {hex_color}').bind_value_from(
                    state, 'selected', backward=lambda b: (extractor(b.stats) / 100.0) if (b and b.stats) else 0.0
                )

        ratio_line('Neg. Edges', lambda s: s.negative_edge_ratio, AppStyle.EDGE_NEGATIVE_HEX, AppStyle.EDGE_NEGATIVE_TEXT)
        ratio_line('Bal. Triads', lambda s: s.balanced_triad_ratio, AppStyle.EDGE_POSITIVE_HEX, AppStyle.EDGE_POSITIVE_TEXT)
        ratio_line('Density', lambda s: s.density, AppStyle.EDGE_POSITIVE_HEX, AppStyle.EDGE_POSITIVE_TEXT)

    return open_preview_dialog  


# ==================================================================
# NAVIGATION
# ==================================================================
@contextmanager
def shared_layout(title: str = "SignNet Analytica", content_bg: Optional[str] = None):
    """
    A context manager that provides a shared layout for NiceGUI pages with a collapsible sidebar.
    """
    bg_class = content_bg if content_bg else AppStyle.MAIN_BG
    ui.query('body').classes(AppStyle.MAIN_BG)
    state = get_session_state()

    if not hasattr(state, 'is_sidebar_collapsed'):
        state.is_sidebar_collapsed = False

    with ui.row().classes('w-full h-screen p-4 gap-4 no-wrap items-stretch bg-slate-100'):
        
        # Sidebar
        sidebar = ui.column().classes(
            f'{AppStyle.SIDEBAR_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_LARGE} '
            f'p-6 w-64 h-full shrink-0 overflow-y-auto overflow-x-hidden {AppStyle.SHADOW_SMOOTH} transition-all duration-300'
        )

        with sidebar:
            # 1. Header: Logo & Einklapp-Button
            header_row = ui.row().classes('w-full items-center justify-between mb-6 no-wrap')
            with header_row:
                logo_link = ui.link(target='/').classes('text-current no-underline hover:opacity-70 transition-opacity flex-1 overflow-hidden')
                with logo_link:
                    with ui.row().classes('items-center gap-md px-2 cursor-pointer no-wrap'):
                        ui.icon('share', size='md').classes(f'{AppStyle.ACCENT_TEXT} shrink-0')
                        with ui.column().classes('gap-none'):
                            ui.label("SignNet").classes(f'text-xl font-bold tracking-tight {AppStyle.TEXT_MAIN} leading-none')
                            ui.label("Analytica").classes(f'text-xs {AppStyle.TEXT_MUTED} font-medium tracking-widest uppercase')

                toggle_btn = ui.button(icon='menu').props(f'flat round dense {AppStyle.HOVER_NAV}').classes('shrink-0')

            current_path = ui.context.client.page.path

            nav_items = [
                ('Network Library', '/library', 'local_library'),
                ('Network Structure', '/structure', 'hub'),
                ('Network Dynamics', '/dynamics', 'timeline'),
                ('Network Lab', '/lab', 'science'),
            ]

            # 2. Vertikale Navigations-Buttons (mit nativem Text & Icon für identisches Schriftbild)
            nav_buttons = []
            with ui.column().classes('w-full gap-xs shrink-0'):
                for label, route, icon_name in nav_items:
                    is_active = current_path == route
                    state_classes = (
                        f'bg-slate-200/80 {AppStyle.ACCENT_TEXT}'
                        if is_active
                        else f'font-normal {AppStyle.TEXT_NAV} {AppStyle.HOVER_NAV}'
                    )

                    btn = ui.button(
                        label,
                        icon=icon_name,
                        on_click=lambda _, r=route: ui.navigate.to(r),
                    ).props('flat align=left no-caps').classes(
                        f'w-full text-base {AppStyle.ROUNDED_MEDIUM} py-2.5 {state_classes}'
                    )
                    with btn:
                        tip = ui.tooltip(label).props('anchor="center right" self="center left"')

                    nav_buttons.append((btn, label, tip))

            # 3. Statistik-Box (groß wenn ausgeklappt, kompaktes Icon wenn eingeklappt)
            stats_wrapper = ui.column().classes('w-full mt-auto shrink-0')
            with stats_wrapper:
                open_preview = _render_sidebar_stats()

            mini_stats_btn = ui.button(
                icon='analytics',
                on_click=open_preview
            ).props('flat round').classes(f'mt-auto mx-auto {AppStyle.ACCENT_TEXT}')
            with mini_stats_btn:
                ui.tooltip('Active Network Stats').props('anchor="center right" self="center left"')


        # Zustand anwenden (eingeklappt vs. ausgeklappt)
        def apply_sidebar_state():
            collapsed = state.is_sidebar_collapsed
            if collapsed:
                sidebar.classes(remove='w-64 p-6', add='w-20 p-3 items-center')
                header_row.classes(remove='justify-between', add='justify-center')
                logo_link.set_visibility(False)
                stats_wrapper.set_visibility(False)
                mini_stats_btn.set_visibility(True)
                for btn, label, tip in nav_buttons:
                    btn.text = ''
                    btn.props(remove='align=left', add='align=center')
                    tip.set_visibility(True)
            else:
                sidebar.classes(remove='w-20 p-3 items-center', add='w-64 p-6')
                header_row.classes(remove='justify-center', add='justify-between')
                logo_link.set_visibility(True)
                stats_wrapper.set_visibility(True)
                mini_stats_btn.set_visibility(False)
                for btn, label, tip in nav_buttons:
                    btn.text = label
                    btn.props(remove='align=center', add='align=left')
                    tip.set_visibility(False)

        def toggle_sidebar():
            state.is_sidebar_collapsed = not state.is_sidebar_collapsed
            apply_sidebar_state()

        toggle_btn.on_click(toggle_sidebar)
        apply_sidebar_state()

        # 4. Content Area
        is_white = bg_class == AppStyle.MAIN_BG
        card_effects = f'{AppStyle.BORDER_CLEAN} {AppStyle.SHADOW_SMOOTH}' if is_white else ''
        
        with ui.column().classes(f'p-8 {bg_class} {card_effects} {AppStyle.ROUNDED_LARGE} h-full grow overflow-auto {AppStyle.TEXT_MAIN}'):
            yield

