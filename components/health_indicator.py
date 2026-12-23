"""Health score gauge, condition badge, alerts and sensor-level status."""

import plotly.graph_objects as go
import streamlit as st

from alert_engine import Alert, machine_status, system_summary
from config import SENSORS
from health_calculator import HealthResult


def render_health_indicator(
    result: HealthResult,
    alerts: list[Alert],
) -> str:
    status = machine_status(result.score, alerts)
    status_class = status.lower()
    condition_class = result.condition.lower().replace(" ", "-")
    gauge_color = "#35c78a" if result.score >= 80 else (
        "#f2ae4b" if result.score >= 50 else "#f06464"
    )

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=result.score,
            number={
                "suffix": " / 100",
                "font": {"size": 37, "color": "#edf5fb"},
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickwidth": 1,
                    "tickcolor": "#51677a",
                    "tickfont": {"color": "#92a7b8", "size": 10},
                },
                "bar": {"color": gauge_color, "thickness": 0.24},
                "bgcolor": "#111e2a",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 50], "color": "#3b252b"},
                    {"range": [50, 80], "color": "#3b3426"},
                    {"range": [80, 100], "color": "#17372f"},
                ],
                "threshold": {
                    "line": {"color": gauge_color, "width": 3},
                    "thickness": 0.78,
                    "value": result.score,
                },
            },
            title={"text": "HEALTH SCORE", "font": {"size": 12, "color": "#9eb2c2"}},
        )
    )
    fig.update_layout(
        height=225,
        margin={"l": 10, "r": 10, "t": 28, "b": 10},
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif"},
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    st.markdown(
        f"""
        <div class="condition-panel">
          <div><span class="eyebrow">MACHINE CONDITION</span>
            <strong class="condition-value {condition_class}">{result.condition}</strong>
          </div>
          <span class="machine-state {status_class}">
            <span class="state-dot"></span>{status}
          </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("##### Priority alert")
    if alerts:
        priority = alerts[0]
        message = f"**{priority.severity.upper()} · {priority.message}**"
        if priority.severity == "critical":
            st.error(message, icon="🚨")
        else:
            st.warning(message, icon="⚠️")
        for alert in alerts[1:]:
            st.warning(f"**{alert.severity.upper()} · {alert.message}**", icon="⚠️")
    else:
        st.success(system_summary(alerts), icon="✓")

    st.markdown("##### Sensor health")
    for sensor in SENSORS:
        score = result.sensor_scores[sensor.key]
        severity = next(
            (alert.severity for alert in alerts if alert.sensor == sensor.key),
            "normal",
        )
        label = "OK" if severity == "normal" else severity.upper()
        st.markdown(
            f"""
            <div class="sensor-health-row">
              <span><i class="health-dot {severity}"></i>{sensor.label}</span>
              <span class="sensor-health-score">{score:.0f}<small> / 100</small>
                <em class="{severity}">{label}</em>
              </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return status
