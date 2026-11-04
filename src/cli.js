#!/usr/bin/env node
'use strict';
const fs = require('fs');
const path = require('path');
const { loadConfig, ROOT } = require('./config');
const { run, createContext, sync } = require('./pipeline');
const { buildReport, openItems } = require('./report');
const { saveState } = require('./state');
const { authorize } = require('./auth');
const { todayISO } = require('./util');

const help = (hour) => `AI Email Manager

Gebruik: node src/cli.js <opdracht> [opties]

  auth                 Eenmalig: Gmail-toegang geven en refresh token ophalen
  run                  Dagelijkse routine: mail ophalen, analyseren, labelen, concepten maken,
                       urgente zaken direct melden en (vanaf ${hour}:00, 1x per dag) het rapport sturen
    --force-report     Rapport nu sturen, ook als het vandaag al is verstuurd
    --no-report        Alleen verwerken en waarschuwen, geen rapport
  sync                 Alleen mail verwerken (geen rapport, geen waarschuwingsmail)
  preview [--out f]    Rapport lokaal opbouwen als HTML-bestand zonder het te versturen
  status               Korte telling van openstaande zaken (zonder inhoud)
`;

async function main() {
  const [cmd, ...args] = process.argv.slice(2);
  const cfg = loadConfig();
  switch (cmd) {
    case 'auth':
      return authorize(cfg);
    case 'run':
      return run(cfg, { forceReport: args.includes('--force-report'), noReport: args.includes('--no-report') });
    case 'sync': {
      const ctx = await createContext(cfg);
      try { await sync(ctx); } finally { await saveState(ctx.gmail, ctx.state, ctx.stateDraftId); }
      return null;
    }
    case 'preview': {
      const ctx = await createContext(cfg);
      try { await sync(ctx); } finally { await saveState(ctx.gmail, ctx.state, ctx.stateDraftId); }
      const report = await buildReport({ cfg, state: ctx.state });
      const outIdx = args.indexOf('--out');
      const file = outIdx >= 0 ? args[outIdx + 1] : path.join(ROOT, 'out', `rapport-${todayISO(cfg.timezone)}.html`);
      fs.mkdirSync(path.dirname(file), { recursive: true });
      fs.writeFileSync(file, report.html);
      console.log(`Rapport opgeslagen: ${file} (niet verstuurd)`);
      return null;
    }
    case 'status': {
      const ctx = await createContext(cfg);
      const threads = Object.values(ctx.state.threads);
      console.log({
        conversaties: threads.length,
        open: threads.filter((t) => t.status === 'open').length,
        antwoordNodig: threads.filter((t) => t.needsReply && !t.replied && t.status === 'open').length,
        actiepunten: openItems(ctx.state, cfg).length,
        laatsteSync: ctx.state.lastSync ? new Date(ctx.state.lastSync).toISOString() : 'nooit',
        laatsteRapport: ctx.state.lastReportDate || 'nooit',
      });
      return null;
    }
    default:
      console.log(help(cfg.reportHour));
      return null;
  }
}

main().catch((err) => {
  console.error(`Fout: ${err.message}`);
  process.exit(1);
});
