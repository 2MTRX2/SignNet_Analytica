# data_table.py
import pandas as pd
from nicegui import ui

from app.ui.AppStyle import AppStyle

def render_dataframe_table(
    container: ui.column,
    df: pd.DataFrame | None,
    *,
    index_label: str = 'Node',
    empty_text: str = 'No results calculated yet.',
    filter_input: ui.input | None = None,
    filter_column: str | None = None,
    decimals: int = 5,
    rows_per_page: int = 15,
    sort_by: str | None = None,
    descending: bool = True,
) -> None:
    """Rendert ein Pandas-DataFrame und filtert optional ausschliesslich nach einer Spalte."""
    container.clear()
    if df is None or df.empty:
        with container:
            with ui.column().classes('absolute inset-0 items-center justify-center'):
                ui.label(empty_text).classes(f'text-sm {AppStyle.TEXT_MUTED}')
        return

    df_display = df.copy()
    if index_label not in df_display.columns:
        df_display.insert(0, index_label, df_display.index.astype(str))

    for col in df_display.columns:
        if col != index_label and pd.api.types.is_numeric_dtype(df_display[col]):
            df_display[col] = df_display[col].round(decimals)

    columns = [
        {
            'name': str(col),
            'label': str(col),
            'field': str(col),
            'sortable': True,
            'align': 'left' if col == index_label else 'right',
        }
        for col in df_display.columns
    ]
    all_rows = df_display.to_dict(orient='records')
    target_col = filter_column or index_label
    default_sort = sort_by if sort_by in df_display.columns else str(df.columns[0])

    def _filtered_rows(query: str | None) -> list[dict]:
        needle = (query or '').strip().lower()
        if not needle:
            return all_rows
        return [row for row in all_rows if needle in str(row.get(target_col, '')).lower()]

    with container:
        tbl = ui.table(
            columns=columns,
            rows=_filtered_rows(filter_input.value if filter_input is not None else None),
            row_key=index_label,
            pagination={
                'rowsPerPage': rows_per_page,
                'sortBy': default_sort,
                'descending': descending,
            },
        ).props('flat dense sticky-header').classes('absolute inset-0 text-xs thin-scroll')

        if filter_input is not None:
            def _on_filter_change(e) -> None:
                tbl.rows = _filtered_rows(e.value)
                tbl.update()

            filter_input.on_value_change(_on_filter_change)

