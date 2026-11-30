# SelfStart OS

A private, Markdown-first place for your job search, the people you meet, and your own projects, with a dashboard that turns your notes into a week you can reflect and grow with.

![The SelfStart OS dashboard for Airyka Acorn, a made-up example person: a greeting, four tiles (A clear day, Your goals, Week Zine, Growing guide), and This week's numbers for people, plans, commitments, and decisions.](docs/images/dashboard.png)

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os), and began as a fork of it. Her idea is the heart of it: keep the context that matters in plain Markdown, use AI to organize evidence and draft options, and keep every decision yours. SelfStart OS adds a dashboard and a set of pages for people building their next chapter, whether that's a new role, a creative project, or anything else.

Every screenshot here shows Airyka Acorn, a made-up museum educator looking for her next role. None of it is real.

## The loop

1. Save what will matter later: a coffee, an application, a decision, a link.
2. Ask your AI assistant to help with one task, using a focused skill.
3. Turn what's useful into a decision, a commitment, or an open question.
4. Write the outcome back, so next week starts with better context.

Markdown stays the source of truth. The dashboard is a view built from it, and you can read and edit every file without it.

## A quick tour

### Welcome, and the Growing guide

The first time you open SelfStart OS, a short welcome plants a row of seeds and grows a seedling, then offers the Growing guide: 10 steps to make it yours. Each step ticks itself once it's in your notes, and the guide stays on the dashboard until you're done or hide it.

![The welcome: "Welcome, SelfStarter. This OS is yours to grow.", a row of seeds leading to a seedling, two short lines, and an Open the Growing guide button.](docs/images/welcome.png)

![The Growing guide: a letter from Dott, signed by hand, then the steps, each with a hand-drawn sketch, a sentence on why it helps, and one button.](docs/images/growing-guide.png)

### The dashboard

What now, and who needs you. A greeting, the day at a glance, this week's numbers, Do next as piles or a list, and the people with something coming up. It follows your computer's light or dark setting.

![The dashboard in dark mode.](docs/images/dashboard-dark.png)

### The Weekly Digest

A newspaper front page for your week: a look back at what you did, and the week ahead.

![The Weekly Digest: "You wrapped up 2 of 3 plans, applied to 2 jobs, and connected with 1 person.", with tabs for Last week and The week ahead.](docs/images/weekly-digest.png)

### Job search

A job tracker board from Saved to Archived, target companies, focus companies with a fit score, and a Job board panel that reads any job boards you choose.

![The job tracker: columns for Saved, In progress, Applied, Interview, Declined, and Archived, with a few job cards.](docs/images/job-tracker.png)

Each job can have its own cover letter and resume, written from your resume and profile in your voice. They come out as print-ready pages with your signature, photo, and links. Press Edit to change the words, add or remove sections, jobs, bullets, and links, or hide your photo or logo, then save it as a PDF.

![A tailored resume for Airyka Acorn in edit mode: buttons to hide the logo, photo, pronouns, and headline, arrows and remove buttons on each section, and Add a bullet, Add a job, and Add a section.](docs/images/resume-editor.png)

### People

A card for each person you'd like to stay in touch with, with how you know them, how close you are, and a nudge when it's been a while. Filters, warmth words, and pictures (letters, photos, or your own sketches) are yours to set.

![The People page: four people as cards, each with a letter, a closeness tag, and how Airyka knows them, plus filters along the top.](docs/images/people.png)

### Goals

Set your own goals for each week: a number to count, like jobs to apply to or events to go to, a goal in your own words, or anything else you add. SelfStart OS counts what it can from your notes.

![Goals: a card per area with What to count choices, like Jobs to apply to, Events to go to, Hours of focus, In my words, and Not this week, and a slider.](docs/images/goals.png)

### ONboarding, Print this week, and your profile

ONboarding plays your coming week as a slideshow. Print this week folds the week into a small zine to print and doodle on. Your profile holds who you are and what you're looking for, in your own words.

![ONboarding: a slide that says "ONboarding. Good evening, Airyka. Here is your week of Nov 30 to Dec 6."](docs/images/onboarding.png)

![Print this week: a preview of the Week Zine with choices for layout, color, style, and vibe, and a Print No. 1 button.](docs/images/print-week.png)

![The profile page for Airyka Acorn, with sections for November focus, In my words, Focus areas, and more.](docs/images/profile.png)

### Make it yours

Five vibes, each in light and dark. Sign your name, draw a little logo, or any shape, and it becomes your logo with the OS badge added. Pick your own AI assistant and notes app, and every button follows.

![The same dashboard in the five vibes: Breton, Garden, Asawa, Lavender, and Terminal.](docs/images/vibes.png)

![Your logo: the SelfStart logo in your theme, light and dark, with examples of a signature, a little logo, and a shape.](docs/images/logo.png)

![Your tools: pulldowns for your AI assistant, where you paste prompts, and your notes app, with a preview of how buttons will read.](docs/images/tools.png)

## What's inside

- **Dashboard:** what now and who needs you. A greeting, today's progress, Do next as piles or a list, the people with something coming up, and a Job board panel.
- **Growing guide:** 10 steps to make it yours, each ticking itself as you go.
- **Weekly Digest:** a newspaper front page for the week, with a look back at what you did and the week ahead.
- **Weekly reviews:** a calm Friday review, saved in full to look back on.
- **ONboarding:** your week as a slideshow, ending on a short note for the week.
- **Job search:** a job tracker board, target companies, focus companies with a fit score and a page each, and a log. Each application can get its own cover letter and resume, tailored from your main resume by your AI, as print-ready pages to save as PDFs.
- **Job board:** jobs from any boards you choose (RSS, Atom, or JSON feeds), ranked by what you're looking for.
- **People:** a card for each person you'd like to stay in touch with, with tags, warmth, conversation history, open promises, and check-in nudges.
- **Events:** what each event led to, with prep, Add to Calendar, and a library of past events.
- **Links:** everything worth finding again, with pictures.
- **Goals OS:** the goals you set for each week, with progress you can see.
- **Card OS:** your profile dealt as cards, to pick three as your focus for the month.
- **Profile and Futurecast:** who you are and what you're looking for, plus playful futures from your own goals.
- **Activity:** a changelog of the last two weeks.
- **Print this week:** a folded Week Zine to print, with your own art on the cover if you like, and a zine archive.
- **Your projects:** every folder in `workstreams/` becomes its own tab, pile, and goal.

Everything works by keyboard, follows reduced motion, and meets contrast in every theme, light and dark. See [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Quick start

You need Python 3.9 or newer. The dashboard builds anywhere Python runs, and the optional background jobs use macOS.

1. **Make your own private copy.** Clone or download this repository into a private folder or a private repository. Once it holds your real notes, never push it to a public fork.
2. **Add your name:** `python3 scripts/sample_data.py --blank --force --name Sam --pronouns she/her` sets up empty starter files with your name and pronouns.
3. **Open it:** `python3 scripts/open.py` builds your pages, starts SelfStart OS on this computer, and opens the dashboard in your browser, ready to save. The first time, a short welcome offers the Growing guide (also under More, and in About SelfStart OS), whose steps tick themselves as you go. Every empty page says what will show up there and the one thing that starts it.
4. **Fill in your profile:** open the profile page and press Ask Claude to interview me, or use [`prompts/bootstrap.md`](prompts/bootstrap.md).

Want a tour first? `python3 scripts/sample_data.py --force` fills in Airyka Acorn, the made-up person in these screenshots, with people, organizations, events, and a website project dated around this week. Run the `--blank` line again when you're ready to start for real.

## Your tools

SelfStart OS is plain Markdown files with a dashboard built from them, so it works with the tools you already like.

- **Notes:** any app that opens Markdown, like Obsidian, VS Code, iA Writer, Typora, or TextEdit.
- **AI:** any assistant that can read and edit files in a folder, like Claude Code, GitHub Copilot, Cursor, Codex, or Gemini CLI. Instructions live in [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), and [`.github/copilot-instructions.md`](.github/copilot-instructions.md), which all point to the same rules. Skills in `.github/skills/` work as slash commands in Claude Code, and any other tool can read and follow them.
- **Name yours** on the Your tools page, from Settings, or under Your tools in `settings.md`. Every button follows: "Ask Claude" becomes "Ask Copilot", and "Edit in Obsidian" becomes "Edit in VS Code". Edit buttons open files right in Obsidian, VS Code, Cursor, Windsurf, Zed, or VSCodium, and open the file itself with any other app.
- **No AI at all?** Every prompt is plain words you can follow yourself, and Save buttons save on their own while SelfStart OS is running.

I made SelfStart OS with Claude Code and Obsidian. Neither is required.

## Saving from the page

While SelfStart OS is running (`python3 scripts/open.py`), you can save right from the page: set your goals, move a card, mark it done, add a job, a person, or a link. Opened as a plain file, `dashboard.html` still reads fine, and each Save button says how to start SelfStart OS, or copies a prompt for your AI assistant instead.

SelfStart OS's helper listens only on your computer, refuses any change without its secret, and never deletes anything. Stop it with `python3 scripts/open.py stop`. On a Mac, `zsh scripts/move-helper.sh on` starts it on its own at login, and `zsh scripts/auto-rebuild.sh on` keeps the pages rebuilding as your notes change. If port 8765 is taken, set another with a line like `- Helper port: 8766` in `settings.md`.

## Add a project

Copy [`templates/workstream.md`](templates/workstream.md) to `workstreams/<project-name>/digest.md` and fill in the top lines. It gets its own menu item, pile, and goal. Its `- Icon:`, `- Color:`, and `- Words:` lines set how it looks and which tasks land in its pile.

## Add a job board

List any job board's feed in `me/job-boards.md`, with what you're looking for, what to skip, and where. `scripts/fetch_jobs.py` reads each board at most once a day, follows each site's robots.txt, and never sends anything back.

## Skills

Skills are small instruction sets for recurring tasks. In Claude Code they work as slash commands, and any other AI tool can read and follow them.

- [`weekly-review`](.github/skills/weekly-review/SKILL.md): the Friday review, saved in full.
- [`coffee-prep`](.github/skills/coffee-prep/SKILL.md) and [`coffee-capture`](.github/skills/coffee-capture/SKILL.md): walk into a conversation warm, and write down what you agreed the same day.
- [`job-tailor`](.github/skills/job-tailor/SKILL.md): match your work to a posting, then write a tailored cover letter and resume and save them with the application.
- [`people-os`](.github/skills/people-os/SKILL.md): turn a photo of your sketch of someone into their portrait.
- [`selfstart-audit`](.github/skills/selfstart-audit/SKILL.md): check freshness, sources, and privacy.
- [`product-design-partner`](.github/skills/product-design-partner/SKILL.md), [`technical-sensemaking-partner`](.github/skills/technical-sensemaking-partner/SKILL.md), and [`manager-coaching-partner`](.github/skills/manager-coaching-partner/SKILL.md), from Allie Thu's Leadership OS starter.

## Accessibility

Everything works by keyboard with a visible focus ring, follows your reduce motion setting and the Animations switch, offers a high contrast mode, reflows to a phone, and meets text contrast in every vibe, light and dark. [ACCESSIBILITY.md](ACCESSIBILITY.md) shows each of these, says how it's checked, and how to report a barrier.

## Privacy

This repository's structure is public. A filled-in SelfStart OS should stay private.

- People cards hold only professional, shareable context and what you agreed. Never health, family details, or anything said in confidence.
- Never store credentials, private message transcripts, or official records.
- Before sharing anything, run `python3 scripts/check_private.py` with your own `.private-words` list.

The full policy is in [PRIVACY.md](PRIVACY.md).

## Make it yours

- **Words:** every empty state lives in `scripts/empty_states.py`, and `pages/empty-states.html` shows them all.
- **Vibes:** pick a theme in Settings on any page.
- **Logo:** select Make it yours beside the logo, then sign your first name, draw a logo, or any shape on paper, and upload a photo. The OS badge is added for you.
- **Tools:** pick your AI assistant and notes app on the Your tools page, from Settings.

## Credits

- **A big thank you to Allie Thu.** SelfStart OS is a fork of her [Leadership OS starter](https://github.com/alliethu/leadership-os-starter), under the MIT License, and her writing on [Leadership OS](https://alliethu.com/tinkering/leadership-os) is where the idea began.
- Printer paper (the Terminal vibe, light) and the boot screen are a creatively modified homage, with love, to Susan Kare's 1984 Macintosh icons and Happy Mac, and to Apple's ImageWriter II and rainbow logo. Those designs belong to Apple and aren't covered by this project's MIT license. The printer's sound is from Dott's own ImageWriter.
- The SelfStart wordmark is set in [Atkinson Hyperlegible Next](https://www.brailleinstitute.org/freefont/) by the Braille Institute, and the OS badge in [Space Mono](https://github.com/googlefonts/spacemono) by Colophon, both under the SIL Open Font License.
- SelfStart OS by Dott, grown from their own Dott OS.

## License

[MIT License](LICENSE).
