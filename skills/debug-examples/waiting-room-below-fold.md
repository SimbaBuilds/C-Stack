# Case-study template: debugging investigation write-up

Copy this file to `debug-examples/<short-slug>.md` for each new case and add a row to the case index
in [SKILL.md](SKILL.md). Keep cases for the **method**, not the fix: record the false starts, because
that is where the reusable judgment lives. Scrub every case — no customer, clinic, or person names,
no emails/phones, no hostnames, service/resource IDs, commit SHAs, or real data rows.

(The filename is historical; the illustrative example at the bottom is a scrubbed version of the
case that produced it.)

---

## Template

```markdown
# Case: "{{REPORT_QUOTE}}" ({{CASE_DATE}})

**Reported by:** {{REPORTER_ROLE}} via {{REPORT_CHANNEL}}   <!-- a role, never a name -->
**Report as received:** {{REPORT_SUMMARY}}
**Actual cause (one sentence):** {{ACTUAL_CAUSE}}
**Outcome:** {{FIX_SUMMARY}}   <!-- describe the change; no SHAs/PR numbers -->

## Why this one is worth keeping
{{WHY_KEEP}}   <!-- what made it hard: which signals lied, or were right but blind -->

## 1. The report
- What the reporter saw, in their words, and what they *believed* the cause was.
- The gate(s): list every condition in code that controls the behavior. Knowing the
  full set makes the investigation finite.
- The anomaly in the data that the report actually has to explain (often a timestamp
  or sequence that reads as behavior, not the complaint text).

## 2. Hypotheses tried, and why each was wrong
| # | Hypothesis | Who held it | Evidence checked | Why it was wrong |
|---|---|---|---|---|
| 1 | {{HYPOTHESIS_1}} | reporter / us | {{EVIDENCE_1}} | {{WHY_WRONG_1}} |
| 2 | {{HYPOTHESIS_2}} | reporter / us | {{EVIDENCE_2}} | {{WHY_WRONG_2}} |

For each: note whether the evidence source *could* have falsified it. A source that can
only confirm (e.g. the DB, for something that is never persisted) cannot settle it.

## 3. The evidence source that settled it
- Source: {{EVIDENCE_SOURCE}} (e.g. request logs on {{BACKEND_HOST}}, driving the real UI
  at the reporter's device/viewport, a prod read via {{PROD_READ_ENDPOINT}})
- Query/filter that worked (and any that silently returned nothing):
  {{EVIDENCE_QUERY_NOTES}}
- What it showed, and the incidental detail that reframed the question.

## 4. The fix
- Change: {{FIX_DETAIL}}
- How it was verified (environment, viewport/device, every relevant state):
  {{VERIFICATION}}
- Follow-ups / still open: {{OPEN_ITEMS}}

## 5. Lesson
1. {{LESSON_1}}   <!-- phrased so it applies past this codebase -->
2. {{LESSON_2}}
If a lesson generalizes, promote it to "Cross-cutting lessons" in SKILL.md.
```

---

## Illustrative example (scrubbed)

# Case: "Customers don't have the Join Now option" ({{CASE_DATE}})

**Reported by:** an operations coordinator via {{SMS_PROVIDER}}, relaying an end user.
**Report as received:** the user had no "join now" option in {{APP_1}}, only "schedule for later",
even though a staff member was on shift.
**Actual cause:** nothing was broken. The join card was rendered and enabled; on the user's phone it
sat ~100px below the fold, under a card and a step header that both said "Schedule".
**Outcome:** render the actionable option first (order follows availability); retitle the step.

### 1. The report
- Reporter's theory: a leftover config block on instant joins.
- Gates (exactly two): a `weekend_scheduled_only`-style config flag, and an availability endpoint
  that returns `true` iff any staff member is on shift.
- Anomaly: one record created at T and scheduled for T+20 min — someone who wanted "now" and
  couldn't find it. That, not the complaint text, was the thing to explain.

### 2. Hypotheses tried, and why each was wrong
| # | Hypothesis | Who held it | Evidence checked | Why it was wrong |
|---|---|---|---|---|
| 1 | Config flag still blocking | reporter | prod config read | Flag was `false`. |
| 2 | Availability call errored (e.g. rate-limit 429) and the client's `catch` rendered it as "nobody on shift" | us (leading) | — DB can't see it: the result is computed per request and never persisted | Request log showed `200`, available `true`. |

Also checked: prod actually had the latest version of the on-shift DB function (an unapplied
migration would have produced the same symptom). It did.

### 3. The evidence source that settled it
- Source: the backend host's request logs, filtered by a text match on the endpoint name (a `path`
  filter silently returned nothing).
- Showed: `200 OK` ⇒ card enabled the whole time. Both hypotheses dead.
- Incidental detail: the **User-Agent was an iPhone**, with ~30 s between "checked availability"
  and "gave up and scheduled". That reframed *why was it disabled* into *why didn't they see it* —
  a layout question.
- Confirmed by driving the real flow at the reporter's viewport (390×664): join card top edge 94px
  below the fold; the visible card and the step title both read "Schedule".

### 4. The fix
- Cards stack in DOM order on mobile, so render `canJoinNow ? [join, schedule] : [schedule, join]`,
  with one `canJoinNow` value driving both `disabled` and the order so they can't drift.
- Retitled the step to name both options; removed a header block to reclaim vertical space.
- Verified at 390×664 in both states (unavailable forced by stubbing the response in-page).
- Sequel found: booking min-notice (15 min) equals the join window (15 min), and 5-min slot rounding
  pushes the soonest slot just past it — a deterministic 0–5 min lockout. Constraint to enforce:
  `join_window > min_notice + slot_interval`. Also open: the error-swallowing `catch` wants a retry
  and a distinct error state.

### 5. Lesson
1. When prod state and reported behavior disagree, the gap is in what the client received — reach
   for request logs, not more DB queries.
2. "Can't do X" = blocked *or* invisible. Settle which before reading more backend code.
3. Reproduce at the reporter's viewport; treat the User-Agent as a test parameter.
4. Read timestamps as behavior. Two individually reasonable constants can be jointly broken.
