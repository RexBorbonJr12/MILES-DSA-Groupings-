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

- `app.py` — Flask application factory and startup
- `python/` — Python application modules
- `python/auth.py` — authentication and user management
- `python/miles_state.py` — queue and demo alert state
- `python/queue_ds.py` — linked-list Queue with enqueue, dequeue, peek, display
- `python/routes/pages.py` — page routes blueprint
- `python/routes/alerts.py` — alert API routes blueprint
- `other/` — documentation and environment examples
- `templates/` — separate HTML pages using a shared base template
- `static/css/style.css` — shared theme and page styles
- `static/js/` — separate JavaScript files per page plus shared behavior

## Deploy to GitHub and Render

1. Copy `other/.env.example` to `.env` and fill in real credentials locally.
2. Never commit `.env`, `.venv/`, `instance/`, or secret keys.
3. Push this project to GitHub.
4. Create a Render Web Service from the repository.
5. Set `MILES_SECRET_KEY`, SMTP variables, and admin variables in Render's Environment settings.
6. Render will use `render.yaml`, `Procfile`, or the `gunicorn app:app` start command.

Email verification and SQLite authentication require persistent secrets and storage. SQLite data may reset on ephemeral hosting; use a persistent disk or a managed database for production.

## Important

This is a front-end/back-end demonstration using sample alert records. AQI values and classifications are illustrative only, not validated safety thresholds. Connect a suitable sensor/data source and use appropriate standards before treating it as real monitoring.
