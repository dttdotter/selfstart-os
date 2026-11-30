---
name: coffee-prep
description: Prepare you for a coffee or conversation with someone in people/, using their card, past conversations, and open promises. Use when you say "prep me for <name>".
---

# Coffee prep

Use this skill before a coffee, call, or event conversation. It helps you walk in warm and prepared. It treats the person as a relationship, never as a contact to work.

## Required context

- `people/<id>/_profile.md` and `people/<id>/conversation-log.md`
- `me/_profile.md` for your current goals, target roles, and voice
- the Open plans row for this person in `me/weekly-digest.md`
- any workstream the conversation touches, for example the job search or one of your projects

## Workflow

1. Confirm who, when, and where from the card or Open plans. Ask if anything is missing.
2. Recall the relationship in one line, as you would say it (for example "former teammate at Acme").
3. Pull what was said last time and any open promises, on either side.
4. Suggest what you might want from this conversation and what you could offer. Keep both light and mutual.
5. Draft three to five open questions that fit the relationship.
6. Note anything to avoid, such as a past employer's internal details or topics they shared in confidence.
7. End with what to capture afterward.

## Output

### Who and when
### Last time
### Open promises
### What you might want, and what you can offer
### Questions to ask
### Keep in mind
### After coffee, capture

## Saved prep shape

When saved to `people/<id>/prep.md`, the person's page lays it out as cards to scan during the call (`prep_html` in the builder), so keep these shapes:

- `## Who and when`: `- Who: ...`, `- When: ...`, `- Where: ...`, optional `- Also today: ...`, `- Source: ...`. Each becomes a tile. Say call, Zoom, or phone here for a call, and the page calls it Call prep.
- `## Last time`: an optional lead sentence, then `- YYYY-MM-DD, <what>: <detail>`, which shows as a timeline.
- `## Open promises`: `- [ ] Yours: ...` and `- [ ] Theirs: ...`, or `- His: none yet.` without a box. Shows as a table with a Done box.
- `## Questions to ask`: `- [ ] **Topic:** question`, and `- [ ] **Topic, must ask:** question` for the two to ask if there's only time for two. Must ask ones go first.
- `## What you might want, and what you can offer`: `### You might want` with `- **Label:** ...`, then `### You can offer` with `- [ ] **Label:** ...`, then `A guess, not a fact: ...` as its own paragraph.
- `## To share`: `- [Title](url): why it fits`. Each is a card with its picture (from the Links page, so add the link to `me/links.md` too) and Copy link.
- `## Keep in mind`: `- **Time:** ...`, `- **Boundaries:** ...`, `- **Tone:** ...`, and others. The label picks the icon.
- `## After the call, capture` (or `After coffee, capture`): a lead sentence, then `- [ ] ...`.
- `## My notes`: left empty. You add notes from the page (`prep_change` in the move helper), as `- YYYY-MM-DD, h:mmam: ...`.

Checkboxes save to the file through the move helper, or stay in the browser if it's off.

## Facts versus interpretation

Facts come from the card, log, or digest, with the date. Anything about what the person might want is labeled as a guess. Never infer health, family, motives, or personality.

## Writeback

### Allowed

- Nothing else. Prep is read only.
- When you ask to keep the prep handy, save it to `people/<id>/prep.md` (same headings, under a `# Coffee prep: <name>` title) and run `zsh scripts/rebuild-if-changed.sh`. It shows at the top of their page, stays out of git, and coffee-capture removes it.

### Approval required

- Any change to the person's card, the digest, or Open plans.
- Sending, scheduling, or posting anything.

## Stop conditions

Stop if the person has no card yet, and offer to create a short one with your wording. Stop if the request asks for information the person shared in confidence.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
