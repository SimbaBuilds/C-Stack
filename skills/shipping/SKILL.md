---
name: shipping
description: The commit → push → merge → prod flow for {{REPO_NAME}}, including what "ship it" means, the pre-merge stray-file check, the frontend build gate, rebase-vs-merge-commit, verifying that a push actually deployed on {{FRONTEND_HOST}} / {{BACKEND_HOST}}, the shared-index staging rule, commit authorship when landing someone else's PR, and prod migration ship order. Use whenever the user says ship/commit/push/merge/deploy, or before landing a branch on {{DEFAULT_BRANCH}} or another person's PR.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Shipping (commit → push → merge → prod)

**"Ship it" includes prod mutations.** It authorizes `{{MIGRATE_PROD_CMD}} up` for the migrations the shipped work depends on — apply them without re-asking per file. Two limits stand: never sweep in another session's pending migration (confirm `{{MIGRATE_PROD_CMD}} status` lists only yours; if it doesn't, ask), and `{{IAC_APPLY_CMD}}` still needs its own OK. Prod mutations outside a ship — a one-off data fix, a value change — still require asking first, and still go through a migration.

- "Ship it" means implement, verify by driving the real flow, then before merging run `git diff --name-only origin/{{DEFAULT_BRANCH}}...HEAD` to catch stray/parallel-session files (esp. migrations); commit, push, merge to {{DEFAULT_BRANCH}}. With migrations: confirm `{{MIGRATE_PROD_CMD}} status` lists only your intended ones, then apply to prod — never sweep in another session's pending migration without confirming with the user.
- If the user just says "commit", that means commit only — **do not** push, merge, or run the rest of the shipping flow.
- Shipping someone else's PR: commit under this repo's git identity and credit them with a
  `Co-Authored-By:` trailer. **Don't** pass `--author`. Some deploy hosts attribute a deployment to
  the commit author and refuse to build when that author isn't a member of the hosting team —
  often silently, so it reads as a stuck deploy. Trailers don't affect attribution, so credit survives.
  - {{BLOCKED_DEPLOY_RECOVERY}} (e.g. trigger a deploy via the host's API pinned to the sha, which is
    attributed to the token owner; a dashboard redeploy may reuse the commit's attribution and block
    again; rewriting history needs a force-push.)
- Before shipping a frontend change, run `{{FRONTEND_BUILD_CMD}}` in the affected app and check the exit code — a dev server may compile code that the production build's typecheck rejects, and piping a typechecker through `grep` hides failures.
- Land branches on {{DEFAULT_BRANCH}} via rebase/fast-forward rather than a merge commit — for readable, bisectable history.
- **A push is not a deploy. Verify it.** If the host decides per app whether to build (e.g. an "ignored build step" that diffs changed paths), a wrong decision can skip the build **silently** — no error, no notification, the app keeps serving its old bundle while its code sits on {{DEFAULT_BRANCH}}. The failure is invisible, so check rather than assume:

  ```bash
  scripts/{{VERIFY_DEPLOY_SCRIPT}} snapshot      # BEFORE pushing (records HEAD + changed apps)
  git push origin {{DEFAULT_BRANCH}}
  scripts/{{VERIFY_DEPLOY_SCRIPT}} wait          # polls until every changed app deploys that commit
  ```

  Always run `wait` in the background — it polls for minutes and blocks the
  conversation otherwise. Report the result when the completion notification arrives; **don't**
  call the ship done until it does.

  How each target is checked (fill in for your stack):
  - Frontends: {{FRONTEND_DEPLOY_CHECK}} (e.g. what the host reports back to the code host for the
    snapshotted commit — a production deployment record means it deployed; a "skipped/canceled by
    ignored build step" status means `NOT DEPLOYED`. Beware: a staging or preview build of the same
    commit may post a "completed" status under the same context, so commit statuses alone don't prove production.)
  - Backend: compare the commit reported by `{{BACKEND_HEALTH_ENDPOINT}}` to your pushed sha.
  - Also: `status [<sha>]` (one-shot, defaults to `origin/{{DEFAULT_BRANCH}}`; SKIPPED is expected for apps that commit didn't touch), and `expect <app> "<string>"` to assert prod serves specific content.

  Limits: if the backend can't report its commit and the check falls back to a weaker fingerprint
  (e.g. a hash of the API schema, which a logic-only deploy doesn't move), report `INCONCLUSIVE`
  rather than failure. A frontend that times out with no host status at all usually means a blocked
  deploy — see the commit-author bullet above. For client-rendered copy, a negative from `expect` is
  not proof of a stale deploy — lazily-loaded chunks are invisible to it, so confirm in a browser.
- Know your branch-protection output. {{BRANCH_PROTECTION_NOTE}} (e.g. a ruleset whose bypass lets
  maintainers push while still printing a "cannot update this protected ref" line — expected, not a
  rejection). Read the push output, not the remote line: a success shows `<old>..<new> HEAD -> {{DEFAULT_BRANCH}}`
  with no `!` marker. A genuine block shows `! [remote rejected]` and leaves `origin/{{DEFAULT_BRANCH}}` where it was, so
  when in doubt `git fetch origin` and compare `git rev-parse origin/{{DEFAULT_BRANCH}}` to your `HEAD`.
- `{{CI_GOTCHAS_WORKFLOW}}` runs `scripts/{{CI_GOTCHAS_SCRIPT}}` (banned code patterns) on every PR and push to `{{DEFAULT_BRANCH}}`; run it locally before pushing.
- The schema CI workflow is `{{SCHEMA_CI_WORKFLOW}}` (e.g. generated enums/types, and read-only role
  grants vs. a manifest). It runs on PRs and on pushes to `{{DEFAULT_BRANCH}}` that touch
  `{{MIGRATIONS_DIR}}/**`, the manifest, or a generated file.
  - Before pushing such a change, run `scripts/{{DB_CHECKS_SCRIPT}}`. It is the exact set of checks CI
    runs, against the local {{DB_ENGINE}}, so apply the migration locally first.
  - Landing a PR: read the PR's checks first (e.g. `gh pr checks <n>`). A failing check on the PR is a finding.
  - The deploy verifier knows nothing about this workflow — a green `wait` is **not** a green CI
    run, so confirm the {{CI_PROVIDER}} run after the push.
- Deploy verification ends at `{{VERIFY_DEPLOY_SCRIPT}}`. **Do not** log into a prod account or drive a real
  prod flow to confirm a fix unless the user asks for it.
- **Don't** leave files staged in the shared {{DEFAULT_BRANCH}} checkout. The index is shared state: a parallel
  session running `git commit` will sweep in whatever you have staged. Stage and commit in one
  step (`git commit <paths>` or `git add … && git commit` back-to-back), or work in a worktree.
- Migration ship order (default — push-to-{{DEFAULT_BRANCH}}-first, so plain `{{MIGRATE_PROD_CMD}} up` always passes its preflight and there's no per-time break-glass decision):
  1. If app code depends on the new schema: push the migration alone to `{{DEFAULT_BRANCH}}` → `{{MIGRATE_PROD_CMD}} up` → then push the dependent code (keeps schema ahead of the code that reads it, avoiding a deploy race). "Alone" still includes the migration's generated outputs (generated types, manifest + grants migration), so that commit passes CI on its own.
  2. If nothing depends on it (or no code change, e.g. a seed row): push everything to `{{DEFAULT_BRANCH}}` → `{{MIGRATE_PROD_CMD}} up`.
  Always plain `up`. `{{MIGRATE_UNMERGED_OVERRIDE}}` (applying unmerged migrations) is break-glass only (e.g. an urgent hotfix you can't push first) and needs explicit user OK.
- **Tear the worktree down once the ship is verified** — it is the last step, not an optional one.
  A shipped worktree is finished work still holding a branch checkout, installed dependencies, and
  possibly a slot's ports and {{E2E_TOOL}} instance. Left behind they accumulate, and a stale
  worktree still on a merged branch is the kind of thing a later session picks up and edits.
  ```bash
  scripts/{{AGENT_SLOT_SCRIPT}} down <slot>   # if a slot was attached (frees ports + browser)
  git worktree remove <path>                 # --force if it holds untracked build artifacts
  git branch -d <branch>                     # merged, so -d refuses if it is not
  git worktree list                          # confirm it is gone
  ```
  Only tear down worktrees belonging to **your** work. `git worktree list` shows every session's;
  another terminal's worktree on another branch is not yours to remove.
