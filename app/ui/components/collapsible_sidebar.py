# collapsible_sidebar.py
from collections.abc import Sequence
from nicegui import ui

def bind_collapsible_column(
    *,
    col: ui.column,
    header: ui.row,
    toggle_btn: ui.button,
    content_elements: Sequence[ui.element],
    open_classes: str,
    closed_classes: str,
    side: str = 'left',  # 'left' | 'right'
    state_dict: dict[str, bool] | None = None,
    state_key: str = 'collapsed',
) -> None:
    """Verbindet eine Seitenleiste mit ihrem Toggle-Button und löst nach der Transition ein Resize aus."""
    store = state_dict if state_dict is not None else {state_key: False}
    open_icon = 'chevron_left' if side == 'left' else 'chevron_right'
    closed_icon = 'chevron_right' if side == 'left' else 'chevron_left'

    def apply() -> None:
        collapsed = store.get(state_key, False)
        if collapsed:
            col.classes(remove=open_classes, add=closed_classes)
            header.classes(remove='justify-between px-3 pt-3', add='justify-center')
            toggle_btn.props(f'icon={closed_icon}')
        else:
            col.classes(remove=closed_classes, add=open_classes)
            header.classes(remove='justify-center', add='justify-between px-3 pt-3')
            toggle_btn.props(f'icon={open_icon}')

        for el in content_elements:
            el.set_visibility(not collapsed)

    def toggle() -> None:
        store[state_key] = not store.get(state_key, False)
        apply()
        ui.run_javascript('setTimeout(() => window.dispatchEvent(new Event("resize")), 350)')

    apply()
    toggle_btn.on_click(toggle)
