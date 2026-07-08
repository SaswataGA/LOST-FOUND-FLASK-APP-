from datetime import date, datetime
from functools import wraps
from flask import abort
from flask_login import current_user
from models import db, Notification, SystemLog


def admin_required(f):
    """Route decorator: only Admin-role users may pass."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper


def notify(user_id, message):
    """Create a notification for a user."""
    n = Notification(
        User_ID=user_id,
        Message=message,
        Is_Read=False,
        Notification_Date=date.today(),
        Notification_Time=datetime.now().time().replace(microsecond=0),
    )
    db.session.add(n)


def log_action(action_type, description, action_by=None):
    """Append an entry to the system_log table."""
    entry = SystemLog(
        Action_Type=action_type,
        Action_Description=description,
        Action_By=action_by,
        Action_Date=date.today(),
        Action_Time=datetime.now().time().replace(microsecond=0),
    )
    db.session.add(entry)
