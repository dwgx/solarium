import assert from 'node:assert/strict';
import { existsSync, createReadStream } from 'node:fs';
import { createServer } from 'node:http';
import { join, extname, normalize } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import AxeBuilder from '@axe-core/playwright';
import { withServerAndBrowser } from './browser-test-support.mjs';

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

function startServer() {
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
    response.writeHead(200, {
      'Content-Type': MIME.get(extname(candidate)) ?? 'application/octet-stream',
      'Cache-Control': 'no-store',
      'Connection': 'close',
    });
    createReadStream(candidate).pipe(response);
  });
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => {
      const address = server.address();
      resolve({ server, url: `http://127.0.0.1:${address.port}/` });
    });
  });
}

test('root archive has no serious or critical axe violations on desktop or mobile', { timeout: 30_000 }, async () => {
  await withServerAndBrowser(startServer, async ({ harness, browser }) => {
    for (const viewport of [
      { width: 390, height: 844 },
      { width: 1440, height: 1000 },
    ]) {
      const context = await browser.newContext({ viewport, serviceWorkers: 'block' });
      try {
        const page = await context.newPage();
        await page.goto(harness.url, { waitUntil: 'networkidle' });
        const result = await new AxeBuilder({ page }).analyze();
        const blocking = result.violations.filter(({ impact }) => impact === 'serious' || impact === 'critical');
        assert.deepEqual(
          blocking.map(({ id, impact, nodes }) => ({
            id,
            impact,
            targets: nodes.map((node) => node.target),
          })),
          [],
          `axe violations at ${viewport.width}x${viewport.height}`,
        );
      } finally {
        await context.close();
      }
    }
  });
});
