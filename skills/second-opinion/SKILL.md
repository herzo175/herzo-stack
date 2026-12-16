---
name: second-opinion
description: "Get a fresh-context reviewer to try to break a decision, change or claim before it stands. Use this before committing to anything genuinely hard to undo (deleting data, a public interface others depend on, an architectural choice) and whenever the user asks to challenge, stress-test, review or audit something, from one change to a whole repo or architecture."
---

# Second opinion

A confident answer is not a correct one, and a long session turns assumptions
into "facts". Get a reviewer who doesn't share your context.

Use it for decisions that cross a module boundary, assert a consequential
property not established by existing checks (safe, idempotent, ordered, scales),
depend on context a reader can't see,
or are hard to undo (a migration, a deploy, a public interface). Skip it for
mechanical edits and clear instructions.

1. **State the claim** in one or two sentences: what you decided and why it
   matters.
2. **Extract the artifact**: the diff, plan or design, and the requirements it
   must meet. Leave out your reasoning so the reviewer can't inherit it.
   Keep reviews read-only; writable repros need isolated copies containing the
   exact reviewed changes, including uncommitted work.
3. **Ask a fresh subagent to break it**: "Find how this fails to meet the
   requirements. For runnable behavior, prove each finding against real code
   with a failing test, repro script or command output."
   Also ask what to delete: speculative features, abstractions with one
   implementation, custom code the platform already provides, and layers the
   requirements don't need. Have it report in the format below.
   For nonexecutable designs or claims, require the exact requirement and
   artifact evidence they contradict instead of a runnable repro. For high
   stakes, use reviewers with different angles or models. If delegation is
   unavailable, report that limitation; a self-review is not fresh context.
4. **Verify** findings by re-running their commands or checking their cited
   contract and artifact evidence. Keep demonstrated failures that matter;
   distinguish unresolved risks. Merge findings with one cause.
5. **Reconcile**: fix what holds up, record why you rejected the rest, and tell
   the user what changed. Recheck material changes and verify fixes before
   declaring completion; report any unresolved blocker.

## Report

Order findings by what matters most: correct, safe, holds at the expected load,
tested, fast, lean. Every finding needs a concrete case ("this input or
situation leads to this wrong result"); no case, no finding. Propose the
smallest fix, preferring fixes that delete code. No style taste, no "consider",
no vague worries.

Group findings as **Must fix** (bug, security hole, data loss, breaks at the
expected load), **Should fix** (risky logic without a test, real slowness,
duplication, code that shouldn't exist) and **Nice to have**, numbered across
groups so the user can say "fix 2 and 5". Each finding has four short parts:

- **What this is:** the code or decision, with `file:line`.
- **Problem:** the concrete case that goes wrong.
- **Fix:** the smallest change that works.
- **If we skip it:** what happens.

End with a verdict (ship, or what to fix first), what could be deleted, and what
wasn't checked. Use plain, short sentences; the reader may not know the code.

For a whole repo or architecture, map first: read the README, deploy config,
entry points and tests, trace the main data flows end to end, state the load you
assumed, and say which parts you didn't read.

One round. Don't loop review and fix: re-review only when a fix changed the
design. In a pre-launch project (its AGENTS.md or the user says nothing depends on it yet), a review is input to the next change, not a merge gate.

Adapted from cursor/plugins (pstack/skills/interrogate), addyosmani/agent-skills (skills/doubt-driven-development) and DietrichGebert/ponytail (skills/ponytail-review and skills/ponytail-audit) (MIT; see UPSTREAM_LICENSE).
