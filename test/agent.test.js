'use strict';
// Offline tests: a fake Gmail mailbox and a stubbed Claude. No network, no real mail.
const test = require('node:test');
const assert = require('node:assert');

const llm = require('../src/llm');
const { Gmail } = require('../src/gmail');
const { parseMessage, buildRaw, b64urlDecode } = require('../src/mime');
const { sync, sendAlerts } = require('../src/pipeline');
const { buildReport } = require('../src/report');
const { emptyState, saveState, loadState } = require('../src/state');
const { todayISO } = require('../src/util');

const ME = 'felix@example.com';
const TZ = 'Europe/Amsterdam';
const enc = (s) => Buffer.from(s, 'utf8').toString('base64url');
const isoIn = (days) => todayISO(TZ, new Date(Date.now() + days * 864e5));

function gmailMsg({ id, threadId, from, to = ME, subject, body, ago = 1, labels = ['INBOX'], extraHeaders = [], attachments = [] }) {
  return {
    id, threadId, labelIds: labels, internalDate: String(Date.now() - ago * 3600e3), snippet: body.slice(0, 80),
    payload: {
      mimeType: 'multipart/mixed',
      headers: [{ name: 'From', value: from }, { name: 'To', value: to }, { name: 'Subject', value: subject },
        { name: 'Date', value: new Date().toUTCString() }, { name: 'Message-ID', value: `<${id}@mail>` }, ...extraHeaders],
      parts: [{ mimeType: 'text/plain', body: { data: enc(body), size: body.length } },
        ...attachments.map((f) => ({ mimeType: 'application/pdf', filename: f, body: { size: 20480, attachmentId: 'x' } }))],
    },
  };
}

function fakeGmail(threads) {
  const sent = [];
  const drafts = new Map();
  const labels = new Map();
  const added = [];
  let n = 0;
  return {
    sent, drafts, added,
    profile: async () => ({ emailAddress: ME }),
    ensureLabel: async (name) => { if (!labels.has(name)) labels.set(name, `L${labels.size}`); return labels.get(name); },
    labelId: async (name) => labels.get(name) || null,
    draftsByThread: async () => new Map([...drafts.values()].filter((d) => d.threadId).map((d) => [d.threadId, d.id])),
    listMessageIds: async (q) => (q.startsWith('in:inbox') ? Object.values(threads).map((t) => ({ id: t.messages.at(-1).id, threadId: t.id })) : []),
    getThread: async (id) => threads[id] || null,
    addThreadLabels: async (threadId, ids) => added.push({ threadId, ids }),
    addMessageLabels: async () => null,
    createDraft: async (raw, threadId) => { const id = `d${++n}`; drafts.set(id, { id, raw, threadId }); return { id }; },
    updateDraft: async (id, raw) => { if (!drafts.has(id)) return null; drafts.get(id).raw = raw; return { id }; },
    findDrafts: async () => [...drafts.values()].filter((d) => !d.threadId).map((d) => ({ id: d.id })),
    getDraft: async (id) => ({ id, message: { id: 'm', threadId: 't', payload: rawToPayload(drafts.get(id).raw) } }),
    sendToSelf: async (m) => { sent.push(m); return { id: `s${sent.length}` }; },
  };
}

function rawToPayload(raw) {
  const text = Buffer.from(raw, 'base64url').toString('utf8');
  const subject = (text.match(/^Subject: (.*)$/m) || [])[1] || '';
  const body = text.split('\r\n\r\n').slice(1).join('\n').replace(/\r?\n/g, '');
  return { mimeType: 'text/plain', headers: [{ name: 'Subject', value: subject }], body: { data: Buffer.from(Buffer.from(body, 'base64').toString('utf8')).toString('base64url') } };
}

const cfg = {
  owner: { name: 'Felix Kooijman', extraAddresses: [] }, timezone: TZ, reportHour: 8, vipSenders: ['@belangrijk.nl'], ignoreSenders: [],
  initialLookbackDays: 7, maxThreadsPerRun: 60, maxOpenThreadsToRefresh: 150, createDrafts: true, signature: 'Groet, Felix',
  replyStyle: 'kort', labels: { enabled: true, starImportant: true }, alerts: { enabled: true, deadlineWarnHours: 24 },
  followUp: { afterDays: 3, lookbackDays: 30 }, staleAfterDays: 3, env: { anthropicModel: 'test', anthropicEffort: 'low' },
};

function analysis(over) {
  return {
    category: 'TER_INFORMATIE', priority: 2, summary: 's', importanceReason: 'r', needsReply: false, replyReason: '', isMarketing: false, isSpam: false,
    suspicious: false, suspiciousReason: '', impact: { financial: false, legal: false, business: false }, actionItems: [], importantAttachments: [],
    changesOrConflicts: '', draftReply: { body: '' }, ...over,
  };
}

test('mime: parses text, attachments and builds a UTF-8 reply', () => {
  const m = parseMessage(gmailMsg({ id: 'a', threadId: 't', from: 'Jan de Vries <jan@x.nl>', subject: 'Factuur', body: 'Hoi\n\nOp 1 jan schreef Felix:\n> oud', attachments: ['factuur.pdf'] }));
  assert.equal(m.from.email, 'jan@x.nl');
  assert.equal(m.from.name, 'Jan de Vries');
  assert.equal(m.body, 'Hoi');
  assert.equal(m.attachments[0].filename, 'factuur.pdf');
  const raw = Buffer.from(buildRaw({ to: [{ name: 'Jan', email: 'jan@x.nl' }], subject: 'Re: Één vraag', text: 'Bedankt — tot snel', inReplyTo: '<a@mail>' }), 'base64url').toString();
  assert.match(raw, /Subject: =\?UTF-8\?B\?/);
  assert.match(raw, /In-Reply-To: <a@mail>/);
  assert.equal(b64urlDecode(enc('é')), 'é');
});

test('gmail client has no destructive methods and only sends to the owner', async () => {
  for (const name of ['delete', 'trash', 'archive', 'removeLabels', 'send', 'batchDelete']) assert.equal(typeof Gmail.prototype[name], 'undefined', name);
  const g = new Gmail({ clientId: 'c', clientSecret: 's', refreshToken: 'r' });
  g.accessToken = 'tok'; g.expiresAt = Date.now() + 3600e3; g.me = { emailAddress: ME };
  const calls = [];
  const orig = global.fetch;
  global.fetch = async (url, opts) => { calls.push({ url: String(url), body: opts.body }); return { ok: true, status: 200, json: async () => ({ id: 'x' }) }; };
  try { await g.sendToSelf({ subject: 'Rapport', text: 'hoi' }); } finally { global.fetch = orig; }
  const raw = Buffer.from(JSON.parse(calls[0].body).raw, 'base64url').toString();
  assert.match(raw, new RegExp(`^To: ${ME}$`, 'm'));
  assert.ok(calls[0].url.endsWith('/messages/send'));
});

test('full routine: analyse, label, draft, alert, report, state round-trip', async () => {
  const threads = {
    t1: { id: 't1', messages: [gmailMsg({ id: 'm1', threadId: 't1', from: 'Klant <klant@belangrijk.nl>', subject: 'Offerte vandaag nodig', body: 'Kun je vandaag de offerte sturen?' })] },
    t2: { id: 't2', messages: [gmailMsg({ id: 'm2', threadId: 't2', from: 'Nieuws <news@shop.nl>', subject: 'Black Friday', body: 'Korting!', extraHeaders: [{ name: 'List-Unsubscribe', value: '<x>' }] })] },
    t3: { id: 't3', messages: [gmailMsg({ id: 'm3', threadId: 't3', from: 'Bank <security@bank-verify.biz>', subject: 'Uw rekening is geblokkeerd', body: 'Klik hier en log in' })] },
    t4: { id: 't4', messages: [gmailMsg({ id: 'm4', threadId: 't4', from: 'KPN <factuur@kpn.com>', subject: 'Factuur november', body: 'Betaal voor ...', attachments: ['factuur.pdf'] })] },
  };
  const byThread = {
    t1: analysis({ category: 'URGENT', priority: 5, needsReply: true, replyReason: 'Klant vraagt offerte', summary: 'Klant wil offerte vandaag',
      actionItems: [{ description: 'Offerte sturen', type: 'deadline', dueDate: isoIn(0), dueTime: '17:00', counterpart: 'Klant', amount: '', priority: 'hoog' }],
      draftReply: { body: 'Beste klant,\n\nIk stuur de offerte vandaag. [tijd invullen]\n\nGroet, Felix' } }),
    t2: analysis({ category: 'OVERIG', priority: 1, isMarketing: true }),
    t3: analysis({ category: 'URGENT', priority: 5, suspicious: true, suspiciousReason: 'Phishing: afwijkend domein', needsReply: true, draftReply: { body: 'x' } }),
    t4: analysis({ category: 'FINANCIEEL', priority: 3, impact: { financial: true, legal: false, business: false }, importantAttachments: ['factuur.pdf'],
      actionItems: [{ description: 'Factuur KPN betalen', type: 'betaling', dueDate: isoIn(10), dueTime: '', counterpart: 'KPN', amount: '€ 45,00', priority: 'middel' }] }),
  };
  const prompts = [];
  llm.structured = async ({ user, schema }) => {
    prompts.push(user);
    if (schema.properties.priorities) return { priorities: [{ action: 'Offerte sturen naar klant', why: 'Deadline vandaag' }] };
    const tid = Object.keys(byThread).find((k) => user.includes(threads[k].messages[0].payload.headers[2].value));
    return JSON.parse(JSON.stringify(byThread[tid]));
  };

  const gmail = fakeGmail(threads);
  const ctx = { cfg, gmail, me: ME, myAddrs: new Set([ME]), state: emptyState(), stateDraftId: null };
  const { stats } = await sync(ctx);
  assert.equal(stats.analyzed, 4);
  assert.ok(prompts[0].includes('<email_thread>'));

  // Drafts: only for the genuine reply request, never for the phishing mail.
  const replyDrafts = [...gmail.drafts.values()].filter((d) => d.threadId);
  assert.deepEqual(replyDrafts.map((d) => d.threadId), ['t1']);
  const draftRaw = Buffer.from(replyDrafts[0].raw, 'base64url').toString();
  assert.match(draftRaw, /^To: (=\?UTF-8\?B\?.*\?=|Klant) <klant@belangrijk.nl>$/m);
  assert.match(draftRaw, /In-Reply-To: <m1@mail>/);
  assert.ok(gmail.sent.length === 0, 'sync alone sends nothing');
  assert.ok(gmail.added.find((x) => x.threadId === 't1').ids.includes('STARRED'));
  assert.ok(!gmail.added.find((x) => x.threadId === 't3').ids.includes('STARRED'));

  // Urgent alert outside report time.
  await sendAlerts(ctx);
  assert.equal(gmail.sent.length, 1);
  assert.match(gmail.sent[0].subject, /Urgent/);
  assert.doesNotMatch(gmail.sent[0].text, /geblokkeerd/, 'suspicious mail is not pushed as urgent');
  await sendAlerts(ctx);
  assert.equal(gmail.sent.length, 1, 'no duplicate alerts');

  const report = await buildReport({ cfg, state: ctx.state, now: new Date() });
  for (const s of ['1. Belangrijkste e-mails', '2. Actie vereist', '3. E-mails die een antwoord vereisen', '4. Aankomende deadlines', '5. Openstaande zaken', '6. Overige updates', '7. Mijn prioriteiten']) {
    assert.ok(report.html.includes(s), s);
  }
  assert.match(report.text, /Offerte sturen/);
  assert.match(report.text, /concept: klaar/);
  assert.match(report.text, /Mogelijk verdacht: Uw rekening is geblokkeerd/);
  assert.match(report.text, /€ 45,00|Factuur KPN betalen/);
  assert.match(report.text, /spam-\/marketingberichten verborgen/);

  // Re-running with no new mail does not re-analyse.
  prompts.length = 0;
  await sync(ctx);
  assert.equal(prompts.length, 0);

  // Owner replies -> conversation no longer needs a reply.
  threads.t1.messages.push(gmailMsg({ id: 'm1b', threadId: 't1', from: `Felix <${ME}>`, to: 'klant@belangrijk.nl', subject: 'Re: Offerte vandaag nodig', body: 'Hier is hij', ago: 0, labels: ['SENT'] }));
  await sync(ctx);
  assert.equal(ctx.state.threads.t1.replied, true);

  // State survives a save/load through the mailbox.
  const id = await saveState(gmail, ctx.state, null);
  const loaded = await loadState(gmail);
  assert.equal(loaded.draftId, id);
  assert.equal(Object.keys(loaded.state.threads).length, Object.keys(ctx.state.threads).length);
});
