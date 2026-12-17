# table_download.py
from collections.abc import Callable
import pandas as pd
from nicegui import ui

from app.ui.AppStyle import AppStyle

def build_csv_bytes(
    df: pd.DataFrame,
    *,
    index_label: str = 'Node',
    filter_query: str | None = None,
    filter_column: str | None = None,
) -> bytes:
    """Filtert ein DataFrame optional nach einer Spalte/dem Index und serialisiert es als UTF-8-SIG-CSV."""
    df_export = df.copy()
    needle = (filter_query or '').strip().lower()

    if needle:
        if filter_column and filter_column in df_export.columns:
            series = df_export[filter_column].astype(str)
        else:
            series = df_export.index.astype(str)
        mask = series.str.lower().str.contains(needle, regex=False)
        df_export = df_export[mask]

    include_index = index_label not in df_export.columns
    return df_export.to_csv(
        index=include_index,
        index_label=index_label if include_index else None,
    ).encode('utf-8-sig')

def add_table_download_button(
    df_provider: Callable[[], pd.DataFrame | None],
    *,
    filename: str = 'table_export.csv',
    index_label: str = 'Node',
    filter_input: ui.input | None = None,
    filter_column: str | None = None,
    tooltip: str = 'Download CSV',
) -> ui.button:
    """Rendert einen kompakten Download-Button mit einheitlich gestyltem AppStyle-Tooltip."""

    def _on_download() -> None:
        df = df_provider()
        if df is None or df.empty:
            ui.notify('No data available to export.', type='warning')
            return

        payload = build_csv_bytes(
            df,
            index_label=index_label,
            filter_query=filter_input.value if filter_input is not None else None,
            filter_column=filter_column,
        )
        ui.download(payload, filename=filename)

    btn = ui.button(icon='download', on_click=_on_download).props('flat dense round size=sm')
    with btn:
        ui.tooltip(tooltip).props('anchor="center right" self="center left"').classes(
            f'{AppStyle.ACCENT} text-white text-xs font-medium px-2.5 py-1 rounded-md shadow-sm'
        )
    return btn
