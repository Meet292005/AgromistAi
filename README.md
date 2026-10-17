<div align="center">

  <img src="static/images/agri-logo.svg" alt="AgriMist AI Logo" width="120" height="120" />

  # AgriMist AI (AgromistAi)
  ### Intelligent Agricultural Advisory & Farm Diagnostic Platform

  [![Django Version](https://img.shields.io/badge/Django-5.0%20%7C%206.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
  [![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
  [![PWA Ready](https://img.shields.io/badge/PWA-Enabled-5A0FC8?style=for-the-badge&logo=pwa&logoColor=white)](https://web.dev/progressive-web-apps/)
  [![Tests Passing](https://img.shields.io/badge/Tests-26%20Passed-2ea44f?style=for-the-badge&logo=githubactions&logoColor=white)](#automated-testing--qa-verification)
  [![License](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

  <p align="center">
    <b>Empowering rural farmers with AI-accelerated crop diagnostics, certified human agronomist consultations, and real-time IPM treatment advisories.</b>
  </p>

  [Key Features](#-key-features) •
  [Architecture & Workflow](#-system-architecture--workflow) •
  [Credentials Matrix](#-demo--evaluation-credentials) •
  [Local Setup](#-local-installation--quickstart) •
  [Render Deployment Guide](#-deployment-to-render) •
  [Environment Variables](#-environment-variables-guide)

</div>

---

## 🌾 Project Overview

**AgriMist AI** is a full-stack digital agriculture and farm extension platform built with **Django**, **PostgreSQL / SQLite**, and a responsive **Progressive Web App (PWA)** frontend.

In rural agriculture, smallholder farmers often face crop loss due to delayed disease identification, over-reliance on chemical retailers, and lack of direct access to certified agricultural scientists. **AgriMist AI** bridges this critical gap through a **Human-in-the-Loop** model:

1. **Intelligent Intake**: Farmers formulate detailed crop issues or general agricultural inquiries with photo capture, crop phenology, and severity ratings.
2. **Open Desk Pool & Concurrency Lock**: Qualified scientists from Krishi Vigyan Kendras (KVKs) and Agricultural Universities discover and claim cases without duplicate collisions.
3. **Multi-Round Diagnostic Clarification**: If symptoms are ambiguous, agronomists request targeted information (e.g. soil moisture, leaf undersides, spray history). The dialogue is preserved chronologically without data loss.
4. **Certified Clinical Prescriptions**: Agronomists sign and dispatch dosage-specific chemical and organic IPM advisories directly to the farmer's mobile dashboard.
5. **Multilingual & Offline-Ready**: Designed for rural 2G/3G conditions with English, Hindi (हिंदी), and Gujarati (ગુજરાતી) support.

---

## 🚀 Key Features

### 👨‍🌾 1. Farmer Portal
- **Interactive Crop Query Intake**: Rich symptom selectors, growth stage indicators, and drag-and-drop leaf photo uploads.
- **Non-Crop Support**: Dedicated support for weather risks, government subsidies (PM-KUSUM, drip subsidies), and soil health inquiries.
- **In-Row Specialist Question Reflection**: When an agronomist asks for more details, the question highlights directly in the farmer's query list with an instant *"Answer Question Now"* modal.
- **Digital Treatment History**: Permanent records of verified advisories, dosage charts, and preventive tips.
- **Real-Time Notification Pop-ups**: Instant polling for case assignments, clarification requests, and resolved prescriptions.

### 🔬 2. Agronomist Specialist Workspace
- **Open Queries Pool**: Filter by crop category, urgency, and date with atomic concurrency locks preventing double claims.
- **Awaiting Farmer Response Queue**: Dedicated tracking of cases waiting on farmer field inputs.
- **Multi-Turn Persistent Chat**: Complete chronological consultation thread with photo inspection.
- **Clinical Prescription Formulator**: Integrated diagnostic confirmation, dosage instructions, and electronic sign-off.
- **AI Diagnostic Copilot Studio**: Pre-diagnostic computer vision scanning (leaf lesion recognition) and IPM suggestion draft generation.

### 🛡️ 3. Administrator & Security Governance
- **Role-Based Access Control (RBAC)**: Strict isolation ensuring farmers cannot access clinical desks and unauthorized users cannot modify cases.
- **Agronomist Credential Verification**: Admin reviews degrees, licenses, and KVK affiliations before enabling case-claiming privileges.
- **Case Reassignment with Audit Log**: Full audit trail (`QueryAssignmentHistory` and `QueryStatusHistory`) logging transfers, reassignments, and timestamps.
- **6-Digit OTP Security**: Attempt throttling (locked after 5 failures) and automatic expiry for registrations and password resets.

---

## 📐 System Architecture & Workflow

```mermaid
flowchart TD
    A[👨‍🌾 Farmer Submits Query] -->|Upload Photos + Stage + Symptoms| B(Open Queries Desk Pool)
    B -->|Atomic Claim with Concurrency Lock| C[🔬 Verified Agronomist]
    C --> D{Is Diagnosis Clear?}
    D -- No --> E[Agronomist Requests More Info]
    E -->|Real-Time In-App Alert| F[👨‍🌾 Farmer Receives Notification]
    F -->|Provides Clarification & Field Photos| G[Case Returns to Agronomist Desk]
    G --> C
    D -- Yes --> H[Formulate Clinical Prescription & Advisory]
    H -->|Sign & Seal| I[Resolved Advisory Archive]
    I -->|Green Badge & Dosage Instructions| J[👨‍🌾 Farmer Views Certified Solution]
```

---

## 🔑 Demo & Evaluation Credentials

All pre-seeded test accounts have the standardized password: **`Password@123`**

| Role | Username / Login | Email | Password | Details & Focus |
|---|---|---|---|---|
| **Verified Agronomist (Lead)** | `dev.meetrathod` | `dev.meetrathod@gmail.com` | `Password@123` | Dr. Meet Rathod — Agronomy & Crop Production |
| **Verified Agronomist (Pathology)** | `dr_hardik_patel` | `dr.hardik.patel@agriuniv.in` | `Password@123` | Dr. Hardik Patel — Plant Pathology & Fungal Diseases |
| **Farmer (Primary)** | `meetrathod0104` | `meetrathod0104@gmail.com` | `Password@123` | Ramesh Rathod — Bhavnagar (Cotton & Tomato cases) |
| **Farmer (Secondary)** | `vikas.farmer` | `vikas.farmer@agrimist.in` | `Password@123` | Vikas Patel — Anand (Bt Cotton cases) |
| **Platform Administrator** | `admin` | `admin@agrimist.in` | `Password@123` | Administrator — Verification desk & Audit logs |

---

## 💻 Local Installation & Quickstart

### 1. Prerequisites
- **Python 3.11+** (or Python 3.12 / 3.14)
- **Git**

### 2. Clone the Repository
```bash
git clone https://github.com/Meet292005/AgromistAi.git
cd AgromistAi
```

### 3. Create and Activate Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Setup Environment Configuration
Create a local `.env` file from the provided `.env.example`:
```bash
# Windows PowerShell
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

### 6. Apply Database Migrations & Run Development Server
```bash
python manage.py migrate
python manage.py runserver
```

Visit **`http://127.0.0.1:8000/`** in your browser to explore AgriMist AI!

---

## 🧪 Automated Testing & QA Verification

AgriMist AI includes a comprehensive 26-test suite covering authentication, role boundaries, concurrency protection, state machine transitions, and notification endpoints.

To run the entire automated verification suite:
```bash
python manage.py test portal --verbosity=2
```

Expected result:
```text
Ran 26 tests in 70.977s
OK
```

---

## ☁️ Deployment to Render

You can easily deploy **AgriMist AI** to [Render](https://render.com/) as a Python Web Service.

### Step 1: Create a New Web Service on Render
1. Log in to [dashboard.render.com](https://dashboard.render.com/).
2. Click **New +** $\rightarrow$ **Web Service**.
3. Connect your GitHub repository: `https://github.com/Meet292005/AgromistAi`.
4. Configure the service settings:
   - **Name**: `agromist-ai` (or your preferred name)
   - **Region**: Singapore / Frankfurt / Oregon (choose closest to your users)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn agrimist.wsgi:application`

---

## 🔐 Environment Variables Guide

> **Security Note**: Never commit the real `.env` file containing secret passwords or API tokens to GitHub. The `.gitignore` file automatically excludes `.env`.

When deploying on **Render**, configure these environment variables under the **Environment** tab:

| Variable Name | Required | Example / Recommended Value | Description |
|---|:---:|---|---|
| `SECRET_KEY` | **Yes** | `generate-a-strong-50-char-random-string` | Django cryptographic signing key |
| `DEBUG` | **Yes** | `False` | Disables verbose debug tracebacks in production |
| `ALLOWED_HOSTS` | **Yes** | `your-app-name.onrender.com,localhost` | Allowed domain hostnames for incoming HTTP requests |
| `RENDER_EXTERNAL_HOSTNAME` | Auto | *(Set automatically by Render)* | Render will auto-inject your `.onrender.com` domain |
| `CSRF_TRUSTED_ORIGINS` | **Yes** | `https://your-app-name.onrender.com` | Prevents CSRF verification errors on form submissions |
| `DATABASE_URL` | Optional | `postgres://user:pass@host:5432/dbname` | If using Render PostgreSQL; defaults to SQLite if omitted |
| `EMAIL_BACKEND` | Optional | `django.core.mail.backends.smtp.EmailBackend` | SMTP delivery backend for 6-digit OTP delivery |
| `EMAIL_HOST` | Optional | `smtp.gmail.com` | SMTP Server Host |
| `EMAIL_PORT` | Optional | `587` | SMTP TLS Port |
| `EMAIL_USE_TLS` | Optional | `True` | Enable TLS encryption |
| `EMAIL_HOST_USER` | Optional | `your-gmail@gmail.com` | Gmail address sending verification OTPs |
| `EMAIL_HOST_PASSWORD` | Optional | `your-16-char-google-app-password` | Google Account App Password (2FA enabled) |
| `DEFAULT_FROM_EMAIL` | Optional | `AgriMist AI <your-gmail@gmail.com>` | Sender display identity |

---

## 📁 Repository Directory Structure

```text
AgromistAi/
├── agrimist/                  # Django project core configuration
│   ├── settings.py            # Environment-aware settings (Whitenoise, Render, DB)
│   ├── urls.py                # Global URL routing
│   └── wsgi.py                # WSGI entrypoint for Gunicorn
├── portal/                    # Main agricultural advisory application
│   ├── models.py              # CropQuery, QueryMessage, FarmerProfile, AgronomistProfile
│   ├── views.py               # Intake, review, claiming, notifications, authentication
│   ├── urls.py                # Application URL endpoints
│   ├── tests.py               # Comprehensive unit and integration test suite
│   ├── test_comprehensive_matrix.py # 26-case QA verification matrix
│   └── backends.py            # Case-insensitive Email / Username authentication backend
├── templates/                 # HTML5 templates (Semantic UI, Forest Green Theme)
│   ├── farmer/                # Dashboard, Query intake, My farm, Crop guide
│   ├── agronomist/            # Review desk, Open pool, Awaiting info, AI assistance
│   ├── admin_dashboard/       # System metrics & agronomist approval queue
│   └── accounts/              # Login, Register, 6-digit OTP, Password reset
├── static/                    # Static assets (CSS, Vanilla JS, SVG icons, PWA Manifest)
├── recordings/                # End-to-end automation test recordings & MP4 demos
├── .env.example               # Safe environment variable configuration template
├── build.sh                   # Render automated deployment build script
├── requirements.txt           # Production Python package dependencies
├── decision.md                # System architectural & technology design decisions
└── README.md                  # Comprehensive project documentation
```

---

## 👨‍💻 Author & Acknowledgements

- **Developer**: Meet Rathod ([@Meet292005](https://github.com/Meet292005))
- **Project**: AgriMist AI (AgromistAi) — Agricultural Diagnostic & Advisory Platform

*Built with ❤️ for Indian farmers and agricultural research communities.*
