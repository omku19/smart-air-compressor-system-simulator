"""Interactive Plotly charts backed only by the active session's history."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from config import SENSORS


CHART_LAYOUT = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"family": "Inter, sans-serif", "color": "#aabccb", "size": 11},
    "margin": {"l": 54, "r": 18, "t": 22, "b": 42},
    "hovermode": "x unified",
    "legend": {"orientation": "h", "y": 1.12, "x": 0},
    "xaxis": {
        "gridcolor": "#263746",
        "linecolor": "#33495b",
        "tickfont": {"color": "#91a5b6"},
    },
    "yaxis": {
        "gridcolor": "#263746",
        "linecolor": "#33495b",
        "tickfont": {"color": "#91a5b6"},
    },
}

SENSOR_COLORS = {
    "temperature": "#f2ae4b",
    "vibration": "#bf8af5",
    "pressure": "#43b5df",
    "current": "#ff7d73",
    "rpm": "#61d2a2",
}


def render_charts(history: list[dict[str, object]]) -> None:
    st.markdown("### Simulation history")
    if not history:
        st.info("Adjust a sensor or start the simulation to build a live history.")
        return

    frame = pd.DataFrame(history)
    trend_tab, health_tab, sensor_tab = st.tabs(
        ["Sensor trends", "Health history", "Sensor performance"]
    )
    with trend_tab:
        _render_sensor_trends(frame)
    with health_tab:
        _render_health_history(frame)
    with sensor_tab:
        _render_sensor_performance(history[-1])


def _render_sensor_trends(frame: pd.DataFrame) -> None:
    fig = make_subplots(
        rows=len(SENSORS),
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.055,
        subplot_titles=[
            f"{sensor.label} ({sensor.unit})" for sensor in SENSORS
        ],
    )
    for row, sensor in enumerate(SENSORS, start=1):
        fig.add_trace(
            go.Scatter(
                x=frame["timestamp"],
                y=frame[sensor.key],
                mode="lines+markers",
                name=sensor.label,
                line={"color": SENSOR_COLORS[sensor.key], "width": 2},
                marker={"size": 5},
                hovertemplate=(
                    f"{sensor.label}: %{{y:.{sensor.decimals}f}} {sensor.unit}"
                    "<extra></extra>"
                ),
                showlegend=False,
            ),
            row=row,
            col=1,
        )
        fig.update_yaxes(
            range=[sensor.minimum, sensor.maximum],
            title_text=sensor.unit,
            row=row,
            col=1,
        )
    fig.update_layout(
        **{
            **CHART_LAYOUT,
            "height": 540,
            "margin": {"l": 68, "r": 18, "t": 34, "b": 42},
            "showlegend": False,
        }
    )
    fig.update_xaxes(
        gridcolor="#263746",
        linecolor="#33495b",
        tickfont={"color": "#91a5b6"},
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def _render_health_history(frame: pd.DataFrame) -> None:
    fig = go.Figure()
    fig.add_hrect(y0=80, y1=100, fillcolor="#35c78a", opacity=0.07, line_width=0)
    fig.add_hrect(y0=50, y1=80, fillcolor="#f2ae4b", opacity=0.07, line_width=0)
    fig.add_hrect(y0=0, y1=50, fillcolor="#f06464", opacity=0.07, line_width=0)
    fig.add_hline(y=80, line_dash="dot", line_color="#35c78a", opacity=0.55)
    fig.add_hline(y=50, line_dash="dot", line_color="#f06464", opacity=0.55)
    condition_colors = {
        "GOOD": "#35c78a",
        "NEEDS ATTENTION": "#f2ae4b",
        "BAD": "#f06464",
    }
    fig.add_trace(
        go.Scatter(
            x=frame["timestamp"],
            y=frame["health_score"],
            mode="lines+markers",
            name="Health score",
            line={"color": "#53b9e2", "width": 3},
            marker={
                "size": 8,
                "color": [condition_colors[value] for value in frame["condition"]],
                "line": {"color": "#0d1822", "width": 1},
            },
            customdata=frame[["condition"]],
            hovertemplate="Health: %{y:.1f} · %{customdata[0]}<extra></extra>",
        )
    )
    fig.update_layout(
        **{
            **CHART_LAYOUT,
            "height": 330,
            "yaxis": {"range": [0, 100], "title": "Health"},
        }
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def _render_sensor_performance(latest: dict[str, object]) -> None:
    scores = latest["sensor_scores"]
    labels = [sensor.label for sensor in SENSORS]
    values = [float(scores[sensor.key]) for sensor in SENSORS]
    colors = [
        "#35c78a" if score >= 80 else "#f2ae4b" if score >= 50 else "#f06464"
        for score in values
    ]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker_color=colors,
            text=[f"{value:.0f}" for value in values],
            textposition="outside",
            hovertemplate="%{x}: %{y:.1f} / 100<extra></extra>",
        )
    )
    fig.update_layout(
        **{
            **CHART_LAYOUT,
            "height": 330,
            "yaxis": {"range": [0, 115], "title": "Sensor health"},
            "showlegend": False,
        }
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
