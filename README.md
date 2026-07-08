# Lost &amp; Found — Dhaka Community Registry

A full-featured **Python (Flask) web application** for reporting, browsing,
and reclaiming lost and found items — rebuilt from the original `lost & found`
MySQL database dump into a complete, self-contained, ready-to-run project.

It keeps every table from your original schema (`users`, `items`,
`categories`, `locations`, `transactions`, `reports`, `feedback`,
`notifications`, `audit_log`, `system_log`, `settings`) and layers a real
application on top: accounts and login, item claiming, an admin control
panel, notifications, feedback, and activity logs — with a custom "claims
ledger" visual design instead of generic default styling.

---

## ✨ Features

- **Accounts & auth** — register, log in/out, edit profile, change password (hashed with Werkzeug).
- **Item registry** — report a lost or found item, browse/search/filter by type, category, location, and status, with pagination.
- **Claiming workflow** — logged-in users can submit a claim on an item, which creates a `transactions` row and notifies the original reporter.
- **Notifications** — per-user inbox, mark as read / mark all as read.
- **Feedback** — star-rating feedback wall with a live average rating.
- **Reports** — users can escalate issues; admins can resolve them.
- **Admin panel** — manage users (promote/demote/delete), categories, locations, items (status), transactions (status), reports, feedback, and view the full `audit_log` / `system_log`, plus editable system `settings`.
- **Dashboard** — personal stats, a category breakdown chart (Chart.js), and recent registry activity.
- **Distinctive UI** — a custom "claims ledger" design system (deep harbor-teal + brass gold, serif display type, monospace record data, perforated tag-style item cards) — not a generic Bootstrap template.
- **SQLite by default** — zero database server setup. Swap in MySQL/Postgres later by changing one config value if you want.

---

## 🗂 Project structure

```
lost_and_found/
├── app.py                  # Flask app factory & entrypoint
├── config.py                # Configuration (reads .env)
├── requirements.txt
├── .env.example              # Copy to .env and customize
├── database/
│   └── seed.py               # Seeds DB with the original dump's sample data
├── models/                   # SQLAlchemy models (one per table group)
│   ├── database.py
│   ├── user.py
│   ├── category.py           # Category + Location
│   ├── item.py
│   └── records.py            # transactions, notifications, feedback,
│                              # reports, audit_log, system_log, settings
├── routes/                   # Flask blueprints
│   ├── auth.py                # login / register / logout
│   ├── main.py                 # dashboard / profile / notifications / feedback / reports
│   ├── items.py                # browse / detail / create / edit / claim
│   └── admin.py                 # full admin control panel
├── utils/
│   └── helpers.py             # admin_required decorator, notify(), log_action()
├── static/
│   └── css/style.css          # the whole design system
└── templates/                 # Jinja2 templates (base, auth, items, admin, ...)
```

---

## 🚀 Running it in VS Code

### 1. Prerequisites
- [Python 3.10+](https://www.python.org/downloads/) installed and on your PATH
- [VS Code](https://code.visualstudio.com/) with the **Python extension** (ms-python.python)

### 2. Open the project
Unzip the project folder, then in VS Code: **File → Open Folder…** and select `lost_and_found/`.

### 3. Create a virtual environment
Open a terminal in VS Code (`` Ctrl+` ``) and run:

```bash
python -m venv .venv
```

Activate it:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

VS Code will usually prompt you to select this interpreter automatically —
click **"Yes"** if asked, or select it manually via
**Ctrl+Shift+P → "Python: Select Interpreter"**.

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. (Optional) configure environment variables

```bash
cp .env.example .env
```

Edit `.env` if you want a custom `SECRET_KEY` (recommended before any real
deployment) — the app runs fine with the defaults for local development.

### 6. Run the app

```bash
python app.py
```

Or press **F5** in VS Code (Run → Start Debugging) with the Python extension.

The first run automatically creates `lost_and_found.db` (SQLite) and seeds
it with the sample data from your original dump. Open your browser to:

```
http://127.0.0.1:5000
```

---

## 🔑 Demo logins

Every seeded user shares the same demo password: **`Passw0rd!`**

| Role  | Email                              |
|-------|-------------------------------------|
| User  | sohail@gmail.com                    |
| User  | aminur@gmail.com                    |
| User  | fahim@gmail.com                     |
| User  | tariq@gmail.com                     |
| User  | samiul@gmail.com                    |
| Admin | molla.rashied.hussein@gmail.com     |
| Admin | md.daudul.islam@gmail.com           |
| Admin | saswata.ghosal@gmail.com            |

Admins additionally see an **Admin** link in the navbar leading to the full
control panel at `/admin`.

---

## 🔄 Resetting the database

Delete `lost_and_found.db` and restart the app — it will be recreated and
reseeded automatically:

```bash
rm lost_and_found.db      # macOS/Linux
del lost_and_found.db     # Windows
python app.py
```

---

## 🛠 Switching to MySQL (optional)

The app defaults to SQLite for zero-setup local development, but it uses
SQLAlchemy, so pointing it at your original MySQL database is a one-line
change. Install a MySQL driver:

```bash
pip install pymysql
```

Then set `DATABASE_URL` in `.env`:

```
DATABASE_URL=mysql+pymysql://username:password@localhost/lost_and_found
```

Note: table/column names in the models exactly mirror your original dump
(e.g. `Item_ID`, `Category_ID`, `Item_Type` enum `Lost`/`Found`), so you can
also point this app directly at a MySQL database imported from
`lost___found_sql.gz` and it will just work — you'll only need to add a
`Password_Hash` column to `users` for authentication, since the original
dump didn't include one.

---

## 📌 Notes on schema additions

A few small additions were made on top of your original schema to support
a real application:

- `users.Password_Hash` — required for login (hashed with Werkzeug's PBKDF2).
- `items.Image_Filename` — reserved for future photo uploads (unused by default).
- `reports.Is_Resolved` — lets admins track which escalations are closed.

Everything else — table names, column names, enums, and all original sample
rows — matches your dump exactly.
