# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Versioning policy

`aloop` (formerly `agentic-agile`) versions the **plugin** (`plugin/.claude-plugin/plugin.json`) and the
bundled `ctx-symbols` crate together under one SemVer line:

- **MAJOR** — breaking changes to the gate contract (hook events/`agent_type`
  matchers, gate exit-code semantics), the on-disk artifact layout, the KDL schemas,
  or the `ctx-symbols` CLI surface.
- **MINOR** — backward-compatible additions (new gate, new check, new language in
  `ctx-symbols`, new optional env in the gate contract).
- **PATCH** — backward-compatible fixes (gate bug, false positive/negative, docs).

Keep `plugin.json` `version`, the `ctx-symbols` `Cargo.toml` `version`, and the git
tag in lockstep. Tag releases as `vMAJOR.MINOR.PATCH`.

## [Unreleased]

### Added

- Site: a feature walkthrough at `/walkthrough/`, an apple.com-style scroll story over real aloop runs (intent, plan approval, RED, GREEN, gates, scope, modules, hosts); screens recorded by `scripts/site/walkthrough_shots.py`, checked by `scripts/test/walkthrough.test.py`.

## [0.14.0] - 2026-11-22

Highlights: **aloop installs on claude.ai.** Adding the `adeelahmad/aloop` marketplace on claude.ai failed
sync (`marketplace_sync_bin_directory_not_allowed`: claude.ai-hosted plugins may not ship a top-level `bin/`).
Upgrade: `claude plugin marketplace update aloop-marketplace && claude plugin update aloop@aloop-marketplace`.

### Changed
- The plugin's scripts moved from `plugin/bin/` to `plugin/libexec/` (#129). Every hook, host adapter
  (Codex, OpenCode, dsh) and test follows. On Claude Code the `ensure-tools` SessionStart hook puts
  `libexec/` on PATH through `CLAUDE_ENV_FILE`, so `aloop <tool>` and the bare names work as before.
  Re-run `aloop install codex|opencode|dsh` to relink a non-Claude host. Ejected userspace reference copies
  now live under `reference/libexec/`.

### Added
- The `aladdin` skill's description drops its `<intent>` placeholder: claude.ai strips angle brackets
  from skill descriptions (sync warning `plugin_upload_skill_md_description_contains_xml`); a test pins it.
- A plugin icon (`plugin/.claude-plugin/icon.png`) for the plugin directory, and CI validates the
  marketplace manifest too (#129).
- The mission layer's ethics, principles and goals (#105), the mission plan (#115), and the brand
  README/site (#126) merged since 0.13.0.

## [0.13.0] - 2026-11-20

Highlights: **autonomous by default** (your typed intent is the grant; no `approve SN <code>` line),
**one-way doors cost one step** (reply `allow <door> <code>` in chat; test-scoped DB drops just run, logged),
and **kernel and user space** (the loop's opinions are ejected into your repo and yours to change; modules
and distros extend the kernel, never weaken it). Also: mission layer (M9), agent habitat (M10), DeepSeek
Harness host. Upgrade: `claude plugin marketplace update aloop-marketplace && claude plugin update aloop@aloop-marketplace`.

### Added
- The README and the site lead with the owner's brand again (ROADMAP §4.11): #94, the owner's Aladdin design system, had sat unmerged since 2026-10-20, so master still carried the earlier invented gold kit; it is merged here, and the owner's Aladdin's loop infographic (`docs/diagrams/aladdins-loop.webp`, genie included, as given) now heads the README and the site. The site's hero command was a shell `aladdin "add CSV export to the report"`, which only records an intent; the site now has a quick start with the real install lines and `/aladdin Add rate limiting to the API` (the infographic's example; each line run on Claude Code 2.1.329 against the GitHub marketplace), and the roadmap through M12. Tests: `site.test.py` (the brand assets, the quick start's commands, the roadmap; red on the old page), `readme.test.py` (the infographic leads).

- **Kernel and user space (M12).** The loop's opinions (16 roles, skills, a kernel reference) are
  ejected into `docs/agents/userspace/` (tracked in git) on the first session or `aloop init --apply`,
  and changed freely. `aloop userspace` (`status`, `which`, `upgrade`, `diff`, `merge`, `accept`,
  `reset`, `apply`): home (`~/.aloop/projects/<name>-<hash>/`) > repo > plugin, every run logs the copy
  used (`userspace.applied`), and plugin upgrades never overwrite an edit (three-way merge). The kernel
  (gates, hooks, audit log) is never overridden: reference copies change nothing, a role name with no
  gates is never loaded, and no agent, worker or live-sprint supervisor writes user space.
- **Modules and distros (M12.7, M12.8).** The host harness is the hardware, aloop is the kernel, and
  modules plug into it: `~/.aloop/modules/<name>/` adds checks (a fact check, a brand-voice check) on
  SubagentStop and Stop once a project adds it (`aloop module add` pins its sha256 in
  `docs/agents/userspace/distro.json`). Modules run beside the core gates; a changed, missing, crashing
  or timed-out module blocks, and every run is logged (`module.run`). A distro bundles a domain's
  modules, roles and skills (`software`, the TDD loop, is the default). Build and share your own:
  `aloop module new`, `aloop distro new|check|install|use`; how-to in `docs/BUILD-A-MODULE.md`.
- A one-way door costs the human one step, and a test resource is no door (ROADMAP M11.15). Dropping test-named databases on a local server (`dropdb recast_test_…`, `psql -c "DROP DATABASE … _test_…"`, destructive SQL inside a test-named database) is two-way: crossed with no question and logged as `door.two_way` (test-scoped); a non-test name, a mix, a remote host (flag, `PGHOST`, URI) or a name the gate cannot read stays one-way. Every `ASK[door]` now names a chat line, `allow DOOR <code>` (the code names the door and that exact action): the human types it where they already are, the gate finds it among the captured prompts, records a human ledger row citing it and crosses once; a reused, negated or forged line opens nothing and an agent still cannot authorize itself. `doors authorize` refusals print the whole command to paste (flags filled, the newest stopped action's `--once`), and from an agent's `!` shell also the chat line. Reason: a field session needed a second terminal and three tries to drop 35 archived test databases. Test: `mission-doors-consent.test.py`.
- A task's diff stays in its planned fileset, with worker-declared exemptions (ROADMAP M11.12): `targets diffscope` (GREEN and RED stop gates) judges the diff against the task's targets' paths and planned tests, literally. A new test file passes; an existing test outside the plan may only gain lines (GREEN and RED can no longer weaken or delete another task's test). A production file the plan missed passes only as a `### Scope exemptions` line (`- <path>: <reason>`) in the worker's output.md block: a literal path, a reason of 4+ words, at most 3 (`ALOOP_SCOPE_EXEMPT_MAX`), never a one-way path (CI, VCS config, agent settings, secrets, migrations, licences, run data); each one taken is a `scope.exempted` ledger row, with no human step. The contract's SCOPE_GLOBS can only narrow the plan, a task with no targets gets no free scope, `targets check` refuses a glob path, a production file under a nested `target/` (no Cargo.toml beside it) is judged, and non-ASCII paths are read unquoted. Test: `scripts/test/task-scope.test.py`.
- Plan approval is a gate (ROADMAP M0.9): `gate-dispatch` starts no execution role (RED, SCAFFOLD, GREEN, structural review, final gate) of a sprint until the human approved that sprint's plan as it is now. `events authority --sprint N` exits 3 with the line to type, `approve SN <code>` (reviewed, the code naming the sha256 of the sprint's plan files, its intake and standards included) or `autonomous SN <code>` (autonomy for that sprint, re-plans included, the code naming the authority record); the task contract's `STORY_DIR` and task must be a live story and task of that plan's frozen `ids.json`; the line must be among the human's captured prompts and typed after the sprint's last decision (M9.17's mechanism). A changed plan, a re-plan in reviewed mode, a roll-back to an old line, another sprint's line, a negated line and a hand-edited or emitted record all block (`plan.approved` and `human.approval` cannot be `events emit`ted); an approved autonomous mission grants its own sprints autonomy with no line. `events approval SPRINT|TASK_ID` is the check. Codex's `spawn_agent` (`agent_type`, `message`) and OpenCode's `task` now reach `gate-dispatch` too, and `claude -p`, `codex exec` and `opencode run` from a tool call are blocked in every aloop project, not only where a mission is set. `e2e-live.sh` pre-approves with an `autonomous S1 <code>` line in its prompt. Reason: the north star allows no human help beyond approval, and the approval was a playbook rule a supervisor could skip. A 4-lens adversarial review found 9 defects: 7 fixed with a check red on the first head (cross-sprint or unplanned `STORY_DIR`, a retyped line kept stale, mission autonomy over a non-mission sprint, `transcripts prune` dropping the prompts grants cite, `codex plugin add` refused, a code past column 200, a crash on a malformed run-log line), 2 in the playbook (intake reuses a mission's handed-off intent; a reviewed re-plan waits for the human's new line). `transcripts prune` now keeps the human's prompts. Test: `plan-approval.test.py` (20 checks, red on master), plus the host suites. The approved plan's files include the sprint's `intake.md` and `standards.md`, and a grant pins them file by file: GREEN's check for an unplanned dependency reads only the text the human's grant pins, the plan they approved or, under their autonomy grant, the plan as the planner's gate last passed it (`gate-stage2-complete` records `plan.gated` on the planner's stop), as it was then, so text added later names nothing and a re-plan does not undo an approved dependency.
- Core agent principles and the one-way / two-way door rule (ROADMAP §4.12, M9.30): seven core principles from Amazon's Leadership Principles, the door rule first, go to every aloop agent at session start (`aloop mission principles show --core`). A two-way door (a branch, a local edit, a test, a draft PR) is decided, not asked. A one-way door (`aloop mission doors list`: a push or merge to the default branch, a force-push, a release, a deploy, a message sent outside, a secret, dropped data, …) is stopped by a PreToolUse gate with `ASK[door] <id>` until the human records an authorization in their own terminal (`aloop mission doors authorize ID --by NAME --reason TEXT [--until DATE] [--once DIGEST]`, a hash-chained ledger row); a wall (switching a gate off, forging a human record) is never crossed. While a run is live, a question to the human must name a door the gate stopped and nobody authorized. Reason: Adeel's request that agents decide two-way doors themselves and ask only at a one-way door not already authorized. Test: `mission-doors.test.py`. Hardened by an adversarial review (15 findings, each a test): the gate reads Bash as the shell does (comments, line continuations, heredoc bodies, `xargs`, `find -exec`, `echo … | sh`), a branch condition reads the directory the command acts on (`git -C`, `cd`), settings are guarded wherever they live, dry runs and `command -v` are two-way, the newest decision by time counts and a revoke holds on every branch, a once-grant is crossed once under a lock, a broken ledger is named, and `doors authorize` refuses an agent's shell.
- The door rule on every host and role (ROADMAP §4.12, M9.31): every dispatched role gets the core principles (`aloop mission principles hook` at SubagentStart, Codex agents' instructions, OpenCode's system prompt, each dsh role persona), and the door gate runs on Codex, OpenCode and dsh with each host's question tool mapped. In the OpenCode and dsh plugins it runs last, after every other gate admitted the call, and fails closed after 15 s. A bound worker's command is judged where it runs (its `workdir`), an MCP tool by its own arguments (`mcp__<server>__<tool>` on OpenCode too), and a subagent stopped at a door reports `ASK[door]` to its supervisor. Hardened by seven reviews (101 findings, each a test that failed first): a stalled decision can no longer fall through to an allow, `apply_patch` is read with any header spacing (a U+FEFF too) and through the shell, a bare redirect or a group's redirect reaches the commands inside, a `cd` that may not run leaves the directory unknown, a symlink then `..` is read as the kernel walks it, replacing a settings file with `cp`, `mv`, `ln`, `install`, `rsync` (into a settings directory too), `rm`, `sed -i` or `perl -i`, or removing a directory that holds one, is the settings door, and an MCP tool of a hyphenated server or an aggregator (`mcp__zapier__gmail_send_email`) crosses the same door as the service's own. A `cd` that may not run leaves each later command in either directory, a copy is placed where it runs (so backing up `.claude` passes), and Composio, kebab-case, scheduled and verb-first sends, GitLab and Bitbucket merges and Drive access grants are doors too. After `cd A || cd B` a line may be in A, B or where it started, a glob or contents copy names the files it copies, a name the gate cannot see is no settings change at the project root, a wrapped `cd` (`nohup cd`) or a background list (`cd X && npm run dev &`) moves no shell, and a copy names what the line staged before it. The shell's own `$PWD` stays where the shell expanded it (in a nested shell's text, under `env -C` or `find -execdir`), and a source directory the gate cannot list, a copy that becomes `"$VAR/.claude"` and a wholly substituted last name in a guarded directory are read as any name, and a word that only contains a directory (`PREFIX=$PWD/out`) no longer stops the gate. Tests: `mission-doors.test.py`, `opencode-plugin.test.mjs`, `dsh-plugin.test.mjs`, `codex-hooks.test.py`.
- DeepSeek Harness (dsh) host (ROADMAP §4.9): `aloop install dsh` (alias `deepseek`; `--project P` or `--global`) renders a `dsh --profile aloop` profile in `$DSH_HOME` and installs the skills. Its native plugin (`plugin/hosts/dsh/aloop.mjs`) runs the same gates as Claude Code on dsh's own events: a deny before a tool runs, a block after an invalid artifact write, and a stop gate that steers a role back up to 3 times before the supervisor is told it is BLOCKED (or STUCK, released unverified). Roles are agent presets on two subagent tools, one per model route (`deepseek-v4-pro` for planning, `deepseek-flash` for work by default; `MODEL_PLANNING_DSH` / `MODEL_WORKER_DSH` override). A writer's `aloop bind` moves its working directory into its worktree, and `host-adapter` confines its commands, edits and `working_directory` there. Usage is recorded Claude-shaped per role, so budgets, the ledger and `run-summary` work unchanged. `make e2e-live HOST=dsh` drives it live and exits 2 with the fix when no `DEEPSEEK_API_KEY` is set. Reason: DeepSeek's own harness is the cheapest route to a strong model. The profile records the project it serves (or `--global`), so another project's `aloop-init` never re-renders it, and gates get the worker shell's environment (no API key). The mission layer's six roles run on dsh too: presets on their route group's subagent tool, `gate-mission-scope` on every write and command, and `gate-mission-artifact` at each role's start and stop; the mission skill installs as `aloop-mission`. A second review (3 lenses; 11 confirmed findings, each fixed with a test) closed: a working directory that vanished (dsh's tools move it back to the main tree, so the plugin judges `ensure()`'s directory and `host-adapter` refuses to run from a missing one), gate switches from the project's `.env` (dsh loads it; `SKIP_HOOKS`, `GATE_RUN_TESTS`, `REPO_DIR`, `AGENTIC_*` from it never reach a gate), an interrupted Stop that dropped the sprint-close notice, and the shared profile: its owner is the main tree, an older unrecorded profile is claimed only by the project that installed it, and a project it does not serve is told so by `install status`, `aloop-init` and the session itself. Tests: `dsh-plugin.test.mjs` (48 checks, emulated), `dsh-runtime.test.mjs` (53 checks on the real pinned dsh 0.2.1-rc.2 with a scripted model; the CI hosts and macos jobs install it) and `dsh-install.test.py` (10).
- dsh follow-ups (ROADMAP §4.9). One `aloop install dsh` serves every project: the plugin routes each role's requests through dsh's `agent/request` to its own project's model (`aloop models resolve <role>`), so gate-dispatch no longer refuses another project's roles until a re-install, and a role whose model cannot be resolved is refused (fail closed). Roles are no longer offered `send_message`, so dsh adds no "send your result" guidance and no call is spent on a deny. dsh compaction is recorded as `context.compacted` and the handoff comes back after it; the capability matrix marks dsh compaction and live messaging as advertised, proven on the real runtime. Two mission roles (one per subagent tool) run through both of their gates on the real runtime. `run-summary --host dsh` reports a dollar cost: each logged call is priced from a dated, sourced DeepSeek table (`plugin/bin/_prices.py`; cache hit, cache miss, output, peak or off-peak), with `cost_by_model` in `summary.json`; an unpriced model id keeps its tokens and leaves the cost unmeasured, never guessed.
- Brand kit and repo front page on the owner's **Aladdin design system** (vendored in `docs/brand/design-system/`: tokens, guidelines, the social preview and OG card sources): the wordmark (DM Sans 800 over the blue-red-green-gold loop bar) and its on-blue variant, the four-dot signature, an icon with a 16 px cut, light and dark README banners, favicons, app icons, the site's OG card and the GitHub social preview, all generated by `docs/brand/gen_brand.py` from the design system's colour tokens with WCAG checks (rules in `docs/brand/README.md`). No emoji on brand surfaces. The README leads with the mission layer, the agent principles and the door rule, the supported hosts and the measured demo runs; the site carries the favicon and Open Graph/Twitter card metadata; `SECURITY.md` and bug/feature issue forms are new.
- The mission loop hands out a goal's commands only when the gate takes them (ROADMAP §4.12, M9.53): before `PLAN_INTENTS`, `mission tick` runs the same `goal check` that `goal intents` runs, before `SPRINT` all of what `goal next` checks (the next intent's `intent check` included), and before a met goal's close it asks `goal close`'s own rule. The loop's check of the next intent runs in process, so `tick --peek` and `due` still record nothing (no `intent.normalized`); a goal with no intent to hand out, or a next intent whose check crashes, is `BLOCKED` with that reason. A refusal is `BLOCKED` with the gate's reason (for example "the mission changed since the goal was derived"), where the loop used to hand out the same command 3 times and then block naming no cause. `goal close` now checks the ledger and the goal's content before it trusts a `goal.met` record, records `goal.met` before it sets the status, and repairs a bare `met` status; `goal next` refuses a goal with a `goal.met` record. Test: `mission-tick` check 34 and `mission-goal` check 8; every goal in the tick suite that reaches a goal command is now a real one, derived through `aloop mission` on the project's clock.
- A goal its sprints did not meet is retired, and the loop moves on (ROADMAP §4.12, M9.50): `aloop mission goal retire GOAL --eval EVAL` records `goal.retired` in the committed ledger once every intent of the goal was sprinted and its sprints closed, and the newest eval of it, made after those closes from a state measured after them, still lists gaps. A retired goal takes no more intents, sprints or close. `mission evaluate` covers the whole mission again, and the retired goal's own open gaps are held from the next goal until a new baseline version or the human's next approval of the mission, so the loop does not sprint the same gaps again; a regression is never held. When every gap is held, `mission tick` says `BLOCKED` and the human's `aloop mission tick --force --by NAME` lifts it. `mission tick` hands this out as `RETIRE_GOAL` (role `mission-planner`) where it used to stop at `BLOCKED` for the human. It asks the command's own rule first: a stale state or eval becomes `ASSESS` or `EVALUATE`, and any other refusal is `BLOCKED` with its reason. 3 retired goals in a row still go to the human. The planner's stop takes a retired goal as its finding. Tests: `mission-goal` check 13, `mission-tick` checks 28 and 33, `mission-roles`.
- A mission's gap lists count only as `mission evaluate` computed them (ROADMAP §4.12, M9.27): `evaluate` records `eval.completed` in the committed ledger, and `mission tick`, `evaluate check` and `goal` take the newest eval whose content that record covers, with a matching seal, in the ledger's order. An eval file written by hand, or edited (or re-stamped) after it was recorded, no longer sends the loop to `RESEARCH` as "goal met" or makes `goal derive` refuse what tick handed out, a clock that is behind no longer reorders them, and a fresh checkout derives and closes goals from the evals it committed. An eval or state named as journey or baseline evidence needs its record too. Tests: `mission-tick` check 32, `mission-journeys`.
- A mission's stop at a spend cap holds on a fresh checkout (ROADMAP §4.12, M9.24): the first `STOP_BUDGET` tick records a `mission.budget_exhausted` ledger row for the mission's content (once per content), and `mission tick` stops on it whatever the checkout's token ledger says, until a raised cap changes the content.
- Lifting a mission block is the human's own words (ROADMAP §4.12, M9.51): `aloop mission tick --force --by` now asks (exit 3) for the human's typed `lift <mission> <code>` line, the code bound to this occurrence of that block, and records a `mission.lifted` ledger row, so `--by` alone, a lift only the run log has (or a replayed one), an old line or a line typed for an earlier block lift nothing, a lift of 3 failed goals reaches only those goals whatever `--now` says, and a fresh checkout keeps a lifted block lifted. `/aloop:mission` counts a lift among the typed grants it relays. A lift recorded before this (run data only) no longer counts.
- The mission layer's six fixed roles (ROADMAP §4.12, M9.9): `market-researcher`, `product-tester`, `state-assessor`, `evaluator`, `mission-planner` and `ethics-reviewer`, each a persona with a four-case eval suite, a model route (the four that judge on the planning route, the two that measure on the worker route), hook matchers on Claude Code, Codex, OpenCode and dsh, and Codex/OpenCode agents and dsh presets from `aloop install` (which also renders the mission skill for OpenCode as `aloop-mission` once it ships). `plugin/mission/roles.json` names the paths each role writes. `gate-mission-scope` (PreToolUse) is the role path guard: a mission role never writes source, mission.json or another role's dir, never commits and never runs a human's approval; a builder never writes `docs/agents/mission/` or runs a writing `mission` command; the supervisor never hand-writes a role's artifact. No one hand-writes `docs/agents/mission/ledger.jsonl` or the captured prompts a grant reads (`<run data>/transcripts/`), runs a hook's `transcripts prompt|record|…`, or starts a host session (`claude -p`, `codex exec`, `opencode run`, `dsh <profile>`) from a tool call (in every aloop project since M0.9; its prompt would count as the human's words, M9.17), and no dispatched agent runs `mission baseline restore`, `events authority` or an `events emit` of a human event. `gate-mission-artifact` records what exists when a role starts and, at its stop, requires an artifact in its own paths that passes the core contract and its area's check, refuses a deleted artifact, a change to another role's or a ledger that no longer verifies, and records `artifact.created|updated` as provenance. A mission write never arms the sprint lock. The scope gate reads a Bash command as the shell would (`_shellread.py`: quotes, comments, line continuations, heredocs, wrappers such as `timeout` and `env`, `bash -c`, `eval`, a script run by an interpreter, variables and `$(mktemp)`). Each area's check runs once per artifact with its id or subject, an ethics hard line is the reviewer's finding, not a defect, and a derived goal whose only blocks are its pending ethics review waits on the Ethics Reviewer, not on the planner. Test: `mission-roles.test.py` (33 checks, with each role run through the real journeys, baseline, assess, evaluate and ethics, goal, research and judge areas), `mission-scope-bash.test.py` (718 commands), `opencode-plugin.test.mjs`.
  - Its gates after a second adversarial review (each finding now a test) and M9.42: a human's confirm, restore or veto-window apply during a role's run, and what its command changed (journeys frozen, a version superseded), is no role's write and never blocks it, while a status no record explains still does. An overlapping run excuses only what it answers for as the file is now, and a run counts as open while it is active (its last tool call). The ledger is append-only during a run, with or without the run log. No role rewrites the human's or intake's intent, and a `source: mission` intent is the Mission Planner's. A research report belongs to the role its `role` field names, so the Product Tester files its own (`research new --role product-tester`); a judge run log and a usage report are the writing role's work, checked by their area; a draft in a role's own dir may be removed. The telemetry check's instrumentation problems and ledger problems that predate the run are notes, not the role's block; a malformed intent field and a timed-out check are ordinary blocks the stuck release can end; an OpenCode child continued for a new task starts a new run. Test: `mission-roles.test.py` (47 checks), `opencode-plugin.test.mjs`.
  - Its gates after a third review (each finding now a test with its allow-control): a human event, or intake's own `intent.received`/`intent.normalized`, of the run that names an intent makes its change, a new intent or a deleted one theirs, while one no event names still blocks; the supervisor's restore of the ledger (HEAD's committed copy, or its rows before the first bad line) is no rewrite; a run counts as active by its last tool call in the transcript store, not by a file a role can touch; a judge run log or usage report counts only with its command's event of the run (`judge.run`, `telemetry.report`); a research snapshot belongs to the roles whose reports cite it; deleting an artifact another run's pass accepted during this run blocks; a run that wrote nothing on a ledger broken before it started gets a note. The Product Tester's eval suite names `baseline new --supersedes`, and every persona and eval verb is checked against `mission <area> --help`. Test: `mission-roles.test.py` (57 checks).
- The live mission run's harness (ROADMAP §4.12, M9.13): `make e2e-mission YES=1` seeds a to-do repo (an `add()` that drops the task, a pinned journey runner) and runs one mission cycle on the claude host, where the script types only the first message and the grant lines. `scripts/smoke/mission_driver.py` is the loop: each reply is a new session whose prompt is `/aloop:mission` and the line; a line is typed only when it is the one the tick's reason names and the disk recomputes, passes the pre-grant checks (the mission as typed; one journey on the seeded runner, measured twice, failing at baseline) and was shown to the human; only mission approve and baseline confirm, never consent or `--force`. Caps on sessions, grants, a line relayed once, the outer USD cap (the larger of the host's cost and tick's estimate), timeouts (the session's process group is killed), no progress and a WAIT; after goal.met a session that raises the bar is killed. 24 post-run checks, every one printed; the repo's own code (the runner, pytest) runs as a session would, in its own process group, after the outcome and the grants are read, with no bytecode cache read from the repo, and the suppressed-tests check flags any pytest hook or plugin, a `conftest.py` with code, a swapped or shadowed product module and a module no scan can read. `make e2e-mission YES=1 DRY=1` plans it for free. Tests: `mission-e2e-live.test.py` (39 checks, zero tokens, on a stub host that captures its prompt through the plugin's hooks), `evidence.test.py`.
- `mission journeys new` writes only a complete journey (ROADMAP M9.85): a skeleton or a draft that `journeys check` would block is refused with every problem, and nothing is written or recorded. Reason: M9.13's first live run, where three broken drafts were written that the researcher could neither fix, delete nor retire, so its stop gate was stuck-released. The same run fixed the harness: a reply's prompt says who types the line (the supervisor had written the account's name), the pre-grant checks judge the baseline's own journey, and the rival constraint says the baseline lists none. The second live run reached GOAL MET (22/24 checks, $1.80, 15m32s); the seed-test check now reads the file's parse tree, since RED appends its tests to that file.
- The mission loop end to end, offline (ROADMAP §4.12, M9.13): `mission-e2e.test.py` drives `mission tick` from a new mission through research, a journey, a confirmed baseline, a gap list, a goal, its intents and one Aladdin sprint per intent to GOAL MET and the next raise of the bar, with zero tokens and each step done through the CLI the way its role or the human does it. A fresh clone hands out the same action. Ethics reviews and hard lines are now ledger rows (M9.24), so a clone no longer asks for every review again or forgets a hard line; the ledger row wins over its run-log copy, and a broken ledger makes every ethics verdict `broken`. Tests: `mission-e2e.test.py`, `mission-ethics.test.py`.
- A mission baseline binds the mission's direction (ROADMAP §4.12, M9.25): `direction_sha256` covers the mission id, statement, mode and constraints, so raising a budget cap or changing the cadence (and approving it) keeps the confirmed baseline, while a new direction still asks for a new version. Reason: M9.8's budget test, a raised cap asked for a new baseline though "best" had not changed. Test: `mission-baseline.test.py`.
- Mission approvals are the human's own words (ROADMAP §4.12, M9.17): `mission approve`, `baseline confirm|restore`, `journeys approve`, `mission ethics consent` and `mission telemetry consent` record only when a prompt the `UserPromptSubmit` hook captured has a line such as `approve msn_… 3f2a9c1b` (the verb and the first 8 hex of the content's sha256); until then they ask (exit 3) with that line. `--by` alone, a negated line, another code, a line older than a later decision about the subject (for a baseline, any version's confirmation) and a hand-appended ledger row without such a line grant nothing. Reason: an approval was only as strong as `--by`, so a role could approve its own mission change. Tests: `mission-core.test.py`, `mission-baseline.test.py`.
- Mission goals and the Aladdin handoff (ROADMAP §4.12, M9.11): `aloop mission goal derive` turns the Evaluator's gaps (in its own priority order) into a goal (autonomous: the top N; spoon-fed: the gaps the human picks with `--pick … --by`, which is the goal's approval) that names its targets and is bound to the mission's content, the eval, the principles block for the mission's mode and the Aladdin autonomy it maps to; `goal check` holds every intent until the goal is the content `derive` recorded, the mission is unchanged and approved and the mission's and the goal's ethics pass; `goal intents` writes one Intent Contract per gap (`intent new --source mission --goal --gap`, filled without a model, and refused for a goal that fails its check); `goal next` normalizes them one sprint at a time; `goal close` marks an active goal met once an evaluation of it says so; goals come only from the latest recorded evaluation, whose state `mission assess` measured, and `events emit` can no longer forge the state, eval or intent records; a gap a hard line fixed is held out of every later goal; `events trace` walks a commit back through intent → goal → eval → ethics → mission → its approver. Test: `mission-goal.test.py`.
- Mission layer hardening (ROADMAP §4.12, a second adversarial review of M9.0/M9.2/M9.3/M9.10, 31 unique findings, each now a test): gates decide from ledger records, not files. Frozen journeys, replacements and retirements, states (`state.assessed`) and the active goal (`goal.derived`) are read from the ledger, so a hidden or edited file changes nothing. Nothing decides from a broken ledger or an edited current baseline, and a restore cannot be undone by a re-apply. The runner pins every project file it runs and refuses links, inline code and scripts outside the project. A judged metric pins its rubric by sha256. A veto binds the content in any order. An unknown flag exits 64. Text is UTF-8 in any locale. GA4's reserved names are one list, and `ethics.*` and `goal.*` decisions are ledger rows. Tests: `mission-{core,journeys,baseline,evaluate}.test.py`.
- Mission ethics (ROADMAP §4.12, M9.4): `aloop mission ethics new --subject mission|<goal_id>` writes a review bound to the subject's sha256 with the topics a fixed screen matched; `record` checks and seals it; `check` passes a clear review, asks (exit 3) on a gray one until `mission ethics consent --by NAME --reason TEXT` is recorded for exactly that content and review (stored inside the goal, never carried over), and blocks a hard line (illegal, deceptive, harmful) for good: no consent, later or edited review, deleted file, edited goal, the same words under a new goal id or a goal derived again from the same gap unlocks it, and the goal is retired (`blocked`). The screen reads normalized text and the mechanics a planner would write ("hide the unsubscribe link", "hack into"), and `check --json` names the state the loop acts on. `events emit` refuses human approvals and ethics verdicts, so only their own commands write them. Reason: the spec's three ethics tiers. Test: `mission-ethics.test.py`.
- Mission principles (ROADMAP §4.12, M9.7): `plugin/mission/principles.md` holds the standing principles in two variants, autonomous and spoon-fed, with the IBM autonomic loop as the engine and four Amazon-style tension pairs; `aloop mission principles show --mode M` renders the block a goal carries, `hash` its sha256, and `check` refuses an edit that drops a principle, a variant or a pair. Reason: the spec's principles in both modes. Test: `mission-principles.test.py`.
- The mission loop (ROADMAP §4.12, M9.8): `aloop mission tick` names the one next action (research, baseline, journeys, ethics, goal, sprint, assess, evaluate, a human ask, `WAIT` or `BLOCKED`) from the committed ledger (human decisions, the baseline as `mission baseline` decides it, so a fresh checkout decides the same) and the files and events the harness owns, first match wins, and records it as a `mission.tick` event; it stops at the mission's token, USD or deadline cap from the token ledger, applies an autonomous replacement baseline after the mission's veto window, sprints an active goal's intents one by one, and hands the same action out at most 3 times on the same facts (then the human's `--force --by`). `aloop mission due` reads files only, so `aloop mission cron --install` runs a host session only when a tick is due, under a loop lock, and prints a human action once instead of starting one. Reason: the owner's "set and forget" mission mode. Test: `mission-tick.test.py`.
- The mission loop drives `aloop mission goal` (ROADMAP §4.12, M9.28): a goal counts only with its `goal.derived` (or `goal.approved`) record and is closed by `goal.met`, so a goal file nobody derived is no goal; each handout names its command (`goal derive`, spoon-fed `goal options` and `derive --pick`, `goal intents`, `goal next`, `goal close --eval`); an eval narrowed to a closed goal asks for a whole-mission eval; a goal sprinted with gaps open, or a hard-lined goal `evaluate` still narrows to, goes to the human (gaps M9.29, M9.50). Test: `mission-tick.test.py` (29 checks, a real goal run on the real clock).
- The mission loop takes its ethics facts from `mission ethics`'s verdict (ROADMAP §4.12, M9.23): one rule for the loop and the gate, so a goal derived again with a hard-lined goal's words is hard at once (no fresh review is handed out), a review edited after it was recorded is `BLOCKED` for the human, and a gray content asks for the consent `mission ethics consent` records. Test: `mission-tick.test.py` (28 checks).
- Mission loop review fixes (ROADMAP §4.12, M9.8, 13 findings, each a test that failed before its fix): after the human's `baseline restore` the archived replacement is no longer handed out (it would undo the restore); a proposed version the gates would refuse to measure asks for a new version, or a journey that supersedes one whose runner changed; a raised bar after nothing to earn asks for a new version; a vetoed content is named (by, when, why) and keyed on the content under any id; every `BLOCKED` has its own key, so `due` tells the human each new block; the ledger is folded by time, as the core reads it; a committed hard ethics review fails closed on a checkout without the run log; a state report needs its `state.assessed` record; only the grant that lifts "3 failed goals" resets that count; the facts fingerprint covers spend, reviews, intents, plan approvals, the sprint lock and grants. Test: `mission-tick.test.py` (27 checks).
- The `/aloop:mission` skill (M9.12): the supervisor's playbook for the tick loop, one row per action with the role it dispatches, the exit-code contract, and the hard rules (approvals only on the human's explicit yes, no mission artifact by hand, hard lines final). Test: `mission-skill.test.py`.
- The mission layer's evaluation (ROADMAP §4.12, M9.2, M9.3, M9.10): `aloop mission journeys` (user journeys with GA4-valid step events, metric query definitions, research-sourced refs, pass criteria that never gate on telemetry; `diff` names every way a new version weakens an old one, and a frozen journey retires weaker only with a human approval), `aloop mission baseline` (bound to the approved mission, measured by running every pinned runner twice within tolerance, refused when every journey already passes, confirmed by a human, replaced only with evidence; an autonomous mission applies a replacement after its veto window unless vetoed), and `aloop mission assess` / `evaluate` (the state measured exactly as the baseline froze it, and a gap list that `evaluate check` recomputes from its inputs). Every record a gate decides from (human decisions, measurements, retirements) is committed to the hash-chained `docs/agents/mission/ledger.jsonl`, and gates read those records, never a status field; an adversarial review's 43 findings (forged measurements, self-replacing journeys, rollbacks, NaN, unpinned runner scripts…) are each a test. `aloop mission baseline restore` reinstates an archived version. Tests: `mission-{journeys,baseline,evaluate}.test.py`.
- The mission layer core (ROADMAP §4.12, M9.0): `aloop mission init "<mission>" --mode autonomous|spoon-fed --budget-usd N` writes a sealed `docs/agents/mission/mission.json`; `mission check` passes only when its exact content carries a human `mission.approved` event (`mission approve --by NAME`), so a changed mission or budget is caught; `mission status` is the per-kind snapshot the loop decides from; areas are discovered from `plugin/mission/<area>.py` and their tests run by a Makefile glob, so the parallel M9 tracks add files instead of editing shared lists. Reason: the owner's "Missionary Aladdin Genie" spec. Test: `mission-core.test.py`.
- The planner persona gives the sprint `plan.md` stage quoted (`stage: "1"`); `persona-shapes.test.py` validates that shape against `planning-artifacts.kdl` as written. Reason: live runs 38, 39 and 41, a bare `stage: 1` (a YAML number) got every sprint plan.md refused once (F020).
- `targets`: a `create` of a test file takes its `planned_symbol` from the task's own `tests` (the first `fn` listed for that path). Reason: live runs 36–41 had 8 planner blocks "create needs planned_symbol" on a new test file whose tests the plan already named. Test: `semantic-targets.test.py`.
- RED is verified on JS: with `node --test` (or npm/yarn/pnpm test, jest, vitest, bun, deno) in the gate matrix, a RED whose test file cannot load what it imports (a missing module, export or name) is blocked, like a Go build failure, and the red-worker persona says where each language keeps its shim. `make e2e-live YES=1 INTENT=camel` is the JS fixture (needs `node` and `npm`). Test: `any-language.test.py` check 12, `e2e-live-hosts.test.py` 5d.
- `ensure-tools --resolve` skips its own build when it is stale (older plugin version or tool sources), so a current binary on PATH wins, and with none the shim rebuilds. Reason: live runs 38 and 40, a worker's `selfcheck` (no `CLAUDE_PLUGIN_DATA`) resolved a 0.11.0 `ctx-symbols` in `~/.local/share/aloop` ahead of the session's current build, and the structural reviewer reported a false HIGH on `.aladdin/worktrees/` copies. Test: `ensure-tools.test.py`.
- GREEN may edit any language's test files (to drop RED's shims) besides its scope, not only Rust's `tests/*.rs`; RED and GREEN share `DEFAULT_TEST_GLOBS`. Reason: live run 39, a Go GREEN removing the shim from `roman_test.go` was blocked 10 times as out of scope. Test: `any-language.test.py`.
- `make e2e-live YES=1 INTENT=roman` runs the loop on a Go intent (Roman numerals; needs `go`, checks `func Test`, `go test ./...` and no `t.Skip`). Run 38, the first Go run: 12/12, 14m15s, $1.02.
- `aloop budget contract` gives the story's (or sprint's) `init.md` its `type: init` frontmatter: it creates the file with it, or puts it on top of a file without one, and never rewrites a file that has it. Reason: live run 38, the supervisor began the sprint dir's `init.md` with a dispatch block, and `gate-structural-integrity` blocked the reviewer 7 times (STUCK twice) on the missing header. Test: `budget-contract.test.py`.
- `gate-standards-cited` blocks a `standards.md` whose gate matrix the gates cannot run (no `## Gate matrix` heading followed by one fenced block of commands), and the standards persona states that format. Reason: live run 37, the first matrix was a table, it parsed empty and RED was blocked 3 times until standards was re-run. The matrix parser moved to `bin/_matrix.sh`, shared by both. Test: `scripts/test/any-language.test.py`.
- `make e2e-live YES=1 INTENT=slugify` runs the loop on a Python intent: it seeds a Python package, needs `python3` and `pytest` instead of cargo, and checks for `def test_`, a passing `pytest` and no skips. Every intent's post-run checks now run to the end (run 37 died on an unbound `SUPPRESS_RE`; test: `e2e-live-hosts.test.py` check 7).
- RED is checked on any language, not only Rust. In a repo with no Cargo.toml, `gate-red-verify` runs the test command declared in the project's `standards.md` gate matrix (pytest, `go test`, npm/yarn/pnpm test, jest, vitest, and others) and blocks a RED whose tests pass. With pytest it also blocks an import or collection error (exit 2) and an empty collection (exit 5); with `go test` it blocks a build failure. The default RED test globs now cover Python, Go and JS test files and a top-level `tests/`. Reason: a Python RED whose tests already passed used to be accepted with only a warning. Test: `scripts/test/any-language.test.py`.
- CI `macos` job: `make test-hosts` and `make conformance` on macos-latest. Reason: the v0.12.0 release run on a Mac found two bugs (symlinked temp dirs, another checkout's shims on PATH) that the Linux jobs never saw.
- `gate-supervisor-scope` blocks the supervisor from writing an agent's `output.md` block, with Write/Edit or with a shell redirect or `tee` while a sprint is live; it names the way out (re-dispatch the agent). Reading `output.md`, appending `init.md`, a dispatched agent's append and a worker's shell in its linked task worktree (Codex, OpenCode) all pass. Reason: live run 29, the supervisor appended a final-gate block itself after the final gate's report was lost; SKILL.md's prose rule is now a gate, like never-commit-on-main. Test: `scripts/test/supervisor-scope.test.py`.
- `gate-final` now checks comms for a final-gate worker dispatched under a task contract: its latest `output.md` block must be its own, with the shell-heredoc instruction when it is not. The final-gate persona gains a Report section and the finish order (append, then selfcheck). SKILL.md runs the planning roles in the foreground and says never to write an agent's block. Reason: live run 29, the final gate's Write was refused, its report stayed in a discarded worktree copy, its stop passed and the supervisor wrote the sign-off block itself; the supervisor also spent 5 turns polling for the planners' files. Test: two conformance cases (§6.6).
- `aloop budget contract <TASK_ID> --role R --story DIR [--scope G] [--attempt N] [--symbols S]` writes the supervisor's task contract (`<run-data>/state/tasks/<TASK_ID>.env`) with `BASE_REF=HEAD` and the resolved `BUDGET_*` (the story's tasks.md `budget:` line wins), refuses a run-data or missing story dir and an unknown role, and prints one line. SKILL.md tells the supervisor to use it instead of a heredoc. Reason: live run 26's supervisor hand-wrote 9 contracts (about 400 characters each of keys the harness owns), model output re-read on every later turn. Test: `scripts/test/budget-contract.test.py`.
- `gate-dispatch` now refuses a dispatch of any aloop role whose `model` is not the project's confirmed one (`aloop models resolve <role>`, matched by model family so `haiku` and `claude-haiku-5-5` agree), or that passes no model (which would fall back to the agent file's default, opus for the planning roles). Reason: live e2e run 20 dispatched planners on opus and workers on sonnet against a project whose defaults.md said haiku for both, and cost $2.79 instead of $0.99 for the same 12/12 result. Test: `scripts/test/dispatch.test.py`. Live run 21 with the gate: 12/12, 8m17s, $0.66, every dispatch on haiku Run 23 on the two-story `wordfreq` intent: 13/13, 10m58s, $0.76, 0 gate blocks (ledger rows for runs 20–23 in `docs/evidence/README.md`).
- Evidence ledger (ROADMAP §4.11): `docs/evidence/README.md` lists every live run behind a public
  number (intent, plugin version, checks, wall, cost, wakes, plugin reads, gate blocks, reproduce
  command); `bin/run-summary <run-dir>` writes a run's `summary.json`, `summary.md` and ledger row from
  the session's `result` lines and the gate log, and `e2e-live.sh` calls it. README and the site link
  every figure to the ledger; `scripts/test/evidence.test.py` fails on an unsourced figure.
- `run-summary` counts a `<plugin>/schemas/…` reference as schema use, not a plugin-source read, also
  when the path is bound to a shell variable first (run 19: 5 → 0).
- `e2e-live.sh --host codex|opencode` (`make e2e-live YES=1 HOST=…`): the north-star run on the other
  hosts: `aloop install <host>` into the seeded repo, then `codex exec --json --full-auto` or
  `opencode run --format json` with the host's model routes, the same intent, approval and checks;
  `--dry-run` prints the command. `run-summary --host` records the host and names it in the reproduce
  command; a transcript with no `result` line records the cost as unmeasured (—), never $0.00.
  Test: `scripts/test/e2e-live-hosts.test.py`.
- Natural-language auto-trigger (ROADMAP §4.11): `bin/intent-trigger` on UserPromptSubmit adds context
  to run a plain build/fix request as `/aladdin "<intent>"` when it lands in an aloop project with no
  sprint running. Quiet for questions, slash commands, short replies, a live sprint lock and non-aloop
  repos; switch off with `ALADDIN_AUTO_TRIGGER=off` or `intent: {auto_trigger: false}` in
  `.aladdin/config.yaml`. Wired for Claude Code and Codex (hooks.json) and OpenCode (`chat.message`).
- The planner's stop gate (`gate-stage2-complete` on SubagentStop) now logs its verdicts to `gates.jsonl` and the event stream like every other gate, and the stuck release covers the planner: the same block three times in a row releases its stop unverified with a `state/stuck/plan-sprintN.<agent>` marker the supervisor acts on (a re-dispatch is a new agent id and starts over). A direct call (the supervisor's own check, `selfcheck`) is logged as a self-check and never releases. Reason: live e2e run 19's re-planning planner was blocked 9 times on one unchanged reason, none counted. Test: `scripts/test/planner-stuck.test.py`.

- `run-summary` reports `selfcheck_blocks`, the blocks a worker's own `selfcheck` caught before stopping (they never reach the supervisor), beside `gate_blocks`. All 3 of live run 27's blocks were such catches. Test: `scripts/test/evidence.test.py`.

- `gate-dispatch` copies the task contract into a manual task worktree (`aloop task-worktree add`) on every dispatch, refreshing the role per stage, so the worker's `aloop bind` finds it. Reason: in live run 28 the supervisor wrote only the main-tree contract, RED's bind failed, and its stop blocked twice in the shared tree. Test: `scripts/test/dispatch.test.py`.
- `make conformance` now covers ROADMAP §6.1 and §6.10–6.20 (except 6.15) by running the focused test of the tool that holds each item. Before this, its report said those items "do not exist yet", though they shipped in v0.12.0. It now reports 74 checks across 19 of the 20 items. §6.15 (re-decomposition) stays explicit: it is measured by live runs. CI's rust job sets up Node 22 for the OpenCode test.

### Fixed
- **`make test-hosts` passes with md-db installed.** `supply-chain.test.py` (from M0.9's dependency grant) ran `gate-stage2-complete` on planning docs md-db's schema rejects (no `Sprint goal`, `Pre-flight` or `scope` sections), so it passed only where md-db was absent, as on CI's host jobs, and failed on a machine with the bundled tools. The fixture's docs now pass the schema, so the gate judges the same plan either way. Test: supply-chain, run with and without md-db on PATH.
- The mission artifact gate (`gate-mission-artifact`, ROADMAP §4.12, M9.9) after a fourth review (each finding now a test in `mission-roles.test.py`, with its allow-control): a ledger restore during a role's run is the supervisor's repair only when every row after HEAD's committed copy (or after the good rows of a ledger the run started broken) is one the run started with, byte for byte, or a command's append, so a row edited in place with its event_id kept and the chain hashed again blocks again; a run that wrote nothing on a ledger broken before it is a note only for a role whose own commands decide from the ledger (`ledger_bound` in roles.json, each checked to refuse); every file in `docs/agents/intents/` counts, so the human's words `aladdin` keeps beside an intent (`raw-*.txt`) and a new `*.json` no intent id names (which `aladdin run` would pick) are no role's to write; an event names an intent only by its own `refs.intent` or `intent_id`, never by a ref its caller picks (`intent new --raw-ref`); the planner can no longer flip a `source: mission` intent to another source to pose it as the human's; and an intent a supervisor's `git merge` or `git pull` brings in or removes during a role's run no longer blocks the role, while one the role then changes still does.
- The mission artifact gate after the fourth review's second round (each finding a test in `mission-roles.test.py`, with its allow-control): only a `git merge` or `git pull` during a role's run brings a file into `docs/agents/intents/` (the HEAD reflog entries since the run started say so, and for a merge it made the file is the other side's blob), so a commit of the working tree (the human's `git commit -am`, or one made on a branch and merged) no longer hides the Mission Planner's rewrite of the human's intent or its own invalid intent from `intent check`; the Evaluator's `evaluate` and `goal close` decide from the ledger (`ledger_bound`), so an Evaluator run that wrote nothing on a ledger broken before it is a note again, not a block every round until the stuck release, and `mission evaluate` refuses on a broken ledger before it writes a gap list (it used to leave one no `eval.completed` record backs); and intake's fill may change an intent's source to another of the human's (`prompt` to `mixed` after a screenshot, with a question still open), so `aladdin "<text>"` during a role's run no longer tells the role to delete the human's request, while a change to or from `source: mission` still blocks. Its over-block check and review found more: every command a role's persona, eval suite or handout names that refuses on a broken ledger is now in its `ledger_bound` (the Scout's `journeys retire`, the Product Tester's `baseline measure` and both measuring roles' `baseline apply`, and the planner's `goal retire` from M9.50), and the test checks the list is complete, so a run of any role that wrote nothing on a ledger broken before it is a note, as before these reviews. The note needs every ledger problem to be one the run started with, so a ledger event a role appends to the run log from a program, with no row, is no excuse. The words `aladdin` keeps beside an intent still count in every role's run: a program's write (`python3 -c`) is invisible to the scope gate, and `aladdin run` reads them back as the request.
- **A dsh run's usage and cost include dsh's own compaction and session-title calls.** The plugin logged `assistant/message` usage only, so the summary call of every compaction (which replays the whole prefix) and the session-title call were billed but never reached the usage log: the ledger, the time box and `run-summary --host dsh` (`cost_usd`, `cost_by_model`) left them out and reported the rest as the run's total. The plugin now reads each call dsh makes outside the agent loop (`llm/stream` with a `purpose`) from its own stream and logs it Claude-shaped, marked `aux`; an aux call is charged like any call but never becomes the context in use. Tests: dsh-runtime (priced calls = the 44 replies the endpoint served, title and compaction included; was 42), dsh-plugin, budget-meter, all failing before the fix.
- **A measured dsh cost under half a cent is no longer recorded as `$0.00`.** `run-summary` rounded the dsh total to cents, so a short DeepSeek run measured at $0.0014 was stored as `cost_usd: 0.0` with an evidence row of `$0.00`, the cell reserved for nothing measured. For `--host dsh` the total keeps 6 decimals like `cost_by_model`, and the row cell 4 (`<$0.0001` below that, judged on the unrounded total, so a run under half a micro-dollar, stored as 0.0, is not `$0.0000`). The ledger check (`evidence.test.py`) required `$N.NN` on every row, which a four-place dsh cell would fail; it now takes exactly the cells `run-summary` prints for a measured cost on the row's host (the `HOST=` of its reproduce command: `$N.NN` for Claude Code, `$N.NNNN` or `<$0.0001` for dsh) and refuses an unmeasured one, as `—` or as a price on a Codex or OpenCode row (accepted before as `$N.NN`), and a README or site figure in the `<$0.0001` form must be a ledger row too. Tests: dsh-runtime (`cost_usd` > 0 and the sum of `cost_by_model`), e2e-live-hosts (a $0.0015, a $0.000015 and a $0.00000015 run), evidence (run-summary's Claude and dsh rows pass the ledger check, another host's format or an unmeasured cost does not), all failing before the fix.
- **After a dsh compaction, the first request carries the handoff and the core principles.** The plugin injected the SessionStart(compact) context into dsh's inbox, which dsh admits only on a step's first attempt, so after an overflow (compaction, then a retry of the same step) or a step-pressure compaction the next request held only dsh's summary, and the handoff arrived one step later. The context now joins the first request after the compaction (appended in `agent/request` before dsh builds it), once; a request whose signal is aborted, or a session log that refuses the append, gets it injected instead. Tests: dsh-runtime (the handoff, the core principles and the tools note asserted on the overflow retry itself, once), dsh-plugin (appended once, with the core principles; a role's own request after its compaction gets nothing), both failing before the fix; dsh-plugin also checks both inject fallbacks.
- **OpenCode judges the supervisor's and roles' shell commands with `gate-supervisor-scope`, as every other host does.** The OpenCode plugin ran the gate only for write, edit and apply_patch, so on OpenCode alone the supervisor could commit on main or append an agent's `output.md` block during a sprint, and a role could rewrite its task contract with `sed -i`. `bash` now runs it, with the payload's `cwd` taken from the command's `workdir` (a commit in a task worktree is a worker's). Tests: opencode-plugin (three refusals and the worktree pass), failing before the fix.
- **A NEEDS-HUMAN release can no longer be forged, carries no text in the gate's voice, and is told once on every host.** `intent release` needs the intake's SubagentStop and a contract `intent new` issued (its `intent.received`) in `docs/agents/intents/`; a role's own file or another role's stop records nothing. Each question is one quoted line in the notice and in `ASK[intent]` lines, so an intake's text cannot start a `[aloop gate]` line. `intent hook` reports a record only to its own session and only while its contract is still the newest. dsh and OpenCode read a release from the gate's own marker line (the last one at a line start) and accept NEEDS-HUMAN only at the intake's stop (a question quoting `STUCK … NOT verified` read as STUCK before); they tell the supervisor through `intent hook`, which claims the record, so a later Claude Code or Codex session is not told again. Tests: intent-contract, dsh-plugin, opencode-plugin, all failing before the fix.
- **A gate with no doc named judges the project's planning doc, never a host's agent definition.** `gate-intake`, `gate-standards-cited` and the gate matrix lookup (`standards_file`) found `intake.md` / `standards.md` with `find | head -1` (or a locale-dependent `sort | tail -1`), so in an OpenCode project they could judge `.opencode/agents/intake.md` instead of `docs/agents/sprintN/intake.md`: on CI's file order the intake's Intent Contract was never checked and an open ask passed, and a worker's RED could run a matrix read from the standards agent file. The new `agentic_find_doc` (`bin/_finddoc.sh`) skips hidden dirs (every host's own config), linked worktrees, `node_modules` and `target`, and takes the newest match. Tests: intent-contract (decoys in `.opencode`, `.claude`, `.codex`, `.dsh`, a worktree; the newest sprint wins) and any-language (a decoy matrix the RED would pass), both failing before the fix.
- **mission-core's "another code" case no longer flakes 1 run in 256**: `approve <id> <code>ff` is a valid longer prefix of the content's sha256 whenever its 9th and 10th hex digits are `ff`; the case now appends two digits that never continue the sha.
- **An intake that stops to ask the human is released at once as NEEDS-HUMAN, on every host** (ROADMAP §4.9). `gate-intake` blocked the stop while the Intent Contract had an unanswered `ask` question, which cost 3 fix rounds and a BLOCKED report on dsh and OpenCode (up to 8 blocks on Claude Code) and pushed the intake to answer for the human. Now the stop is released NOT verified, as a STUCK release is: the questions are recorded (`intent release`, `<run data>/state/needs-human/`, `gate.failed` with `released=needs-human`) and the supervisor is told `intake <id>: NEEDS-HUMAN — released UNVERIFIED (not a pass)` with them (injected on dsh, in the `task` result on OpenCode, on the supervisor's next tool result on Claude Code and Codex through the new PostToolUse hook `intent hook`). The playbook says to ask the human, re-dispatch intake with the answers, and plan only once gate-intake passes. Self-checks, malformed contracts and incomplete intakes still block.
- **A planner is refused while the newest Intent Contract still has an unanswered `ask`** (ROADMAP §4.9). "Plan only once gate-intake passes" was prose only: a NEEDS-HUMAN release passes the intake's stop unverified and `gate-dispatch` admitted the planner after its model check, so a supervisor that missed the notice, or had not had it yet (on Claude Code it rides a PostToolUse, which comes after the planner's call when the intake ran in the background), planned from an intent with no `intent.normalized`, and `ids freeze` linked the plan to an older sprint's intent. `gate-dispatch` now refuses that dispatch while the new `intent open` lists open asks on the newest contract (the one gate-intake judges), each question quoted on one line, and says to ask the human and re-dispatch intake with the answers. The intake, standards and every other role are dispatched as before, and a project with no contract plans as before. Tests: `dispatch.test.py`, `intent-contract.test.py`, both failing before the change.
- **Tool-event gates read their hook payload as JSON.** `gate-supervisor-scope` and `gate-validate-artifact` read each field with a greedy sed over the raw payload, which took the last `"<name>": "<value>"` anywhere in it: a key in the model's arguments stood in for the host's field (an `agent_type` exempted the supervisor; a `cwd` moved its shell into a task worktree, so its commit on main went unjudged), a later field's `file_path` won, and an escaped quote cut a path short. Both gates now parse the payload with python3; a payload that is not a JSON object blocks (`gate-supervisor-scope`: while a sprint lock exists). The OpenCode plugin builds `tool_input` from each tool's declared arguments, so a `file_path` beside `filePath` no longer hides the written path from `gate-supervisor-scope` and `gate-mission-scope`. Tests: `supervisor-scope.test.py` (34), `opencode-plugin.test.mjs`.
- **Gates no longer misjudge a report under load.** `validate_comms`, `gate-red-verify` and `gate-structural-integrity` checked text with `printf|echo "$x" | grep -q` (the role line through `head -1`) under `pipefail`, which failed whenever the reader stopped before the writer finished: a well-formed report was blocked now and then (the conformance §6.6 "missing '### Next'" flake) and almost every report longer than a pipe holds was blocked, at the role line ("not from '<role>'"); a `regressed=1` RED got through now and then on a report short enough to fit in a pipe; a HIGH structural finding ahead of a long findings list always got through. They read here-strings now. 4 new conformance checks (82) give them text past twice a pipe's size.
- The mission role path guard (`gate-mission-scope`, `_shellread.py`) reads the shell idioms a second adversarial review found it missed or misjudged: `if [[ … ]]; then`, for/select loop variables, export/declare/local and array assignments, a script fed to a shell on stdin, `xargs -I`, perl `-0pi`, brace expansion, `cd` scoping, `time -p --`, su/setsid/runuser; downloads and installs, in-place tools and formatters, mv/rsync sources, removals reaching `docs/agents/mission/`, the rest of the git writes; and it no longer blocks BSD `sed -i ''`, `find -exec … {}.bak` or an unknown `tar -C`. No mission role or builder sets `ALOOP_JUDGE_CMD` (M9.42), a non-planner role creates no Aladdin intent, and a builder runs no writing `mission evaluate|assess`. Test: `mission-scope-bash.test.py` (452 commands).
- The mission role path guard after its round-4 review (`mission-scope-bash.test.py`, 718 commands, none allowed that master blocks where a block is wanted): a `cd` inside an if/case/loop body, a `{ …; }` group or a function, or after `&&`/`||`, may or may not have run, so the rest of the command is judged from each dir it may leave the shell in (a compound's own `} > f` from where it started); a loop body once per item; an unquoted `$VAR` splits into words; `eval` and `source /dev/stdin` run in the calling shell; a background job's `cd` stays in it; nesting past 8 levels, or more states or commands than the gate can judge in its time, blocks. find's -name tests bound a removal across `-o` groups and negations but not after the action, `-fprint`/`-fls` are writes, `wget --spider -O`, a global npm install with `--prefix`, `--global=false`, `os.environ.__setitem__/update`, `xargs -i`, runuser's options and `command -p export` are read. `find … | xargs -I{} rm -f {}` and the cleanup idioms with `-prune -o` or `-not -path` are no longer blocked.
- **CI's macos job runs the real dsh runtime test, and `make conformance` no longer reads the caller's tools dir.** The macos job ran `make test-hosts` with no dsh installed, so `dsh-runtime.test.mjs` printed "skip" and exited 0 while the README said macOS ran the same host tests; it now installs the pinned dsh exactly as the hosts job does and sets `ALOOP_REQUIRE_DSH=1`, and `readme.test.py` checks that every CI job running the host tests does, with none of the plain edits that skip or forgive the install or the tests (`if:` or `continue-on-error`, quoted or not, `defaults:` or another `shell:`, `|| true`, an env on the tests step other than `BASH32`, such as `MAKEFLAGS=-n`), clear `DSH_BIN` or set `ALOOP_REQUIRE_DSH` to anything but 1 (workflow, job or step env, or a later `$GITHUB_ENV` write), and that the pin matches as a whole token (`rc.20` passed for `rc.2`); before, each of those passed it (an unquoted `if:` or `continue-on-error` on the install step only when added in both jobs). It is a text check, so an edit written to hide (a YAML escape, an anchor) is left to review. The ci.yml header now counts its five jobs (it said four) and names the README section that lists them, and readme check 8 looks for each job's bullet inside that section. The conformance harness passed the caller's `CLAUDE_PLUGIN_DATA` and `XDG_DATA_HOME` through, and ensure-tools looks there before PATH, so an installed ctx-symbols stood in for the scripted one a case puts on PATH and for the grep fallback CI runs (a passing one under `XDG_DATA_HOME` failed 10 of 82 checks); it drops both, for the gates and for the focused suites it runs. PATH is still the caller's: a stale or broken ctx-symbols first on it still changes the result (an `exit 0` one fails 8 of 82; a current 0.12.0 one passes 82), an open ROADMAP §4.9 item. The §6.6 long-report case now has long notes after `### Next`, so that check put back alone in its old `printf | grep -q` form fails it (before, it passed and only the §6.3 regressed case caught it). Its first macos run caught a timing dependence in the runtime test: on the slower runner the state-assessor's run overlapped intake's fill of a just-made intent, which the mission artifact gate cannot attribute (ROADMAP M9.41), so the test now holds its intake's contract until the state-assessor has started.
- A goal that crosses an ethics hard line no longer deadlocks the mission loop (ROADMAP §4.12, M9.29): `mission evaluate` skips a hard-lined (retired) goal, so the next eval covers the whole mission, and `mission tick` hands out EVALUATE and then DERIVE_GOAL for the next gap; when a hard line holds every open gap, the loop asks the human instead of handing out a derive that would refuse.
- The door gate (M9.30) and the shell reader (M9.38) after a third adversarial review (24 findings, each now a test): the reader ends a `$( … )` where bash does (a here-string, `<<` inside `$(( ))`, `(( ))`, `${…}`, `$[…]` or a `#` comment, a `case` pattern's `)`, two heredocs on one line), so `x=$(cd /tmp; cat <<<hi\n)` no longer hides the next line from the scope gate either; `[[ … ]]&&`, a heredoc delimited by `$X` or `*`, `$((cmd) …)` and `((cmd); …)` that are not arithmetic, `for x do`, `coproc NAME {`, a pipe into `( bash )`, the last stdin redirect, a python that execs its stdin, `/dev/stdin`, the `aladdin` and `agentic` entry points, `bash SCRIPT`, a ledger or run log reached through `cd`, a glob or `--in-place`, `npm -g` with option values or install aliases, and a secret value containing ` --help` no longer slip through; `git switch -c x && git push -u origin HEAD` from the default branch, `cd "$(git rev-parse --show-toplevel)"`, read-only perl filters and python readers that only print, `gcloud … list`, `rm -rf /tmp/x/.aladdin` and `mv .agentic .aladdin` are two-way; a 200 KB python heredoc is read in milliseconds, not past the 8 s deadline; a revoke recorded on another branch closes an authorization whose ledger time a fast clock pushed ahead (both are compared on the run log's clock).
- The door gate (M9.30) after its second adversarial review (26 findings, each now a test): it reads Bash with the scope gate's `_shellread.py` (M9.38), so `V=$(cat VERSION); git push origin main`, one-line `if`/`for`/`{ …; }` bodies, `cat <<< x` before a push, `git push origin 2>&1`, `find \( … \) -exec npm publish` and `bash -s <<EOF` no longer slip through, and a commit message or PR body with a quote inside `"$(cat <<'EOF' … )"` is no longer stopped; reads and tests that mention `record_human` or `door.authorized`, lint pipelines through `xargs`, `npm test -- -g`, an app's own `mission/ledger.jsonl` and secret commands' `--help` and dry runs are two-way; `git push origin HEAD` on the default branch asks, and erasing the run log is a wall; the human's authorize or revoke no longer fails, and an authorized door is no longer denied, while another process writes the ledger; a read past 8 s fails closed.
- `mission tick`'s CONFIRM_BASELINE and ASK_CONSENT hand-offs name the line the human types (`confirm <id> <code>`, `consent <id> <code>`, the same code the grant checks) and the command that then records it, like CONFIRM_MISSION already did; `/aloop:mission` relays that line instead of waiting for a yes in other words (M9.17). Tests: `mission-tick` (typed from the hand-off), `mission-skill`, `mission-e2e`.
- `host-adapter` lifts a writer's confinement only for a bare `aloop bind <worktree>` made of plain words (a redirect to `/dev/null` or `2>&1` may follow): a bind in a comment, chained to another command (`make gen; aloop bind /wt`, `aloop bind /wt;echo>x`) or holding a `$(…)` used to skip every check on Codex. Test: `host-adapter.test.py`.
- `gate-supervisor-scope` treats source inside a task worktree (`.aladdin/worktrees/<id>/…`) as production source, so a supervisor can no longer hand-edit a worker's code there during a sprint; the worktree's own marker dir stays a control file. It judges a path where the write lands (`..` and symlinks resolved), so `.aladdin/../src/x.rs` is source, and its task.env fallback exempts only a sub-agent, never the supervisor's hook run inside a worktree after a `cd` (all hosts). Test: `supervisor-scope.test.py`.
- `e2e-live.sh`'s seed init re-renders no host install (`ALOOP_NO_HOST_RERENDER=1`), so a run no longer rewrites the user's global Codex agents. Test: `e2e-live-hosts.test.py`.
- `gate-validate-artifact`, `gate-intake` and `gate-memory` default `CLAUDE_PLUGIN_ROOT` like the other gates: without it (OpenCode, dsh) the first blocked every valid planning artifact with an unbound-variable crash and the other two skipped their schema check.
- `capabilities.json` gives OpenCode `gate_blocking: outer`, matching its adapter's `enforce_gate` (its stop gates run through the outer controller); `host-adapter.test.py` now fails when the matrix and an adapter disagree.
- The gates find `standards.md` from a worker's worktree. The standards role writes it to `docs/agents/sprintN/`, which is git-ignored and so absent from every worktree, and the gates looked only in the worktree. Every RED, GREEN and final gate in a worktree therefore ran the default Rust matrix instead of the project's own. They now read it from the story's sprint (`STORY_DIR`), then this tree, then the main tree. A non-cargo project with no matrix at all now blocks with a message naming `standards.md`, instead of running `cargo fmt`. Found by live run 36 (Python). Test: `scripts/test/any-language.test.py`.
- `ctx-symbols conflicts` skips `.aladdin/`. `aloop task-worktree add` checkouts live under `.aladdin/worktrees/`, and a merged one duplicated every symbol of main as HIGH findings (run 36: 4 structural-review rejections).
- GREEN and the final gate refuse skipped tests in Python, Go and JS/TS, as they already did `#[ignore]` in Rust: `@pytest.mark.skip`/`skipif`/`xfail`, `pytest.skip(`, `@unittest.skip`, `t.Skip(`, `.skip(`, `xit(`, `xdescribe(`. Before, the check scanned only `*.rs`. The final gate now also finds a planned Python or Go test by its `def` or `func`; before, it looked only for `fn` and so blocked every planned Python test as missing. Test: `scripts/test/any-language.test.py`.
- The gate matrix in `standards.md` runs on stock macOS bash 3.2. It was read with `mapfile`, which bash 3.2 lacks, so the matrix came back empty and the default Rust matrix ran instead: a non-Rust project's workers were blocked on `cargo fmt`, and a Rust project's own matrix commands were skipped. Test: `scripts/test/bash-portable.test.py`, which also rejects any bash-4+ construct in the plugin's shell scripts. The macOS CI job runs it against `/bin/bash`.
- `gate-supervisor-scope` fails closed when `date` prints a non-number. Before this fix, bash 3.2 (the default `/bin/bash` on macOS) treated the bad lock-age check as "stale" and allowed the write. The new macOS CI job caught it.
- `e2e-live.sh` runs on a Mac: it used GNU `timeout`, which macOS lacks, so the supervisor CLI never started. It now falls back to `gtimeout`, then to a perl alarm. The new macOS CI job caught it.
- `gate-red-verify` suggests `pub fn` (not `pub struct`) for a missing lowercase name on macOS: its `[A-Z]*` pattern also matched lowercase names in a UTF-8 locale. It now uses `[[:upper:]]*`. A failing conformance check now prints its full block. The new macOS CI job caught it.
- `stats sprint-close` and the sprint charge compare story dirs by realpath, so a project reached through a symlink (every macOS temp dir: `/var` → `/private/var`) no longer counts 0 attempts, and `sprint1` no longer matches `sprint10`. Reason: `budget-soft-telemetry.test.py` failed on a Mac release run.
- `ensure-tools --resolve` skips any aloop plugin `bin/` on PATH, not only its own: another checkout's `ctx-symbols` shim ahead on PATH made `make conformance` hang. Reason: Mac release run.
- `e2e-live.sh` runs the supervisor CLI without the parent Claude Code session's id, SDK URL, memory store and messaging socket. Reason: live runs 32-34, started from an agent session, reported that session's id and recalled its team memory, so the measured supervisor was not a clean one.
- SKILL.md Part B states how one task's RED, SCAFFOLD and GREEN share a worktree on Claude Code: RED runs with `isolation: "worktree"`, then `aloop task-worktree add <TASK_ID> <RED's branch>`, and SCAFFOLD/GREEN bind to that path and merge `agentic/<TASK_ID>`. Reason: live runs 31-33 each rediscovered it.
- `gate-supervisor-scope` now also matches `ScheduleWakeup` and blocks it for the supervisor while a sprint is live: a dispatched agent's result arrives on its own notification. Reason: live run 32 set a 1200s wakeup while the planner ran in the background and the headless session idled 12 minutes after the final gate.
- `task-worktree <cmd> --help` prints usage instead of creating a worktree named `--help`, and a TASK_ID starting with `-` is refused (exit 64). Reason: live run 32.
- `gate-scaffold-verify` no longer demands a `SUB-AGENT-TODO` panic for a listed symbol that already existed at `BASE_REF`, in a file the scaffolder left unchanged: it implements nothing. A changed file with no stub is still rejected. Reason: live run 31 (semver), T2's tests called only T1's finished `parse`, the scaffolder listed it, and the gate blocked it 4 times (stuck release, a second dispatch). Test: two conformance cases (§6.3).
- SKILL.md's data-plane tree drew `sprintN/` under `.aladdin/` (the run-data dir); it is now under
  `docs/agents/`, and `.aladdin/` is drawn as run data only (live run 24's haiku supervisor put the
  whole sprint in `.aladdin/sprint1/`). `scripts/test/skill-layout.test.py` checks the tree and holds
  SKILL.md to a 50 KB budget so the #43 trim does not grow back.
- `gate-red-verify`: when RED's tests do not compile, the block names each symbol they cannot find and the shim to add (`pub fn <name>(…) -> … { todo!() }` or `pub struct <Name>;` in `tests/common/mod.rs`, marked `// agentic:shim`, called through `mod common;`) instead of a bare "add mod-common shims". Reason: live run 26, a RED worker blocked 5 times and hit the stuck release. Test: conformance §6.3.
- The comms gate's "latest output.md block is not from '<role>'" block now says how to append the
  report from a worktree (`cat >> … <<'EOF'`), like the missing-block one (live run 25: a GREEN worker
  refused by the Write tool stopped three times on it and hit the stuck release). Conformance case.
- `gate-stage2-complete` and `gate-dispatch` refuse a sprint (or a `STORY_DIR`) inside the run-data dir (`.aladdin/`, `.agentic/`) and name `docs/agents/sprintN/`; with no argument the stage-2 gate looks in `docs/agents/` first. Reason: live run 24 (a haiku-supervisor experiment) planned and built the whole sprint under `.aladdin/sprint1/`, which is git-ignored and never committed, and every gate passed it. Tests: `scripts/test/planner-stuck.test.py`, `scripts/test/dispatch.test.py`.
- Final-gate persona: the suppression check is the gate's (`#[ignore]`, `.skip(`, `xit(`,
  `#[cfg(not(test))]`, run by `selfcheck final-gate`), not an open-ended list; an `#[allow(dead_code)]`
  in `tests/common/` is not a suppression (live run 22: the persona failed the sprint on it and cost a
  GREEN re-dispatch). Test: `scripts/test/suppression-contract.test.py`; eval: final-gate #4.
- RED, GREEN and SCAFFOLD worker prompts now give the finish order explicitly: append the `output.md` block, commit, then run `selfcheck`. The old text named the commit and the block-first rule in two separate sentences, and in live run 27 two scaffolders ran `selfcheck` before committing. Test: `scripts/test/dispatch.test.py`.
- Planner persona: a later task's RED tests must fail against what the earlier tasks leave on main, not only the empty tree (live run 19: three of T2's tests passed against T1's placeholder, costing a re-plan).
- `targets check` no longer rejects a `create` change whose file already exists **and defines its planned symbol**: that change has shipped. A mid-sprint re-plan re-runs the planner's stop gate over the whole plan, and live e2e run 19 blocked the planner 9 times on T1's merged `create tests/parse.rs` while its brief said not to touch T1. `target` now resolves such a change to `file:line`. Test: `scripts/test/semantic-targets.test.py`.

### Added
- `gate-supervisor-scope` now also enforces **the supervisor never commits on main**: a `git commit` from the main agent in the main tree while a sprint is live is blocked (a commit inside a task worktree, the initial commit of an unborn repo, `task-worktree merge` and a stale lock pass). Reason: live e2e run 16's `Track Cargo.lock` commit on main traced to nothing; the rule was prose in SKILL.md only. Test: `scripts/test/supervisor-scope.test.py`.

### Fixed
- `budget hook`: the worker's `TASK_ID` is read from the first transcript line that names one, not
  the first `user` line — Claude Code now prepends a session-context attachment, which left the
  worker unbound and its first `selfcheck` blocked "STORY_DIR unset" (live run 18).
- `budget hook pre` seeds the story's `output.md` with its `type: output` frontmatter before the
  worker's first tool call, so a bare `cat >>` of the report block no longer fails the comms gate
  (live run 18: 4 blocks). An existing `output.md` is never touched.
- `budget hook`: a structural reviewer or final gate dispatched without a worktree gets the contract
  copy in the main tree for its dispatch (removed when it stops), so its own `selfcheck` finds the
  task (live run 19: "STORY_DIR unset").
- `gate-scaffold-verify` reads `.aladdin/scaffold-symbols` lines written in the `### Scaffold` report
  shape (`+ create fn crate::Foo @ src/lib.rs`): markers, verbs and keywords are skipped and a crate
  path is reduced to its name (live runs 18–19: `create` was "defined 0 times", 4 blocks in run 19);
  a zero-count block now names the file's expected shape.
- `symbol_count` grep fallback (no `ctx-symbols`): a no-match grep under `pipefail` printed a second
  `0`, so the scaffold gate's block text broke mid-sentence on CI-like hosts; it prints one number.

### Changed
- Links, manifests (`homepage`, `repository`), the installer's printed next steps and the site point at `adeelahmad/aloop` (the old `agentic-agile` URL redirects). The workflow diagram, OVERVIEW and plugin README use the current names and run-data path (`.aladdin/`); OVERVIEW's north-star numbers now come from the evidence ledger; the Rust minimum is 1.85 everywhere.
- The supervisor's playbook is 16% shorter: the sections a normal run does not need (Codex/OpenCode notes, the budget re-plan route and breach classes, review blind spots, the script list, transcripts, worktree hygiene) moved to `skills/aloop/reference.md`, read on demand from one-line pointers; OpenCode installs copy it beside the skill. Reason: SKILL.md is re-read on every supervisor turn (run 26: 6k fewer tokens per turn). Test: `aladdin-cli.test.py`.
- SKILL.md: a RED mandate names `tests/common/mod.rs` as the shims' home, never a `src/` path
  (one `gate-red-verify` block per live run 14–18 came from a mandate saying "shim in `src/lib.rs`").

## [0.12.0] - 2026-10-18

The first release of **aloop** (Aladdin's Loop), the plugin formerly published as agentic-agile.
It carries the 0.11.0 rename (below: *Upgrading from agentic-agile*) and everything the roadmap
shipped since v0.10.1: the intent contract and the `aladdin.event/1` stream with `events trace`
(a commit on main answers with its task, gates, plan, intent and approver), sprint budget and
admission control, the planning feedback lifecycle, frozen ids, semantic targets, the stuck
release, the impact-provider seam, the portable host core (Claude Code, Codex, OpenCode), run
data under `.aladdin/` with a `.agentic/` fallback, and seventeen measured live runs of the
north-star loop (`make e2e-live`), each of which fixed a gate false positive or a dead path.

**Upgrading from agentic-agile:** uninstall `agentic-agile@agentic-agile-marketplace`, install
`aloop@aloop-marketplace`; `agentic …` commands keep working as aliases and existing `.agentic/`
project data is read as before (see 0.11.0 → Compatibility, and README → *Upgrading*).

### Changed
- **The README is tested** (`scripts/test/readme.test.py`, in `make test-hosts`): the §4.11 section
  order, every `aloop <tool>` / `aladdin <sub>` it names exists, the install lines name this
  repo's plugin and marketplace, every relative link resolves, and every demo time/cost figure
  is one ROADMAP §0 records. Reason: the README was the last §4.11 row without a test.
- **Run data moves to `.aladdin/`** (ROADMAP M1). Fresh projects keep transcripts, budgets,
  the ledger, logs, state, host records and task worktrees under `.aladdin/`, next to
  `config.yaml`; `.aladdin/.gitignore` (written by the plugin) keeps everything but
  `config.yaml` out of git. A project that already has `.agentic/` keeps using it until
  `aloop layout migrate` moves it (refused while worker worktrees are live); `aloop layout
  show` says which dir is live and `aloop layout check` fails unless the run data is
  git-ignored. Every `AGENTIC_<KEY>` env var and settings key accepts `ALADDIN_<KEY>`
  (`AGENTIC_` wins when both are set). The gates and `budget` find the task contract in
  either dir, so a supervisor that writes the old literal path is still understood. The
  worktree-local markers (`task.env` copy, `budget-exceeded`, `scaffold-symbols`) move with
  it: written to the worker worktree's `.aladdin/` (guarded), read from `.agentic/` too.
  Test: `scripts/test/layout.test.py`; every suite runs on the new layout.
- **Workers append their `output.md` block before `selfcheck`** (RED/SCAFFOLD/GREEN personas,
  agents and pipeline sources). Reason: the soft-limit line said "run selfcheck, append your
  report", so workers self-checked first and were blocked for a missing report block: 4 of
  run 16's 9 blocks, 3 of run 15's 6.
- **The supervisor never commits on main** (SKILL.md): every commit on main arrives through
  `task-worktree merge`. Reason: live run 16's one untraceable commit was the supervisor's own
  `Track Cargo.lock`; the e2e fixture now commits the lockfile in its seed.
- **A wave with one dispatchable task runs in the foreground** (SKILL.md orchestrator loop).
  Reason: live run 15 dispatched every single-task wave in the background and woke 16 times,
  each wake re-reading the supervisor's context (5.5M cached tokens, $1.26 of $1.42); run 14,
  foreground, woke twice for $0.75. Background dispatch + `budget watch` stays the rule for
  parallel waves. The host table's "merge a passed task" row names `task-worktree merge`.
- **The soft token limit is telemetry only** (ROADMAP §3.1). Crossing it no longer tells
  the worker to wrap up; `budget` records `task.token_soft_limit` once per attempt in
  `.agentic/logs/events.jsonl`, `stats.md` counts it, and `NEXT.md` lists those tasks as
  planner input. The soft *time* limit still warns.
- **No post-kill narration** (ROADMAP §3.5). At the hard limit the worker is stopped on
  the crossing call instead of being given a last call to write its report. The harness
  appends the gate-valid `status: re-plan` block to output.md itself (limits, worktree
  diff, transcript path) and records `task.token_hard_limit` / `task.time_hard_timeout`.
  A verdict reached before the worker's worktree is known still gets one call to find it.
- **The token meter counts classes separately** (ROADMAP §3.2). The budget charge is now
  fresh (uncached) input + output by default. Cache read and cache write are kept as
  their own classes in each attempt's state (`usage`), and context size is the latest
  call's, never cumulative cache traffic. `TOKEN_METER=context` in defaults.md (or
  `BUDGET_TOKEN_METER=context` in a task.env) keeps the previous context + output charge;
  `budget resolve` / `status` show the meter in force.
- **Budgets cover every model role** (ROADMAP §3.3). Intake, standards, planner,
  archivist, structural-reviewer and final-gate are metered against per-role profiles
  (overridable with `AGENTIC_BUDGET_<ROLE>` in defaults.md). They are observe-only:
  crossings are recorded as events, and the agent is never told or stopped.
- **Hard breaches are classified, not always split** (ROADMAP §3.4). The hook makes a
  deterministic first call (`TASK_TOO_LARGE`, `AGENT_LOOPING`, `EXTERNAL_SERVICE`,
  `TEST_SUITE_SLOW`, `ENVIRONMENT_SLOW`, `CONTEXT_PATHOLOGY`, `HOST_FAILURE`, `UNKNOWN`)
  from usage classes, tool calls and results, with its evidence in the output.md block,
  the event, `budget watch` and the new `budget classify`. The planner confirms or
  overrides it (`breach:` line) and acts per class (SKILL.md "Breach classes").

### Added
- **`log-execution --help`**, a default ledger (the latest `docs/agents/sprintN/execution.log`) and
  exit 64 with the usage on a wrong call. Reason: it had no usage, so the supervisor read its
  source twice per live run to learn that the last argument is the file. SKILL.md now gives the
  exact call and says the init-block section list is the whole shape (the supervisor also read
  `init.template.md` four times per run). `make e2e-live` counts plugin-source reads precisely
  (tool calls naming a plugin path, `--schema …/schemas/…` excluded): runs 13–15 were 9, 8, 6.
- **`task-worktree merge <TASK_ID> <BRANCH>`** records the §4.7 lineage on Claude Code, where the
  host makes the worktree and the supervisor merges it (so `task-worktree remove` never runs): a
  `--no-ff` merge, then `worktree.merged` + one `commit.created` per merged commit. SKILL.md tells the
  supervisor to merge with it (a raw `git merge` left live runs 11–14 with no traceable commits), and
  `make e2e-live` now checks every merged commit answers `events trace`.
- Stuck release: a worker that hits the same gate block 3 times in a row (one gate, task,
  attempt and worktree; `AGENTIC_STUCK_BLOCKS`) is released **unverified** instead of
  looping until its time box (live run 10 lost 29 minutes to a RED worker that stopped 29
  times on one unchanged reason). The release is not a pass: the gate leaves
  `.agentic/state/stuck/<task>.<attempt>` with the reason, `budget watch` prints a `STUCK`
  line once, and the supervisor re-dispatches with feedback or re-plans. A different reason
  or a new attempt resets the count; a self-check never releases. Every gate verdict now
  logs its worktree and a checksum of the block reason. 7 conformance checks (§6.9).
- **Portable project config** (ROADMAP §4.9). `.aladdin/config.yaml` (budgets, context,
  semantic, models, provenance, memory, git, plus per-role budget profiles) replaces
  `docs/agents/defaults.md` as the human's file. `aloop config migrate` writes it from the
  current settings; when it exists it is authoritative and defaults.md is rendered from it
  (`config sync`, run by SessionStart and `aloop-init --apply`), so the bash gates read the
  same values. `config check` refuses unknown sections, keys, bad numbers and schema.
- **The `HostAdapter` interface** (ROADMAP §4.9). `_host.py` names, per host, the one place
  the harness does each thing: capabilities, the dispatch vocabulary (spawn / wait / send /
  cancel / subscribe), model and transcript resolution, usage and context pressure,
  compact / rotate, the worktree seam, gate install and enforcement, tool policy. Claude
  Code is the reference; Codex and OpenCode are adapters. `aloop host describe` prints the
  contract, `host check` (in `make test-hosts`) fails if an adapter is incomplete or would
  enforce a gate as a warning. What a host lacks raises `Unsupported`; nothing is faked.
- **Abstract model routes** (ROADMAP §3.6). Roles map to `strongest | strong | economical`
  and each host resolves the route to its own id (`plugin/hosts/routes.json`; Codex: the
  session's model). `AGENTIC_MODEL_PLANNING` / `AGENTIC_MODEL_WORKER` default to
  `strongest` / `strong`; a pinned id still passes through. `aloop models resolve` is what
  the supervisor passes on dispatch and what `aloop install` renders; `--json` makes the
  route observable (conformance 18).
- **Sprint token envelope and admission control** (ROADMAP §4.2). `budget admit <task>`
  runs before each dispatch. At `SPRINT_TOKENS_SOFT` it prints one rollover warning, and
  at `SPRINT_TOKENS_HARD` admission closes (exit 3). Refused tasks are carried over in
  `sprintN/rollover.md` with the reason, gate-final accepts unticked boxes only for those
  tasks (`budget rollover-check`), and NEXT.md lists them for the next planning cycle.
  Events: `sprint.token_soft_limit`, `sprint.admission_closed`, `sprint.rolled_over`.
- **Planning feedback lifecycle** (ROADMAP §4.3). `budget envelope <task>` prints the
  minimal failure envelope: limit, observed value, breach class, last gate, changed files
  and references, with nothing inlined. NEXT.md gains a "Planner feedback" section that
  applies the grace rule (0–1 failed or hard-breached tasks → no nudge; 2+ → one "plan
  smaller" nudge for the next cycle only) with a calibration verdict derived from the
  breach classes (`plan-smaller`, `raise-time`, `raise-tokens`, `reduce-context`,
  `fix-environment`).
- **The `aladdin.event/1` stream** (ROADMAP §4.7). `_events.py` and `bin/events` give
  every harness event one envelope (ids, `parent_event_id` / `caused_by`, role, host,
  model, authority, decision, refs, data) and refuse unknown event types. Budget events,
  every real gate verdict (`gate.passed` / `gate.failed`) and the worktree lifecycle
  (`worktree.created` / `merged` / `discarded`) are emitted into it. `events query` and
  `events lineage <task>` answer from the stream, with references only and no transcripts.
  `events authority` records the run's authority (who approved it, the mode, the scope and
  any overrides). `events decide` records one-line decisions with evidence refs, linked to
  that authority. A decision without an authority, with a multi-line reason or with an
  unknown kind is refused.
- **The Intent Contract and the clarification policy** (ROADMAP §4.1). `bin/intent new`
  issues a canonical, time-ordered `intent_id`, which is never model text, and the
  contract skeleton with provenance. `intent check` validates every field. It requires a
  class for each open question (`assume` / `default` / `spike` must record their
  resolution) and stops BOTH modes on an unanswered `ask` (exit 3). `intent summary`
  surfaces defaults and assumptions for approval. gate-intake runs the check. Autonomous
  mode is explicit (`events authority --mode autonomous`) and skips approval unless an
  escalation class is hit.
- **Host capability matrix and the context-boundary rule** (ROADMAP §4.4, §4.9).
  `plugin/hosts/capabilities.json` + `bin/capabilities` state what each host advertises
  (`unknown` counts as not advertised). At a sprint boundary the harness rotates (the host's
  own `/clear` or `/new`, named in the sprint-close message) unless
  `AGENTIC_CONTEXT_BOUNDARY=compact` and the host advertises compaction; keeping a session
  needs a recorded reason. SessionStart records `context.rotated` / `context.compacted`,
  and stats.md counts them.
- **Usage accuracy is explicit** (ROADMAP §4.9, conformance 12). Each attempt's usage
  carries `accuracy: exact` and names any class the host never reports (Codex has no cache
  write) instead of a silent zero; stats.md shows it in the Metrics table.
- **The site** (ROADMAP §4.11): `docs/index.html`, one self-contained page for GitHub Pages (from
  `/docs`): an original lamp mark, the RED explainer ("Give the agent something to make false."),
  the gates table and the audit tree; `scripts/test/site.test.py` checks it is self-contained and
  that every time/cost number on it is one ROADMAP §0 records.
- **README reordered product-first** (ROADMAP §4.11): intent, demo (the measured §0 runs), test-driven
  agents, how the loop works, why failing first matters, gates, install, hosts, evidence, audit,
  architecture, limitations. ROADMAP §0 milestone statuses now match the code (M1–M7 done, M8 in progress).
- **`aladdin` entry point** (ROADMAP §4.11). `aladdin "<intent>"` records the Intent Contract
  (plus the raw words) and says how to start the run; `aladdin status|resume|report` read the
  harness files (sweep, the resume rule, NEXT.md, stats.md); `aladdin target|context|refs|…`
  are the semantic queries; every aloop tool answers under the new name. A `/aladdin` skill
  defers to `/aloop`; installs link `~/.local/bin/aladdin` and copy the skill. The stray
  `bin/aloop-init.orig` left by the rename merge is gone.
- **Context-window share** (ROADMAP §4.10). stats.md divides the context peak by the new
  `AGENTIC_CONTEXT_WINDOW` setting (`context.window` in `.aladdin/config.yaml`, default 200000):
  hosts do not report the window, so the human states it instead of the harness guessing.
- **Host swap** (ROADMAP §4.9). `aloop host swap --to codex|opencode|claude` hands a sprint to
  another host from portable state only: the sprint dir (handoff.json / plan-ready.md),
  `.aladdin/config.yaml` and `.agentic/logs`. A missing piece or a live worker worktree blocks;
  the target's capability gaps are named; SessionStart on the new host resumes the sprint under
  the same resume rule and records the rotation. Test: `scripts/test/host-swap.test.py`.
- **The semantic plan as the execution source** (ROADMAP §4.6). With `tasks` in a story's
  `targets.json`, `targets render` writes tasks.md, validate.md and plan.md as deterministic
  views over it, and `targets check` (gate-stage2-complete) refuses a hand-edited view, so the
  md files cannot fork from the plan. Test: `scripts/test/plan-render.test.py`.
- **Diff scope derived from change targets** (ROADMAP §4.6). When the supervisor gives no
  `SCOPE_GLOBS` and the story has `targets.json`, gate-green-verify enforces the task's
  target paths (`targets scope`) instead of skipping the scope check.
- **LSP adapter seam** (ROADMAP §4.6). `targets refs|callers|callees` ask the language
  server named by `AGENTIC_LSP_COMMAND` (`_lsp.py`: references and the call hierarchy only).
  No server, or a server without the capability, is reported with exit 4; planned targets
  answer "none yet" without touching any server.
- **The orchestrator's inspect step** (ROADMAP §4.2). `bin/sweep` prints one action per
  planned task (DONE, ROLLOVER, WAIT, REPLAN, ACCEPT, RETRY, ESCALATE, SPAWN), decided from
  the event stream, attempt states and rollover.md. `sweep wait` is a token-free sleep
  that wakes on the next event or state change.
- **Time budget `auto` mode** (ROADMAP §4.2). With `AGENTIC_TIME_MODE=auto`, `bin/timebox
  propose` records one stable task duration per project (with min/max) and `budget` uses
  it (soft = 2/3). `timebox revise` changes it only within range and only with evidence
  that exists; each change is a `decision.recorded`. Task overrides still win.
- **Cross-project impact provider seam** (ROADMAP §4.8). `bin/impact query` asks an optional
  provider (`AGENTIC_IMPACT_PROVIDER`, any command speaking `aladdin.impact/1`) for downstream
  consumers, rationale, migration order or standards. Results without a source ref are
  dropped; answers are saved under `docs/agents/impact/` and recorded as planning
  provenance. An unavailable provider is reported and planning continues.
- **More run metrics** (ROADMAP §4.10). The Metrics table adds commits produced and test
  files added (from `commit.created`), time soft limits reached, and semantic context
  served (`targets target|context` emit `semantic_target.resolved`).
- **Commit → intent trace** (ROADMAP §4.7, milestone 7). gate-stage2-complete emits
  `plan.created` / `plan.revised`, caused by the intent; `events authority` emits
  `plan.approved` for the latest plan; `task-worktree remove` emits `commit.created` per
  merged commit. `events trace SHA` walks commit → task → gates → plan → intent → approver
  from the event stream alone. `events commit-msg TASK` builds the commit message from the
  task title, recorded decisions and ids; `events graph` exports the stream as a
  rebuildable graph (JSON or DOT).
- **Semantic change targets, first slice** (ROADMAP §4.6). The planner may write
  `<story>/targets.json` (`change_ref / operation / path / symbol | planned_symbol / reason /
  evidence_refs / constraints`). `bin/targets check` proves each target against tasks.md and
  the real tree, and gate-stage2-complete runs it. Workers start from `targets target` and
  `targets context --budget N`, including for files that do not exist yet; planned files
  form a shadow workspace and no stub is created. `refs/callers/callees` report the missing
  LSP backend (exit 4) instead of guessing.
- **Canonical ids and referential integrity** (ROADMAP §4.5). `bin/ids freeze` checks the
  structured references between planning artifacts, never prose, and issues each story and
  task alias a frozen UUIDv7 in `sprintN/ids.json`. A split task's original is retired and
  its number can never be reused. gate-stage2-complete runs it, and events for a frozen
  task carry `story_uid` and `task_uid`.
- **Planner lesson candidates** (ROADMAP §4.3). `bin/lessons add` records a candidate with
  `symptom / cause / change / applies_to / evidence_refs` and emits `memory.candidate`.
  It refuses empty fields, missing evidence and any change that would weaken a gate.
  `lessons recurring` hands the archivist the groups seen in two or more tasks, as
  memory.md rows. gate-memory blocks a row that promotes a one-off without a human `keep`.
  There is no second memory system.
- **Canonical sprint handoff and the resume rule** (ROADMAP §4.4). sprint-close writes
  `sprintN/handoff.json` (`aladdin.handoff/1`) from accepted state: completed tasks with
  their gate verdict and merge event, unverified, open and carried tasks, the nudge and
  evidence refs. NEXT.md renders it. `stats resume-check` names every task that
  plan-ready.md shows as done but that has no passing gate verdict, and SessionStart
  appends that live check to the loaded handoff.
- **Sprint metrics** (ROADMAP §4.10). stats.md gains a Metrics table: p50/p90/p95 attempt
  duration and tokens, hard breaches by role and class, hard-breach waste, tokens per
  accepted task, first-pass rate by gate, re-plan rate, cache-hit and churn ratios,
  context peak, and admission closures. All of it is derived from harness files, with no
  model calls.
- **Second live e2e intent**: `make e2e-live YES=1 INTENT=wordfreq` runs two dependent stories
  (word counting, then top-N ranking).
- **`gate-final` checks every planned test is on main**: each `path::fn` bullet in a story's
  `plan.md` must exist at its path. `plan-ready.md` lists only what RED wrote, so a test a
  re-plan dropped used to vanish unnoticed (e2e run 6).
- **`aloop init` seeds `docs/agents/memory.md`** as a schema-valid empty table, and
  `gate-memory` prints a valid skeleton when it blocks. e2e run 7's archivist guessed
  `type: agent-memory` and the supervisor's stop was blocked 15 times.
- **`gate-dispatch`** (PreToolUse on Agent/Task): the supervisor's dispatch of an execution
  worker is refused until its prompt opens with `TASK_ID: <id>` and the contract exists.
  e2e run 6 dispatched the structural reviewer before writing its contract, and its gate
  blocked 25 times on a `STORY_DIR` the worker could not supply. `scripts/test/dispatch.test.py`.

- **End-to-end live run (north star).** `make e2e-live YES=1` turns a one-line intent
  (a semver parser) into planned, tested, merged code in a real Claude Code session with
  the plugin, then checks the artifacts, gate verdicts, merge, tests and cost. First run:
  done end to end in 19 min for $1.15 (sonnet supervisor, haiku workers), 22 tests on main;
  it found the gate-matcher, selfcheck and copy-merge bugs fixed below.
- **Conformance fixtures (ROADMAP §6, M1 slice 1).** `make conformance` runs the real RED
  and GREEN gates on a fixture crate in linked worktrees: 16 checks over §6.3–6.9 (RED that
  passes or edits `src/` is rejected, suppressions and out-of-scope diffs are blocked,
  shared-tree workers are blocked, an accepted GREEN merges, a hard breach is released as
  "not a pass"). Items not covered yet are printed with the reason. Runs in CI's rust job.
  §6.2 adds 4 schema checks through the real md-db; task.env tampering adds 6 more (26 in all).

- **Live smoke test (M0).** `make smoke-live YES=1` runs one short real Claude Code
  session with the plugin and checks the handoff injection, the supervisor-scope block,
  transcripts and the token ledger (~$0.004 on haiku). Not run in CI (needs tokens).

- **Gates fail closed (M0.6).** A gate that crashes (exit other than 0 or 2) now blocks
  with "the gate itself failed … failing closed" instead of being a non-blocking hook error
  that lets the action through. Covers every sub-agent gate, and `gate-supervisor-scope`
  once the repo has a sprint lock. `scripts/test/fail-closed.test.py`.

### Security
- **No role gate ran on Claude Code plugin installs.** Claude Code names a plugin's
  sub-agents `aloop:<agent>`, and a plain-name hook matcher is an exact list, so the
  `red-worker`, `green-worker`, … SubagentStop/SubagentStart matchers never matched: every
  "gate" verdict came from the workers' own optional self-checks. Found by the first live
  end-to-end run (all 7 verdicts were self-checks) and confirmed with a probe plugin.
  Matchers now list both `<role>` and `aloop:<role>`; `scripts/test/hook-matchers.test.py`
  failed before.
- **A worker could pass its own gate by editing `task.env`.** The gate library *sourced*
  `.agentic/task.env`, which sits in the worker's worktree: appending `exit 0` passed a
  failing GREEN, and `GATE_RUN_MATRIX=0` or `SKIP_HOOKS=1` switched checks off. The file
  is now parsed as data and only the contract keys are read (`selfcheck` too). Four new
  conformance cases cover it; they failed before the fix. Remaining exposure (a worker
  rewriting its contract keys) is ROADMAP M0.7.
- **A worker could relabel its own role.** `AGENT_ROLE` came from `task.env`, so a RED
  worker claiming `planner` skipped the worktree-isolation check. Gates now take the role
  from the host's hook payload (`agent_type`) and block if `task.env` contradicts it.
  2 conformance cases (26 in all) failed before.
- **The task contract is the supervisor's (M0.7).** The playbook told the supervisor to
  write `task.env` into the worker's worktree before dispatch, but on Claude Code
  `isolation: "worktree"` creates that worktree (`.claude/worktrees/agent-<id>`) at
  dispatch (measured with a live probe), so the contract could only be missing or
  worker-written. The supervisor now writes `.agentic/state/tasks/<TASK_ID>.env` in the main
  tree and puts `TASK_ID: <id>` on the dispatch prompt's first line; gates and the time box
  find the contract from that line in the host's transcript. A worktree copy that disagrees
  with the contract blocks the gate, and `gate-supervisor-scope` stops sub-agents writing
  `.agentic/state/` or `.agentic/task.env`. 4 conformance cases (30 in all) and 4 unit
  checks failed before.
- **Workers could rewrite the contract through Bash.** `gate-supervisor-scope` now also
  sees a sub-agent's Bash calls and blocks a command that names `.agentic/state/` or
  `.agentic/task.env` together with a write (redirect, `tee`, `sed -i`, `cp`, `mv`, …);
  reading it stays allowed. 2 checks failed before.

### Fixed
- **Reviewers and the final gate get the task-contract copy in their host worktree** (`budget hook`).
  Reason: only the three workers did, so every structural reviewer's first `selfcheck` on Claude
  Code blocked "STORY_DIR unset" (runs 15–17: 2, 1 and 3 blocks) until it guessed the contract.
  The observed role's state now names its task and story dir too.
- The planner persona states `targets check`'s rules (`{"targets": [...]}`, `symbol` only for code
  that exists, `planned_symbol` with `create`/`extend` for new code), so its first `targets.json`
  passes (live runs 12–14: 2–3 blocks each).
- The planner persona lists the exact frontmatter and `##` sections `planning-artifacts.kdl`
  requires, so its first write passes (every live run so far wrote each artifact twice: 8–12
  write blocks per run).
- `ctx-symbols` (and the gate's grep fallback) no longer scan a host's worktree checkouts
  inside the main tree (`.claude/worktrees/agent-<id>/`), nor `.agentic/` or `.transcripts/`:
  a stale checkout duplicated every symbol of main and the structural review halted on a
  false HIGH finding 20 times (live e2e run 12). The exclusion applies below the walk root, so a
  reviewer whose own worktree is such a checkout is still scanned. 3 conformance checks (§6.7),
  2 unit tests.
- The stuck release also covers the structural reviewer and the final gate, whose blocks can name
  a defect only the supervisor can act on (run 12: 10 identical blocks). 1 conformance check.
- `gate-validate-artifact`'s block now carries md-db's diagnostics (the missing section or field
  and its hint): a PostToolUse block hands the model only stderr, and the bare "failed the
  schema" made the planner guess (live e2e run 11: every planning artifact was written twice,
  12 of 25 gate verdicts).
- `gate-dispatch` refuses a task contract with no `STORY_DIR`, or one naming a dir that does
  not exist, and tells a whole-wave structural review to use the sprint dir
  `docs/agents/sprintN/` (run 11: the reviewer's contract had none, 2 blocks the worker could
  not fix). 5 new dispatch checks.
- OpenCode: a stuck release (exit 0 with `STUCK … NOT verified`) is reported to the supervisor
  as "released UNVERIFIED, do not merge", never as a silent pass; 2 new checks.
- `make test-hosts` masked a failing OpenCode test as "node not found".
- The host tests (Codex hooks, OpenCode plugin, rename-compat, budget, fail-closed, scope,
  dispatch) each leaked a temp dir, and the Codex and OpenCode ones started a real background
  cargo build over their fake tools (~500MB per run; 57 leaked dirs filled the disk and killed
  e2e run 11 with ENOSPC). They now remove their temp dir on exit and set
  `AGENTIC_NO_AUTOINSTALL=1`; `e2e-live` drops its cargo target dirs after the run.
- The comms gate's "no output.md" block now says HOW to append the report: a shell heredoc
  from the worktree, because Claude Code's Write/Edit refuse a path outside it and
  `docs/agents/` lives only in the main tree (e2e run 10: a RED worker stopped 29 times on
  it). The worker personas say the same.
- A worktree `task.env` copy OLDER than the supervisor's contract (a re-dispatch bumped
  `ATTEMPT`) is stale and is ignored, not reported as tampering (e2e run 10: 3 blocks).
- `ensure-tools` rebuilds the bundled md-db / ctx-symbols when their sources change, not
  only on a version bump; e2e run 9 ran a stale ctx-symbols that still had the duplicate bug.
- `gate-stage2-complete` names the expected `sN-NN-<slug>/` story dir (and a misnamed one it
  found); the planner prompt states the naming. e2e run 9: 56 planner retries on `S1-01/`.
- Scope globs are no longer expanded against the worktree: `tests/**` became the files that
  happened to exist, so GREEN was blocked for an in-scope `tests/common/mod.rs` (e2e run 8: 29 blocks).
- `ctx-symbols conflicts` no longer reports the same name in two integration-test files
  (`mod common;`, a local helper) as a HIGH duplicate; each `tests/*.rs` is its own crate.
  e2e run 8's structural review halted 57 times on it. The grep fallback skips `tests/` too.
- `gate-scaffold-verify`'s grep fallback (no ctx-symbols) located a test fn instead of the stub,
  depending on directory order; it now uses the same name-anchored match as `symbol_count`.
- `gate-red-verify` no longer blocks a RED report that lists a test already on the base as
  PASS (an earlier task's test, for context); only a NEW test may not pass. e2e run 7: 22 blocks.
- `make shellcheck` no longer reports a lint error as "shellcheck not installed" and passes.
- `gate-scaffold-verify` skips a `symbol path kind` header row and `Trait for Type` impl
  lines in `.agentic/scaffold-symbols`.
- **Annotated `scaffold-symbols` lines were split into fake symbols** (`(enum)`, `@`, …), each
  "defined 0 times". The first token of a line is the symbol; non-identifiers are dropped.
- **Sub-agents read the plugin's own source** (19–30 commands per e2e run) to work out
  formats `selfcheck` already reports. The agent prompts now say not to; run 6 had 2, and
  cost its lowest yet: $0.65 in 11 min.
- **A Claude Code worker could get another task's budget.** With no `task.env` in its own
  worktree, the time box guessed "the only green-worker worktree" and applied that task's
  limits. It now takes the worker's own worktree from its cwd first.
- **A worker's `selfcheck <role>` crashed on good work** (`AGENT_ROLE: unbound variable`)
  when the role came only from the argument; selfcheck now exports it. Found by the e2e run.
- **The supervisor merged by copying files out of worktrees.** Workers never committed, so
  their branches were empty and the supervisor `cp`'d files into main, past the gate's
  diff. RED/SCAFFOLD/GREEN gates now block uncommitted work, the worker prompts say to
  commit, and the playbook says to `git merge --no-ff` the worktree branch. Found by the
  e2e run.
- **Gates looped on the supervisor's own contract slips.** A comma-separated `SCOPE_GLOBS`
  (34 blocks in e2e run 2) or a mistyped `AGENT_ROLE` in the main-tree contract blocked a
  worker that cannot edit the contract, so it retried until it gave up. Lists now accept
  commas, and the host's role wins over the contract's with a WARN (a contradicting
  worktree copy still blocks).
- **A worker's `selfcheck` could not find its task on Claude Code** (`STORY_DIR unset`, once
  per role in e2e run 2): the worktree is made at dispatch and has no `task.env`. The time
  box's first tool-call hook now copies the supervisor's contract into the worktree (the
  dispatch prompt's `TASK_ID` picks it); the gates still compare the copy to the contract.
- **GREEN looped on RED's formatting** (19 blocks in e2e run 3): RED's test file failed
  `cargo fmt --check`, and GREEN may not touch tests. RED and SCAFFOLD gates now run the
  matrix's format check, so the file is fixed by the role that wrote it.
- **False "isolation dropped" blocks** (27 in e2e run 5): a worker that `cd`s to the main
  tree to read its story left the hook's cwd there. Gates now check the worktree Claude
  Code made for that agent (`.claude/worktrees/agent-<agent_id>`) first. The Bash contract
  guard is per simple command now (run 5 blocked a read-only probe), and RED's
  out-of-scope message says how to undo the change.
- **The supervisor could write source mid-sprint on Linux.** `gate-supervisor-scope`'s
  "recently refreshed lock" arm called `stat -f %m` first; on Linux that prints a
  filesystem report instead of failing, the arithmetic crashed under `set -u`, and a
  crashed hook does not block. GNU `stat -c %Y` now goes first and the value is checked.
  Found by the live smoke test; `scripts/test/supervisor-scope.test.py` covers it.
- **Valid planner artifacts were blocked by the schema gate.** `gate-validate-artifact`,
  `gate-intake` and `gate-memory` ran md-db on the written file's whole directory, and
  `gate-stage2-complete` on the whole sprint tree. Those directories also hold the
  `init.md`/`output.md` comms (and `stats.md`), which the schema does not know, so every
  valid `tasks.md`/`validate.md`/`stories.md` write in a story that had comms was blocked.
  They now validate only the written file (stage-2: only the planning artifacts). Found by
  the new §6.2 fixture.

## [0.11.0] - 2026-10-17

### Changed
- **Renamed to aloop (Aladdin's Loop).** The plugin is `aloop@aloop-marketplace`, the
  skill is `/aloop:aloop` (entry point `/aloop:init`), the CLI is `aloop <tool>` and
  `aloop init`, and the OpenCode plugin file is `aloop.js`. Upgrade: uninstall
  `agentic-agile@agentic-agile-marketplace`, then install `aloop@aloop-marketplace`
  (README → *Upgrading from agentic-agile*).

### Compatibility
- `agentic`, `agentic init`, `agentic-init` and `agentic bind` still work as aliases.
- `aloop install opencode|codex` links both `~/.local/bin/aloop` and `~/.local/bin/agentic`,
  and removes the pre-rename generated files (OpenCode would otherwise load both plugins).
- Project data is untouched: `.agentic/`, `docs/agents/`, `agentic/<task>` branches and the
  `AGENTIC_*` settings keys keep their names (a migrated layout is planned for M1).

## [0.10.1] - 2026-09-23

### Fixed
- **Time-box defaults were far too tight.** 40k/60k tokens killed real RED/GREEN
  attempts (reading the style guide + running fmt/vet/lint/build/test uses 60–190k
  even when the attempt succeeds) before they wrote a line. Defaults are now
  **150k / 250k tokens, 20 / 30 min**.
- **The per-task budget override was never found** when a worker addressed its worktree
  with `git -C <wt>` or absolute paths instead of `cd`: the hook located the worktree
  from the tool call's cwd (the main repo), so it never read the worktree's
  `.agentic/task.env` and applied the default for the whole attempt. The hook now finds
  the worktree from a recorded binding, the paths a tool call names (`-C`, `cd`,
  `--work-tree`, absolute paths, file paths, patch headers), the cwd, or — for a first
  call that only reads main-tree files — the one unclaimed worktree whose `task.env`
  names this role. When the worktree becomes known later, the budget is re-resolved
  without resetting the attempt's clock, and a hard verdict reached under the wrong
  budget is withdrawn.

### Added
- `budget status` shows each attempt's budget source (tasks.md line, task.env,
  defaults.md, built-in) and how its worktree was found; `budget resolve --worktree WT`
  prints the source too; soft/hard messages name the budget's source.
- Regression test `scripts/test/budget-worktree.test.py` (in `make test-hosts` / CI).

## [0.10.0] - 2026-09-23

### Added
- **Tools install themselves and are always on PATH.** New `SessionStart` hook
  `bin/ensure-tools` builds `md-db` + `ctx-symbols` from the bundled source into the
  plugin data dir (background, once per plugin version; `--sync` to force) and tells the
  model where every tool is. `bin/md-db` / `bin/ctx-symbols` are PATH shims (the
  platform puts the plugin's `bin/` on PATH for every session and sub-agent) that exec
  the real binary. Agents now call `selfcheck`, `md-db`, `budget`, … by bare name, and
  the prompts tell them never to search. `gate-tooling` tries to install before blocking.
- **Per-attempt time box (tokens + wall clock).** New `bin/budget`: soft limits (default
  40k tokens / 10 min) warn the worker inside its tool results; hard limits (60k / 15
  min) deny further tool calls except the output.md report, release the worker's
  SubagentStop gate unverified, and surface a KILL to the supervisor via `budget watch`.
  Configurable per project (`docs/agents/defaults.md`, via init) and per task
  (`budget:` line in tasks.md).
- **Orchestrator loop: dispatch → sleep → sweep.** The supervisor dispatches background
  workers, sleeps on `budget watch`, then `TaskStop`s workers past their hard limit.
- **Mid-sprint re-plan route.** A task killed at its hard limit is not retried: the
  sprint pauses, the planner is dispatched with `mode: replan`
  (`pipeline/planning/02-planner/replan.template.md`) to split it (`split_from:`),
  leaving done tasks untouched, and the sprint resumes. Capped per task lineage
  (`AGENTIC_MAX_REPLANS`, default 2; `budget replans`). New execution.log phases
  `budget` and `replan`.
- **Self-contained sprints.** The planner prompt requires every sprint to be completable
  on its own (context is cleared between sprints); `gate-stage2-complete` blocks
  references to a later sprint's stories and work deferred into a later sprint. The
  harness asks for `/clear` at each sprint boundary.

- **Init confirms the project setup with the human.** `/agentic-agile:init` runs
  `agentic-init --show` (limits, models, the `.gitignore` edit, whether `docs/agents/` is
  tracked — default no — and the commit author — default the human's git identity, no
  Claude trailers), asks, then `agentic-init --apply` writes `docs/agents/defaults.md`,
  the managed `.gitignore` lines and the repo-local git author. The hooks read limits
  from that file; the SessionStart hook re-applies the `.gitignore` lines every session.
- **`gate-commit-author`** (PreToolUse · Bash): denies commits with another author,
  identity overrides, or Claude co-author/attribution trailers (unless opted in).
- **One fixed layout** (`bin/_paths.sh` / `_paths.py`): run data lives only in
  `<project>/.agentic/{transcripts,budget,ledger,logs,state}`; no model-chosen or
  per-worktree path, no task.env override. Capture hooks write nothing in a repo that
  isn't an agentic-agile project.
- **Token ledger + sprint stats + handoff, by the harness** (`bin/stats`): Stop and
  SubagentStop rebuild `.agentic/ledger/<session>.jsonl` from the transcripts (main +
  sub-agents). When FINAL-GATE passes, `gate-final` runs `stats sprint-close`:
  `sprintN/stats.md` (tasks, attempts, gate passes/blocks, budget stops, re-plans,
  tokens per sprint/session/project, by role and model, human messages) and
  `docs/agents/NEXT.md` (orchestrator handoff). The next Stop shows the human the totals
  and asks for `/clear`; the SessionStart hook loads `NEXT.md` into the fresh context.
  `stats show` prints totals any time. Every gate verdict is logged to
  `.agentic/logs/gates.jsonl`.

- **Codex and OpenCode support — full feature parity.** `agentic install codex|opencode
  [--project DIR|--global] [--uninstall]` renders the 9 role agents (Codex TOML /
  OpenCode markdown), skills and the init command from this plugin's own sources.
  - **Codex** loads this repo's `.claude-plugin` manifests and `hooks/hooks.json`
    natively (same events, `CLAUDE_PLUGIN_ROOT`); hooks were made Codex-aware:
    `apply_patch` edits (supervisor scope, report-only writes at the hard limit),
    rollout token usage (`.jsonl`/`.zst`, cumulative totals), sub-agent rollouts found
    by thread id.
  - **OpenCode** gets a generated plugin (`hosts/opencode/agentic-agile.js`) that maps
    its hooks onto the same scripts: deny by throwing, context appended to tool output,
    `session.abort` for the hard stop, the role gate on the `task` result (a block
    re-prompts the sub-agent up to 3 rounds), usage written Claude-shaped for the ledger,
    the handoff in the system prompt, `bin/` on PATH via `shell.env`.
  - **Worker isolation without built-in worktrees:** `agentic task-worktree add
    <TASK_ID>` + the worker's first command `agentic bind <path>`; `host-adapter` then
    confines it (Codex: commands/patches outside the worktree are denied; OpenCode:
    rewritten into it) and the SubagentStop gate runs inside the bound worktree.
  - `agentic` — one dispatcher for every tool (`agentic selfcheck`, `agentic init …`),
    linked into `~/.local/bin` where the host has no plugin PATH.
  - `_usage.py` — one token reader for all three hosts (budget + ledger).
  - CI job `hosts`: Codex hook-runner emulation (14 checks) + OpenCode plugin against a
    mock client (18 checks) — `make test-hosts`.

### Changed
- **The hard-limit kill is deterministic:** after one chance to write its report and 3
  refused calls, the time-box hook stops the worker itself (PostToolUse
  `continue: false`); `budget watch` reports `STOPPED`, with `TaskStop` only a backstop.
- `gate-final` also checks `plan-ready.md` in the sprint's main-tree docs (a worker
  worktree has `docs/agents/` sparse-checked out).
- The supervisor may not hand-edit `defaults.md`, `NEXT.md` or `stats.md`.
- **Models:** planning agents (intake, standards, planner, archivist) default to
  `claude-opus-5-5`; execution agents and the orchestrator skill default to `sonnet`.
  Per-project override via `AGENTIC_MODEL_PLANNING` / `AGENTIC_MODEL_WORKER` in defaults.md.
- Gates detect backends with `ensure-tools --resolve` (the real binary), not
  `command -v` (which would now find the shim).

## [0.9.0] - 2026-07-03

### Added
- **`bin/worktree-hygiene`** — new `SubagentStart` hook (exec roles) that sparse-checks
  `docs/agents/` out of a worker's worktree. Workers already reach their story's docs via
  the absolute `STORY_DIR` path back into the main tree, so the tracked `docs/agents/**`
  checkout `git worktree add` puts in every worker worktree was pure, increasingly-stale
  redundancy. Runs regardless of whether the harness's built-in `isolation: "worktree"` or
  the optional `bin/worktree-create` made the worktree (the built-in path never calls
  `worktree-create`, so a fix scoped to that script alone wouldn't have fired for it).
- Same hook (and `bin/worktree-create`, for parity) bootstraps the **main tree's
  `.gitignore`** with `.agentic/`/`.transcripts/` the first time a worker runs against it
  — idempotent, mkdir-lock-guarded against concurrent first dispatches, and skipped
  entirely once the entries already exist.

### Fixed
- Sparse-checkout now **merges** its `!/docs/agents/` exclusion into any pre-existing
  sparse-checkout pattern file instead of overwriting it, in case a target repo already
  used sparse-checkout for its own reasons.

## [0.8.3] - 2026-06-13

### Fixed
- **Invalid plugin manifest: removed the `WorktreeCreate`/`WorktreeRemove` hooks.** They
  were added in v0.6.0 based on bad research — newer Claude Code rejects them with
  *"Unknown hook event(s)"* (they are not valid plugin-manifest events; they only ever
  belonged in user `settings.json`). The plugin now relies on the harness's **built-in
  `isolation: "worktree"`** for git repos (the nesting symptom was in the custom hook, so
  this also removes that failure mode). `bin/worktree-create`/`worktree-remove` are kept
  as an **optional user-`settings.json`** mechanism for a non-git VCS, documented as such.
  `assert_worktree_isolation` still enforces a real linked worktree regardless of source.

### Added
- **`make package`** — bundles the release (`.claude-plugin` + `plugin` + README +
  CHANGELOG + LICENSE) into `package/agentic-agile-vX.Y.Z.tar.gz` (+ SHA-256) and
  publishes it as the **GitHub release** for the current tag (via `gh`, `--latest`, notes
  from the matching CHANGELOG section). `package/` is git-ignored.

## [0.8.2] - 2026-06-13

### Fixed
- **Nested worktrees.** `worktree-create` anchored the new worktree to the dispatch
  `cwd`, so a dispatch from *inside* a worktree created a worktree nested under it
  (`…/worktrees/A/.agentic/worktrees/B/…`) — which compounds and breaks Wave
  consolidation. It now resolves the MAIN working tree (first entry of `git worktree
  list`, regardless of the nested `cwd`) and creates every worktree as a flat sibling
  under `<main>/.agentic/worktrees/`, off the main tree's HEAD. `base_path` from the
  payload is no longer used for placement (it could be nested).

## [0.8.1] - 2026-06-13

### Fixed
- **Supervisor source-block gap in a resumed sprint session.** `gate-supervisor-scope`
  only blocked the supervisor from hand-editing production source if THIS session had
  armed the sprint lock — so a *resumed* session (reads existing plans, then e.g.
  hand-fixes code after a structural-review finding) slipped through before it re-armed.
  The source block now also binds when the lock was **refreshed recently**
  (`AGENTIC_SPRINT_LOCK_TTL`, default 4h), while a lock that is both a different session
  AND stale stays inert (no persistence trap). Tightened the block message to name the
  right move on a structural finding: RE-DISPATCH the implicated GREEN task, don't hand-fix.

## [0.8.0] - 2026-06-13

### Added
- **Hard enforcement: the supervisor can no longer hand-write planning artifacts.** The
  v0.7.1 SKILL text ("dispatch the planner") didn't hold — the supervisor kept writing
  `stories.md`/`plan.md` itself. `gate-supervisor-scope` (PreToolUse) now BLOCKS the
  **main agent** from writing `stories/tasks/validate/plan/intake/standards.md` under
  `docs/agents/**` (the block message tells it to dispatch the `planner`/`intake`/
  `standards` activity). A dispatched sub-agent is exempt — distinguished deterministically
  by the `agent_type` field, which Claude Code includes in a sub-agent's PreToolUse
  payload and omits for the main session (so no fragile sentinel is needed). Path-based,
  so it fires on the very first `stories.md` write, before any sprint lock is armed.

### Changed
- `gate-supervisor-scope` now keys "is this the supervisor?" off the payload `agent_type`
  (present ⇒ sub-agent ⇒ allow) rather than only the worktree `task.env` role, which also
  hardens the existing no-supervisor-source rule. The supervisor still owns
  `plan-ready.md` / `init.md` / `execution.log` / `memory.md`.

## [0.7.1] - 2026-06-13

### Changed
- `SKILL.md`: made it explicit that the supervisor **dispatches the `planner` agent** to
  author Stage-2 (`stories`/`tasks`/`validate`/`plan`/`sprint-plan`) — it does NOT
  hand-write them inline (same anti-pattern as hand-writing code). Added a hard guardrail,
  prefaced the five planning steps with "dispatch the planner, one sprint at a time", and
  scoped execution to ONE sprint per autonomous run (stop at its final gate; the human
  decides the next sprint — no Sprint N → N+1 sweeps, no crossing planning→execution
  without an explicit "go").

## [0.7.0] - 2026-06-13

### Changed
- **init.md/output.md are now a story-bound, append-only comms channel — and it is
  enforced.** Previously: per-attempt directories, the worker agent defs never even
  mentioned `output.md`, and `validate_agent_io` skipped silently when `ATTEMPT_DIR`
  was unset (so agents wrote nothing and gates passed). Now:
  - One `init.md` + `output.md` pair **per story** (`sN-NN-<slug>/`), each opening with a
    single `type: init|output` frontmatter. Every dispatch/attempt across a story's
    RED → SCAFFOLD → GREEN → structural-review (+ retries) **appends** a block headed
    `## <task> · attempt N · <role> · <ts>` — the full inter-agent negotiation history,
    read top-to-bottom. No per-attempt dirs; nothing is rewritten.
  - **Enforced** by `validate_comms` (`_gatelib.sh`), called by the red/scaffold/green/
    structural gates: BLOCKS (exit 2, no more WARN-and-skip) unless `STORY_DIR` is set and
    the latest `output.md` block is present, from the dispatched role, and carries
    `### Summary`/`### Result`/`### Next`. `gate-red-verify` parses only the latest block.
  - Every execution agent def (`red/green/scaffolder/structural-reviewer`) now carries the
    contract: read your `init.md` block, append your `output.md` block, run `selfcheck`.
  - `gate-validate-artifact` validates only the static top frontmatter of init.md/output.md
    (md-db can't enumerate the dynamic blocks); the blocks are grep-checked.
  - `task.env` contract: `ATTEMPT_DIR` → `STORY_DIR` (absolute path to the story dir).

### Fixed
- `changed_paths` (RED/GREEN diff-scope) now excludes `docs/agents/**`, so an agent
  writing its `output.md` comms block is no longer flagged as an out-of-scope source edit.

## [0.6.0] - 2026-06-13

### Added
- **Worktree isolation now works out of the box** (`bin/worktree-create` +
  `bin/worktree-remove`, wired as `WorktreeCreate`/`WorktreeRemove` hooks). The
  execution model requires every worker dispatch to use `isolation: "worktree"`, but
  the harness's built-in worktree feature errored — *"Cannot create agent worktree: not
  in a git repository and no WorktreeCreate hooks are configured"* — because the plugin
  shipped no such hooks. Now it does: they run plain `git worktree add`/`remove`
  (`agentic/<name>` off HEAD), so isolation works on any git repo with no settings.json
  wiring. Idempotent — a task's RED → SCAFFOLD → GREEN reuse one worktree under the same
  isolation name. The created worktree is a real linked worktree, so
  `assert_worktree_isolation` is satisfied. No `jq` dependency.

### Changed
- `SKILL.md`: documented that worktree isolation is hook-backed and that a git repo
  **with an initial commit** (the worktree base ref) is a prerequisite for execution —
  a non-git/uncommitted tree is a prerequisite to FIX, never a reason to fall back to
  the shared tree.
- The CI `shellcheck` target now lints every `bin/` script (was: only `gate-*` +
  `_gatelib.sh` + `log-execution`), so `transcripts`/`selfcheck`/`worktree-*` are covered.

### Fixed
- `gate-supervisor-scope` no longer blocks the supervisor from writing `.gitignore` /
  `.gitattributes` during a sprint — VCS hygiene for the initial commit is never
  application source, so it's allowed without the `SKIP_HOOKS=1` escape. Production
  source is still blocked.

## [0.5.0] - 2026-06-12

### Changed
- **Sprint-entry discipline.** A fresh build/fix/improve request mid-session was being
  treated as "just do the work" instead of opening a new sprint/stories. Broadened the
  skill trigger `description` to fire on terse/visual requests (improve/redesign/polish,
  "the UI is broken", "add facets/filters", a screenshot with a complaint), and added a
  Hard-guardrail: a new build/fix/improve request is NEW SCOPE — re-enter intake →
  planner, never switch into ad-hoc hand-editing.
- **Renamed `lineage` → `transcripts`, and it now records EVERYTHING.** The old
  `bin/lineage` captured only `tool_name` + `file_path` per event — not a transcript.
  Replaced by `bin/transcripts`, which captures:
  - `<task>/events.jsonl` — the FULL hook payload per tool call (tool_input +
    tool_response) plus every user prompt (new `UserPromptSubmit` hook).
  - `<task>/transcript.jsonl` — the complete session snapshot (every user/assistant
    message + thinking + tool result), copied from the session's `transcript_path` on
    each stop (new `Stop` hook + `SubagentStop`).
  - `global.jsonl` — a thin cross-task causal stream for the retrospective to scan.
  Retention keeps everything (no auto-compaction); `transcripts prune`
  (`AGENTIC_TRANSCRIPTS_KEEP`) is a manual, opt-in cap.
  Renamed throughout: the `bin/lineage`→`bin/transcripts` script, the
  `AGENTIC_LINEAGE_DIR`→`AGENTIC_TRANSCRIPTS_DIR` task.env var, the `.lineage/`→
  `.transcripts/` worktree slice, the store dir, hook wiring, schemas-adjacent docs,
  SKILL.md Part C, README/STRUCTURE/ARCHITECTURE/DESIGN, and the archivist
  agent/eval. No back-compat shim.

## [0.4.0] - 2026-06-12

### Fixed
- **`make install` failed on rustc < 1.95.** The committed `md-db` `Cargo.lock`
  pinned `kdl@6.7.1`, whose MSRV jumped to 1.95 at the 6.6.0 release, so the build
  died (`kdl@6.7.1 requires rustc 1.95`) on toolchains as recent as 1.94.1. Pinned
  `kdl` back to `6.5.0` (MSRV 1.82, still within the `kdl = "6"` range). Verified by a
  clean rebuild under rustc 1.94.1. Corrected the stale `install.sh` header comment
  (it claimed edition 2024 / rustc ≥ 1.85).

### Added
- **`gate-supervisor-scope`** (`PreToolUse · Write|Edit|MultiEdit`) — blocks the
  supervisor from writing production source while a sprint is live in the current
  session, forcing all code through dispatched workers. Uses a session-scoped,
  self-arming lock (armed on the first `docs/agents/**` write) so a stale lock from an
  abandoned sprint never blocks unrelated future sessions. Honors `SKIP_HOOKS=1`.
- **`gate-tooling`** (`SubagentStart` on execution roles + a manual supervisor
  preflight) — BLOCKS the first worker dispatch unless `md-db` and `ctx-symbols` are
  on PATH. Execution no longer starts silently grep-degraded; planning may still run
  degraded. `selfcheck tooling` runs it. Honors `SKIP_HOOKS=1`.

- **Worktree-isolation enforcement** in the writing-worker gates. `_gatelib.sh` gains
  `assert_worktree_isolation`, called by `gate-red/scaffold/green-verify`: a worker
  that ran in the shared/main tree (detected via `.git` being a directory rather than
  a worktree's `gitdir:` file) is BLOCKED. Stops the supervisor from silently dropping
  isolation as an "environmental adaptation". Honors `SKIP_HOOKS=1`.

### Changed
- `SKILL.md`: added the "supervisor never writes production source" guardrail and an
  ambiguous-resume rule ("go on"/"continue" = re-dispatch the last activity, never
  "build it directly"); documented the execution tooling preflight. Added the
  **schedule-vs-invariant** rule (adapt order/parallelism freely; never relax
  worktree isolation, gates, TDD ordering, or no-suppression — those escalate to
  planning) and the sanctioned disk-pressure path (serialize worktrees, don't share).

## [0.3.1] - 2026-06-08

### Changed
- **Tool allowlists on the non-building agents** (subagents-doc audit). The five agents
  that read/verify/produce-artifacts only — `intake`, `standards`, `structural-reviewer`,
  `final-gate`, `archivist` — now declare `tools: Read, Grep, Glob, Bash, Write`, omitting
  `Edit`/`MultiEdit` so they can't patch source/tests in place. This is defense-in-depth:
  `Bash`/`Write` can still touch files, so the deterministic gates remain the real
  enforcement (noted inline). The 3 builders (`red`/`scaffold`/`green-worker`) and the
  `planner` intentionally keep full tools — they must edit code or revise `.md` artifacts;
  `planner.md` documents why. Confirmed all agent `name`s still match the `hooks.json`
  `SubagentStop` matchers, and no agent uses the plugin-ignored `hooks`/`mcpServers`/
  `permissionMode` fields.
- `archivist` now drafts memory candidates to its `output.md` only and never writes
  `docs/agents/memory.md` directly — the supervisor + human curate it.

## [0.3.0] - 2026-06-08

### Added
- **`init` entry-point skill** (`plugin/skills/init/`): a thin, explicit-only alias
  (`disable-model-invocation: true`) invoked as `/agentic-agile:init`. It points at the
  canonical `agentic-agile` playbook rather than duplicating it, so the two never drift.
  The main `agentic-agile` skill still auto-triggers on natural-language build/TDD asks.

## [0.2.1] - 2026-06-08

### Fixed
- **Plugin failed to load: duplicate hooks file.** `plugin.json` declared
  `"hooks": "./hooks/hooks.json"`, but Claude Code auto-loads the standard
  `hooks/hooks.json` by convention — the manifest declaration loaded it a second time
  and the plugin refused to load. Removed the redundant `manifest.hooks` entry. Caught
  by a live `claude plugin install` smoke test; static `claude plugin validate` passes
  either way.

### Added
- **Eval suites** (agentskills.io style): expanded the skill suite to 7 cases
  (`plugin/skills/agentic-agile/evals/`) and added per-agent suites for all 9 agents
  (`plugin/evals/agents/*.json`) plus a shared harness (`scripts/eval/`) and
  `make eval-validate` / `make eval`.
- **Vendored `md-db`** (`plugin/tools/md-db/`, AGPL-3.0): `make install` now builds
  both gate backends from source; md-db is no longer an external prerequisite.

### Changed
- `make test` runs both Rust crates; `make ci` now includes `eval-validate`.
- Marketplace gained a `description`; plugin manifest gained `homepage`/`repository`.

## [0.2.0]

### Added
- **Per-task lineage** (`bin/lineage`, file-based, no FUSE): a global append-only
  `lineage.jsonl` + per-task transcripts. Each sub-agent gets a READ-ONLY task slice
  staged into its worktree (`.lineage/`); the supervisor reads the global store. Wired
  via `SubagentStart` (stage-in), `PostToolUse *` (record), `SubagentStop *` (stage-out);
  lineage hooks never block.
- **Planning retrospective + memory** (`pipeline/planning/retrospective/`, the
  `archivist` agent, `schemas/memory.kdl`): every planning session distills recurring
  failures + reliably-good patterns (plus human insight) into terse, role-scoped
  entries in `docs/agents/memory.md`, injected into each `init.md` `# Memory` section.
- **Manifests**: `plugin/.claude-plugin/plugin.json` and root `.claude-plugin/marketplace.json`.
- **Per-worktree task contract** `.agentic/task.env` (supervisor-written), read by the gates.
- **Fix (found by end-to-end dry run): executable bits** — all `bin/gate-*` and
  `log-execution` are now shipped `+x`; previously several were `0644`, so the hooks
  would have failed to exec them at runtime (exit 126).
- **Fix: diff-scope excludes `.agentic/`** — the plugin's own per-task control files
  (`task.env`, `scaffold-symbols`, lineage) no longer count against a GREEN task's
  scope check (joining `target/`, `Cargo.lock`, `.git/` in the filter).
- **Self-check at EVERY step**: added `gate-intake` (five-part intent) and `gate-memory`
  (valid + never relaxes an invariant) so intake and the archivist self-check too;
  `gate-stage2-complete` auto-discovers the sprint dir; SubagentStop now backstops every
  dispatched role (intake/standards/planner/archivist + the 5 execution gates). Nothing
  advances past a failing self-check.
- **Self-check loop** (`bin/selfcheck`): workers run their own gate (the same script the
  hook enforces) + `md-db validate` BEFORE reporting done — layered determinism, fewer
  re-spawns. SKILL.md gains a "Validate before you report" + "Available scripts" section.
- **Skill-quality artifacts** (agentskills.io standards): `skills/agentic-agile/evals/` (evals.json + eval_queries.json), `bin/README.md` (gate usage + exit-code catalog), `lineage --help`, a Prerequisites section and a triggering-optimized description in SKILL.md.

### Fixed
- `final-gate` fires on `SubagentStop` (matcher `final-gate`), not `Stop` — it is a
  dispatched sub-agent.
- `gate-scaffold-verify` resolves production symbols from `.agentic/scaffold-symbols`
  (scaffolder-written) instead of mis-reading test paths from `plan-ready.md`, and flags
  only marked shim files (`// agentic:shim`) instead of any `mod common` (which collided
  with the standard Rust `tests/common` convention).

### Changed
- `agent-io.kdl` `agent_role` enum gains `archivist`.

## [0.1.0] - 2026-06-08

Initial release.

### Added
- **Plugin manifest + marketplace** — `plugin/.claude-plugin/plugin.json` and a
  root `.claude-plugin/marketplace.json` (install via
  `/plugin install agentic-agile@agentic-agile-marketplace`).
- **Supervisor playbook** — canonical `skills/agentic-agile/SKILL.md`: two-stage
  planning (intake → standards → planner) + two-phase TDD execution
  (RED → SCAFFOLD → GREEN → STRUCTURAL-REVIEW → FINAL-GATE), per-task attempt dirs,
  the revision/feedback loop, cause-specific escalation, and the data-plane writers.
- **8 dispatchable agent personas** (`agents/`) assembled from `pipeline/`.
- **Deterministic gates** (`bin/`) wired in `hooks/hooks.json` by `agent_type`:
  `gate-red-verify`, `gate-scaffold-verify`, `gate-green-verify`,
  `gate-structural-integrity`, `gate-final`, `gate-stage2-complete`,
  `gate-validate-artifact`, `gate-standards-cited`, `gate-plan-shape`,
  `gate-ledger-format`, plus `log-execution` and the shared `_gatelib.sh`.
  GREEN/FINAL matrix is read from `standards.md`, not hardcoded.
- **ctx-symbols** (`tools/ctx-symbols`) — minimal tree-sitter symbol resolver
  (`count`/`locate`/`search`/`conflicts`) harvested from the MIT `ctxconfig`
  code-intelligence layer; backs the scaffold/structural gates with grep fallback.
- **md-db KDL schemas** (`schemas/`) — `agent-io`, `planning-artifacts`, `ledger`.
- **Tooling** — `tools/install.sh`, `Makefile`, git hooks (`.githooks/`),
  GitHub Actions CI (`.github/workflows/ci.yml`), and linter configs.

### Known limitations
- Gate bodies are verified offline (positive + negative); the live hook wiring
  should be smoke-tested in a real Claude Code session.
- Suppression detection is syntactic (see SKILL.md "Known gate limitations").

[Unreleased]: https://github.com/adeelahmad/aloop/compare/v0.12.0...HEAD
[0.12.0]: https://github.com/adeelahmad/aloop/compare/v0.11.0...v0.12.0
[0.1.0]: https://github.com/adeelahmad/aloop/releases/tag/v0.1.0
