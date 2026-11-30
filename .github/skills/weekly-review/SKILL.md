---
name: weekly-review
description: Review your past week across the job search, People, and your projects, refresh current context, and prepare a focused next-week view. Use every Friday or when you say "run my weekly review".
---

# Weekly review

Use this skill to connect recent evidence to what matters most right now without turning the review into an activity summary.

## Required context

- `me/_profile.md`
- `me/weekly-digest.md`
- recent relevant people and workstream digests
- dated raw entries for claims that may change the current view
- `me/decisions-log.md`
- the newest file in `me/reviews/`: last week's review, to check what it said would happen
- `me/done-log.md`: what you marked done, decided, or not needed this week, with their notes. Use it for what moved, and quote the notes rather than guessing why. `- Focus: N min` lines say where time went. Mention them only to notice a pattern, never as a target, streak, or score.

## Workflow

1. Confirm the review period and desired planning horizon.
   First, check `## My notes` in the newest review for answers with no `Followed up` line after them. Act on those, add the Followed up line under each, and use what they say in this review.
2. Read current digests before raw history.
3. Inspect only raw entries needed to verify, update, or challenge the current view.
4. Identify material changes, unresolved decisions, commitments, tensions, and missing evidence.
5. Compare planned outcomes with observable outcomes.
6. Draft the review in the output shape below.
7. Write a note for the coming week (see below) and propose it with the other digest updates.
7a. Ask you to set next week's goals in Goals OS (`pages/goals.html`, saved to `me/goals.md`), and say how this week's went from that page. You set the goals. Claude can suggest numbers from this week, but never saves goals you haven't chosen. Before asking, write next week's Gut feeling in `me/gut-feelings.md` (`## Week of <next Monday>`, one line per area: `- Job search: 2 applications. Why: ...` or `- <Project>: <something to finish>. Why: ...`), from the week just reviewed, the calendar ahead (holidays, events, plans), and your longer plans and deadlines. Warm, specific reasons, in plain words. They show on Goals OS with Use this.
8. Propose the smallest digest and decision-log updates.
8a. Always propose refreshing `## Interpretations to test` in `me/weekly-digest.md` from this review's What it may mean: at most three, each as `- Interpretation: ...` with `  - Evidence so far: ...` and `  - Watch for: ...` (what would prove it wrong), and a `Last refreshed YYYY-MM-DD.` line. Retire hunches that were confirmed, disproved, or went quiet. ONboarding's Something to watch slide reads this list, so a stale list means a stale slide.
9. Stop for approval before durable writeback.

## Output

### Worth celebrating
- Three or four real wins from the week, each one a fact from the notes, using your own words from the done log when there are some. Never hype, and nothing that didn't happen

### To reflect on
- Two or three open questions about this week, drawn from what actually happened, for you to think over. No advice and no tasks

### Last week's plan
- Every row of the previous review's Commitments table, checked against what happened: the done log, the digest's Status cells, people's cards and logs, and decisions
- A table with the columns Plan, What happened, Status. Plan is the row's action as it was written. What happened is one short line with a date. Status is one of Done, Decided, Partly, Slipped, or Open
- Done means it happened. Decided means you chose a different path, like letting a follow-up go. Partly is for a row with two parts where only one happened. Slipped means it moved to a later date. Open means there's no record yet, so ask you in Open questions rather than guess
- The Weekly Digest shows it as Last week's plan, with a badge per row

### Worth looking forward to
- Three or four things in the week ahead that give you energy, in first person: a launch, a conversation, a milestone in reach. Real and dated, never hype
- The Weekly Digest shows each with an icon for what it is, under The week ahead

### To carry into the week
- Two or three questions to keep in mind during the week ahead, about its most important work. No advice and no tasks

### To find out this week
- Two or three things to learn during the week, each answerable by the end of it, like whether a place has something or who knows someone. You answer them as notes on the digest

### What changed
- Facts with path and date

### What it may mean
- Labeled interpretations with supporting facts

### Decisions and attention
- Confirmed decisions
- Decisions needed
- Leadership attention for next week

### Commitments
- A table with the columns Owner, Action, Follow-up, Cards. Follow-up is a day like "Tue, Nov 17" or a range like "Nov 17 to 20"
- Every row with a card gets a real day, not a range: after approval, write `Planned YYYY-MM-DD` into each card's source (a commitment's Due or checkpoint cell, a job's Next step), so ONboarding's week strip places it. A range like "Nov 23 to 25" is fine in the table, but the card still needs one day. Ask you about days off for the week ahead and save them as `- Days off: YYYY-MM-DD, ...` under Next review in `me/weekly-digest.md`, replacing last week's line
- Cards lists the Do next card ids the row covers, comma separated (like `act-job-northwind, act-job-brightleaf`), so the Weekly Digest can follow the row live as This week's plan. Leave it empty for a row with no card, or someone else's
- Next Friday, Last week's plan starts from these rows and the statuses the digest shows for them

### Open questions
- Missing or conflicting evidence

### A note for this week
- Two or three sentences, as a thoughtful career or life coach who knows you would say them at the start of the week
- Write it for the week ahead, not the week just reviewed. You read it on Monday morning and every day after, so "this week" means the coming week, and anything from the review is "last week"
- ONboarding adds a line for today under it each morning (`onb_today`), so the note can stay about the week's one thing. You can refresh it midweek with Refresh this note
- Tie it to the one goal, task, or tension that matters most next week, by name. Draw on your own strengths and intent from `me/_profile.md`
- Warm and direct, never hype or a pep-talk cliché. Say something true you might not say to yourself
- Plain words, and the voice and pronouns in `me/_profile.md`
- It replaces the paragraph under `## A note for this week` in `me/weekly-digest.md`. ONboarding ends on it

### Proposed writeback
- File, section, and exact change

## Saving the review

Every review is kept in full, so you can reread it. After you approve the writeback, write `me/reviews/YYYY-MM-DD.md`:

- First line: `# Weekly review, <Mon> <d> to <d>`, then a short paragraph with the headline
- Then the sections above, in order, keeping the headings `## Worth celebrating`, `## To reflect on`, `## Last week's plan`, `## Open questions`, `## Worth looking forward to`, `## To carry into the week`, and `## To find out this week` exactly, because the Weekly Digest page reads them, in first person as your own record, with Proposed writeback becoming `## What was saved` and only what was saved
- If you change something in the review before approving, save the changed version
- Plain words and no semicolons. Never add anything about another person's health, family, or anything said in confidence

One file a review, never rewritten later. A correction goes in a dated note at the end. The Weekly Digest page opens the newest one in a modal, and `pages/weekly-reviews.html` has them all.

## Facts versus interpretation

Do not treat repetition as proof. A pattern is an interpretation until confirmed. Preserve conflicts and state the evidence precedence used. A planned action is not an outcome.

## Writeback

### Allowed

- Draft the review in the conversation.
- Once you approve the writeback, save the full review to `me/reviews/YYYY-MM-DD.md` (the review's date), as described below.
- Fix mechanical formatting in a review draft.
- Append a user-approved factual correction note to raw history.

### Approval required

- Rewrite any living digest.
- Record or change a decision.
- Add judgments about another person.
- Change priorities, owners, or commitments.
- Remove historical evidence.

## Stop conditions

Stop if the review period is unclear, a material claim has no source, evidence conflicts without an accountable resolver, or the next step requires an external action.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
