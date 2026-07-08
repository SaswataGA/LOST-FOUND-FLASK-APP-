from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import func

from models import db, Item, Category, Location, Notification, Feedback, Report, Transaction
from utils.helpers import log_action

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    recent_items = Item.query.order_by(Item.Date_Reported.desc()).limit(6).all()
    total_lost = Item.query.filter_by(Item_Type="Lost").count()
    total_found = Item.query.filter_by(Item_Type="Found").count()
    total_resolved = Item.query.filter(Item.Status.in_(["Claimed", "Completed"])).count()
    return render_template(
        "index.html",
        recent_items=recent_items,
        total_lost=total_lost,
        total_found=total_found,
        total_resolved=total_resolved,
    )


@main_bp.route("/dashboard")
@login_required
def dashboard():
    my_items = Item.query.filter_by(User_ID=current_user.User_ID).order_by(Item.Date_Reported.desc()).all()
    unread_count = Notification.query.filter_by(User_ID=current_user.User_ID, Is_Read=False).count()

    total_lost = Item.query.filter_by(Item_Type="Lost").count()
    total_found = Item.query.filter_by(Item_Type="Found").count()
    total_resolved = Item.query.filter(Item.Status.in_(["Claimed", "Completed"])).count()
    total_active = Item.query.filter(~Item.Status.in_(["Completed", "Cancelled"])).count()

    # Items by category (for chart)
    category_counts = (
        db.session.query(Category.Category_Name, func.count(Item.Item_ID))
        .outerjoin(Item, Item.Category_ID == Category.Category_ID)
        .group_by(Category.Category_ID)
        .all()
    )

    recent_activity = Item.query.order_by(Item.Date_Reported.desc()).limit(5).all()

    return render_template(
        "dashboard.html",
        my_items=my_items,
        unread_count=unread_count,
        total_lost=total_lost,
        total_found=total_found,
        total_resolved=total_resolved,
        total_active=total_active,
        category_counts=category_counts,
        recent_activity=recent_activity,
    )


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_user.Name = request.form.get("name", current_user.Name).strip()
        current_user.Phone = request.form.get("phone", current_user.Phone)
        current_user.Address = request.form.get("address", current_user.Address)
        new_password = request.form.get("password", "").strip()
        if new_password:
            if len(new_password) < 6:
                flash("Password must be at least 6 characters.", "danger")
                return redirect(url_for("main.profile"))
            current_user.set_password(new_password)
        current_user.touch_activity("Update Profile")
        log_action("Profile Update", f"User {current_user.Name} updated profile", action_by=current_user.User_ID)
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("main.profile"))

    my_feedback = Feedback.query.filter_by(User_ID=current_user.User_ID).order_by(Feedback.Feedback_Date.desc()).all()
    my_reports = Report.query.filter_by(User_ID=current_user.User_ID).order_by(Report.Report_Date.desc()).all()
    return render_template("profile.html", my_feedback=my_feedback, my_reports=my_reports)


@main_bp.route("/notifications")
@login_required
def notifications():
    notes = Notification.query.filter_by(User_ID=current_user.User_ID).order_by(
        Notification.Notification_Date.desc(), Notification.Notification_Time.desc()
    ).all()
    return render_template("notifications.html", notes=notes)


@main_bp.route("/notifications/<int:note_id>/read", methods=["POST"])
@login_required
def mark_notification_read(note_id):
    note = Notification.query.get_or_404(note_id)
    if note.User_ID != current_user.User_ID:
        flash("You cannot modify that notification.", "danger")
        return redirect(url_for("main.notifications"))
    note.Is_Read = True
    db.session.commit()
    return redirect(url_for("main.notifications"))


@main_bp.route("/notifications/read-all", methods=["POST"])
@login_required
def mark_all_read():
    Notification.query.filter_by(User_ID=current_user.User_ID, Is_Read=False).update({"Is_Read": True})
    db.session.commit()
    flash("All notifications marked as read.", "success")
    return redirect(url_for("main.notifications"))


@main_bp.route("/feedback", methods=["GET", "POST"])
@login_required
def feedback():
    if request.method == "POST":
        text = request.form.get("feedback_text", "").strip()
        rating = request.form.get("rating", type=int)
        if not text or not rating or not (1 <= rating <= 5):
            flash("Please provide feedback text and a rating between 1 and 5.", "danger")
        else:
            fb = Feedback(
                User_ID=current_user.User_ID,
                Feedback_Text=text,
                Rating=rating,
                Feedback_Date=date.today(),
                Feedback_Time=datetime.now().time().replace(microsecond=0),
            )
            db.session.add(fb)
            db.session.commit()
            flash("Thank you for your feedback!", "success")
        return redirect(url_for("main.feedback"))

    all_feedback = Feedback.query.order_by(Feedback.Feedback_Date.desc()).limit(20).all()
    avg_rating = db.session.query(func.avg(Feedback.Rating)).scalar() or 0
    return render_template("feedback.html", all_feedback=all_feedback, avg_rating=round(avg_rating, 1))


@main_bp.route("/reports/new", methods=["GET", "POST"])
@login_required
def new_report():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if not title:
            flash("Please provide a report title.", "danger")
        else:
            rep = Report(
                User_ID=current_user.User_ID,
                Report_Title=title,
                Report_Description=description,
                Report_Date=date.today(),
                Report_Time=datetime.now().time().replace(microsecond=0),
            )
            db.session.add(rep)
            db.session.commit()
            flash("Your report has been submitted. Our team will review it shortly.", "success")
            return redirect(url_for("main.profile"))
    return render_template("report_form.html")
