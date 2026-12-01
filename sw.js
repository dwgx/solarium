const CACHE = 'solarium-v10';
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
  './assets/solarium-social-card.png',
  './data/artifacts.json',
  './data/deployment.json',
  './ro-crate-metadata.json',
  './codemeta.json',
  './data/source-health.json',
  './docs/SOURCE_HEALTH.md',
  './docs/ARTIFACT_ERRATA.md',
  './data/software-heritage.json',
  './docs/PRESERVATION.md',
  './artifacts/finite-light.html',
  './artifacts/model-behavior-observatory.html',
  './artifacts/docs/research_report.md',
  './artifacts/docs/rubric.md',
  './docs/NIGHT_LETTERS.md',
  './docs/UNFINISHED_QUESTIONS.md',
  './docs/PLUGIN_WISHLIST.md',
  './docs/PROVENANCE.md',
  './docs/CORRECTIONS.md',
  './docs/SELF_REVIEW.md',
  './docs/RELEASE_PROCESS.md',
  './404.html'
];

async function cacheSuccessfulResponse(cache, request, response) {
  if (response.ok && response.type === 'basic') {
    await cache.put(request, response.clone());
  }
  return response;
}

async function networkFirstNavigation(request) {
  const cache = await caches.open(CACHE);
  try {
    const response = await fetch(request);
    return cacheSuccessfulResponse(cache, request, response);
  } catch {
    return (
      await cache.match(request) ||
      await cache.match('./404.html') ||
      Response.error()
    );
  }
}

async function staleWhileRevalidate(event) {
  const request = event.request;
  const cache = await caches.open(CACHE);
  const cached = await cache.match(request);
  const network = fetch(request)
    .then((response) => cacheSuccessfulResponse(cache, request, response))
    .catch(() => null);

  if (cached) {
    event.waitUntil(network);
    return cached;
  }

  return await network || Response.error();
}

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => cache.addAll(CORE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys
          .filter((key) => key.startsWith('solarium-') && key !== CACHE)
          .map((key) => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;

  const requestUrl = new URL(request.url);
  if (requestUrl.origin !== self.location.origin) return;

  if (request.mode === 'navigate') {
    event.respondWith(networkFirstNavigation(request));
    return;
  }

  event.respondWith(staleWhileRevalidate(event));
});
