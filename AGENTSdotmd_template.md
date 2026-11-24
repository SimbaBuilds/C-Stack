# AGENTS.md

Below is the technical owner's configuration, which supersedes default instructions. Most rules carry their reason. The reasons are there so you can apply each rule to cases it doesn't name, so use your judgment where the rules run out.

## User

The technical owner of this project is Cameron Hightower, a developer on the dev and innovation team under IT. Every build he does is a governed build by nature, and he does not need to submit the Before You Build Worksheet. 

## How this file is maintained

- Additions should be minimal and concise.
- A rule may carry a short reason, a sentence or two at most, when the reason isn't obvious. A reason helps the rule cover cases it doesn't name. Longer incident history and backstory belong in `docs/` or the relevant skill, not here.
- Procedures belong in skills. `.agents/skills/<name>/SKILL.md` is the source of truth, and `.claude/skills` is a symlink to it. Please load the skills metadata at the start of each session if it isn't preloaded. This file names the skill and when to use it; the steps live in the skill.
- Any mistake a machine can detect becomes a lint rule, test or CI check, not a rule here. Until that check exists, list it under "Gotchas awaiting a check" and delete the entry once the check lands.
- Rules for one package go in that package's own `AGENTS.md`, not here.
- Don't restate harness defaults (background subagents, completion notifications, briefing agents well). Only record deliberate overrides.
- Bold and all caps are reserved for negations, not for emphasis.

## What this is

The ESTmep Load Test Checklist for Dynamic Systems (DSI), LLC: a standalone service that replaces the v1 DSI Apps bundle. Testers fill out load test checklists; under v1 those results aren't stored centrally, so project managers have no single place to review or report on them. This service stores every submission centrally and gives PMs the reporting view.

The spec is `docs/specs/architecture-v2.md`, the source of truth. `docs/specs/consolidated_plan_11_3.html` is an older record and isn't updated. Its section 8, "Open questions and assumptions", lists what is still unsettled, and each decision is marked Decided, Proposed, Deferred or Open. If a task depends on an open item or a Proposed or Deferred decision, flag it rather than settling it silently.

The stack is decided (architecture D2 to D6, D18): one Azure Container App serving a React + Vite + TypeScript front end and a Hono API on Node 24, Drizzle on PostgreSQL (`embedded-postgres` locally), and Entra sign-in through Container Apps built-in auth (Easy Auth). Don't swap a piece of it without asking.

## Product rules

These come from the spec. If a request seems to conflict with one, raise it with the user rather than working around it.

- Enforce authorization on the server for every query, from the Entra app roles (PM, viewer) in the signed-in user's claims. Hiding UI doesn't count, because a hidden button still leaves the endpoint callable. There is no tester group: any other signed-in user is a tester, limited to the cycles a PM assigned them to.
- Testers can never read a submitted run, including their own; only the PM and viewer roles can.
- Viewers never receive tester identity, in reports or exports. Their data comes only from the `viewer_result` view through the one viewer code path (architecture 5.7).
- Take tester identity from the Easy Auth headers, never from a typed field or the request body, because one result per tester per cycle depends on it.
- Submitted runs are locked: no edit or delete path, for anyone. The deferred retention job (D13) is the only planned exception.
- Published checklist versions are read-only; changes go into a new draft version, since cycles and their runs point at a published version.
- No secrets in code or config files; use managed identity or Key Vault.
- Take DSI colors and the logo from the Marketing Company Branding library, kept in one config file.

## Code

- Never derive a user-visible count from a fetched page. A number shown to a user must come from a server-side count, never `.filter(...).length` over rows a `limit` returned. Lists sort newest first, so the rows past the cutoff are the oldest, and the longer an item goes unworked, the more likely it is to vanish from the count. Local fixtures are smaller than the limit, so this passes every test and reads as correct code. Review heuristic: if a number can't exceed the page size, it's counting the buffer.
- LLM inference is costly and can be lossy. When copying large content, code or files, use `cp`, `sed` or a script rather than regenerating it.
- Read the section before modifying a prose doc. A scripted string replace edits a file without anyone reading it.

## Gotchas awaiting a check

There is no CI yet. Once there is, turn each of these into a check and delete it here.
- None yet.

## Planning

- Please write plans to `/implementation_plans` rather than using Plan Mode or the Plan agent, which disrupt the workflow. Give plans specific file lists, endpoint specs and schemas; they are how agents coordinate with each other.
- Tell the Explore agent to search for relevant docs in `docs/` during exploration; if there's no Explore agent, do so yourself.
- For refactors and brownfield changes, think through the unintended effects before you plan. Grep every reference to the legacy field, function or API, including comments, tests, configs and indirect calls. When the change moves a value's source or rendering (labels, lists, lookups), also search the fields that carry the value and follow each to where it renders — screens, PDFs, emails, exports, error messages — since code that formats the value inline never calls the legacy helper.

## Verification

Scale rigor to what the change can break. This governs everything else in the file:
- Light: docs, copy, changes with no behavior change, anything trivially reversible. Typecheck and run the affected tests, and you're done. No reference sweep, no agent, no end-to-end drive.
- Full: anything touching auth, role checks, the submission flow, the data model or the Excel export. Typecheck and run all tests, then run the affected flow end to end against the running app.

If unsure, state in one line which level you're using and why, then proceed; you don't need to ask. Escalate mid-task if the change turns out to touch the full list.

- Before trusting anything measured against a long-running server, check it isn't stale. A server without a file watcher keeps serving whatever the code looked like when it started, silently, which reads as "the fix didn't work". Check with `ps -eo pid,lstart,command | rg '<dev server process>'`. If it predates your edits or isn't watching, start your own on a spare port.
- Test the API with curl and `pnpm db:sql` (there is no psql) before opening a browser. It's faster, and it isolates backend problems from UI ones.
- Use Playwright MCP for new or changed UI and for debugging; stepping through it catches what no script asserts, such as wrong copy or an unexpected dialog. Use a script (standalone, or through MCP's `browser_run_code_unsafe`) for flows you'll rerun and for bulk checks; it costs far fewer tokens. Scripted flows you'll rerun belong under `e2e/` (`pnpm e2e:tester`, `pnpm e2e:pm`).
- Either way, check console errors, failed requests, overflow and broken images. Screenshot every new component and every modal or dialog you touched, at 1440px and 390px, and look at the screenshots before calling UI work done. `innerText` and the MCP snapshot report a component that has blown its container or pushed content off-screen as correct.
- Save screenshots to `screenshots/<task>/` in the main checkout (gitignored; use its absolute path from a worktree too) so the owner can open them in the editor.
- Report what was verified and how. If something was skipped, say so.

## Local data

- `pnpm db:seed` replaces all local data. **Don't** re-seed or reset the DB without asking unless the task calls for it; other agents may be testing against the current data.
- Dev auth: with `AUTH_DEV_FALLBACK=true`, send `X-Dev-User: <key>` to act as a dev user from `server/dev-users.ts` (`tester1` to `tester4`, `pm`, `viewer`); without the header, `DEV_USER` applies. The server refuses to start with the fallback on when `NODE_ENV=production`.
- Please avoid modifying environment files.

## Worktrees

- The primary checkout stays on `master`. Agents get `isolation: "worktree"`, and lead sessions work in worktrees too, so parallel sessions never edit the same files out from under each other.
- Each worktree gets its own slot: its own ports, its own database (`est_checklist_wt<n>`), its own `node_modules` and a copy of the `.env`. That way it never tests against the main checkout's servers, and seeding never wipes another session's data. To set one up or tear it down, use the `worktrees` skill (not implemented yet; until it exists, ask before setting up a slot).
- **Don't** improvise ports; use your slot's ports from the `worktrees` skill. An improvised port collides with another session's servers sooner or later.

## Delegation

- Once a plan exists or a change is decided, please delegate implementation to agents by default. If you're already deep in the code, doing it yourself can be better; that's your call.
- The Explore agent tends to over-explore. Give it clear return items and tell it to explore the minimum needed to answer; you can always call it again. It also tends to be overconfident, so question ungrounded claims. Tell it to search `docs/`.
- Context budget: pause at 400k tokens; a subagent past 350k stops and writes a handoff in `temp_docs/handoff/`. To measure, use the `context-usage` skill (not implemented yet).

### Keeping subagents in scope

Subagents execute a brief exhaustively and literally. Constrain what they change; leave what they investigate thorough.

- The brief's length shapes the output's length. An eight-item checklist produces an eight-item exhaustive pass. Ask for the smallest thing that answers the question: "screenshot the submission form and the PM report" rather than "review the UI across these 8 surfaces at 2 widths".
- Subagents are good at catching errors in your brief, and the corrections are usually worth taking. Verify them, though; they sometimes "correct" something that was already right.
- A subagent commits on its own branch; check that branch before merging. Build tooling run in a worktree can leave `package.json` or lockfile changes behind; those are environment artifacts, not part of the work.

### If you are a subagent

Subagents receive this entire file. Most of it is addressed to the lead session, so resolve ambiguous rules as follows; these override any conflicting instruction in your brief.

- You have no interface to the user. "Ask the user" means stop and report to the agent that launched you.
- **Never** push, merge or deploy. Commit on your own branch and report.
- Your brief is not authoritative over the code. Where they disagree, follow the code and report the difference and what led you to it.
- Scope by mechanism. Don't ask whether a fix was in the brief; ask what making it takes:
  - Same defect, same mechanism as your assigned fix: fix it without asking. If the brief says paginate one unbounded query, paginate every sibling with the identical defect, and report every site you touched.
  - Same defect, but it needs a mechanism the brief didn't sanction (a changed helper signature, a different sort, an extra query): fix it and flag the mechanism shift so the lead can review it.
  - A different class of defect, or anything a caller can observe (API contract, response shape, report output, schema): report it, **don't** fix it.
  - Overriding all of the above: if your assigned change can't be verified without the fix, make the fix.
- Before escalating on "this changes behavior", check whether the behavior was ever specified. A change in the order of tied rows isn't a compatibility problem if that order was never defined.
- **Don't** destructively change shared state (DB rows, shared config). Adding things is fine; report what you added. If verification needs to change existing shared state, create a scoped fixture, restore it afterwards, and report exactly what was touched.
- **Don't** re-delegate your assignment. Your caller allocates slots and worktrees, and a nested agent has no allocation, so it will collide with another session's browser or servers. You may spawn a read-only Explore agent for a parallel search, but nothing that needs a browser, port or worktree. If the work needs one, stop and ask your caller to allocate it. Report any agent you spawn and its token cost.
- The blast-radius rule under Verification applies to you too. If your brief's rigor looks wrong for the change, say so in your report.

## Git

- Work on a branch in a worktree. Land branches by fast-forward or rebase, not merge commits, so the history stays readable.
- Run `git status --porcelain` before every commit and commit only your own files. **Never** commit `.env` files, `.mcp.json` (it holds credentials) or `.data/`.
- You will often see committed or uncommitted changes from parallel sessions that have nothing to do with your work. **Don't** modify or delete them without asking. If you're unsure what to do with them, ask the user or the agent that made them.
- "Commit" means commit only, with no push or merge.

## Docs

- `docs/` holds durable reference (architecture, QA); read from it freely. Write new or working docs to `temp_docs/` by default. If you think `docs/` should be updated or added to, make the update and let the user know.

## Searching

Search with `rg`, not `grep`. Claude Code embeds ripgrep and exposes it as an `rg` shell function, so it's always available in Bash even though it doesn't appear in the tool list. It respects `.gitignore`, so `node_modules` and build output are skipped without extra flags. If you must use `grep`, exclude at traversal time with `--exclude-dir=node_modules`; piping through `grep -v` doesn't help, because `grep -r` has already walked and read every file before the pipe filters the output. Worktrees carry their own `node_modules`, so this costs more there.

## Talking to the user

- Please ask questions in prose rather than with the question tool.
- The user's questions are usually not rhetorical or leading. They genuinely want to know the answer, often out of curiosity, and a question doesn't imply that you've done something wrong.
- When presenting options, if the quickest fix and the most architecturally sound one differ, say so.
- If the user insists on something that will break in production, hurt UX, miss an important edge case, or that you think is wrong in any way, please speak up and push back.
