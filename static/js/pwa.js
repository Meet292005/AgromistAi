/**
 * AgriMist — Progressive Web App (PWA) Client Controller
 * Version: 3.1.0 (Full Mobile, Android & iOS Support)
 * Handles Service Worker registration, Native Prompts, Platform Detection,
 * iOS Add-to-Home-Screen Guidance, Floating Mobile Install Bar, and Offline Sync.
 */

(function () {
  'use strict';

  let deferredPrompt = null;
  const isLocalOrHttps = window.location.protocol === 'https:' || window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';

  // Device & Platform Detection
  const isIOS = (/iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) && !window.MSStream;
  const isAndroid = /Android/i.test(navigator.userAgent);
  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  const isMobile = isIOS || isAndroid || (window.innerWidth <= 768);

  // 1. Register Service Worker
  if ('serviceWorker' in navigator && isLocalOrHttps) {
    window.addEventListener('load', () => {
      const swUrl = '/sw.js';

      navigator.serviceWorker
        .register(swUrl, { scope: '/' })
        .then((registration) => {
          console.log('[AgriMist PWA] Service Worker registered with scope:', registration.scope);

          // Check for service worker updates
          registration.addEventListener('updatefound', () => {
            const newWorker = registration.installing;
            if (newWorker) {
              newWorker.addEventListener('statechange', () => {
                if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                  showToast('App update available! Refresh to get latest farming features.', 'info');
                }
              });
            }
          });
        })
        .catch((error) => {
          console.warn('[AgriMist PWA] Service Worker registration failed:', error);
        });
    });
  }

  // 2. Handle 'beforeinstallprompt' Event (Chromium Android, Chrome/Edge Desktop)
  window.addEventListener('beforeinstallprompt', (e) => {
    // Prevent default mini-infobar on mobile Chrome
    e.preventDefault();
    deferredPrompt = e;
    console.log('[AgriMist PWA] beforeinstallprompt captured successfully');

    // Show any install buttons in the UI
    updateInstallButtons();
  });

  // 3. Handle 'appinstalled' Event
  window.addEventListener('appinstalled', (evt) => {
    console.log('[AgriMist PWA] App was successfully installed!');
    deferredPrompt = null;
    updateInstallButtons();
    showToast('🎉 AgriMist is installed! Launch it anytime from your home screen or desktop.', 'success');
  });

  // 4. Update UI Install Buttons & Mobile Floating Bar
  function updateInstallButtons() {
    const standaloneActive = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
    const installBtns = document.querySelectorAll('[data-pwa-install], #btnPwaInstall');
    const mobileBottomBar = document.getElementById('pwaMobileBottomBar');

    installBtns.forEach((btn) => {
      if (standaloneActive) {
        // App is already running in installed standalone window
        btn.classList.add('d-none');
        btn.style.display = 'none';
      } else {
        // In regular browser tab: ALWAYS show install / download button
        btn.classList.remove('d-none');
        btn.style.display = 'inline-flex';
      }
    });

    // Mobile bottom install bar
    if (mobileBottomBar) {
      const isDismissed = sessionStorage.getItem('agrimist_pwa_bar_dismissed') === '1';
      if (!standaloneActive && isMobile && !isDismissed) {
        mobileBottomBar.classList.remove('d-none');
      } else {
        mobileBottomBar.classList.add('d-none');
      }
    }
  }

  // 5. Activate Platform-Specific Tab in Modal
  function activatePlatformTab() {
    let tabBtnId = 'tab-btn-desktop';
    if (isIOS) {
      tabBtnId = 'tab-btn-ios';
    } else if (isAndroid) {
      tabBtnId = 'tab-btn-android';
    }

    const tabBtn = document.getElementById(tabBtnId);
    if (tabBtn && window.bootstrap && window.bootstrap.Tab) {
      const bsTab = bootstrap.Tab.getOrCreateInstance(tabBtn);
      bsTab.show();
    }
  }

  // 6. Global Install Handler
  window.triggerPwaInstall = async function () {
    const standaloneActive = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
    if (standaloneActive) {
      showToast('AgriMist is already installed and running as a standalone app!', 'success');
      return;
    }

    // A) If Chromium native beforeinstallprompt prompt is available (Android Chrome, Desktop Chrome/Edge)
    if (deferredPrompt) {
      try {
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        console.log('[AgriMist PWA] User install choice outcome:', outcome);
        if (outcome === 'accepted') {
          showToast('🎉 Thank you for installing AgriMist! Opening app on your device...', 'success');
        }
        deferredPrompt = null;
        return;
      } catch (err) {
        console.warn('[AgriMist PWA] Prompt execution error, falling back to guide modal:', err);
      }
    }

    // B) If on iOS or native prompt is not active, open platform-specific guidance modal
    const modalEl = document.getElementById('pwaInstallModal');
    if (modalEl && window.bootstrap && window.bootstrap.Modal) {
      const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
      activatePlatformTab();
      modal.show();

      if (isIOS) {
        showToast('On iPhone / iPad: Tap Safari’s Share button (⎋), then "Add to Home Screen".', 'info');
      }
    } else {
      if (isIOS) {
        showToast('To install on iPhone: Tap Safari Share button (⎋) -> "Add to Home Screen".', 'info');
      } else {
        showToast('To install: Open browser menu (⋮) -> "Install App" or "Add to Home Screen".', 'info');
      }
    }
  };

  // 7. Offline & Online Network Status Notifications
  function updateNetworkStatus() {
    const isOnline = navigator.onLine;
    let badge = document.getElementById('networkStatusPill');

    if (!isOnline) {
      if (!badge) {
        badge = document.createElement('div');
        badge.id = 'networkStatusPill';
        badge.className = 'network-status-banner shadow-sm';
        badge.innerHTML = `
          <div class="d-flex align-items-center justify-content-between gap-3 px-3 py-1.5 bg-warning text-dark border-bottom small fw-semibold">
            <div class="d-flex align-items-center gap-2">
              <i class="bi bi-wifi-off fs-6"></i>
              <span>Offline Mode Active &bull; Rural cache enabled. Past queries and emergency guides remain available.</span>
            </div>
            <a href="tel:18001801551" class="btn btn-sm btn-dark text-white rounded-pill px-2 py-0" style="font-size: 0.72rem;">
              <i class="bi bi-telephone"></i> Helpline: 1800-180-1551
            </a>
          </div>
        `;
        document.body.prepend(badge);
      }
      showToast('⚠️ Network disconnected: Running in offline cached mode.', 'warning');
    } else {
      if (badge) {
        badge.remove();
        showToast('🟢 Connection restored! Live agronomist synchronization active.', 'success');
      }
    }
  }

  window.addEventListener('online', updateNetworkStatus);
  window.addEventListener('offline', updateNetworkStatus);

  if (!navigator.onLine) {
    updateNetworkStatus();
  }

  // 8. Generic Toast Notification Helper
  function showToast(message, type = 'info') {
    let container = document.getElementById('agriMistToastContainer');
    if (!container) {
      container = document.createElement('div');
      container.id = 'agriMistToastContainer';
      container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
      container.style.zIndex = '9999';
      document.body.appendChild(container);
    }

    const toastEl = document.createElement('div');
    const bgClass = type === 'success' ? 'bg-success text-white' : type === 'warning' ? 'bg-warning text-dark' : 'bg-dark text-white';
    toastEl.className = `toast align-items-center ${bgClass} border-0 shadow-lg mb-2`;
    toastEl.setAttribute('role', 'alert');
    toastEl.setAttribute('aria-live', 'assertive');
    toastEl.setAttribute('aria-atomic', 'true');
    toastEl.innerHTML = `
      <div class="d-flex">
        <div class="toast-body small fw-semibold">
          ${message}
        </div>
        <button type="button" class="btn-close ${type === 'warning' ? '' : 'btn-close-white'} me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
      </div>
    `;

    container.appendChild(toastEl);
    if (window.bootstrap && window.bootstrap.Toast) {
      const bsToast = new window.bootstrap.Toast(toastEl, { delay: 4500 });
      bsToast.show();
      toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
    } else {
      setTimeout(() => toastEl.remove(), 4500);
    }
  }

  // Expose global notification
  window.showAgriMistToast = showToast;

  // 9. Event Listeners Initialization on DOMContentLoaded
  document.addEventListener('DOMContentLoaded', () => {
    updateInstallButtons();

    // Trigger installation from any [data-pwa-install] or #btnPwaInstall
    document.querySelectorAll('[data-pwa-install], #btnPwaInstall, #btnPwaMobileInstall').forEach((el) => {
      el.addEventListener('click', (e) => {
        e.preventDefault();
        window.triggerPwaInstall();
      });
    });

    // Android modal prompt trigger
    const btnModalNative = document.getElementById('btnModalTriggerNativePrompt');
    if (btnModalNative) {
      btnModalNative.addEventListener('click', async (e) => {
        e.preventDefault();
        if (deferredPrompt) {
          try {
            deferredPrompt.prompt();
            const { outcome } = await deferredPrompt.userChoice;
            if (outcome === 'accepted') {
              showToast('🎉 AgriMist is installing...', 'success');
            }
            deferredPrompt = null;
          } catch (err) {
            console.warn('[AgriMist PWA] Android trigger error:', err);
          }
        } else {
          showToast('Tap Chrome Menu (⋮) -> "Install app" or "Add to Home screen"', 'info');
        }
      });
    }

    // Desktop modal prompt trigger
    const btnModalDesktop = document.getElementById('btnModalTriggerDesktopPrompt');
    if (btnModalDesktop) {
      btnModalDesktop.addEventListener('click', async (e) => {
        e.preventDefault();
        if (deferredPrompt) {
          try {
            deferredPrompt.prompt();
            const { outcome } = await deferredPrompt.userChoice;
            if (outcome === 'accepted') {
              showToast('🎉 AgriMist is installing on desktop...', 'success');
            }
            deferredPrompt = null;
          } catch (err) {
            console.warn('[AgriMist PWA] Desktop trigger error:', err);
          }
        } else {
          showToast('Look for the Install icon in your browser address bar (top right).', 'info');
        }
      });
    }

    // Mobile Bottom Bar Dismiss
    const btnDismissBar = document.getElementById('btnPwaDismissMobileBar');
    if (btnDismissBar) {
      btnDismissBar.addEventListener('click', () => {
        const bar = document.getElementById('pwaMobileBottomBar');
        if (bar) {
          bar.classList.add('d-none');
        }
        sessionStorage.setItem('agrimist_pwa_bar_dismissed', '1');
      });
    }

    // Modal show listener: auto-select platform tab
    const modalEl = document.getElementById('pwaInstallModal');
    if (modalEl) {
      modalEl.addEventListener('show.bs.modal', () => {
        activatePlatformTab();
      });
    }
  });
})();
