This repo is Software Engineer Cameron Hightower's stack for agentic development. A version of it will steer AI agents and software development workflows in all of his projects. 

Claude Code auto loads AGENTS.md when CLAUDE.md is not present a.o Fall 2026. /skills need to go in .agents/skills. .agents/skills are not autoloaded in claude code. .agents/skills is SSOT and should be symlinked with .claude/skills which is auto loaded.

Ensure agents.md auto loads (agents.md will not autoload if claude.md is present as sibling or in any parent)
⏺ Update(~/.claude-work/settings.json)                                                                                                                                                                              
"pluginConfigs":                                      
"cc-plugin-agents-md@builtin":                             
"options": { "instructionFiles": "claude-md-and-agents-md" }
```

Claude Code config:
auto-compact off - never compact or /clear without first branching
idle-compaction off
configure status line to show session context - output quality falls off. around 400k tokens


Commands:
- always /rename for easy reaccess

Initial repo setup:
- configure above
- move AGENTSdotmd_template.md to AGENTS.md
- delete root skills dir