from flask import Blueprint, render_template

from python.auth import login_required
from python.miles_state import ZONE_OPTIONS, get_dashboard_data


pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
@login_required
def dashboard():
    data = get_dashboard_data()
    return render_template(
        "dashboard.html",
        pending=data["count"],
        total_today=data["total_today"],
    )


@pages_bp.route("/alerts")
@login_required
def alerts():
    return render_template("alerts.html", zone_options=ZONE_OPTIONS)


@pages_bp.route("/queue")
@login_required
def queue_page():
    return render_template("queue.html")


@pages_bp.route("/zones")
@login_required
def zones():
    return render_template("zones.html")


@pages_bp.route("/history")
@login_required
def history():
    return render_template("history.html")


@pages_bp.route("/about")
@login_required
def about():
    return render_template("about.html")

