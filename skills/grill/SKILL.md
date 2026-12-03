---
name: grill
description: "Reach a shared understanding of what to build before building it, through short rounds of questions with recommended answers. Use this whenever the user brings a new idea, feature, design or change that isn't fully specified, asks for an architecture, data model or rewrite, or says \"grill me\", before writing a plan or code, even if the design seems obvious. For efforts too big or foggy for one session, use plan in map mode."
---

# Grill

Reach a shared understanding of what to build before building it. Use existing
context and keep settled decisions. If the goal or success criterion is missing,
ask one open question about the outcome before recommending a solution.

Map the decisions as a tree: each decision has the decisions that depend on it.
Work in rounds. The frontier is every decision whose prerequisites are already
settled. Ask the whole frontier in one round, numbered, each with your
recommended answer, worded so "yes" accepts it:

```
Q1. <title>: <one or two sentences, with the options if there are a few>
Recommended: <answer>, because <one-line reason it matters>
```

Keep each question that short. Long questions tire the user and hide why you're asking.

Facts are your job, not the user's. If a question needs a fact from the code,
docs or environment, look it up first (or send a subagent) instead of asking.

After each round, recompute the frontier and ask the next. Don't ask a question
whose answer depends on an unanswered one.

## Simplify, then confirm the design

For anything with more than one component, settle the design before any plan
or code. Simplify first: run every component, entity, table, field, parameter
and step through this ladder and take the first rung that works.

1. Does it need to exist? Name the requirement it serves, or cut it.
2. Does the codebase already have it?
3. Does the platform or standard library do it (scheduler, retries, query
   planner, indexes, an existing CLI or feed)?
4. Does an installed dependency do it?
5. Otherwise, the minimum new code.

Also check the real alternative: compare against what the user would do without
this (an agent with web search, the incumbent product), and don't frame use
cases around what the current system happens to have. Prefer generic mechanisms
(tags with and/or filters) over special concepts, paired and predictable
parameters (`max_pages` with `page_offset`), one concern per endpoint, and slow
work split into steps that retry without redoing earlier ones.

Then present one design for the user to confirm, showing each piece rather
than describing it:

- **Data model and data flow:** entities and their relationships, and a diagram
  of where data enters, where it's stored, how it's transformed and how it's
  served.
- **Components:** each service, worker, job or module, what it owns and how they
  talk to each other.
- **User flow:** what the user or their agent does, step by step, and what they
  get back.
- **Models:** the domain models, and any ML or LLM models in the flow with what
  each does and roughly what it costs.
- **Schemas:** tables with columns and keys, and API or tool signatures with
  their inputs and outputs.

Use mermaid for flows. List what you cut and why. Wait for the user to confirm
before planning or building; when they change one piece, update every piece it
touches. For a small change, a short sketch is enough: the goal, the decisions,
what's out of scope and the open risks.

If the work is bigger than one session, suggest `plan` (map mode) or
`to-tickets` next.

Adapted from mattpocock/skills (skills/productivity/grilling) obra/superpowers (skills/brainstorming) and DietrichGebert/ponytail (the reuse ladder) (MIT; see UPSTREAM_LICENSE).
