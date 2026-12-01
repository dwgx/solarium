import { existsSync } from 'node:fs';
import { chromium } from 'playwright';

export async function launchBrowser() {
  const requested = process.env.SOLARIUM_BROWSER_EXECUTABLE;
  if (requested) {
    if (!existsSync(requested)) {
      throw new Error(`SOLARIUM_BROWSER_EXECUTABLE does not exist: ${requested}`);
    }
    return chromium.launch({ headless: true, executablePath: requested });
  }

  try {
    return await chromium.launch({ headless: true });
  } catch (primaryError) {
    const candidates = process.platform === 'win32' ? [
      'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
      'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
      `${process.env.LOCALAPPDATA ?? ''}/Microsoft/Edge/Application/msedge.exe`,
      'C:/Program Files/Google/Chrome/Application/chrome.exe',
      'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
      `${process.env.LOCALAPPDATA ?? ''}/Google/Chrome/Application/chrome.exe`,
    ] : [];
    const executablePath = candidates.find((candidate) => candidate && existsSync(candidate));
    if (!executablePath) throw primaryError;
    return chromium.launch({ headless: true, executablePath });
  }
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
