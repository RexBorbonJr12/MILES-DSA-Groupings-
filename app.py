
import os

from flask import Flask

from python.auth import init_auth
from python.miles_state import restore_demo_data
from python.routes.alerts import alerts_bp
from python.routes.pages import pages_bp


def create_app():
    app = Flask(__name__)

    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("MILES_COOKIE_SECURE", "false").lower() == "true",
    )

    restore_demo_data()
    init_auth(app)
    app.register_blueprint(pages_bp)
    app.register_blueprint(alerts_bp)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )
