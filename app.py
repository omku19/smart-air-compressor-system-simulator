"""Smart Air Compressor predictive-maintenance simulation dashboard."""

from datetime import datetime

import streamlit as st

from alert_engine import generate_alerts, machine_status

from components.charts import render_charts
from components.compressor_visual import render_compressor_visual
from components.health_indicator import render_health_indicator
from components.sensor_controls import render_sensor_controls
from config import (
    MAX_HISTORY_POINTS,
    SENSORS,
)
from health_calculator import HealthResult, calculate_health
from sensor_simulator import next_readings


st.set_page_config(
    page_title="Smart Compressor | Predictive Maintenance",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
          color-scheme: dark;
          --bg: #0a1119;
          --panel: #111d28;
          --panel-2: #172838;
          --border: #354b5e;
          --text: #f4f7fb;
          --muted: #bdcbd7;
          --blue: #65c9f2;
          --green: #4cdda0;
          --amber: #ffd078;
          --red: #ff8585;
        }

        html, body, [class*="css"] {
          font-family: "Segoe UI", Arial, sans-serif;
        }
        .stApp {
          background: radial-gradient(ellipse at 42% -20%, #1b3549 0, #0a1119 56%);
          color: var(--text);
        }
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stAppViewContainer"] .main .block-container {
          max-width: 1680px;
          padding: 1.5rem 2rem 3rem;
        }

        /* General text: stronger contrast across Streamlit markdown and captions. */
        .stApp, .stApp p, .stApp li, .stApp label,
        .stApp [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li,
        .stApp [data-testid="stMarkdownContainer"] strong,
        .stApp [data-testid="stMarkdownContainer"] em,
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] p {
          color: var(--text);
        }
        h1, h2, h3, h4, h5, h6 {
          color: #ffffff !important;
          font-weight: 700;
        }
        .stApp small, .stApp [data-testid="stHelp"] {
          color: #c1cfda !important;
        }
        .stApp [data-testid="stCaptionContainer"] {
          color: #bdcbd7 !important;
        }

        /* Cards and metrics */
        [data-testid="stMetric"] {
          background: linear-gradient(145deg, #172b3b, #111f2b);
          border: 1px solid var(--border);
          border-radius: 12px;
          padding: 14px 16px;
        }
        [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
          color: #c7d5e0 !important;
          font-size: .82rem;
        }
        [data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
          color: #ffffff !important;
          font-weight: 700;
        }
        [data-testid="stMetricDelta"] { color: #dce8f0 !important; }
        [data-testid="stVerticalBlockBorderWrapper"] {
          background: rgba(17, 29, 40, .92);
          border-color: var(--border) !important;
          border-radius: 14px;
        }

        /* Inputs: labels, entered values, placeholders, slider values and radio options. */
        [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
        [data-testid="stSlider"] label, [data-testid="stNumberInput"] label,
        [data-testid="stSelectbox"] label, [data-testid="stRadio"] label,
        [data-testid="stSelectSlider"] label {
          color: #edf4fa !important;
          opacity: 1 !important;
        }
        [data-testid="stSlider"] [data-testid="stThumbValue"] {
          color: #ffffff !important;
        }
        .stTextInput input, .stNumberInput input, [data-baseweb="select"] *,
        [data-baseweb="input"] input, textarea {
          color: #ffffff !important;
          -webkit-text-fill-color: #ffffff !important;
        }
        input::placeholder, textarea::placeholder {
          color: #b8c7d3 !important;
          opacity: 1 !important;
        }
        [data-baseweb="select"] > div, [data-baseweb="input"] > div {
          background-color: #172838 !important;
          border-color: #526b7e !important;
        }
        [data-testid="stRadio"] [role="radio"] + div,
        [data-testid="stCheckbox"] label {
          color: #edf4fa !important;
        }

        /* Buttons, tabs and alerts */
        [data-testid="stButton"] button {
          color: #f7fbff !important;
          border: 1px solid #496276;
          border-radius: 8px;
          font-weight: 650;
          background: #1a3041;
          transition: border-color .2s, background .2s;
        }
        [data-testid="stButton"] button:hover {
          border-color: var(--blue);
          background: #24445a;
          color: #ffffff !important;
        }
        [data-testid="stTabs"] button,
        [data-testid="stTabs"] button p {
          color: #d5e1ea !important;
        }
        [data-testid="stTabs"] button[aria-selected="true"] {
          color: #ffffff !important;
        }
        /* Priority alerts: use a dark surface with high-contrast text.
           Streamlit's default pale severity backgrounds made white text unreadable. */
        [data-testid="stAlert"] {
          background: #172838 !important;
          background-color: #172838 !important;
          border: 1px solid #496276 !important;
          border-left: 4px solid #ff8585 !important;
          border-radius: 10px !important;
          color: #f7fbff !important;
          opacity: 1 !important;
        }
        [data-testid="stAlert"] > div,
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] strong,
        [data-testid="stAlert"] label {
          color: #f7fbff !important;
          -webkit-text-fill-color: #f7fbff !important;
          opacity: 1 !important;
          font-weight: 500;
        }
        [data-testid="stAlert"] svg {
          color: #ffcf78 !important;
        }
        [data-testid="stAlert"] a {
          color: #83d8ff !important;
          text-decoration: underline;
        }

        /* Dashboard header and custom component text */
        .hero { display:flex; justify-content:space-between; align-items:flex-end; gap:20px; margin-bottom:18px; }
        .hero h1 { margin:0 0 5px; font-size:clamp(1.7rem, 3vw, 2.45rem); }
        .hero p { margin:0; color:#c3d0db !important; font-size:.98rem; }
        .eyebrow { color:#b6c9d8 !important; font:600 .7rem 'DM Mono', monospace; letter-spacing:.13em; }
        .simulation-tag { white-space:nowrap; color:#d3dfe8 !important; border:1px solid #496074; border-radius:6px; padding:7px 10px; font:.7rem 'DM Mono', monospace; }
        .section-heading { color:#ffffff !important; font-size:1.08rem; font-weight:700; margin-bottom:5px; }
        .telemetry-strip { display:grid; grid-template-columns:repeat(5,1fr); gap:10px; margin:18px 0 20px; }
        .telemetry-item { border:1px solid var(--border); border-radius:10px; background:#132432; padding:11px 14px; }
        .telemetry-label { color:#c2d1dc !important; font-size:.76rem; }
        .telemetry-value { font:600 1.12rem 'DM Mono',monospace; color:#ffffff !important; margin-top:3px; }
        .telemetry-value small { color:#c2d1dc !important; font-size:.76rem; }
        .compressor-card { min-height:365px; position:relative; overflow:hidden; padding:15px 16px 12px; border:1px solid #40596d; border-radius:13px; background:radial-gradient(ellipse at 54% 54%, #1b3447 0, #0c1721 68%); }
        .machine-label { display:flex; justify-content:space-between; align-items:center; position:relative; z-index:2; }
        .machine-name { color:#ffffff !important; font-size:.96rem; font-weight:700; letter-spacing:.04em; margin-top:4px; }
        .machine-state { display:inline-flex; align-items:center; gap:7px; width:max-content; border:1px solid #496174; border-radius:20px; padding:5px 9px; font:600 .68rem 'DM Mono',monospace; letter-spacing:.04em; color:#edf4fa !important; }
        .machine-state.running { border-color:#36845f; color:#75e8b2 !important; }
        .machine-state.warning { border-color:#947039; color:#ffcf78 !important; }
        .machine-state.critical { border-color:#984c53; color:#ff9b9b !important; }
        .state-dot { width:7px; height:7px; border-radius:50%; background:currentColor; box-shadow:0 0 10px currentColor; }
        .running .state-dot { animation:pulse 1.6s infinite; }
        .compressor-card .machine-art { position:absolute; inset:50px 2px 38px; display:flex; align-items:center; justify-content:center; }
        .machine-art svg { width:100%; max-height:310px; }
        .compressor-fan { animation:spin 4s linear infinite; }
        .machine-overlay { position:absolute; right:22px; bottom:54px; z-index:2; display:flex; flex-direction:column; gap:3px; border:1px solid #40596d; border-radius:8px; padding:8px 11px; background:#0b1721f2; }
        .machine-overlay span { color:#bfd0dc !important; font:.62rem 'DM Mono',monospace; letter-spacing:.08em; }
        .machine-overlay strong { color:#ffffff !important; font:600 1.18rem 'DM Mono',monospace; }
        .machine-overlay small { color:#c2d1dc !important; font-size:.74rem; }
        .machine-caption { position:absolute; left:16px; right:16px; bottom:12px; display:flex; justify-content:space-between; gap:8px; color:#b1c1ce !important; font:.61rem 'DM Mono',monospace; letter-spacing:.07em; }
        .condition-panel { display:flex; align-items:center; justify-content:space-between; gap:10px; border:1px solid var(--border); background:#132432; border-radius:10px; padding:11px 12px; margin:0 0 12px; }
        .condition-panel > div { display:flex; flex-direction:column; gap:3px; }
        .condition-value { color:#ffffff !important; font-size:.96rem; font-weight:650; }
        .condition-value.good { color:var(--green) !important; }
        .condition-value.needs-attention { color:var(--amber) !important; }
        .condition-value.bad { color:var(--red) !important; }
        .sensor-health-row { display:flex; justify-content:space-between; align-items:center; padding:8px 2px; border-bottom:1px solid #344757; color:#e0eaf1 !important; font-size:.86rem; }
        .sensor-health-row:last-child { border-bottom:0; }
        .health-dot { display:inline-block; width:7px; height:7px; border-radius:50%; background:#4cdda0; margin-right:9px; }
        .health-dot.warning { background:#ffd078; }
        .health-dot.critical { background:#ff8585; }
        .sensor-health-score { font:600 .8rem 'DM Mono',monospace; color:#ffffff !important; }
        .sensor-health-score small { color:#bdcbd7 !important; font-size:.66rem; }
        .sensor-health-score em { font-style:normal; font-size:.62rem; margin-left:7px; }
        .sensor-health-score em.normal { color:#65e3a9 !important; }
        .sensor-health-score em.warning { color:#ffd078 !important; }
        .sensor-health-score em.critical { color:#ff9292 !important; }
        [data-testid="stTabs"] { margin-top:2px; }

        @keyframes spin { to { transform:rotate(360deg); } }
        @keyframes pulse { 50% { opacity:.4; box-shadow:0 0 3px currentColor; } }
        @media(max-width:850px) {
          [data-testid="stAppViewContainer"] .main .block-container { padding:1rem 1rem 2rem; }
          .hero { align-items:flex-start; flex-direction:column; gap:10px; }
          .telemetry-strip { grid-template-columns:repeat(2,1fr); }
          .telemetry-item:last-child { grid-column:span 2; }
          .machine-caption { font-size:.55rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _initialize_state() -> None:
    for sensor in SENSORS:
        st.session_state.setdefault(f"{sensor.key}_slider", sensor.default)
        st.session_state.setdefault(f"{sensor.key}_number", sensor.default)
    st.session_state.setdefault("control_mode", "Manual")
    st.session_state.setdefault("simulation_speed", 1.0)
    st.session_state.setdefault("simulation_running", False)
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("preset_selection", "Normal operation")


def _reset_simulation() -> None:
    for sensor in SENSORS:
        st.session_state[f"{sensor.key}_slider"] = sensor.default
        st.session_state[f"{sensor.key}_number"] = sensor.default
    st.session_state["simulation_running"] = False
    st.session_state["control_mode"] = "Manual"
    st.session_state["simulation_speed"] = 1.0
    st.session_state["history"] = []
    st.session_state["preset_selection"] = "Normal operation"


def _render_header() -> None:
    st.markdown(
        """
        <div class="hero">
          <div>
            <span class="eyebrow">CONDITION MONITORING · ENGINEERING SIMULATOR</span>
            <h1>Smart Air Compressor</h1>
            <p>Explore how operating conditions influence equipment health and maintenance needs.</p>
          </div>
          <span class="simulation-tag">SIMULATION ONLY&nbsp; / &nbsp;NO HARDWARE CONNECTED</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_simulation_controls() -> tuple[str, float, bool]:
    st.markdown("#### Simulation controls")
    with st.container(border=True):
        mode_column, speed_column, start_column, pause_column, reset_column = st.columns(
            [1.35, 1.2, 0.85, 0.85, 0.9],
            vertical_alignment="bottom",
        )
        with mode_column:
            mode = st.radio(
                "Control mode",
                ["Manual", "Automatic"],
                horizontal=True,
                key="control_mode",
            )
        with speed_column:
            speed = st.select_slider(
                "Simulation speed",
                options=[0.5, 1.0, 2.0, 4.0],
                format_func=lambda value: f"{value:g}×",
                key="simulation_speed",
            )
        with start_column:
            start = st.button(
                "▶  Start",
                key="start_simulation",
                disabled=st.session_state["simulation_running"],
                use_container_width=True,
                type="primary",
            )
        with pause_column:
            pause = st.button(
                "Ⅱ  Pause",
                key="pause_simulation",
                disabled=not st.session_state["simulation_running"],
                use_container_width=True,
            )
        with reset_column:
            st.button(
                "↺  Reset",
                key="reset_simulation",
                on_click=_reset_simulation,
                use_container_width=True,
            )

        if start:
            st.session_state["simulation_running"] = True
        if pause:
            st.session_state["simulation_running"] = False
        if st.session_state["simulation_running"]:
            mode_text = "Auto variation active" if mode == "Automatic" else "Manual control active"
            st.caption(f"●  Simulation running · {mode_text}")
        else:
            st.caption("○  Simulation paused · adjust readings manually or start automatic variation")

    return mode, speed, bool(st.session_state["simulation_running"])


def _readings_from_state() -> dict[str, float]:
    return {
        sensor.key: float(st.session_state[f"{sensor.key}_slider"])
        for sensor in SENSORS
    }


def _record_snapshot(
    readings: dict[str, float],
    result: HealthResult,
) -> None:
    signature = tuple(round(readings[sensor.key], 5) for sensor in SENSORS)
    history = st.session_state["history"]
    if history and history[-1]["signature"] == signature:
        return

    history.append(
        {
            "timestamp": datetime.now(),
            "health_score": result.score,
            "condition": result.condition,
            "sensor_scores": result.sensor_scores,
            "signature": signature,
            **readings,
        }
    )
    st.session_state["history"] = history[-MAX_HISTORY_POINTS:]


def _render_live_monitoring(mode: str, running: bool) -> None:
    if running and mode == "Automatic":
        current = _readings_from_state()
        updated = next_readings(current)
        for sensor in SENSORS:
            value = updated[sensor.key]
            st.session_state[f"{sensor.key}_slider"] = value
            st.session_state[f"{sensor.key}_number"] = value

    readings = _readings_from_state()
    result = calculate_health(readings)
    alerts = generate_alerts(readings)
    status = machine_status(result.score, alerts)

    telemetry = st.columns(5)
    for column, sensor in zip(telemetry, SENSORS):
        with column:
            value = readings[sensor.key]
            formatted = f"{value:.{sensor.decimals}f}"
            st.metric(sensor.label, f"{formatted} {sensor.unit}")

    control_column, visual_column, health_column = st.columns(
        [1.13, 1.18, 1.08],
        gap="medium",
    )
    with control_column:
        with st.container(border=True):
            st.markdown('<div class="section-heading">Sensor control panel</div>', unsafe_allow_html=True)
            render_sensor_controls(automatic=(mode == "Automatic"))
    with visual_column:
        with st.container(border=True):
            st.markdown('<div class="section-heading">Compressor visualization</div>', unsafe_allow_html=True)
            render_compressor_visual(status, result.score)
            st.caption("Illustrative equipment visualization · Sensor values are simulated.")
    with health_column:
        with st.container(border=True):
            st.markdown('<div class="section-heading">Machine health</div>', unsafe_allow_html=True)
            render_health_indicator(result, alerts)

    _record_snapshot(readings, result)
    render_charts(st.session_state["history"])


def main() -> None:
    _initialize_state()
    _inject_styles()
    _render_header()
    mode, speed, running = _render_simulation_controls()
    interval = 1.0 / speed

    @st.fragment(run_every=interval if running and mode == "Automatic" else None)
    def monitoring_fragment() -> None:
        _render_live_monitoring(mode, running)

    monitoring_fragment()


main()
