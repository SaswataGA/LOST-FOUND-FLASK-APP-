from datetime import datetime, date, time
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import db


class User(db.Model, UserMixin):
    __tablename__ = "users"

    User_ID = db.Column(db.Integer, primary_key=True)
    Name = db.Column(db.String(50), nullable=False)
    Role = db.Column(db.Enum("Admin", "User", name="role_enum"), default="User")
    Phone = db.Column(db.String(15))
    Email = db.Column(db.String(50), nullable=False, unique=True)
    Address = db.Column(db.String(100))
    Password_Hash = db.Column(db.String(255), nullable=False, default="")
    Activity_Date = db.Column(db.Date)
    Activity_Time = db.Column(db.Time)
    Activity_Type = db.Column(
        db.Enum("Login", "Logout", "Update Profile", name="activity_enum"),
        nullable=False,
        default="Login",
    )

    items = db.relationship("Item", backref="reporter", lazy=True, foreign_keys="Item.User_ID")
    feedbacks = db.relationship("Feedback", backref="user", lazy=True)
    notifications = db.relationship("Notification", backref="user", lazy=True)
    reports = db.relationship("Report", backref="user", lazy=True)

    # --- Flask-Login required overrides ---
    def get_id(self):
        return str(self.User_ID)

    # --- Password helpers ---
    def set_password(self, raw_password):
        self.Password_Hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        if not self.Password_Hash:
            return False
        return check_password_hash(self.Password_Hash, raw_password)

    def touch_activity(self, activity_type="Login"):
        self.Activity_Date = date.today()
        self.Activity_Time = datetime.now().time().replace(microsecond=0)
        self.Activity_Type = activity_type

    @property
    def is_admin(self):
        return self.Role == "Admin"

    def __repr__(self):
        return f"<User {self.User_ID} {self.Name}>"
