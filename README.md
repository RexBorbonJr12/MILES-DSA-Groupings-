# MILES — Queue-Based Air Quality Alert Dashboard

A Flask demo website with a linked-list Queue (FIFO), separate routes, templates, CSS, and JavaScript. The initial alerts are sample/demo data; this version does not connect to ESP32 hardware or validate real sensor readings.

## Run on Windows / VS Code

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open the local address printed by Flask (usually `http://127.0.0.1:5000`).

## Structure

- `app.py` — Flask routes and JSON endpoints
- `queue_ds.py` — linked-list Queue with enqueue, dequeue, peek, display
- `templates/` — separate HTML pages using a shared base template
- `static/css/style.css` — shared theme and page styles
- `static/js/` — separate JavaScript files per page plus shared behavior

## Important

This is a front-end/back-end demonstration using sample alert records. AQI values and classifications are illustrative only, not validated safety thresholds. Connect a suitable sensor/data source and use appropriate standards before treating it as real monitoring.
