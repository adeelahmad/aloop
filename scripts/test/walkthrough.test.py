#!/usr/bin/env python3
"""ROADMAP §4.11: the site's feature walkthrough (docs/walkthrough/), an apple.com-style scroll story where
each feature's real screen flies in as tiles, locks together and zooms into the lines that prove it.

It holds only what a real run showed: every chapter's screen and transcript come from
scripts/site/walkthrough_shots.py (the real gates on a throwaway crate), each chapter's claim (data-proof)
is in its own transcript with the exit codes the copy implies, and its spotlight is the one measured on
the render. The page loads nothing from outside, works without JavaScript (a stacked article), and the
scroll engine's pure functions keep the zoom inside the screen and drop all motion under reduced motion.

    python3 scripts/test/walkthrough.test.py
"""
import json
import os
import re
import shutil
import subprocess
from html.parser import HTMLParser

ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOCS = os.path.join(ROOT, "docs")
WALK = os.path.join(DOCS, "walkthrough")
SHOTS = os.path.join(WALK, "shots")
PASS = [0]


def ok(name):
    PASS[0] += 1
    print("ok -", name)


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.chapters, self.stack, self.bad, self.cur = [], [], [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k in ("src", "href"):
            if a.get(k) and tag in ("script", "link", "img"):
                self.refs.append((tag, a.get("rel"), a[k]))
        if tag == "section" and "ft-ch" in (a.get("class") or ""):
            self.cur = dict(a, imgs=[])
            self.chapters.append(self.cur)
        if tag == "img" and self.cur is not None:
            self.cur["imgs"].append(a)
        if tag not in ("meta", "link", "img", "br", "input"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "section":
            self.cur = None
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad.append(tag)


html = open(os.path.join(WALK, "index.html")).read()
p = P()
p.feed(html)
assert not p.bad and not p.stack, (p.bad, p.stack)
cname = open(os.path.join(DOCS, "CNAME")).read().strip()
for tag, rel, url in p.refs:
    if url.startswith(("http:", "https:", "//")):
        assert tag == "link" and rel == "canonical" and url == "https://%s/walkthrough/" % cname, (tag, url)
    else:
        assert os.path.isfile(os.path.normpath(os.path.join(WALK, url))), "missing local file: %s" % url
for css in re.findall(r"url\(([^)]+)\)", open(os.path.join(WALK, "walkthrough.css")).read()):
    assert not css.startswith(("http", "//")), css
    assert os.path.isfile(os.path.normpath(os.path.join(WALK, css.strip("'\"")))), "missing font/image: %s" % css
assert 'src="walkthrough.js"' in html and 'href="walkthrough.css"' in html
ok("docs/walkthrough/index.html is well-formed and loads nothing from outside (fonts vendored)")

manifest = json.load(open(os.path.join(SHOTS, "manifest.json")))
ids = [c["data-id"] for c in p.chapters]
assert ids == list(manifest), "the chapters are the recorded scenes, in order: %r vs %r" % (ids, list(manifest))
assert len(ids) >= 8
for c in p.chapters:
    sid = c["data-id"]
    m = manifest[sid]
    spot = [float(v) for v in c["data-spot"].split(",")]
    assert spot == m["spot"], "%s: data-spot %r is not the measured %r" % (sid, spot, m["spot"])
    assert all(0 <= v <= 1 for v in spot) and spot[0] + spot[2] <= 1.0001 and spot[1] + spot[3] <= 1.0001, (sid, spot)
    assert c["data-addr"] == m["addr"], (sid, c["data-addr"])
    assert len(c["imgs"]) == 1 and c["imgs"][0]["src"] == "shots/%s.webp" % sid, (sid, c["imgs"])
    img = c["imgs"][0]
    assert img.get("alt") and (img["width"], img["height"]) == ("1920", "1290"), (sid, img)
    with open(os.path.join(SHOTS, sid + ".webp"), "rb") as f:
        head = f.read(30)
    assert head[:4] == b"RIFF" and head[8:12] == b"WEBP", sid
ok("every chapter is a recorded scene: its screen (1920x1290 webp), title and measured spotlight")

for c in p.chapters:
    sid = c["data-id"]
    t = open(os.path.join(SHOTS, sid + ".txt")).read()
    assert c["data-proof"] in t, "%s: the claim %r is not in its transcript" % (sid, c["data-proof"])
    assert "/tmp/" not in t and "aloop-walk-" not in t, "%s: an unshortened temp path" % sid
    exits = [int(x) for x in re.findall(r"^  exit (\d+)$", t, re.M)]
    assert exits == manifest[sid]["exits"], (sid, exits)
# what each chapter's copy says the gate did, it did: a block is exit 2, an admit or a pass is exit 0
want = {"intent": [0], "plan": [2, 3, 0, 0], "red": [2, 0], "green": [2, 0], "gates": [2], "scope": [2], "modules": [0, 0, 0],
        "hosts": [0, 0]}
for sid, ex in want.items():
    assert manifest[sid]["exits"] == ex, (sid, manifest[sid]["exits"])
blocks = {"plan": "BLOCK[dispatch]", "red": "BLOCK[gate-red-verify]", "green": "BLOCK[gate-green-verify]",
          "gates": "BLOCK[gate-green-verify]", "scope": "BLOCK[gate-green-verify]"}
for sid, b in blocks.items():
    assert b in open(os.path.join(SHOTS, sid + ".txt")).read(), (sid, b)
assert "RED verified" in open(os.path.join(SHOTS, "red.txt")).read()
assert "GREEN verified" in open(os.path.join(SHOTS, "green.txt")).read()
hosts = open(os.path.join(SHOTS, "hosts.txt")).read()
assert all(re.search(r"^> %s\s+interface complete · gates enforced" % h, hosts, re.M) for h in ("claude", "codex", "dsh", "opencode"))
ok("each chapter's claim is in its own transcript, with the exit codes its copy implies (blocks exit 2)")

# the copy names nothing the transcripts do not show
for sid, words in {"gates": ["left: 4", "right: 2"], "scope": ["build.rs"], "modules": ["software", "no-todo"],
                   "red": ["1 == 1"], "green": ["#[ignore]"]}.items():
    t = open(os.path.join(SHOTS, sid + ".txt")).read()
    assert all(w in t for w in words), (sid, words)
ok("the captions' specifics (left 4/right 2, build.rs, #[ignore], 1 == 1, the software distro) are in the transcripts")

# the home page links the walkthrough
home = open(os.path.join(DOCS, "index.html")).read()
assert 'href="walkthrough/"' in home
ok("the home page links the walkthrough")

# the scroll engine's pure functions, in node (no browser): the zoom never shows past the screen's edge,
# reduced motion keeps only fades, and a browser without sticky or rAF keeps the stacked article
node = shutil.which("node")
if node:
    js = r"""
const W = require(process.argv[1]);
const spots = JSON.parse(process.argv[2]);
const out = [];
for (const [id, s] of Object.entries(spots)) {
  const z = W.zoomFor(s);
  if (!(z.s >= 1 && z.s <= 1.85)) out.push(id + ': scale ' + z.s);
  if (z.tx > 0 || z.ty > 0 || z.tx < 100 * (1 - z.s) - 1e-9 || z.ty < 100 * (1 - z.s) - 1e-9) out.push(id + ': past the edge');
}
for (const p of [0, 0.3, 0.5, 0.65, 0.8, 1]) {
  const r = W.chapterLook(p, true);
  if (r.zoom !== 0 || r.copyY !== 0 || r.barY !== 0 || r.shellS !== 1) out.push('reduced motion moves at ' + p);
}
const full = W.chapterLook(0.75, false);
if (!(full.zoom > 0.9 && full.dim > 0.9 && full.whole === 1)) out.push('no zoom/spotlight at 0.75: ' + JSON.stringify(full));
if (W.chapterLook(0, false).copy !== 0 || W.chapterLook(1, false).dev !== 0) out.push('a chapter is visible outside its scene');
if (!W.reducedFor(true, '') || W.reducedFor(true, '?motion=full') || W.reducedFor(false, '')) out.push('reducedFor');
if (W.capable({ raf: true, sticky: false }) || !W.capable({ raf: true, sticky: true })) out.push('capable');
if (W.parseSpot('0.1,0.2,0.3') !== null || W.parseSpot('0,0,2,1') !== null) out.push('parseSpot accepts junk');
for (const st of W.STYLES) for (let c = 0; c < 6; c++) for (let r = 0; r < 4; r++) {
  const t = W.tileLook(1, st, c, r, 6, 4, 3);
  if (t.f !== 1 || !/translate3d\(0\.0px,0\.0px,0\.0px\)/.test(t.tr.replace(/-0\.0/g, '0.0'))) out.push(st + ' tile ' + c + ',' + r + ' not home at p=1');
}
console.log(JSON.stringify(out));
"""
    r = subprocess.run([node, "-e", js, os.path.join(WALK, "walkthrough.js"),
                        json.dumps({k: v["spot"] for k, v in manifest.items()})], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [], r.stdout
    ok("the scroll engine: zoom stays inside the screen, reduced motion only fades, tiles land home, no-sticky falls back")
else:
    print("skip - node is not installed: the scroll engine's pure functions were not run")

css = open(os.path.join(WALK, "walkthrough.css")).read()
assert ".ft-on .ft-pin" in css and "@media (max-width:820px)" in css
assert re.search(r"reducedFor\(root\.matchMedia && root\.matchMedia\('\(prefers-reduced-motion: reduce\)'\)", open(os.path.join(WALK, "walkthrough.js")).read())
ok("the story is opt-in (html.ft-on), phones get a one-column layout, prefers-reduced-motion is read")

print("%d checks passed" % PASS[0])
