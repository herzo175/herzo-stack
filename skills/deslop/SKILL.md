---
name: deslop
description: "Spot and remove AI slop patterns so writing reads plainly. Use this whenever you write or edit something people will read: a PR body, issue comment, commit message, doc, summary or report. It removes filler, AI vocabulary and inflated phrasing."
---

# Deslop

People act on what you write in PRs, comments and summaries. Say what happened
and what to do, plainly. Preserve meaning, uncertainty, quotations and useful
technical terms; match the intended audience and tone. The lists below are
editing cues, not a ban on literal domain vocabulary.

## Cut

One word is weak evidence; a cluster of these is the tell.

- **Filler and hedging.** "It is important to note that", "in order to" (use
  "to"), "could potentially" (use "may" or "might"), generic closers ("this
  improves overall robustness").
- **Over-qualifying.** Say what is true and what the thing does. Don't lead with
  limits, doubts or disclaimers, or attach a qualifier to every claim ("sample
  message", "simulated", "asks about anything it can't settle"). Research if a
  required disclosure should be added, and leave the decision of where to put it
  with the builder.
- **AI vocabulary.** additionally, align with, bolster, crucial, delve, enhance,
  foster, garner, highlight (verb), intricate, landscape, leverage, meticulous,
  multifaceted, pivotal, robust, seamless, showcase, tapestry, testament,
  underscore, vibrant, comprehensive, utilize (use "use"), facilitate (use "help").
- **Inflated verbs.** "serves as", "stands as", "boasts", "features", "offers",
  "represents", "acts as": say "is" or "has".
- **Intensifiers.** really, truly, deeply, genuinely, fundamentally,
  significantly, quietly. Cut, or give the number.
- **Meaning claims.** Significance padding ("marks a pivotal shift", "plays a
  key role", "reflects a broader trend") and trailing -ing tails ("…,
  highlighting/ensuring/reflecting X"). State the fact; keep a consequence only
  with its number.
- **Vague sources and links.** "Experts say", "best practice", "widely used",
  "associated with", "related to". Name the source or the relationship ("calls",
  "owns", "caused").
- **Arguing with no one.** "Not just X, but Y", "It's not X, it's Y", "Y rather
  than X", "no X, just Y", "should not be confused with". Keep a contrast only if
  the reader would otherwise believe X.
- **Staging.** Openers ("Here's the thing", "The short answer:", "Two things to
  note:"), self-Q&A ("Why does this matter? Because…"), one-line verdicts
  ("That's the real win."), "In summary", and a last paragraph that repeats the
  body. Start with the point; stop when it's made.
- **Writing about the writing.** "Below is an overview", "as mentioned above",
  "honest caveat:", thinking out loud, and delta labels ("Revised", "now
  correctly", "What changed in v2") in a doc a new reader will open. Describe the
  current state.
- **Sales tone and absolutes.** powerful, blazing-fast, game-changer,
  production-ready, battle-tested, "handles all edge cases", "fully compatible".
  Give the measurement or the scope you checked.
- **Rhythm by rule.** Forced groups of three, staccato fragments ("No hacks. No
  workarounds."), runs of same-length sentences, the same opener twice in a row,
  "from X to Y" with no real scale, a colon mid-sentence as a connector.
- **Chat phrases.** "Great question", "Certainly!", "You're absolutely right",
  "Good catch!", "I hope this helps", "I'd be happy to", "Would you like me
  to…?", "Found the smoking gun!", an open "Let me know if…". A real request
  with a deadline is fine.
- **Abstract nouns** used as metaphors where a concrete word exists: surface,
  substrate, vector, primitive, harness, paradigm, north star. "Test harness" and
  "attack vector" are fine.
- **Formatting the reader didn't need.** Headings on a short reply, templated
  sections, bullets of full sentences, one-item lists, two-row tables, bold on
  every key term or bold labels that restate the line ("**Performance:**
  Performance improved"), `---` dividers, title-case headings, and Markdown in
  plain-text destinations (commit messages, terminal, plain Slack).
- **Typography.** Em dashes, and " - " or "--" standing in for them; curly
  quotes (use straight, but never alter a quotation); decorative emoji and
  ✅/❌/🚀 as bullets or status; the interpunct (·) as a separator (use commas
  in lists, or | as a delimiter). En dashes in number ranges are fine.
- **Leftovers.** Placeholders ("[Your Name]", "TODO: add link", "2026-xx-xx"),
  tool residue ("oaicite", "turn0search0"), notes to the drafter ("verify before
  publishing"), "Here is the updated…". Fill in or delete.

## Code, commits and PRs

- Comments say why, not what. Cut comments that narrate the next line, record
  history ("// Updated to use the new API"), talk to the reviewer, or stand in
  for code ("// ... existing code ..."), and docstrings that restate the
  signature. Keep license headers, public API docs and external constraints.
- Log and error strings are plain and greppable: no emoji, no "Oops!".
- Commit subject: imperative and specific ("Reject rows with empty FIPS code"),
  not "Enhance data handling for improved robustness". The body says why.
- PR body: what changed, why, how you verified it (the command and its result)
  and what to look at. No file-by-file tour of the diff, no "This PR
  introduces", no "preserved existing behavior" or "all tests pass" without
  evidence.

## Prefer

- The mechanism or the number over a feeling: "the collector streams each file to
  disk and holds one capture in memory", not "memory usage is now much better".
- Active voice with the actor named: "the loader rejects the row", not "the
  row is rejected", unless the actor is unknown or doesn't matter.
- One idea per sentence, with articles and verbs. Spell out arrows and
  abbreviations.
- The same term for the same thing throughout.
- A sentence that could only appear in this project. If it could appear unchanged
  in any project's docs, cut it.

Adapted from Lauren Tan's pstack `unslop` (MIT; see UPSTREAM_LICENSE), with
additions informed by Wikipedia's "Signs of AI writing", humanizer and stop-slop.
