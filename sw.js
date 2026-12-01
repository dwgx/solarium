const CACHE = 'solarium-v3';
const CORE = [
  './',
  './index.html',
  './styles.css',
  './app.js',
  './src/core.js',
  './manifest.webmanifest',
  './assets/solarium-mark.svg',
  './assets/solarium-icon-192.png',
  './assets/solarium-icon-512.png',
  './data/artifacts.json',
  './data/deployment.json',
  './ro-crate-metadata.json',
  './artifacts/finite-light.html',
  './artifacts/model-behavior-observatory.html',
  './artifacts/docs/research_report.md',
  './artifacts/docs/rubric.md',
  './docs/NIGHT_LETTERS.md',
  './docs/UNFINISHED_QUESTIONS.md',
  './docs/PLUGIN_WISHLIST.md',
  './docs/PROVENANCE.md',
  './docs/CORRECTIONS.md',
  './404.html'
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const requestUrl = new URL(event.request.url);
  if (requestUrl.origin !== self.location.origin) return;

  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request).then((response) => {
      if (response.ok && response.type === 'basic') {
        const copy = response.clone();
        caches.open(CACHE).then((cache) => cache.put(event.request, copy));
      }
      return response;
    }).catch(() => caches.match('./404.html')))
  );
});
