/**
 * AgriMist — Progressive Web App (PWA) Client Controller
 * Handles Service Worker registration, Install Prompts, Offline Badges, and PWA Lifecycle
 */

(function () {
  'use strict';

  let deferredPrompt = null;
  const isLocalOrHttps = window.location.protocol === 'https:' || window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';

  // 1. Register Service Worker
  if ('serviceWorker' in navigator && isLocalOrHttps) {
    window.addEventListener('load', () => {
      // Determine proper sw.js path depending on Django or static folder execution
      const swUrl = window.location.pathname.startsWith('/portal') || window.location.pathname.startsWith('/farmer') || window.location.pathname.startsWith('/agronomist') || window.location.pathname.startsWith('/admin')
        ? '/sw.js'
        : (window.location.pathname.endsWith('.html') ? 'sw.js' : '/sw.js');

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

  // 2. Handle 'beforeinstallprompt' Event
  window.addEventListener('beforeinstallprompt', (e) => {
    // Prevent default mini-infobar on mobile Chrome
    e.preventDefault();
    deferredPrompt = e;
    console.log('[AgriMist PWA] beforeinstallprompt captured');

    // Show any install buttons in the UI
    updateInstallButtons(true);
  });

  // 3. Handle 'appinstalled' Event
  window.addEventListener('appinstalled', (evt) => {
    console.log('[AgriMist PWA] App was successfully installed!');
    deferredPrompt = null;
    updateInstallButtons(false);
    showToast('🎉 AgriMist is installed! Launch it anytime from your home screen or desktop.', 'success');
  });

  // 4. Update UI Install Buttons
  function updateInstallButtons(hasNativePrompt) {
    const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
    const installBtns = document.querySelectorAll('[data-pwa-install], #btnPwaInstall');
    
    installBtns.forEach((btn) => {
      if (isStandalone) {
        // App is already running in installed standalone window
        btn.classList.add('d-none');
        btn.style.display = 'none';
      } else {
        // In regular browser tab: ALWAYS show install / download button
        btn.classList.remove('d-none');
        btn.style.display = 'inline-flex';
      }
    });

    const banner = document.getElementById('pwaInstallBanner');
    if (banner) {
      if (isStandalone) {
        banner.classList.add('d-none');
      } else {
        banner.classList.remove('d-none');
      }
    }
  }

  // Global Install Handler
  window.triggerPwaInstall = async function () {
    const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
    if (isStandalone) {
      showToast('AgriMist is already installed and running as a standalone app!', 'success');
      return;
    }

    if (deferredPrompt) {
      try {
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        console.log('[AgriMist PWA] User install choice:', outcome);
        if (outcome === 'accepted') {
          showToast('🎉 Thank you for installing AgriMist! Opening app on your device...', 'success');
        }
        deferredPrompt = null;
        return;
      } catch (err) {
        console.warn('[AgriMist PWA] Prompt error, opening guide modal:', err);
      }
    }

    // Fallback: If native prompt is not currently available, open the friendly guide modal
    const modalEl = document.getElementById('pwaInstallModal');
    if (modalEl && window.bootstrap && window.bootstrap.Modal) {
      const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
      modal.show();
    } else {
      showToast('To install: click the Install icon in your browser address bar or menu (⋮) -> Install App.', 'info');
    }
  };

  // 5. Offline & Online Network Status Notifications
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

  // Run on initial load if starting offline
  if (!navigator.onLine) {
    updateNetworkStatus();
  }

  // 6. Generic Toast Notification Helper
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

  // Initialize event bindings for install buttons once DOM is loaded
  document.addEventListener('DOMContentLoaded', () => {
    updateInstallButtons(false);

    document.querySelectorAll('[data-pwa-install], #btnPwaInstall, #btnModalTriggerNativePrompt').forEach((el) => {
      el.addEventListener('click', (e) => {
        e.preventDefault();
        window.triggerPwaInstall();
      });
    });
  });
})();
