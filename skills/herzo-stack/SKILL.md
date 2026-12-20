---
name: herzo-stack
description: "Choose and use the relevant herzo-stack skills for the current task. Use when the user invokes herzo-stack or asks to follow the herzo-stack workflow."
---

# Herzo-stack

Identify the user's goal and pick the skills that fit. Read and follow their full
instructions rather than relying on the one-liners below.

**Deciding what to build**
- `grill`: the ask isn't fully specified; settle it in short rounds of questions with recommended answers.
- `research`: a decision depends on an outside fact or the standard way to build a mechanism.
- `prototype`: one design question is best answered with a quick throwaway.
- `writing-plans`: any change beyond a one-file tweak; confirm a simplified design, then a step plan or decision map.
- `to-tickets`: split a plan or spec into end-to-end tickets with blockers.

**Building it**
- `execute-plan`: carry a plan or long effort to done, task by task, without prodding.
- `tdd`: write a failing test before fixing a bug when the test path is cheap.
- `how-why`: understand how unfamiliar code works and why it was built that way.
- `blast-radius`: before changing stored data, auth or a contract others depend on.
- `simplify-diff`: clean up your own diff before pushing, without changing behavior.

**When something's wrong or uncertain**
- `debugging`: a failure, wrong output or slowness; shift left to the cause.
- `measure`: check a number before reporting or acting on it.
- `second-opinion`: a fresh-context reviewer tries to break a decision, change or claim.
- `correct`: a mistake keeps recurring; make it impossible instead of adding a rule.

**Communicating**
- `deslop`: spot and cut AI slop patterns (filler, AI vocabulary, inflated phrasing) in PRs, comments, docs and summaries.
- `handoff`: leave a document a fresh session can continue from.

Use only the skills that fit. Don't turn a trivial request into a planning
exercise, and don't copy the individual skills' rules here.
