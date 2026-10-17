# AgriMist AI - Architecture & Design Decisions (`decision.md`)

This document records the foundational architectural decisions, technology stack choices, security protocols, and recent portal enhancements for the **AgriMist AI Agronomist & Agricultural Advisory Platform**.

---

## 1. Executive Summary

AgriMist is designed to bridge the gap between rural farmers, certified agricultural scientists (agronomists), and artificial intelligence models. The platform provides:
1. **Instant Crop Disease Diagnostics & AI Advisory**
2. **Human-in-the-Loop Consultation with Verified Agronomists**
3. **Structured Digital Farm Records & Treatment History**
4. **Multilingual, Low-Bandwidth Rural Accessibility**

---

## 2. Technology Stack & Language Choices

### 2.1 Backend Language & Framework: Python & Django
* **Why Python?**
  - **AI / ML Native Ecosystem**: Python is the lingua franca of Artificial Intelligence. Machine Learning models (Computer Vision for leaf lesion detection with OpenCV/YOLO/ResNet, Google Gemini multimodal APIs, LangChain, LlamaIndex, and PyTorch) can be imported and executed directly in the same backend runtime without cross-language serialization bottlenecks.
  - **Rich Agricultural Libraries**: Integrates easily with climate and weather APIs, geospatial data (`geopy`, `shapely`), and image processing pipelines (`Pillow`).

* **Why Django?**
  - **Built-in Security & Reliability**: Django provides production-grade CSRF protection, secure password hashing (PBKDF2/SHA256), session management, and SQL injection protection out-of-the-box.
  - **Powerful Object-Relational Mapper (ORM)**: Clean, database-agnostic modeling that allows seamless transitioning between SQLite in development and PostgreSQL in production.
  - **Scalable Role Management**: Effortlessly accommodates multiple user types (Farmers, Agronomists, University Admins) through custom profiles linked to `django.contrib.auth.models.User`.

---

### 2.2 Frontend Strategy: Django SSR + Vanilla JS + Bootstrap 5
* **Why Server-Side Rendering (SSR) over heavy SPA frameworks (React/Next.js/Angular)?**
  - **Rural Low-Bandwidth Reality**: Indian farmers frequently access web applications in 2G/3G/intermittent 4G rural areas on entry-level Android devices. Heavy client-side JavaScript hydration causes long white screens and high data consumption. Django SSR delivers lightweight, pre-rendered HTML in under a second.
  - **Progressive Web App (PWA) Compatibility**: Equipped with a Service Worker (`sw.js`) and Web App Manifest (`manifest.json`) for 1-tap installation on Android home screens and offline fallbacks (`offline.html`).
  - **Clean Vanilla JavaScript**: Lightweight, dependency-free interactive widgets (drag-and-drop image previews, dynamic crop pills, countdown timers, password visibility toggles).

---

### 2.3 Localization & Language Strategy (Multilingual Architecture)
* **Code & Base UI**: English is used for all codebases, variable names, database schemas, and default templates to ensure universal maintainability.
* **Farmer Interface**: Embedded with a lightweight internationalization system (`data-i18n` attributes mapped to dynamic regional language dictionaries):
  - **Hindi (हिंदी)**: Primary northern and central agricultural belt.
  - **Gujarati (ગુજરાતી)** & **Marathi (मराठी)**: Western agricultural zones (KVKs, Anand & Junagadh Universities).
  - **Punjabi (ਪੰਜਾਬੀ)** & **Telugu (తెలుగు)**: Wheat and cotton/chili farming regions.
* **Elder-Friendly Typography**: Generous touch targets ($\ge 44\text{px}$), high-contrast badges, and descriptive iconography ensure accessibility for elderly farmers.

---

### 2.4 Database Architecture: SQLite to PostgreSQL (+ `pgvector`)
* **Current Phase (Local Development & Testing)**:
  - **Engine**: SQLite (`db.sqlite3`).
  - **Rationale**: Zero external daemon setup required; instant local testing of registrations, OTP verifications, and crop inquiries.
* **Production & AI Scaling Phase**:
  - **Engine**: **PostgreSQL** with the **`pgvector`** extension (e.g., Supabase / AWS RDS / Neon).
  - **Rationale**:
    1. **Vector Embeddings for RAG**: Allows storing high-dimensional vector embeddings for ICAR agronomy manuals and plant pathology papers inside the relational database.
    2. **JSONB Inference Storage**: Stores bounding box coordinates, model confidence scores, and detection heatmaps directly in `models.JSONField`.
  - **Zero Code Refactoring**: Switching from SQLite to PostgreSQL only requires updating `DATABASE_URL` in `.env`.

---

## 3. Authentication & Security Decisions

### 3.1 Email & Password with Case-Insensitive Lookup
- Implemented `EmailOrUsernameBackend` (`portal/backends.py`) allowing farmers and agronomists to sign in using their registered email or username/mobile.
- Accounts are created in an inactive state (`is_active=False`) until OTP verification is completed.

### 3.2 Two-Step OTP Verification Flow
- **Model**: `OTPVerification` (`portal/models.py`) tracks:
  - 6-digit numeric verification code.
  - 10-minute expiry timestamp.
  - Target contact (Email) and purpose (`registration` or `password_reset`).
  - Attempt counter (locked after 5 failed attempts).
  - Single-use flag (`is_used=True`).
- **Branded HTML Delivery**: `portal/email_service.py` formats responsive HTML emails sent via Gmail SMTP (`smtp.gmail.com:587`) using TLS encryption.

### 3.3 Password Reset Pipeline
- Direct 3-step recovery:
  1. `/forgot-password/`: User enters registered email $\rightarrow$ 6-digit recovery OTP dispatched.
  2. `/verify-otp/`: Validates the code.
  3. `/reset-password/`: Sets and confirms a new password, hashes it via Django, and invalidates the session.

---

## 4. Redesign of the "Ask a Question" (Crop Advisory Intake) Portal

### 4.1 Deficiencies in the Previous Mockup
The previous implementation had severe limitations:
1. **Childish & Unrealistic Visuals**: Cartoonish 3-step wizard with oversized pre-selected cards and hardcoded dummy text (*"Leaves are yellow"*, *"Spots on lower branches"*).
2. **Blocked Submission**: JavaScript intercepted form submission with `e.preventDefault()`, preventing any data from reaching the server.
3. **Hardcoded Redirection**: Submissions were fake and always redirected to a static demo question (`AGR-2026-089`).
4. **Missing Agronomic Context**: Lacked essential fields required by agricultural scientists (crop variety, growth phenology, chemical spray history, urgency, and real photo capture).

### 4.2 Comprehensive Crop-Focused Enhancements Made
The intake portal was completely rebuilt in `templates/farmer/submit_query.html` and `portal/views.py`:

```mermaid
flowchart TD
    A[Farmer Opens Ask Crop Question] --> B[Select Crop & Variety / Stage]
    B --> C[Specify Symptoms & Plant Parts]
    C --> D[Log Chemical / Spray History in last 15 days]
    D --> E[Upload Real Leaf / Plant Photo]
    E --> F[Submit Inquiry POST]
    F --> G[Generate Unique Query ID: AGR-2026-XXX]
    G --> H[Save to SQLite / Postgres Database]
    H --> I[Live Redirect to Query Detail & Timeline]
    H --> J[Displays in Farmer 'My Queries' & Agronomist Review Queue]
```

#### Key Fields Added & Why:
| Field | Agronomic Justification |
| :--- | :--- |
| **Common Crop Selector** | Provides 12 primary Indian crops (`Cotton (Bt)`, `Wheat`, `Paddy Rice`, `Tomato`, `Sugarcane`, `Soybean`, `Maize`, `Potato`, `Onion`, `Chili`, `Groundnut`, `Mustard`) + dynamic custom "Other Crop" input. |
| **Crop Variety / Hybrid** | Essential for agronomists to determine genetic disease resistance (e.g. Bollgard II Bt-Cotton vs. Desi Cotton). |
| **Growth Stage (Phenology)** | Crop vulnerability varies dramatically between Seedling, Flowering, and Fruit/Boll formation. |
| **Issue Category & Affected Parts** | Distinguishes between foliar fungal pathogens, sucking insect pests, nutrient chlorosis, and root rot. |
| **Previous Treatments (15 Days)** | **Critical**: Informs agronomists what chemicals have already been sprayed to prevent chemical toxicity and address pesticide resistance. |
| **Severity & Field Spread** | Categorized into *Low (<5%)*, *Moderate (5-25%)*, and *Urgent (>25%)* to prioritize emergency blight or pest outbreaks. |
| **Real Photo Upload & Preview** | Client-side image rendering with remove option; uploaded file saved to `media/crop_queries/` for visual AI diagnostic inspection. |
| **Database Persistence** | Submissions generate a real `CropQuery` record with an official `AGR-2026-XXX` identifier, dynamic status timeline, and immediate visibility in "My Queries". |

### 4.3 Evolution to Streamlined Text-Based Crop Inquiries
In response to operational field testing, the inquiry process has been streamlined into a **pure text-based, crop-focused consultation**:
- **Why Text-Based?**
  - Farmers often have quick questions regarding spray dosages, fertilizer scheduling, seed varieties, or leaf discoloration that do not require capturing or uploading heavy images.
  - Text queries consume zero data overhead, submit instantaneously even on 2G edge networks, and give farmers complete freedom to ask questions naturally in their own words (or using quick one-click symptom suggestions).
- **Core Components**:
  1. **Crop Selection**: Instant 1-click pills for major Indian crops (`Cotton`, `Wheat`, `Paddy Rice`, `Tomato`, `Sugarcane`, etc.) + Custom Crop text.
  2. **Question Headline & Detail Textarea**: Space for the farmer to type symptoms, timeline, and questions.
  3. **Quick Suggestion Chips**: 1-click symptom tags that append common agricultural phrasing into the question.
  4. **Optional Text Context**: Variety, Growth Stage, Previous Sprays, Location.

---

## 5. Database File Location & Data Storage Details

### 5.1 Exact Database File Location
All user accounts, farmer profiles, agronomist profiles, OTP codes, and crop questions are stored in a single, self-contained SQLite database file:

* **Full Absolute Path on Disk**:
  ```
  C:\AgrimistAi\db.sqlite3
  ```

### 5.2 Key Tables Inside `db.sqlite3`
| Table Name | Contents Stored |
| :--- | :--- |
| **`portal_cropquery`** | All farmer crop questions (`query_id`, `crop_name`, `crop_variety`, `growth_stage`, `title`, `description`, `previous_treatments`, `status`, `location`, `created_at`). |
| **`auth_user`** | User credentials (`email`, `username`, hashed `password`, `first_name`, `last_name`, `is_active`). |
| **`portal_farmerprofile`** | Farmer-specific details (`mobile`, `state`, `district`, `primary_crops`, `preferred_language`). |
| **`portal_agronomistprofile`** | Agronomist credentials (`qualification`, `specialization`, `experience_years`, `organization`, `is_verified`). |
| **`portal_otpverification`** | 6-digit OTP codes, purpose (`registration` / `password_reset`), `expires_at`, and `is_used` state. |
| **`portal_aidiseasediagnosis`** | AI model diagnostics, confidence scores, detected disease names, bounding boxes. |
| **`portal_aichatsession` / `portal_aichatmessage`** | AI Agronomist conversational chat logs and reference citations. |

---

## 6. Google Cloud & AI Credentials Configuration (`.env`)

All third-party credentials, API keys, and sensitive secrets are centralized in `.env`, which is strictly excluded from version control via `.gitignore`:

```ini
# ==========================================
# AgriMist Environment Configuration
# ==========================================

SECRET_KEY=django-insecure-nq8t4#bv!u%d92)yk7hcva(g^(_ubqc4aa5!p&jkh925!4sx38
DEBUG=True
ALLOWED_HOSTS=*

# SMTP Email Configuration (Gmail)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=agrimistai@gmail.com
EMAIL_HOST_PASSWORD=dauzzwigxyizrevc
DEFAULT_FROM_EMAIL=AgriMist AI <agrimistai@gmail.com>

# Database Configuration
DATABASE_URL=sqlite:///db.sqlite3

# ==========================================
# Google Cloud & AI Model Credentials
# (Gemini API, Google Vision, Vertex AI)
# ==========================================
GEMINI_API_KEY=
GOOGLE_API_KEY=
GOOGLE_APPLICATION_CREDENTIALS=
```

---

## 7. Dynamic Data Migration & Farmer Portal Upgrades

### 7.1 Elimination of Mock Data (`DEMO_QUERIES = []`)
- **Clean Slate**: Replaced the hardcoded `DEMO_QUERIES` list in `portal/views.py` with an empty list (`DEMO_QUERIES = []`).
- **100% Database Driven**: `farmer_dashboard`, `my_queries`, and `query_detail` now load exclusively from the `CropQuery` table in SQLite (`db.sqlite3`).
- **Empty States**: Added welcoming empty-state blocks with one-click "Ask Your First Question" action prompts when a farmer has not yet created any inquiries.

### 7.2 Expansion Beyond Crops (Non-Crop & General Farm Topics)
- Farmers can now ask questions outside of crops, including:
  1. **Soil Health & Fertilizers** 🧪
  2. **Irrigation & Water Management** 💧
  3. **Insects & Pest Control** 🐛
  4. **Weather & Climate Risks** 🌦️
  5. **Farm Equipment & Machinery** 🚜
  6. **Government Schemes & Subsidies** 🏛️
  7. **General Farming & Outside Topics** ✍️
- Custom topic input allows typing any specific subject name (e.g. *"Solar Borewell Pump Subsidy"*, *"Drip System Pipe Clogging"*).

### 7.3 Dedicated Question Title & Details Architecture
- Separated input fields:
  - **Question Title**: One-line summary for agronomists and query history listings.
  - **Question Details & Voice Box**: Full description of symptoms, field conditions, and observations.
- **Intelligent Auto-Sync**: If the farmer only speaks or clicks a common question without typing a title, the system automatically uses the first sentence as the title.

### 7.4 Speech-to-Text Voice Recognition Engineering
- **Continuous Listening**: Set `continuous = true` so natural pauses do not terminate dictation prematurely.
- **Transcript Accumulation**: Fixed previous overwrite bug by accumulating `isFinal` and `interimResults` alongside existing textarea text.
- **Regional Languages**: Added language switcher supporting `en-IN` (English India), `hi-IN` (Hindi), `gu-IN` (Gujarati), `mr-IN` (Marathi), `pa-IN` (Punjabi), `te-IN` (Telugu), and `ta-IN` (Tamil).
- **Visual Feedback & Error Handling**: Real-time pulsing wave animation, live listening badge, explicit "Done Speaking" button, and friendly error toasts when microphone permission is blocked.

---

## 9. Transition to Production-Ready Architecture (Eliminating Mock Data)

### 9.1 Root Cause Analysis of Unwanted Mock Data
During inspection of query ID `AGR-2026-887` (`"in my farm i cant get the water"`, Category: *Irrigation & Water Management*), three distinct mock data leaks were diagnosed and permanently remediated:
1. **Hardcoded HTML in `query_detail.html`**: The template contained static text from an initial design mockup depicting a 2025 Tomato Early Blight disease diagnosis, regardless of which database record was accessed.
2. **Global Demo Persona Fallback in `context_processors.py`**: When no user was authenticated, `role_context` injected `active_user_name = 'Ramesh Patel'` and `active_user_initials = 'RP'`, causing pre-filled demo personas across the navigation bar and hero headers.
3. **Mock Role Switcher on Profile Screen**: `templates/common/profile.html` featured mock buttons (`Farmer (Ramesh)`, `Agronomist (Dr. Sunita)`, `Admin Console`) and read from a static dictionary instead of Django's `request.user` and `FarmerProfile`.

### 9.2 Key Architectural Changes Implemented

```mermaid
flowchart TD
    A[Visitor Accesses AgriMist] --> B{Authenticated?}
    B -- No --> C[Redirect to /login/?next=...]
    B -- Yes --> D[Load request.user & FarmerProfile from db.sqlite3]
    D --> E[Filter CropQuery WHERE farmer = user]
    E --> F[Dashboard: Greet actual user by name]
    E --> G[Queries List: Display ONLY user queries or clean empty state]
    E --> H[Query Detail: Dynamically bind Title, Topic, Symptoms, Real Photos]
    E --> I[My Farm & Profile: Read/Write directly to SQLite models]
```

#### 1. Dynamic Query Details Engine (`templates/farmer/query_detail.html`)
- **Direct Variable Binding**: Now binds directly to `{{ query.title }}`, `{{ query.crop }}`, `{{ query.symptom }}`, `{{ query.stage }}`, `{{ query.district }}`, and `{{ query.treatment_history }}`.
- **Adaptive Image Rendering**: Checks `query.has_image`. If a photo was uploaded, displays the actual image; if submitted without photos (e.g. text or voice inquiry), displays a clean category inquiry card without fake stock photos.
- **Genuine AI Scan & Specialist State**: If the agronomist has not yet prescribed a solution, shows a clear **"Awaiting Specialist Review"** status with the assigned desk, eliminating fabricated chemical prescriptions.

#### 2. Strict Authentication Guardrails (`@login_required`)
- Applied `@login_required(login_url='login')` to all farmer routes:
  - `farmer_dashboard`
  - `submit_query`
  - `my_queries`
  - `query_detail`
  - `my_farm_view`
  - `crop_guide_view`
  - `profile_view`
- Unauthenticated visitors are now prevented from viewing farmer records and are cleanly redirected to the login screen.

#### 3. Real Database User Profile & Two-Way Editing
- `profile_view` in `portal/views.py` now loads the authenticated user's `User` record (`first_name`, `last_name`, `email`) and `FarmerProfile` (`mobile`, `state`, `district`, `total_land_acres`, `primary_crops`).
- Supports `POST` requests to save profile updates directly to SQLite.
- Removed demo role switcher pills from `templates/common/profile.html`.

#### 4. Dynamic "My Farm" & Cultivated Crops Inventory
- Removed hardcoded "Shree Ganesh Agricultural Farm" and static crop plots from `my_farm.html`.
- Displays `{{ farmer_name }}'s Farm`, real landholding acres, real location, and real cultivated crops from `FarmerProfile.primary_crops`.
- Integrated an inline collapsible farm editor allowing farmers to update their crop list and acreage at any time.

---

## 11. Gravitas Architectural Refactoring: Profile, Voice & Language

### 11.1 Real Agricultural Profile Capture (Zero Fabricated Defaults)
- **Problem**: Previously, newly registered or logged-in farmers were assigned pre-filled agricultural profile defaults (e.g. `state='Gujarat'`, `district='Bhavnagar'`, `primary_crops='Tomato'`, `total_land_acres=5.0`, `soil_type='Sandy Loam'`), overriding farmer reality.
- **Resolution**:
  - Removed all hardcoded fallbacks from `portal/views.py` (`register_view`, `farmer_dashboard`, `my_farm_view`, `profile_view`).
  - Added new model attributes to `FarmerProfile` (`farm_name`, `soil_type`, `irrigation_type`) applied cleanly via Django migration `portal.0004_farmerprofile_farm_name_and_more`.
  - Registration form (`templates/accounts/register.html`) now captures farm name, state, district, land size, primary crops, soil type, irrigation type, and preferred language directly from the farmer.
  - If a field is blank, the platform cleanly displays "Farm Profile Pending" or prompts the farmer to add crops, rather than hallucinating fake data.

### 11.2 Dual-Microphone Voice Dictation Architecture
- **Problem**: Farmers looking at the Ask Question screen saw Section 2 "Question Title" as a text-only input without a microphone button, and mistook the platform for having no voice query capability.
- **Resolution**:
  - Built a dedicated `#btnVoiceTitle` microphone button right inside an input group with `#questionTitleInput`.
  - Maintained `#btnVoiceRecord` on `#mainQuestionInput` for speaking longer symptom details.
  - Added `#btnNavbarSearchMic` in the top search bar of `templates/farmer/dashboard.html` for instant voice search and question submission.
  - Implemented a unified Web Speech API state machine in JavaScript that tracks `activeTarget` (`'title'` vs. `'details'`), streams live speech results, pulses red during active dictation, and automatically auto-detects mentioned crop names (e.g., "कपास", "wheat", "टमाटर").

### 11.3 Universal Navbar Language Selector & 60 Common Question Localization
- **Problem**: Navigating from the Dashboard to "Ask Question", "My Queries", "My Farm", "Crop Guide", or "Query Detail" caused the top-right language selector to disappear, leaving `submit_query.html` in English.
- **Resolution**:
  - Integrated the `.btn-lang-pill` language dropdown into all farmer navigation bars (`submit_query.html`, `my_queries.html`, `my_farm.html`, `crop_guide.html`, `query_detail.html`).
  - Added `data-i18n` attributes across all labels, pills, categories, and buttons on `submit_query.html`.
  - Added `data-q-id` attributes to all **60 Common Farming Questions** across 6 categories (Crop Diseases, Pest Management, Fertilizers, Irrigation, Seeds, and Weather).
  - Expanded `static/js/i18n.js` with comprehensive translations for English, Hindi, Gujarati, Marathi, Punjabi, and Telugu.
  - Synchronized the site language (`currentLanguage` from `i18n.js`) with the Web Speech API recognition language (`voiceLangSelect`) via an `agrimist:langchange` custom event.
  - When clicking any common question, the translated text is placed directly into the question title in the user's active language.


