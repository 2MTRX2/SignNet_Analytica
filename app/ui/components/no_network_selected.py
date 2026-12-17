# no_network_selected.py
from nicegui import ui

from app.ui.AppStyle import AppStyle


def render_no_network_selected(
    title: str = 'No Active Network Selected',
    message: str = 'Please select or upload a signed network in the Network Library first.',
    button_label: str = 'Go to Network Library',
    target_route: str = '/library',
) -> None:
    """Rendert den Empty-State, wenn in der aktuellen Session kein Netzwerk ausgewählt ist."""
    with ui.column().classes('w-full h-full items-center justify-center text-center gap-3'):
        ui.icon('hub', size='xl').classes(AppStyle.ACCENT_TEXT)
        ui.label(title).classes(f'text-lg {AppStyle.TEXT_MAIN}')
        ui.label(message).classes(f'text-sm {AppStyle.TEXT_MUTED}')
        ui.button(
            button_label,
            icon='local_library',
            on_click=lambda: ui.navigate.to(target_route),
        ).props('no-caps').classes(
            f'{AppStyle.ACCENT} text-white {AppStyle.HOVER_ACCENT} {AppStyle.ROUNDED_MEDIUM} px-5 py-2 mt-2'
        )
