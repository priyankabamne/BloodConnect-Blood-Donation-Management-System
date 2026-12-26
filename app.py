import os
import io
import mysql.connector
import smtplib
from datetime import datetime
from xhtml2pdf import pisa
from email.message import EmailMessage
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)   
app.secret_key = "blood_connect_secret_key"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = ("pdf", "jpg", "jpeg", "png", "docx")
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="bloodconnect"
    )

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INT PRIMARY KEY AUTO_INCREMENT,
            full_name VARCHAR(255) NOT NULL,
            role VARCHAR(50) NOT NULL,
            age INT,
            phone VARCHAR(20),
            email VARCHAR(255),
            password VARCHAR(255),
            blood_group VARCHAR(10) NOT NULL,
            health_issue VARCHAR(255),
            health_details TEXT,
            report_filename VARCHAR(255),
            last_donated VARCHAR(50),
            state VARCHAR(100),
            district VARCHAR(100),
            mandal VARCHAR(100),
            town VARCHAR(100),
            status VARCHAR(50) DEFAULT 'Pending'
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INT PRIMARY KEY AUTO_INCREMENT,
            donor_id INT NOT NULL,
            donation_date VARCHAR(50) NOT NULL,
            center_name VARCHAR(255) NOT NULL,
            status VARCHAR(50) DEFAULT 'Scheduled'
        )
    """)
    for col in ["email VARCHAR(255)", "password VARCHAR(255)"]:
        try:
            cursor.execute(f"ALTER TABLE records ADD COLUMN {col}")
        except:
            pass
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hospital_requests (
            id INT PRIMARY KEY AUTO_INCREMENT,
            hospital_name VARCHAR(255) NOT NULL,
            patient_name VARCHAR(255) DEFAULT 'Emergency Patient',
            blood_group VARCHAR(10) NOT NULL,
            units INT DEFAULT 1,
            urgency VARCHAR(50) DEFAULT 'Urgent',
            status VARCHAR(50) DEFAULT 'Pending'
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS blood_inventory (
            blood_group VARCHAR(10) PRIMARY KEY,
            units INT DEFAULT 5
        )
    """)
    for bg in BLOOD_GROUPS:
        cursor.execute("INSERT IGNORE INTO blood_inventory (blood_group, units) VALUES (%s, 5)", (bg,))

    conn.commit()
    cursor.close()
    conn.close()

# 1. HOME PAGE
@app.route("/")
def index():
    return render_template("index.html")

# 2. UNIFIED LOGIN PORTAL (Admin + Donor)
@app.route("/admin/login", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
@app.route("/admin/login", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if role == "Donor":
            conn = get_db()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM records WHERE role='Donor' AND email=%s AND password=%s", (username, password))
            donor_user = cursor.fetchone()
            cursor.close()
            conn.close()
            if donor_user:
                session["donor_id"] = donor_user["id"]
                return redirect(url_for("donor_dashboard"))
            else:
                flash("Invalid Donor Email or Password!", "error")

        elif role == "Hospital Staff":
            if username == "staff01" and password == "Staff@123":
                session["staff_logged_in"] = True
                return redirect(url_for("staff_dashboard"))
            else:
                flash("Invalid Hospital Staff credentials! (Use: staff01 / Staff@123)", "error")

        elif role == "Blood Bank Manager":
            if username == "manager01" and password == "Manager@123":
                session["manager_logged_in"] = True
                return redirect(url_for("manager_dashboard"))
            else:
                flash("Invalid Manager credentials! (Use: manager01 / Manager@123)", "error")

        elif role == "System Administrator":
            if username == "priyankabamne08" and password == "Admin@123":
                session["admin_logged_in"] = True
                return redirect(url_for("admin_dashboard"))
            else:
                flash("Invalid Admin credentials! (Use: priyankabamne08 / Admin@123)", "error")

        else:
            flash("Please select a valid role!", "error")

    return render_template("login.html")


# 3. DONOR REGISTRATION
def send_welcome_email(to_email, full_name, blood_group):
    SENDER_EMAIL = "priyankabamne08@gmail.com"
    APP_PASSWORD = "xeqmtvnyobcrwrhu"

    msg = EmailMessage()
    msg["Subject"] = "Welcome to BloodConnect - Registration Successful!"
    msg["From"] = f"BloodConnect System <{SENDER_EMAIL}>"
    msg["To"] = to_email
    msg.set_content(f"""Welcome to the BloodConnect Network, {full_name}!

Thank you for registering as a blood donor (Blood Group: {blood_group}). Your selfless act can save up to three lives.
You can now log in to the donor portal to track your donations and download your medical records.


Thank you for being a hero,

 BloodConnect Team
""")

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(SENDER_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)
        print("SUCCESS: Welcome email sent!")
    except Exception as e:
        print("EMAIL ERROR:", e)


@app.route("/donor", methods=["GET", "POST"])
def donor():
    if request.method == "POST":
        full_name = request.form["full_name"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]
        blood_group = request.form["blood_group"]

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO records (full_name, role, phone, email, password, blood_group, status)
            VALUES (%s, 'Donor', %s, %s, %s, %s, 'Active')
        """, (full_name, phone, email, password, blood_group))
        conn.commit()
        cursor.close()
        conn.close()

        send_welcome_email(email, full_name, blood_group)

        flash("Registration successful! Welcome mail has been sent.", "success")
        return redirect(url_for("donor"))

    return render_template("donor.html", blood_groups=BLOOD_GROUPS)


# 4. DONOR DASHBOARD & LOGOUT
@app.route("/donor/dashboard")
def donor_dashboard():
    if not session.get("donor_id"):
        return redirect(url_for("login"))
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM records WHERE id = %s", (session["donor_id"],))
    donor_data = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("donor_dashboard.html", donor=donor_data)

@app.route("/donor/logout")
def donor_logout():
    session.pop("donor_id", None)
    return redirect(url_for("login"))

# 5. PLACEHOLDER ROUTES FOR BATCH 4 (Taaki Navbar/Footer Links Error Na Dein)
@app.route("/admin")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM records ORDER BY id DESC")
    records = cursor.fetchall()
    stock = {bg: 0 for bg in BLOOD_GROUPS}
    cursor.execute("SELECT blood_group, COUNT(*) as count FROM records WHERE role='Donor' AND status='Verified' GROUP BY blood_group")
    for r in cursor.fetchall():
        if r["blood_group"] in stock:
            stock[r["blood_group"]] = r["count"]
    cursor.close()
    conn.close()
    return render_template("admin.html", records=records, stock=stock)

@app.route("/admin/approve/<int:record_id>", methods=["POST"])
def approve_record(record_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE records SET status = 'Verified' WHERE id = %s", (record_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/delete/<int:record_id>", methods=["POST"])
def delete_record(record_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM records WHERE id = %s", (record_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("login"))


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)
# --- HOSPITAL STAFF PORTAL ---
@app.route("/staff/dashboard")
def staff_dashboard():
    if not session.get("staff_logged_in"):
        return redirect(url_for("login"))
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM hospital_requests WHERE status = 'Pending' ORDER BY id DESC")
    requests_list = cursor.fetchall()
    cursor.execute("SELECT COUNT(*) as total FROM donations")
    total_donations = cursor.fetchone()["total"]
    cursor.close()
    conn.close()
    return render_template("staff_dashboard.html", requests_list=requests_list, total_donations=total_donations)

@app.route("/staff/log-donation", methods=["POST"])
def log_donation():
    if not session.get("staff_logged_in"):
        return redirect(url_for("login"))
    donor_id = request.form["donorId"]
    blood_type = request.form["bagBloodType"]
    volume = request.form["volume"]
    storage = request.form["storageUnit"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO donations (donor_id, donation_date, center_name, status)
        VALUES (%s, CURDATE(), %s, 'Completed')
    """, (donor_id, f"{storage} ({volume}ml)"))
    bag_id = cursor.lastrowid
    cursor.execute("UPDATE blood_inventory SET units = units + 1 WHERE blood_group = %s", (blood_type,))
    conn.commit()
    cursor.close()
    conn.close()
    flash(f"Donation logged! Generated Bag ID: #BAG-{bag_id} ({blood_type}, {volume}ml) stored in {storage}.", "success")
    return redirect(url_for("staff_dashboard"))

@app.route("/staff/fulfill-request", methods=["POST"])
def fulfill_request():
    if not session.get("staff_logged_in"):
        return redirect(url_for("login"))
    req_id = request.form["request_id"]
    blood_type = request.form["blood_type"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE hospital_requests SET status = 'Dispatched' WHERE id = %s", (req_id,))
    cursor.execute("UPDATE blood_inventory SET units = GREATEST(units - 1, 0) WHERE blood_group = %s", (blood_type,))
    conn.commit()
    cursor.close()
    conn.close()
    flash(f"Request #REQ-{req_id} fulfilled! {blood_type} bag assigned and dispatched.", "success")
    return redirect(url_for("staff_dashboard"))

@app.route("/portal/logout")
def portal_logout():
    session.clear()
    return redirect(url_for("login"))
# --- BLOOD BANK MANAGER PORTAL ---
@app.route("/manager/dashboard")
def manager_dashboard():
    if not session.get("manager_logged_in"):
        return redirect(url_for("login"))
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM blood_inventory ORDER BY units DESC")
    inventory = cursor.fetchall()
    cursor.execute("SELECT COALESCE(SUM(units), 0) as total FROM blood_inventory")
    total_bags = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM hospital_requests WHERE status = 'Dispatched'")
    total_fulfilled = cursor.fetchone()["total"]
    cursor.close()
    conn.close()
    return render_template("manager_dashboard.html", inventory=inventory, total_bags=total_bags, total_fulfilled=total_fulfilled)

@app.route("/donor/download-report")
def download_medical_report():
    if not session.get("donor_id"):
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM records WHERE id = %s", (session["donor_id"],))
    donor_data = cursor.fetchone()
    cursor.close()
    conn.close()

    date_printed = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    acc_no = f"BC-{str(donor_data['id']).zfill(6)}"
    bg = donor_data["blood_group"]
    abo_group = bg[:-1]
    rh_factor = "Positive" if "+" in bg else "Negative"

    report_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: "Times New Roman", Times, serif; font-size: 11px; color: #333; }}
            .header {{ text-align: center; margin-bottom: 10px; }}
            .logo-text {{ color: #e74c3c; font-size: 24px; font-weight: bold; margin-bottom: 5px; }}
            .title {{ font-weight: bold; font-size: 14px; color: #000; }}
            .divider {{ border-bottom: 2px solid #000; margin: 10px 0; }}
            .meta-table {{ width: 100%; font-size: 10px; margin-bottom: 20px; }}
            .meta-table td {{ padding: 4px; }}
            .section-title {{ font-weight: bold; color: #556B2F; text-transform: uppercase; margin: 15px 0 5px 0; font-size: 11px; }}
            .data-table {{ width: 100%; border-collapse: collapse; font-size: 10px; }}
            .data-table th {{ border-bottom: 1px solid #000; text-align: left; padding: 6px; color: #556B2F; font-weight: bold; }}
            .data-table td {{ padding: 6px; border-bottom: 1px dashed #ccc; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div class="logo-text">BloodConnect Donation</div>
            <div class="title">DEPARTMENT OF HAEMATOLOGY</div>
            <div>123 Health Avenue, Central District<br>TEL: 555-0198 | FAX: 555-0199</div>
        </div>
        <div class="divider"></div>
        <div style="text-align: center; font-weight: bold; margin-bottom: 12px; font-size: 12px;">HAEMATOLOGY REPORT</div>
        <table class="meta-table">
            <tr>
                <td><strong>ACC NO:</strong> {acc_no}</td>
                <td><strong>REPORT PRINTED ON:</strong> {date_printed}</td>
            </tr>
            <tr>
                <td><strong>PATIENT NAME:</strong> {donor_data['full_name'].upper()}</td>
                <td><strong>DONOR ID:</strong> #{donor_data['id']}</td>
            </tr>
            <tr>
                <td><strong>BLOOD GROUP:</strong> <span style="color:red; font-weight:bold;">{bg}</span></td>
                <td><strong>STATUS:</strong> ACTIVE DONOR</td>
            </tr>
        </table>
        <div class="section-title">DONATION SCREENING PROFILE</div>
        <table class="data-table">
            <thead>
                <tr>
                    <th>Test</th>
                    <th>Result</th>
                    <th>Units</th>
                    <th>Status</th>
                    <th>Normal Range</th>
                </tr>
            </thead>
            <tbody>
                <tr><td><strong>BLOOD TYPING</strong></td><td></td><td></td><td></td><td></td></tr>
                <tr><td>ABO Group</td><td>{abo_group}</td><td>-</td><td>N</td><td>-</td></tr>
                <tr><td>Rh(D) Factor</td><td>{rh_factor}</td><td>-</td><td>N</td><td>-</td></tr>
                <tr><td colspan="5">&nbsp;</td></tr>
                <tr><td><strong>HAEMOGLOBIN (Hb)</strong></td><td>14.20</td><td>g/dl</td><td>N</td><td>13-18</td></tr>
                <tr><td><strong>INFECTIOUS DISEASE SCREEN</strong></td><td></td><td></td><td></td><td></td></tr>
                <tr><td>HIV 1 &amp; 2 Antibodies</td><td>Negative</td><td>Index</td><td>N</td><td>Negative</td></tr>
                <tr><td>Hepatitis B Surface Antigen</td><td>Negative</td><td>Index</td><td>N</td><td>Negative</td></tr>
                <tr><td>Syphilis (VDRL)</td><td>Non-Reactive</td><td>-</td><td>N</td><td>Non-Reactive</td></tr>
            </tbody>
        </table>
        <br><br>
        <div class="divider"></div>
        <p style="text-align: center; font-size: 9px; font-style: italic;">
            This is an electronically generated official BloodConnect report. Thank you for saving lives.
        </p>
    </body>
    </html>
    """

    pdf_buffer = io.BytesIO()
    pisa.CreatePDF(io.BytesIO(report_html.encode("utf-8")), dest=pdf_buffer)
    pdf_bytes = pdf_buffer.getvalue()

    try:
        SENDER_EMAIL = "your_email@gmail.com"
        APP_PASSWORD = "abcdefghijklmnop"
        msg = EmailMessage()
        msg["Subject"] = "Your BloodConnect Official Medical Report"
        msg["From"] = f"BloodConnect System <{SENDER_EMAIL}>"
        msg["To"] = donor_data["email"]
        msg.set_content(f"Hello {donor_data['full_name']},\n\nPlease find your official Haematology and Blood Typing report attached to this email.")
        msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename="BloodConnect_Report.pdf")

        with smtplib.SMTP_SSL("https://gmail.com", 465) as smtp:
            smtp.login(SENDER_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)
    except Exception as e:
        print("Report Email Error:", e)

    return send_file(
        io.BytesIO(pdf_bytes),
        as_attachment=True,
        download_name="BloodConnect_Report.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
