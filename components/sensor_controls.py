"""Interactive, synchronized sensor controls and preset scenarios."""

import streamlit as st

from config import PRESETS, SENSORS, SensorSpec


def _sync_sensor_value(source_key: str, target_key: str) -> None:
    st.session_state[target_key] = st.session_state[source_key]


def _apply_selected_preset() -> None:
    readings = PRESETS[st.session_state["preset_selection"]]
    for sensor in SENSORS:
        value = readings[sensor.key]
        st.session_state[f"{sensor.key}_slider"] = value
        st.session_state[f"{sensor.key}_number"] = value


def _reset_sensor_defaults() -> None:
    _apply_readings({sensor.key: sensor.default for sensor in SENSORS})
    st.session_state["preset_selection"] = "Normal operation"


def _apply_readings(readings: dict[str, float]) -> None:
    for sensor in SENSORS:
        value = readings[sensor.key]
        st.session_state[f"{sensor.key}_slider"] = value
        st.session_state[f"{sensor.key}_number"] = value


def render_sensor_controls(automatic: bool) -> dict[str, float]:
    st.markdown("#### Sensor controls")
    st.caption("Adjust a reading with either control; both stay synchronized.")

    for sensor in SENSORS:
        _render_sensor_input(sensor, disabled=automatic)

    left, right = st.columns(2)
    with left:
        st.selectbox(
            "Preset scenario",
            options=list(PRESETS),
            key="preset_selection",
            disabled=automatic,
            help="Load a predefined illustrative sensor condition.",
        )
    with right:
        st.button(
            "Apply preset",
            key="apply_preset",
            on_click=_apply_selected_preset,
            disabled=automatic,
            use_container_width=True,
        )
    st.button(
        "Reset readings to defaults",
        key="reset_sensor_defaults",
        on_click=_reset_sensor_defaults,
        disabled=automatic,
        use_container_width=True,
    )

    return {sensor.key: float(st.session_state[f"{sensor.key}_slider"]) for sensor in SENSORS}


def _render_sensor_input(sensor: SensorSpec, disabled: bool) -> None:
    label = f"{sensor.label} · {sensor.unit}"
    slider_key = f"{sensor.key}_slider"
    number_key = f"{sensor.key}_number"
    value_format = f"%.{sensor.decimals}f"
    slider_column, number_column = st.columns([1.8, 1], vertical_alignment="bottom")

    with slider_column:
        st.slider(
            label,
            min_value=float(sensor.minimum),
            max_value=float(sensor.maximum),
            step=float(sensor.step),
            key=slider_key,
            format=value_format,
            disabled=disabled,
            on_change=_sync_sensor_value,
            args=(slider_key, number_key),
        )
    with number_column:
        st.number_input(
            "Value",
            min_value=float(sensor.minimum),
            max_value=float(sensor.maximum),
            step=float(sensor.step),
            key=number_key,
            format=value_format,
            disabled=disabled,
            label_visibility="collapsed",
            on_change=_sync_sensor_value,
            args=(number_key, slider_key),
        )
