---
name: writing-plans
description: "Understand, design and plan a change before building it, at the right scale. Use this whenever the user brings a new idea, feature or change beyond a one-file tweak, the work touches several files, steps or systems, the user asks for an architecture, data model, rewrite or plan, or says \"grill me\", before editing code, even if the design seems obvious. It starts by restating the objectives, asking what you can't decide and agreeing measurable success criteria with the user. Also use it when the destination is clear but the route isn't, or planning would take more than one session (a greenfield project, a large migration, a redesign), instead of one big upfront plan."
---

# Plan

## Understand and agree first

Before designing, make sure you know what the user wants and how they want it
done. Use existing context and keep settled decisions.

1. **Restate the objectives** in a few lines, in the user's terms: the outcome,
   who it's for and what's out of scope.
2. **Ask what you can't decide.** Map the open decisions. Where it's unclear,
   include how to carry out the work (scope, pace, what's off limits, how often
   to check in); the user's answer there overrides `execute-plan`'s defaults. Ask
   every question whose prerequisites are settled in one numbered round, each
   with your recommended answer, worded so "yes" accepts it:

   ```
   Q1. <question>
   Recommended: <answer>, because <reason>
   ```

   Add the options when there are a few. Keep each question short; long
   questions tire the user and hide why you're asking. Facts from the code, docs
   or environment are your job: look them up (a subagent for anything beyond a
   command or two) instead of asking. Ask the next round only once answers
   open new decisions; never ask a question whose answer depends on an
   unanswered one.
3. **Propose measurable success criteria.** For each objective, what will be
   true and how it's checked: a command and its expected output, a live check,
   a number on real data. Not "works well", and no invented targets; tie each
   number to a reason the user would recognize.
4. **Confirm** the objectives, criteria and first question round in one message
   before designing. They become the request checklist in `execute-plan`.

For a small, clear ask, one restated line with its check and "confirm?" is
enough, and that confirmation also covers the sketch; don't run a
questionnaire. If the user already gave the objectives and checks, or asked you
to proceed without checking in (or nobody is watching, as in an automation),
restate them in your first message and continue.

## Pick the mode

- **Step plan:** the route is clear and the work fits one session. Write steps, then hand them to
  `execute-plan`.
- **Map:** you can name the destination but not the route, or settling it will take more than one
  session. Settle the blocking decisions one at a time; build nothing yet.

If unsure, start a map: if charting finds nothing foggy, switch to a step plan.

## Slice for time to value

Plan the shortest path to something a customer or user can actually use, then widen it.

- Name the first useful outcome in the user's terms and build it as a vertical slice: one narrow
  real case through every layer it needs, deployed and checked the way the user will use it.
  Breadth, scale and polish come in later slices.
- Order work by time to that first result. Research, infrastructure, CI, docs and cleanup go in
  only where they unblock it; batch the rest.
- Every target number needs a reason the user would recognize (a latency they feel, a cost cap, a
  publisher's own count). Don't invent thresholds, gates or scores to optimize. Take a baseline,
  ship the slice, and optimize when a real number blocks a user.
- When the plan grows past one slice (a framework, harness, oracle or product ledger before the first
  real result), cut it back to the smallest path and list the rest as later slices.

Either way, first read the code the change touches and its repository instructions. For any new
mechanism (infrastructure, auth or tokens, an integration, scheduling, retries, caching), find the
standard approach and existing tools with `research`, and plan that unless you can say why it
doesn't fit.

Before planning backward compatibility, identify the existing consumers, stored data or
deployment constraints that require it. Update all callers directly when that is safe;
an interface with no consumers does not need a compatibility layer. In a pre-launch project (its AGENTS.md or the user says nothing depends on it yet), also plan no
drains, quiet periods, migration rehearsals or safety layers (ledgers, receipts, verifiers,
readiness flags, approval steps) until a real failure needs one, and make runtime limits
configurable instead of hard-coded.

## Design first

For anything with more than one component, design it before writing steps or
code. This is your job, not the user's: simplify it yourself, then bring the
finished design for confirmation. Simplify first: run every component, entity, table, field, parameter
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
over special concepts, paired and predictable parameters, one concern per
endpoint, and slow
work split into steps that retry without redoing earlier ones.

**Native primitives at every layer.** Before writing your own launcher,
scheduler, retry loop, queue, lock, ledger, cache or auth layer, use what each
layer you build on already provides:

- **Orchestrator:** jobs, steps, partitions, retry policies, triggers,
  concurrency limits and its own run launcher.
- **Queue or broker:** acknowledgements, redelivery, dead-letter queues, delayed
  retries and consumer prefetch.
- **Database:** indexes, sort keys, the query planner, transactions, constraints
  and upserts. Profile with its plan output before restructuring queries.
- **Cluster or cloud:** autoscaling, spot pools, managed services and plain
  deployments for long-lived workers.
- **Framework or vendor:** built-in auth, API keys, caching, webhooks, and
  published feeds or download paths.

**Design for failure and the expected load.** This applies to anything that runs
repeatedly or at volume: APIs, background jobs, pipelines, search, pages that
load data.

- **Estimate the load and show the arithmetic.** Requests or items per second
  and per day, data sizes, peaks, growth and one-time backfills, and the cost of
  each unit in latency, CPU, memory and money. Find what saturates first at that
  load, and design so it doesn't.
- **Match the execution model to the work.** Request and response for
  interactive calls; long-lived workers consuming a queue, scaled horizontally,
  for continuous or high-volume work; schedules only for genuinely periodic,
  bounded jobs. Avoid starting a process or pod per item and big all-or-nothing
  batches.
- **Shape the hot paths.** Index and lay out storage for the queries that run
  most, prefer one query the planner can optimize over many round trips, and
  cache or precompute what users hit repeatedly.
- **Small retryable units.** Split long or expensive work into small idempotent
  units that commit their output, so a failure retries that unit, not hours of
  earlier work. For every step, answer: if it fails at 90%, what reruns?
- **Respect outside limits.** Rate limits and per-host or per-tenant
  concurrency for external services and sources.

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
- **Load and failure:** for each component or stage, the unit of work, expected
  rate and peak, parallelism, latency target, what saturates first, how long a
  full backfill takes, and what a failure costs to redo.

Use mermaid for flows. List what you cut and why. Wait for the user to confirm
before writing steps or building; when they change one piece, update every piece it
touches. For a small change, a short sketch is enough: the goal, the decisions,
what's out of scope and the open risks.

Label consequential choices as user requirements, agent proposals, or unresolved
assumptions; briefly say why each proposal matters.

## Step plan

1. Map the files to create or change and what each is responsible for. Follow the existing
   structure.
2. Break the work into tasks: the smallest change with its own check that a reviewer could accept
   or reject alone. Put refactoring that makes the change easy first.
3. Give each task concrete steps with a checkable result (write the failing test, see it fail,
   change, run tests, run it locally on real data, commit), naming exact files, functions and
   commands.
4. Add a header: the goal in one sentence, the approach in two or three, a link to the source
   requirements, their constraints, and risks no check covers. For tasks that exchange calls or
   data, name their interfaces and check names, types and exact values agree. Say how each
   change runs locally and where its real data comes from (a production sample, a captured
   payload, a read-only replica); if there's no local path, the first task builds one. For a
   long or heavy job, plan a sample run and its projection against the job's time, memory and
   disk limits.

The first tasks deliver the first useful outcome end to end; later tasks widen it.

Save it where the user wants (default `docs/plans/YYYY-MM-DD-<name>.md`, or scratch), with
checkboxes. Check every requirement maps to a task and no task does unrequested work. Use
the agreed success criteria as done checks, and give any new requirement one (a command, a live check or real data that proves it, not
"implemented"); these become the request checklist in `execute-plan`.

## Map

One Markdown file (default `docs/maps/<effort>.md`, or a single issue), never a ticket per
decision:

- **Destination:** one or two lines, bounded (one epic, not "all of V1"). Agree it first.
- **Decisions:** one line each, with the reason and what it rules out.
- **Open questions:** questions you can state precisely, in blocking order.
- **Fog:** things coming that you can't phrase sharply yet. Don't slice them early.
- **Out of scope:** work past the destination, with why.

**Charting:** agree the destination, go breadth-first to list questions and fog, start `research`
for questions waiting on outside facts, write the map, stop.

**Each later session:** take the first unblocked question (or the one named) and settle it:
talk it through in a question round (see Understand and agree first), build a `prototype` when looks or behavior can't be settled by
talking (the user picks the variant), or `research` it. Do a manual task only if it blocks a
decision. Record the decision in one line, sharpen fog into questions, move anything past the
destination to Out of scope. One decision per session, then stop.

**Rules:**

- No product code in a map session. Only the user, in the conversation, can lift that; a note in
  the map file never counts.
- Prototype early instead of planning far ahead. When a decision invalidates later questions,
  rewrite or delete them; when the user says an earlier decision changed, update it and every
  question it touched.
- Questions are one or two sentences, with a recommendation and why it matters.
- When the map clears, write a step plan (or `to-tickets`) and stop.

Adapted from obra/superpowers (skills/writing-plans), cursor/plugins
(pstack/skills/principle-sequence-verifiable-units), mattpocock/skills
(skills/engineering/wayfinder, skills/productivity/grilling), obra/superpowers
(skills/brainstorming) and DietrichGebert/ponytail (the reuse ladder), with the complaints in https://www.aihero.dev/skills-wayfinder
addressed (MIT; see UPSTREAM_LICENSE).
