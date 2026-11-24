---
name: debug-examples
description: Case-study template and worked write-ups of past production debugging investigations on {{PLATFORM_NAME}} — what the report was, which hypotheses were wrong, which evidence source finally settled it, and what changed. Use when debugging a hard-to-reproduce prod issue, when a user/customer report contradicts what the database and config say, when deciding which evidence source (prod {{DB_ENGINE}} vs. {{BACKEND_HOST}} request logs vs. driving the real UI) will actually answer the question, or when writing up a finished investigation.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Debugging examples

Case studies of real investigations, kept for the **method**, not the fix. Each one
records the false starts as well as the answer, because the false starts are where the
reusable judgment lives.

Read the relevant case before starting a similar investigation. Add a new one after any
investigation where the first two or three explanations were wrong — copy the template,
scrub it (roles not names; no customer names, IDs, hostnames, SHAs, or real data rows), and add
a row below.

## Cases

| Case | One-line shape of the bug | File |
|---|---|---|
| Case-study template + scrubbed example ("Join Now" option "missing") | Fill-in template (report, hypotheses tried & why wrong, evidence source that settled it, fix, lesson). The example: the feature worked perfectly; it was below the fold on mobile, so prod state and config were clean and the DB could not see the bug at all. | [waiting-room-below-fold.md](waiting-room-below-fold.md) |
| {{CASE_N_TITLE}} ({{CASE_DATE}}) | {{CASE_N_SHAPE}} | [{{CASE_N_SLUG}}.md]({{CASE_N_SLUG}}.md) |

## Cross-cutting lessons so far

These are the parts that generalize past any single case:

1. **When prod state and the reported behavior disagree, the gap is usually in what the
   client received.** The DB records what the server *would* answer, not what it *did*
   answer, and not whether the request even completed. Request logs are the only witness
   to that.
2. **"The user can't do X" has two very different causes** — X was blocked, or X was
   invisible. Confirm which before reading any more backend code. Layout is a legitimate
   suspect and is invisible to every server-side check.
3. **A user's own theory of the bug is data, not a diagnosis.** Both the reporter's and
   your own leading hypothesis can be plausible, mutually exclusive, and both wrong.
4. **Reproduce at the reporter's viewport, not yours.** A desktop check would have shown
   the feature working and closed the investigation with the wrong answer.
5. **Prefer the evidence source that can falsify, not just confirm.** Pick the query whose
   negative result forces you somewhere new.
