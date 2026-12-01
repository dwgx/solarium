import { existsSync } from 'node:fs';
import { chromium } from 'playwright';

export async function launchBrowser() {
  const launchOptions = { headless: true, timeout: 10_000 };
  const requested = process.env.SOLARIUM_BROWSER_EXECUTABLE;
  if (requested) {
    if (!existsSync(requested)) {
      throw new Error(`SOLARIUM_BROWSER_EXECUTABLE does not exist: ${requested}`);
    }
    return chromium.launch({ ...launchOptions, executablePath: requested });
  }

  const bundledExecutable = chromium.executablePath();
  if (!existsSync(bundledExecutable)) {
    throw new Error(
      `Playwright Chromium is not installed: ${bundledExecutable}. ` +
      'Run `npx playwright install chromium` before browser tests.',
    );
  }
  return chromium.launch(launchOptions);
}

export async function closeServer(server) {
  if (!server) return;
  if (!server.listening) {
    server.closeIdleConnections?.();
    server.closeAllConnections?.();
    return;
  }
  await new Promise((resolve, reject) => {
    server.close((error) => {
      if (error && error.code !== 'ERR_SERVER_NOT_RUNNING') reject(error);
      else resolve();
    });
    server.closeIdleConnections?.();
    server.closeAllConnections?.();
  });
}

export async function withServerAndBrowser(startServer, callback, browserFactory = launchBrowser) {
  const harness = await startServer();
  let browser;
  try {
    browser = await browserFactory();
    return await callback({ harness, browser });
  } finally {
    if (browser) {
      await browser.close().catch(() => {});
    }
    await closeServer(harness.server);
  }
}
