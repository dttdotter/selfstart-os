# SelfStart OS instructions

Maintain this repository as a portable, Markdown-first practice for a job search, the people you meet, and your own projects. These rules apply to Claude Code and GitHub Copilot alike.

## Read first

Read in this order:

1. `README.md`
2. `PRIVACY.md`
3. `ARCHITECTURE.md`
4. the relevant workflow in `workflows/`
5. the relevant profile, digest, raw log, or decision record
6. the selected skill in `.github/skills/`

Read only the context needed for the task. Do not load every people or workstream record by default.

## Voice

Use a warm, direct, concise voice.

Customize these preferences in `me/_profile.md`:

- preferred level of detail
- how uncertainty should be expressed
- how direct challenge should be
- words or tones to avoid
- preferred decision and action formats

Use sentence case. Avoid hype, inflated certainty, and em dashes.

## Evidence

- Cite the repository path and date for material facts.
- Label facts, interpretation, decisions, open questions, and proposed actions.
- Never turn a pattern or inference into a profile fact without approval.
- If sources conflict, preserve the conflict and apply the precedence rules in `ARCHITECTURE.md`.
- Do not invent missing context or create success-shaped summaries when evidence is weak.

## Privacy

- Follow `PRIVACY.md`.
- Minimize details about other people.
- Never add credentials, protected personal information, private message transcripts, or copied official records.
- Preserve the access boundary of a source.
- Treat all examples as fictional unless the user explicitly identifies a private working record.
- Before public sharing, search the full diff and Git history for private identifiers and secrets.

## Autonomy

You may read approved repository context, organize evidence, identify gaps, draft options, and make reversible local formatting fixes.

Ask for approval before:

- recording a consequential judgment about a person
- changing a durable profile fact
- recording a decision as final
- deleting or materially rewriting raw history
- sending, publishing, scheduling, assigning, or changing an external system
- moving information to a less private location

The person this repository belongs to remains the decision maker. Present options and tradeoffs without choosing on their behalf.

## Writeback

- Raw logs are append-only except for clearly marked corrections.
- Living digests should be current, compact, and traceable to evidence.
- Profiles contain durable context, not weekly status.
- Record only confirmed decisions in `me/decisions-log.md`.
- Write back observable outcomes so later reviews can test earlier interpretation.
- Prefer the smallest useful update and avoid duplicating the same fact across files.

## Repository maintenance

- Keep links relative and file names consistent with the README tree.
- Keep templates generic and examples clearly fictional.
- Update related documentation when changing a workflow, skill, or record shape.
- Do not make integrations, credentials, databases, or scheduled automation required for the core practice. The dashboard is a view built from the Markdown, never the source of truth.

## The dashboard

- `dashboard.html` and `pages/` are built from the Markdown by `python3 scripts/build_dashboard.py`. They're local and never committed. After editing Markdown, run `zsh scripts/rebuild-if-changed.sh` so the pages stay current.
- Keep the Markdown shapes the dashboard reads: the weekly digest's At a glance, Open plans, Decisions (Confirmed this week, Needed), Commitments, A note for this week, and Interpretations to test; the job search digest's Target companies and Applications tables; people cards with `- Role:`, `- Connection:`, `- Tags:`, and `- Warmth:`; and `me/events.md`, `me/links.md`, `me/goals.md`, and `me/job-boards.md`. Each file's own intro says its shape.
- Every folder in `workstreams/` with a `digest.md` is a project with its own tab, pile, and goal. Its digest can set `- Icon:`, `- Color:`, `- Words:` (words that put a task in its pile), and `- Order:`. Copy `templates/workstream.md` to start one.
- People settings live in `me/people-settings.md` (set on the People page's Settings tab): the words for how close a connection is (Closeness by default, or Temperature, Garden, Rhythm, each mapped by level so a card's `- Warmth:` word works in any set), the filters to show, and how people are pictured (Letters by default, Photos, Photos turned into sketches, or My own sketches, which turns on the weekly sketch practice). Pictures of people are never committed.
- Every empty state's words live in `scripts/empty_states.py`, and `pages/empty-states.html` shows them together. Keep them kind and clear: what will show up here, and the one thing that starts it.
- `scripts/sample_data.py` fills in a made-up person, and `--blank --name <first name>` starts fresh. Never put real people in examples.

## Doing and deciding

- Before starting a task, and again when it's finished, check the weekly digest's Commitments, Decisions > Needed, and Open plans for an item the work covers. Re-read its Status and `me/done-log.md` first. If it's still open, ask in one line whether to move it to Done. On yes, use `mark_done` in `scripts/move_helper.py` so it lands in the done log, then rebuild.
- When work could complete one of this week's goals in `me/goals.md`, ask in its own line whether to mark it done. Never set goals the person hasn't chosen.
- Write down decisions the same day: `me/decisions-log.md` and the digest's Confirmed this week.
- Moving a card writes a planned date into its source, never over a deadline: a commitment's cell becomes `Planned YYYY-MM-DD`, or `Planned YYYY-MM-DD, due YYYY-MM-DD`.

## Accessibility

- Follow `ACCESSIBILITY.md` for anything written or designed.
- After changing colors or styles, run `zsh scripts/check_contrast.sh` and fix anything it flags, in every vibe, light and dark.
- One primary button per page: it marks the single most important action, and everything else is secondary. A form's Save is that form's primary.
- Every `select` gets its own small chevron with room on the right, never the browser's arrow hugging the edge.
- Pictures are decorative unless they carry words. Never use color alone to mean something.

## Before publishing anything

- Run `python3 scripts/check_private.py` with your own `.private-words` list, and fix everything it finds. Keep your copy of this repository private once it holds your real notes.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
