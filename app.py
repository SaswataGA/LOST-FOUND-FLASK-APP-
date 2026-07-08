"""
Lost & Found Management System
--------------------------------
A Flask web application for reporting, browsing, and reclaiming lost
and found items, built on the original 'lost & found' database schema.

Run with:
    python app.py

Then open http://127.0.0.1:5000 in your browser.
"""
import os
from datetime import date, datetime

from flask import Flask, render_template
from flask_login import LoginManager, current_user

from config import Config
from models import db, User, Notification


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access that page."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # ---- Blueprints ----
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.items import items_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(items_bp)
    app.register_blueprint(admin_bp)

    # ---- Context processors ----
    @app.context_processor
    def inject_globals():
        unread_count = 0
        if current_user.is_authenticated:
            unread_count = Notification.query.filter_by(
                User_ID=current_user.User_ID, Is_Read=False
            ).count()
        return {
            "app_name": app.config["APP_NAME"],
            "current_year": datetime.now().year,
            "unread_notifications": unread_count,
        }

    # ---- Error handlers ----
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # ---- Database bootstrap ----
    with app.app_context():
        db.create_all()
        _seed_if_empty()

    return app


def _seed_if_empty():
    """Populate the database with the original sample dataset on first run."""
    if User.query.first() is None:
        from database.seed import seed_database
        seed_database()
        print(" * Database seeded with sample Lost & Found data.")


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
