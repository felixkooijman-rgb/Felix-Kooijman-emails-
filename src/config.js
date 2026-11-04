'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');

function loadDotEnv() {
  const file = path.join(ROOT, '.env');
  if (!fs.existsSync(file)) return;
  for (const line of fs.readFileSync(file, 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
    if (!m || process.env[m[1]] !== undefined) continue;
    process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}

function loadConfig() {
  loadDotEnv();
  const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config', 'agent.config.json'), 'utf8'));
  cfg.env = {
    gmailClientId: process.env.GMAIL_CLIENT_ID || '',
    gmailClientSecret: process.env.GMAIL_CLIENT_SECRET || '',
    gmailRefreshToken: process.env.GMAIL_REFRESH_TOKEN || '',
    anthropicModel: process.env.ANTHROPIC_MODEL || 'claude-opus-5-5',
    anthropicEffort: process.env.ANTHROPIC_EFFORT || 'medium',
  };
  return cfg;
}

function requireEnv(cfg, keys) {
  const missing = keys.filter((k) => !cfg.env[k]);
  if (missing.length) {
    const names = { gmailClientId: 'GMAIL_CLIENT_ID', gmailClientSecret: 'GMAIL_CLIENT_SECRET', gmailRefreshToken: 'GMAIL_REFRESH_TOKEN' };
    throw new Error(`Ontbrekende instellingen: ${missing.map((k) => names[k] || k).join(', ')}`);
  }
}

module.exports = { ROOT, loadConfig, requireEnv };
