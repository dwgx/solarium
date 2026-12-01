import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { test } from 'node:test';
import { withServerAndBrowser } from './browser-test-support.mjs';

function startBareServer() {
  const server = createServer((_request, response) => response.end('ok'));
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => {
      const address = server.address();
      resolve({ server, url: `http://127.0.0.1:${address.port}/` });
    });
  });
}

test('server closes even when browser launch fails', { timeout: 5_000 }, async () => {
  let capturedServer;
  const start = async () => {
    const harness = await startBareServer();
    capturedServer = harness.server;
    return harness;
  };

  await assert.rejects(
    withServerAndBrowser(
      start,
      async () => assert.fail('callback must not run'),
      async () => { throw new Error('forced browser launch failure'); },
    ),
    /forced browser launch failure/,
  );
  assert.equal(capturedServer.listening, false);
});
