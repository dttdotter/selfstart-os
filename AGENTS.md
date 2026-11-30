# Instructions for AI assistants

This is a SelfStart OS: a private, Markdown-first place for a job search, the people you meet, and your own projects, with a dashboard built from the notes. These instructions are for any AI coding tool that works in this folder (Codex, Cursor, Gemini CLI, GitHub Copilot, Claude Code, and others).

Follow `.github/copilot-instructions.md` as the operating rules for this repository (read order, voice, evidence, privacy, autonomy, writeback, the dashboard, and accessibility). They apply to every tool the same way.

## Skills

Skills are short instruction sets for recurring tasks, in `.github/skills/<name>/SKILL.md`: `weekly-review`, `coffee-prep`, `coffee-capture`, `job-tailor`, `people-os`, `selfstart-audit`, `product-design-partner`, `technical-sensemaking-partner`, and `manager-coaching-partner`. If your tool doesn't run them as commands, read the matching `SKILL.md` when someone asks for that task (for example "run my weekly review", or a prompt starting `/weekly-review`) and follow it.

## Your tools

The person's own tools are named in `settings.md` under Your tools (their AI assistant, where they paste prompts, and their notes app). Refer to them by those names.

## Defaults

- Weekly review every Friday, and capture each coffee, call, or event the same day.
- Use the name, pronouns, and voice in `me/_profile.md`.
- Ask before saving profile changes, final decisions, or judgments about another person.
- Prefer the smallest useful update. Keep raw logs append-only.
- After editing Markdown files, rebuild the pages with `python3 scripts/build_dashboard.py`.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
