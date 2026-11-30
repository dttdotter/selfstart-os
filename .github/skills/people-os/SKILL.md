---
name: people-os
description: Turn a photo of your sketch of someone into their People OS portrait, so it shows on their card, page, the recap, and the app. Use when you say "/people-os <name>", shares a photo of a sketch, or asks to add or redo someone's sketch.
---

# People OS

you sketch a portrait of someone in SelfStart OS about once a week. This routine turns a phone photo of the sketch into a clean line drawing (the ink on a transparent background), saves it as the person's picture, and marks the week's sketch card done.

## Required context

- The person's card in `people/<id>/_profile.md`. If there's no card, stop and offer to make one.
- The photo. You can drag it into Claude Code (that pastes its path), AirDrop it to the Mac (it lands in `~/Downloads`), or name a file. If no path is given, look for the newest image in `~/Downloads` and ask you to confirm it's the one.
- `me/people-os.md` for the Redo and Skip lists.

## Workflow

1. Find the person's id (the `people/<id>/` folder) from the name.
2. Make a preview: `python3 scripts/sketch_portrait.py <photo> <id> --preview <scratchpad>/<id>-preview.jpg`. It reads iPhone photos (HEIC too), evens out the paper, keeps the dark ink, and fades colored accents, like the earlier portraits. Use `--keep-color` when you want every mark kept.
3. Look at the preview yourself. If lines are missing or the paper shows through, try `--keep-color`, or ask for a brighter, flatter photo.
4. Show you the preview and wait for an OK.
5. Save it: `python3 scripts/sketch_portrait.py <photo> <id>`. It writes `scripts/assets/drawings/people/<id>.png`, moves an older sketch into `originals/` (a redo keeps the old one), and keeps the photo there too.
6. A Redo line in `me/people-os.md` clears itself once the new sketch is saved. Remove the line anyway, to keep the list short.
7. Mark the week's sketch card done with `mark_done` in `scripts/move_helper.py` (card `act-sketch-<Monday's date>`, a short note like "Sketched Alex"), with `focus` minutes if you timed it. If the card named someone else, it's still done: one sketch a week is the goal, not that person.
8. Run `zsh scripts/rebuild-if-changed.sh` and check the person's page shows the sketch.

## Boundaries

- Sketches are your art of real people, for SelfStart OS only. Never publish or share them anywhere.
- Never draw or generate a portrait. Only clean up your own sketch.
- Ask before adding anyone to Redo or Skip.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
