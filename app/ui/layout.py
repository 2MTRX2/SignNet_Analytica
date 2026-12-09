# layout.py
from contextlib import contextmanager
from typing import Optional
from nicegui import ui

from app.ui.AppStyle import AppStyle
from app.controller.AppState import get_session_state
from app.ui.components.sidebar_stats_component import render_sidebar_stats

# ==================================================================
# NAVIGATION
# ==================================================================
@contextmanager
def shared_layout(title: str = "SignNet Analytica", content_bg: Optional[str] = None, content_padding: str = "p-8",):
    """Provides a shared, responsive application layout for NiceGUI pages.

    Args:
        title (str, optional): The display title associated with the page layout. 
            Defaults to "SignNet Analytica".
        content_bg (Optional[str], optional): Custom Tailwind CSS background class 
            for the main content area. If None, defaults to `AppStyle.MAIN_BG` and 
            applies matching border and shadow styling.

    Yields:
        None: Yields control within the main content column context so child UI 
            elements can be rendered inside the page body.
    """
    bg_class = content_bg if content_bg else AppStyle.MAIN_BG
    ui.add_css(AppStyle.THIN_SCROLL_CSS)
    ui.query('body').classes(f'{AppStyle.MAIN_BG} overflow-hidden m-0 p-0')
    ui.query('.nicegui-content').classes('p-0 m-0 w-full h-screen')
    state = get_session_state()

    if not hasattr(state, 'is_sidebar_collapsed'):
        state.is_sidebar_collapsed = False

    with ui.row().classes('w-full h-screen p-4 gap-4 no-wrap items-stretch bg-slate-100'):
        
        # Sidebar
        sidebar = ui.column().classes(
            f'{AppStyle.SIDEBAR_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_LARGE} '
            f'p-6 w-64 h-full shrink-0 overflow-y-auto overflow-x-hidden thin-scroll {AppStyle.SHADOW_SMOOTH} transition-all duration-300'
        )

        with sidebar:
            # Logo & Toggle Button
            header_row = ui.row().classes('w-full items-center justify-between mb-6 no-wrap')
            with header_row:
                # Logo Link (clickable, navigates to home)
                logo_link = ui.link(target='/').classes('text-current no-underline hover:opacity-70 transition-opacity flex-1 overflow-hidden')
                with logo_link:
                    with ui.row().classes('items-center gap-md px-2 cursor-pointer no-wrap'):
                        # Icon
                        ui.icon('share', size='md').classes(f'{AppStyle.ACCENT_TEXT} shrink-0')
                        # Text
                        with ui.column().classes('gap-none'):
                            ui.label("SignNet").classes(f'text-xl font-bold tracking-tight {AppStyle.TEXT_MAIN} leading-none')
                            ui.label("Analytica").classes(f'text-xs {AppStyle.TEXT_MUTED} font-medium tracking-widest uppercase')

                toggle_btn = ui.button(icon='menu').props(f'flat round dense {AppStyle.HOVER_NAV}').classes('shrink-0')

            current_path = ui.context.client.page.path

            # Label, route, and icon for each navigation item (pages)
            nav_items = [
                ('Network Library', '/library', 'local_library'),
                ('Network Structure', '/structure', 'hub'),
                ('Network Dynamics', '/dynamics', 'timeline'),
                ('Network Lab', '/lab', 'science'),
            ]

            # Buttons for each page
            nav_buttons = []
            with ui.column().classes('w-full gap-xs shrink-0'):
                for label, route, icon_name in nav_items:
                    is_active = current_path == route
                    # Styling if selected or not
                    state_classes = (
                        f'bg-slate-200/80 {AppStyle.ACCENT_TEXT}'
                        if is_active
                        else f'font-normal {AppStyle.TEXT_NAV} {AppStyle.HOVER_NAV}'
                    )
                    btn = ui.button(
                        label,
                        icon=icon_name,
                        on_click=lambda _, r=route: ui.navigate.to(r),
                    ).props('flat align=left no-caps no-wrap').classes(
                        f'w-full text-base {AppStyle.ROUNDED_MEDIUM} py-2.5 {state_classes}'
                    )
                    with btn:
                        tip = ui.tooltip(label).props('anchor="center right" self="center left"').classes(
                            f'{AppStyle.ACCENT} text-white text-xs font-medium px-2.5 py-1 rounded-md shadow-sm'
                        )

                    nav_buttons.append((btn, label, tip))

            # Stats Box (only visible when sidebar is expanded)
            stats_wrapper = ui.column().classes('w-full mt-auto shrink-0')
            with stats_wrapper:
                open_preview = render_sidebar_stats()

            # Mini Stats Button (only visible when sidebar is collapsed)
            mini_stats_btn = ui.button(
                icon='analytics',
                on_click=open_preview
            ).props('flat round').classes(f'mt-auto mx-auto {AppStyle.ACCENT_TEXT}')
            with mini_stats_btn:
                ui.tooltip('Active Network Stats').props('anchor="center right" self="center left"').classes(
                    f'{AppStyle.ACCENT} text-white text-xs font-medium px-2.5 py-1 rounded-md shadow-sm'
                )

        # Change sidebar state: expanded or collapsed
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

        # conserves the state of the sidebar across page reloads
        apply_sidebar_state()

        # Content Area
        is_white = bg_class == AppStyle.MAIN_BG
        card_effects = f'{AppStyle.BORDER_CLEAN} {AppStyle.SHADOW_SMOOTH}' if is_white else ''
        
        with ui.column().classes(f'{content_padding} {bg_class} {card_effects} {AppStyle.ROUNDED_LARGE} h-full grow min-w-0 overflow-auto thin-scroll {AppStyle.TEXT_MAIN}'):
            yield


