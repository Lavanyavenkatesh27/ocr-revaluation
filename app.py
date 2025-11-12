from flask import Flask
from werkzeug.security import generate_password_hash
import os

from extensions import db, login_manager
from flask import g
from flask_login import current_user


def ensure_dirs():
    """Create required directories if missing: uploads and data."""
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("data", exist_ok=True)


def create_app():
    """Application factory for the Automated Revaluation System using OCR.

    - Configures Flask, SQLAlchemy, and Flask-Login
    - Registers modular blueprints for auth, teacher, student, and evaluation
    - Seeds initial users (teacher/student) on first run
    """
    ensure_dirs()

    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Bind extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # Import models so tables can be created
    from models import User  # noqa: F401

    # Register blueprints (modular routes)
    from routes.auth import auth_bp
    from routes.teacher import teacher_bp
    from routes.student import student_bp
    from routes.evaluation import evaluation_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(evaluation_bp)

    # Inject global template context (e.g., notification counts)
    @app.context_processor
    def inject_counts():
        """Inject pending revaluation count for teacher notifications."""
        from models import RevaluationRequest
        pending_count = 0
        preview = []
        try:
            if current_user.is_authenticated and getattr(current_user, "role", None) == "teacher":
                q = RevaluationRequest.query.filter_by(status="pending").order_by(RevaluationRequest.created_at.desc()).limit(5).all()
                pending_count = len(q)
                # Build safe preview items: student name + subject + result id
                preview = [
                    {
                        "id": rv.id,
                        "student": getattr(rv.student, "username", "-"),
                        "subject": getattr(rv.result, "subject_code", None) or "-",
                        "result_id": rv.result_id,
                    }
                    for rv in q
                ]
        except Exception:
            pending_count = 0
            preview = []
        return {"pending_revals_count": pending_count, "pending_revals_preview": preview}

    # Create DB and seed users on first run
    with app.app_context():
        db.create_all()
        ensure_schema()
        seed_initial_users()

    # Redirect root to login for convenience
    @app.route("/")
    def index():
        from flask import redirect, url_for
        return redirect(url_for("auth.login"))

    return app


def seed_initial_users():
    """Create default teacher and student accounts if none exist.

    - Teacher: username 'teacher', password 'teacher123'
    - Student: username 'student', password 'student123'
    """
    from models import User

    if not User.query.filter_by(username="teacher").first():
        teacher = User(
            username="teacher",
            role="teacher",
            password_hash=generate_password_hash("teacher123"),
        )
        db.session.add(teacher)

    if not User.query.filter_by(username="student").first():
        student = User(
            username="student",
            role="student",
            password_hash=generate_password_hash("student123"),
        )
        db.session.add(student)

    # Also seed a student using the provided login email for convenience
    if not User.query.filter_by(username="lavanyavenkatesh.edu@gmail.com").first():
        student2 = User(
            username="lavanyavenkatesh.edu@gmail.com",
            role="student",
            password_hash=generate_password_hash("student123"),
        )
        db.session.add(student2)

    db.session.commit()


def ensure_schema():
    """Ensure new columns exist when upgrading without migrations.

    Adds `subject_code` to `result` table if missing.
    """
    try:
        from sqlalchemy import text
        cols = db.session.execute(text("PRAGMA table_info(result)")).fetchall()
        names = {c[1] for c in cols} if cols else set()
        if "subject_code" not in names:
            db.session.execute(text("ALTER TABLE result ADD COLUMN subject_code VARCHAR(80)"))
            db.session.commit()
    except Exception:
        # Silently ignore if PRAGMA not supported or ALTER fails
        pass


if __name__ == "__main__":
    # Run the app for local development
    app = create_app()
    app.run(debug=True)

