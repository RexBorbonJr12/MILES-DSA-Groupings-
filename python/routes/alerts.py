from datetime import datetime

from flask import Blueprint, jsonify, request

from python.auth import login_required, role_required
from python.miles_state import (
    ZONE_OPTIONS,
    alert_history,
    alert_queue,
    alert_records,
    get_dashboard_data,
    restore_demo_data,
)


alerts_bp = Blueprint("alerts_api", __name__, url_prefix="/api/alerts")


@alerts_bp.get("")
@login_required
def api_alerts():
    return jsonify(get_dashboard_data())


@alerts_bp.post("/enqueue")
@login_required
def enqueue_alert():
    data = request.get_json(silent=True) or request.form
    submitted_zone = str(data.get("zone", "")).strip()
    classification = str(data.get("classification", "Moderate")).strip()
    remark = str(
        data.get("remark", "Review this alert according to site safety procedures.")
    ).strip()

    zone = ZONE_OPTIONS.get(submitted_zone)
    if zone is None:
        zone = next(
            (label for label in ZONE_OPTIONS.values() if submitted_zone == label),
            None,
        )

    if zone is None:
        return jsonify({
            "ok": False,
            "message": "Please choose Zone A, Zone B, or Zone C.",
        }), 400

    if classification not in {"Low", "Moderate", "High"}:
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
        "id": f"{now.strftime('%H%M%S')}-{len(alert_records) + 1:03d}",
        "zone": zone,
        "classification": classification,
        "aqi": aqi,
        "timestamp": now.strftime("%I:%M %p"),
        "created_at": now.isoformat(),
        "created_date": now.date().isoformat(),
        "remark": remark or "Review this alert according to site safety procedures.",
    }

    alert_queue.enqueue(record)
    alert_records.append(record)

    return jsonify({
        "ok": True,
        "message": f"Alert #{record['id']} added to the REAR of the queue.",
        "alert": record,
        "count": alert_queue.size(),
        "dashboard": get_dashboard_data(),
    })


@alerts_bp.post("/dequeue")
@login_required
def dequeue_alert():
    record = alert_queue.dequeue()
    if record is None:
        return jsonify({
            "ok": False,
            "message": "No pending alerts. The queue is empty.",
        }), 400

    record = dict(record)
    record["processed_at"] = datetime.now().strftime("%I:%M %p")
    alert_history.insert(0, record)

    return jsonify({
        "ok": True,
        "message": f"Alert #{record['id']} processed from the FRONT.",
        "alert": record,
        "count": alert_queue.size(),
        "dashboard": get_dashboard_data(),
    })


@alerts_bp.post("/reset-demo")
@role_required("Admin")
def reset_demo():
    restore_demo_data()
    return jsonify({
        "ok": True,
        "message": "Demo queue restored.",
        "count": alert_queue.size(),
        "dashboard": get_dashboard_data(),
    })

