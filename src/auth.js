'use strict';
// One-time local OAuth flow that prints a Gmail refresh token.
const http = require('http');
const crypto = require('crypto');
const { requireEnv } = require('./config');

const SCOPE = 'https://www.googleapis.com/auth/gmail.modify';
const PORT = 53682;

async function authorize(cfg) {
  requireEnv(cfg, ['gmailClientId', 'gmailClientSecret']);
  const redirectUri = `http://127.0.0.1:${PORT}/callback`;
  const stateParam = crypto.randomBytes(16).toString('hex');
  const url = new URL('https://accounts.google.com/o/oauth2/v2/auth');
  url.search = new URLSearchParams({
    client_id: cfg.env.gmailClientId, redirect_uri: redirectUri, response_type: 'code', scope: SCOPE,
    access_type: 'offline', prompt: 'consent', state: stateParam,
  }).toString();

  const code = await new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const u = new URL(req.url, redirectUri);
      if (u.pathname !== '/callback') { res.writeHead(404).end(); return; }
      if (u.searchParams.get('state') !== stateParam) { res.writeHead(400).end('Ongeldige state'); return; }
      const err = u.searchParams.get('error');
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' })
        .end(err ? `<p>Toegang geweigerd: ${err}</p>` : '<p>Gelukt. Je kunt dit venster sluiten en teruggaan naar de terminal.</p>');
      server.close();
      if (err) reject(new Error(err)); else resolve(u.searchParams.get('code'));
    });
    server.listen(PORT, '127.0.0.1', () => {
      console.log('\nOpen deze link in je browser en geef toegang tot Gmail:\n');
      console.log(url.toString(), '\n');
    });
  });

  const res = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      code, client_id: cfg.env.gmailClientId, client_secret: cfg.env.gmailClientSecret, redirect_uri: redirectUri, grant_type: 'authorization_code',
    }),
  });
  const data = await res.json();
  if (!res.ok || !data.refresh_token) throw new Error(`Token ophalen mislukt: ${data.error_description || data.error || res.status}`);
  console.log('Je refresh token (zet dit als GMAIL_REFRESH_TOKEN in .env en als GitHub-secret):\n');
  console.log(data.refresh_token, '\n');
}

module.exports = { authorize };
