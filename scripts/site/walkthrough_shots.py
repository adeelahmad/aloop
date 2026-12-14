#!/usr/bin/env python3
"""The site's feature walkthrough (docs/walkthrough/): photograph aloop doing each thing it claims.

Every screen is a REAL run: this script builds a throwaway Rust project (the conformance fixture's
`calc` crate, ROADMAP §6), runs the real aloop commands and gates on it, and records what they print.
Nothing on a screen is typed by hand. For each scene it writes

    docs/walkthrough/shots/<id>.txt     the transcript (commands, output, exit codes), paths shortened
    docs/walkthrough/shots/<id>.webp    the transcript drawn in the brand's terminal, 1920x1290
    docs/walkthrough/shots/manifest.json  each scene's spotlight (x, y, w, h as fractions of the screen):
                                        the lines that prove the scene's point, measured on the render

and writes the measured spotlights into the page's data-spot attributes (docs/walkthrough/index.html).
scripts/test/walkthrough.test.py checks that each chapter's claim (data-proof) is in its transcript and
its spotlight matches the manifest. Needs cargo, git, node with Playwright (Chromium) and Pillow.

    python3 scripts/site/walkthrough_shots.py            # capture and render every scene
    python3 scripts/site/walkthrough_shots.py --text     # capture only, print the transcripts
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.realpath(os.path.join(HERE, "..", ".."))
BIN = os.path.join(REPO, "plugin", "libexec")
OUT = os.path.join(REPO, "docs", "walkthrough", "shots")
sys.path.insert(0, os.path.join(REPO, "scripts", "test", "fixtures"))
from mission_fixture import say  # noqa: E402  (the human's typed line, through the real prompt hook)

T = os.path.realpath(tempfile.mkdtemp(prefix="aloop-walk-"))
HOME = os.path.join(T, "home")
_home = os.path.expanduser("~")
ENV = dict(os.environ, HOME=HOME, PYTHONDONTWRITEBYTECODE="1", CARGO_TERM_COLOR="never", NO_COLOR="1",
           RUSTUP_HOME=os.environ.get("RUSTUP_HOME", os.path.join(_home, ".rustup")),
           CARGO_HOME=os.environ.get("CARGO_HOME", os.path.join(_home, ".cargo")),
           CARGO_TARGET_DIR=os.path.join(T, "target"), CLAUDE_PLUGIN_ROOT=os.path.join(REPO, "plugin"))
for k in ("AGENTIC_HOST", "SKIP_HOOKS", "STORY_DIR", "AGENT_ROLE", "REPO_DIR", "BASE_REF", "SCOPE_GLOBS",
          "CLAUDE_PLUGIN_DATA", "XDG_DATA_HOME", "CLAUDECODE", "CLAUDE_ENV_FILE"):
    ENV.pop(k, None)
ENV["PATH"] = BIN + os.pathsep + ENV.get("PATH", "")
MAIN = os.path.join(T, "calc")
STORY = os.path.join(MAIN, "docs", "agents", "sprint1", "s1-01-calc")

LIB = "pub fn add(a: i32, b: i32) -> i32 {\n    a + b\n}\n"
SHIM = "// aloop RED shim\npub fn sub(_a: i32, _b: i32) -> i32 {\n    0\n}\n"
RED_TEST = "mod common;\n\n#[test]\nfn sub_works() {\n    assert_eq!(common::sub(3, 1), 2);\n}\n"
GREEN_TEST = "#[test]\nfn sub_works() {\n    assert_eq!(calc::sub(3, 1), 2);\n}\n"
GREEN_LIB = LIB + "\npub fn sub(a: i32, b: i32) -> i32 {\n    a - b\n}\n"


def sh(*args, cwd=MAIN, env=None, inp=None):
    r = subprocess.run(args, cwd=cwd, env=env or ENV, capture_output=True, text=True, input=inp)
    if r.returncode != 0:
        raise SystemExit("setup failed: %s\n%s%s" % (" ".join(args), r.stdout, r.stderr))
    return r


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def short(text):
    """Temp paths read as the user's own: <tmp>/calc -> ~/calc, a worker's worktree -> ~/calc/.worktrees/…"""
    text = re.sub(re.escape(T) + r"/wt(\d+)", r"~/calc/.worktrees/S1-01-T1-\1", text)
    text = text.replace(MAIN, "~/calc").replace(HOME, "~").replace(T, "~")
    text = re.sub(r"thread '(\w+)' \(\d+\)", r"thread '\1'", text)       # the OS thread id changes every run
    return text.replace(os.path.join(REPO, "plugin"), "~/.claude/plugins/aloop")


WIDE = 200                                       # a longer line is cut, marked " …"


class Scene:
    def __init__(self, sid, addr, point):
        """point: a regex of the output lines the spotlight frames (the scene's proof)."""
        self.id, self.addr, self.point, self.lines, self.exits = sid, addr, point, [], []

    def note(self, text):
        self.lines.append(("note", text))

    def run(self, shown, argv, cwd=MAIN, env=None, inp=None, keep=None, hl=None, limit=14):
        """Run argv for real; show `shown` as the prompt line. keep: a regex of output lines worth the
        screen (default every line); hl: a regex of the lines that prove the point (the spotlight)."""
        r = subprocess.run(argv, cwd=cwd, env=env or ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, input=inp)
        self.lines.append(("cmd", shown))
        out = [short(x) for x in r.stdout.splitlines() if x.strip()]
        out = [x if len(x) <= WIDE else x[:WIDE - 2].rstrip() + " …" for x in out]
        if keep:
            out = [x for x in out if re.search(keep, x)]
        for x in out[:limit]:
            self.lines.append(("hl" if hl and re.search(hl, x) else "out", x))
        if len(out) > limit:
            self.lines.append(("out", "… %d more lines" % (len(out) - limit)))
        self.lines.append(("exit", "exit %d" % r.returncode))
        self.exits.append(r.returncode)
        return r

    def text(self):
        pre = {"cmd": "$ ", "out": "  ", "hl": "> ", "exit": "  ", "note": "# "}
        return "\n".join(pre[k] + v for k, v in self.lines) + "\n"


# ---------------------------------------------------------------- the project
def setup():
    os.makedirs(MAIN)
    os.makedirs(HOME)
    sh("git", "init", "-q", "-b", "main")
    sh("git", "config", "user.email", "ada@example.com")
    sh("git", "config", "user.name", "Ada")
    write(os.path.join(MAIN, "Cargo.toml"), '[package]\nname = "calc"\nversion = "0.1.0"\nedition = "2021"\n\n[workspace]\n')
    write(os.path.join(MAIN, "src", "lib.rs"), LIB)
    write(os.path.join(MAIN, "tests", "add.rs"), "#[test]\nfn add_works() {\n    assert_eq!(calc::add(1, 2), 3);\n}\n")
    write(os.path.join(MAIN, ".gitignore"), ".agentic/\n.aladdin/\ndocs/agents/\ntarget/\n")
    sh("git", "add", "-A")
    sh("git", "commit", "-qm", "init")
    write(os.path.join(STORY, "init.md"), "---\ntype: init\n---\n# init\n\n## S1-01-T1 · attempt 1 · supervisor · 2026-12-01T00:00:00Z\ncontract\n")
    write(os.path.join(MAIN, "standards.md"), "# standards\n\n## Gate matrix\n\n```\ncargo test --workspace\n```\n")


def report(role, rows):
    table = "\n".join("| %s | %s |" % r for r in rows)
    write(os.path.join(STORY, "output.md"),
          "---\ntype: output\n---\n# output\n\n## S1-01-T1 · attempt 1 · %s · 2026-12-01T00:01:00Z\n"
          "### Summary\nwork\n### Result\n| Check | Status |\n|---|---|\n%s\nregressed=0\n### Next\nnext\n" % (role, table))


N = [0]


def worktree(role, scope=""):
    N[0] += 1
    wt = os.path.join(T, "wt%d" % N[0])
    sh("git", "worktree", "add", "-q", "-b", "aloop/S1-01-T1-%d" % N[0], wt)
    write(os.path.join(wt, ".aladdin", "task.env"),
          "TASK_ID=S1-01-T1\nATTEMPT=1\nAGENT_ROLE=%s\nSTORY_DIR=%s\nBASE_REF=main\nSCOPE_GLOBS='%s'\n" % (role, STORY, scope))
    return wt


def commit(wt, msg):
    sh("git", "add", "-A", cwd=wt)
    sh("git", "commit", "-qm", msg, cwd=wt)


def gate(scene, name, wt, role, hl, keep=None):
    """A worker stops: the host's SubagentStop hook runs the gate (exit 2 blocks the stop)."""
    env = dict(ENV, REPO_DIR=wt, STANDARDS_FILE=os.path.join(MAIN, "standards.md"))
    payload = json.dumps({"hook_event_name": "SubagentStop", "session_id": "s1", "agent_id": "a1", "agent_type": "aloop:" + role})
    return scene.run("aloop %s    # SubagentStop: the %s stops" % (name, role), ["aloop", name], cwd=wt, env=env,
                     inp=payload, hl=hl, keep=keep)


# ---------------------------------------------------------------- the scenes
def s_intent():
    s = Scene("intent", "~/calc · aladdin", r"intent recorded|^\s*/aladdin")
    s.run('aladdin "add sub(a, b) to calc, test-first"', ["aladdin", "add sub(a, b) to calc, test-first"],
          hl=r"intent recorded|^\s*/aladdin")
    return s


def s_plan():
    s = Scene("plan", "~/calc · plan approval", r"has not approved|^\s*To get it")
    p = os.path.join(T, "planned")
    os.makedirs(os.path.join(p, ".aladdin", "state", "tasks"))
    sh("git", "init", "-q", cwd=p)
    write(os.path.join(p, "docs/agents/defaults.md"),
          "---\ntype: agentic-defaults\n---\n```conf\nAGENTIC_MODEL_PLANNING=haiku\nAGENTIC_MODEL_WORKER=haiku\n```\n")
    sd, sid = "docs/agents/sprint1", "s1-01-sub"
    write(os.path.join(p, sd, "stories.md"), "---\ntype: stories\nsprint: 1\n---\n# Sprint 1\n\n- S1-01 (%s)\n" % sid)
    write(os.path.join(p, sd, "plan.md"), "---\ntype: sprint-plan\nsprint: 1\nstage: \"2\"\n---\n# Waves\n")
    for f in ("tasks.md", "validate.md", "plan.md"):
        write(os.path.join(p, sd, sid, f), "---\nstory: S1-01\n---\n## T1 — sub(a, b)\n")
    sh("aloop", "ids", "freeze", sd, cwd=p)
    write(os.path.join(p, ".aladdin/state/tasks/S1-01-T1.env"),
          "TASK_ID=S1-01-T1\nAGENT_ROLE=green-worker\nSTORY_DIR=%s\n" % os.path.join(p, sd, sid))
    spawn = json.dumps({"session_id": "s", "cwd": p, "tool_name": "Agent", "tool_input": {
        "subagent_type": "aloop:green-worker", "prompt": "TASK_ID: S1-01-T1\nDo it.", "isolation": "worktree", "model": "haiku"}})
    s.run("aloop gate-dispatch    # PreToolUse: the supervisor spawns a green-worker", ["aloop", "gate-dispatch"], cwd=p,
          inp=spawn, hl=r"not approved|approve S1", limit=4)
    auth = ["aloop", "events", "authority", "--initiated-by", "Ada", "--mode", "reviewed", "--scope", "the sprint as approved", "--sprint", "1"]
    r = s.run("aloop events authority --sprint 1 …", auth, cwd=p, hl=r"approve S1 \w{8}", limit=3)
    m = re.search(r"they reply  (.+?)  \(", r.stdout)
    if not m:
        raise SystemExit("plan scene: no line asked for\n" + r.stdout)
    s.note("the human types, in their own words:  %s" % m.group(1))
    say(p, ENV, m.group(1))
    s.run("aloop events authority --sprint 1 …", auth, cwd=p, limit=3, hl=r"approval recorded")
    s.run("aloop gate-dispatch    # the same spawn, now", ["aloop", "gate-dispatch"], cwd=p, inp=spawn, limit=3)
    return s


def s_red():
    s = Scene("red", "~/calc · RED · worktree S1-01-T1", r"PASS with no production code")
    wt = worktree("red-worker")
    write(os.path.join(wt, "tests", "sub.rs"), "#[test]\nfn sub_works() {\n    assert_eq!(1, 1);\n}\n")
    commit(wt, "red: a test that cannot fail")
    report("red-worker", [("tests/sub.rs::sub_works", "FAIL")])
    s.note("the RED worker reports FAIL, but its test asserts 1 == 1")
    gate(s, "gate-red-verify", wt, "red-worker", hl=r"BLOCK|PASS with no production code")
    wt = worktree("red-worker")
    write(os.path.join(wt, "tests", "common", "mod.rs"), SHIM)
    write(os.path.join(wt, "tests", "sub.rs"), RED_TEST)
    commit(wt, "red: sub_works fails by assertion")
    report("red-worker", [("tests/sub.rs::sub_works", "FAIL")])
    s.note("a real failing test: assert_eq!(sub(3, 1), 2) against a shim")
    gate(s, "gate-red-verify", wt, "red-worker", hl=r"RED verified")
    return s


def green(scope="src/*.rs", lib=GREEN_LIB, test=GREEN_TEST, msg="green"):
    wt = worktree("green-worker", scope)
    write(os.path.join(wt, "src", "lib.rs"), lib)
    write(os.path.join(wt, "tests", "sub.rs"), test)
    commit(wt, msg)
    report("green-worker", [("tests/sub.rs::sub_works", "PASS")])
    return wt


def s_green():
    s = Scene("green", "~/calc · GREEN · worktree S1-01-T1", r"suppression pattern")
    wt = green(test="#[test]\n#[ignore]\nfn sub_works() {\n    assert_eq!(calc::sub(3, 1), 2);\n}\n", msg="green: skip the test")
    s.note("the GREEN worker 'passes' by adding #[ignore] to the test")
    gate(s, "gate-green-verify", wt, "green-worker", hl=r"BLOCK|suppression")
    wt = green()
    s.note("the least code that passes: a - b")
    gate(s, "gate-green-verify", wt, "green-worker", hl=r"GREEN verified|test sub_works", keep=r"^\[gate|test sub_works")
    return s


def s_gates():
    s = Scene("gates", "~/calc · the standards matrix", r"assertion|left:|right:|^BLOCK")
    wt = green(lib=LIB + "\npub fn sub(a: i32, b: i32) -> i32 {\n    a + b\n}\n", msg="green: done!")
    s.note("the worker says done and reports PASS; sub() still adds")
    gate(s, "gate-green-verify", wt, "green-worker", hl=r"BLOCK|left|right|sub_works \.\.\.",
         keep=r"^\[gate|test sub_works|left|right|BLOCK|panicked")
    return s


def s_scope():
    s = Scene("scope", "~/calc · task scope", r"out-of-scope")
    wt = green(scope="src/lib.rs")
    write(os.path.join(wt, "build.rs"), "fn main() {}\n")
    commit(wt, "green: and a build script")
    s.note("task S1-01-T1 may touch src/lib.rs; the worker also wrote build.rs")
    gate(s, "gate-green-verify", wt, "green-worker", hl=r"BLOCK|out-of-scope")
    return s


def s_modules():
    s = Scene("modules", "~/calc · modules and distros", r"^software|module no-todo")
    s.run("aloop module new no-todo --on SubagentStop", ["aloop", "module", "new", "no-todo", "--on", "SubagentStop"], limit=4,
          hl=r"no-todo")
    s.run("aloop module add no-todo", ["aloop", "module", "add", "no-todo"], limit=3, hl=r"sha256|pinned|added")
    s.run("aloop distro", ["aloop", "distro"], limit=6, hl=r"software|no-todo")
    return s


def s_hosts():
    s = Scene("hosts", "aloop · hosts", r"interface complete")
    s.run("aloop capabilities", ["aloop", "capabilities"], hl=r"gate_blocking=(native|outer)")
    s.run("aloop host check", ["aloop", "host", "check"], limit=8, hl=r"ok|enforce")
    return s


SCENES = [s_intent, s_plan, s_red, s_green, s_gates, s_scope, s_modules, s_hosts]


def main():
    text_only = "--text" in sys.argv
    setup()
    scenes = [f() for f in SCENES]
    os.makedirs(OUT, exist_ok=True)
    for s in scenes:
        if text_only:
            print("=" * 20, s.id, s.addr)
            print(s.text())
            continue
        with open(os.path.join(OUT, s.id + ".txt"), "w") as f:
            f.write(s.text())
    if not text_only:
        render(scenes)
    shutil.rmtree(T, ignore_errors=True)


FONTS = os.path.join(REPO, "docs", "brand", "fonts")
PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'JetBrains Mono';font-weight:100 800;src:url(%(mono)s) format('woff2')}
html,body{margin:0;height:100%%;background:#202124}
.term{box-sizing:border-box;height:100%%;padding:34px 40px;color:#E8EAED;font:400 19px/1.5 'JetBrains Mono',monospace;font-variant-ligatures:none;
  overflow:hidden;white-space:pre-wrap;word-break:break-word}
.l{padding-left:2ch;text-indent:-2ch}
.cmd{color:#fff;font-weight:600;margin-top:.55em}.cmd:first-child{margin-top:0}
.cmd b{color:#81C995;font-weight:700}.cmd i{color:#9AA0A6;font-style:normal;font-weight:400}
.out{color:#BDC1C6}.note{color:#FDD663;margin-top:.55em}
.hl{color:#fff;font-weight:600}.blk .hl,.ok .hl,.ask .hl{color:inherit}
.blk{color:#F28B82}.ok{color:#81C995}.ask{color:#FDD663}
.exit{color:#9AA0A6;font-size:.82em}.exit span{padding:1px 8px;border-radius:999px;background:#3C4043}
.exit .e0{color:#81C995}.exit .e2,.exit .e1{color:#F28B82}.exit .e3{color:#FDD663}
</style></head><body><div class="term">%(body)s</div></body></html>"""


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tone(t):
    if re.search(r"^\s*BLOCK|FAILED|failed|left:|right:", t):
        return " blk"
    if re.search(r"^\s*ASK", t):
        return " ask"
    if re.search(r"verified|recorded|\.\.\. ok|complete|added", t):
        return " ok"
    return ""


def html_of(scene):
    rows = []
    for k, v in scene.lines:
        if k == "cmd":
            c, _, note = v.partition("    #")
            rows.append('<div class="l cmd"><b>$</b> %s%s</div>' % (esc(c), '    <i>#%s</i>' % esc(note) if note else ""))
        elif k == "note":
            rows.append('<div class="l note"># %s</div>' % esc(v))
        elif k == "exit":
            rows.append('<div class="l exit"><span class="e%s">%s</span></div>' % (v.split()[-1], esc(v)))
        else:
            t = esc(v)
            if k == "hl":
                t = '<span class="hl">%s</span>' % t
            if re.search(scene.point, v):
                t = '<span class="pt">%s</span>' % t
            rows.append('<div class="l out%s">%s</div>' % (tone(v), t))
    return PAGE % {"mono": "file://" + os.path.join(FONTS, "jetbrains-mono-latin-wght-normal.woff2"), "body": "".join(rows)}


def render(scenes):
    from PIL import Image
    jobs = []
    for s in scenes:
        page = os.path.join(T, s.id + ".html")
        with open(page, "w") as f:
            f.write(html_of(s))
        jobs.append({"html": page, "png": os.path.join(T, s.id + ".png")})
    with open(os.path.join(T, "jobs.json"), "w") as f:
        json.dump(jobs, f)
    r = subprocess.run(["node", os.path.join(HERE, "render_shots.mjs"), os.path.join(T, "jobs.json")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("render failed:\n" + r.stderr)
    spots = json.loads(r.stdout)
    manifest = {}
    for s, job in zip(scenes, jobs):
        Image.open(job["png"]).convert("RGB").save(os.path.join(OUT, s.id + ".webp"), "WEBP", quality=82, method=6)
        manifest[s.id] = {"addr": s.addr, "spot": spots[job["png"]], "exits": s.exits}
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    sync_page(manifest)
    for s in scenes:
        print("%-8s %s  spot %s" % (s.id, s.exits, manifest[s.id]["spot"]))


def sync_page(manifest):
    """Write each scene's measured spotlight into its chapter's data-spot on the page."""
    page = os.path.join(REPO, "docs", "walkthrough", "index.html")
    html = open(page).read()
    for sid, m in manifest.items():
        pat = r'(<section class="ft-ch" data-id="%s"[^>]*data-spot=")[^"]*(")' % re.escape(sid)
        html, n = re.subn(pat, lambda x: x.group(1) + ",".join(str(v) for v in m["spot"]) + x.group(2), html)
        if n != 1:
            raise SystemExit("the page has no chapter %r with a data-spot" % sid)
    with open(page, "w") as f:
        f.write(html)


if __name__ == "__main__":
    main()
