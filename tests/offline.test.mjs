import assert from 'node:assert/strict';
import { createReadStream, existsSync, readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const MIME = new Map([
  ['.html', 'text/html; charset=utf-8'],
  ['.css', 'text/css; charset=utf-8'],
  ['.js', 'text/javascript; charset=utf-8'],
  ['.mjs', 'text/javascript; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'],
  ['.webmanifest', 'application/manifest+json; charset=utf-8'],
  ['.svg', 'image/svg+xml'],
  ['.png', 'image/png'],
  ['.md', 'text/markdown; charset=utf-8'],
]);

async function launchBrowser() {
  try {
    return await chromium.launch({ headless: true });
  } catch (primaryError) {
    const candidates = process.platform === 'win32' ? [
      'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
      'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    ] : [];
    const executablePath = candidates.find(existsSync);
    if (!executablePath) throw primaryError;
    return chromium.launch({ headless: true, executablePath });
  }
}

function startServer() {
  let homeVersion = 'first';
  const server = createServer((request, response) => {
    const pathname = decodeURIComponent(new URL(request.url ?? '/', 'http://127.0.0.1').pathname);
    const relative = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
    const candidate = normalize(join(ROOT, relative));
    if (!candidate.startsWith(normalize(ROOT))) {
      response.writeHead(403).end('forbidden');
      return;
    }
    if (!existsSync(candidate)) {
      response.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }).end('not found');
      return;
    }
    const headers = {
      'Content-Type': MIME.get(extname(candidate)) ?? 'application/octet-stream',
      'Cache-Control': 'no-store',
    };
    if (relative === 'index.html') {
      const html = readFileSync(candidate, 'utf8').replace(
        '</head>',
        `<meta name="audit-home-version" content="${homeVersion}">\n</head>`,
      );
      response.writeHead(200, headers).end(html);
      return;
    }
    response.writeHead(200, headers);
    createReadStream(candidate).pipe(response);
  });
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => {
      const address = server.address();
      resolve({
        server,
        url: `http://127.0.0.1:${address.port}/`,
        setHomeVersion(value) { homeVersion = value; },
      });
    });
  });
}

test('service worker keeps navigation fresh and offline fallbacks MIME-safe', async () => {
  const harness = await startServer();
  const browser = await launchBrowser();
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'allow' });
  const page = await context.newPage();
  try {
    await page.goto(harness.url, { waitUntil: 'networkidle' });
    await page.evaluate(() => navigator.serviceWorker.ready);
    await page.reload({ waitUntil: 'networkidle' });
    assert.equal(await page.evaluate(() => Boolean(navigator.serviceWorker.controller)), true);

    harness.setHomeVersion('second');
    await page.reload({ waitUntil: 'networkidle' });
    assert.equal(await page.locator('meta[name="audit-home-version"]').getAttribute('content'), 'second');

    await context.setOffline(true);
    await page.reload({ waitUntil: 'load' });
    assert.equal(await page.locator('meta[name="audit-home-version"]').getAttribute('content'), 'second');

    const subresource = await page.evaluate(async () => {
      try {
        const response = await fetch('./uncached-audit.css');
        return {
          resolved: true,
          contentType: response.headers.get('content-type'),
          status: response.status,
        };
      } catch (error) {
        return { resolved: false, message: String(error) };
      }
    });
    assert.equal(
      subresource.resolved && subresource.contentType?.includes('text/html'),
      false,
      `uncached CSS received HTML fallback: ${JSON.stringify(subresource)}`,
    );

    await page.goto(`${harness.url}artifacts/docs/research_report.md`, { waitUntil: 'load' });
    assert.match(await page.locator('body').innerText(), /模型时代的失物清单/);
  } finally {
    await context.setOffline(false);
    await context.close();
    await browser.close();
    await new Promise((resolve, reject) => harness.server.close((error) => error ? reject(error) : resolve()));
  }
});
