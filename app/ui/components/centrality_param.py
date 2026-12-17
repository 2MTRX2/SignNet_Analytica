# centrality_param.py
from collections.abc import Callable
from nicegui import ui

from app.controller.AppState import AppState
from app.ui.AppStyle import AppStyle
from signnet.analysis.centrality.CentralityRegistry import CentralityRegistry

def set_centrality_param(
    state: AppState,
    measure: str,
    name: str,
    value,
    cast: Callable | None = None,
) -> None:
    if state.runtime_parameters is None:
        state.runtime_parameters = {}
    params = state.runtime_parameters.setdefault(measure, {})
    if value is None or value == '':
        params.pop(name, None)
    else:
        params[name] = cast(value) if cast else value

def render_centrality_parameter_inputs(
    params_container: ui.column,
    state: AppState,
) -> None:
    params_container.clear()
    with params_container:
        if not state.selected_measure_names:
            ui.label('Select centrality measures above to configure runtime parameters.').classes(
                f'text-xs {AppStyle.TEXT_MUTED} italic'
            )
            return

        ui.label('Centrality Measure Parameters').classes(f'{AppStyle.SECTION_LABEL} pb-1')
        has_any_params = False

        for m_name in state.selected_measure_names:
            try:
                m_cls = CentralityRegistry.get_measure_class(m_name)
                param_specs = getattr(m_cls, 'PARAMETERS', [])
            except Exception:
                continue

            if not param_specs:
                continue

            has_any_params = True
            if state.runtime_parameters is None:
                state.runtime_parameters = {}
            measure_params = state.runtime_parameters.setdefault(m_name, {})

            with ui.column().classes(f'w-full py-2 gap-1.5 {AppStyle.ROW_DIVIDED} border-t-0'):
                ui.label(m_name).classes(f'text-xs font-medium {AppStyle.TEXT_MAIN}')

                for spec in param_specs:
                    stored_val = measure_params.get(spec.name)
                    if stored_val in (None, ''):
                        current_val = spec.default
                        if current_val is not None:
                            measure_params[spec.name] = current_val
                    else:
                        current_val = stored_val

                    if spec.type == 'bool':
                        ui.checkbox(
                            spec.label,
                            value=bool(current_val),
                            on_change=lambda e, mn=m_name, pn=spec.name: set_centrality_param(
                                state, mn, pn, e.value, bool
                            ),
                        ).props('dense').classes('text-xs')

                    elif spec.type in ('int', 'float'):
                        cast = int if spec.type == 'int' else float
                        ui.number(
                            label=spec.label,
                            value=current_val,
                            min=spec.min_value,
                            max=spec.max_value,
                            step=spec.step if spec.step is not None else (1 if cast is int else 0.05),
                            on_change=lambda e, mn=m_name, pn=spec.name, c=cast: set_centrality_param(
                                state, mn, pn, e.value, c
                            ),
                        ).props('dense outlined').classes('w-full text-xs')

                    else:
                        ui.input(
                            label=spec.label,
                            value='' if current_val is None else str(current_val),
                            on_change=lambda e, mn=m_name, pn=spec.name: set_centrality_param(
                                state, mn, pn, e.value, str
                            ),
                        ).props('dense outlined').classes('w-full text-xs')

        if not has_any_params:
            ui.label('Selected measures require no additional parameters.').classes(
                f'text-xs {AppStyle.TEXT_MUTED} italic'
            )
