# Smart Air Compressor Predictive Maintenance System

A simulation-only Streamlit dashboard for exploring how compressor operating
readings affect condition, rule-based health scores, maintenance alerts, and
recent trends. No hardware, external APIs, database, or machine-learning model
is used.

## Run locally

Requires Python 3.10 or newer.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. The five sensor controls can be changed
independently, or loaded from the preset scenarios. Automatic mode generates
bounded random-walk readings that revert gently toward nominal values. Start,
pause, reset, and speed controls affect the in-session simulation.

## Health scoring and assumptions

`health_calculator.py` evaluates each reading against the configurable bands in
`config.py`. A sensor receives no penalty inside its normal range; the penalty
increases through warning and critical bands. The overall score is
`100 - sum(sensor penalty × sensor weight)` (clamped to 0–100), using temperature
25%, vibration 25%, pressure 20%, current 15%, and RPM 15%. Conditions are GOOD
(80–100), NEEDS ATTENTION (50–79), and BAD (0–49).

All initial thresholds are illustrative, not manufacturer specifications or
validated fault limits. Calibrate them against the exact compressor model,
operating manual, site conditions, and verified measurements before any
real-world use. Simulated values are not actual hardware measurements.

## Project structure

- `app.py` — Streamlit page, session state, and dashboard layout
- `config.py` — Sensor ranges, weights, defaults, and presets
- `health_calculator.py` — Deterministic weighted scoring
- `alert_engine.py` — Rule-based alert messages and operating status
- `sensor_simulator.py` — Bounded automatic-mode variation
- `components/` — Sensor controls, compressor illustration, health panel, charts
- `assets/compressor.mp4` — Optional local looping animation; the dashboard
  renders a self-contained SVG illustration when this file is absent

## Tests

Run the focused rule and simulation tests with:

```powershell
python -m unittest discover -s tests -v
```
