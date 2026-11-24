---
name: context-usage
description: Measure context-window usage for this session and its subagents from the transcript files. Use when checking the {{CONTEXT_BUDGET}} context budget, before delegating more work in a long session, or when a subagent may be near its limit.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Checking context window usage

Claude Code writes token usage for each reply to the session transcript:

    ~/.claude/projects/<working-dir-path-with-separators-as-dashes>/<session-id>.jsonl

For this project: `~/.claude/projects/{{TRANSCRIPT_PROJECT_DIR}}/`
when the session starts in `{{SESSION_START_DIR}}`; a session started in another directory gets its
own folder (list `~/.claude/projects/` to find it). The most recently modified `.jsonl` is the
current session.

Current context size = `input_tokens + cache_read_input_tokens + cache_creation_input_tokens`
from the last `usage` entry. Add `output_tokens` to include the last reply.

```sh
d=~/.claude/projects/{{TRANSCRIPT_PROJECT_DIR}}
f=$(ls -t "$d"/*.jsonl | head -1)
grep '"usage"' "$f" | tail -1 | python3 -c 'import sys,json; u=json.loads(sys.stdin.read())["message"]["usage"]; print(u["input_tokens"]+u.get("cache_read_input_tokens",0)+u.get("cache_creation_input_tokens",0))'
```

In-session alternatives: `/context` (breakdown) and `/cost` (session totals).

### Subagents

Each subagent has its own transcript under the parent session's folder:

    ~/.claude/projects/<project-dir>/<parent-session-id>/subagents/
      agent-<id>.jsonl       # per-reply usage, same fields as above
      agent-<id>.meta.json   # agent type, description, finished flag

Same formula applies. A fresh subagent starts at a baseline of its own system prompt and tools
(~{{SUBAGENT_BASELINE_TOKENS}} tokens); it does not inherit the parent conversation.

```sh
s=~/.claude/projects/{{TRANSCRIPT_PROJECT_DIR}}/<parent-session-id>/subagents
for f in "$s"/agent-*.jsonl; do echo "$f"; grep '"usage"' "$f" | tail -1 | python3 -c 'import sys,json; u=json.loads(sys.stdin.read())["message"]["usage"]; print(u["input_tokens"]+u.get("cache_read_input_tokens",0)+u.get("cache_creation_input_tokens",0))'; done
```
