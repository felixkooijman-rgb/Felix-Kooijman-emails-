'use strict';
const { planPriorities } = require('./analyze');
const { DAY_MS, todayISO, daysUntil, formatDateNL, longDateNL, relDays, escapeHtml: h, log } = require('./util');

const CATEGORY_NAMES = {
  URGENT: 'Urgent', BELANGRIJK: 'Belangrijk', ACTIE_VEREIST: 'Actie vereist', TER_INFORMATIE: 'Ter informatie',
  AFSPRAKEN_DEADLINES: 'Afspraken & deadlines', FINANCIEEL: 'Financieel', OVERIG: 'Overig',
};
const WEIGHT = { URGENT: 100, BELANGRIJK: 80, ACTIE_VEREIST: 70, AFSPRAKEN_DEADLINES: 60, FINANCIEEL: 55, TER_INFORMATIE: 20, OVERIG: 5 };
const PRIO_ORDER = { hoog: 0, middel: 1, laag: 2 };

const link = (threadId) => `https://mail.google.com/mail/u/0/#all/${threadId}`;
const sender = (t) => (t.from?.name ? `${t.from.name} <${t.from.email}>` : t.from?.email || '');
const senderShort = (t) => t.from?.name || t.from?.email || '';

function nearestDue(t, tz) {
  const ds = (t.actionItems || []).filter((i) => !i.done && i.dueDate).map((i) => ({ i, d: daysUntil(i.dueDate, tz) }))
    .filter((x) => x.d !== null && x.d >= -2).sort((a, b) => a.d - b.d);
  return ds[0] || null;
}

function score(t, cfg) {
  let s = (WEIGHT[t.category] || 0) + (t.priority || 1) * 6;
  if (t.vip) s += 25;
  if (t.impact?.financial || t.impact?.legal || t.impact?.business) s += 10;
  if (t.needsReply && !t.replied) s += 8;
  const n = nearestDue(t, cfg.timezone);
  if (n && n.d <= 1) s += 25; else if (n && n.d <= 3) s += 12;
  if (t.isMarketing) s -= 40;
  if (t.isSpam) s -= 100;
  return s;
}

/** All open action items over all conversations, with days until due. */
function openItems(state, cfg) {
  const out = [];
  for (const t of Object.values(state.threads)) {
    if (t.closedByUser || t.isSpam || t.suspicious) continue;
    for (const item of t.actionItems || []) {
      if (item.done) continue;
      const days = daysUntil(item.dueDate, cfg.timezone);
      if (days !== null && days < -2) continue;
      if (days === null && Date.now() - (t.lastActivity || 0) > 14 * DAY_MS) continue;
      out.push({ item, thread: t, days });
    }
  }
  return out.sort((a, b) => (a.days ?? 9999) - (b.days ?? 9999) || PRIO_ORDER[a.item.priority] - PRIO_ORDER[b.item.priority]);
}

function impactText(t) {
  const f = [];
  if (t.impact?.financial) f.push('financieel');
  if (t.impact?.legal) f.push('juridisch');
  if (t.impact?.business) f.push('zakelijk');
  return f.length ? `Mogelijke gevolgen: ${f.join(', ')}` : '';
}

function dueText(item, days) {
  if (!item.dueDate) return 'geen datum';
  return `${formatDateNL(item.dueDate)}${item.dueTime ? ` ${item.dueTime}` : ''} (${relDays(days)})`;
}

function fallbackPriorities(state, cfg) {
  const items = openItems(state, cfg).slice(0, 5).map(({ item, thread }) => ({ action: item.description, why: `${CATEGORY_NAMES[thread.category]} – ${senderShort(thread)}` }));
  return items;
}

/** Collects all sections as data; rendered to HTML and plain text below. */
async function collect({ cfg, state, now }) {
  const tz = cfg.timezone;
  const threads = Object.values(state.threads).filter((t) => !t.closedByUser);
  const since = Math.min(state.lastReportAt || 0, now.getTime() - DAY_MS) || now.getTime() - DAY_MS;
  const recent = threads.filter((t) => (t.lastActivity || 0) >= since || (t.analyzedAt || 0) >= since);

  const warnings = recent.filter((t) => t.suspicious);
  const changes = threads.filter((t) => t.changesOrConflicts && (t.analyzedAt || 0) >= since && !t.suspicious);

  const top = recent.filter((t) => !t.isSpam && !t.suspicious && !t.isMarketing && !['OVERIG'].includes(t.category))
    .sort((a, b) => score(b, cfg) - score(a, cfg)).slice(0, 5);

  const actions = openItems(state, cfg);

  const replies = threads.filter((t) => t.needsReply && !t.replied && t.status === 'open' && !t.suspicious)
    .sort((a, b) => score(b, cfg) - score(a, cfg));

  const upcoming = actions.filter(({ item, days }) => item.dueDate && days !== null && days >= 0 && days <= 30);

  const staleMs = cfg.staleAfterDays * DAY_MS;
  const stale = replies.filter((t) => now.getTime() - (t.lastActivity || 0) > staleMs);
  const overdue = actions.filter(({ days }) => days !== null && days < 0);
  const waiting = state.waiting || [];

  const others = recent.filter((t) => !t.suspicious && !t.isSpam && (t.isMarketing || ['TER_INFORMATIE', 'OVERIG'].includes(t.category)) && !top.includes(t));
  const shownOthers = others.filter((t) => !(t.isMarketing && t.priority <= 1)).sort((a, b) => score(b, cfg) - score(a, cfg));
  const hiddenCount = recent.filter((t) => t.isSpam).length + (others.length - shownOthers.length);

  let priorities;
  try {
    priorities = await planPriorities({
      cfg,
      today: todayISO(tz, now),
      items: [
        ...actions.slice(0, 25).map(({ item, thread, days }) => ({ actie: item.description, voor: item.counterpart || senderShort(thread), deadline: item.dueDate, dagen: days, prioriteit: item.priority, categorie: thread.category })),
        ...replies.slice(0, 15).map((t) => ({ actie: `Antwoorden op "${t.subject}"`, voor: senderShort(t), concept: t.hasDraft ? 'klaar' : 'nee', wachtDagen: Math.floor((now - t.lastActivity) / DAY_MS), categorie: t.category })),
        ...waiting.slice(0, 10).map((w) => ({ actie: `Opvolgen: "${w.subject}"`, voor: w.to, wachtDagen: w.days })),
      ],
    });
  } catch (e) {
    log('prioriteiten via Claude mislukt, eenvoudige lijst gebruikt:', e.message);
    priorities = fallbackPriorities(state, cfg);
  }

  return { tz, warnings, changes, top, actions, replies, upcoming, stale, overdue, waiting, shownOthers, hiddenCount, priorities };
}

// ---------- rendering ----------

const CSS = {
  body: 'font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#1f2328;max-width:760px;margin:0 auto;padding:16px;line-height:1.45;font-size:14px',
  h1: 'font-size:22px;margin:0 0 4px', h2: 'font-size:16px;margin:24px 0 8px;padding-bottom:4px;border-bottom:2px solid #e6e8eb',
  card: 'border:1px solid #e6e8eb;border-radius:8px;padding:10px 12px;margin:8px 0', muted: 'color:#656d76;font-size:12px',
  warn: 'border:1px solid #f1aeb5;background:#fff5f5;border-radius:8px;padding:10px 12px;margin:8px 0',
  td: 'padding:6px 8px;border-bottom:1px solid #eef0f2;vertical-align:top', th: 'padding:6px 8px;text-align:left;border-bottom:2px solid #e6e8eb;font-size:12px;color:#656d76',
};
const badge = (text, color) => `<span style="display:inline-block;padding:1px 7px;border-radius:10px;font-size:11px;font-weight:600;background:${color};color:#fff">${h(text)}</span>`;
const PRIO_COLOR = { hoog: '#cf222e', middel: '#bf8700', laag: '#57606a' };
const CAT_COLOR = { URGENT: '#cf222e', BELANGRIJK: '#bc4c00', ACTIE_VEREIST: '#8250df', AFSPRAKEN_DEADLINES: '#0969da', FINANCIEEL: '#1a7f37', TER_INFORMATIE: '#57606a', OVERIG: '#8c959f' };
const a = (t, text) => `<a href="${link(t.threadId)}" style="color:#0969da;text-decoration:none">${h(text)}</a>`;
const empty = (text) => `<p style="${CSS.muted}">${h(text)}</p>`;
const table = (head, rows) => `<table style="border-collapse:collapse;width:100%">${'<tr>'}${head.map((x) => `<th style="${CSS.th}">${h(x)}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c) => `<td style="${CSS.td}">${c}</td>`).join('')}</tr>`).join('')}</table>`;

function renderHtml(d, { cfg, now }) {
  const out = [`<div style="${CSS.body}">`, `<h1 style="${CSS.h1}">Daily Email Report</h1>`, `<div style="${CSS.muted}">Datum: ${h(longDateNL(now, d.tz))}</div>`];

  if (d.warnings.length || d.changes.length) {
    out.push(`<h2 style="${CSS.h2}">⚠️ Let op</h2>`);
    for (const t of d.warnings) out.push(`<div style="${CSS.warn}"><b>Mogelijk verdachte e-mail</b> van ${h(sender(t))}: ${a(t, t.subject)}<br>${h(t.suspiciousReason)}<br><span style="${CSS.muted}">Klik niet op links, open geen bijlagen en betaal niets voordat je dit via een andere weg hebt gecontroleerd.</span></div>`);
    for (const t of d.changes) out.push(`<div style="${CSS.card}"><b>Wijziging / tegenstrijdigheid</b> in ${a(t, t.subject)} (${h(senderShort(t))})<br>${h(t.changesOrConflicts)}</div>`);
  }

  out.push(`<h2 style="${CSS.h2}">1. Belangrijkste e-mails</h2>`);
  if (!d.top.length) out.push(empty('Geen belangrijke nieuwe e-mails sinds het vorige rapport.'));
  for (const t of d.top) {
    const n = nearestDue(t, d.tz);
    out.push(`<div style="${CSS.card}">${badge(CATEGORY_NAMES[t.category], CAT_COLOR[t.category])}${t.vip ? ` ${badge('VIP', '#0550ae')}` : ''}
      <div style="margin-top:4px"><b>${a(t, t.subject)}</b></div>
      <div style="${CSS.muted}">${h(sender(t))}</div>
      <div style="margin-top:4px">${h(t.summary)}</div>
      <div style="margin-top:4px"><i>Waarom belangrijk:</i> ${h(t.importanceReason)}</div>
      ${n ? `<div><i>Deadline:</i> ${h(dueText(n.i, n.d))}</div>` : ''}
      ${t.importantAttachments?.length ? `<div><i>Bijlagen:</i> ${h(t.importantAttachments.join(', '))}</div>` : ''}
      ${impactText(t) ? `<div style="${CSS.muted}">${h(impactText(t))}</div>` : ''}</div>`);
  }

  out.push(`<h2 style="${CSS.h2}">2. Actie vereist</h2>`);
  out.push(d.actions.length ? table(['Wat', 'Voor wie / wat', 'Deadline', 'Prioriteit'], d.actions.map(({ item, thread, days }) => [
    `${h(item.description)}${item.amount ? ` <b>(${h(item.amount)})</b>` : ''}<br><span style="${CSS.muted}">${a(thread, thread.subject)}</span>`,
    h(item.counterpart || senderShort(thread)), h(dueText(item, days)), badge(item.priority, PRIO_COLOR[item.priority]),
  ])) : empty('Geen openstaande actiepunten.'));

  out.push(`<h2 style="${CSS.h2}">3. E-mails die een antwoord vereisen</h2>`);
  out.push(d.replies.length ? table(['Afzender', 'Onderwerp', 'Wacht sinds', 'Concept'], d.replies.map((t) => [
    h(senderShort(t)), `${a(t, t.subject)}<br><span style="${CSS.muted}">${h(t.replyReason)}</span>`,
    h(relDays(-Math.floor((now - t.lastActivity) / DAY_MS))), t.hasDraft ? '✅ klaar in Concepten' : '—',
  ])) : empty('Er wacht niemand op een antwoord van je.'));

  out.push(`<h2 style="${CSS.h2}">4. Aankomende deadlines en afspraken</h2>`);
  out.push(d.upcoming.length ? table(['Wanneer', 'Wat', 'Type'], d.upcoming.map(({ item, thread, days }) => [
    `${days <= 1 ? '⚠️ ' : ''}${h(dueText(item, days))}`, `${h(item.description)}<br><span style="${CSS.muted}">${a(thread, thread.subject)}</span>`, h(item.type),
  ])) : empty('Geen deadlines of afspraken in de komende 30 dagen gevonden.'));

  out.push(`<h2 style="${CSS.h2}">5. Openstaande zaken</h2>`);
  const openRows = [
    ...d.overdue.map(({ item, thread, days }) => ['🔴 Verlopen', `${h(item.description)} – ${a(thread, thread.subject)}`, h(relDays(days))]),
    ...d.stale.map((t) => ['Nog niet beantwoord', `${h(senderShort(t))} – ${a(t, t.subject)}`, h(`${Math.floor((now - t.lastActivity) / DAY_MS)} dagen`)]),
    ...d.waiting.map((w) => ['Jij wacht op antwoord', `${h(w.to)} – ${a(w, w.subject)}`, h(`${w.days} dagen`)]),
  ];
  out.push(openRows.length ? table(['Status', 'Zaak', 'Hoe lang'], openRows) : empty('Geen zaken die al langer openstaan.'));

  out.push(`<h2 style="${CSS.h2}">6. Overige updates</h2>`);
  if (d.shownOthers.length) out.push(`<ul style="padding-left:18px;margin:0">${d.shownOthers.slice(0, 15).map((t) => `<li><b>${h(senderShort(t))}</b> – ${a(t, t.subject)}: ${h(t.summary)}</li>`).join('')}</ul>`);
  else out.push(empty('Geen overige updates.'));
  if (d.hiddenCount) out.push(`<p style="${CSS.muted}">${d.hiddenCount} spam-/marketingberichten verborgen.</p>`);

  out.push(`<h2 style="${CSS.h2}">7. Mijn prioriteiten voor vandaag</h2>`);
  out.push(d.priorities.length ? `<ol style="padding-left:20px;margin:0">${d.priorities.map((p) => `<li><b>${h(p.action)}</b><br><span style="${CSS.muted}">${h(p.why)}</span></li>`).join('')}</ol>` : empty('Niets dringends – een rustige dag.'));

  out.push(`<p style="${CSS.muted};margin-top:28px">Conceptantwoorden staan in je map Concepten; er is niets namens je verstuurd. Markeer een zaak als afgehandeld door het label <b>AI/Afgehandeld</b> aan de conversatie te geven.</p></div>`);
  return out.join('\n');
}

function renderText(d, { now }) {
  const L = [`DAILY EMAIL REPORT`, `Datum: ${longDateNL(now, d.tz)}`, ''];
  if (d.warnings.length || d.changes.length) {
    L.push('LET OP');
    d.warnings.forEach((t) => L.push(`! Mogelijk verdacht: ${t.subject} (${sender(t)}) – ${t.suspiciousReason}`));
    d.changes.forEach((t) => L.push(`! Wijziging: ${t.subject} – ${t.changesOrConflicts}`));
    L.push('');
  }
  L.push('1. BELANGRIJKSTE E-MAILS');
  if (!d.top.length) L.push('- Geen.');
  d.top.forEach((t) => {
    const n = nearestDue(t, d.tz);
    L.push(`- [${CATEGORY_NAMES[t.category]}] ${t.subject}`, `  Van: ${sender(t)}`, `  ${t.summary}`, `  Waarom: ${t.importanceReason}`);
    if (n) L.push(`  Deadline: ${dueText(n.i, n.d)}`);
    if (t.importantAttachments?.length) L.push(`  Bijlagen: ${t.importantAttachments.join(', ')}`);
  });
  L.push('', '2. ACTIE VEREIST');
  if (!d.actions.length) L.push('- Geen.');
  d.actions.forEach(({ item, thread, days }) => L.push(`- ${item.description} | voor: ${item.counterpart || senderShort(thread)} | deadline: ${dueText(item, days)} | prioriteit: ${item.priority}`));
  L.push('', '3. E-MAILS DIE EEN ANTWOORD VEREISEN');
  if (!d.replies.length) L.push('- Geen.');
  d.replies.forEach((t) => L.push(`- ${senderShort(t)}: ${t.subject} | concept: ${t.hasDraft ? 'klaar' : 'nee'}`));
  L.push('', '4. AANKOMENDE DEADLINES EN AFSPRAKEN');
  if (!d.upcoming.length) L.push('- Geen.');
  d.upcoming.forEach(({ item, days }) => L.push(`- ${dueText(item, days)}: ${item.description}`));
  L.push('', '5. OPENSTAANDE ZAKEN');
  if (!d.overdue.length && !d.stale.length && !d.waiting.length) L.push('- Geen.');
  d.overdue.forEach(({ item, days }) => L.push(`- Verlopen (${relDays(days)}): ${item.description}`));
  d.stale.forEach((t) => L.push(`- Nog niet beantwoord: ${senderShort(t)} – ${t.subject}`));
  d.waiting.forEach((w) => L.push(`- Jij wacht al ${w.days} dagen op ${w.to}: ${w.subject}`));
  L.push('', '6. OVERIGE UPDATES');
  if (!d.shownOthers.length) L.push('- Geen.');
  d.shownOthers.slice(0, 15).forEach((t) => L.push(`- ${senderShort(t)}: ${t.summary}`));
  if (d.hiddenCount) L.push(`(${d.hiddenCount} spam-/marketingberichten verborgen)`);
  L.push('', '7. MIJN PRIORITEITEN VOOR VANDAAG');
  if (!d.priorities.length) L.push('- Niets dringends.');
  d.priorities.forEach((p, i) => L.push(`${i + 1}. ${p.action} – ${p.why}`));
  return L.join('\n');
}

async function buildReport({ cfg, state, now = new Date() }) {
  const d = await collect({ cfg, state, now });
  const counts = [d.replies.length && `${d.replies.length} antwoorden`, d.actions.length && `${d.actions.length} acties`, d.warnings.length && `${d.warnings.length} verdacht`].filter(Boolean).join(', ');
  return {
    subject: `Daily Email Report – ${formatDateNL(todayISO(cfg.timezone, now))}${counts ? ` (${counts})` : ''}`,
    html: renderHtml(d, { cfg, now }),
    text: renderText(d, { now }),
    data: d,
  };
}

function buildAlert({ cfg, urgent, deadlines }) {
  const lines = [];
  const html = [`<div style="${CSS.body}"><h1 style="${CSS.h1}">⚠️ Directe aandacht nodig</h1>`];
  if (urgent.length) {
    html.push(`<h2 style="${CSS.h2}">Urgente e-mails</h2>`);
    for (const t of urgent) {
      lines.push(`URGENT: ${t.subject} (${sender(t)})`, `  ${t.summary}`, `  ${link(t.threadId)}`);
      html.push(`<div style="${CSS.warn}"><b>${a(t, t.subject)}</b><div style="${CSS.muted}">${h(sender(t))}</div>${h(t.summary)}${t.hasDraft ? '<div>✅ Conceptantwoord klaar</div>' : ''}</div>`);
    }
  }
  if (deadlines.length) {
    html.push(`<h2 style="${CSS.h2}">Deadlines binnen ${cfg.alerts.deadlineWarnHours} uur</h2>`);
    for (const { item, thread, days } of deadlines) {
      lines.push(`DEADLINE ${dueText(item, days)}: ${item.description}`);
      html.push(`<div style="${CSS.card}"><b>${h(dueText(item, days))}</b>: ${h(item.description)}<br>${a(thread, thread.subject)}</div>`);
    }
  }
  html.push('</div>');
  const first = urgent[0]?.subject || deadlines[0]?.item.description || '';
  return { subject: `⚠️ Urgent: ${first}${urgent.length + deadlines.length > 1 ? ` (+${urgent.length + deadlines.length - 1})` : ''}`, text: lines.join('\n'), html: html.join('\n') };
}

module.exports = { buildReport, buildAlert, score, openItems, renderHtml, renderText, collect };
