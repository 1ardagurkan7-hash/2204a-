# Skill: `prompt-optimizer`

[![License: MIT](https://img.shields.io/github/license/drobinetm/agent-toolkit)](../../LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Focus](https://img.shields.io/badge/focus-prompt%20engineering-blue)](#)

Creates, optimizes, diagnoses and fixes prompts and system prompts for any AI model (Claude, GPT, Gemini, Mistral, local models). It treats the prompt as an engineering artifact and works through six levers: specificity, context, examples, constraints, output format and role.

## Install

With the [`skills` CLI](https://github.com/vercel-labs/skills) (any supported agent):

```bash
npx skills add drobinetm/agent-toolkit --skill prompt-optimizer -a claude-code   # this project
npx skills add drobinetm/agent-toolkit --skill prompt-optimizer -g -a codex      # global, Codex
```

Or copy the folder to the directory your agent scans:

| Agent | Project | Global |
|-------|---------|--------|
| Claude Code | `.claude/skills/prompt-optimizer/` | `~/.claude/skills/prompt-optimizer/` |
| Codex | `.agents/skills/prompt-optimizer/` | `~/.agents/skills/prompt-optimizer/` |
| Gemini CLI | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` |
| GitHub Copilot | `.github/skills/` or `.agents/skills/` | `~/.copilot/skills/` or `~/.agents/skills/` |
| Cursor | `.cursor/skills/` or `.agents/skills/` | `~/.cursor/skills/` or `~/.agents/skills/` |
| OpenCode | `.opencode/skills/` or `.agents/skills/` | `~/.config/opencode/skills/` or `~/.agents/skills/` |

Manual install for Claude Code, from a clone of this repository:

```bash
cp -r skills/prompt-optimizer ~/.claude/skills/        # global
cp -r skills/prompt-optimizer .claude/skills/          # per project
```

Run `/reload-skills` (or restart the session) so a newly added folder is detected. Step-by-step instructions and links to each agent's guide are in the [root README](../../README.md#install-per-agent).

If you already have another copy of this skill installed (for example a Spanish `prompt-optimizer` synced from an archive), remove or rename it first: two skills with the same `name` compete for the same trigger.

## When it triggers

When the user wants to turn an idea into a prompt, improve or rewrite an existing one, understand why a prompt performs badly, or write instructions for an agent, chatbot or custom GPT. It also triggers on phrases like "improve this prompt", "the model ignores me" or "write the instructions for my bot", even without the word "prompt".

## Modes

| Mode | Input | Output |
|------|-------|--------|
| CREATE | An idea or goal, no prompt yet | A new prompt built from the template |
| OPTIMIZE | An existing prompt, no specific failure | Diagnosis, improved prompt, change log |
| FIX | An existing prompt plus a symptom | Diagnosis starting from the symptom, fixed prompt |

Every delivery includes the prompt, the reason for each change, the assumptions made and a test plan with 3-5 inputs.

## Contents

- `SKILL.md` — modes, the 6 levers, shared principles, delivery format and final checklist.
- `references/levers.md` — symptom → lever table and detail per lever.
- `references/claude.md` — Claude-specific layer (XML tags, effort, agents).
- `references/other_models.md` — GPT, Gemini, Mistral, local and multi-model prompts.
- `references/examples.md` — one worked CREATE example and one FIX example.
- `assets/prompt_template.md` — base prompt template.
- `DECISIONS.md` — design decision log.

References are read on demand, one per step, so `SKILL.md` stays short.

## Requirements and agent compatibility

Plain `SKILL.md`; no tools required. `references/claude.md` applies only when the target model is Claude. Not yet tested on any agent beyond Claude Code.

## When not to use it

For executing the task the prompt describes, or for authoring a skill or plugin (use the skill-authoring guidance instead).
