---
name: debugging
description: "Find the cause of a bug with a reproducing loop before changing code. Use this whenever a test fails, a command or pipeline errors, output is wrong, something is flaky or slow, or a fix didn't work, even if the cause looks obvious. Reproduce it on the source data first and show the fix turns that reproduction green before announcing or shipping it. Run the investigation in a fresh-context subagent. Shift left: before fixing, question whether the check, limit or step that failed should exist, and stop patching an area that keeps breaking. Don't patch symptoms, raise limits or add retries before running it. Turn the reproduction into a failing regression test when a cheap seam exists, and use it whenever a regression test is asked for."
---

# Debugging

Find the cause with a feedback loop, then fix it there, remove what broke, or
change the design that keeps breaking. Reading code to build a
theory before you can reproduce the failure is the main way debugging goes wrong.

## Investigate in a subagent

Run the investigation (steps 0 to 4) in a subagent with a fresh context window,
not in your own, unless one or two commands find the cause. Give it the symptom, where the failing source data lives, what
you already know or ruled out, the access it needs, the goal the failing code
serves, where the failing check or limit came from, and recent fixes in the
area. Don't forbid it from questioning the check that fired; a design written in
a plan or AGENTS.md isn't automatically a requirement. Ask for the red loop
command, the confirmed cause with the probe that proved it, the hypotheses it
rejected, and either a proposed fix or a case for removing or redesigning what
broke. Keep working on other tasks while it runs. It can
make the fix too; either way, re-run its loop yourself before accepting the
result (step 6). If you can't start a subagent, investigate directly and say so.

## 0. Shift left: question what failed

Trace the failure back to the earliest stage that let it in (requirement,
design or data model, code, test, deploy) and fix it there; a fix at a later
stage than the cause is a patch.


Name the check, limit, step or mechanism that fired. Write what it protects, who
asked for it (the user, a spec or an agent) and what breaks if it's deleted. If
an agent added it and nothing real breaks without it, removing it is one of your
hypotheses. Then check the history: if this is the second fix in the same area in
a couple of weeks, or the symptom came back, stop patching. Name the machinery
the fixes keep touching and the native primitive or plainer design that would
replace it, and propose that.

## 1. Build a loop that goes red

Get one command that reproduces the exact symptom on the source data, and run it.
Use the real input that failed: the record, file, payload, query or source
bytes from the report or the logs (a copy, read-only access or a captured
sample). A fixture you write from your theory only confirms the theory; shrink
the real input instead. In rough order of preference:

1. A failing test at the seam that reaches the bug.
2. A CLI or script run on a fixture input, diffed against known-good output.
3. A request (`curl`) against a running service.
4. A replay of a captured payload, log or event through the code path.
5. A small harness that calls the failing function with the real inputs.
6. For "sometimes wrong": loop the trigger many times until the failure rate is
   high enough to work with.
7. For "worked before": `git bisect run` with the loop as the check.

The loop is ready when it catches this exact symptom, runs quickly, and gives a
stable verdict or a measured reproduction rate high enough to test hypotheses.
Prefer unattended execution; if a human action is unavoidable, script the
surrounding steps and capture pass/fail evidence each run. Redact secrets.

If you can't build a loop after trying everything you already have (keys and
credentials in the environment, browser automation, a proxy, another model), say
so: list what you tried and what access or data would make it reproducible,
instead of guessing at a fix.

## 2. Shrink it

Cut inputs, config and steps one at a time, re-running after each cut, until
every remaining part is needed for the failure.

## 3. Rank hypotheses

Write three to five causes, ranked, each with a prediction: "if X is the cause,
changing Y makes the failure go away". Include "this shouldn't exist" and "an
earlier design or data-model choice causes it" when they fit. Discard any you
can't state that way.

## 4. Test one at a time

Change one thing per probe. Prefer a debugger or REPL, then targeted logs at the
boundaries that separate hypotheses. Tag temporary logs with a unique prefix
(`[DEBUG-a4f2]`) so one grep removes them. For slowness, measure a baseline
first, then bisect; don't guess. For a slow query, read the engine's plan and
profile (`EXPLAIN`, the query log) before restructuring anything: the fix is usually
an index, a sort key or one better query, not splitting it into several. Then
check sibling queries with the same shape.

## 5. Fix at the cause

Before calling something blocked, ask why until you reach a constraint outside
your own code. A limitation in your own code (a loader, harness, gate, timeout
or ledger) isn't a requirement: fix it or delete it, and prefer deleting what an
agent added that nothing needs. Ask whether the triggering state is legitimate.
If so, handle it where it breaks or stop doing the thing that breaks; otherwise
find what produced it. Before editing a function, find its
callers and sibling implementations (`rg`): one fix in the shared
function beats a guard in the one caller the failure named, which leaves its
siblings broken. Don't
raise limits, add retries or catch-and-continue without a measurement that says
that is the cause. Before tuning a limit, decide whether it should exist, and use
the platform's native setting rather than writing timing code. For a long job,
fix where it resumes (split it at retry boundaries) rather than the clock. A
limit that should exist is configurable at runtime, never hard-coded.

**Regression test.** Turn the shrunk repro into a test at the narrowest seam the
repository already uses: the smallest test that would have caught the bug,
asserting what callers observe. Run it before the fix and see it fail for the
intended reason (if it passes or fails for another reason, fix the test first), then make the smallest change that passes it and re-run nearby
tests. Prefer no new test over a bad one (mocks, implementation strings, timing
or global state, broad harness setup); use the closest executable check instead
and say so. In a pre-launch project (its AGENTS.md or the user says nothing
depends on it yet), don't build out suites: new non-trivial logic (a branch, a
parser, money, security, data writes, a bug fix) gets one small test or an
assert-based self-check: one good test, not coverage, and none for trivial
changes. Never change a test to match a wrong implementation or
weaken an assertion to make it pass.

When the right fix changes something the user set (drop a check, loosen a cap,
change scope), ask in one short message with the tradeoff and your
recommendation, and keep other work moving. When the user asks "is X
necessary?", check every instance of X and answer the question; it isn't an
order to rebuild. Don't overcorrect: keep guards for correctness, privacy, spend
or a measured resource limit, don't relitigate an architecture the user chose,
and a measured raise after ruling out waste is fine. Question once, briefly, then
proceed.

## 6. Finish

- Re-run the original loop on the same source data: it failed before the fix
  and passes after. Report both results, with the command.
- The regression test passes, or its absence is explained.
- `grep` the debug prefix: no temporary logs remain.
- The commit or PR states which hypothesis was the cause and, if a check or
  limit fired and you kept it, why it should exist.

Don't announce, merge or deploy a fix you haven't run against that
reproduction. A plausible code change isn't a fix. If you couldn't reproduce
the failure, call the change unverified and say what data or access would
check it.

Adapted from Matt Pocock's `diagnosing-bugs`, Lauren Tan's pstack
`principle-fix-root-causes` and `tdd`, and the `ponytail` skill (MIT; see UPSTREAM_LICENSE).
