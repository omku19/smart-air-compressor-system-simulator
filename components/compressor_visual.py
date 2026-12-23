"""Compressor illustration with an optional local looping video asset."""

from pathlib import Path

import streamlit as st


def render_compressor_visual(status: str, health_score: float) -> None:
    video_path = Path(__file__).resolve().parent.parent / "assets" / "compressor.mp4"
    if video_path.is_file():
        st.video(video_path.read_bytes(), loop=True, muted=True)
    else:
        _render_placeholder(status, health_score)


def _render_placeholder(status: str, health_score: float) -> None:
    status_class = status.lower()
    st.markdown(
        f"""
        <div class="compressor-card">
          <div class="machine-label">
            <div>
              <span class="eyebrow">COMPRESSOR UNIT · SIMULATION</span>
              <div class="machine-name">SCREW AIR SYSTEM</div>
            </div>
            <span class="machine-state {status_class}">
              <span class="state-dot"></span>{status}
            </span>
          </div>
          <div class="machine-art">
            <svg viewBox="0 0 640 390" role="img"
                 aria-label="Illustration of an industrial rotary screw air compressor">
              <defs>
                <linearGradient id="cabinet" x1="0" x2="1" y1="0" y2="1">
                  <stop offset="0" stop-color="#21374a"/>
                  <stop offset="1" stop-color="#132333"/>
                </linearGradient>
                <linearGradient id="receiver" x1="0" x2="0" y1="0" y2="1">
                  <stop offset="0" stop-color="#31566d"/>
                  <stop offset="1" stop-color="#1b3548"/>
                </linearGradient>
                <linearGradient id="steel" x1="0" x2="1">
                  <stop offset="0" stop-color="#536c7d"/>
                  <stop offset=".48" stop-color="#a8bdc9"/>
                  <stop offset="1" stop-color="#405b6e"/>
                </linearGradient>
                <filter id="shadow" x="-20%" y="-20%" width="140%" height="150%">
                  <feGaussianBlur stdDeviation="9"/>
                </filter>
              </defs>
              <ellipse cx="324" cy="339" rx="226" ry="20" fill="#06111c"
                       opacity=".7" filter="url(#shadow)"/>
              <path d="M92 327h448l-20 29H112z" fill="#101d29"/>
              <path d="M128 321v28m352-28v28" stroke="#718493" stroke-width="9"/>
              <rect x="125" y="106" width="285" height="210" rx="11"
                    fill="url(#cabinet)" stroke="#486274" stroke-width="2"/>
              <path d="M142 122h251v15H142z" fill="#2b485d"/>
              <path d="M145 149h176v5H145zm0 12h176v5H145zm0 12h176v5H145z"
                    fill="#587184" opacity=".8"/>
              <rect x="337" y="151" width="53" height="102" rx="5"
                    fill="#132433" stroke="#415d70"/>
              <circle cx="363" cy="184" r="20" fill="#07121c"
                      stroke="#728b9b" stroke-width="3"/>
              <g class="compressor-fan" transform-origin="363px 184px">
                <path d="M363 167c10 6 8 13 0 17-8-4-10-11 0-17zm17 17c-6 10-13 8-17 0 4-8 11-10 17 0zm-17 17c-10-6-8-13 0-17 8 4 10 11 0 17zm-17-17c6-10 13-8 17 0-4 8-11 10-17 0z"
                      fill="#52b8df"/>
              </g>
              <circle cx="363" cy="184" r="4" fill="#d8e6ed"/>
              <rect x="155" y="205" width="151" height="84" rx="6"
                    fill="#152b3c" stroke="#557184"/>
              <path d="M169 219h123m-123 10h123m-123 10h123m-123 10h123m-123 10h123"
                    stroke="#375266" stroke-width="4"/>
              <circle cx="361" cy="273" r="21" fill="#132535"
                      stroke="#547185" stroke-width="2"/>
              <path d="M361 273l7-12" stroke="#58c2e8" stroke-width="3"
                    stroke-linecap="round"/>
              <circle cx="361" cy="273" r="3" fill="#d4e4ec"/>
              <rect x="186" y="96" width="94" height="10" rx="4" fill="#7fa2b8"/>
              <path d="M280 100h72v21h-13v-9h-59z" fill="#6a8698"/>
              <rect x="205" y="296" width="80" height="17" rx="3" fill="#273e50"/>
              <rect x="276" y="296" width="18" height="17" rx="3" fill="#e9a23b"/>
              <rect x="161" y="313" width="381" height="39" rx="19"
                    fill="url(#receiver)" stroke="#54758a" stroke-width="2"/>
              <ellipse cx="161" cy="332" rx="11" ry="19" fill="#29485c"
                       stroke="#54758a" stroke-width="2"/>
              <ellipse cx="542" cy="332" rx="11" ry="19" fill="#1e3a4d"
                       stroke="#54758a" stroke-width="2"/>
              <path d="M211 352v10m281-10v10" stroke="#91a8b5" stroke-width="5"/>
              <path d="M202 321v20m300-20v20" stroke="#7894a6" stroke-width="3"
                    opacity=".7"/>
              <path d="M416 149V98h49v24h-25v27" fill="none"
                    stroke="#47a8cc" stroke-width="7" stroke-linejoin="round"/>
              <circle cx="465" cy="97" r="15" fill="#142535"
                      stroke="#69c5e5" stroke-width="3"/>
              <path d="M465 97l7-6" stroke="#69c5e5" stroke-width="2"/>
              <text x="238" y="281" fill="#78a1b9" font-size="9"
                    font-family="Arial" letter-spacing="2">AIR END</text>
              <text x="311" y="337" fill="#b9d1de" font-size="9"
                    font-family="Arial" letter-spacing="2">RECEIVER</text>
            </svg>
          </div>
          <div class="machine-overlay">
            <span>LIVE SIMULATION HEALTH</span>
            <strong>{health_score:.1f}<small> / 100</small></strong>
          </div>
          <div class="machine-caption">
            <span>ROTARY SCREW COMPRESSOR</span>
            <span>LOCAL SIMULATION · NO HARDWARE CONNECTED</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
