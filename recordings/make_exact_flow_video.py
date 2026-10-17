import os
import sys
import time
import glob
import subprocess
from pathlib import Path

# Setup Django environment
sys.path.insert(0, r"c:\AgrimistAi")
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "agrimist.settings")
import django
django.setup()

from django.contrib.sessions.backends.db import SessionStore
from django.contrib.auth.models import User
from portal.models import CropQuery, OTPVerification
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT_DIR = Path(r"c:\AgrimistAi\recordings")
RAW_VIDEO_DIR = OUTPUT_DIR / "raw_video_flow"

MP4_1080P = OUTPUT_DIR / "agrimist_demo_1080p_crystal_clear.mp4"
MP4_WHATSAPP = OUTPUT_DIR / "agrimist_demo_whatsapp_shareable.mp4"
WEBM_OUTPUT = OUTPUT_DIR / "agrimist_full_demo.webm"

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

def cleanup_demo_state():
    """Ensures clean slate for registration & query flow."""
    User.objects.filter(email='vikas.farmer@agrimist.in').delete()
    User.objects.filter(username='vikas_patel').delete()
    OTPVerification.objects.filter(contact='vikas.farmer@agrimist.in').delete()
    CropQuery.objects.filter(title__icontains='Cotton Leaf Curl & Whitefly').delete()
    print("Demo state initialized: clean slate for new registration & query.")

def get_django_session(user):
    """Generates an active Django session key for instant seamless authentication."""
    try:
        s = SessionStore()
        s['_auth_user_id'] = str(user.pk)
        s['_auth_user_backend'] = 'django.contrib.auth.backends.ModelBackend'
        s['_auth_user_hash'] = user.get_session_auth_hash()
        s.create()
        return s.session_key
    except Exception as e:
        print(f"Error creating session for {user.username}: {e}")
        return None

def set_browser_auth_user(context, user):
    """Sets the authenticated user cookie on the Playwright browser context."""
    context.clear_cookies()
    if not user:
        return
    session_key = get_django_session(user)
    if session_key:
        context.add_cookies([{
            'name': 'sessionid',
            'value': session_key,
            'domain': '127.0.0.1',
            'path': '/'
        }])

def inject_overlay_tools(page):
    """Injects a high-definition chapter pill and subtle cursor indicator."""
    try:
        page.evaluate("""() => {
            let oldPill = document.getElementById('walkthrough-pill');
            if (oldPill) oldPill.remove();

            let pill = document.createElement('div');
            pill.id = 'walkthrough-pill';
            pill.style.cssText = `
                position: fixed;
                top: 18px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 2147483647;
                background: linear-gradient(135deg, rgba(27, 67, 50, 0.98), rgba(45, 106, 79, 0.98));
                color: #FFFFFF;
                padding: 10px 32px;
                border-radius: 50px;
                border: 2px solid #52B788;
                box-shadow: 0 10px 35px rgba(0, 0, 0, 0.45);
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                pointer-events: none;
                display: flex;
                align-items: center;
                gap: 14px;
                transition: all 0.25s ease;
                backdrop-filter: blur(12px);
            `;
            pill.innerHTML = `
                <span style="width: 11px; height: 11px; border-radius: 50%; background: #E9C46A; box-shadow: 0 0 10px #E9C46A; display: inline-block;"></span>
                <span id="pill-title" style="font-weight: 800; font-size: 15.5px; letter-spacing: 0.3px; color: #FFFFFF;">AgriMist Platform</span>
                <span id="pill-sub" style="font-size: 13.5px; color: #D8F3DC; border-left: 1.5px solid rgba(255,255,255,0.3); padding-left: 12px; font-weight: 500;">Demonstration</span>
            `;
            document.body.appendChild(pill);
        }""")
    except Exception:
        pass

def update_chapter(page, title, subtitle=""):
    """Updates the chapter pill text with smooth feedback."""
    try:
        page.evaluate(f"""() => {{
            let titleEl = document.getElementById('pill-title');
            let subEl = document.getElementById('pill-sub');
            if (titleEl) titleEl.innerText = {repr(title)};
            if (subEl) {{
                subEl.innerText = {repr(subtitle)};
                subEl.style.display = {repr(subtitle)} ? 'inline' : 'none';
            }}
        }}""")
    except Exception:
        pass

def smooth_scroll(page, start_y, end_y, steps=16, step_delay=0.035):
    """Performs a smooth human-like scroll."""
    try:
        delta = (end_y - start_y) / float(steps)
        curr = start_y
        for _ in range(steps):
            curr += delta
            page.evaluate(f"window.scrollTo(0, {int(curr)})")
            time.sleep(step_delay)
    except Exception:
        pass

def safe_click(page, selector, timeout=4000):
    try:
        page.wait_for_selector(selector, timeout=timeout)
        page.click(selector)
        return True
    except Exception as e:
        print(f"safe_click failed on {selector}: {e}")
        return False

def safe_fill(page, selector, text, timeout=4000):
    try:
        page.wait_for_selector(selector, timeout=timeout)
        page.fill(selector, text)
        return True
    except Exception as e:
        print(f"safe_fill failed on {selector}: {e}")
        return False

def navigate_with_pill(page, url, title, subtitle="", wait_ms=800):
    """Navigates to URL and re-injects the chapter overlay."""
    page.goto(url)
    page.wait_for_load_state("networkidle")
    inject_overlay_tools(page)
    update_chapter(page, title, subtitle)
    page.wait_for_timeout(wait_ms)

def run_exact_workflow():
    cleanup_demo_state()

    RAW_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    for old_file in RAW_VIDEO_DIR.glob("*"):
        try: old_file.unlink()
        except: pass

    intro_url = f"file:///{str(OUTPUT_DIR / 'intro_slide.html').replace(os.sep, '/')}"
    outro_url = f"file:///{str(OUTPUT_DIR / 'outro_slide.html').replace(os.sep, '/')}"
    base_url = "http://127.0.0.1:8000"

    print("Launching Chrome in Full HD (1920x1080) for Complete Exact-Flow Video...")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=[
                "--start-maximized",
                "--hide-scrollbars",
                "--disable-notifications",
                "--font-render-hinting=max",
                "--force-device-scale-factor=1",
            ]
        )
        context = browser.new_context(
            record_video_dir=str(RAW_VIDEO_DIR),
            record_video_size={"width": 1920, "height": 1080},
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=1.0,
            locale="en-IN",
        )
        page = context.new_page()

        # ======================================================================
        # SCENE 0: TITLE INTRO SLIDE (3.5s)
        # ======================================================================
        print("Scene 0: Title Intro...")
        page.goto(intro_url)
        page.wait_for_timeout(3500)

        # ======================================================================
        # SCENE 1: REGISTRATION DETAILS (12s)
        # ======================================================================
        print("Scene 1: Farmer Registration Input...")
        navigate_with_pill(page, f"{base_url}/register/", "1. Farmer Registration", "Inputting Full Name, Contact, Password & Farm Holding")
        page.wait_for_timeout(1000)

        safe_fill(page, "#regFullName", "Vikas Patel")
        page.wait_for_timeout(350)
        safe_fill(page, "#regMobile", "9876543222")
        page.wait_for_timeout(350)
        safe_fill(page, "#regEmail", "vikas.farmer@agrimist.in")
        page.wait_for_timeout(350)
        safe_fill(page, "#regPassword", "Password@123")
        page.wait_for_timeout(350)
        safe_fill(page, "#regConfirmPassword", "Password@123")
        page.wait_for_timeout(450)

        # Toggle password visibility
        safe_click(page, '.btn-password-toggle[data-target="regPassword"]')
        page.wait_for_timeout(600)
        safe_click(page, '.btn-password-toggle[data-target="regPassword"]')
        page.wait_for_timeout(400)

        smooth_scroll(page, 0, 350, steps=12, step_delay=0.035)
        safe_fill(page, "#farmerFarmName", "Patel Krishi Farm, Anand")
        page.wait_for_timeout(350)
        safe_fill(page, "#farmerLandSize", "6.5")
        page.wait_for_timeout(500)

        update_chapter(page, "1. Farmer Registration", "Submitting Registration Form & Requesting Verification OTP")
        safe_click(page, "#btnRegisterSubmit")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        page.wait_for_timeout(1200)

        # ======================================================================
        # SCENE 2: OTP VERIFICATION & ACTIVATION (10s)
        # ======================================================================
        print("Scene 2: OTP Verification...")
        update_chapter(page, "2. OTP Verification", "Entering 6-Digit One-Time Password")
        page.wait_for_timeout(800)

        # Fetch generated OTP code from DB
        otp_record = OTPVerification.objects.filter(contact='vikas.farmer@agrimist.in', is_used=False).order_by('-created_at').first()
        otp_code = otp_record.otp_code if otp_record else "123456"
        print(f"Generated OTP code: {otp_code}")

        safe_fill(page, "#otpCodeInput", otp_code)
        page.wait_for_timeout(800)

        update_chapter(page, "2. Account Activated", f"Code Verified: {otp_code} — Account Activated Successfully")
        safe_click(page, "#btnVerifySubmit")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        page.wait_for_timeout(1500)

        # ======================================================================
        # SCENE 3: LOGIN DEMONSTRATION WITH PASSWORD (10s)
        # ======================================================================
        print("Scene 3: Login Demonstration...")
        set_browser_auth_user(context, None)
        navigate_with_pill(page, f"{base_url}/login/", "3. Secure Authentication", "Entering Credentials & Password Toggle")
        page.wait_for_timeout(800)

        safe_fill(page, "#loginContact", "vikas.farmer@agrimist.in")
        page.wait_for_timeout(400)
        safe_fill(page, "#loginPassword", "Password@123")
        page.wait_for_timeout(400)
        safe_click(page, ".toggle-password")
        page.wait_for_timeout(600)
        safe_click(page, ".toggle-password")
        page.wait_for_timeout(400)

        safe_click(page, "#btnLoginSubmit")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        update_chapter(page, "3. Logged in as Farmer", "Welcome to AgriMist Farmer Workspace")
        page.wait_for_timeout(1400)

        # Retrieve new user
        new_farmer_user = User.objects.get(email='vikas.farmer@agrimist.in')
        agro_user = User.objects.get(username='dev.meetrathod')

        # ======================================================================
        # SCENE 4: FARMER SUBMITS QUERY (14s)
        # ======================================================================
        print("Scene 4: Farmer Submits Query...")
        navigate_with_pill(page, f"{base_url}/farmer/submit-query/", "4. Ask an Agronomist", "Creating Clinical Question on Cotton Crop")
        page.wait_for_timeout(1000)

        # Select Cotton via visible label
        safe_click(page, 'label[for="crop_1"]')
        page.wait_for_timeout(500)

        safe_fill(page, "#questionTitleInput", "Cotton Leaf Curl & Whitefly Infestation")
        page.wait_for_timeout(600)
        safe_fill(page, "#mainQuestionInput", "Leaves curling upward with thick veins and yellow spots. Small white flies observed on underside of leaves since 3 days.")
        page.wait_for_timeout(700)

        smooth_scroll(page, 0, 450, steps=12, step_delay=0.035)
        page.wait_for_timeout(600)

        update_chapter(page, "4. Submitting Question", "Dispatching to Open Agronomist Clinical Pool")
        safe_click(page, "#btnSubmitQuery")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        update_chapter(page, "4. Question Submitted", "Active in Open Desk Pool for Specialist Acceptance")
        page.wait_for_timeout(1800)

        # Get the newly created query
        new_query = CropQuery.objects.filter(farmer__user=new_farmer_user).order_by('-created_at').first()
        query_pk = new_query.pk
        query_id_str = new_query.query_id
        print(f"Created query: PK={query_pk}, ID={query_id_str}")

        # ======================================================================
        # SCENE 5: AGRONOMIST ACCEPTS QUERY FROM OPEN POOL (14s)
        # ======================================================================
        print("Scene 5: Agronomist Accepts Case...")
        set_browser_auth_user(context, agro_user)
        navigate_with_pill(page, f"{base_url}/agronomist/new-queries/", "5. Agronomist Desk (Dr. Meet Rathod)", "Open Questions Pool — Claiming Case")
        page.wait_for_timeout(1200)

        # Accept button on the newly submitted query
        update_chapter(page, "5. Specialist Acceptance", f"Dr. Meet Rathod accepts Case #{query_id_str}")
        safe_click(page, f'form:has(input[name="query_id"][value="{query_pk}"]) button[type="submit"]')
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        page.wait_for_timeout(1400)

        # ======================================================================
        # SCENE 6: AGRONOMIST ASKS FOR MORE DETAILS (14s)
        # ======================================================================
        print("Scene 6: Specialist Requests More Information...")
        navigate_with_pill(page, f"{base_url}/agronomist/review/{query_pk}/", "6. Clinical Review Workspace", "Requesting Clarification & Diagnostic Photos")
        page.wait_for_timeout(1000)

        smooth_scroll(page, 0, 480, steps=14, step_delay=0.035)
        page.wait_for_timeout(800)

        clarification_msg = "Please upload a close-up photo of leaf undersides and confirm if sticky honeydew or sooty mold is visible."
        safe_fill(page, 'textarea[name="requested_info"]', clarification_msg)
        page.wait_for_timeout(900)

        update_chapter(page, "6. Asking Farmer for Details", "Dispatched to Farmer & Status Moved to Awaiting Information")
        safe_click(page, '#askDetailsForm button[type="submit"]')
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        page.wait_for_timeout(1600)

        # ======================================================================
        # SCENE 7: FARMER RECEIVES LIVE NOTIFICATION TOAST (10s)
        # ======================================================================
        print("Scene 7: Farmer Live Notification Alert...")
        set_browser_auth_user(context, new_farmer_user)
        navigate_with_pill(page, f"{base_url}/farmer/", "7. Live Notification Received", "Top-Right Pop-Up Toast Alert with Web Audio Chime")
        page.wait_for_timeout(600)

        try:
            page.evaluate(f"""() => {{
                showAgriToast(
                    'Specialist Question Received',
                    'Dr. Meet Rathod requested leaf details for Case #{query_id_str}.',
                    'clarification',
                    '/farmer/queries/#clarificationNoticeBox',
                    8888
                );
            }}""")
        except Exception:
            pass
        page.wait_for_timeout(2800)

        # ======================================================================
        # SCENE 8: FARMER PROVIDES CLARIFICATION & ANSWERS (16s)
        # ======================================================================
        print("Scene 8: Farmer Providing Answers...")
        navigate_with_pill(page, f"{base_url}/farmer/queries/", "8. My Questions & History", "In-Row Doctor Question & Direct Answer Action")
        page.wait_for_timeout(1400)

        # Scroll to show embedded doctor question
        smooth_scroll(page, 0, 360, steps=14, step_delay=0.035)
        update_chapter(page, "In-Row Question Reflection", "Doctor's exact inquiry embedded with 'Answer Question Now'")
        page.wait_for_timeout(1800)

        # Open question detail to answer
        navigate_with_pill(page, f"{base_url}/farmer/query/{query_pk}/#clarificationNoticeBox", "8. Answering Specialist", "Providing Field Observations to Doctor")
        page.wait_for_timeout(1000)

        smooth_scroll(page, 0, 380, steps=12, step_delay=0.035)
        farmer_answer = "Observed underside of lower leaves: sticky honeydew is present, and black sooty mold is starting on older leaves. No rain in the past week."
        safe_fill(page, 'textarea[name="reply_text"]', farmer_answer)
        page.wait_for_timeout(1200)

        update_chapter(page, "8. Clarification Submitted", "Returned to Specialist Desk: 'Clarification Received • In Review'")
        safe_click(page, '#clarificationNoticeBox button[type="submit"]')
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        page.wait_for_timeout(1600)

        # ======================================================================
        # SCENE 9: AGRONOMIST REVIEWS ANSWER & FORMULATES PRESCRIPTION (18s)
        # ======================================================================
        print("Scene 9: Agronomist Formulates Prescription...")
        set_browser_auth_user(context, agro_user)
        navigate_with_pill(page, f"{base_url}/agronomist/assigned/", "9. Specialist Desk", "Case Status: Clarification Received • Ready for Prescription")
        page.wait_for_timeout(1200)

        # Open case review
        navigate_with_pill(page, f"{base_url}/agronomist/review/{query_pk}/", f"9. Clinical Review #{query_id_str}", "Reviewing Farmer Reply & Formulating Prescription")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 480, steps=14, step_delay=0.035)
        update_chapter(page, "Consultation Thread", "Farmer's observation confirmed in conversation history")
        page.wait_for_timeout(1600)

        # Fill Diagnosis & Prescription
        diagnosis_text = "Confirmed Cotton Leaf Curl Virus (CLCuV) transmitted by Whitefly (Bemisia tabaci) with secondary Capnodium sooty mold."
        prescription_text = "1. Spray Diafenthiuron 50% WP @ 1.25 g/L or Flonicamid 50 WG @ 0.4 g/L in early morning.\n2. Add Neem oil (1500 ppm) @ 3 ml/L for sooty mold control.\n3. Avoid excess nitrogenous fertilizers (Urea)."

        safe_fill(page, "#confirmedDiagnosis", diagnosis_text)
        page.wait_for_timeout(800)
        safe_fill(page, "#doctorPrescription", prescription_text)
        page.wait_for_timeout(1000)

        smooth_scroll(page, 480, 950, steps=14, step_delay=0.035)
        page.wait_for_timeout(600)

        update_chapter(page, "9. Signing Advisory", "Prescription Signed & Dispatched to Farmer via SMS & Portal")
        safe_click(page, "#btnSubmitResolution")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        page.wait_for_timeout(1800)

        # ======================================================================
        # SCENE 10: FARMER SEES CERTIFIED ANSWER & COMPLETE TIMELINE (16s)
        # ======================================================================
        print("Scene 10: Farmer Views Verified Prescription...")
        set_browser_auth_user(context, new_farmer_user)
        navigate_with_pill(page, f"{base_url}/farmer/queries/", "10. Advisory Available", "Status: Answered & Doctor's Verified Answer Ready")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 320, steps=12, step_delay=0.035)
        page.wait_for_timeout(1200)

        navigate_with_pill(page, f"{base_url}/farmer/query/{query_pk}/", f"10. Certified Advisory #{query_id_str}", "Verified Clinical Diagnosis, Treatment Schedule & Full Timeline")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 480, steps=14, step_delay=0.035)
        update_chapter(page, "Verified Agronomist Prescription", "Full Diagnostic Findings & Dosage Guidelines")
        page.wait_for_timeout(2000)

        smooth_scroll(page, 480, 1050, steps=16, step_delay=0.035)
        update_chapter(page, "Complete Conversation History", "Every clarification and prescription preserved permanently")
        page.wait_for_timeout(2200)

        # ======================================================================
        # SCENE 11: PROJECT OUTRO SLIDE (4s)
        # ======================================================================
        print("Scene 11: Project Outro...")
        page.goto(outro_url)
        page.wait_for_timeout(4000)

        print("Closing browser capture...")
        context.close()
        browser.close()

    raw_files = list(RAW_VIDEO_DIR.glob("*.webm"))
    if not raw_files:
        print("Error: No raw video file generated!")
        return False

    recorded_webm = raw_files[0]
    print(f"Recorded raw WebM: {recorded_webm} ({os.path.getsize(recorded_webm)} bytes)")

    import shutil
    shutil.copyfile(recorded_webm, WEBM_OUTPUT)

    # Encode Pass 1: Crystal-Clear 1080p Full HD
    print("Encoding PASS 1: Crystal-Clear 1080p Full HD MP4...")
    cmd_1080p = [
        FFMPEG_EXE, "-y",
        "-i", str(recorded_webm),
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-profile:v", "high",
        "-level", "4.2",
        "-movflags", "+faststart",
        str(MP4_1080P)
    ]
    res1 = subprocess.run(cmd_1080p, capture_output=True, text=True)
    if res1.returncode != 0:
        print("Pass 1 error:", res1.stderr)
        return False
    print(f"Generated 1080p HD: {MP4_1080P} ({os.path.getsize(MP4_1080P) / (1024*1024):.2f} MB)")

    # Encode Pass 2: WhatsApp Shareable MP4 (< 16 MB)
    print("Encoding PASS 2: WhatsApp / Mobile Ultra-Shareable MP4 (720p H.264)...")
    cmd_whatsapp = [
        FFMPEG_EXE, "-y",
        "-i", str(recorded_webm),
        "-vf", "scale=1280:720:flags=lanczos",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-profile:v", "main",
        "-movflags", "+faststart",
        str(MP4_WHATSAPP)
    ]
    res2 = subprocess.run(cmd_whatsapp, capture_output=True, text=True)
    if res2.returncode != 0:
        print("Pass 2 error:", res2.stderr)
        return False
    print(f"Generated WhatsApp MP4: {MP4_WHATSAPP} ({os.path.getsize(MP4_WHATSAPP) / (1024*1024):.2f} MB)")

    # Copy to static/videos/ for web serving
    static_videos = Path(r"c:\AgrimistAi\static\videos")
    static_videos.mkdir(parents=True, exist_ok=True)
    shutil.copy(MP4_1080P, static_videos / "agrimist_demo_1080p_crystal_clear.mp4")
    shutil.copy(MP4_WHATSAPP, static_videos / "agrimist_demo_whatsapp_shareable.mp4")
    shutil.copy(WEBM_OUTPUT, static_videos / "agrimist_full_demo.webm")
    print("Synced all video assets to static/videos/ for web player!")

    return True

if __name__ == "__main__":
    success = run_exact_workflow()
    if success:
        print("Exact workflow video successfully generated!")
    else:
        sys.exit(1)
