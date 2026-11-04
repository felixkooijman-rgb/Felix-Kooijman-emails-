'use strict';
const { Gmail } = require('./gmail');
const { parseMessage, buildRaw } = require('./mime');
const { analyzeThread, CATEGORY_LABELS } = require('./analyze');
const { loadState, saveState } = require('./state');
const { buildReport, buildAlert, score, openItems } = require('./report');
const { requireEnv } = require('./config');
const { DAY_MS, todayISO, localHour, daysUntil, hash, log } = require('./util');

const LABEL_PREFIX = 'AI';
const L = {
  category: (c) => `${LABEL_PREFIX}/${CATEGORY_LABELS[c]}`,
  suspicious: `${LABEL_PREFIX}/Verdacht`,
  draft: `${LABEL_PREFIX}/Concept klaar`,
  done: `${LABEL_PREFIX}/Afgehandeld`,
  report: `${LABEL_PREFIX}/Rapport`,
};

async function createContext(cfg) {
  requireEnv(cfg, ['gmailClientId', 'gmailClientSecret', 'gmailRefreshToken']);
  if (!process.env.ANTHROPIC_API_KEY && !process.env.ANTHROPIC_AUTH_TOKEN) throw new Error('Ontbrekende instelling: ANTHROPIC_API_KEY');
  const gmail = new Gmail({ clientId: cfg.env.gmailClientId, clientSecret: cfg.env.gmailClientSecret, refreshToken: cfg.env.gmailRefreshToken });
  const me = (await gmail.profile()).emailAddress.toLowerCase();
  const myAddrs = new Set([me, ...(cfg.owner.extraAddresses || []).map((a) => a.toLowerCase())]);
  const { state, draftId } = await loadState(gmail);
  return { cfg, gmail, me, myAddrs, state, stateDraftId: draftId };
}

const matches = (list, email) => (list || []).some((p) => {
  const pat = String(p).toLowerCase();
  return pat.startsWith('@') ? email.endsWith(pat) : email === pat || email.endsWith(`@${pat}`);
});

const isNoReply = (email) => /(^|[._-])(no-?reply|do-?not-?reply|noreply|mailer-daemon|notifications?)@/i.test(email);

function threadMessages(thread) {
  return (thread?.messages || [])
    .filter((m) => !(m.labelIds || []).some((l) => l === 'DRAFT' || l === 'SPAM' || l === 'TRASH'))
    .map(parseMessage);
}

function knownItems(state, exceptThreadId, tz) {
  const items = [];
  for (const t of Object.values(state.threads)) {
    if (t.threadId === exceptThreadId) continue;
    for (const i of t.actionItems || []) {
      const d = daysUntil(i.dueDate, tz);
      if (!i.done && d !== null && d >= 0 && d <= 60 && ['vergadering', 'afspraak', 'deadline'].includes(i.type)) items.push(i);
    }
  }
  return items.sort((a, b) => a.dueDate.localeCompare(b.dueDate)).slice(0, 40);
}

function itemId(i) {
  return hash(`${i.type}|${i.dueDate}|${i.description.toLowerCase().replace(/\W+/g, '').slice(0, 50)}`);
}

function mergeItems(oldItems = [], newItems = []) {
  return newItems.map((n) => {
    const id = itemId(n);
    const old = oldItems.find((o) => o.id === id) || oldItems.find((o) => o.type === n.type && o.dueDate && o.dueDate === n.dueDate);
    return { ...n, id, done: old?.done || false, warned: old?.warned || false };
  });
}

function recomputeStatus(t, cfg) {
  if (t.closedByUser) { t.status = 'done'; return; }
  const waitingReply = t.needsReply && !t.replied;
  const openAction = (t.actionItems || []).some((i) => {
    if (i.done) return false;
    const d = daysUntil(i.dueDate, cfg.timezone);
    if (d === null) return Date.now() - (t.lastActivity || 0) < 14 * DAY_MS;
    return d >= -2;
  });
  t.status = waitingReply || openAction ? 'open' : 'done';
}

async function ensureLabels(ctx) {
  if (!ctx.cfg.labels.enabled) return null;
  const ids = {};
  for (const c of Object.keys(CATEGORY_LABELS)) ids[c] = await ctx.gmail.ensureLabel(L.category(c));
  ids.suspicious = await ctx.gmail.ensureLabel(L.suspicious);
  ids.draft = await ctx.gmail.ensureLabel(L.draft);
  ids.done = await ctx.gmail.ensureLabel(L.done);
  ids.report = await ctx.gmail.ensureLabel(L.report);
  return ids;
}

async function createReplyDraft(ctx, record, msgs, body) {
  const { gmail, me, myAddrs } = ctx;
  const lastIncoming = [...msgs].reverse().find((m) => !myAddrs.has(m.from.email));
  if (!lastIncoming) return null;
  const to = lastIncoming.replyTo.length ? lastIncoming.replyTo : [lastIncoming.from];
  if (to.every((a) => isNoReply(a.email))) return null;
  const subject = /^(re|antw|aw)\s*:/i.test(lastIncoming.subject) ? lastIncoming.subject : `Re: ${lastIncoming.subject}`;
  const references = [lastIncoming.references, lastIncoming.messageIdHeader].filter(Boolean).join(' ');
  const raw = buildRaw({ from: me, to, subject, text: body, inReplyTo: lastIncoming.messageIdHeader, references });
  const draft = await gmail.createDraft(raw, record.threadId);
  return draft?.id || null;
}

/** Step 1-5 and 8 of the routine: fetch new mail, analyse, label, draft, refresh open items. */
async function sync(ctx) {
  const { cfg, gmail, state, myAddrs } = ctx;
  const tz = cfg.timezone;
  const now = Date.now();
  const today = todayISO(tz);
  const labelIds = await ensureLabels(ctx);
  const drafts = await gmail.draftsByThread();

  const since = state.lastSync ? state.lastSync - 2 * 3600 * 1000 : now - cfg.initialLookbackDays * DAY_MS;
  const refs = await gmail.listMessageIds(`in:inbox after:${Math.floor(since / 1000)}`, cfg.maxThreadsPerRun * 4);
  const queue = [...new Set([...(state.pending || []), ...refs.map((r) => r.threadId)])];
  const touched = new Set();
  const stats = { found: queue.length, analyzed: 0, drafts: 0, errors: 0, deferred: 0 };
  const fresh = [];
  state.pending = [];

  for (const [idx, tid] of queue.entries()) {
    if (stats.analyzed >= cfg.maxThreadsPerRun) { state.pending = queue.slice(idx); stats.deferred = state.pending.length; break; }
    let thread;
    try { thread = await gmail.getThread(tid); } catch (e) { stats.errors++; log('thread ophalen mislukt:', e.message); continue; }
    const msgs = threadMessages(thread);
    if (!msgs.length) continue;
    const last = msgs[msgs.length - 1];
    const prev = state.threads[tid];
    touched.add(tid);
    if (prev && prev.lastMessageId === last.id) continue;
    if (matches(cfg.ignoreSenders, last.from.email)) continue;

    const lastFromMe = myAddrs.has(last.from.email);
    if (lastFromMe) {
      if (prev) Object.assign(prev, { lastMessageId: last.id, lastActivity: last.internalDate, replied: true, lastFromMe: true });
      if (prev) recomputeStatus(prev, cfg);
      continue;
    }

    let a;
    try {
      a = await analyzeThread({ cfg, me: ctx.me, messages: msgs, previous: prev, knownItems: knownItems(state, tid, tz), today });
      stats.analyzed++;
    } catch (e) {
      stats.errors++;
      log('analyse mislukt:', e.message);
      continue;
    }

    const record = {
      ...(prev || { firstSeen: now, alerted: false }),
      threadId: tid,
      subject: msgs[0].subject || last.subject || '(geen onderwerp)',
      from: last.from,
      lastMessageId: last.id,
      lastActivity: last.internalDate,
      lastFromMe: false,
      messageCount: msgs.length,
      vip: matches(cfg.vipSenders, last.from.email),
      category: a.category,
      priority: a.priority,
      summary: a.summary,
      importanceReason: a.importanceReason,
      needsReply: a.needsReply,
      replyReason: a.replyReason,
      replied: false,
      isMarketing: a.isMarketing,
      isSpam: a.isSpam,
      suspicious: a.suspicious,
      suspiciousReason: a.suspiciousReason,
      impact: a.impact,
      actionItems: mergeItems(prev?.actionItems, a.actionItems),
      importantAttachments: a.importantAttachments,
      changesOrConflicts: a.changesOrConflicts,
      analyzedAt: now,
      hasDraft: drafts.has(tid),
    };
    if (record.vip && record.priority < 4) record.priority = 4;

    if (cfg.createDrafts && a.needsReply && a.draftReply.body && !a.suspicious && !record.hasDraft) {
      try {
        const id = await createReplyDraft(ctx, record, msgs, a.draftReply.body);
        if (id) { record.draftId = id; record.hasDraft = true; record.draftCreatedAt = now; stats.drafts++; }
      } catch (e) { stats.errors++; log('concept aanmaken mislukt:', e.message); }
    }

    if (labelIds) {
      const add = [labelIds[a.category]];
      if (a.suspicious) add.push(labelIds.suspicious);
      if (record.draftId && record.draftCreatedAt === now) add.push(labelIds.draft);
      if (cfg.labels.starImportant && !a.suspicious && (a.category === 'URGENT' || a.category === 'BELANGRIJK' || record.vip)) add.push('STARRED');
      try { await gmail.addThreadLabels(tid, add); } catch (e) { log('labelen mislukt:', e.message); }
    }

    recomputeStatus(record, cfg);
    state.threads[tid] = record;
    fresh.push(record);
  }

  // Step 3/6: re-check conversations that are still open (replied? marked done? draft sent?).
  const open = Object.values(state.threads).filter((t) => t.status === 'open' && !touched.has(t.threadId))
    .sort((a, b) => b.lastActivity - a.lastActivity).slice(0, cfg.maxOpenThreadsToRefresh);
  for (const t of open) {
    try {
      const thread = await gmail.getThread(t.threadId, 'metadata');
      if (!thread) { t.closedByUser = true; recomputeStatus(t, cfg); continue; }
      const labelsOnThread = new Set((thread.messages || []).flatMap((m) => m.labelIds || []));
      if (labelIds && labelsOnThread.has(labelIds.done)) t.closedByUser = true;
      const msgs = threadMessages(thread);
      const last = msgs[msgs.length - 1];
      if (last && myAddrs.has(last.from.email)) { t.replied = true; t.lastFromMe = true; }
      t.hasDraft = drafts.has(t.threadId);
      recomputeStatus(t, cfg);
    } catch (e) { log('opvolgen mislukt:', e.message); }
  }

  state.lastSync = now;
  log(`sync: ${stats.found} conversaties gevonden, ${stats.analyzed} geanalyseerd, ${stats.drafts} concepten, ${stats.deferred} uitgesteld, ${stats.errors} fouten`);
  return { fresh, stats };
}

/** Sent conversations where the owner asked something and nobody has answered yet. */
async function findWaitingOnOthers(ctx) {
  const { cfg, gmail, myAddrs } = ctx;
  const refs = await gmail.listMessageIds(`in:sent newer_than:${cfg.followUp.lookbackDays}d older_than:${cfg.followUp.afterDays}d`, 120);
  const tids = [...new Set(refs.map((r) => r.threadId))].slice(0, 50);
  const waiting = [];
  for (const tid of tids) {
    try {
      const msgs = threadMessages(await gmail.getThread(tid, 'metadata'));
      const last = msgs[msgs.length - 1];
      if (!last || !myAddrs.has(last.from.email)) continue;
      const others = last.to.filter((a) => !myAddrs.has(a.email) && !isNoReply(a.email));
      if (!others.length || !/\?/.test(last.snippet)) continue;
      const days = Math.floor((Date.now() - last.internalDate) / DAY_MS);
      if (days < cfg.followUp.afterDays) continue;
      waiting.push({ threadId: tid, to: others.map((a) => a.name || a.email).join(', '), subject: last.subject || msgs[0].subject, days });
    } catch (e) { log('opvolging verstuurde mail mislukt:', e.message); }
  }
  return waiting.sort((a, b) => b.days - a.days);
}

async function sendAlerts(ctx, { markOnly = false } = {}) {
  const { cfg, state, gmail } = ctx;
  if (!cfg.alerts.enabled) return 0;
  const urgent = Object.values(state.threads).filter((t) => t.category === 'URGENT' && t.status === 'open' && !t.alerted && !t.suspicious);
  const warnDays = Math.max(0, Math.ceil(cfg.alerts.deadlineWarnHours / 24));
  const deadlines = openItems(state, cfg).filter(({ item, days }) => !item.warned && days !== null && days >= 0 && days <= warnDays);
  if (!urgent.length && !deadlines.length) return 0;
  if (!markOnly) {
    const alert = buildAlert({ cfg, urgent, deadlines });
    await gmail.sendToSelf(alert);
  }
  urgent.forEach((t) => { t.alerted = true; });
  deadlines.forEach(({ item }) => { item.warned = true; });
  log(`waarschuwingen: ${urgent.length} urgent, ${deadlines.length} deadlines${markOnly ? ' (opgenomen in rapport)' : ' verstuurd'}`);
  return urgent.length + deadlines.length;
}

async function sendReport(ctx) {
  const { cfg, state, gmail } = ctx;
  state.waiting = await findWaitingOnOthers(ctx);
  const report = await buildReport({ cfg, state, now: new Date() });
  const sent = await gmail.sendToSelf(report);
  if (cfg.labels.enabled && sent?.id) {
    try { await gmail.addMessageLabels(sent.id, [await gmail.ensureLabel(L.report)]); } catch (e) { log('rapport labelen mislukt:', e.message); }
  }
  state.lastReportDate = todayISO(cfg.timezone);
  state.lastReportAt = Date.now();
  log('dagelijks rapport verstuurd');
  return report;
}

/** The full routine. Sends the morning report once per day after reportHour; otherwise only urgent alerts. */
async function run(cfg, { forceReport = false, noReport = false } = {}) {
  const ctx = await createContext(cfg);
  try {
    await sync(ctx);
    const reportDue = !noReport && (forceReport
      || (localHour(cfg.timezone) >= cfg.reportHour && ctx.state.lastReportDate !== todayISO(cfg.timezone)));
    // Anything urgent goes out right away; in the report run it is part of the report itself.
    await sendAlerts(ctx, { markOnly: reportDue });
    if (reportDue) await sendReport(ctx);
  } finally {
    ctx.stateDraftId = await saveState(ctx.gmail, ctx.state, ctx.stateDraftId);
  }
  return ctx;
}

module.exports = { run, sync, createContext, sendReport, sendAlerts, recomputeStatus, mergeItems, itemId, score, L };
