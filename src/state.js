'use strict';
// The agent's memory lives inside the owner's own mailbox, as a single draft without recipients.
// Nothing about the mail leaves Gmail (the repository may be public), and the draft cannot be
// sent by accident because it has no recipient.
const { buildRaw, parseMessage } = require('./mime');
const { DAY_MS } = require('./util');

const STATE_SUBJECT = 'AI Email Manager geheugen - niet verwijderen of versturen';
const BEGIN = '-----BEGIN EMAIL-MANAGER STATE-----';
const END = '-----END EMAIL-MANAGER STATE-----';

function emptyState() {
  return { version: 1, lastSync: 0, lastReportDate: '', lastReportAt: 0, threads: {}, waiting: [] };
}

async function loadState(gmail) {
  const drafts = await gmail.findDrafts(`subject:"${STATE_SUBJECT}"`);
  for (const d of drafts) {
    const full = await gmail.getDraft(d.id);
    if (!full?.message) continue;
    const msg = parseMessage(full.message);
    if (msg.subject !== STATE_SUBJECT) continue;
    const m = msg.body.match(new RegExp(`${BEGIN}\\s*([A-Za-z0-9+/=\\s]+?)\\s*${END}`));
    if (!m) continue;
    try {
      const state = JSON.parse(Buffer.from(m[1].replace(/\s+/g, ''), 'base64').toString('utf8'));
      return { state: { ...emptyState(), ...state }, draftId: d.id };
    } catch { /* corrupt: fall through and start fresh */ }
  }
  return { state: emptyState(), draftId: null };
}

function prune(state, now = Date.now()) {
  for (const [id, t] of Object.entries(state.threads)) {
    const age = now - (t.lastActivity || t.analyzedAt || 0);
    const quiet = ['TER_INFORMATIE', 'OVERIG'].includes(t.category) || t.isMarketing || t.isSpam;
    if ((t.status === 'done' && age > 30 * DAY_MS) || (quiet && age > 14 * DAY_MS) || age > 120 * DAY_MS) delete state.threads[id];
  }
  return state;
}

async function saveState(gmail, state, draftId) {
  prune(state);
  const payload = Buffer.from(JSON.stringify(state), 'utf8').toString('base64').replace(/.{1,76}/g, '$&\n');
  const text = [
    'Dit concept is het geheugen van je AI Email Manager (openstaande actiepunten, deadlines, opvolging).',
    'Niet verwijderen of versturen. Verwijder je het toch, dan begint de agent opnieuw met een lege lijst.',
    '', BEGIN, payload.trim(), END,
  ].join('\n');
  const raw = buildRaw({ subject: STATE_SUBJECT, text });
  if (draftId) {
    const res = await gmail.updateDraft(draftId, raw);
    if (res) return res.id;
  }
  const created = await gmail.createDraft(raw);
  return created.id;
}

module.exports = { STATE_SUBJECT, emptyState, loadState, saveState, prune };
