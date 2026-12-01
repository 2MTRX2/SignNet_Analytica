# preview_component.py
from typing import Callable, Literal, Optional, Any
from nicegui import ui

from app.ui.AppStyle import AppStyle
from app.controller.AppState import AppState, NetworkBundle, NetworkStats
from app.controller.GraphBuilderController import GraphBuilderController

graph_ctrl = GraphBuilderController()

# Renders the key-value stat line (either static or reactively bound to state.selected).
def render_stat_line(
    label: str,
    value: Any = '-',
    state: Optional[AppState] = None,
    extractor: Optional[Callable[[NetworkStats], Any]] = None,
    compact: bool = False,
) -> None:
    """Renders a horizontal key-value row for displaying a single network metric.

    Args:
        label (str): The display name of the metric shown on the left.
        value (Any, optional): The static value shown on the right when not bound 
            to session state. Defaults to '-'.
        state (Optional[AppState], optional): The session state object used for 
            reactive updates. Defaults to None.
        extractor (Optional[Callable[[NetworkStats], Any]], optional): A function 
            that extracts the target attribute from `NetworkStats` for reactive 
            binding. Defaults to None.
        compact (bool, optional): If True, applies smaller typography (`text-xs`) 
            and tighter spacing suited for the sidebar. Defaults to False.
    """
    text_size = 'text-xs' if compact else 'text-base'
    spacing = '' if compact else 'py-0.5'

    with ui.row().classes(f'w-full justify-between items-center no-wrap {spacing}'):
        ui.label(label).classes(f'{text_size} {AppStyle.TEXT_MUTED}')
        val_label = ui.label().classes(f'{text_size} font-medium {AppStyle.TEXT_MAIN}').style(AppStyle.FONT_SANS)

        if state is not None and extractor is not None:
            val_label.bind_text_from(
                state, 'selected', backward=lambda b: str(extractor(b.stats)) if (b and b.stats) else '-'
            )
        else:
            val_label.text = str(value)


# Renders a labeled percentage bar for network metrics.
def render_ratio_bar(
    title: str,
    hex_color: str,
    text_class: str,
    ratio_percent: float = 0.0,
    state: Optional[AppState] = None,
    extractor: Optional[Callable[[NetworkStats], float]] = None,
    compact: bool = False,
) -> None:
    """Renders a labeled linear progress bar for percentage-based network ratios.

    Args:
        title (str): The metric title displayed above the progress bar.
        hex_color (str): Hex color code applied to the active progress indicator.
        text_class (str): Tailwind CSS text color class for the percentage label.
        ratio_percent (float, optional): Static percentage value (0.0 to 100.0) used 
            in non-reactive mode. Defaults to 0.0.
        state (Optional[AppState], optional): The session state object for live 
            updates. Defaults to None.
        extractor (Optional[Callable[[NetworkStats], float]], optional): A function 
            extracting the percentage value (0.0 to 100.0) from `NetworkStats`. 
            Defaults to None.
        compact (bool, optional): If True, renders smaller text (`text-xs`) and a 
            thinner bar (`h-1.5`) for compact containers. Defaults to False.
    """
    text_size = 'text-xs' if compact else 'text-base'
    title_color = AppStyle.TEXT_MUTED if compact else AppStyle.TEXT_MAIN
    spacing = 'gap-0.5 mt-1' if compact else 'gap-1 mt-2'
    bar_height = 'h-1.5' if compact else 'h-2.5'

    with ui.column().classes(f'w-full {spacing}'):
        with ui.row().classes('w-full justify-between items-center'):
            ui.label(title).classes(f'{text_size} {title_color}')
            pct_label = ui.label().classes(f'{text_size} {text_class}').style(AppStyle.FONT_SANS)

        progress = ui.linear_progress(show_value=False).props('rounded track-color="grey-3"').classes(
            f'{bar_height} rounded-full'
        ).style(f'--q-primary: {hex_color}')

        # Modus 1: Reaktiv für die Sidebar
        if state is not None and extractor is not None:
            pct_label.bind_text_from(
                state, 'selected', backward=lambda b: f'{extractor(b.stats):.1f}%' if (b and b.stats) else '0.0%'
            )
            progress.bind_value_from(
                state, 'selected', backward=lambda b: (extractor(b.stats) / 100.0) if (b and b.stats) else 0.0
            )
        # Modus 2: Statisch für den Dialog
        else:
            pct = max(0.0, min(100.0, ratio_percent))
            pct_label.text = f'{pct:.1f}%'
            progress.value = pct / 100.0


# Constructs Dialog Shell 
def build_preview_dialog(
    state: AppState,
    target_attr: Literal['selected', 'loaded'] = 'selected',
    on_select: Optional[Callable[[], None]] = None,
    dialog_size: str = 'w-[90vw] max-w-none h-[85vh]',
) -> tuple[ui.dialog, ui.row]:
    """Constructs the hidden network preview dialog shell and content container.

    Args:
        state (AppState): The active user session state containing the network bundles.
        target_attr (Literal['selected', 'loaded'], optional): The attribute name on 
            `state` whose filename is bound to the dialog title. Defaults to 'selected'.
        on_select (Optional[Callable[[], None]], optional): Callback invoked when the 
            user confirms network selection. If None, only a close button is rendered. 
            Defaults to None.
        dialog_size (str, optional): Tailwind CSS width and height classes applied to 
            the dialog card. Defaults to 'w-[90vw] max-w-none h-[85vh]'.

    Returns:
        tuple[ui.dialog, ui.row]: A tuple containing the constructed `ui.dialog` 
            instance and the empty `ui.row` container to be populated upon opening.
    """
    with ui.dialog() as dialog, ui.card().classes(
        f'{dialog_size} p-6 flex flex-col justify-between {AppStyle.ROUNDED_LARGE} {AppStyle.MAIN_BG}'
    ):
        # Header
        with ui.row().classes('w-full justify-between items-center mb-4'):
            ui.label().classes(f'text-xl {AppStyle.TEXT_MAIN}').bind_text_from(
                state, target_attr,
                backward=lambda bundle: bundle.stats.filename if (bundle and bundle.stats) else 'Network Preview'
            )
            ui.button(icon='close', on_click=dialog.close).props(f'flat round dense {AppStyle.HOVER_NAV}')

        # Leerer Container für Visualisierung & Eigenschaften
        preview_content = ui.row().classes('w-full flex-1 gap-6 overflow-hidden')

        # Footer (je nach Kontext mit Select-Button oder nur Close)
        with ui.row().classes('w-full justify-end gap-2 mt-4'):
            if on_select is not None:
                def confirm_selection():
                    on_select()
                    dialog.close()

                ui.button('Cancel', on_click=dialog.close).props('flat no-caps').classes(f'{AppStyle.ROUNDED_MEDIUM}')
                ui.button('Select Network', on_click=confirm_selection).props('no-caps').classes(
                    f'{AppStyle.ACCENT_TEXT} {AppStyle.ROUNDED_MEDIUM} text-white'
                )
            else:
                ui.button('Close', on_click=dialog.close).props('no-caps').classes(
                    f'{AppStyle.ACCENT_TEXT} {AppStyle.ROUNDED_MEDIUM} text-white'
                )

    return dialog, preview_content


# Fills the preview container with graph & stats and opens the dialog.
def open_preview_dialog(
    state: AppState,
    preview_content: ui.row,
    dialog: ui.dialog,
    target_attr: Literal['selected', 'loaded'] = 'selected',
    stats_width: str = 'w-1/4',
) -> None:
    """Populates the preview dialog with the network graph and statistics, then opens it.

    Retrieves the target `NetworkBundle` from `state`, triggers lazy HTML graph 
    generation if not yet cached, renders the interactive `iframe` alongside the 
    topological metrics panel, and displays the dialog overlay.

    Args:
        state (AppState): The active user session state containing the network bundle.
        preview_content (ui.row): The container element inside the dialog to clear and 
            repopulate with the visualization and stats panel.
        dialog (ui.dialog): The dialog instance to open once content is rendered.
        target_attr (Literal['selected', 'loaded'], optional): The bundle attribute on 
            `state` to preview. Defaults to 'selected'.
        stats_width (str, optional): Tailwind CSS width class for the right-hand 
            statistics panel. Defaults to 'w-1/4'.
    """
    bundle: Optional[NetworkBundle] = getattr(state, target_attr, None)
    if not bundle:
        ui.notify('No network available to preview.', type='info')
        return

    # Falls noch kein HTML vorhanden ist, Visualisierung generieren
    if not bundle.visualization_html:
        graph_ctrl.generate_visualization(bundle=bundle, app_state=state)

    preview_content.clear()
    with preview_content:
        # Linke Seite: HTML-Visualisierung des Netzwerks
        with ui.column().classes(f'flex-1 h-full {AppStyle.ROUNDED_LARGE} overflow-hidden'):
            if bundle.visualization_html:
                iframe = ui.element('iframe').classes('w-full h-full border-0')
                iframe._props['srcdoc'] = bundle.visualization_html
            else:
                ui.label('No visualization available.').classes('p-4 text-gray-500')

        # Rechte Seite: Network Properties (Breite über stats_width anpassbar)
        with ui.column().classes(f'{stats_width} h-full p-6 {AppStyle.MAIN_BG} {AppStyle.ROUNDED_LARGE} gap-1 overflow-y-auto'):
            if bundle.stats:
                stats = bundle.stats
                render_stat_line('Number of Nodes', value=stats.num_nodes)
                render_stat_line('Number of Edges', value=stats.num_edges)
                render_stat_line('Directed', value='Yes' if stats.is_directed else 'No')
                render_stat_line('Number of Components', value=stats.num_components)
                render_stat_line('Number of Isolated Nodes', value=stats.num_isolated_nodes)

                ui.separator().classes('my-2')

                render_ratio_bar('Negative Edges Ratio', AppStyle.EDGE_NEGATIVE_HEX, 
                                 AppStyle.EDGE_NEGATIVE_TEXT, ratio_percent=stats.negative_edge_ratio)
                render_ratio_bar('Balanced Triad Ratio', AppStyle.EDGE_POSITIVE_HEX, 
                                 AppStyle.EDGE_POSITIVE_TEXT, ratio_percent=stats.balanced_triad_ratio)
                render_ratio_bar('Density', AppStyle.EDGE_POSITIVE_HEX, 
                                 AppStyle.EDGE_POSITIVE_TEXT, ratio_percent=stats.density)

    dialog.open()
