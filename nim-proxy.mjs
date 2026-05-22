/**
 * Minimal NIM proxy server — forwards requests to NVIDIA API.
 * Run with: node nim-proxy.mjs
 */

import http from 'http';
import https from 'https';

const PORT = 9000;
const NIM_API_KEY = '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';
const NIM_HOST = 'integrate.api.nvidia.com';

const server = http.createServer((req, res) => {
  // CORS headers for all requests
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    res.writeHead(204);
    res.end();
    return;
  }

  if (req.method === 'GET' && req.url === '/health') {
    res.writeHead(200, { 'Content-Type': 'text/plain' });
    res.end('OK');
    return;
  }

  if (req.method !== 'POST' || req.url !== '/nim/chat') {
    res.writeHead(404);
    res.end('Not found');
    return;
  }

  let body = '';
  req.on('data', chunk => { body += chunk; });
  req.on('end', () => {
    const nimReq = https.request({
      hostname: NIM_HOST,
      path: '/v1/chat/completions',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${NIM_API_KEY}`,
        'Content-Length': Buffer.byteLength(body),
      },
    }, nimRes => {
      res.writeHead(nimRes.statusCode, {
        'Content-Type': nimRes.headers['content-type'] || 'text/event-stream',
        'Cache-Control': 'no-cache',
        'Access-Control-Allow-Origin': '*',
      });
      nimRes.pipe(res);
    });

    nimReq.on('error', err => {
      console.error('[proxy] error:', err.message);
      if (!res.headersSent) {
        res.writeHead(502, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: err.message }));
      }
    });

    nimReq.write(body);
    nimReq.end();
  });
});

server.listen(PORT, () => {
  console.log(`NIM proxy running on http://localhost:${PORT}`);
  console.log(`POST http://localhost:${PORT}/nim/chat  →  NVIDIA NIM API`);
});
