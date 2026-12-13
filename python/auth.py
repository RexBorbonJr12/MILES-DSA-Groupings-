import os
import sqlite3
import secrets
import hashlib
import smtplib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv

from flask import (
    Blueprint,
    current_app,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    abort,
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)


# =========================================
# LOAD .ENV AUTOMATICALLY
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)

auth_bp = Blueprint("auth", __name__)


# =========================================
# EMAIL CONFIGURATION CHECK
# =========================================

def check_email_config():
    print("\n========== MILES EMAIL CONFIG ==========")
    print("ENV FILE FOUND:", ENV_FILE.exists())
    print("SMTP HOST:", os.getenv("MILES_SMTP_HOST"))
    print("SMTP PORT:", os.getenv("MILES_SMTP_PORT"))
    print("SMTP USER SET:", bool(os.getenv("MILES_SMTP_USER")))
    print("SMTP PASSWORD SET:", bool(os.getenv("MILES_SMTP_PASSWORD")))
    print("EMAIL SENDER SET:", bool(os.getenv("MILES_EMAIL_SENDER")))
    print("======================================\n")


check_email_config()


# =========================================
# AUTOMATIC SECRET KEY
# =========================================

def get_secret_key(app):
    """
    Uses MILES_SECRET_KEY from .env if provided.
    Otherwise, creates and saves a persistent secret key
    inside the Flask instance folder.
    """

    secret_key = os.environ.get("MILES_SECRET_KEY", "").strip()

    if secret_key:
        return secret_key

    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    key_file = Path(app.instance_path) / "miles_secret_key.txt"

    if key_file.exists():
        saved_key = key_file.read_text(
            encoding="utf-8"
        ).strip()

        if saved_key:
            return saved_key

    secret_key = secrets.token_hex(32)

    key_file.write_text(
        secret_key,
        encoding="utf-8"
    )

    return secret_key


# =========================================
# DATABASE
# =========================================

def get_db():
    db_path = current_app.config["MILES_AUTH_DB"]

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    return connection


# =========================================
# INITIALIZE AUTHENTICATION
# =========================================

def init_auth(app):

    # Automatically load or create secret key
    app.secret_key = get_secret_key(app)

    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    # Create instance folder
    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    # Database path
    app.config["MILES_AUTH_DB"] = str(
        Path(app.instance_path) / "miles_users.db"
    )

    # Create employee table
    with sqlite3.connect(app.config["MILES_AUTH_DB"]) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_no TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                department TEXT NOT NULL,
                position TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'Employee',
                email_verified INTEGER NOT NULL DEFAULT 0,
                approved INTEGER NOT NULL DEFAULT 0,
                verification_hash TEXT,
                verification_expires TEXT,
                created_at TEXT NOT NULL
            )
        """)

    # =====================================
    # CREATE FIRST ADMIN
    # =====================================

    admin_no = os.environ.get("MILES_ADMIN_EMPLOYEE_NO", "").strip()
    admin_name = os.environ.get("MILES_ADMIN_NAME", "").strip()
    admin_email = os.environ.get("MILES_ADMIN_EMAIL", "").strip().lower()
    admin_password = os.environ.get("MILES_ADMIN_PASSWORD", "")

    if all([
        admin_no,
        admin_name,
        admin_email,
        admin_password
    ]):

        with sqlite3.connect(app.config["MILES_AUTH_DB"]) as db:

            existing = db.execute("""
                SELECT id, role
                FROM employees
                WHERE employee_no = ?
                   OR email = ?
                LIMIT 1
            """, (admin_no, admin_email)).fetchone()

            if existing is None:
                # No matching account exists yet: create the first Admin.
                db.execute("""
                    INSERT INTO employees (
                        employee_no,
                        full_name,
                        email,
                        password_hash,
                        department,
                        position,
                        role,
                        email_verified,
                        approved,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 'Admin', 1, 1, ?)
                """, (
                    admin_no,
                    admin_name,
                    admin_email,
                    generate_password_hash(admin_password),
                    "Site Safety",
                    "System Administrator",
                    datetime.now(timezone.utc).isoformat()
                ))

            elif existing[1] == "Admin":
                # Refresh the existing Admin credentials from .env.
                # existing[0] is the SQLite row ID (the connection uses tuples).
                db.execute("""
                    UPDATE employees
                    SET employee_no = ?,
                        full_name = ?,
                        email = ?,
                        password_hash = ?,
                        department = ?,
                        position = ?,
                        email_verified = 1,
                        approved = 1
                    WHERE id = ?
                """, (
                    admin_no,
                    admin_name,
                    admin_email,
                    generate_password_hash(admin_password),
                    "Site Safety",
                    "System Administrator",
                    existing[0]
                ))

            else:
                # Do not silently convert an Employee account into an Admin
                # if its employee number or email conflicts with the Admin settings.
                app.logger.error(
                    "MILES Admin setup skipped: the configured Admin employee "
                    "number or email already belongs to a non-Admin account."
                )

    # Register authentication routes
    app.register_blueprint(auth_bp)


# =========================================
# SEND VERIFICATION EMAIL
# =========================================

def send_verification_email(email, token):

    smtp_host = os.environ.get("MILES_SMTP_HOST", "").strip()
    smtp_port = int(os.environ.get("MILES_SMTP_PORT", "587"))

    smtp_user = os.environ.get("MILES_SMTP_USER", "").strip()
    smtp_password = os.environ.get("MILES_SMTP_PASSWORD", "").strip()

    sender = os.environ.get(
        "MILES_EMAIL_SENDER",
        smtp_user
    ).strip()

    if not all([
        smtp_host,
        smtp_user,
        smtp_password,
        sender
    ]):
        raise RuntimeError(
            "Email settings are missing. Check your .env file."
        )

    verify_url = url_for(
        "auth.verify_email",
        token=token,
        _external=True
    )

    message = EmailMessage()

    message["Subject"] = "Verify your MILES employee account"
    message["From"] = sender
    message["To"] = email

    message.set_content(
        "Welcome to MILES!\n\n"
        "Please verify your email using this link:\n\n"
        f"{verify_url}\n\n"
        "This verification link expires in 30 minutes.\n\n"
        "If you did not create this account, you can ignore this email."
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(
            smtp_user,
            smtp_password
        )

        server.send_message(message)


# =========================================
# LOGIN REQUIRED
# =========================================

def login_required(view):

    @wraps(view)
    def wrapped(*args, **kwargs):

        if not session.get("employee_id"):

            if request.path.startswith("/api/"):
                return {
                    "error": "Authentication required"
                }, 401

            return redirect(
                url_for("auth.login")
            )

        return view(*args, **kwargs)

    return wrapped


# =========================================
# ROLE REQUIRED
# =========================================

def role_required(*allowed_roles):

    def decorator(view):

        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):

            if session.get("employee_role") not in allowed_roles:
                abort(403)

            return view(*args, **kwargs)

        return wrapped

    return decorator


# =========================================
# EMPLOYEE SIGNUP
# =========================================

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():

    if session.get("employee_id"):
        return redirect(url_for("pages.dashboard"))

    if request.method == "POST":

        employee_no = request.form.get(
            "employee_no", ""
        ).strip()

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        department = request.form.get(
            "department", ""
        ).strip()

        position = request.form.get(
            "position", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        # Check required fields
        if not all([
            employee_no,
            full_name,
            email,
            department,
            position,
            password,
            confirm_password
        ]):
            flash(
                "Please complete all fields.",
                "error"
            )
            return render_template("signup.html")

        # Password length
        if len(password) < 10:
            flash(
                "Password must be at least 10 characters.",
                "error"
            )
            return render_template("signup.html")

        # Confirm password
        if password != confirm_password:
            flash(
                "Passwords do not match.",
                "error"
            )
            return render_template("signup.html")

        # Generate verification token
        token = secrets.token_urlsafe(32)

        token_hash = hashlib.sha256(
            token.encode()
        ).hexdigest()

        expires = (
            datetime.now(timezone.utc) + timedelta(minutes=30)
        ).isoformat()

        # =================================
        # CREATE ACCOUNT
        # =================================

        try:

            with get_db() as db:

                db.execute("""
                    INSERT INTO employees (
                        employee_no,
                        full_name,
                        email,
                        password_hash,
                        department,
                        position,
                        role,
                        email_verified,
                        approved,
                        verification_hash,
                        verification_expires,
                        created_at
                    )
                    VALUES (
                        ?, ?, ?, ?, ?, ?,
                        'Employee', 0, 0, ?, ?, ?
                    )
                """, (
                    employee_no,
                    full_name,
                    email,
                    generate_password_hash(password),
                    department,
                    position,
                    token_hash,
                    expires,
                    datetime.now(timezone.utc).isoformat()
                ))

        except sqlite3.IntegrityError:

            flash(
                "Employee number or email is already registered.",
                "error"
            )

            return render_template("signup.html")

        # =================================
        # SEND VERIFICATION EMAIL
        # =================================

        try:

            send_verification_email(
                email,
                token
            )

        except Exception as error:

            current_app.logger.exception(
                "Signup verification email failed."
            )

            # Delete this newly created unverified account
            # so the user can try registering again.
            with get_db() as db:
                db.execute("""
                    DELETE FROM employees
                    WHERE verification_hash = ?
                      AND email_verified = 0
                      AND approved = 0
                """, (token_hash,))

            flash(
                "Verification email could not be sent "
                f"({type(error).__name__}). "
                "Please check the email settings and try again.",
                "error"
            )

            return render_template("signup.html")

        flash(
            "Verification link sent to your email. "
            "Please check your inbox and spam folder.",
            "success"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template("signup.html")


# =========================================
# VERIFY EMAIL
# =========================================

@auth_bp.route("/verify-email/<token>")
def verify_email(token):

    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()

    with get_db() as db:

        employee = db.execute("""
            SELECT id, verification_expires
            FROM employees
            WHERE verification_hash = ?
        """, (token_hash,)).fetchone()

        if not employee:

            flash(
                "This verification link is invalid or already used.",
                "error"
            )

            return redirect(
                url_for("auth.login")
            )

        expires_value = employee["verification_expires"]

        if not expires_value:

            flash(
                "This verification link is invalid.",
                "error"
            )

            return redirect(
                url_for("auth.login")
            )

        expires_at = datetime.fromisoformat(expires_value)

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at < datetime.now(timezone.utc):

            flash(
                "Verification link expired. Please register again "
                "or contact the administrator.",
                "error"
            )

            return redirect(
                url_for("auth.login")
            )

        db.execute("""
            UPDATE employees
            SET email_verified = 1,
                verification_hash = NULL,
                verification_expires = NULL
            WHERE id = ?
        """, (employee["id"],))

    flash(
        "Email verified. Your account is waiting for admin approval.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )


# =========================================
# EMPLOYEE LOGIN
# =========================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if session.get("employee_id"):
        return redirect(url_for("pages.dashboard"))

    if request.method == "POST":

        employee_no = request.form.get(
            "employee_no", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        with get_db() as db:

            employee = db.execute("""
                SELECT *
                FROM employees
                WHERE employee_no = ?
            """, (employee_no,)).fetchone()

        if not employee or not check_password_hash(
            employee["password_hash"],
            password
        ):

            flash(
                "Invalid employee number or password.",
                "error"
            )

            return render_template("login.html")

        if not employee["email_verified"]:

            flash(
                "Please verify your email before logging in.",
                "error"
            )

            return render_template("login.html")

        # Rejected account
        if employee["approved"] == -1:

            flash(
                "Your employee account was rejected. "
                "Please contact the administrator.",
                "error"
            )

            return render_template("login.html")

        # Waiting for admin approval
        if employee["approved"] == 0:
            return render_template("pending.html")

        # Login successful
        session.clear()

        session["employee_id"] = employee["id"]
        session["employee_no"] = employee["employee_no"]
        session["employee_name"] = employee["full_name"]
        session["employee_email"] = employee["email"]
        session["employee_department"] = employee["department"]
        session["employee_position"] = employee["position"]
        session["employee_role"] = employee["role"]

        return redirect(
            url_for("pages.dashboard")
        )

    return render_template("login.html")


# =========================================
# LOGOUT
# =========================================

@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash(
        "You have logged out.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )


# =========================================
# ADMIN — EMPLOYEE ACCOUNTS
# =========================================

@auth_bp.route("/admin/users")
@role_required("Admin")
def admin_users():

    with get_db() as db:
        employees = db.execute("""
            SELECT
                id,
                employee_no,
                full_name,
                email,
                department,
                position,
                role,
                email_verified,
                approved,
                created_at
            FROM employees
            ORDER BY approved ASC, created_at DESC
        """).fetchall()

    return render_template(
        "admin_users.html",
        employees=employees
    )

# =========================================
# ADMIN — APPROVE EMPLOYEE
# =========================================

@auth_bp.route(
    "/admin/users/<int:employee_id>/approve",
    methods=["POST"]
)
@role_required("Admin")
def approve_employee(employee_id):

    with get_db() as db:

        db.execute("""
            UPDATE employees
            SET approved = 1
            WHERE id = ?
              AND email_verified = 1
              AND role != 'Admin'
        """, (employee_id,))

    flash(
        "Employee account approved.",
        "success"
    )

    return redirect(
        url_for("auth.admin_users")
    )


# =========================================
# ADMIN — REJECT EMPLOYEE
# =========================================

@auth_bp.route(
    "/admin/users/<int:employee_id>/reject",
    methods=["POST"]
)
@role_required("Admin")
def reject_employee(employee_id):

    with get_db() as db:

        db.execute("""
            UPDATE employees
            SET approved = -1
            WHERE id = ?
              AND role != 'Admin'
        """, (employee_id,))

    flash(
        "Employee account rejected.",
        "success"
    )

    return redirect(
        url_for("auth.admin_users")
    )
