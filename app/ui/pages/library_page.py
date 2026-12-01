# library_page.py
from nicegui import ui

from app.ui.layout import shared_layout
from app.ui.AppStyle import AppStyle
from app.controller.AppState import get_session_state
from app.controller.LoadingController import LoadingController
from signnet.io.DatasetRegistry import DatasetRegistry
from app.ui.components.preview_component import build_preview_dialog, open_preview_dialog
from app.ui.components.upload_component import build_upload_dialog

upload_ctrl = LoadingController()

def init_library_page():
    @ui.page('/library')
    async def library_page():
        await ui.context.client.connected()
        state = get_session_state()

        with shared_layout():
            # Check if some network is already loaded & set it as selected & notify the user
            def handle_select_network():
                if not state.loaded:
                    return
                upload_ctrl.commit_loaded_network(state)
                if state.selected and state.selected.stats:
                    ui.notify(f'Selected "{state.selected.stats.filename}" as active network.', type='positive')

            # Building Dialogs for Upload and Network Selection
            selection_dialog, selection_content = build_preview_dialog(
                state=state,
                target_attr='loaded',
                on_select=handle_select_network,
            )
            upload_dialog = build_upload_dialog(
                state=state,
                selection_content=selection_content,
                selection_dialog=selection_dialog,
            )

            # If you select a predefined dataset, load it and open the preview dialog to select the network
            def handle_predefined_select(dataset_name: str):
                try:
                    upload_ctrl.process_predefined_upload(dataset_name, state)
                    ui.notify(f'Dataset "{dataset_name}" loaded!', type='positive')
                    open_preview_dialog(
                        state=state,
                        preview_content=selection_content,
                        dialog=selection_dialog,
                        target_attr='loaded',
                    )
                except Exception as e:
                    ui.notify(f'Error loading dataset "{dataset_name}": {e}', type='negative')

            # UI Layout: Upload Box + Predefined Datasets
            with ui.grid().classes('w-full gap-6 mt-4'):
                # Upload Box
                with ui.card().props('flat').classes(
                    f'p-6 cursor-pointer {AppStyle.HOVER_CARD} '
                    f'border-2 border-dashed border-gray-300 {AppStyle.ROUNDED_LARGE} items-center justify-center min-h-[180px]'
                ).on('click', upload_dialog.open):
                    with ui.column().classes('items-center justify-center gap-2 py-4 text-center'):
                        ui.icon('add', size='xl').classes(AppStyle.ACCENT_TEXT)
                        ui.label('Upload Networks').classes(f'text-lg {AppStyle.TEXT_MAIN} {AppStyle.FONT_SANS}')
                        ui.label('Import a new network dataset').classes(f'text-sm {AppStyle.TEXT_MUTED} {AppStyle.FONT_SANS}')

                # Predefined Datasets
                for dataset_name in DatasetRegistry.get_available_names():
                    info = DatasetRegistry.get_info(dataset_name)

                    with ui.card().classes(
                        f'p-6 cursor-pointer {AppStyle.HOVER_CARD} {AppStyle.CARD_BG} '
                        f'{AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_LARGE} justify-between min-h-[180px]'
                    ).on('click', lambda _, name=dataset_name: handle_predefined_select(name)):
                        with ui.column().classes('w-full gap-1'):
                            with ui.row().classes('w-full justify-between items-center'):
                                ui.icon('hub', size='md').classes(AppStyle.ACCENT_TEXT)
                                ui.label(info.representation_type).classes(
                                    f'text-xs px-2 py-0.5 rounded-full bg-gray-200 dark:bg-gray-700 {AppStyle.TEXT_MUTED}'
                                )
                            ui.label(dataset_name).classes(f'text-lg mt-2 {AppStyle.TEXT_MAIN} {AppStyle.FONT_SANS}')
                            if getattr(info, 'description', None):
                                ui.label(info.description).classes(f'text-sm {AppStyle.TEXT_MUTED} line-clamp-2')
