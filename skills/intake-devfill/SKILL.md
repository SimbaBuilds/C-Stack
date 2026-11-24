---
name: intake-devfill
description: Auto-fill a multi-step form wizard ({{WIZARD_NAME}}) or quiz in {{PLATFORM_NAME}} with a fully valid payload so a tester or {{E2E_TOOL}} can click straight through to submit. Use when testing or driving any {{WIZARD_NAME}} flow — {{APP_1}} {{WIZARD_ROUTE_APP_1}}, {{APP_2}} {{WIZARD_ROUTE_APP_2}}, ... — or the {{QUIZ_NAME}}, and you want to skip hand-entering every step, or need a specific scenario ({{SCENARIO_PARAMS}}) reproducible from one URL.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Wizard dev-fill (`?devfill=1`)

Append `?devfill=1` to any wizard URL to seed a fully valid `{{WIZARD_DATA_TYPE}}`
so every step passes its step-complete validator (`{{STEP_COMPLETE_FN}}`) and you can click straight through to Submit.

**Gates (both required):**
- A build-mode check (e.g. `NODE_ENV=development`) — hard fail-safe; only the local dev server sets it, so devfill can never fire in a prod/preview build.
- `{{DEVFILL_ENV_FLAG}}=true` in the local env file (`{{LOCAL_ENV_FILE}}`) — the local on/off toggle. Omit/unset to disable.

Example: `{{LOCAL_FRONTEND_URL_APP_1}}{{WIZARD_ROUTE_APP_1}}?devfill=1`

## {{APP_1}} wizard

Fill logic: `{{APP_1_DEVFILL_PATH}}` (`{{DEVFILL_FN}}()` / `{{DEVFILL_FROM_QUERY_FN}}()`).

Configure the seed from the URL so a scenario is reproducible in one link / {{E2E_TOOL}} nav (all optional, layered on top of the base fill):

- `&{{PARAM_1}}=<value>` — {{PARAM_1_FIELD}} (e.g. a residence/region field)
- `&{{PARAM_2}}=<value>` — {{PARAM_2_FIELD}}; drives any conditional step (e.g. a step shown only for one answer)
- `&{{PARAM_N}}=a,b` — comma-separated multi-select ids ({{PARAM_N_FIELD}})

When a selection implies extra required steps, the fill should auto-seed those steps' data (with a sensible default) so they validate too.

A one-link scenario that clicks straight through to the final confirmation screen:
`?devfill=1&{{PARAM_1}}=<value>&{{PARAM_N}}=<value>`

### Verification steps are not seeded, on purpose

Devfill leaves any contact/identity verification block empty, so the wizard's verification step still needs
manual clicks (e.g. **Send code**, then a fixed dev code `{{DEV_VERIFICATION_CODE}}`). That is the intended behavior — do not
"fix" it by seeding the block. If the submit endpoint re-derives verification server-side before any
side effect (e.g. a charge), a faked client-side block just fails at submit instead of clicking through.

## {{APP_2}} wizard mirror

Fill logic: `{{APP_2_DEVFILL_PATH}}`, used on `{{WIZARD_ROUTE_APP_2}}`.

Document which params apply in each mirror. If a mirror lacks a step (e.g. no multi-select step), the
corresponding params are **no-ops** there — say so explicitly.

If the page needs a real server-side record id plus a session token held in client session storage, a
cold deep-link in a fresh tab will bounce to the start of the funnel — walk the funnel in ONE tab
(`{{FUNNEL_START_ROUTE}}?devfill=1` → ... → wizard) and the deep-link params still work from there:
`{{LOCAL_FRONTEND_URL_APP_2}}{{WIZARD_ROUTE_APP_2}}?{{RECORD_ID_PARAM}}=<id>&devfill=1&{{PARAM_1}}=<value>`

Keep the mirrored `devFill` files in sync when either wizard's step/validation shape changes.

## Quizzes / data-driven forms

Separate from the wizards above: data-driven (DB-loaded) quizzes have their own dev-fill. Same two gates + `?devfill=1`.

Fill logic: `{{QUIZ_DEVFILL_PATH}}` in each app that has the quiz (keep in sync). `{{QUIZ_DEVFILL_FN}}(sections, opts)` walks the loaded sections and produces a valid, eligibility-friendly answer per visible question (curated preferred values keyed by question id + a type-based fallback for unknown questions).

- `&{{PARAM_2}}=<value>` — exercises the conditional questions. Document the default.
- Note any optional fields the fill leaves blank and confirm they still validate.

If page context isn't persisted across a hard nav, **start the flow with the param** and let the
landing → verify → quiz redirects carry it (forward the query suffix via a helper such as `{{DEVFILL_SUFFIX_FN}}()`):

- {{APP_1}}: `{{LOCAL_FRONTEND_URL_APP_1}}{{QUIZ_START_ROUTE_APP_1}}?devfill=1` (dev code `{{DEV_VERIFICATION_CODE}}`).
- {{APP_N}}: `{{LOCAL_FRONTEND_URL_APP_N}}{{QUIZ_START_ROUTE_APP_N}}?devfill=1`.

- {{DEVFILL_PREREQ}} (e.g. a local feature flag or record setting that must be enabled for the flow to load).
