# sidebar_stats_component.py
from nicegui import ui
from typing import Callable

from app.ui.AppStyle import AppStyle
from app.controller.AppState import get_session_state
from app.ui.components.preview_component import open_preview_dialog, render_stat_line
from app.ui.components.preview_component import build_preview_dialog, open_preview_dialog, render_ratio_bar, render_stat_line

def render_sidebar_stats() -> Callable[[], None]:
    """Renders a reactive network statistics card in the sidebar and initializes its preview dialog.

    Returns:
        Callable[[], None]: A parameterless callback function (`trigger_preview`) that populates 
            and opens the network preview dialog, allowing external triggers (such as the 
            collapsed sidebar icon) to reuse the same dialog instance.
    """
    state = get_session_state()

    # Construct the preview dialog (hidden by default)
    stats_dialog, preview_content = build_preview_dialog(
        state=state,
        target_attr='selected',
    )

    # Trigger function to open the preview dialog when the stats box is clicked
    def trigger_preview():
        open_preview_dialog(
            state=state,
            preview_content=preview_content,
            dialog=stats_dialog,
            target_attr='selected',
        )

    # NAVIGATION: Sidebar Stats Box (only visible when a network is selected)
    # If no network is selected, show a message prompting the user to select one
    with ui.column().classes(
        f'w-full mt-auto shrink-0 p-4 {AppStyle.MAIN_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_MEDIUM} gap-1'
    ).bind_visibility_from(state, 'selected', backward=lambda b: b is None or b.stats is None):
        ui.label('No Active Network').classes(f'text-xs {AppStyle.TEXT_MUTED}')
        ui.label('Select a network in the library.').classes(f'text-xs {AppStyle.TEXT_MUTED}')

    # If a network is selected, show the stats box with key-value pairs and ratio bars. Clicking on it opens the preview dialog.
    with ui.column().classes(
        f'w-full mt-auto shrink-0 p-4 {AppStyle.MAIN_BG} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_MEDIUM} gap-1.5 '
        f'cursor-pointer hover:bg-slate-200/50 transition-colors'
    ).on('click', trigger_preview).bind_visibility_from( # when you click on the stats box, you open the preview dialog
        state, 'selected', backward=lambda b: b is not None and b.stats is not None
    ):
        # Filename 
        with ui.row().classes('w-full justify-between items-center no-wrap'):
            ui.label().classes(f'text-sm truncate {AppStyle.TEXT_MAIN}').bind_text_from(
                state, 'selected', backward=lambda b: b.stats.filename if (b and b.stats) else ''
            )

        ui.separator().classes('my-1')

        # Key-Value Stats
        render_stat_line('Nodes', state=state, extractor=lambda s: s.num_nodes, compact=True)
        render_stat_line('Edges', state=state, extractor=lambda s: s.num_edges, compact=True)
        render_stat_line('Directed', state=state, extractor=lambda s: 'Yes' if s.is_directed else 'No', compact=True)
        render_stat_line('Components', state=state, extractor=lambda s: s.num_components, compact=True)
        render_stat_line('Isolated', state=state, extractor=lambda s: s.num_isolated_nodes, compact=True)
        # Ratio Bars
        render_ratio_bar('Neg. Edges', AppStyle.EDGE_NEGATIVE_HEX, AppStyle.EDGE_NEGATIVE_TEXT, state=state, extractor=lambda s: s.negative_edge_ratio, compact=True)
        render_ratio_bar('Bal. Triads', AppStyle.EDGE_POSITIVE_HEX, AppStyle.EDGE_POSITIVE_TEXT, state=state, extractor=lambda s: s.balanced_triad_ratio, compact=True)
        render_ratio_bar('Density', AppStyle.EDGE_POSITIVE_HEX, AppStyle.EDGE_POSITIVE_TEXT, state=state, extractor=lambda s: s.density, compact=True)


    return trigger_preview  