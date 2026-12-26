# 🩸 BloodConnect — Blood Bank Management System

A full-stack web application built with **Python (Flask)** and **MySQL** for managing blood bank operations, donor registration, automated Haematology PDF reports, hospital requests, and real-time blood inventory tracking.

---

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [System Architecture](#system-architecture)
- [Database Design](#database-design)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Setup](#environment-setup)
- [Portals & Access](#portals--access)

---

## Overview

**BloodConnect** addresses critical gaps in traditional blood bank operations:

- **Inventory Tracking** — Real-time monitoring of available blood units across all 8 blood groups with automatic shortage alerts.
- **Request Fulfillment** — Streamlined hospital blood request dispatch with urgency handling (`Critical`, `Urgent`, `Routine`).
- **Donor Management & Automated Reports** — Dynamic state/district registration (covering all 36 districts of Maharashtra), automated Gmail welcome notifications, and instant downloadable **Haematology Screening PDF Reports**.

---

## Features

| Module | Description |
| :--- | :--- |
|   Unified Login System | Role-based authentication for Donor, Hospital Staff, Blood Bank Manager, and System Administrator |
| Donor Portal | Register with dynamic location filter, view profile, schedule donations, and download official PDF medical reports |
| Staff Portal | Log new blood donations with generated Bag IDs, monitor storage fridge temperatures, and fulfill pending requests |
| Manager Portal | Executive analytics dashboard with total storage stats, inventory health status, and audit report generation |
| Admin Portal | Verify registered donors, search user records, and manage system accounts |

---

## Tech Stack

- **Frontend:** HTML5, CSS3 (Modular Architecture), Vanilla JavaScript (ScrollSpy & Dynamic Filters)
- **Backend:** Python 3.x, Flask
- **Database:** MySQL (via XAMPP / phpMyAdmin)
- **PDF & Email Services:** `xhtml2pdf`, Python `smtplib` (Gmail SMTP), `python-dotenv`

---

## System Architecture

```text
┌─────────────────────────────────────────────┐
│                  Frontend                   │
│   (HTML5 / Modular CSS3 / Vanilla JS)       │
└────────────────────┬────────────────────────┘
                     │ HTTP Requests (Jinja2)
┌────────────────────▼────────────────────────┐
│           Python Flask Backend              │
│  (Role Auth + PDF Generator + SMTP Mailer)  │
└────────────────────┬────────────────────────┘
                     │ SQL Queries
┌────────────────────▼────────────────────────┐
│             MySQL Database                  │
│             (bloodconnect)                  │
└─────────────────────────────────────────────┘
```

---

## Database Design

The system uses a relational MySQL schema (`bloodconnect`) with the following core tables:

- **`records`** — `id`, `full_name`, `role`, `phone`, `email`, `password`, `blood_group`, `state`, `district`, `status`
- **`donations`** — `id`, `donor_id`, `donation_date`, `center_name`, `status`
- **`hospital_requests`** — `id`, `hospital_name`, `patient_name`, `blood_group`, `units`, `urgency`, `status`
- **`blood_inventory`** — `blood_group` (Primary Key), `units`

### Key Relationships
```text
Donor (records) ──── (1:N) ────> Donations (donations)
Hospital Request ─── (N:1) ────> Blood Inventory (blood_inventory)
```

---

## Project Structure

```text
BloodConnect_New/
├── BloodConnectProject/
│   ├── static/
│   │   ├── css/
│   │   │   ├── admin.css               # System Administrator dashboard styles
│   │   │   ├── donor.css               # Donor registration & dashboard styles
│   │   │   ├── login.css               # Unified role-based login portal styles
│   │   │   ├── manager.css             # Blood Bank Manager analytics styles
│   │   │   ├── staff.css               # Hospital Staff portal styles
│   │   │   └── style.css               # Global landing page & ScrollSpy navbar styles
│   │   └── js/
│   │       ├── admin.js                # Admin live table search & verification scripts
│   │       ├── donor.js                # India states & 36 Maharashtra districts filter + tabs
│   │       ├── login.js                # Role placeholder switcher & password toggle
│   │       ├── manager.js              # Manager analytics tabs & report generator
│   │       └── staff.js                # Staff portal tabs & storage temp alerts
│   ├── templates/
│   │   ├── admin.html                  # System Administrator dashboard template
│   │   ├── base.html                   # Master layout with sticky ScrollSpy navbar & footer
│   │   ├── donor.html                  # Donor registration form with location filter
│   │   ├── donor_dashboard.html        # Donor profile, PDF report & appointment portal
│   │   ├── index.html                  # Main landing page (Hero, About, FAQ, Contact)
│   │   ├── login.html                  # Unified login portal for all 4 roles
│   │   ├── manager_dashboard.html      # Blood Bank Manager executive analytics portal
│   │   └── staff_dashboard.html        # Hospital Staff donation & fulfillment portal
│   ├── app.py                          # Main Flask backend, routes, SMTP mailer & PDF generator
│   ├── bloodconnect.sql                # Exported MySQL database schema
│   ├── requirements.txt                # Python dependencies (Flask, mysql-connector, xhtml2pdf)
│   └── .env                            # Local Gmail SMTP credentials (ignored by Git)
├── project report.pdf                  # College project documentation report
├── .gitignore                          # Excludes .env and __pycache__ from GitHub
└── README.md                           # Complete project documentation & setup guide
```


---

## Getting Started

### Prerequisites
- **Python** >= 3.10
- **MySQL** >= 5.7 / MariaDB (via **XAMPP** Control Panel)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com
cd bloodConnect/BloodConnectProject

# 2. Install Python dependencies
py -m pip install -r requirements.txt

# 3. Start XAMPP (Apache & MySQL)
#    Create a database named 'bloodconnect' in phpMyAdmin (or import bloodconnect.sql)

# 4. Run the Flask server
py app.py
#    Visit: http://127.0.0
```

---

## Environment Setup

Create a `.env` file inside `BloodConnectProject/` and add your Gmail SMTP credentials for automated donor welcome emails:

```env
MAIL_EMAIL=your_email@gmail.com
MAIL_PASSWORD=your_16_letter_google_app_password
```
> ⚠️ **Note:** Never commit your `.env` file to GitHub. It is already listed in `.gitignore`.

---

## Portals & Access

| Portal | URL Path | Role | Demo Credentials |
| :--- | :--- | :--- | :--- |
| **Landing Page** | `/` | Public | Open Access |
| **Donor Registration** | `/donor` | Public | Self-Registration |
| **Login Portal** | `/login` | All Roles | Unified Role Selector |
| **Donor Dashboard** | `/donor/dashboard` | Donor | *Registered Email & Password* |
| **Hospital Staff Portal** | `/staff/dashboard` | Hospital Staff | `staff01` / `Staff@123` |
| **Manager Portal** | `/manager/dashboard` | Blood Bank Manager | `manager01` / `Manager@123` |
| **Admin Portal** | `/admin/dashboard` | System Administrator | `priyankabamne08` / `Admin@123` |
