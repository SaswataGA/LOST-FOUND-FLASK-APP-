"""
Smaller supporting tables from the original schema:
transactions, notifications, feedback, reports, audit_log, system_log, settings
"""
from models.database import db


class Transaction(db.Model):
    __tablename__ = "transactions"

    Transaction_ID = db.Column(db.Integer, primary_key=True)
    Item_ID = db.Column(db.Integer, db.ForeignKey("items.Item_ID"))
    Transaction_Date = db.Column(db.Date)
    Transaction_Time = db.Column(db.Time)
    Status = db.Column(
        db.Enum("In Process", "Completed", "Cancelled", name="txn_status_enum"),
        default="In Process",
    )


class Notification(db.Model):
    __tablename__ = "notifications"

    Notification_ID = db.Column(db.Integer, primary_key=True)
    User_ID = db.Column(db.Integer, db.ForeignKey("users.User_ID"))
    Message = db.Column(db.Text, nullable=False)
    Is_Read = db.Column(db.Boolean, default=False)
    Notification_Date = db.Column(db.Date)
    Notification_Time = db.Column(db.Time)


class Feedback(db.Model):
    __tablename__ = "feedback"

    Feedback_ID = db.Column(db.Integer, primary_key=True)
    User_ID = db.Column(db.Integer, db.ForeignKey("users.User_ID"))
    Feedback_Text = db.Column(db.Text, nullable=False)
    Rating = db.Column(db.Integer)
    Feedback_Date = db.Column(db.Date)
    Feedback_Time = db.Column(db.Time)


class Report(db.Model):
    __tablename__ = "reports"

    Report_ID = db.Column(db.Integer, primary_key=True)
    User_ID = db.Column(db.Integer, db.ForeignKey("users.User_ID"))
    Report_Title = db.Column(db.String(100), nullable=False)
    Report_Description = db.Column(db.Text)
    Report_Date = db.Column(db.Date)
    Report_Time = db.Column(db.Time)
    Is_Resolved = db.Column(db.Boolean, default=False)  # added for admin workflow


class AuditLog(db.Model):
    __tablename__ = "audit_log"

    Audit_ID = db.Column(db.Integer, primary_key=True)
    Action_Type = db.Column(db.String(50), nullable=False)
    Action_Description = db.Column(db.Text, nullable=False)
    Action_Date = db.Column(db.Date)
    Action_Time = db.Column(db.Time)


class SystemLog(db.Model):
    __tablename__ = "system_log"

    Audit_Trail_ID = db.Column(db.Integer, primary_key=True)
    Action_Type = db.Column(db.String(50), nullable=False)
    Action_Description = db.Column(db.Text, nullable=False)
    Action_By = db.Column(db.Integer, db.ForeignKey("users.User_ID"))
    Action_Date = db.Column(db.Date)
    Action_Time = db.Column(db.Time)

    user = db.relationship("User", backref="system_logs", lazy=True)


class Setting(db.Model):
    __tablename__ = "settings"

    Setting_ID = db.Column(db.Integer, primary_key=True)
    Setting_Name = db.Column(db.String(50), nullable=False)
    Setting_Value = db.Column(db.String(255), nullable=False)
