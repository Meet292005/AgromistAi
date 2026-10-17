/**
 * AgriMist - AI Agronomist Chatbot
 * Modern Interactions & Pitch Presentation Animation Suite
 */

document.addEventListener('DOMContentLoaded', function () {
  initSidebarToggle();
  initPasswordToggles();
  initPasswordStrengthMeter();
  initRoleSwitcher();
  initImageUploadPreview();
  initTableSearchAndFilter();
  initDemoActions();
  initAnimatedCounters();
  initCropScanner();
  initLiveNotificationEngine();
});

/* ==========================================================================
   1. Mobile Sidebar Navigation Toggle
   ========================================================================== */
function initSidebarToggle() {
  const toggleBtn = document.getElementById('sidebarToggle');
  const closeBtn = document.getElementById('sidebarCloseBtn');
  const sidebar = document.getElementById('appSidebar');
  const overlay = document.getElementById('sidebarOverlay');

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', function () {
      sidebar.classList.toggle('show');
      if (overlay) overlay.classList.toggle('show');
    });
  }

  if (closeBtn && sidebar) {
    closeBtn.addEventListener('click', function () {
      sidebar.classList.remove('show');
      if (overlay) overlay.classList.remove('show');
    });
  }

  if (overlay) {
    overlay.addEventListener('click', function () {
      if (sidebar) sidebar.classList.remove('show');
      overlay.classList.remove('show');
    });
  }
}

/* ==========================================================================
   2. Password Visibility Toggle
   ========================================================================== */
function initPasswordToggles() {
  const toggleButtons = document.querySelectorAll('.toggle-password');
  toggleButtons.forEach(button => {
    button.addEventListener('click', function () {
      const targetId = this.getAttribute('data-target');
      const input = document.getElementById(targetId);
      const icon = this.querySelector('i');

      if (input) {
        if (input.type === 'password') {
          input.type = 'text';
          if (icon) {
            icon.classList.remove('bi-eye');
            icon.classList.add('bi-eye-slash');
          }
        } else {
          input.type = 'password';
          if (icon) {
            icon.classList.remove('bi-eye-slash');
            icon.classList.add('bi-eye');
          }
        }
      }
    });
  });
}

/* ==========================================================================
   3. Live Password Strength Meter (Pitch Feature)
   ========================================================================== */
function initPasswordStrengthMeter() {
  const passwordInput = document.getElementById('regPassword');
  const strengthBar = document.getElementById('passwordStrengthBar');
  const strengthLabel = document.getElementById('passwordStrengthLabel');

  if (passwordInput && strengthBar) {
    passwordInput.addEventListener('input', function () {
      const val = this.value;
      let score = 0;

      if (val.length >= 6) score += 25;
      if (val.length >= 8) score += 25;
      if (/[A-Z]/.test(val) && /[0-9]/.test(val)) score += 25;
      if (/[^A-Za-z0-9]/.test(val)) score += 25;

      strengthBar.style.width = score + '%';

      if (score === 0) {
        strengthBar.style.backgroundColor = '#E2E8F0';
        if (strengthLabel) strengthLabel.innerText = '';
      } else if (score <= 25) {
        strengthBar.style.backgroundColor = '#DC2626';
        if (strengthLabel) {
          strengthLabel.innerText = 'Weak';
          strengthLabel.className = 'small text-danger fw-semibold';
        }
      } else if (score <= 50) {
        strengthBar.style.backgroundColor = '#D97706';
        if (strengthLabel) {
          strengthLabel.innerText = 'Moderate';
          strengthLabel.className = 'small text-warning fw-semibold';
        }
      } else if (score <= 75) {
        strengthBar.style.backgroundColor = '#2563EB';
        if (strengthLabel) {
          strengthLabel.innerText = 'Good';
          strengthLabel.className = 'small text-primary fw-semibold';
        }
      } else {
        strengthBar.style.backgroundColor = '#15803D';
        if (strengthLabel) {
          strengthLabel.innerText = 'Strong ✓';
          strengthLabel.className = 'small text-success fw-semibold';
        }
      }
    });
  }
}

/* ==========================================================================
   4. Registration Role Switcher (Farmer vs Agronomist)
   ========================================================================== */
function initRoleSwitcher() {
  const roleRadios = document.querySelectorAll('input[name="userRole"]');
  const farmerFields = document.getElementById('farmerSpecificFields');
  const agronomistFields = document.getElementById('agronomistSpecificFields');
  const roleNoticeAlert = document.getElementById('agronomistNoticeAlert');

  if (roleRadios.length > 0) {
    roleRadios.forEach(radio => {
      radio.addEventListener('change', function () {
        if (this.value === 'farmer') {
          if (farmerFields) {
            farmerFields.style.display = 'block';
            farmerFields.classList.add('animate-fade-in-up');
          }
          if (agronomistFields) agronomistFields.style.display = 'none';
          if (roleNoticeAlert) roleNoticeAlert.style.display = 'none';
        } else if (this.value === 'agronomist') {
          if (farmerFields) farmerFields.style.display = 'none';
          if (agronomistFields) {
            agronomistFields.style.display = 'block';
            agronomistFields.classList.add('animate-fade-in-up');
          }
          if (roleNoticeAlert) {
            roleNoticeAlert.style.display = 'flex';
            roleNoticeAlert.classList.add('animate-fade-in-up');
          }
        }
      });
    });
  }
}

/* ==========================================================================
   5. Image Upload & Preview Functionality
   ========================================================================== */
function initImageUploadPreview() {
  const dropzone = document.getElementById('imageDropzone');
  const fileInput = document.getElementById('cropImageInput');
  const previewContainer = document.getElementById('imagePreviewContainer');

  if (dropzone && fileInput) {
    dropzone.addEventListener('click', (e) => {
      if (e.target.tagName !== 'BUTTON' && !e.target.classList.contains('image-preview-remove')) {
        fileInput.click();
      }
    });

    ['dragenter', 'dragover'].forEach(eventName => {
      dropzone.addEventListener(eventName, (e) => {
        e.preventDefault();
        dropzone.classList.add('dragover');
      });
    });

    ['dragleave', 'drop'].forEach(eventName => {
      dropzone.addEventListener(eventName, (e) => {
        e.preventDefault();
        dropzone.classList.remove('dragover');
      });
    });

    dropzone.addEventListener('drop', (e) => {
      if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
        fileInput.files = e.dataTransfer.files;
        handleFiles(e.dataTransfer.files);
      }
    });

    fileInput.addEventListener('change', function () {
      if (this.files && this.files.length > 0) {
        handleFiles(this.files);
      }
    });
  }

  function handleFiles(files) {
    if (!previewContainer) return;
    previewContainer.innerHTML = '';

    Array.from(files).forEach((file, index) => {
      if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = function (e) {
          const item = document.createElement('div');
          item.className = 'image-preview-item animate-fade-in-up';
          item.innerHTML = `
            <img src="${e.target.result}" alt="Preview ${index + 1}">
            <button type="button" class="image-preview-remove" title="Remove image">&times;</button>
          `;

          item.querySelector('.image-preview-remove').addEventListener('click', function (ev) {
            ev.stopPropagation();
            item.remove();
          });

          previewContainer.appendChild(item);
        };
        reader.readAsDataURL(file);
      }
    });
  }
}

/* ==========================================================================
   6. Dynamic Search and Status Filtering for Tables
   ========================================================================== */
function initTableSearchAndFilter() {
  const searchInput = document.getElementById('tableSearchInput');
  const statusFilter = document.getElementById('tableStatusFilter');
  const table = document.querySelector('.agri-table');

  if (!table) return;
  const tbody = table.querySelector('tbody');
  if (!tbody) return;

  function filterRows() {
    const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const statusVal = statusFilter ? statusFilter.value.toLowerCase().trim() : '';
    const rows = tbody.querySelectorAll('tr');

    rows.forEach(row => {
      const text = row.innerText.toLowerCase();
      const statusBadge = row.querySelector('.badge-status');
      const badgeText = statusBadge ? statusBadge.innerText.toLowerCase() : '';

      const matchesQuery = !query || text.includes(query);
      const matchesStatus = !statusVal || statusVal === 'all' || badgeText.includes(statusVal);

      if (matchesQuery && matchesStatus) {
        row.style.display = '';
      } else {
        row.style.display = 'none';
      }
    });
  }

  if (searchInput) {
    searchInput.addEventListener('input', filterRows);
  }

  if (statusFilter) {
    statusFilter.addEventListener('change', filterRows);
  }
}

/* ==========================================================================
   7. Animated Metric Counter (Pitch Presentation Highlight)
   ========================================================================== */
function initAnimatedCounters() {
  const counters = document.querySelectorAll('.stat-value[data-counter]');
  counters.forEach(counter => {
    const target = parseFloat(counter.getAttribute('data-counter'));
    const isDecimal = counter.getAttribute('data-decimal') === 'true';
    const prefix = counter.getAttribute('data-prefix') || '';
    const suffix = counter.getAttribute('data-suffix') || '';

    let start = 0;
    const duration = 1200;
    const startTime = performance.now();

    function updateCounter(currentTime) {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      
      // Smooth ease-out cubic curve
      const easeProgress = 1 - Math.pow(1 - progress, 3);
      const currentVal = start + (target - start) * easeProgress;

      if (isDecimal) {
        counter.innerText = prefix + currentVal.toFixed(1) + suffix;
      } else {
        counter.innerText = prefix + Math.floor(currentVal).toLocaleString() + suffix;
      }

      if (progress < 1) {
        requestAnimationFrame(updateCounter);
      } else {
        if (isDecimal) {
          counter.innerText = prefix + target.toFixed(1) + suffix;
        } else {
          counter.innerText = prefix + target.toLocaleString() + suffix;
        }
      }
    }

    requestAnimationFrame(updateCounter);
  });
}

/* ==========================================================================
   8. Interactive AI Crop Scanner (Pitch Simulator)
   ========================================================================== */
function initCropScanner() {
  const scanButtons = document.querySelectorAll('.btn-run-ai-scan');
  scanButtons.forEach(btn => {
    btn.addEventListener('click', function () {
      const targetCard = this.closest('.agri-card') || document.querySelector('.crop-scanner-container');
      if (!targetCard) return;

      const laser = targetCard.querySelector('.scanner-laser-line');
      const hud = targetCard.querySelector('.scanner-hud-tag');

      if (laser) {
        laser.style.display = 'block';
        if (hud) hud.innerHTML = '<i class="bi bi-cpu-fill text-warning"></i> AI Scanning Spores...';
        showAgriToast('AI Vision Diagnostics', 'Analyzing leaf lesion geometry & color spectrum...', 'info');

        setTimeout(() => {
          if (hud) hud.innerHTML = '<i class="bi bi-check-circle-fill text-success"></i> Cercospora gossypina (94.2%)';
          showAgriToast('Diagnosis Confirmed', 'AI match: Cercospora Leaf Spot with 94.2% structural confidence.', 'success');
        }, 1800);
      }
    });
  });
}

/* ==========================================================================
   9. Demo Actions, Logins & Toasts
   ========================================================================== */
function initDemoActions() {
  // Demo Login Quick Fill buttons
  const demoRoleButtons = document.querySelectorAll('[data-demo-role]');
  demoRoleButtons.forEach(btn => {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const role = this.getAttribute('data-demo-role');
      const emailInput = document.getElementById('loginEmail');
      const passwordInput = document.getElementById('loginPassword');

      if (role === 'farmer') {
        if (emailInput) emailInput.value = 'farmer@agrimist.demo';
        if (passwordInput) passwordInput.value = 'Farmer@123';
        showAgriToast('Farmer Profile Selected', 'Loaded credentials for Farmer.', 'info');
      } else if (role === 'agronomist') {
        if (emailInput) emailInput.value = 'agronomist@agrimist.demo';
        if (passwordInput) passwordInput.value = 'Expert@123';
        showAgriToast('Agronomist Profile Selected', 'Loaded credentials for Dr. Ananya Sharma.', 'info');
      } else if (role === 'admin') {
        if (emailInput) emailInput.value = 'admin@agrimist.demo';
        if (passwordInput) passwordInput.value = 'Admin@123';
        showAgriToast('Admin Profile Selected', 'Loaded credentials for Platform Administrator.', 'info');
      }
    });
  });

  // Login Form Submission
  const loginForm = document.getElementById('agriLoginForm');
  if (loginForm) {
    loginForm.addEventListener('submit', function (e) {
      e.preventDefault();
      const email = document.getElementById('loginEmail')?.value.toLowerCase() || '';

      if (email.includes('agronomist') || email.includes('expert')) {
        showAgriToast('Welcome, Dr. Sharma', 'Redirecting to Agronomist Workspace...', 'success');
        setTimeout(() => { window.location.href = 'agronomist-dashboard.html'; }, 600);
      } else if (email.includes('admin')) {
        showAgriToast('Welcome, Administrator', 'Redirecting to Platform Governance Console...', 'success');
        setTimeout(() => { window.location.href = 'admin-dashboard.html'; }, 600);
      } else {
        showAgriToast('Welcome', 'Redirecting to Farmer Portal...', 'success');
        setTimeout(() => { window.location.href = 'farmer-dashboard.html'; }, 600);
      }
    });
  }

  // Registration Form Submission
  const regForm = document.getElementById('agriRegisterForm');
  if (regForm) {
    regForm.addEventListener('submit', function (e) {
      e.preventDefault();
      const role = document.querySelector('input[name="userRole"]:checked')?.value || 'farmer';
      
      if (role === 'agronomist') {
        showAgriToast('Application Received', 'Agronomist credentials submitted for administrative verification.', 'info');
        setTimeout(() => { window.location.href = 'login.html'; }, 1400);
      } else {
        showAgriToast('Account Created', 'Farmer profile registered successfully! Redirecting to login...', 'success');
        setTimeout(() => { window.location.href = 'login.html'; }, 1400);
      }
    });
  }

  // Query Submission Form
  const queryForm = document.getElementById('agriQueryForm');
  if (queryForm) {
    queryForm.addEventListener('submit', function (e) {
      e.preventDefault();
      showAgriToast('Ticket Generated', 'Query #AGR-2026-105 submitted to Dr. Ananya Sharma.', 'success');
      setTimeout(() => { window.location.href = 'my-queries.html'; }, 1000);
    });
  }

  // Admin Verification Buttons
  document.querySelectorAll('.btn-approve-agronomist').forEach(btn => {
    btn.addEventListener('click', function () {
      const row = this.closest('tr');
      const name = row ? row.querySelector('.candidate-name')?.innerText || 'Candidate' : 'Candidate';
      if (row) {
        const badge = row.querySelector('.badge-status');
        if (badge) {
          badge.className = 'badge-status badge-status-resolved animate-fade-in-up';
          badge.innerHTML = '<span class="live-pulse-dot"></span> Approved';
        }
        this.disabled = true;
        const rejectBtn = row.querySelector('.btn-reject-agronomist');
        if (rejectBtn) rejectBtn.disabled = true;
      }
      showAgriToast('Credential Approved', `${name} is now authorized as a verified agronomist.`, 'success');
    });
  });

  document.querySelectorAll('.btn-reject-agronomist').forEach(btn => {
    btn.addEventListener('click', function () {
      const row = this.closest('tr');
      const name = row ? row.querySelector('.candidate-name')?.innerText || 'Candidate' : 'Candidate';
      if (row) {
        const badge = row.querySelector('.badge-status');
        if (badge) {
          badge.className = 'badge-status badge-status-error animate-fade-in-up';
          badge.innerHTML = '<span class="live-pulse-dot"></span> Rejected';
        }
        this.disabled = true;
        const approveBtn = row.querySelector('.btn-approve-agronomist');
        if (approveBtn) approveBtn.disabled = true;
      }
      showAgriToast('Application Rejected', `${name}'s verification request was marked rejected.`, 'error');
    });
  });

  // Agronomist Response Form
  const responseForm = document.getElementById('expertResponseForm');
  if (responseForm) {
    responseForm.addEventListener('submit', function (e) {
      e.preventDefault();
      showAgriToast('Advisory Dispatched', 'Prescription sent to Farmer via SMS & App notification.', 'success');
    });
  }
}

/* ==========================================================================
   10. Reusable Toast Notification System & Live Pop-Up Alert Engine
   ========================================================================== */

/**
 * Synthesizes a soft, pleasant 2-tone notification chime using the Web Audio API.
 * Requires zero external audio files and works offline.
 */
function playNotificationChime() {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    if (ctx.state === 'suspended') {
      ctx.resume().catch(() => {});
    }
    const now = ctx.currentTime;

    // First Tone: D5 (587.33 Hz)
    const osc1 = ctx.createOscillator();
    const gain1 = ctx.createGain();
    osc1.type = 'sine';
    osc1.frequency.setValueAtTime(587.33, now);
    gain1.gain.setValueAtTime(0.12, now);
    gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
    osc1.connect(gain1);
    gain1.connect(ctx.destination);
    osc1.start(now);
    osc1.stop(now + 0.16);

    // Second Tone: A5 (880.00 Hz)
    const osc2 = ctx.createOscillator();
    const gain2 = ctx.createGain();
    osc2.type = 'sine';
    osc2.frequency.setValueAtTime(880.00, now + 0.11);
    gain2.gain.setValueAtTime(0.15, now + 0.11);
    gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.38);
    osc2.connect(gain2);
    gain2.connect(ctx.destination);
    osc2.start(now + 0.11);
    osc2.stop(now + 0.40);
  } catch (e) {
    // Suppressed if autoplay policy blocks before first user gesture
  }
}

/**
 * Dispatches an AJAX call to mark a specific notification as read.
 */
function markNotifRead(notifId) {
  if (!notifId) return;
  fetch(`/api/notifications/mark-read/${notifId}/`, {
    method: 'POST',
    headers: {
      'X-Requested-With': 'XMLHttpRequest'
    }
  }).catch(() => {});
}

/**
 * Displays a styled, high-visibility pop-up toast in the top-right corner.
 * Supports action CTAs, sound effects, and auto-dismiss.
 */
function showAgriToast(title, message, type = 'info', actionLink = null, notifId = null) {
  let container = document.getElementById('agriToastContainer');
  if (!container) {
    container = document.createElement('div');
    container.id = 'agriToastContainer';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '99999';
    container.style.pointerEvents = 'none';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = 'agri-toast agri-card p-3 shadow-lg mb-2.5 animate-fade-in-up';
  toast.style.minWidth = '320px';
  toast.style.maxWidth = '420px';
  toast.style.borderLeft = '5px solid';
  toast.style.borderRadius = '14px';
  toast.style.backgroundColor = '#ffffff';
  toast.style.pointerEvents = 'auto';
  toast.style.boxShadow = '0 12px 30px rgba(0, 0, 0, 0.18)';
  toast.style.transition = 'all 0.35s cubic-bezier(0.16, 1, 0.3, 1)';

  let iconClass = 'bi-bell-fill text-success';
  let borderColor = '#2D6A4F';
  let badgeLabel = 'Alert';
  let badgeClass = 'badge bg-success';
  let actionBtnText = 'View Details';

  if (type === 'clarification') {
    iconClass = 'bi-patch-question-fill text-warning';
    borderColor = '#D97706';
    badgeLabel = 'Specialist Question';
    badgeClass = 'badge bg-warning text-dark';
    actionBtnText = 'Answer Question Now';
  } else if (type === 'new_query') {
    iconClass = 'bi-chat-left-dots-fill text-success';
    borderColor = '#2D6A4F';
    badgeLabel = 'New Farmer Inquiry';
    badgeClass = 'badge bg-success';
    actionBtnText = 'Open Inquiry Pool';
  } else if (type === 'farmer_reply') {
    iconClass = 'bi-reply-all-fill text-info';
    borderColor = '#0284C7';
    badgeLabel = 'Farmer Replied';
    badgeClass = 'badge bg-info text-dark';
    actionBtnText = 'Review Details';
  } else if (type === 'prescription' || type === 'advisory') {
    iconClass = 'bi-prescription2 text-success';
    borderColor = '#10B981';
    badgeLabel = 'Expert Advisory';
    badgeClass = 'badge bg-success';
    actionBtnText = 'Read Prescription';
  } else if (type === 'success') {
    iconClass = 'bi-check-circle-fill text-success';
    borderColor = '#2D6A4F';
    badgeLabel = 'Success';
    badgeClass = 'badge bg-success';
  } else if (type === 'error') {
    iconClass = 'bi-exclamation-triangle-fill text-danger';
    borderColor = '#DC2626';
    badgeLabel = 'Notice';
    badgeClass = 'badge bg-danger';
  } else if (type === 'warning') {
    iconClass = 'bi-exclamation-circle-fill text-warning';
    borderColor = '#D97706';
    badgeLabel = 'Warning';
    badgeClass = 'badge bg-warning text-dark';
  }

  toast.style.borderLeftColor = borderColor;

  let actionHtml = '';
  if (actionLink) {
    actionHtml = `
      <div class="mt-2.5 pt-2 border-top d-flex justify-content-end">
        <a href="${actionLink}" class="btn btn-sm btn-dark text-white rounded-pill px-3 py-1 fw-semibold toast-cta-btn" style="font-size: 0.78rem;">
          <span>${actionBtnText}</span> <i class="bi bi-arrow-right ms-1"></i>
        </a>
      </div>
    `;
  }

  toast.innerHTML = `
    <div class="d-flex align-items-start gap-2.5">
      <div class="p-1.5 rounded-circle bg-light d-flex align-items-center justify-content-center" style="width: 36px; height: 36px; flex-shrink: 0;">
        <i class="bi ${iconClass} fs-5"></i>
      </div>
      <div class="flex-grow-1 overflow-hidden">
        <div class="d-flex align-items-center justify-content-between gap-1 mb-1">
          <span class="${badgeClass} small py-0.5 px-2" style="font-size: 0.68rem; border-radius: 6px;">${badgeLabel}</span>
          <small class="text-muted" style="font-size: 0.72rem;">Live Alert</small>
        </div>
        <h6 class="mb-1 fw-bold text-dark fs-6" style="line-height: 1.25;">${title}</h6>
        <p class="mb-0 text-secondary small" style="line-height: 1.35; font-size: 0.82rem; word-break: break-word;">${message}</p>
        ${actionHtml}
      </div>
      <button type="button" class="btn-close btn-close-sm ms-1 toast-close-btn" aria-label="Close"></button>
    </div>
  `;

  // Dismiss toast handler
  const dismissToast = () => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(-12px)';
    setTimeout(() => {
      if (toast.parentNode) toast.remove();
    }, 320);
  };

  const closeBtn = toast.querySelector('.toast-close-btn');
  if (closeBtn) {
    closeBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (notifId) markNotifRead(notifId);
      dismissToast();
    });
  }

  const ctaBtn = toast.querySelector('.toast-cta-btn');
  if (ctaBtn) {
    ctaBtn.addEventListener('click', () => {
      if (notifId) markNotifRead(notifId);
    });
  }

  container.appendChild(toast);
  playNotificationChime();

  // Auto-dismiss after 9 seconds if not clicked
  setTimeout(() => {
    if (toast.parentNode) dismissToast();
  }, 9000);
}

/**
 * 11. Live In-App Notification Polling Engine
 * Polls the backend every 8 seconds for real-time notifications,
 * displays pop-up toasts for newly received alerts, and updates navbar badges.
 */
function initLiveNotificationEngine() {
  const STORAGE_KEY = 'agrimist_seen_notif_ids_v1';
  let seenSet = new Set();

  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (raw) {
      seenSet = new Set(JSON.parse(raw));
    }
  } catch (e) {
    seenSet = new Set();
  }

  let isFirstRun = seenSet.size === 0;

  async function poll() {
    try {
      const res = await fetch('/api/notifications/poll/', {
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      });
      if (!res.ok) return;
      const data = await res.json();
      if (data.status !== 'ok') return;

      // 1. Update navbar badge counters across farmer & agronomist portals
      const badges = document.querySelectorAll('.notification-badge-red, #navNotificationCount');
      badges.forEach(b => {
        if (data.unread_count > 0) {
          b.textContent = data.unread_count;
          b.style.display = 'inline-flex';
        } else {
          b.textContent = '0';
          b.style.display = 'none';
        }
      });

      // 2. Process incoming unread notifications
      const notifs = data.notifications || [];
      if (isFirstRun) {
        // Populate existing IDs on initial load to prevent toast explosion
        notifs.forEach(n => seenSet.add(n.id));
        isFirstRun = false;
        try {
          sessionStorage.setItem(STORAGE_KEY, JSON.stringify(Array.from(seenSet)));
        } catch (e) {}
        return;
      }

      let newlySeen = false;
      // Show newest first (reverse list order so top alert pops correctly)
      for (let i = notifs.length - 1; i >= 0; i--) {
        const n = notifs[i];
        if (!seenSet.has(n.id)) {
          seenSet.add(n.id);
          newlySeen = true;
          showAgriToast(n.title, n.message, n.type, n.link, n.id);
        }
      }

      if (newlySeen) {
        try {
          // Keep set capped to latest 100 IDs
          const list = Array.from(seenSet).slice(-100);
          sessionStorage.setItem(STORAGE_KEY, JSON.stringify(list));
        } catch (e) {}
      }
    } catch (err) {
      // Offline / network glitch safe
    }
  }

  // Initial immediate poll after 1.5s, then every 8 seconds
  setTimeout(poll, 1500);
  setInterval(poll, 8000);
}

window.showAgriToast = showAgriToast;
window.initLiveNotificationEngine = initLiveNotificationEngine;

