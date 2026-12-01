---
name: team-pr-review
description: For any DSI project (Cameron's employer as of November 2026). The team's required process for shipping any code change — draft PR on a branch, verify, run one local code review, triage findings by severity and likelihood, fix the medium/high likely issues, push, then mark the PR ready for review. Use whenever you are making a change in a repo where this team process applies, before opening, updating, or marking a PR ready. Only necessary post-production; pre-production work can go straight to merge after verification and green CI.
---

# Team PR review process

Every change follows these steps in order. Don't skip the self-review or mark the PR ready early.

**Exception: pre-production apps.** The process doesn't apply to an app that isn't in production yet:
its PRs merge after the repo's normal verification and green CI, without the draft, self-review and
triage steps. The repo's AGENTS.md or this skill's copy records which apps are pre-production; the
process applies once the app goes live, and the owner says when.

1. **Branch and draft PR.** Create a branch, make the change, run your normal verification
   protocol (tests, build, manual checks from the repo's AGENTS.md / testing skill), push, and
   open the PR as a **draft**.
2. **Run code review once, locally**, on the branch's diff (e.g. `/code-review`). Once is enough;
   don't loop it.
3. **Triage the findings.** Organize them by **severity** (high / medium / low) and **likelihood**
   (likely / plausible / unlikely) of actually occurring.
4. **Fix the medium- and high-severity findings that are likely.** Re-verify after the fixes.
   Low-severity or unlikely findings: don't fix by default; note them in the PR description if
   they're worth a reviewer's attention.
5. **Push** the fixes.
6. **Mark the draft PR ready for review.**

## PR description
Include what changed and why, how it was verified, and a short summary of the review triage
(what was fixed, what was deliberately left and why).
