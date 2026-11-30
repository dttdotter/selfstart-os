---
name: job-tailor
description: Match your portfolio, resume, and stories to a specific job posting, write a tailored cover letter and resume, and save them with the application after approval. Use when you share a job posting, say "tailor for <company> <role>", or press Make my cover letter and resume in the job tracker.
---

# Job tailor

Use this skill when you are considering or applying for a role. It shows how well the role fits, which work to lead with, and what to say. You decide whether to apply.

## Required context

- the job posting text or link you provide
- `me/_profile.md` for target roles, organizations, strengths, boundaries, and your Website and LinkedIn
- `me/resume.md`, your main resume, in plain Markdown (if it's missing, ask for your resume first)
- `workstreams/job-search/digest.md` for target companies and Applications
- your portfolio: a project in `workstreams/` and links in `me/links.md`, for case studies

## Workflow

1. Summarize the role in three lines: level, scope, and what they need most.
2. Check fit against your targets: role type, level, sector, location, and what matters most to you from your profile. Be plain about gaps.
3. Pick the two or three case studies to lead with and why, with links to where they live.
4. Map the posting's top requirements to your evidence in a short table. Mark gaps honestly.
5. Suggest stories for interviews, using public work only.
6. Write a cover letter in your voice: one page, about 250 to 350 words, specific to this role, with real numbers from your resume. No filler, and nothing you can't back up. End with a sign-off and your name, each as its own paragraph (a blank line between).
7. Write a tailored resume from `me/resume.md`: the same true facts, reordered and reworded to lead with what this role needs most. Never invent a job, a title, a date, or a number.
8. Note anyone in `people/` connected to the company, and suggest whether to reach out first.
9. Once you approve, save both as Markdown in `workstreams/job-search/applications/<company>-<role>/` (lowercase, words joined by hyphens, like `greenway-energy-co-op-education-program-manager`): `cover-letter.md` and `resume.md`. Each starts with a title line, then `- Company:` and `- Role:` lines. A few optional lines make the printed page feel like yours:
   - Resume: `- Intro:` one sentence in your voice, with a few words in `*asterisks*` to set them in the accent color. Then `## Experience` with each job as `### Title, Organization`, its dates on the next line, then bullets, with **bold** for the numbers that matter. `## Skills` and `## Education` (as short bullets) go in the side column.
   - Cover letter: `- To:` (who it's for) and `- Re:` (the role, like `Education Program Manager *at Greenway*`). After the letter, a `## Highlights` section of two to four short bullets goes in the side column. End with your sign-off, then your name as its own paragraph, which becomes your signature if you've made one on the Your logo page. Then rebuild: the job tracker shows Cover letter and Resume on that job's card, each a print-ready page with your name and contact line, to print or save as a PDF.
10. Propose an Applications row: Company, Role, Link (`[Posting](url)`), Status (Saved, In progress, Applied, Interview, or Archived, usually In progress while tailoring), Applied (blank until you apply), Next step, Notes, Source. If the job is already in the tracker, propose the change to its row instead.

## Output

### The role
### Fit
### Lead with
### Requirements and evidence
### Stories to have ready
### Cover letter (draft)
### Tailored resume (draft)
### People connected to this company
### Applications row (proposed)

## Voice

Warm, direct, confident without overclaiming. Follow the voice and pronouns in `me/_profile.md`.

## Writeback

### Allowed

- Draft everything in chat.

### Approval required

- Saving the cover letter and resume in `workstreams/job-search/applications/`.
- Adding or changing a row in the Applications table or Target companies.
- Sending an application, message, or email.

## Stop conditions

Stop if the posting asks for information you keep private, such as health or disability details beyond what they share publicly. Flag it and let you decide.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
