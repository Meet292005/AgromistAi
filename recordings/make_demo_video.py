import os
import sys
import time
import glob
import subprocess
from pathlib import Path

# Setup Django environment for session cookie authentication
sys.path.insert(0, r"c:\AgrimistAi")
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "agrimist.settings")
import django
django.setup()

from django.contrib.sessions.backends.db import SessionStore
from django.contrib.auth.models import User
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT_DIR = Path(r"c:\AgrimistAi\recordings")
RAW_VIDEO_DIR = OUTPUT_DIR / "raw_video"

# Output files
MP4_1080P = OUTPUT_DIR / "agrimist_full_demo.mp4"
MP4_1080P_ALIAS = OUTPUT_DIR / "agrimist_demo_1080p_crystal_clear.mp4"
MP4_WHATSAPP = OUTPUT_DIR / "agrimist_demo_whatsapp_shareable.mp4"
WEBM_OUTPUT = OUTPUT_DIR / "agrimist_full_demo.webm"

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

def get_django_session(username):
    """Generates an active Django session key for instant seamless authentication."""
    try:
        user = User.objects.get(username=username)
        s = SessionStore()
        s['_auth_user_id'] = str(user.pk)
        s['_auth_user_backend'] = 'django.contrib.auth.backends.ModelBackend'
        s['_auth_user_hash'] = user.get_session_auth_hash()
        s.create()
        print(f"Pre-created session for {username}: {s.session_key}")
        return s.session_key
    except Exception as e:
        print(f"Error creating session for {username}: {e}")
        return None

FARMER_SESSION_KEY = get_django_session("meetrathod0104")
AGRONOMIST_SESSION_KEY = get_django_session("dev.meetrathod")

def set_browser_auth(context, role):
    """Sets the authenticated user cookie on the Playwright browser context."""
    context.clear_cookies()
    if not role:
        return
    session_key = FARMER_SESSION_KEY if role in ['farmer', 'meetrathod0104'] else AGRONOMIST_SESSION_KEY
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
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 2147483647;
                background: linear-gradient(135deg, rgba(27, 67, 50, 0.98), rgba(45, 106, 79, 0.98));
                color: #FFFFFF;
                padding: 12px 36px;
                border-radius: 50px;
                border: 2px solid #52B788;
                box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                pointer-events: none;
                display: flex;
                align-items: center;
                gap: 16px;
                transition: all 0.25s ease;
                backdrop-filter: blur(12px);
            `;
            pill.innerHTML = `
                <span style="width: 12px; height: 12px; border-radius: 50%; background: #E9C46A; box-shadow: 0 0 12px #E9C46A; display: inline-block;"></span>
                <span id="pill-title" style="font-weight: 800; font-size: 16.5px; letter-spacing: 0.4px; color: #FFFFFF;">AgriMist Platform</span>
                <span id="pill-sub" style="font-size: 14px; color: #D8F3DC; border-left: 1.5px solid rgba(255,255,255,0.3); padding-left: 14px; font-weight: 500;">Demonstration</span>
            `;
            document.body.appendChild(pill);

            let cur = document.getElementById('walkthrough-cursor');
            if (!cur) {
                cur = document.createElement('div');
                cur.id = 'walkthrough-cursor';
                cur.style.cssText = `
                    position: fixed;
                    width: 24px;
                    height: 24px;
                    border-radius: 50%;
                    background: rgba(82, 183, 136, 0.75);
                    border: 2.5px solid #FFFFFF;
                    pointer-events: none;
                    z-index: 2147483646;
                    box-shadow: 0 2px 14px rgba(0,0,0,0.35);
                    transform: translate(-50%, -50%);
                    transition: transform 0.1s ease, width 0.15s ease, height 0.15s ease, background 0.15s ease;
                    display: none;
                `;
                document.body.appendChild(cur);

                window.addEventListener('mousemove', (e) => {
                    cur.style.display = 'block';
                    cur.style.left = e.clientX + 'px';
                    cur.style.top = e.clientY + 'px';
                });
                window.addEventListener('mousedown', () => {
                    cur.style.transform = 'translate(-50%, -50%) scale(0.8)';
                    cur.style.background = 'rgba(233, 196, 106, 0.9)';
                });
                window.addEventListener('mouseup', () => {
                    cur.style.transform = 'translate(-50%, -50%) scale(1)';
                    cur.style.background = 'rgba(82, 183, 136, 0.75)';
                });
            }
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

def smooth_scroll(page, start_y, end_y, steps=18, step_delay=0.035):
    """Performs a smooth, human-like scroll."""
    try:
        delta = (end_y - start_y) / float(steps)
        curr = start_y
        for _ in range(steps):
            curr += delta
            page.evaluate(f"window.scrollTo(0, {int(curr)})")
            time.sleep(step_delay)
    except Exception:
        pass

def safe_click(page, selector, timeout=3000):
    try:
        page.wait_for_selector(selector, timeout=timeout)
        page.click(selector)
        return True
    except Exception:
        return False

def safe_fill(page, selector, text, timeout=3000):
    try:
        page.wait_for_selector(selector, timeout=timeout)
        page.fill(selector, text)
        return True
    except Exception:
        return False

def navigate_with_pill(page, url, title, subtitle="", wait_ms=800):
    """Navigates to URL and re-injects the chapter overlay."""
    page.goto(url)
    page.wait_for_load_state("networkidle")
    inject_overlay_tools(page)
    update_chapter(page, title, subtitle)
    page.wait_for_timeout(wait_ms)

def run_walkthrough():
    RAW_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    for old_file in RAW_VIDEO_DIR.glob("*"):
        try: old_file.unlink()
        except: pass

    intro_url = f"file:///{str(OUTPUT_DIR / 'intro_slide.html').replace(os.sep, '/')}"
    outro_url = f"file:///{str(OUTPUT_DIR / 'outro_slide.html').replace(os.sep, '/')}"
    base_url = "http://127.0.0.1:8000"

    print("Launching Chrome in Full HD (1920x1080) for Crystal-Clear Recording...")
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
        print("Recording Scene 0: Title Intro...")
        page.goto(intro_url)
        page.wait_for_timeout(3500)

        # ======================================================================
        # SCENE 1: LANDING PAGE & QUAD-LINGUAL SWITCHER (18s)
        # ======================================================================
        print("Recording Scene 1: Homepage & Multilingual Switcher...")
        set_browser_auth(context, None)
        navigate_with_pill(page, f"{base_url}/", "Chapter 1: Public Portal", "Live Weather & Quad-Lingual Switcher")
        page.wait_for_timeout(900)

        # 1.1 Switch to Hindi (हिंदी)
        safe_click(page, ".lang-dropdown-btn")
        page.wait_for_timeout(400)
        safe_click(page, '[data-set-lang="hi"]')
        update_chapter(page, "Multilingual Advisory: Hindi (हिंदी)", "Dynamic Client-side Localization")
        page.wait_for_timeout(1400)

        # 1.2 Switch to Gujarati (ગુજરાતી)
        safe_click(page, ".lang-dropdown-btn")
        page.wait_for_timeout(400)
        safe_click(page, '[data-set-lang="gu"]')
        update_chapter(page, "Multilingual Advisory: Gujarati (ગુજરાતી)", "Tailored for Saurashtra & Gujarat")
        page.wait_for_timeout(1400)

        # 1.3 Switch to Marathi (मराठी)
        safe_click(page, ".lang-dropdown-btn")
        page.wait_for_timeout(400)
        safe_click(page, '[data-set-lang="mr"]')
        update_chapter(page, "Multilingual Advisory: Marathi (मराठी)", "Regional Language Support")
        page.wait_for_timeout(1400)

        # 1.4 Switch back to English
        safe_click(page, ".lang-dropdown-btn")
        page.wait_for_timeout(400)
        safe_click(page, '[data-set-lang="en"]')
        update_chapter(page, "Chapter 1: Public Portal", "Interactive Crop Advisory Catalog")
        page.wait_for_timeout(800)

        # 1.5 Smooth scroll down to Crop Catalog & Disease Preview
        smooth_scroll(page, 0, 750, steps=18, step_delay=0.035)
        page.wait_for_timeout(1200)

        # 1.6 Show PWA Install Guide Modal
        safe_click(page, "#btnPwaInstall")
        page.wait_for_timeout(1300)
        page.keyboard.press("Escape")
        page.wait_for_timeout(600)

        # ======================================================================
        # SCENE 2: SPLIT-SCREEN AUTHENTICATION (12s)
        # ======================================================================
        print("Recording Scene 2: Split-Screen Login...")
        navigate_with_pill(page, f"{base_url}/login/", "Chapter 2: Authentication", "Split-Screen Architecture & Role Switcher")
        page.wait_for_timeout(900)

        # Toggle between Farmer / Agronomist / Admin tabs
        update_chapter(page, "Role Switching", "Agronomist Specialist Login")
        safe_click(page, '.role-choice-card[data-role="agronomist"]')
        page.wait_for_timeout(900)

        update_chapter(page, "Role Switching", "Farmer Workspace Login")
        safe_click(page, '.role-choice-card[data-role="farmer"]')
        page.wait_for_timeout(800)

        # Type credentials & test eye toggle
        safe_fill(page, "#loginContact", "meetrathod0104")
        page.wait_for_timeout(400)
        safe_fill(page, "#loginPassword", "Password@123")
        page.wait_for_timeout(500)
        safe_click(page, ".toggle-password") # Show password
        page.wait_for_timeout(800)
        safe_click(page, ".toggle-password") # Hide password
        page.wait_for_timeout(500)

        # ======================================================================
        # SCENE 3: FARMER DASHBOARD & CROP MONITORING (12s)
        # ======================================================================
        print("Recording Scene 3: Farmer Dashboard...")
        set_browser_auth(context, "meetrathod0104")
        navigate_with_pill(page, f"{base_url}/farmer/", "Chapter 3: Farmer Dashboard", "Pastoral Theme & Crop Health Monitoring")
        page.wait_for_timeout(1100)

        smooth_scroll(page, 0, 480, steps=16, step_delay=0.035)
        update_chapter(page, "Farmer Dashboard", "Active Crops Monitoring (Cotton, Wheat, Tomato)")
        page.wait_for_timeout(1400)

        smooth_scroll(page, 480, 950, steps=16, step_delay=0.035)
        update_chapter(page, "Farmer Dashboard", "Recent Questions & Live Agronomist Status")
        page.wait_for_timeout(1400)

        # ======================================================================
        # SCENE 4: ASK AN AGRONOMIST 3-STEP WIZARD (15s)
        # ======================================================================
        print("Recording Scene 4: Submit Query Flow...")
        navigate_with_pill(page, f"{base_url}/farmer/submit-query/", "Chapter 4: Ask an Agronomist", "Step 1: Visual Crop Selection")
        page.wait_for_timeout(900)

        # Step 1: Select Tomato
        safe_click(page, '.wizard-crop-card[data-crop="Tomato"]')
        page.wait_for_timeout(600)
        safe_click(page, "#btnStep1Continue")
        page.wait_for_timeout(1000)

        # Step 2: Select Symptom & Enter description
        update_chapter(page, "Step 2: Symptom Diagnosis", "Visual Symptoms & Photo Upload")
        safe_click(page, '.symptom-choice-card[data-symptom="Spots on leaves"]')
        page.wait_for_timeout(500)
        safe_fill(page, "#problemDescription", "Yellow spots with concentric margins appearing on lower leaves after recent rainfall.")
        page.wait_for_timeout(800)
        safe_click(page, "#btnStep2Continue")
        page.wait_for_timeout(1000)

        # Step 3: Location verification
        update_chapter(page, "Step 3: Farm Verification", "Location Details & Clinical Queue Dispatch")
        smooth_scroll(page, 0, 320, steps=12, step_delay=0.035)
        page.wait_for_timeout(1400)

        # ======================================================================
        # SCENE 5: FARMER MY QUESTIONS — IN-ROW QUESTION REFLECTION (18s)
        # ======================================================================
        print("Recording Scene 5: In-Row Reflection & Action Needed Banner...")
        navigate_with_pill(page, f"{base_url}/farmer/queries/", "Chapter 5: My Questions & History", "Action Needed Priority Alert Banner")
        page.wait_for_timeout(1200)

        # Highlight Action Needed banner
        update_chapter(page, "Action Required Banner", "Prominent Alert for Pending Specialist Inquiries")
        page.wait_for_timeout(1600)

        # Scroll to table row showing embedded specialist question
        smooth_scroll(page, 0, 350, steps=14, step_delay=0.035)
        update_chapter(page, "In-Row Specialist Question", "Embedded Doctor Question & Direct 'Answer' Action Button")
        page.wait_for_timeout(2200)

        # Click Action Needed filter button
        safe_click(page, 'a[href*="status=awaiting_farmer"]')
        update_chapter(page, "Filter: Action Needed", "Instant Isolation of Pending Clarifications")
        page.wait_for_timeout(1500)

        # ======================================================================
        # SCENE 6: FARMER ANSWERS SPECIALIST IN-PLACE (16s)
        # ======================================================================
        print("Recording Scene 6: Farmer Providing Clarification...")
        navigate_with_pill(page, f"{base_url}/farmer/query/17/#clarificationNoticeBox", "Chapter 6: Clarification Exchange", "Doctor Consultation Messages Thread")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 320, steps=12, step_delay=0.035)
        page.wait_for_timeout(1200)

        # Fill farmer clarification reply
        update_chapter(page, "Farmer Response Form", "Submitting Subsidy & Observation Details")
        safe_fill(page, "textarea[name='reply_text']", "I want to apply for PM-KUSUM solar pump subsidy and drip irrigation installation scheme.")
        page.wait_for_timeout(1200)

        # Submit clarification reply
        safe_click(page, "#clarificationNoticeBox button[type='submit']")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        update_chapter(page, "Clarification Dispatched", "Real-Time Status: Specialist is Reviewing")
        page.wait_for_timeout(1800)

        # ======================================================================
        # SCENE 7: AGRONOMIST WORKSPACE & MULTI-CASE ASSIGNMENT (22s)
        # ======================================================================
        print("Recording Scene 7: Agronomist Multi-Case Review...")
        set_browser_auth(context, "dev.meetrathod")
        navigate_with_pill(page, f"{base_url}/agronomist/assigned/", "Chapter 7: Agronomist Workspace", "Actively Assigned Cases Queue")
        page.wait_for_timeout(1400)

        # Case 1: Open Gov Scheme (800)
        update_chapter(page, "Open Case #800: Gov Scheme", "Dedicated Isolated Problem Consultation Thread")
        navigate_with_pill(page, f"{base_url}/agronomist/review/800/", "Clinical Review #AGR-2026-800", "Government Scheme & Subsidy Consultation")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 420, steps=14, step_delay=0.035)
        page.wait_for_timeout(1600)

        # Case 2: Open Today Weather (643)
        update_chapter(page, "Open Case #643: Today Weather", "Dedicated Weather Risk Messages")
        navigate_with_pill(page, f"{base_url}/agronomist/review/643/", "Clinical Review #AGR-2026-643", "Weather & Seasonal Risk Consultation")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 380, steps=14, step_delay=0.035)
        page.wait_for_timeout(1500)

        # Case 3: Open Tomato Pathology (862)
        update_chapter(page, "Open Case #862: Tomato Pathology", "Clinical Diagnosis & Leaf Lesion Examination")
        navigate_with_pill(page, f"{base_url}/agronomist/review/862/", "Clinical Review #AGR-2026-862", "Tomato Early Blight Diagnosis & Dosage")
        page.wait_for_timeout(1200)

        smooth_scroll(page, 0, 480, steps=14, step_delay=0.035)
        page.wait_for_timeout(1600)

        # ======================================================================
        # SCENE 8: LIVE POP-UP TOAST NOTIFICATIONS & AUDIO CHIME (10s)
        # ======================================================================
        print("Recording Scene 8: Live Pop-up Toast Alert...")
        try:
            page.evaluate("""() => {
                showAgriToast(
                    'Specialist Question Received',
                    'Dr. Meet Rathod requested leaf photos and moisture details for Case #AGR-2026-800.',
                    'clarification',
                    '/farmer/queries/#clarificationNoticeBox',
                    999
                );
            }""")
        except Exception:
            pass
        update_chapter(page, "Real-Time Pop-up Notification", "Native Web Audio Chime & High-Visibility Toast")
        page.wait_for_timeout(2500)

        # ======================================================================
        # SCENE 9: SIGN & SEND PRESCRIPTION ADVISORY (14s)
        # ======================================================================
        print("Recording Scene 9: Sign & Send Prescription...")
        navigate_with_pill(page, f"{base_url}/agronomist/review/800/", "Chapter 8: Expert Prescription", "Formulating PM-KUSUM Subsidy Advisory")
        page.wait_for_timeout(1000)

        smooth_scroll(page, 0, 460, steps=14, step_delay=0.035)
        safe_fill(page, "textarea[name='response']", "Eligible for PM-KUSUM Component-B (60% solar pump subsidy) and Gujarat GGRC Micro-irrigation scheme (70% drip subsidy). Submit 7/12 land records at nearest Krishi Seva Kendra.")
        page.wait_for_timeout(1000)

        safe_click(page, "#prescriptionForm button[type='submit']")
        page.wait_for_load_state("networkidle")
        inject_overlay_tools(page)
        update_chapter(page, "Prescription Formulated", "Dispatched to Farmer via SMS & Portal Notification")
        page.wait_for_timeout(1800)

        # ======================================================================
        # SCENE 10: AGRIMIST AI COPILOT & NEURAL SCAN (12s)
        # ======================================================================
        print("Recording Scene 10: AI Copilot...")
        navigate_with_pill(page, f"{base_url}/agronomist/ai-assistance/", "Chapter 9: AgriMist AI Copilot", "Real-Time Agronomy Neural Network Assistant")
        page.wait_for_timeout(1000)

        smooth_scroll(page, 0, 400, steps=14, step_delay=0.035)
        safe_click(page, "#btnRunAiModel")
        update_chapter(page, "AI Copilot: Neural Scan", "Real-Time Pathogen Detection (95.8% Confidence)")
        page.wait_for_timeout(1800)

        smooth_scroll(page, 400, 800, steps=14, step_delay=0.035)
        update_chapter(page, "AI Copilot", "Automated IPM Dosage & Treatment Protocols")
        page.wait_for_timeout(1500)

        # ======================================================================
        # SCENE 11: PROJECT OUTRO SLIDE (4s)
        # ======================================================================
        print("Recording Scene 11: Project Outro...")
        page.goto(outro_url)
        page.wait_for_timeout(4000)

        print("Closing browser and saving raw capture...")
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
    print(f"Saved WebM to: {WEBM_OUTPUT}")

    # =========================================================================
    # PASS 1: Crystal-Clear 1080p Full HD MP4 (libx264, CRF 18, yuv420p)
    # =========================================================================
    print("Encoding PASS 1: Crystal-Clear 1080p Full HD MP4 (H.264 High-Profile)...")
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

    shutil.copyfile(MP4_1080P, MP4_1080P_ALIAS)
    print(f"Successfully generated 1080p HD: {MP4_1080P} ({os.path.getsize(MP4_1080P) / (1024*1024):.2f} MB)")

    # =========================================================================
    # PASS 2: WhatsApp & Mobile-Optimized Shareable MP4 (< 20 MB, 720p H.264)
    # =========================================================================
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

    print(f"Successfully generated WhatsApp Shareable MP4: {MP4_WHATSAPP} ({os.path.getsize(MP4_WHATSAPP) / (1024*1024):.2f} MB)")

    # Copy all generated videos to static/videos/ for web serving
    static_videos = Path(r"c:\AgrimistAi\static\videos")
    static_videos.mkdir(parents=True, exist_ok=True)
    shutil.copy(MP4_1080P, static_videos / "agrimist_full_demo.mp4")
    shutil.copy(MP4_1080P_ALIAS, static_videos / "agrimist_demo_1080p_crystal_clear.mp4")
    shutil.copy(MP4_WHATSAPP, static_videos / "agrimist_demo_whatsapp_shareable.mp4")
    shutil.copy(WEBM_OUTPUT, static_videos / "agrimist_full_demo.webm")
    print("Synced all video assets to static/videos/ for web server!")

    return True

if __name__ == "__main__":
    success = run_walkthrough()
    if success:
        print("Video generation successfully completed!")
    else:
        sys.exit(1)
