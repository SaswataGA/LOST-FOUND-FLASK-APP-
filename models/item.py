from datetime import date
from models.database import db

STATUS_CHOICES = [
    "Unclaimed",
    "Under Review",
    "Being Processed",
    "Claimed",
    "Completed",
    "Cancelled",
]

STATUS_BADGE = {
    "Unclaimed": "secondary",
    "Under Review": "warning",
    "Being Processed": "info",
    "Claimed": "primary",
    "Completed": "success",
    "Cancelled": "danger",
}


class Item(db.Model):
    __tablename__ = "items"

    Item_ID = db.Column(db.Integer, primary_key=True)
    Item_Name = db.Column(db.String(50), nullable=False)
    Category_ID = db.Column(db.Integer, db.ForeignKey("categories.Category_ID"))
    User_ID = db.Column(db.Integer, db.ForeignKey("users.User_ID"))
    Item_Type = db.Column(db.Enum("Lost", "Found", name="item_type_enum"), nullable=False)
    Location_ID = db.Column(db.Integer, db.ForeignKey("locations.Location_ID"))
    Description = db.Column(db.Text)
    Image_Filename = db.Column(db.String(255))  # not in original dump, added for UI value
    Date_Reported = db.Column(db.Date, nullable=False, default=date.today)
    Status = db.Column(db.String(20), default="Unclaimed")

    transactions = db.relationship("Transaction", backref="item", lazy=True, cascade="all, delete-orphan")

    @property
    def badge_class(self):
        return STATUS_BADGE.get(self.Status, "secondary")

    def __repr__(self):
        return f"<Item {self.Item_ID} {self.Item_Name} ({self.Item_Type})>"
