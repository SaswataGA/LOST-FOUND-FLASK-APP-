from datetime import date, datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, abort
from flask_login import login_required, current_user

from models import db, Item, Category, Location, Transaction, STATUS_CHOICES
from utils.helpers import notify, log_action

items_bp = Blueprint("items", __name__, url_prefix="/items")


@items_bp.route("/")
def browse():
    query = Item.query

    search = request.args.get("q", "").strip()
    item_type = request.args.get("type", "")
    category_id = request.args.get("category", type=int)
    location_id = request.args.get("location", type=int)
    status = request.args.get("status", "")

    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(Item.Item_Name.ilike(like), Item.Description.ilike(like)))
    if item_type in ("Lost", "Found"):
        query = query.filter(Item.Item_Type == item_type)
    if category_id:
        query = query.filter(Item.Category_ID == category_id)
    if location_id:
        query = query.filter(Item.Location_ID == location_id)
    if status:
        query = query.filter(Item.Status == status)

    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["ITEMS_PER_PAGE"]
    pagination = query.order_by(Item.Date_Reported.desc()).paginate(page=page, per_page=per_page, error_out=False)

    categories = Category.query.order_by(Category.Category_Name).all()
    locations = Location.query.order_by(Location.Location_Name).all()

    return render_template(
        "items/list.html",
        pagination=pagination,
        items=pagination.items,
        categories=categories,
        locations=locations,
        search=search,
        item_type=item_type,
        category_id=category_id,
        location_id=location_id,
        status=status,
        status_choices=STATUS_CHOICES,
    )


@items_bp.route("/<int:item_id>")
def detail(item_id):
    item = Item.query.get_or_404(item_id)
    txn = Transaction.query.filter_by(Item_ID=item.Item_ID).order_by(Transaction.Transaction_ID.desc()).first()
    return render_template("items/detail.html", item=item, txn=txn)


@items_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_item():
    categories = Category.query.order_by(Category.Category_Name).all()
    locations = Location.query.order_by(Location.Location_Name).all()

    if request.method == "POST":
        name = request.form.get("item_name", "").strip()
        item_type = request.form.get("item_type")
        category_id = request.form.get("category_id", type=int)
        location_id = request.form.get("location_id", type=int)
        description = request.form.get("description", "").strip()

        errors = []
        if not name:
            errors.append("Please enter an item name.")
        if item_type not in ("Lost", "Found"):
            errors.append("Please choose whether this item was lost or found.")
        if not category_id:
            errors.append("Please select a category.")
        if not location_id:
            errors.append("Please select a location.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("items/form.html", categories=categories, locations=locations, form=request.form, mode="new")

        item = Item(
            Item_Name=name,
            Item_Type=item_type,
            Category_ID=category_id,
            Location_ID=location_id,
            Description=description,
            User_ID=current_user.User_ID,
            Date_Reported=date.today(),
            Status="Unclaimed",
        )
        db.session.add(item)
        db.session.flush()
        log_action(
            "Item Report",
            f"User {current_user.Name} reported a {item_type.lower()} item: {name}",
            action_by=current_user.User_ID,
        )
        db.session.commit()
        flash(f"Your {item_type.lower()} item report has been submitted!", "success")
        return redirect(url_for("items.detail", item_id=item.Item_ID))

    return render_template("items/form.html", categories=categories, locations=locations, form={}, mode="new")


@items_bp.route("/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.User_ID != current_user.User_ID and not current_user.is_admin:
        abort(403)

    categories = Category.query.order_by(Category.Category_Name).all()
    locations = Location.query.order_by(Location.Location_Name).all()

    if request.method == "POST":
        item.Item_Name = request.form.get("item_name", item.Item_Name).strip()
        item.Item_Type = request.form.get("item_type", item.Item_Type)
        item.Category_ID = request.form.get("category_id", type=int) or item.Category_ID
        item.Location_ID = request.form.get("location_id", type=int) or item.Location_ID
        item.Description = request.form.get("description", item.Description)
        if current_user.is_admin:
            item.Status = request.form.get("status", item.Status)
        db.session.commit()
        flash("Item updated successfully.", "success")
        return redirect(url_for("items.detail", item_id=item.Item_ID))

    return render_template("items/form.html", categories=categories, locations=locations, form=None, item=item, mode="edit")


@items_bp.route("/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.User_ID != current_user.User_ID and not current_user.is_admin:
        abort(403)
    db.session.delete(item)
    db.session.commit()
    flash("Item deleted.", "info")
    return redirect(url_for("items.browse"))


@items_bp.route("/<int:item_id>/claim", methods=["POST"])
@login_required
def claim_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.Status in ("Completed", "Cancelled"):
        flash("This item is no longer available to claim.", "warning")
        return redirect(url_for("items.detail", item_id=item.Item_ID))

    txn = Transaction(
        Item_ID=item.Item_ID,
        Transaction_Date=date.today(),
        Transaction_Time=datetime.now().time().replace(microsecond=0),
        Status="In Process",
    )
    db.session.add(txn)
    item.Status = "Under Review"

    if item.User_ID:
        notify(item.User_ID, f'{current_user.Name} has submitted a claim on your item "{item.Item_Name}".')

    log_action(
        "Item Claim",
        f"User {current_user.Name} initiated a claim on item: {item.Item_Name}",
        action_by=current_user.User_ID,
    )
    db.session.commit()
    flash("Claim submitted! The reporting team will verify and contact you.", "success")
    return redirect(url_for("items.detail", item_id=item.Item_ID))
