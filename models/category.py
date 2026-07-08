from models.database import db


class Category(db.Model):
    __tablename__ = "categories"

    Category_ID = db.Column(db.Integer, primary_key=True)
    Category_Name = db.Column(db.String(50), nullable=False)

    items = db.relationship("Item", backref="category", lazy=True)

    # A small icon map used purely for a nicer UI (falls back to a generic tag icon)
    ICONS = {
        "Electronics": "bi-laptop",
        "Clothing": "bi-shirt",
        "Books": "bi-book",
        "Jewelry": "bi-gem",
        "Wallets": "bi-wallet2",
        "Keys": "bi-key",
        "Bags": "bi-bag",
        "Documents": "bi-file-earmark-text",
    }

    @property
    def icon(self):
        return self.ICONS.get(self.Category_Name, "bi-tag")

    def __repr__(self):
        return f"<Category {self.Category_Name}>"


class Location(db.Model):
    __tablename__ = "locations"

    Location_ID = db.Column(db.Integer, primary_key=True)
    Location_Name = db.Column(db.String(50), nullable=False)
    Address = db.Column(db.String(100))
    Additional_Details = db.Column(db.Text)

    items = db.relationship("Item", backref="location", lazy=True)

    def __repr__(self):
        return f"<Location {self.Location_Name}>"
