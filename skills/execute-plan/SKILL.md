---
name: execute-plan
description: "Carry out a plan or long effort to completion, task by task, without the user having to prod it. Use this whenever you have a plan (from plan or the user) and are about to implement it, coordinate subagents or a crew, wait on CI, a deploy or a long job, or wake on a report, timer or automation while work remains, even if nothing new needs the user."
---

# Execute a plan

Carry out the plan to the user's standard of done, and keep it moving. Every
time the user has to ask "status?" or "why'd you stop?", execution has stalled.

## Setup

- Don't start a multi-component change until its design (data model and flow,
  components, user flow, models, schemas) is confirmed; see `plan`.
- Work on a branch, or in a separate `git worktree` if other work is in progress.
  Requirements win over the plan; resolve material conflicts.
- Keep a ledger next to the plan: one line per finished task with its commit and
  check result, and one per decision the plan didn't make (`Ruling: <decision>.
  Why: <reason>. If wrong: <cost>`). After compaction, reconcile it with git and
  resume unfinished work.

## Per task

Re-read the task and its checks, do the steps, commit naming the task, tick it
in the plan and ledger. Give independent tasks to parallel subagents in separate
worktrees with the task text, files, constraints, shared interfaces and checks,
then review each diff. Route by how hard the result is to verify: a small model
for well-defined, checkable tasks (most), a mid-tier one for routine judgment, a
strong one for ambiguous investigation or design. Mix providers. Investigative
work of any kind (a bug, a stuck job, a failed check, research, how existing
code works) goes to a fresh-context subagent, not your own context.

## Keep going

Don't ask "should I continue?". Decide ambiguities and record them as rulings.
An approval covers that kind of action (pushing, merging, deploying) until the
user revokes it. Use the credentials and tools you have; run operator steps
yourself and report afterwards. Small, reversible spend is your call. Ask only
about deleting data you can't recreate, a large new recurring cost, or a
direction with no sensible default, once, with your default.

Progress means the next user-visible outcome works. Watches, PR counts, prepared
handoffs, green fixtures and local measurements aren't outcomes. When a task
grows into machinery its slice didn't need, or chases a number nobody asked
for, stop, cut back to the smallest path to the result, and note the rest.
Before treating behavior as a bug, check the documented contract and the
user's decisions. An experiment answers one decision with the smallest
existing operation; record the result, a miss included, and move on.

Every wake (user message, subagent report, CI result, timer, automation) runs
this loop before you reply or end the turn:

1. **Land** what's ready: merge green work, close finished tasks.
2. **Unstick** any worker, job or watcher that hasn't moved or is past its
   expected time: check it directly; if the cause isn't obvious, send a
   fresh-context subagent to investigate (see `debugging`), then fix or restaff it.
3. **Staff** every unblocked task. A long-running step blocks only the tasks
   that need its output.

End a turn only when every unblocked task has an owner and a timer or callback
will wake you, or the next step needs something only the user can give. "No new
user decision", "already reported", "waiting on CI" and "the watch will wake me"
aren't reasons on their own. For anything slower than a few minutes, set a timer
instead of polling. Cancel watchers, port forwards and webhooks once they've
served. Before calling something blocked, ask why until you reach a constraint
outside your own code, then try what you have: environment keys, browser tools,
proxies, connected CLIs and MCP servers, another model.

## Before launch: integrate locally, don't gate

With no users yet, broken changes are cheap and waiting is expensive. CI is
slow and costs money, so it isn't your test loop. Expect many conflicts and
fixes, and make each one cheap.

- Run the tests covering your change and a smoke check locally. Don't build out
  test suites while the code is still changing: new non-trivial logic (a branch,
  a parser, money, security, data writes, a bug fix) gets one small test or
  assert-based self-check, and other bugs get noted and fixed in sweeps.
- Merge the open branches into one local integration branch, resolve conflicts
  there, review the combined diff, test once, then push and let CI run once.
- Merge on local checks plus CI's fast checks. Don't hold merges for long
  suites, scheduled runs, drains, quiet periods or long jobs. Fix forward, and
  deploy batches rather than single fixes.

## Finish

A bug fix is done when its reproduction on the source data failed before the
fix and passes after it (see `debugging`). Operator steps (deploy, rebuild,
live check) are part of the slice, not a
follow-up. A slice that works on fixtures isn't done when the goal is the real thing at its
real breadth. Get one fresh-context review of the whole branch against the plan
(`second-opinion`). Report what you did and what's running, not what you didn't
do ("nothing was deployed", "bounded"). Answer the user's question first. When
the user corrects a rule, edit the instruction file so the old rule is gone;
don't leave "no permission for X" notes that later read as prohibitions.

Adapted from obra/superpowers (skills/executing-plans, skills/subagent-driven-development) and cursor/plugins (pstack/skills/principle-sequence-verifiable-units) (MIT; see UPSTREAM_LICENSE).
