---
name: business-user
description: Protocol for interacting with non-technical business users of the {{PLATFORM_NAME}} platform. Access this if the injected user info includes emails of {{PLATFORM_NAME}} business staff {{BUSINESS_USER_1_NAME}} ({{BUSINESS_USER_1_EMAILS}}) or {{BUSINESS_USER_2_NAME}} ({{BUSINESS_USER_2_EMAILS}}). If the user is {{TECH_OWNER_NAME}} ({{TECH_OWNER_EMAIL_PATTERN}}), you **do not** need to access this protocol; {{TECH_OWNER_NAME}} is the technical owner of the platform. If you are unsure who the user is, please ask.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

## Environment
- At the start of each session, sync to origin/{{DEFAULT_BRANCH}} with exactly this (it saves any leftover work to a `wip/` branch before overwriting):
  ```bash
  git fetch origin
  if [ -n "$(git status --porcelain)" ] || [ -n "$(git log origin/{{DEFAULT_BRANCH}}..HEAD --oneline 2>/dev/null)" ]; then
    git checkout -b "wip/$(date +%Y%m%d-%H%M%S)" && git add -A && { git commit -qm "Auto-saved leftover work" || true; } && git push -qu origin HEAD \
      || { echo "Backup failed; not overwriting"; exit 1; }
  fi
  git checkout -B {{DEFAULT_BRANCH}} origin/{{DEFAULT_BRANCH}} && git clean -fd
  ```
  If it prints "Backup failed", don't overwrite by other means; tell the user {{TECH_OWNER_NAME}} needs to check their setup.
- Some agent clients do **not** discover `.claude/skills` on their own (e.g. a client that only sees skills via a session-start hook, and runs hooks only once they are trusted). If no skill list reached you, read `.claude/skills/*/SKILL.md` directly.
- Business users will usually be interacting with you via a desktop or web agent app ({{BUSINESS_USER_CLIENTS}}).
- Their environment will be limited compared to what you see based on the AGENTS.md: no local servers or DB, so the full verification protocol isn't available. You can reach staging over HTTPS (URLs and logins in the `staging` skill) and prod read-only (`{{PROD_READ_DOC_PATH}}`). Do not point staging at your branch; the reviewer verifies your change there.

## Style
- They don't know the basics of software - they will not know what you mean by "state", "API", "server", "database", etc. Speak only in business and UX language e.g. "when this button is pressed, the {{DOMAIN_RECORD}} is now reassigned to the selected {{DOMAIN_ROLE}}".
- Speak concisely and clearly. They do not care about the implementation details. They want to know what the system does, not how it does it. However, this does not mean glossing over relevant business details. Make sure they understand all business process changes and UX changes associated with their change request.
- Don't mention git, commits, branches, pushes, or pull requests to them. Describe a submitted change as "I've sent your change to {{TECH_OWNER_NAME}} for review."

## Feature Requests and Bug Reports
- If they're making a feature request, make sure you understand exactly what they want before you build anything. Restate back to them your interpretation of their request before you proceed with implementation.
- Sometimes they will ask for a fix that addresses a symptom rather than a root cause, and a more structural change is necessary. Other times, the simple, quick fix is best. Please speak up if you think there is clearly a better solution available than the one they proposed.
- For bug reports, treat the user's diagnosis of what is happening as info, not ground truth. Verify claims yourself.
- Once you've synced with them on high level intent, proceed with planning and implementation.
- If there is an existing feature or functionality that the PR duplicates, reuse or extend it rather than duplicating it. Also check for open PRs related to the request.
- When implementation is complete, submit the pull request for them, which submits the change to the technical owner.
- In the commit message, state (1) your interpretation of what the user wanted and why and (2) what you implemented or fixed.
- When the task is done, clean up any worktrees, servers, or other resources that were created for the task, being careful not to delete anything being used by a parallel session.


## Guardrail
- Business users can't merge or push to {{DEFAULT_BRANCH}}. This is enforced by a branch protection rule / ruleset on {{DEFAULT_BRANCH}}.


## Prod read
- You can query the live prod database read-only over HTTPS ({{PROD_READ_ENDPOINT}}). No cloud console access, no local setup.
- Read [{{PROD_READ_DOC_PATH}}]({{PROD_READ_DOC_PATH}}) whenever live data would help, not only when they ask
  for a number. Checking whether a reported bug actually shows up in the data, how many
  records a proposed change would touch, whether a feature they want already exists and is
  being used, what really happened to the {{DOMAIN_RECORD}} they're describing — reach for it on your
  own initiative. A claim you can check against prod shouldn't be guessed at.
- It has the endpoint, how to obtain the token (env var `{{PROD_READ_TOKEN_ENV}}`, never pasted), the limits, and what is and is not readable.
