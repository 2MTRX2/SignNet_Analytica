# upload_component.py
import io
from nicegui import events, ui

from app.ui.AppStyle import AppStyle
from app.controller.AppState import AppState
from app.controller.LoadingController import LoadingController
from signnet.io.LoadingRegistry import REPRESENTATION_REGISTRY, STRATEGY_REGISTRY
from app.ui.components.preview_component import open_preview_dialog

upload_ctrl = LoadingController()

def render_mapping_fields(state: AppState, mapping_fields_container: ui.column) -> None:
    """Renders dynamic column mapping inputs for edge list imports.

    Args:
        state (AppState): The active user session state containing `available_columns` 
            and the bound column mapping attributes.
        mapping_fields_container (ui.column): The UI container element to clear and 
            repopulate with the mapping inputs.
    """
    # Clear previous mapping fields and render new ones based on available columns
    mapping_fields_container.clear()
    with mapping_fields_container:
        cols = state.available_columns
        with ui.row().classes('w-full gap-3'):
            if cols:
                ui.select(options=cols, label='Source').bind_value(state, 'source_column_name').classes('flex-1')
                ui.select(options=cols, label='Target').bind_value(state, 'target_column_name').classes('flex-1')
                ui.select(options=cols, label='Sign').bind_value(state, 'sign_column_name').classes('flex-1')
            else:
                ui.input(label='Source').bind_value(state, 'source_column_name').classes('flex-1')
                ui.input(label='Target').bind_value(state, 'target_column_name').classes('flex-1')
                ui.input(label='Sign').bind_value(state, 'sign_column_name').classes('flex-1')


async def handle_upload(
    state: AppState,
    event: events.UploadEventArguments,
    pending_file: dict,
    mapping_fields_container: ui.column,
) -> None:
    """Processes an incoming file upload event to stage raw bytes and extract column headers.

    Args:
        state (AppState): The active user session state to update with detected file 
            format and column metadata.
        event (events.UploadEventArguments): The NiceGUI upload event carrying the file 
            stream and filename.
        pending_file (dict): A mutable dictionary (`{'bytes': ..., 'name': ...}`) used 
            to stage the uploaded file across UI callbacks.
        mapping_fields_container (ui.column): The container passed to `render_mapping_fields` 
            to update the column selection UI.
    """
    raw_bytes = await event.file.read()
    pending_file['bytes'] = raw_bytes
    pending_file['name'] = event.file.name
    file_buffer = io.BytesIO(raw_bytes)

    ext = event.file.name.split('.')[-1].lower()
    if ext in ['csv', 'xlsx', 'json']:
        state.selected_file_type = 'excel' if ext == 'xlsx' else ext

    try:
        temp_rep = REPRESENTATION_REGISTRY['Edge List']()
        fmt = state.selected_file_type.lower()
        temp_loader = STRATEGY_REGISTRY[fmt](temp_rep)

        df_raw = temp_loader.read_raw(file_buffer)
        available_cols = list(df_raw.columns)
        state.available_columns = available_cols

        if len(available_cols) >= 3:
            state.source_column_name = available_cols[0]
            state.target_column_name = available_cols[1]
            state.sign_column_name = available_cols[2]

        render_mapping_fields(state, mapping_fields_container)

        if state.selected_repr_type == 'Edge List':
            ui.notify(f'File "{event.file.name}" received! Please verify columns.', type='info')
        else:
            ui.notify(f'File "{event.file.name}" successfully received!', type='positive')

    except Exception as e:
        ui.notify(f'Could not read columns: {e}', type='negative')


def process_and_close(
    state: AppState,
    pending_file: dict,
    upload_dialog: ui.dialog,
    selection_content: ui.row,
    selection_dialog: ui.dialog,
) -> None:
    """Validates configuration constraints, parses the staged network, and opens the preview.

    Args:
        state (AppState): The active user session state containing import settings and 
            receiving the staged `NetworkBundle`.
        pending_file (dict): The staged file dictionary containing raw `'bytes'` and `'name'`.
        upload_dialog (ui.dialog): The upload configuration dialog to close upon success.
        selection_content (ui.row): The content container inside `selection_dialog` to 
            populate with the network preview.
        selection_dialog (ui.dialog): The preview dialog to open after parsing succeeds.
    """
    if state.is_directed:
        ui.notify('The current implementation does not support directed networks.', type='warning')
        return
    if pending_file['bytes'] is None:
        ui.notify('Please upload a file first!', type='warning')
        return

    try:
        file_buffer = io.BytesIO(pending_file['bytes'])
        upload_ctrl.process_upload(file_buffer, state, pending_file["name"])
        ui.notify('Network successfully loaded!', type='positive')
        upload_dialog.close()
        open_preview_dialog(
            state=state,
            preview_content=selection_content,
            dialog=selection_dialog,
            target_attr='loaded',
        )
    except Exception as e:
        ui.notify(f'Error loading network: {e}', type='negative')


def build_upload_dialog(
    state: AppState,
    selection_content: ui.row,
    selection_dialog: ui.dialog,
) -> ui.dialog:
    """Constructs the network upload and import configuration dialog.

    Args:
        state (AppState): The active user session state bound to the configuration controls.
        selection_content (ui.row): The preview dialog container passed to `process_and_close`.
        selection_dialog (ui.dialog): The preview dialog instance passed to `process_and_close`.

    Returns:
        ui.dialog: The constructed, initially hidden upload dialog instance.
    """
    pending_file: dict = {'bytes': None, 'name': None}

    with ui.dialog() as upload_dialog, ui.card().classes(f'w-full max-w-2xl p-6 {AppStyle.ROUNDED_LARGE}'):
        # Header
        with ui.row().classes('w-full justify-between items-center mb-4'):
            ui.label('Upload Networks').classes(f'text-xl {AppStyle.TEXT_MAIN} {AppStyle.FONT_SANS}')
            ui.button(icon='close', on_click=upload_dialog.close).props(f'flat round dense {AppStyle.HOVER_NAV}')

        # Drag & Drop Upload-Box
        ui.upload(
            label='Drag and drop or choose your network',
            on_upload=lambda e: handle_upload(state, e, pending_file, mapping_fields_container),
            auto_upload=True,
            max_files=1
        ).props('flat bordered accept=.csv,.xlsx,.json').classes(f'w-full {AppStyle.BORDER_CLEAN} {AppStyle.ROUNDED_LARGE}')

        # Configuration of Upload Process
        with ui.column().classes('w-full gap-4 mt-4'):
            # File Type Selection
            ui.select(
                options=['csv', 'excel', 'json'],
                label='File Type'
            ).bind_value(state, 'selected_file_type').classes('w-full')

            # Representation Type Radio
            with ui.column().classes('gap-1'):
                ui.label('Representation').classes(f'text-xs {AppStyle.TEXT_MUTED} {AppStyle.FONT_SANS}')
                ui.radio(
                    options=['Edge List', 'Adjacency Matrix']
                ).bind_value(state, 'selected_repr_type').props('inline')

            # Checkbox for Directed Network
            ui.checkbox('Directed Network').bind_value(state, 'is_directed')

            # Column Mapping
            with ui.column().classes('w-full gap-2').bind_visibility_from(
                state, 'selected_repr_type', value='Edge List'
            ):
                ui.separator()
                ui.label('Column Mapping').classes(f'text-xs {AppStyle.ACCENT_TEXT} {AppStyle.FONT_SANS}')
                mapping_fields_container = ui.column().classes('w-full')
                render_mapping_fields(state, mapping_fields_container)

        # Footer: Cancel Button and Process Network Button
        with ui.row().classes('w-full justify-end gap-2 mt-6'):
            ui.button('Cancel', on_click=upload_dialog.close).props('flat no-caps').classes(f'{AppStyle.ROUNDED_MEDIUM}')
            ui.button(
                'Process Network',
                on_click=lambda: process_and_close(state, pending_file, upload_dialog, selection_content, selection_dialog)
            ).props('no-caps').classes(f'{AppStyle.ACCENT_TEXT} {AppStyle.ROUNDED_MEDIUM} text-white')

    return upload_dialog
