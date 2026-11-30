---
name: coffee-capture
description: Capture a coffee, call, or event conversation the same day. Append a dated entry to the person's conversation log and propose updates to their card and the weekly digest. Use when you say "capture my coffee with <name>".
---

# Coffee capture

Use this skill right after a conversation, ideally the same day. It turns your quick notes into a short, dated record that the dashboard can use. It is a selective log, not a transcript.

## Required context

- your notes in their own words: who, what you talked about, what you promised, any follow-up date
- `people/<id>/_profile.md` and `people/<id>/conversation-log.md`
- `me/weekly-digest.md` (People section and Open plans)
- `templates/conversation-entry.md` for the entry shape

## Workflow

1. If `people/<id>/prep.md` exists, read it first: its `## My notes` are your own notes from the call, and ticked `[x]` questions and offers show what was covered. Use them as the starting point. If any of who, when, promises, or follow-up date is still missing, ask one short question at a time.
2. Remove health and family details, anything said in confidence, and employer internals. Career plans the person shared openly can stay when they support a follow-up. For someone tagged Friends, what you shared about their own life (family, life updates) can stay too, but not the friend's own personal details.
3. Draft a dated entry with Context, Facts, Commitments (owner and checkpoint), and Open questions.
4. Propose the small updates that follow from it:
   - the person's card: Status and Follow-ups
   - the weekly digest: the People "This week" line and the Open plans row (done, or the next step)
   - a new card in `people/` for anyone new they introduced, only if you want one
   - for an event: its section in `me/events.md` (Status Went, People, Job leads, How it helped, Sketch notes), a `- Met at: <short name>` line on each person's card, and the event's short name in the Source of any job tracker row it led to
5. Show the drafts together and wait for approval.
6. After approval, append the entry and apply the approved updates. Delete `people/<id>/prep.md` if there is one, since it was temporary. Then run `zsh scripts/rebuild-if-changed.sh`.

## Output

### Log entry (draft)
### Card updates (proposed)
### Digest updates (proposed)
### Follow-ups to put on the board

## Facts versus interpretation

Record what was said and agreed. Keep any reading between the lines in a clearly labeled Interpretation line, or leave it out. Write as if the person could read the entry.

## Writeback

### Allowed

- Draft the entry and the proposed updates.

### Approval required

- Appending to the conversation log.
- Changing the person's card, the weekly digest, or creating a new card.
- Recording anything as a decision.

## Stop conditions

Stop if the notes include something the person shared in confidence or sensitive personal information. Offer a safer paraphrase or leave it out.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
