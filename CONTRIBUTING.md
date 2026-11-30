# Contributing

Contributions should make SelfStart OS clearer, safer, kinder, or easier to adopt, without making it heavy.

## Principles

- Keep Markdown portable and readable in a plain text editor.
- Keep examples fictional and free of private or organization-specific details.
- Separate facts, interpretation, decisions, questions, and proposed actions.
- Preserve human approval for consequential people decisions and external actions.
- Prefer a small reusable pattern over a large framework.
- Do not add required credentials, databases, or vendor integrations. The dashboard must stay optional: the Markdown works without it.
- Run `zsh scripts/check_contrast.sh` after changing colors or styles, and keep one primary button per page.
- Use warm, direct, sentence-cased language. Avoid hype and em dashes.

Follow [the accessibility guidance](ACCESSIBILITY.md#contributing-accessible-content) when changing documentation, templates, or skills. Report accessibility barriers using [the reporting steps](ACCESSIBILITY.md#reporting-a-barrier).

## Making a change

1. Explain the user need the change addresses.
2. Update all directly related examples, paths, and instructions.
3. Check relative links and file names.
4. Search for private identifiers, secrets, unfinished placeholders, and em dashes.
5. Keep pull requests focused.

## Adding a skill

Create `.github/skills/<skill-name>/SKILL.md` with valid YAML frontmatter containing `name` and `description`. Follow [the skills guide](.github/skills/README.md) and define:

- required context
- a bounded workflow
- a stable output shape
- facts versus interpretation rules
- allowed writeback
- approval-required writeback

## Reporting sensitive issues

Do not open a public issue containing private data or a credential. Remove the sensitive content first, rotate any exposed credential, then report the safe technical detail through an appropriate private channel.

## Screenshots

The README and ACCESSIBILITY.md show screenshots of the made-up example, from `docs/images/`. After a change to how pages look, retake them: load the example with `python3 scripts/sample_data.py --force`, then run `python3 scripts/make_screenshots.py`. It only runs with the example loaded, so real notes are never photographed. Look the images over before committing, and keep each one's alt text in step with what it shows.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
