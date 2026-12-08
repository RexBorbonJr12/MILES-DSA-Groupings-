
from datetime import datetime, date

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
)

from auth import (
    init_auth,
    login_required,
    role_required,
)

from queue_ds import LinkedListQueue


app = Flask(__name__)

# =========================================
# FLASK CONFIGURATION
# =========================================

# The secret key is configured by init_auth()
# using the MILES_SECRET_KEY environment variable.

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)


# =========================================
# MILES DATA STRUCTURES
# =========================================

alert_queue = LinkedListQueue()

alert_history = []
alert_records = []


# =========================================
# MILES CONFIGURATION
# =========================================

ZONE_OPTIONS = {
    "Zone A": "Zone A — Excavation",
    "Zone B": "Zone B — Drilling",
    "Zone C": "Zone C — Material Handling",
}


# Illustrative readings only.
# These are not real ESP32 sensor measurements.
ZONE_READINGS = {
    "Zone A": {
        "name": "Zone A",
        "activity": "Excavation",
        "aqi": 152,
        "classification": "High",
    },
    "Zone B": {
        "name": "Zone B",
        "activity": "Drilling",
        "aqi": 68,
        "classification": "Moderate",
    },
    "Zone C": {
        "name": "Zone C",
        "activity": "Material Handling",
        "aqi": 42,
        "classification": "Low",
    },
}


# =========================================
# SAMPLE ALERT RECORDS
# =========================================

def create_sample_alerts():

    now = datetime.now()

    sample_data = [
        {
            "id": "001",
            "zone": ZONE_OPTIONS["Zone A"],
            "classification": "High",
            "aqi": 152,
            "timestamp": "10:01 PM",
            "remark": (
                "Review air-quality conditions and "
                "follow site safety procedures."
            ),
        },
        {
            "id": "002",
            "zone": ZONE_OPTIONS["Zone B"],
            "classification": "Moderate",
            "aqi": 68,
            "timestamp": "10:03 PM",
            "remark": "Continue monitoring the zone.",
        },
        {
            "id": "003",
            "zone": ZONE_OPTIONS["Zone C"],
            "classification": "Low",
            "aqi": 42,
            "timestamp": "10:05 PM",
            "remark": (
                "Conditions are within the sample "
                "low classification."
            ),
        },
    ]

    records = []

    for item in sample_data:

        record = {
            **item,
            "created_at": now.isoformat(),
            "created_date": now.date().isoformat(),
        }

        records.append(record)

    return records


def restore_demo_data():

    alert_queue.clear()
    alert_history.clear()
    alert_records.clear()

    for record in create_sample_alerts():

        alert_queue.enqueue(record)
        alert_records.append(record)


# Load sample queue for the prototype.
restore_demo_data()


# =========================================
# DASHBOARD DATA
# =========================================

def get_dashboard_data():

    pending = alert_queue.to_list()

    today = date.today().isoformat()

    today_count = sum(
        1
        for record in alert_records
        if record.get("created_date") == today
    )

    latest_alert = (
        max(
            alert_records,
            key=lambda record: record.get(
                "created_at",
                "",
            ),
        )
        if alert_records
        else None
    )

    return {
        "pending": pending,
        "history": alert_history,
        "count": alert_queue.size(),
        "total_today": today_count,
        "latest": latest_alert,
        "zones": list(ZONE_READINGS.values()),
    }


# =========================================
# PAGE ROUTES
# =========================================

@app.route("/")
@login_required
def dashboard():

    data = get_dashboard_data()

    return render_template(
        "dashboard.html",
        pending=data["count"],
        total_today=data["total_today"],
    )


@app.route("/alerts")
@login_required
def alerts():

    return render_template(
        "alerts.html",
        zone_options=ZONE_OPTIONS,
    )


@app.route("/queue")
@login_required
def queue_page():

    return render_template("queue.html")


@app.route("/zones")
@login_required
def zones():

    return render_template("zones.html")


@app.route("/history")
@login_required
def history():

    return render_template("history.html")


@app.route("/about")
@login_required
def about():

    return render_template("about.html")


# =========================================
# ALERT API
# =========================================

@app.get("/api/alerts")
@login_required
def api_alerts():

    return jsonify(get_dashboard_data())


# =========================================
# ENQUEUE ALERT
# =========================================

@app.post("/api/alerts/enqueue")
@login_required
def enqueue_alert():

    data = request.get_json(silent=True) or request.form

    submitted_zone = str(
        data.get("zone", "")
    ).strip()

    classification = str(
        data.get("classification", "Moderate")
    ).strip()

    remark = str(
        data.get(
            "remark",
            "Review this alert according to site safety procedures.",
        )
    ).strip()

    # Accept Zone A, Zone B, Zone C,
    # or their complete zone labels.
    zone = ZONE_OPTIONS.get(submitted_zone)

    if zone is None:

        for label in ZONE_OPTIONS.values():

            if submitted_zone == label:
                zone = label
                break

    if zone is None:

        return jsonify({
            "ok": False,
            "message": (
                "Please choose Zone A, Zone B, or Zone C."
            ),
        }), 400

    if classification not in {
        "Low",
        "Moderate",
        "High",
    }:

        return jsonify({
            "ok": False,
            "message": "Choose a valid classification.",
        }), 400

    try:

        aqi = int(data.get("aqi", 0) or 0)

    except (TypeError, ValueError):

        return jsonify({
            "ok": False,
            "message": "AQI value must be a number.",
        }), 400

    if aqi < 0:

        return jsonify({
            "ok": False,
            "message": "AQI value cannot be negative.",
        }), 400

    now = datetime.now()

    record = {
        "id": (
            f"{now.strftime('%H%M%S')}-"
            f"{len(alert_records) + 1:03d}"
        ),
        "zone": zone,
        "classification": classification,
        "aqi": aqi,
        "timestamp": now.strftime("%I:%M %p"),
        "created_at": now.isoformat(),
        "created_date": now.date().isoformat(),
        "remark": (
            remark
            or "Review this alert according to site safety procedures."
        ),
    }

    # Add the alert to the REAR of the queue.
    alert_queue.enqueue(record)

    # Keep a record of every alert created.
    alert_records.append(record)

    return jsonify({
        "ok": True,
        "message": (
            f"Alert #{record['id']} added to the REAR of the queue."
        ),
        "alert": record,
        "count": alert_queue.size(),
        "dashboard": get_dashboard_data(),
    })


# =========================================
# DEQUEUE / PROCESS FRONT ALERT
# =========================================

@app.post("/api/alerts/dequeue")
@login_required
def dequeue_alert():

    record = alert_queue.dequeue()

    if record is None:

        return jsonify({
            "ok": False,
            "message": (
                "No pending alerts. The queue is empty."
            ),
        }), 400

    record = dict(record)

    record["processed_at"] = datetime.now().strftime(
        "%I:%M %p"
    )

    # Store processed alert in history.
    alert_history.insert(0, record)

    return jsonify({
        "ok": True,
        "message": (
            f"Alert #{record['id']} processed from the FRONT."
        ),
        "alert": record,
        "count": alert_queue.size(),
        "dashboard": get_dashboard_data(),
    })


# =========================================
# RESET DEMO
# ADMIN ONLY
# =========================================

@app.post("/api/alerts/reset-demo")
@role_required("Admin")
def reset_demo():

    restore_demo_data()

    return jsonify({
        "ok": True,
        "message": "Demo queue restored.",
        "count": alert_queue.size(),
        "dashboard": get_dashboard_data(),
    })


# =========================================
# INITIALIZE AUTHENTICATION
# =========================================

# Registers signup, login, logout, email verification,
# pending approval, and admin employee-management routes.
init_auth(app)


# =========================================
# RUN APPLICATION
# =========================================

if __name__ == "__main__":

    app.run(debug=True)
