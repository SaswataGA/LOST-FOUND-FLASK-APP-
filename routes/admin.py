from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy import func

from models import (
    db, User, Category, Location, Item, Transaction, Report, Feedback,
    AuditLog, SystemLog, Setting, STATUS_CHOICES,
)
from utils.helpers import admin_required, log_action

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
@login_required
def require_admin():
    if not current_user.is_admin:
        abort(403)


@admin_bp.route("/")
def dashboard():
    stats = {
        "users": User.query.count(),
        "items": Item.query.count(),
        "lost": Item.query.filter_by(Item_Type="Lost").count(),
        "found": Item.query.filter_by(Item_Type="Found").count(),
        "transactions": Transaction.query.count(),
        "reports": Report.query.filter_by(Is_Resolved=False).count(),
        "avg_rating": round(db.session.query(func.avg(Feedback.Rating)).scalar() or 0, 1),
    }
    recent_logs = SystemLog.query.order_by(SystemLog.Audit_Trail_ID.desc()).limit(8).all()
    return render_template("admin/dashboard.html", stats=stats, recent_logs=recent_logs)


# ---------------- Users ----------------
@admin_bp.route("/users")
def users():
    all_users = User.query.order_by(User.User_ID).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/toggle-role", methods=["POST"])
def toggle_role(user_id):
    user = User.query.get_or_404(user_id)
    if user.User_ID == current_user.User_ID:
        flash("You cannot change your own role.", "warning")
        return redirect(url_for("admin.users"))
    user.Role = "User" if user.Role == "Admin" else "Admin"
    log_action("Role Change", f"{current_user.Name} changed {user.Name}'s role to {user.Role}", action_by=current_user.User_ID)
    db.session.commit()
    flash(f"{user.Name} is now {'an Admin' if user.Role == 'Admin' else 'a User'}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.User_ID == current_user.User_ID:
        flash("You cannot delete your own account.", "warning")
        return redirect(url_for("admin.users"))
    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "info")
    return redirect(url_for("admin.users"))


# ---------------- Categories ----------------
@admin_bp.route("/categories", methods=["GET", "POST"])
def categories():
    if request.method == "POST":
        name = request.form.get("category_name", "").strip()
        if name:
            db.session.add(Category(Category_Name=name))
            db.session.commit()
            flash("Category added.", "success")
        return redirect(url_for("admin.categories"))
    all_categories = Category.query.order_by(Category.Category_Name).all()
    return render_template("admin/categories.html", categories=all_categories)


@admin_bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
def delete_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    db.session.delete(cat)
    db.session.commit()
    flash("Category removed.", "info")
    return redirect(url_for("admin.categories"))


# ---------------- Locations ----------------
@admin_bp.route("/locations", methods=["GET", "POST"])
def locations():
    if request.method == "POST":
        name = request.form.get("location_name", "").strip()
        address = request.form.get("address", "").strip()
        details = request.form.get("details", "").strip()
        if name:
            db.session.add(Location(Location_Name=name, Address=address, Additional_Details=details))
            db.session.commit()
            flash("Location added.", "success")
        return redirect(url_for("admin.locations"))
    all_locations = Location.query.order_by(Location.Location_Name).all()
    return render_template("admin/locations.html", locations=all_locations)


@admin_bp.route("/locations/<int:loc_id>/delete", methods=["POST"])
def delete_location(loc_id):
    loc = Location.query.get_or_404(loc_id)
    db.session.delete(loc)
    db.session.commit()
    flash("Location removed.", "info")
    return redirect(url_for("admin.locations"))


# ---------------- Items ----------------
@admin_bp.route("/items")
def items():
    all_items = Item.query.order_by(Item.Date_Reported.desc()).all()
    return render_template("admin/items.html", items=all_items, status_choices=STATUS_CHOICES)


@admin_bp.route("/items/<int:item_id>/status", methods=["POST"])
def update_item_status(item_id):
    item = Item.query.get_or_404(item_id)
    new_status = request.form.get("status")
    if new_status in STATUS_CHOICES:
        item.Status = new_status
        log_action("Item Status Update", f"{current_user.Name} set item '{item.Item_Name}' to {new_status}", action_by=current_user.User_ID)
        db.session.commit()
        flash("Item status updated.", "success")
    return redirect(url_for("admin.items"))


# ---------------- Transactions ----------------
@admin_bp.route("/transactions")
def transactions():
    all_txns = Transaction.query.order_by(Transaction.Transaction_ID.desc()).all()
    return render_template("admin/transactions.html", transactions=all_txns)


@admin_bp.route("/transactions/<int:txn_id>/status", methods=["POST"])
def update_txn_status(txn_id):
    txn = Transaction.query.get_or_404(txn_id)
    new_status = request.form.get("status")
    if new_status in ("In Process", "Completed", "Cancelled"):
        txn.Status = new_status
        if new_status == "Completed" and txn.item:
            txn.item.Status = "Completed"
        elif new_status == "Cancelled" and txn.item:
            txn.item.Status = "Cancelled"
        log_action("Transaction Status Update", f"{current_user.Name} set transaction #{txn.Transaction_ID} to {new_status}", action_by=current_user.User_ID)
        db.session.commit()
        flash("Transaction updated.", "success")
    return redirect(url_for("admin.transactions"))


# ---------------- Reports ----------------
@admin_bp.route("/reports")
def reports():
    all_reports = Report.query.order_by(Report.Report_Date.desc()).all()
    return render_template("admin/reports.html", reports=all_reports)


@admin_bp.route("/reports/<int:report_id>/resolve", methods=["POST"])
def resolve_report(report_id):
    rep = Report.query.get_or_404(report_id)
    rep.Is_Resolved = not rep.Is_Resolved
    db.session.commit()
    flash("Report status updated.", "success")
    return redirect(url_for("admin.reports"))


# ---------------- Feedback ----------------
@admin_bp.route("/feedback")
def feedback():
    all_feedback = Feedback.query.order_by(Feedback.Feedback_Date.desc()).all()
    return render_template("admin/feedback.html", feedback=all_feedback)


# ---------------- Logs ----------------
@admin_bp.route("/logs")
def logs():
    audit_logs = AuditLog.query.order_by(AuditLog.Audit_ID.desc()).all()
    system_logs = SystemLog.query.order_by(SystemLog.Audit_Trail_ID.desc()).all()
    return render_template("admin/logs.html", audit_logs=audit_logs, system_logs=system_logs)


# ---------------- Settings ----------------
@admin_bp.route("/settings", methods=["GET", "POST"])
def settings():
    if request.method == "POST":
        for setting in Setting.query.all():
            field = f"setting_{setting.Setting_ID}"
            if field in request.form:
                setting.Setting_Value = request.form.get(field)
        db.session.commit()
        flash("Settings saved.", "success")
        return redirect(url_for("admin.settings"))
    all_settings = Setting.query.order_by(Setting.Setting_ID).all()
    return render_template("admin/settings.html", settings=all_settings)
