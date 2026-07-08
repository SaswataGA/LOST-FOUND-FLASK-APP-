"""
Seeds the database with the data from the original 'lost & found' MySQL dump
(converted to SQLAlchemy inserts) plus a default password for every demo user.

Default password for ALL seeded users: Passw0rd!
Admins: molla.rashied.hussein@gmail.com / md.daudul.islam@gmail.com / saswata.ghosal@gmail.com
"""
from datetime import date, time
from models import (
    db,
    User,
    Category,
    Location,
    Item,
    Transaction,
    Notification,
    Feedback,
    Report,
    AuditLog,
    SystemLog,
    Setting,
)

DEFAULT_PASSWORD = "Passw0rd!"


def _d(s):
    y, m, d = map(int, s.split("-"))
    return date(y, m, d)


def _t(s):
    h, m, sec = map(int, s.split(":"))
    return time(h, m, sec)


def seed_database():
    """Populates an empty database. Safe to call only once (checked by caller)."""

    # ---------------- Users ----------------
    users_data = [
        (1, "Sohail Rahman", "User", "01712345678", "sohail@gmail.com", "123 Gulshan Ave, Dhaka", "2024-11-17", "14:45:32", "Login"),
        (2, "Molla Rashied Hussein", "Admin", "01823456789", "molla.rashied.hussein@gmail.com", "456 Dhanmondi Rd, Dhaka", "2024-09-08", "08:12:55", "Logout"),
        (3, "Aminur Rahman", "User", "01934567890", "aminur@gmail.com", "789 Mirpur Rd, Dhaka", "2024-06-25", "11:30:27", "Login"),
        (4, "Fahim Khan", "User", "01645678901", "fahim@gmail.com", "101 Banani Rd, Dhaka", "2024-10-19", "19:15:03", "Logout"),
        (5, "Md. Daudul Islam", "Admin", "01756789012", "md.daudul.islam@gmail.com", "202 Uttara, Dhaka", "2024-07-23", "22:52:10", "Login"),
        (6, "Tariq Mahmood", "User", "01867890123", "tariq@gmail.com", "303 Mohammadpur, Dhaka", "2024-08-05", "16:01:42", "Logout"),
        (7, "Saswata Ghosal", "Admin", "01978901234", "saswata.ghosal@gmail.com", "404 Banasree, Dhaka", "2024-12-01", "09:10:18", "Update Profile"),
        (8, "Samiul Islam", "User", "01689012345", "samiul@gmail.com", "505 Khilgaon, Dhaka", "2024-09-12", "18:30:49", "Update Profile"),
    ]
    for uid, name, role, phone, email, addr, adate, atime, atype in users_data:
        u = User(
            User_ID=uid, Name=name, Role=role, Phone=phone, Email=email, Address=addr,
            Activity_Date=_d(adate), Activity_Time=_t(atime), Activity_Type=atype,
        )
        u.set_password(DEFAULT_PASSWORD)
        db.session.add(u)

    # ---------------- Categories ----------------
    categories_data = [
        (1, "Electronics"), (2, "Clothing"), (3, "Books"), (4, "Jewelry"),
        (5, "Wallets"), (6, "Keys"), (7, "Bags"), (8, "Documents"),
    ]
    for cid, name in categories_data:
        db.session.add(Category(Category_ID=cid, Category_Name=name))

    # ---------------- Locations ----------------
    locations_data = [
        (1, "Sadarghat", "123 Sadarghat, Dhaka", "Near the river port"),
        (2, "New Market", "456 New Market, Dhaka", "Opposite the bus terminal"),
        (3, "Dhaka University", "789 Shahbagh, Dhaka", "Near the central library"),
        (4, "Kamalapur Railway Station", "101 Kamalapur, Dhaka", "Near Platform 1"),
        (5, "Hazrat Shahjalal International Airport", "202 Kurmitola, Dhaka", "Near the baggage area"),
        (6, "Gulshan-2", "303 Gulshan Ave, Dhaka", "Near the commercial district"),
        (7, "Jatiyo Sangsad Bhaban", "404 Sher-e-Bangla Nagar, Dhaka", "Near the parliament building"),
        (8, "Bashundhara City Mall", "505 Panthapath, Dhaka", "Largest shopping mall in Dhaka"),
    ]
    for lid, name, addr, details in locations_data:
        db.session.add(Location(Location_ID=lid, Location_Name=name, Address=addr, Additional_Details=details))

    db.session.flush()

    # ---------------- Items ----------------
    items_data = [
        (1, "Laptop", 1, 1, "Lost", 1, "Black Dell laptop with stickers on the back", "2024-11-23", "Under Review"),
        (2, "Jacket", 2, 2, "Found", 2, "Blue jacket, size L", "2024-09-14", "Claimed"),
        (3, "Book", 3, 3, "Lost", 3, 'Novel titled "The Lost City" in Bengali', "2024-07-19", "Unclaimed"),
        (4, "Gold Ring", 4, 4, "Found", 4, "Gold ring with a diamond, found near the station", "2024-10-30", "Being Processed"),
        (5, "Wallet", 5, 5, "Lost", 5, "Brown leather wallet with ID and cards", "2024-08-05", "Unclaimed"),
        (6, "Car Keys", 6, 6, "Found", 6, "Car keys with a keychain", "2024-06-21", "Under Review"),
        (7, "Handbag", 7, 7, "Lost", 7, "Small black handbag", "2024-05-16", "Completed"),
        (8, "Passport", 8, 8, "Found", 8, "Bangladeshi passport found in the mall", "2024-12-01", "Cancelled"),
    ]
    for iid, name, cat, uid, itype, loc, desc, rdate, status in items_data:
        db.session.add(Item(
            Item_ID=iid, Item_Name=name, Category_ID=cat, User_ID=uid, Item_Type=itype,
            Location_ID=loc, Description=desc, Date_Reported=_d(rdate), Status=status,
        ))

    # ---------------- Transactions ----------------
    transactions_data = [
        (1, 1, "2024-11-22", "13:25:59", "In Process"),
        (2, 2, "2024-08-11", "10:40:35", "Completed"),
        (3, 3, "2024-09-15", "07:22:05", "In Process"),
        (4, 4, "2024-10-02", "17:30:47", "Completed"),
        (5, 5, "2024-06-25", "19:58:16", "In Process"),
        (6, 6, "2024-12-01", "03:12:53", "Cancelled"),
        (7, 7, "2024-07-20", "08:45:09", "Cancelled"),
        (8, 8, "2024-09-30", "21:55:28", "In Process"),
    ]
    for tid, iid, tdate, ttime, status in transactions_data:
        db.session.add(Transaction(Transaction_ID=tid, Item_ID=iid, Transaction_Date=_d(tdate), Transaction_Time=_t(ttime), Status=status))

    # ---------------- Notifications ----------------
    notifications_data = [
        (1, 1, "You have a new message from support.", 0, "2024-11-23", "15:42:03"),
        (2, 2, "Your report has been reviewed.", 1, "2024-09-10", "11:25:48"),
        (3, 3, "Please update your profile.", 0, "2024-08-05", "02:14:59"),
        (4, 4, "New feedback received on your report.", 1, "2024-10-25", "09:38:14"),
        (5, 5, "Item found and awaiting pickup.", 0, "2024-07-17", "23:47:02"),
        (6, 6, "Your request is now in process.", 1, "2024-06-03", "08:59:27"),
        (7, 7, "Reminder: Claim your lost item.", 0, "2024-12-02", "17:56:43"),
        (8, 8, "Action required: Please verify your account.", 1, "2024-05-29", "14:33:12"),
    ]
    for nid, uid, msg, is_read, ndate, ntime in notifications_data:
        db.session.add(Notification(Notification_ID=nid, User_ID=uid, Message=msg, Is_Read=bool(is_read), Notification_Date=_d(ndate), Notification_Time=_t(ntime)))

    # ---------------- Feedback ----------------
    feedback_data = [
        (1, 1, "Great service, fast response time.", 5, "2024-11-18", "12:21:45"),
        (2, 2, "The system is easy to use but needs improvements.", 3, "2024-10-05", "19:34:22"),
        (3, 3, "Had a good experience, thanks for your help.", 4, "2024-07-23", "03:15:59"),
        (4, 4, "Found the website a bit slow.", 2, "2024-09-10", "09:05:47"),
        (5, 5, "Helpful staff and quick resolution.", 5, "2024-08-15", "21:42:13"),
        (6, 6, "The item claim process was simple and fast.", 5, "2024-06-01", "16:59:32"),
        (7, 7, "The website needs more features.", 3, "2024-05-17", "23:47:56"),
        (8, 8, "I would recommend this service to others.", 4, "2024-12-04", "07:09:18"),
    ]
    for fid, uid, text, rating, fdate, ftime in feedback_data:
        db.session.add(Feedback(Feedback_ID=fid, User_ID=uid, Feedback_Text=text, Rating=rating, Feedback_Date=_d(fdate), Feedback_Time=_t(ftime)))

    # ---------------- Reports ----------------
    reports_data = [
        (1, 1, "Issue with Lost Item", "A detailed report regarding the lost item issue at the central location.", "2024-11-23", "05:14:29"),
        (2, 2, "User Feedback Regarding Service", "User submitted feedback regarding their experience with the reporting system.", "2024-09-10", "12:22:11"),
        (3, 3, "Profile Update Issue", "There was an issue when users tried to update their profiles; the changes were not saved.", "2024-07-19", "18:03:47"),
        (4, 4, "Lost Item Verification", "A verification request for the lost item reported at the downtown location.", "2024-10-30", "20:35:59"),
        (5, 5, "Late Response Issue", "The response time for claiming lost items has been significantly delayed, causing user dissatisfaction.", "2024-08-05", "14:09:18"),
        (6, 6, "Feedback Submission Issue", "The feedback form was not accepting entries from some users, creating confusion.", "2024-06-21", "16:57:31"),
        (7, 7, "Transaction Process Delay", "There has been a delay in processing transactions related to lost items.", "2024-05-16", "08:48:03"),
        (8, 8, "System Maintenance", "Scheduled maintenance affecting the lost and found system, with expected downtime of 3 hours.", "2024-12-01", "09:25:42"),
    ]
    for rid, uid, title, desc, rdate, rtime in reports_data:
        db.session.add(Report(Report_ID=rid, User_ID=uid, Report_Title=title, Report_Description=desc, Report_Date=_d(rdate), Report_Time=_t(rtime)))

    # ---------------- Audit Log ----------------
    audit_data = [
        (1, "Login", "User Sohail Rahman logged in", "2023-08-15", "18:20:50"),
        (2, "Logout", "Admin Molla Rashied Hussein logged in.", "2024-03-02", "07:45:30"),
        (3, "Profile Update", "User Aminur Rahman updated profile", "2025-11-28", "13:10:20"),
        (4, "Login", "User Fahim Khan logged in", "2024-06-19", "22:05:40"),
        (5, "Profile Update", "Admin Md. Daudul Islam updated profile.", "2024-01-10", "09:35:10"),
        (6, "Logout", "User Tariq Mahmood logged out", "2023-12-25", "11:50:00"),
        (7, "Login", "Admin Saswata Ghosal logged in.", "2024-07-31", "16:15:20"),
        (8, "Profile Update", "User Samiul Islam updated profile", "2025-09-04", "20:30:10"),
    ]
    for aid, atype, adesc, adate, atime in audit_data:
        db.session.add(AuditLog(Audit_ID=aid, Action_Type=atype, Action_Description=adesc, Action_Date=_d(adate), Action_Time=_t(atime)))

    # ---------------- System Log ----------------
    syslog_data = [
        (1, "Item Report", "User Sohail Rahman reported a lost laptop", 1, "2024-11-25", "03:45:32"),
        (2, "Profile Update", "User Rina Sultana updated their contact information", 2, "2024-10-02", "18:22:01"),
        (3, "Item Claim", "User Aminur Rahman claimed a found jacket", 3, "2024-07-15", "06:03:59"),
        (4, "Transaction Update", "Transaction for lost book was completed", 4, "2024-09-12", "13:57:17"),
        (5, "Report Submission", "User Nusrat Jahan submitted a lost wallet report", 5, "2024-08-20", "21:10:42"),
        (6, "Item Report", "User Tariq Mahmood reported found keys", 6, "2024-06-04", "16:42:18"),
        (7, "Transaction Status Update", "Transaction for found handbag marked as completed", 7, "2024-05-23", "00:30:15"),
        (8, "Item Report", "User Rasheda Begum reported found passport", 8, "2024-12-09", "04:56:47"),
    ]
    for sid, atype, adesc, aby, adate, atime in syslog_data:
        db.session.add(SystemLog(Audit_Trail_ID=sid, Action_Type=atype, Action_Description=adesc, Action_By=aby, Action_Date=_d(adate), Action_Time=_t(atime)))

    # ---------------- Settings ----------------
    settings_data = [
        (1, "EnableNotifications", "true"),
        (2, "WebsiteURL", "https://www.LAFSDB.com"),
        (3, "MaxUploadSize", "200MB"),
        (4, "AllowProfileUpdates", "false"),
        (5, "MaxItemsAllowed", "50"),
        (6, "EnableDarkMode", "true"),
        (7, "SystemMaintenanceDate", "2025-01-01"),
        (8, "NotificationTimeInterval", "30"),
    ]
    for sid, name, value in settings_data:
        db.session.add(Setting(Setting_ID=sid, Setting_Name=name, Setting_Value=value))

    db.session.commit()
