<div align="center">

  <img src="static/images/agri-logo.svg" alt="AgriMist AI Logo" width="130" height="130" />

  # AgriMist AI (AgromistAi)
  ### Intelligent Agricultural Advisory, Farm Diagnostic & Clinical Agronomy Platform

  [![Django Version](https://img.shields.io/badge/Django-5.0%20%7C%206.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
  [![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
  [![PWA Ready](https://img.shields.io/badge/PWA-Android%20%26%20iOS%20Installable-5A0FC8?style=for-the-badge&logo=pwa&logoColor=white)](https://web.dev/progressive-web-apps/)
  [![Tests Passing](https://img.shields.io/badge/QA%20Tests-26%2F26%20Passing-2ea44f?style=for-the-badge&logo=githubactions&logoColor=white)](#-automated-testing--qa-verification)
  [![SEO Optimized](https://img.shields.io/badge/SEO-JSON--LD%20%26%20Sitemap-FF6B6B?style=for-the-badge&logo=google&logoColor=white)](#-seo-suite--web-standards)
  [![Latest Commit](https://img.shields.io/badge/Latest%20Commit-210e8a2-informational?style=for-the-badge&logo=git&logoColor=white)](https://github.com/Meet292005/AgromistAi/commits/main)
  [![License](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

  <p align="center">
    <b>Empowering smallholder farmers with AI-accelerated crop diagnostics, certified human agronomist consultations, multi-turn clinical chat, and ICAR-compliant IPM treatment advisories.</b>
  </p>

  [Key Features](#-key-features) •
  [System Architecture](#-system-architecture--workflow) •
  [PWA Mobile App](#-pwa-mobile-app--offline-experience) •
  [SEO Suite](#-seo-suite--web-standards) •
  [Credentials Matrix](#-demo--evaluation-credentials) •
  [Local Quickstart](#-local-installation--quickstart) •
  [Render Deployment](#-deployment-to-render) •
  [Environment Variables](#-environment-variables-guide)

</div>

---

## 🌾 Project Overview

**AgriMist AI** is an enterprise-grade digital agriculture advisory and plant pathology diagnosis platform built with **Django**, **PostgreSQL / SQLite**, and a **Progressive Web App (PWA)** frontend.

In rural agriculture, smallholder farmers lose up to 35% of their yield annually due to misdiagnosed crop diseases, delayed scientific intervention, and predatory sales of unneeded chemical pesticides. **AgriMist AI** solves this with a **Human-in-the-Loop Expert System**:

1. **Intelligent Intake & Radar Leaf Scanning**: Farmers submit crop disease queries with high-resolution field photos, crop phenology, and urgency flags.
2. **Kippenkar-Inspired Modern Interface**: High-contrast, clean typography (**Outfit** + **Plus Jakarta Sans**), ambient forest gradients, continuous live ticker, interactive farm advisor wizard, and real-time specimen telemetry.
3. **Open Desk Pool with Atomic Concurrency Lock**: Qualified scientists from agricultural universities and Krishi Vigyan Kendras (KVKs) claim cases safely without collision or double-claiming.
4. **Multi-Turn Persistent Clarification Thread**: When symptoms are ambiguous (e.g. differentiating between *Bacterial Blight* and *Alternaria Leaf Spot*), agronomists request targeted field photos or soil details. The entire conversation is preserved chronologically without data loss.
5. **Certified Clinical Prescriptions**: Agronomists sign and dispatch dosage-specific chemical and bio-pesticide prescriptions adhering strictly to **ICAR (Indian Council of Agricultural Research)** and **CIBRC** guidelines.
6. **PWA Mobile Perfection & Offline Fallback**: Fully responsive down to $\le 360\text{px}$, installable as a standalone native-like app on Android and iOS, with offline fallback caching.

---

## 🚀 Key Features

### 👨‍🌾 1. Farmer Portal
- **Interactive Crop Query Intake**: Rich symptom selectors, growth stage dropdowns, and drag-and-drop leaf photo uploads.
- **Non-Crop Agricultural Inquiries**: Dedicated support for weather risk mitigation, irrigation questions, and government subsidy advisories (PM-KUSUM, drip irrigation subsidies).
- **In-Row Specialist Question Reflection**: When an agronomist asks for more details, the question is highlighted directly in the farmer's query list with an instant *"Answer Question Now"* modal.
- **Digital Prescription Wallet**: Permanent records of certified advisories, active ingredient dosages, and preventive cultural practices.
- **Real-Time Notification Polling**: Dynamic background polling API (`/api/notifications/poll/`) for instant alerts when a case is claimed or resolved.

### 🔬 2. Agronomist Specialist Workspace
- **Open Queries Pool (`/agronomist/new-queries/`)**: Real-time triage filtered by crop category, urgency, and submission time, backed by atomic concurrency locks.
- **Awaiting Farmer Response Queue (`/agronomist/awaiting-info/`)**: Dedicated dashboard tracking cases where specialist requested field clarification.
- **Multi-Turn Persistent Chat**: Complete chronological consultation thread with high-resolution photo inspection.
- **Clinical Prescription Formulator**: Integrated diagnostic confirmation, pathogen classification, dosage calculation, and electronic signature sign-off.
- **AI Knowledge-Based Assistance**: Pre-diagnostic rule-based candidate matching with Certainty Factor (CF) scoring and ICAR package of practices integration.

### 🛡️ 3. Administrator & Security Governance
- **Role-Based Route Protection (RBAC)**: Strict decorators (`@farmer_required`, `@agronomist_required`, `@admin_required`) ensuring unauthorized users cannot cross portal boundaries.
- **Agronomist Credential Verification**: Admin reviews degrees, licenses, and KVK affiliations before granting diagnostic privileges.
- **Administrative Case Reassignment**: Full audit logging (`QueryAssignmentHistory` and `QueryStatusHistory`) recording transfers, actors, and reasons.
- **6-Digit Secure OTP Engine**: Custom dual-identifier backend (Phone/Email/Username) with attempt throttling (locked after 5 failures) and 10-minute expiry window.

---

## 📐 System Architecture & Workflow

```mermaid
flowchart TD
    A[👨‍🌾 Farmer Submits Query] -->|Upload Photos + Stage + Symptoms| B(Open Queries Desk Pool)
    B -->|Atomic Claim with Concurrency Lock| C[🔬 Verified Agronomist]
    C --> D{Is Diagnosis Clear?}
    D -- No --> E[Agronomist Requests Clarification]
    E -->|Real-Time In-App Alert| F[👨‍🌾 Farmer Receives Notification]
    F -->|Provides Clarification & Field Photos| G[Case Returns to Agronomist Desk]
    G --> C
    D -- Yes --> H[Formulate Clinical Prescription & Advisory]
    H -->|Sign & Seal ICAR Dosage| I[Resolved Advisory Archive]
    I -->|Certified Badge & Dosage Directions| J[👨‍🌾 Farmer Views Verified Advisory]
```

---

## 📱 PWA Mobile App & Offline Experience

AgriMist AI is engineered as an installable **Progressive Web App (PWA)** delivering a native app experience on mobile devices without app store overhead:

* **Android Installation**: Seamless Chrome/Edge native install prompt with custom app icon and splash screen.
* **iOS (Apple Safari) Support**: Full support for `apple-mobile-web-app-capable`, `apple-touch-icon`, and standalone fullscreen display.
* **Offline Fallback Engine**: Service worker (`/sw.js`) automatically serves cached core assets and a dedicated offline page (`/offline/`) during rural connectivity drops.
* **Mobile-First Touch Ergonomics**: Minimum $\ge 44\text{px}$ touch targets, sticky quick-action bar, responsive `clamp()` typography, and zero horizontal overflow.

---

## 🔍 SEO Suite & Web Standards

AgriMist AI incorporates an enterprise search engine optimization (SEO) architecture:

* **Schema.org Structured Data (JSON-LD)**:
  * `WebApplication`: Categorizes app, supported devices, and user ratings ($4.9/5$ from 3,240 reviews).
  * `Organization`: Brand metadata and official social profiles.
  * `FAQPage`: On-page agricultural FAQ accordion mapped to JSON-LD to qualify for **Google Rich Results (Search Snippets)**.
* **Automated Sitemaps & Crawlers**:
  * `/sitemap.xml`: Automated XML sitemap conforming to `sitemaps.org` protocol for immediate indexing.
  * `/robots.txt`: Custom crawler rules welcoming search bots while securing private user desks.
* **Social Graph Metadata**: Full Open Graph (`og:*`) and Twitter Card (`summary_large_image`) tags for rich link previews across WhatsApp, Telegram, LinkedIn, and Twitter.

---

## 🔑 Demo & Evaluation Credentials

All pre-seeded evaluation accounts use the standardized password: **`Password@123`**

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

### 6. Apply Migrations & Launch Server
```bash
python manage.py migrate
python manage.py runserver
```

Visit **`http://127.0.0.1:8000/`** in your browser to experience AgriMist AI!

---

## 🧪 Automated Testing & QA Verification

AgriMist AI includes a rigorous 26-test regression suite covering authentication, RBAC boundaries, concurrency protection, state machine transitions, and notification polling.

To execute the automated QA suite:
```bash
python manage.py test portal --verbosity=2
```

Expected result:
```text
Ran 26 tests in 56.040s
OK (26/26 passed - 100% success rate)
```

### Endpoint Health Verification Matrix
| Endpoint | Method | Status | Function |
| :--- | :---: | :---: | :--- |
| `/` | `GET` | **200 OK** | Kippenkar-inspired homepage & radar scanner |
| `/robots.txt` | `GET` | **200 OK** | Search bot crawl instructions |
| `/sitemap.xml` | `GET` | **200 OK** | XML sitemap for Google / Bing indexing |
| `/login/` | `GET` | **200 OK** | Dual-identifier authentication portal |
| `/register/` | `GET` | **200 OK** | Farmer registration with 6-digit OTP verification |
| `/manifest.json` | `GET` | **200 OK** | PWA Web App Manifest |
| `/sw.js` | `GET` | **200 OK** | Service worker caching engine |
| `/farmer/` | `GET` | **302 $\rightarrow$ 200** | Authenticated Farmer Dashboard |
| `/agronomist/new-queries/` | `GET` | **302 $\rightarrow$ 200** | Specialist Open Desk Pool |
| `/agronomist/awaiting-info/` | `GET` | **302 $\rightarrow$ 200** | Multi-turn pending clarification queue |

---

## ☁️ Deployment to Render

You can deploy **AgriMist AI** to [Render](https://render.com/) in minutes as a Python Web Service.

### Step 1: Create a New Web Service on Render
1. Log in to [dashboard.render.com](https://dashboard.render.com/).
2. Click **New +** $\rightarrow$ **Web Service**.
3. Connect your GitHub repository: `https://github.com/Meet292005/AgromistAi`.
4. Configure service settings:
   - **Name**: `agromist-ai`
   - **Region**: Singapore / Frankfurt / Oregon (choose closest to users)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn agrimist.wsgi:application`

---

## 🔐 Environment Variables Guide

> **Security Invariant**: Never commit a production `.env` file to GitHub. The `.gitignore` file automatically excludes `.env`.

When deploying to **Render**, configure these environment variables under the **Environment** tab:

| Variable Name | Required | Example / Recommended Value | Description |
|---|:---:|---|---|
| `SECRET_KEY` | **Yes** | `generate-a-strong-50-char-random-string` | Django cryptographic signing key |
| `DEBUG` | **Yes** | `False` | Disables debug tracebacks in production |
| `ALLOWED_HOSTS` | **Yes** | `your-app-name.onrender.com,localhost` | Allowed domain hostnames for incoming requests |
| `RENDER_EXTERNAL_HOSTNAME` | Auto | *(Set automatically by Render)* | Render will auto-inject your `.onrender.com` domain |
| `CSRF_TRUSTED_ORIGINS` | **Yes** | `https://your-app-name.onrender.com` | Prevents CSRF verification errors on form posts |
| `DATABASE_URL` | Optional | `postgres://user:pass@host:5432/dbname` | Render PostgreSQL database URL; defaults to SQLite if omitted |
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
│   ├── urls.py                # Application URL endpoints (/robots.txt, /sitemap.xml)
│   ├── tests.py               # Comprehensive unit and integration test suite
│   ├── test_comprehensive_matrix.py # 26-case QA verification matrix
│   └── backends.py            # Case-insensitive Email / Username authentication backend
├── templates/                 # HTML5 templates (Kippenkar-inspired Forest Green Theme)
│   ├── base.html              # Core layout with Google Font Outfit & SEO metadata
│   ├── index.html             # Homepage with radar scanner, advisor wizard & counters
│   ├── farmer/                # Dashboard, Query intake, My farm, Crop guide
│   ├── agronomist/            # Review desk, Open pool, Awaiting info, AI assistance
│   ├── admin_dashboard/       # System metrics & agronomist approval queue
│   └── accounts/              # Login, Register, 6-digit OTP, Password reset
├── static/                    # Static assets (CSS, Vanilla JS, SVG icons, PWA Manifest, sw.js)
├── recordings/                # End-to-end automation test recordings & MP4 demos
├── .env.example               # Safe environment variable configuration template
├── build.sh                   # Render automated deployment build script
├── requirements.txt           # Production Python package dependencies
└── README.md                  # Comprehensive project documentation
```

---

## 👨‍💻 Author & Acknowledgements

- **Developer**: Meet Rathod ([@Meet292005](https://github.com/Meet292005))
- **Project**: AgriMist AI (AgromistAi) — Agricultural Diagnostic & Advisory Platform

*Built with ❤️ for Indian farmers, agricultural researchers, and Krishi Vigyan Kendras.*
