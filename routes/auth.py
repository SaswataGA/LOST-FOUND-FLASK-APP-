from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from models import db, User
from utils.helpers import log_action

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        user = User.query.filter(db.func.lower(User.Email) == email).first()
        if user and user.check_password(password):
            user.touch_activity("Login")
            log_action("Login", f"User {user.Name} logged in", action_by=user.User_ID)
            db.session.commit()
            login_user(user, remember=remember)
            flash(f"Welcome back, {user.Name.split()[0]}!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        errors = []
        if not name or len(name) < 2:
            errors.append("Please enter your full name.")
        if not email or "@" not in email:
            errors.append("Please enter a valid email address.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if User.query.filter(db.func.lower(User.Email) == email).first():
            errors.append("An account with that email already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("auth/register.html", form=request.form)

        user = User(Name=name, Email=email, Phone=phone, Address=address, Role="User")
        user.set_password(password)
        user.touch_activity("Login")
        db.session.add(user)
        db.session.flush()
        log_action("Registration", f"New user {user.Name} registered", action_by=user.User_ID)
        db.session.commit()

        login_user(user)
        flash("Account created successfully. Welcome to Lost & Found!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth/register.html", form={})


@auth_bp.route("/logout")
@login_required
def logout():
    current_user.touch_activity("Logout")
    log_action("Logout", f"User {current_user.Name} logged out", action_by=current_user.User_ID)
    db.session.commit()
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
