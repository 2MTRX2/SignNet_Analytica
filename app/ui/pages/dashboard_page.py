# dashboard.py
from nicegui import ui
from app.ui.layout import shared_layout
from app.ui.AppStyle import AppStyle


def init_dashboard_page():
    @ui.page('/')
    async def dashboard_page():
        await ui.context.client.connected()
        with shared_layout():
            # Titel
            with ui.column().classes('w-full mb-6 gap-xs'):
                ui.label("SignNet Analytica").classes(f'text-3xl {AppStyle.FONT_SANS} {AppStyle.TEXT_MAIN}')

            cards = [
                ('Network Library', 'Upload and manage network datasets.', 'local_library', '/library'),
                ('Network Structure', 'Analyze the topological structure and nodes of your networks with centrality measures.', 'hub', '/structure'),
                ('Network Dynamics', 'Analyze the stability and efficiency of your networks over time.', 'timeline', '/dynamics'),
                ('Network Lab', 'Experiment freely with algorithms and test datasets.', 'science', '/lab'),
            ]

            # Grid for pages
            with ui.element('div').classes('grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-6 w-full'):
                for title, description, icon_name, route in cards:
                    with ui.card().classes(
                        f'w-full p-4 sm:p-6 cursor-pointer {AppStyle.HOVER_CARD} {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_LARGE}'
                    ).on('click', lambda _, r=route: ui.navigate.to(r)):
                        with ui.element('div').classes('flex flex-col sm:flex-row items-start sm:items-center gap-3 sm:gap-4 w-full'):
                            ui.icon(icon_name, size='lg').classes(f'{AppStyle.ACCENT_TEXT} shrink-0')
                            with ui.element('div').classes('flex-1 min-w-0 w-full'):
                                ui.label(title).classes(f'text-lg {AppStyle.TEXT_MAIN} break-words')
                                ui.label(description).classes(f'text-sm {AppStyle.TEXT_MUTED} break-words')

