/**
 * AgriMist — Progressive Web App (PWA) Service Worker
 * Version: 1.0.0
 * Features:
 *  - Offline Caching of Core Shell (CSS, JS, Fonts, Images)
 *  - Network-First for dynamic agricultural query interactions with Offline Fallback
 *  - Stale-While-Revalidate for static assets
 *  - Clean Cache invalidation on new releases
 */

const CACHE_NAME = 'agrimist-v3.0.0';
const OFFLINE_URL = '/offline/';

// Critical assets to pre-cache during installation
const PRECACHE_ASSETS = [
  '/',
  OFFLINE_URL,
  '/login/',
  '/register/',
  '/farmer/',
  '/farmer/submit-query/',
  '/farmer/queries/',
  '/farmer/my-farm/',
  '/farmer/crop-guide/',
  '/agronomist/',
  '/agronomist/ai-assistance/',
  '/agronomist/new-queries/',
  '/agronomist/assigned/',
  '/agronomist/resolved/',
  '/admin-portal/',
  '/admin-portal/verify/',
  '/admin-portal/knowledge/',
  '/profile/',
  '/notifications/',
  '/support/',
  '/static/css/style.css',
  '/static/css/dashboard.css',
  '/static/js/main.js',
  '/static/js/i18n.js',
  '/static/js/pwa.js',
  '/static/manifest.json',
  '/static/images/agri-logo.svg',
  '/static/images/dashboard-banner.svg',
  '/static/images/farmer-login.svg',
  '/static/images/farmer-mobile.svg',
  '/static/images/crop-rice.svg',
  '/static/images/crop-wheat.svg',
  '/static/images/crop-tomato.svg',
  '/static/images/crop-cotton.svg',
  '/static/images/crop-sugarcane.svg',
  '/static/images/crop-other.svg',
  '/static/images/symptom-yellow-leaves.svg',
  '/static/images/symptom-spots.svg',
  '/static/images/symptom-insects.svg',
  '/static/images/symptom-drying.svg',
  '/static/images/symptom-slow-growth.svg',
  '/static/images/symptom-other.svg',
  '/static/images/tomato-diseased.svg',
  '/static/images/success-farm.svg',
  '/static/images/pwa-icon-192.png',
  '/static/images/pwa-icon-512.png',
  '/static/images/pwa-icon-maskable-192.png',
  '/static/images/pwa-icon-maskable-512.png',
  '/static/images/apple-touch-icon.png',
  '/static/images/farm-illustration.svg',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css',
  'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js',
  'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap'
];

// Install Event — Pre-cache static assets
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      // Use addAll with error resilience
      return Promise.allSettled(
        PRECACHE_ASSETS.map((url) => {
          return cache.add(url).catch((err) => {
            console.warn('[AgriMist SW] Failed to cache:', url, err);
          });
        })
      );
    }).then(() => self.skipWaiting())
  );
});

// Activate Event — Clean up stale caches
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((name) => {
          if (name !== CACHE_NAME) {
            console.log('[AgriMist SW] Removing old cache:', name);
            return caches.delete(name);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

// Fetch Event — Smart caching strategies
self.addEventListener('fetch', (event) => {
  const request = event.request;
  const url = new URL(request.url);

  // Skip non-GET requests and browser extensions
  if (request.method !== 'GET' || !request.url.startsWith('http')) {
    return;
  }

  // 1. Navigation requests (HTML pages) -> Network first, fallback to cache, then offline.html
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((networkResponse) => {
          if (networkResponse && networkResponse.status === 200) {
            const responseClone = networkResponse.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, responseClone));
          }
          return networkResponse;
        })
        .catch(async () => {
          const cachedResponse = await caches.match(request, { ignoreSearch: true });
          if (cachedResponse) {
            return cachedResponse;
          }
          // Fallback to offline page
          const offlinePage = await caches.match(OFFLINE_URL, { ignoreSearch: true });
          if (offlinePage) {
            return offlinePage;
          }
          // Standalone fallback if offline URL not matched
          return caches.match('/', { ignoreSearch: true });
        })
    );
    return;
  }

  // 2. Static Assets (CSS, JS, Fonts, Images) -> Stale-While-Revalidate
  const isStaticAsset =
    url.pathname.startsWith('/static/') ||
    url.hostname.includes('cdn.jsdelivr.net') ||
    url.hostname.includes('fonts.googleapis.com') ||
    url.hostname.includes('fonts.gstatic.com') ||
    request.destination === 'style' ||
    request.destination === 'script' ||
    request.destination === 'image' ||
    request.destination === 'font';

  if (isStaticAsset) {
    event.respondWith(
      caches.match(request, { ignoreSearch: false }).then((cachedResponse) => {
        const fetchPromise = fetch(request)
          .then((networkResponse) => {
            if (networkResponse && networkResponse.status === 200) {
              const responseClone = networkResponse.clone();
              caches.open(CACHE_NAME).then((cache) => cache.put(request, responseClone));
            }
            return networkResponse;
          })
          .catch(() => {
            // Static asset fetch failed and not in cache, fallback gracefully
          });

        return cachedResponse || fetchPromise;
      })
    );
    return;
  }

  // 3. Default: Network with Cache fallback
  event.respondWith(
    fetch(request).catch(() => caches.match(request, { ignoreSearch: true }))
  );
});

// Listen for client skipWaiting request
self.addEventListener('message', (event) => {
  if (event.data && event.data.action === 'skipWaiting') {
    self.skipWaiting();
  }
});
