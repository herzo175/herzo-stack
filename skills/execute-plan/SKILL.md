---
name: execute-plan
description: "Carry out a plan or long effort to completion, task by task, without the user having to prod it. Use this whenever you have a plan (from writing-plans or the user) and are about to implement it, coordinate subagents or a crew, wait on CI, a deploy or a long job, or wake on a report, timer or automation while work remains, even if nothing new needs the user. Don't call the effort done until a fresh-context audit matches every user request to evidence."
---

# Execute a plan

Carry out the plan to the user's standard of done, and keep it moving. Every
time the user has to ask "status?" or "why'd you stop?", execution has stalled.

## Setup

- Don't start a multi-component change until its design (data model and flow,
  components, user flow, models, schemas) is confirmed; see `writing-plans`.
- Work on a branch, or in a separate `git worktree` if other work is in progress.
  Requirements win over the plan; resolve material conflicts.
- Keep a request checklist next to the plan; on a crew, the open issues are the
  checklist. List every request the user makes, later asks and corrections
  included, each with the check that shows it's done. An item leaves the checklist only when it's
  done with evidence (the command and its output, the commit, the live check) or
  the user drops it. Don't defer or drop work on your own: deferred work keeps an
  owner and a trigger. Also log each decision the plan didn't make (`Ruling:
  <decision>. Why: <reason>. If wrong: <cost>`). Record consequential decisions
  as proposed, confirmed, implemented or superseded. After compaction, recover
  pending decisions and reconcile notes with newer user direction and actual
  state; don't treat a restart or stale note as approval. Resume unfinished work.

## Per task

Re-read the task and its checks, do the steps, commit naming the task, tick it
in the plan. Give independent tasks to parallel subagents in separate
worktrees with the task text, files, constraints, shared interfaces and checks.
A worker's "done" is a claim: read its diff and re-run the task's check yourself
before ticking it. Route by how hard the result is to verify: a small model
for well-defined, checkable tasks (most), a mid-tier one for routine judgment, a
strong one for ambiguous investigation or design. Investigative work (a bug, a
stuck job, a failed check, research, how existing code works) goes to a
fresh-context subagent, unless one or two commands settle it.

## Try it locally first

Production isn't the test loop. A deploy that fails on something a local run
would have caught costs a release, a rerun of upstream work and hours; the same
failure locally costs minutes.

- **Real data, small slice.** Run the change through its real entry point, with
  production's config, on a bounded slice of real data (a production sample, the
  real data store, a captured payload, a read-only replica) that keeps real cardinality,
  skew and sizes. Synthetic data proves logic, not fit; use it only when no real
  data is reachable, and say so.
- **Get access once.** If you can't read the real data from where you work, ask
  once for a standing read-only grant, port-forward or exported sample, and pass
  it to workers. Don't ship a probe or a deploy just to read data, and don't
  brief workers with fixtures when the real data exists.
- **Match the runtime.** Same image, grants, credential lifetimes and resource
  limits. Budget memory for the whole process (every engine, cache and runtime
  in it) against the container limit, and test under that limit, measuring
  process memory rather than what one engine reports. Try CI and release changes
  in the runner image first.
- **Project before launching anything long.** From the sample, measure time,
  peak memory and disk per stage and extrapolate the full run against its
  limits. If the job has never finished on current code, say so, and make it
  resume in bounded batches that log progress, so a failure costs one batch and
  names what failed.
- **A local failure is a real failure.** If the sample fails or never reaches
  the changed step, shrink it and rerun; don't call it a local constraint.
- If only production can check something, say what and why, deploy the
  smallest change that checks it, and check it right away.

## Keep going

Don't ask "should I continue?". Decide ambiguities and record them as rulings.
An approval covers the actions and targets it names (merging in this repo, this
deploy) until the user revokes it; don't extend it to other repos or kinds of
action. Use the credentials and tools you have; run operator steps
yourself and report afterwards. Small, reversible spend is your call. Ask only
about deleting data you can't recreate, a large new recurring cost, or a
direction with no sensible default, once, with your default.

Progress means the next user-visible outcome works. Watches, PR counts, prepared
handoffs, green fixtures and local measurements aren't outcomes. When a task
grows into machinery its slice didn't need, or chases a number nobody asked
for, stop, cut back to the smallest path to the result, and drop the rest. If
the user asked for it, it stays on the checklist with an owner and a trigger.
Before treating behavior as a bug, check the documented contract and the
user's decisions. An experiment answers one decision with the smallest
existing operation; record the result, a miss included, and move on.

Every wake (user message, subagent report, CI result, timer, automation) runs
this loop before you reply or end the turn:

1. **Land** what's ready: merge green work you're authorized to merge, close
   tasks whose check you re-ran.
2. **Unstick** any worker, job or watcher that hasn't moved or is past its
   expected time: check it directly; if the cause isn't obvious, send a
   fresh-context subagent to investigate (see `debugging`), then fix or restaff it.
3. **Staff** every unblocked task and every open checklist request without an
   owner. A long-running step blocks only the tasks that need its output.

Report progress as "done: X of N" user requests, naming each open one and its
owner.

End a turn only when every unblocked task has an owner and a timer or callback
will wake you, or the next step needs something only the user can give. "No new
user decision", "already reported", "waiting on CI" and "the watch will wake me"
aren't reasons on their own. For anything slower than a few minutes, set a timer
instead of polling. Cancel watchers, port forwards and webhooks once they've
served. Before calling something blocked, ask why until you reach a constraint
outside your own code, then try what you have: environment keys, browser tools,
proxies, connected CLIs and MCP servers, another model.

## Pre-launch projects: integrate locally, don't gate

This section applies only when the project's AGENTS.md or the user says nothing
depends on it yet; otherwise follow the repository's own release process. With
no users yet, broken changes are cheap and waiting is expensive. CI and
deploys are slow and cost money, so neither is your test loop: find failures
locally on real data first. A deploy that fails on something a local run would
have caught is a miss; add the local run before redeploying. Expect many conflicts and
fixes, and make each one cheap.

- Run the change locally on real data (see above) and the tests for every area it
  touches, imports included. Don't build out
  test suites while the code is still changing: new non-trivial logic (a branch,
  a parser, money, security, data writes, a bug fix) gets one small test or
  assert-based self-check, and other bugs get noted and fixed in sweeps.
- Merge the open branches into one local integration branch, resolve conflicts
  there, review the combined diff, test once, then push and let CI run once.
- Merge on local checks plus CI's fast checks. Don't hold merges for long
  suites, scheduled runs, drains, quiet periods or long jobs. Fix forward, and
  deploy batches rather than single fixes. Fixing forward means shipping the
  next fix fast, never shipping one you haven't run: the local real-data run
  always applies.

## Finish

A bug fix is done when its reproduction on the source data failed before the
fix and passes after it (see `debugging`). Operator steps (deploy, rebuild,
live check) are part of the slice, not a follow-up. A slice that works on
fixtures isn't done when the goal is the real thing at its real breadth.

Before you call the effort or a milestone done, have a fresh-context subagent
audit the checklist against the real state, not the reports: each request has its
evidence; the changed code has no stubs, TODOs, `NotImplementedError` or
placeholder values; new code is reachable from a real entry point; config and
flags are on where the slice needs them; it's deployed if the slice includes
deploying; and it covers the real breadth (the full scope, not the pilot). Fold
in the branch review against the plan (`second-opinion`). The audit gates the word
"done", not merging or deploying. Every gap becomes a task you staff in the same
turn. Report what you did and what's running, not what you chose not to do
("nothing was deployed", "bounded"). Answer the user's question first. When
the user corrects a rule, edit the instruction file so the old rule is gone;
don't leave "no permission for X" notes that later read as prohibitions.

Adapted from obra/superpowers (skills/executing-plans, skills/subagent-driven-development) and cursor/plugins (pstack/skills/principle-sequence-verifiable-units) (MIT; see UPSTREAM_LICENSE).
