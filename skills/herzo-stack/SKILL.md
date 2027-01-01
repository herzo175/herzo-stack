---
name: herzo-stack
description: "The map of herzo-stack skills and the order to use them in. Use at the start of any task beyond a quick answer or a one-file tweak, at each phase change (plan confirmed, first slice landed, something broke, about to report done), and whenever the user invokes herzo-stack."
---

# Herzo-stack

Read and follow each skill's full instructions; the lines below only say when to
pick it up. Re-open this map at each phase change and pick up the skills for the
next step.

## Default flow

1. **Understand and plan** with `writing-plans`: restate the objectives, ask
   what you can't decide, agree measurable success criteria with the user, then
   confirm a simplified design and write the steps. Hand outside facts to
   `research`, a design question only a throwaway can settle to `prototype`,
   and multi-person work to `to-tickets`.
2. **Build** with `execute-plan`: work the request checklist, verify each task
   yourself, and try every change locally on real data. Before changing stored
   data, auth or a contract others depend on, use `blast-radius`; in unfamiliar
   code, `how-why`.
3. **When something breaks**, use `debugging` (a bug report starts here): shift left to the cause,
   reproduce it on real data, and turn the reproduction into a regression test.
   Check any number with `measure` before acting on it.
4. **Before calling it done**, tidy your diff with `simplify-diff` and run the
   completeness audit in `execute-plan`; for risky or hard-to-undo changes, have
   `second-opinion` try to break it first.
5. **Report** plainly with `deslop`; leave a `handoff` if another session will
   continue.

When a mistake keeps recurring, use `correct` to make it impossible instead of
adding a rule.

## All skills

- `writing-plans`: any change beyond a one-file tweak, or an ask that isn't fully specified.
- `research`: a decision depends on an outside fact or the standard way to build something.
- `prototype`: one design question is best answered with a quick throwaway.
- `to-tickets`: split a plan or spec into end-to-end tickets with blockers.
- `execute-plan`: carry a plan or long effort to done, task by task, without prodding.
- `how-why`: how unfamiliar code works and why it was built that way.
- `blast-radius`: what a change to stored data, auth or a shared contract could break.
- `simplify-diff`: clean up your own diff before pushing, without changing behavior.
- `debugging`: a failure, wrong output or slowness; find the cause and test the fix.
- `measure`: check a number before reporting or acting on it.
- `second-opinion`: a fresh-context reviewer tries to break a decision, change or claim.
- `correct`: make a recurring mistake impossible instead of adding a rule.
- `deslop`: spot and cut AI slop patterns in PRs, comments, docs and summaries.
- `handoff`: leave a document a fresh session can continue from.

Use only the skills that fit. Don't turn a trivial request into a planning
exercise, and don't copy the individual skills' rules here.
