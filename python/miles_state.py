from datetime import date, datetime

from python.queue_ds import LinkedListQueue


ZONE_OPTIONS = {
    "Zone A": "Zone A - Excavation",
    "Zone B": "Zone B - Drilling",
    "Zone C": "Zone C - Material Handling",
}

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

alert_queue = LinkedListQueue()
alert_history = []
alert_records = []


def create_sample_alerts():
    now = datetime.now()
    sample_data = [
        {
            "id": "001",
            "zone": ZONE_OPTIONS["Zone A"],
            "classification": "High",
            "aqi": 152,
            "timestamp": "10:01 PM",
            "remark": "Review air-quality conditions and follow site safety procedures.",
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
            "remark": "Conditions are within the sample low classification.",
        },
    ]

    return [
        {
            **item,
            "created_at": now.isoformat(),
            "created_date": now.date().isoformat(),
        }
        for item in sample_data
    ]


def restore_demo_data():
    alert_queue.clear()
    alert_history.clear()
    alert_records.clear()

    for record in create_sample_alerts():
        alert_queue.enqueue(record)
        alert_records.append(record)


def get_dashboard_data():
    today = date.today().isoformat()
    today_count = sum(
        1 for record in alert_records
        if record.get("created_date") == today
    )
    latest_alert = (
        max(alert_records, key=lambda record: record.get("created_at", ""))
        if alert_records
        else None
    )

    return {
        "pending": alert_queue.to_list(),
        "history": alert_history,
        "count": alert_queue.size(),
        "total_today": today_count,
        "latest": latest_alert,
        "zones": list(ZONE_READINGS.values()),
    }

