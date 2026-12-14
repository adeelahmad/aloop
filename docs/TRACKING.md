# Roadmap tracking

Status of every requirement in [ROADMAP.md](ROADMAP.md), in the four states §8 asks for.
`IMPLEMENTED_TESTED` rows name the test that proves them; `scripts/check-tracking.py`
(run by `make test-hosts`) fails if that test file is missing or not run by the Makefile.

| § | Requirement | Status | Evidence |
|---|---|---|---|
| 3.1 | Soft token limit is telemetry only | IMPLEMENTED_TESTED | `scripts/test/budget-soft-telemetry.test.py` |
| 3.2 | Token meter keeps classes apart (fresh default, context legacy) | IMPLEMENTED_TESTED | `scripts/test/budget-meter.test.py` |
| 3.3 | Every model role metered against a role profile (non-workers observe-only) | IMPLEMENTED_TESTED | `scripts/test/budget-roles.test.py` |
| 3.4 | Hard breaches classified with evidence before acting | IMPLEMENTED_TESTED | `scripts/test/budget-classify.test.py` |
| 3.5 | No post-kill narration; harness writes the re-plan block | IMPLEMENTED_TESTED | `scripts/test/budget-hard-stop.test.py` |
| 3.6 | Abstract model routes | IMPLEMENTED_TESTED | `scripts/test/model-routes.test.py` |
| 3.6 | The dispatch model is the project's resolved route, enforced by `gate-dispatch` | IMPLEMENTED_TESTED | `scripts/test/dispatch.test.py` |
| 4.1 | Intent Contract with harness-issued ids | IMPLEMENTED_TESTED | `scripts/test/intent-contract.test.py` |
| 4.1 | Clarification policy (assume / default / ask / spike) | IMPLEMENTED_TESTED | `scripts/test/intent-contract.test.py` |
| 4.1 | Explicit autonomous mode | IMPLEMENTED_TESTED | `scripts/test/intent-contract.test.py` |
| 4.2 | Sprint token envelope, admission control, rollover | IMPLEMENTED_TESTED | `scripts/test/sprint-admission.test.py` |
| 4.2 | Time budget `auto` mode | IMPLEMENTED_TESTED | `scripts/test/timebox-auto.test.py` |
| 4.2 | Task contract written by the harness (`budget contract`: keys, BASE_REF, resolved budget) | IMPLEMENTED_TESTED | `scripts/test/budget-contract.test.py` |
| 4.2 | Interruptible orchestrator loop (inspect step, token-free wait) | IMPLEMENTED_TESTED | `scripts/test/orchestrator-sweep.test.py` |
| 4.3 | Failure envelope, grace rule, calibration verdict | IMPLEMENTED_TESTED | `scripts/test/planner-feedback.test.py` |
| 4.3 | Lesson candidates promoted only by the recurrence rule | IMPLEMENTED_TESTED | `scripts/test/lesson-candidates.test.py` |
| 4.4 | Canonical sprint handoff + resume rule | IMPLEMENTED_TESTED | `scripts/test/handoff-resume.test.py` |
| 4.4 | Compaction detection / rotation rule | IMPLEMENTED_TESTED | `scripts/test/context-boundary.test.py` |
| 4.5 | Canonical ids, referential check, frozen map | IMPLEMENTED_TESTED | `scripts/test/ids-integrity.test.py` |
| 4.6 | Structured change targets, shadow workspace, `target` / `context` | IMPLEMENTED_TESTED | `scripts/test/semantic-targets.test.py` |
| 4.6 | LSP / structural adapter (refs, callers, callees) | IMPLEMENTED_TESTED | `scripts/test/lsp-adapter.test.py` |
| 4.6 | Semantic plan as the execution source: GREEN diff scope derived from targets | IMPLEMENTED_TESTED | `scripts/test/targets-scope.test.py` |
| 4.6 | Semantic plan as the execution source: tasks.md / validate.md / plan.md rendered from it (`targets render`) | IMPLEMENTED_TESTED | `scripts/test/plan-render.test.py` |
| 4.7 | Event stream `aladdin.event/1` | IMPLEMENTED_TESTED | `scripts/test/events.test.py` |
| 4.7 | Decision rationale + authority record | IMPLEMENTED_TESTED | `scripts/test/events.test.py` |
| 4.7 | Lineage: commit → intent → approver | IMPLEMENTED_TESTED | `scripts/test/commit-trace.test.py` |
| 4.7 | Every commit on main is a task's: the supervisor's own `git commit` on main is blocked mid-sprint | IMPLEMENTED_TESTED | `scripts/test/supervisor-scope.test.py` |
| 6.9 | Stuck release covers the planner; its stop verdicts are logged like every gate | IMPLEMENTED_TESTED | `scripts/test/planner-stuck.test.py` |
| 4.7 | Commit messages from rationale; graph export | IMPLEMENTED_TESTED | `scripts/test/commit-trace.test.py` |
| 4.8 | Cross-project impact provider seam | IMPLEMENTED_TESTED | `scripts/test/impact-provider.test.py` |
| 4.9 | Usage reporting: classes apart, exact or marked, unreported classes named | IMPLEMENTED_TESTED | `scripts/test/budget-meter.test.py` |
| 4.9 | Host capability matrix | IMPLEMENTED_TESTED | `scripts/test/context-boundary.test.py` |
| 4.9 | HostAdapter interface extraction, gate equivalence (outer enforcement) | IMPLEMENTED_TESTED | `scripts/test/host-adapter.test.py` |
| 4.9 | Portable `.aladdin/config.yaml` with migration | IMPLEMENTED_TESTED | `scripts/test/portable-config.test.py` |
| 4.9 | Host swap: resume a sprint on another host from portable state (`host swap`) | IMPLEMENTED_TESTED | `scripts/test/host-swap.test.py` |
| 4.9 | DeepSeek Harness (dsh) host: native plugin gates, role presets, worktree confinement, a profile that records the project it serves | IMPLEMENTED_TESTED | `scripts/test/dsh-plugin.test.mjs`, `scripts/test/dsh-runtime.test.mjs`, `scripts/test/dsh-install.test.py` |
| 4.9 | Measured live run on dsh (`make e2e-live YES=1 HOST=dsh`) | BLOCKED_HOST | needs `DEEPSEEK_API_KEY` |
| 4.10 | Metrics table (percentiles, breaches, waste, rates, cache, context peak) | IMPLEMENTED_TESTED | `scripts/test/metrics.test.py` |
| 4.10 | Commits, tests added, time soft limits, semantic context served | IMPLEMENTED_TESTED | `scripts/test/metrics.test.py` |
| 4.10 | Rotations / compactions | IMPLEMENTED_TESTED | `scripts/test/metrics.test.py` |
| 4.10 | Context-window share (peak / `AGENTIC_CONTEXT_WINDOW`) | IMPLEMENTED_TESTED | `scripts/test/metrics.test.py` |
| 4.11 | Entry points: `aladdin` CLI (intent, run, status, resume, report, semantic queries) and `/aladdin` | IMPLEMENTED_TESTED | `scripts/test/aladdin-cli.test.py` |
| 4.11 | Compatibility aliases (`agentic`, `/aloop`, `.agentic/` alongside `.aladdin/`) | IMPLEMENTED_TESTED | `scripts/test/rename-compat.test.py` |
| M1 | Run data in `.aladdin/` (guarded by its `.gitignore`), `.agentic/` read as legacy, `aloop layout show\|check\|migrate`, `ALADDIN_*` aliases, contract and worktree markers found in either dir | IMPLEMENTED_TESTED | `scripts/test/layout.test.py` |
| 4.11 | README reordered product-first (intent → demo → TDD agents → loop → gates → install → hosts → evidence → audit → architecture → limitations) | IMPLEMENTED_TESTED | `scripts/test/readme.test.py` (section order, named tools exist, install names, links, demo figures sourced from §0) |
| 4.11 | Site (`docs/index.html`, GitHub Pages from `/docs`) with the lamp motif, RED explainer and audit tree; numbers sourced from §0 | IMPLEMENTED_TESTED | `scripts/test/site.test.py` |
| 4.11 | Site feature walkthrough (`docs/walkthrough/`): scroll story over real gate runs, each claim in its recorded transcript, reduced-motion and no-JS fallbacks | IMPLEMENTED_TESTED | `scripts/test/walkthrough.test.py` |
| 4.11 | Natural-language auto-trigger inside hosts (`intent-trigger` on UserPromptSubmit; Claude Code, Codex, OpenCode) | IMPLEMENTED_TESTED | `scripts/test/intent-trigger.test.py` |
| 4.11 | Evidence: every public claim links to a reproducible measured run (`docs/evidence/README.md`, `run-summary`) | IMPLEMENTED_TESTED | `scripts/test/evidence.test.py` |
| 4.10 | The supervisor's playbook draws the enforced layout (sprint under `docs/agents/`) and stays within a byte budget | IMPLEMENTED_TESTED | `scripts/test/skill-layout.test.py` |
| 7 | The final-gate persona's suppression check is the gate's (`assert_no_suppression`), never its own list | IMPLEMENTED_TESTED | `scripts/test/suppression-contract.test.py` |
| 4.11 | The north-star run reproducible on every host (`e2e-live.sh --host codex|opencode`: host install + headless CLI, same checks) | IMPLEMENTED_TESTED | `scripts/test/e2e-live-hosts.test.py` (measured Codex/OpenCode rows still pending: no CLIs here) |
| M0.9 | Plan approval is a gate: no execution role of a sprint is dispatched until the human approved that sprint's plan, as it is now, in their own typed line (`approve SN <code>`, or `autonomous SN <code>` / an approved autonomous mission); Claude Code, Codex, OpenCode, dsh | IMPLEMENTED_TESTED | `scripts/test/plan-approval.test.py`, `scripts/test/dsh-plugin.test.mjs`, `scripts/test/opencode-plugin.test.mjs` |
| M0.6 | Gates behave the same on stock macOS bash 3.2 (no bash-4+ construct; the standards.md matrix is the one that runs) | IMPLEMENTED_TESTED | `scripts/test/bash-portable.test.py` |
| 6.3 | RED fails by assertion on any language: a non-cargo repo runs the standards.md matrix's test command (pytest exit codes, `go test` build failures) | IMPLEMENTED_TESTED | `scripts/test/any-language.test.py` |
| 7 | The sprint and every STORY_DIR live in `docs/agents/sprintN/`, never in the git-ignored run-data dir (`gate-stage2-complete`, `gate-dispatch`) | IMPLEMENTED_TESTED | `scripts/test/planner-stuck.test.py`, `scripts/test/dispatch.test.py` |
| 4.11 | The supervisor's playbook keeps on-demand sections in `skills/aloop/reference.md`, installed beside it on OpenCode | IMPLEMENTED_TESTED | `scripts/test/aladdin-cli.test.py` |
| M9.0 | Mission layer core: sealed mission file, approval events for exact content, harness ids, schema subset, snapshot, area discovery | IMPLEMENTED_TESTED | `scripts/test/mission-core.test.py` |
| M9.1 | Research: every claim has a source ref; sources archived with a matching sha256 | IMPLEMENTED_TESTED | `scripts/test/mission-research.test.py` |
| M9.2 | Baseline: re-runnable, measured twice within tolerance, frozen and versioned on human confirmation | IMPLEMENTED_TESTED | `scripts/test/mission-baseline.test.py` |
| M9.3 | Journeys and metrics: events per step, query definitions, no removal or weakening without approval | IMPLEMENTED_TESTED | `scripts/test/mission-journeys.test.py` |
| M9.4 | Ethics: three tiers; gray consent bound to the goal; hard line never unlocked | IMPLEMENTED_TESTED | `scripts/test/mission-ethics.test.py` |
| M9.5 | LLM judges: pinned model, hashed rubric, several runs, agreement threshold | IMPLEMENTED_TESTED | `scripts/test/mission-judge.test.py` |
| M9.6 | Telemetry (GA4): opt-in, Admin API setup, debug hit, fixed reports, minimum sample; never a gate | IMPLEMENTED_TESTED | `scripts/test/mission-telemetry.test.py` |
| M9.7 | Standing principles in two variants (autonomous, spoon-fed) | IMPLEMENTED_TESTED | `scripts/test/mission-principles.test.py` |
| M9.8 | Mission loop: `tick` from facts, zero-token `due`, cron, budget caps | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.9 | Six fixed mission roles, wired; role path guards; artifact check at stop | IMPLEMENTED_TESTED | `scripts/test/mission-roles.test.py`, `scripts/test/mission-scope-bash.test.py` |
| M9.10 | State Assessor report and Evaluator gap list | IMPLEMENTED_TESTED | `scripts/test/mission-evaluate.test.py` |
| M9.11 | Goals become Aladdin intents; lineage reaches the mission | IMPLEMENTED_TESTED | `scripts/test/mission-goal.test.py` |
| M9.12 | `/aloop:mission` skill | IMPLEMENTED_TESTED | `scripts/test/mission-skill.test.py` |
| M9.13 | Mission end to end (offline in CI, one live cycle measured) | NOT_IMPLEMENTED | §4.12; offline: `scripts/test/mission-e2e.test.py`; the live harness (`scripts/smoke/e2e-mission.sh`, `mission_driver.py`), at zero tokens: `scripts/test/mission-e2e-live.test.py`; open: the live cycle, `make e2e-mission YES=1` |
| M9.17 | Approvals name the captured human prompt | IMPLEMENTED_TESTED | `scripts/test/mission-core.test.py` |
| M9.20 | Mission spend counts mission sessions only | NOT_IMPLEMENTED | §4.12 |
| M9.21 | Mission price table kept current | NOT_IMPLEMENTED | §4.12 |
| M9.22 | Mission USD meter prices fast mode and server tools | NOT_IMPLEMENTED | §4.12 |
| M9.23 | Mission loop takes its ethics facts from the ethics verdict | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.24 | `--force` grants, ethics reviews and the budget stop are ledger rows | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.25 | A baseline binds the mission's direction, not its budget | IMPLEMENTED_TESTED | `scripts/test/mission-baseline.test.py` |
| M9.26 | A goal's sprint history is read from committed records | NOT_IMPLEMENTED | §4.12 |
| M9.27 | The mission loop trusts an eval only when `evaluate check` would | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.28 | The mission loop drives the goal commands and reads goals by their records | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.29 | A hard-lined goal stops being the active goal | IMPLEMENTED_TESTED | `scripts/test/mission-goal.test.py`, `scripts/test/mission-tick.test.py` |
| M9.30 | Core agent principles; one-way / two-way door rule enforced by a gate | IMPLEMENTED_TESTED | `scripts/test/mission-doors.test.py` |
| M9.31 | The door rule on every host and role (Codex, OpenCode, dsh, dispatched roles) | IMPLEMENTED_TESTED | `scripts/test/mission-doors.test.py`, `scripts/test/opencode-plugin.test.mjs`, `scripts/test/dsh-plugin.test.mjs`, `scripts/test/codex-hooks.test.py` |
| M9.40 | Artifact provenance in the mission loop | NOT_IMPLEMENTED | §4.12 |
| M9.41 | Concurrent mission role runs are serialized | NOT_IMPLEMENTED | §4.12 |
| M9.42 | Shared mission role dirs and judge run records | IMPLEMENTED_TESTED | `scripts/test/mission-roles.test.py` |
| M9.43 | A goal binds the mission's direction, not its budget | NOT_IMPLEMENTED | §4.12 |
| M9.44 | A goal is re-measured between its sprints | NOT_IMPLEMENTED | §4.12 |
| M9.45 | A journey's runner has a named author | NOT_IMPLEMENTED | §4.12 |
| M9.46 | `mission due` is the supervisor's, not a role's | NOT_IMPLEMENTED | §4.12 |
| M9.48 | Mission area follow-ups of the role gates' review (telemetry check split, measuring role, intent field shape, ledger repair advice, judge command) | NOT_IMPLEMENTED | §4.12 |
| M9.50 | A goal sprinted with gaps still open gets a next step | IMPLEMENTED_TESTED | `scripts/test/mission-goal.test.py` |
| M9.51 | Lifting a mission block is the human's typed line, kept in the ledger | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.52 | The mission loop reads a gap list only when it still recomputes | NOT_IMPLEMENTED | §4.12 |
| M9.53 | The mission loop hands out a goal's commands only when `goal check` passes | IMPLEMENTED_TESTED | `scripts/test/mission-tick.test.py` |
| M9.54 | Scope gate reader residuals (computed cd, failed cd, loop cd accumulation) | NOT_IMPLEMENTED | §4.12 |
| M9.55 | One goal in flight, picked by one clock | NOT_IMPLEMENTED | §4.12 |
| M9.80 | A gate's budget release is marked in the gate log | NOT_IMPLEMENTED | §4.12 |
| M9.81 | The live run's post-run checks run the repo's code on a throwaway clone | NOT_IMPLEMENTED | §4.12 |
| M9.82 | The gates run tests with their own bytecode cache | NOT_IMPLEMENTED | §4.12 |
| M9.83 | `mission.set` names who set the mission | NOT_IMPLEMENTED | §4.12 |
| M9.84 | `run-summary --kind mission` replaces the smoke summary | NOT_IMPLEMENTED | §4.12 |
| M9.85 | `journeys new` writes only a complete journey | IMPLEMENTED_TESTED | `scripts/test/mission-journeys.test.py` |
| M9.86 | A grant's `by` is bound to the human who typed its line | NOT_IMPLEMENTED | §4.12 |
| M9.87 | A task worktree keeps the files a live journey's runner pins | NOT_IMPLEMENTED | §4.12 |
| M10.1 | Workers run with the network off and writes confined to their worktree, via the host sandbox | BLOCKED_HOST | needs bubblewrap and socat on Linux (or macOS Seatbelt) to prove containment; this container has neither (§4.13) |
| M10.2 | No unplanned dependency (GREEN) and no credential (GREEN, final gate) | IMPLEMENTED_TESTED | `scripts/test/supply-chain.test.py` |
| M10.2b | The stack's dependency audit (cargo audit, npm audit, pip-audit, govulncheck) passes before sprint sign-off; a missing tool blocks | IMPLEMENTED_TESTED | `scripts/test/dependency-audit.test.py` |
| M10.3 | Fetched web content is data: the market-researcher fetches only through `research archive` (no WebFetch, no curl/wget, on every host), personas, injected-page eval case | IMPLEMENTED_TESTED | `scripts/test/fetched-data.test.py` |
| M10.3b | The same for the ethics-reviewer and product-tester (they still WebFetch: they cannot write research/), and a fetch from an interpreter (`python -c urllib`) | NOT_IMPLEMENTED | §4.13 |
| M10.4 | `aloop stop` halts a whole project, honoured by `mission tick` | IMPLEMENTED_TESTED | `scripts/test/project-stop.test.py` |
| M11.1 | Autonomous is the default mode; reviewed is opt-in | IMPLEMENTED_TESTED | `scripts/test/plan-approval.test.py` |
| M11.2 | The typed intent grants its sprints (no `autonomous SN <code>` line) | IMPLEMENTED_TESTED | `scripts/test/plan-approval.test.py` |
| M11.3 | A plan judge plus deterministic plan checks replace the human's plan sign-off | NOT_IMPLEMENTED | §4.14 |
| M11.4 | An intake `ask` question takes its recommended answer in autonomous mode, unless it is a one-way door | IMPLEMENTED_TESTED | `scripts/test/intent-contract.test.py` |
| M11.5 | Sprints chain with automatic context rotation until the intent is met | NOT_IMPLEMENTED | §4.14 |
| M11.6 | Zero-question init (`--ask` restores the questions) | IMPLEMENTED_UNTESTED | init skill applies the defaults with no questions; a live run measures it (M11.9) |
| M11.7 | A one-way door parks only its own action; the run continues | NOT_IMPLEMENTED | §4.14 |
| M11.8 | Mission loop without stalls in autonomous mode | NOT_IMPLEMENTED | §4.14 |
| M11.9 | Live run: one intent to merged code with no human message after it | IMPLEMENTED_UNTESTED | run 54 (docs/evidence/README.md): one sprint, intent only, 12/12; the two-sprint chain waits on M11.5 |
| M11.10 | A door-classifier tags every planned task one-way or two-way before execution; only one-way tasks wait, asked together | IMPLEMENTED_TESTED | `scripts/test/mission-door-plan.test.py` |
| M11.11 | A door is made two-way only by an env var plus the human's typed consent | IMPLEMENTED_TESTED | `scripts/test/mission-doors-reclassify.test.py` |
| M11.12 | A task's diff stays in its planned fileset; a worker steps out only by a declared, reasoned two-way exemption the gate decides and records | IMPLEMENTED_TESTED | `scripts/test/task-scope.test.py` |
| M12.1 | The first run ejects the loop's user space (roles, skills, kernel reference) into docs/agents/userspace/ | IMPLEMENTED_TESTED | `scripts/test/userspace.test.py` |
| M12.2 | home > repo > plugin per file; customized roles rendered for every host; each run logs the copy used | IMPLEMENTED_TESTED | `scripts/test/userspace.test.py` |
| M12.3 | A plugin upgrade never overwrites an edit: three-way diff/merge/accept/reset | IMPLEMENTED_TESTED | `scripts/test/userspace.test.py` |
| M12.4 | User space cannot replace a gate or add an ungated role; dispatch uses the customized copy | IMPLEMENTED_TESTED | `scripts/test/userspace.test.py` |
| M12.5 | No agent, worker or live-sprint supervisor rewrites user space | IMPLEMENTED_TESTED | `scripts/test/userspace.test.py` |
| M12.6 | User space is tracked in git; run docs stay ignored | IMPLEMENTED_TESTED | `scripts/test/userspace.test.py` |
| M12.7 | Modules: hash-pinned, add-only gate checks from ~/.aloop/modules/ | IMPLEMENTED_TESTED | `scripts/test/modules.test.py` |
| M12.8 | Distros and modules anyone builds: scaffold, check, install (software = the default TDD distro) | IMPLEMENTED_TESTED | `scripts/test/modules.test.py` |
| M12.12 | Modules run on OpenCode and dsh too | NOT_IMPLEMENTED | §4.15 |
