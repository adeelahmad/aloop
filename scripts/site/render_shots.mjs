// Photograph the walkthrough's terminal pages for walkthrough_shots.py:
//   node render_shots.mjs <jobs.json>
// jobs.json: [{ "html": "/abs/page.html", "png": "/abs/out.png" }, …]. Each page is 1280x860 CSS px at
// scale 1.5 (a 1920x1290 PNG). It prints one JSON object: { "<png>": [x, y, w, h] } — the box around the
// page's .pt lines (the spotlight), as fractions of the screen. The render fails if a vendored font does
// not load, so a screen never depends on the machine's fonts. Playwright comes from a local
// node_modules or the global npm root; CHROMIUM names a Chromium binary if Playwright's own is missing.
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
let pw;
try {
  pw = require('playwright');
} catch {
  pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright'));
}
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const browser = await pw.chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
const tab = await browser.newPage({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 1.5 });
await tab.route(/^https?:/, (r) => r.abort());
const spots = {};
for (const job of jobs) {
  await tab.goto(pathToFileURL(job.html).href);
  await tab.evaluate(() => document.fonts.ready);
  const bad = await tab.evaluate(() => [...document.fonts].filter((f) => f.status !== 'loaded').map((f) => f.family));
  if (bad.length) throw new Error('fonts did not load: ' + bad.join(', '));
  // shrink the type until the transcript fits the screen
  await tab.evaluate(() => {
    const t = document.querySelector('.term');
    let fs = 30;
    t.style.fontSize = fs + 'px';
    while (t.scrollHeight > innerHeight && fs > 11) { fs -= 0.5; t.style.fontSize = fs + 'px'; }
  });
  spots[job.png] = await tab.evaluate(() => {
    const hl = [...document.querySelectorAll('.pt')];
    if (!hl.length) return null;
    const pad = 10, W = innerWidth, H = innerHeight;
    let x0 = W, y0 = H, x1 = 0, y1 = 0;
    for (const n of hl) {
      const r = n.getBoundingClientRect();
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
    }
    x0 = Math.max(0, x0 - pad); y0 = Math.max(0, y0 - pad); x1 = Math.min(W, x1 + pad); y1 = Math.min(H, y1 + pad);
    return [x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H].map((v) => Math.round(v * 10000) / 10000);
  });
  await tab.screenshot({ path: job.png });
}
await browser.close();
process.stdout.write(JSON.stringify(spots));
