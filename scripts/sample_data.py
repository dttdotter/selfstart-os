#!/usr/bin/env python3
"""Fill SelfStart OS with a made-up example person, Airyka Acorn, so the dashboard has something to show.

    python3 scripts/sample_data.py            writes the example, dated around this week
    python3 scripts/sample_data.py --force    writes it even over files that are already there

Everyone and everything here is made up: the people, the companies, and the events. Dates are counted from this
week's Monday, so the example never looks stale. Replace it with your own notes whenever you like (see README.md).
"""

import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = date.today()
MON = TODAY - timedelta(days=TODAY.weekday()) + timedelta(days=7 if TODAY.weekday() >= 5 else 0)   # on a weekend, the week ahead
FORCE = "--force" in sys.argv


def d(n):
    """This week's Monday plus n days, as YYYY-MM-DD."""
    return (MON + timedelta(days=n)).isoformat()


FILES = {}

FILES["me/_profile.md"] = f"""# My profile

- Name: Airyka Acorn
- Pronouns: she/her
- Headline: Museum educator moving into community program leadership
- Location: Minneapolis, Minnesota
- Website: example.com
- LinkedIn: linkedin.com/in/example

## In my words

I help people feel at home in places that can feel like they're not for them. For seven years I've turned big ideas into hands-on programs at a science museum, for school groups, families, and neighbors who'd never been inside.

## Focus areas

- Job search: program leadership roles in health, climate, learning, and public service
- People: one real conversation a week
- Website: a simple site with my story and three programs I'm proud of

## Intent

Lead community programs at an organization that measures success by who it reaches, not just how many.

## Target roles

- Program Manager, Community Programs Lead, or Education Program Manager
- Outreach and engagement roles with a team to grow
- Available in about two months

## Target organizations

- Public agencies, nonprofits, and mission-driven companies in health and care, climate and energy, and education and culture
- Hybrid in the Twin Cities, or remote in the US

## Background (public only)

- Lakeshore Science Museum: Educator, then Senior Educator and Community Programs Coordinator, 2019 to now.
- Earlier: a middle school science teacher, and a summer camp director
- Strengths: building programs from scratch, partnerships with community groups, training volunteers

## Skills

- Programs: design, budgets, evaluation, and grant reports
- People: training, facilitation, and working with community partners

## Beyond work

- Pottery, long bike rides, and a Saturday book club

## Writing themes

1. Making public places feel welcoming
2. Learning that happens outside classrooms

## Working preferences

- Detail: short and scannable. Lead with the answer.
- Challenge: direct, and kind.
- Cadence: weekly review every Friday, about 20 minutes.
- Voice: use she/her for me.

## Boundaries

- Only public information about past employers.
- People cards hold professional, shareable context only.

## Maintenance

- Last reviewed: {d(-7)}
- Review cadence: monthly
"""

FILES["me/weekly-digest.md"] = f"""# Weekly digest

- Week of: {d(0)}
- Last updated: {d(0)}
- Next review: Friday {d(4)}
- Planning horizon: next 1 to 2 weeks
- Days off:

## At a glance

| Area | Current state | Next checkpoint |
| --- | --- | --- |
| Job search | Applied to Riverbend Health Collective and Harbor Food Network last week. Northline Transit invited me to a first call | Prep for the Northline Transit call, {d(2)} |
| People | Coffee with Windy Woven went well. Present Futura offered to look at my resume | Coffee with Leaf Lighten, {d(3)} |
| Website | The About page has a rough draft | Draft the first program story, {d(4)} |

## People

- Goal: connect with at least one person a week (coffee, event, or meaningful outreach)
- Week of {d(-7)}: goal met (Windy Woven, {d(-5)})

### Open plans

| Person | Status | Next step | Follow-up date |
| --- | --- | --- | --- |
| [Leaf Lighten](../people/leaf-lighten/_profile.md) | Confirmed: {d(3)}, 10am, Moon Palace Books cafe | Prep the day before | {d(3)} |
| [Present Futura](../people/present-futura/_profile.md) | Not confirmed: they offered a resume review | Send two times that work | {d(1)} |

## Decisions

### Confirmed this week

- Focus the search on public, nonprofit, and mission-driven organizations first. Source: `decisions-log.md`, {d(-3)}

### Needed

- Take the part-time library program contract while I search, or keep full focus on full-time roles? Proposal: keep full focus for four more weeks.

## Commitments

| Owner | Commitment | Due or checkpoint | Status | Source |
| --- | --- | --- | --- | --- |
| Airyka | Prep for the first call with Northline Transit | Planned {d(1)}, due {d(2)} | Open | Airyka, {d(-2)} |
| Airyka | Apply to Greenway Energy Co-op, Education Program Manager | Planned {d(2)} | Open | Weekly review, {d(-3)} |
| Airyka | Draft the first program story for my website | Planned {d(4)} | Open | Weekly review, {d(-3)} |
| Airyka | Send Windy the volunteer training guide | {d(0)} | Done {d(0)} | Coffee with Windy, {d(-5)} |
| Airyka | Update my resume with the grant I helped win | Not set | Open | Airyka, {d(-6)} |

## A note for this week

Last week you sent two applications and had a real conversation with Windy. This week has one big moment, the Northline Transit call on Wednesday. Give the prep a calm hour on Tuesday, then let the rest of the week be steady: one application, one coffee, one story.

## Interpretations to test

- Interpretation: warm introductions move faster than cold applications.
  - Evidence so far: Northline replied within days after Windy's note, while two cold applications are still quiet.
  - Watch for: a reply to a cold application within two weeks, which would weaken this.

## Open questions

- Which program story shows my range best?

## Proposed writeback

- None pending.
"""

FILES["me/decisions-log.md"] = f"""# Decisions log

Record only confirmed decisions. Keep proposals in the weekly digest until you decide.

| Date | Decision | Accountable person | Rationale | Source | Review signal |
| --- | --- | --- | --- | --- | --- |
| {d(-3)} | Focus the search on public, nonprofit, and mission-driven organizations first | Airyka | That's where community programs are the work, not a side project | Weekly review, {d(-3)} | |

## Entry guidance

- **Date:** when the decision became final
- **Decision:** the choice, not the discussion
- **Accountable person:** who owns the decision
- **Rationale:** the evidence and tradeoff that mattered
- **Source:** a relative path and date
"""

FILES["me/done-log.md"] = f"""# Done log

Every Do next card marked done or not needed, with what you said about it. Newest at the bottom. Append only.

## {d(0)} · Send Windy the volunteer training guide

- Card: `act-commit-send-priya-the-volunteer-training-guide`
- Outcome: Done
- Note: Sent it with a thank-you for the Northline intro.
- From: dashboard
"""

FILES["me/goals.md"] = f"""# Goals OS

The goals you set for each week, newest first. Set them on the Goals page, or write them here.

## Week of {d(0)}

- Job search: 2 applications
- People: 2 people
- Website: 3 hours
- Bike rides: 3 rides

## Week of {d(-7)}

- Job search: 2 applications
- People: 1 person
"""

FILES["me/gut-feelings.md"] = f"""# Gut feeling

Claude's suggested goal for each area and week, written in the Friday review. Use one on the Goals page, or ignore it.

## Week of {d(0)}

- Job search: 2 applications. Why: one is already planned for Wednesday, and the Northline call takes energy.
- People: 2 people. Why: Leaf is confirmed, and Present Futura offered a resume review.
"""

FILES["me/links.md"] = f"""# Links

Links worth keeping that don't have another home.

- Last updated: {d(0)}

## Links

| Title | Link | Tags | Note | Added |
| --- | --- | --- | --- | --- |
| Idealist | [Visit it](https://www.idealist.org/) | Jobs, Nonprofit | Nonprofit and public service jobs, and volunteer roles | {d(-6)} |
| Plain language guidelines | [Read it](https://www.plainlanguage.gov/guidelines/) | Reading, Writing | For grant reports and my website | {d(-2)} |
"""

FILES["me/events.md"] = f"""# Events

The events you go to and what each led to. Newest first.

- Last updated: {d(0)}

## Civic Design Night

- Date: {d(8)}, 6 to 8pm
- Status: Going
- Short name: Civic Design Night
- Where: the central library's community room
- About: Short talks from people making city services easier to use.
- Job leads: Not yet
- How it helped:

## Community Health Meetup

- Date: {d(-10)}, 5:30 to 7:30pm
- Status: Went
- Short name: Community Health Meetup
- Where: a neighborhood clinic
- People: [Present Futura](../people/present-futura/_profile.md)
- Job leads: Riverbend Health Collective is hiring a Community Programs Manager
- How it helped: Met Present Futura, who offered a resume review
"""

FILES["me/focus-cards.md"] = """# Card OS focus

The cards picked as monthly focus areas in Card OS. Newest month first. One line per card: `- Title (card id, style): why`.
"""

FILES["me/zines.md"] = """# Week Zine

Issues printed, newest first, one line each.
"""

FILES["me/people-os.md"] = f"""# People OS

Sketch portraits of the people you meet, about one a week. Each sketch becomes the person's picture. Who has one comes from `scripts/assets/drawings/people/`.

- Goal: one sketch a week
- Last updated: {d(0)}

## Redo

## Skip
"""

FILES["me/do-next-order.md"] = """# Do next order

Card ids in the order you put them, top first. Written by the dashboard.
"""

FILES[f"me/reviews/{d(-3)}.md"] = f"""# Weekly review, {d(-10)} to {d(-4)}

## Worth celebrating

- Sent two applications, to Riverbend Health Collective and Harbor Food Network.
- A real coffee with Windy, who introduced me to Northline Transit.

## To reflect on

- What made the coffee with Windy feel easy?

## Last week's plan

| Plan | What happened | Status |
| --- | --- | --- |
| Apply to two roles | Riverbend Health Collective and Harbor Food Network | Done |
| Coffee with Windy | Went well, and she made an intro | Done |
| Start my website | Rough draft of the About page | Partly |

## A note for this week

This week has one big moment, the Northline call. Prep calmly, and keep the rest steady.

## My notes
"""

FILES["me/resume.md"] = """# Airyka Acorn, resume

- Intro: I turn big ideas into programs people *actually show up for*, and I measure them by who they reach.

## Experience

### Senior Museum Educator, Riverside Science Museum
2021 to now

- Lead a team of **6 educators** and **40 volunteers** across school, family, and neighborhood programs.
- Grew free community nights from 300 to **1,900 visitors a year**, with partners in three neighborhoods.
- Co-designed a bilingual field trip program with teachers, now used by **22 schools**.

### Museum Educator, Riverside Science Museum
2018 to 2021

- Wrote and taught programs for ages 5 to 85, from pocket science carts to evening talks.
- Started a paid teen guide program that now trains **15 teens** each summer.

## Skills

- Program design and evaluation
- Community partnerships
- Team and volunteer leadership
- Grant reports
- Bilingual facilitation, English and Spanish
- Accessible program design

## Education

- **B.A., Environmental Studies**, University of Minnesota
"""


APP = "workstreams/job-search/applications/greenway-energy-co-op-education-program-manager"
FILES[f"{APP}/cover-letter.md"] = f"""# Cover letter: Greenway Energy Co-op, Education Program Manager

- Company: Greenway Energy Co-op
- Role: Education Program Manager
- To: Hiring team, Greenway Energy Co-op, Minneapolis
- Re: Education Program Manager *at Greenway*

Dear Greenway hiring team,

Clean energy only works if people feel it belongs to them. That's the work I've done for seven years at Riverside Science Museum: turning big, technical ideas into programs that neighbors actually show up for, and come back to.

I grew our free community nights from 300 to 1,900 visitors a year by building them with partners in three neighborhoods, not just for them. I co-designed a bilingual field trip program with teachers that 22 schools now use. And I lead a team of six educators and 40 volunteers, so I know how to grow a program without losing what makes it feel personal.

Your Education Program Manager role asks for someone who can teach energy literacy to members, schools, and community groups, and measure what changes. I'd bring the same approach I use now: start with the people in the room, design with them, and count who we reach, not just how many.

I'd love to talk about how your member workshops could grow. Thank you for reading.

Warmly,

Airyka Acorn

## Highlights

- Grew community nights to **1,900 visitors a year**
- Bilingual program used by **22 schools**
- Leads **6 educators** and **40 volunteers**
"""
FILES[f"{APP}/resume.md"] = """# Resume: Greenway Energy Co-op, Education Program Manager

- Company: Greenway Energy Co-op
- Role: Education Program Manager
- Intro: I make technical ideas *welcoming*, and I'm ready to bring energy literacy to members, schools, and neighbors.

## Experience

### Senior Museum Educator, Riverside Science Museum
2021 to now

- Grew free community nights from 300 to **1,900 visitors a year**, co-created with partners in three neighborhoods.
- Lead **6 educators** and **40 volunteers** across school, family, and neighborhood programs.
- Designed a home energy and climate exhibit series with a local utility, reaching **8,000 visitors**.

### Museum Educator, Riverside Science Museum
2018 to 2021

- Co-designed a bilingual field trip program with teachers, now used by **22 schools**.
- Started a paid teen guide program that trains **15 teens** each summer.

## Skills

- Energy and climate education
- Program design and evaluation
- Community partnerships
- Team and volunteer leadership
- Bilingual facilitation, English and Spanish

## Education

- **B.A., Environmental Studies**, University of Minnesota
"""


FILES["workstreams/job-search/digest.md"] = f"""# Job search

- Status: active
- Last updated: {d(0)}

## Purpose

Land a role leading community programs at a public, nonprofit, or mission-driven organization.

## Facts

- Applying since {d(-21)}
- Two applications out, one first call

## Interpretation

- Warm introductions seem to move faster.

## Next useful step

Prep for the Northline Transit call.

## Target companies

| Company | Why it fits | Design system | People you know | Status | Next step |
| --- | --- | --- | --- | --- | --- |
| Northline Transit | Public transit, with a new rider outreach team |  | Windy Woven | Interviewing | First call {d(2)} |
| Riverbend Health Collective | Community clinics, close to my outreach work |  | Present Futura | Applied | Check in {d(7)} |
| Greenway Energy Co-op | Clean energy, with programs for renters and neighbors |  |  | Researching | Apply {d(2)} |
| Cedar Public Library Foundation | Learning programs for every age |  |  | Researching | Look for roles |
| Harbor Food Network | Food access across the region, with big volunteer programs |  |  | Applied | Check in {d(9)} |

## Applications

| Company | Role | Link | Status | Applied | Next step | Notes | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Riverbend Health Collective | Community Programs Manager |  | Applied | {d(-6)} | Check in {d(7)} |  | Community Health Meetup |
| Harbor Food Network | Volunteer Programs Manager |  | Applied | {d(-5)} | Check in {d(9)} |  | Airyka |
| Northline Transit | Rider Outreach Lead |  | Interview | {d(-9)} | First call {d(2)} | Windy's intro | Windy Woven |
| Greenway Energy Co-op | Education Program Manager |  | In progress |  | Apply {d(2)} |  | Airyka |

## Recruiting firms

| Firm | Website | What they do | Status | Links | Notes |
| --- | --- | --- | --- | --- | --- |

## Open questions

- Is contract work a help or a distraction right now?
"""

FILES["workstreams/job-search/log.md"] = f"""# Job search log

Dated entries, append only. Newest at the bottom.

- {d(-9)}: Applied to Northline Transit, Rider Outreach Lead, with Windy's intro. Source: job tracker.

- {d(-6)}: Applied to Riverbend Health Collective, Community Programs Manager. Source: job tracker.

- {d(-5)}: Applied to Harbor Food Network, Volunteer Programs Manager. Source: job tracker.

- {d(-2)}: Northline Transit invited me to a first call on {d(2)}. Source: Airyka.
"""

FILES["workstreams/job-search/focus-companies.md"] = f"""# Focus companies

The companies to put real energy into. Your order is the order of the sections.

- Last updated: {d(0)}

## Northline Transit

- Stage: Interviewing
- Confidence: Medium. A warm intro, and a first call set
- Why: Public transit, with a new team reaching riders who don't use it yet
- Catch: The team is new, so the role covers a lot
- Next step: First call, {d(2)}

### Scores

- Role fit: 4. Outreach programs and partnerships, like my museum work
- Accessibility built in: 3. They talk about it, and it's early
- Warm path: 4. Windy Woven knows the hiring manager
- Design system maturity: 2.5. Not much yet, which is room to build
- Location and timing: 4. Hybrid in the Twin Cities, hiring now
- Meaningful work: 5. Getting around the city, for everyone

### Prepare

- Two stories: the free family nights program, and training 40 volunteers

### Questions to ask

1. Who are the riders the team most wants to reach first?
"""

FILES["workstreams/website/digest.md"] = f"""# Website

- Status: active
- Icon: globe
- Words: website, site, page, about, story, stories
- Last updated: {d(0)}

## Purpose

A simple personal website: who I am, three programs I'm proud of, and how to reach me.

## Facts

- About page: rough draft

## Next useful step

Draft the first program story, the free family nights.

## Open questions

- Which three programs show my range best?
"""

FILES["workstreams/website/log.md"] = f"""# Website log

Dated entries, append only. Newest at the bottom.

- {d(-4)}: Drafted the About page. Source: Airyka.
"""

PEOPLE = {
    "windy-woven": ("Windy Woven", "Outreach Manager, Northline Transit", "former teammate at the science museum", "Worked together", "Warm",
                    f"Coffee on {d(-5)}. She introduced me to the hiring manager at Northline Transit.",
                    [f"Airyka: send the volunteer training guide (done {d(0)})"],
                    (d(-5), "Coffee near the museum.", ["Talked about my search and the new rider outreach team.", "Windy offered an intro to Northline's hiring manager."])),
    "leaf-lighten": ("Leaf Lighten", "Teacher and union rep", "a friend from my teaching program", "Friends", "Hot",
                     f"Coffee set for {d(3)}.", [], None),
    "present-futura": ("Present Futura", "Community Health Worker, Riverbend Health Collective", "met at the Community Health Meetup", "New connections", "Warming up",
                        "Offered a resume review.", ["Airyka: send two times that work"],
                        (d(-10), "Met at the Community Health Meetup.", ["Talked about outreach in clinics.", "Present Futura offered to look at my resume."])),
    "sea-sway": ("Sea Sway", "Recruiter, a nonprofit search firm", "a recruiter who reached out", "Recruiters", "Cool",
                       "Sent one role that wasn't a fit.", [], None),
}
for pid, (name, role, conn, tags, warmth, status, follow, log) in PEOPLE.items():
    FILES[f"people/{pid}/_profile.md"] = (f"# {name}\n\n- Role: {role}\n- Connection: {conn}\n- Tags: {tags}\n- Warmth: {warmth}\n- Last reviewed: {d(0)}\n\n"
                                          f"## Status\n\n- {status}\n\n## Follow-ups\n\n" + ("".join(f"- {f}\n" for f in follow) or "- None right now\n")
                                          + "\n## Boundaries\n\n- Professional, shareable context only.\n- History lives in `conversation-log.md`.\n")
    if log:
        day, ctx, facts = log
        FILES[f"people/{pid}/conversation-log.md"] = (f"# {name} conversation log\n\nSelective log, not a transcript. Append new entries below.\n\n## {day}\n\n"
                                                      f"### Context\n\n{ctx}\n\n### Facts\n\n" + "".join(f"- {f}\n" for f in facts))

FILES["settings.md"] = """# SelfStart OS settings

Tick or untick a box and the change takes effect within about 20 seconds.

- [ ] Auto-rebuild the dashboard when files change
- [x] Let the dashboard move cards and save (works while SelfStart OS is running: python3 scripts/open.py)
- [ ] Save a daily snapshot of my notes (kept on this computer, so changes can be undone)

## Keep in touch

- Check in with people after: 8 weeks

## Your tools

SelfStart OS works with any AI assistant and any app that opens Markdown. Name yours here, and every button and hint uses them.

- AI assistant: Claude
- Where I paste prompts: Claude Code
- Notes app: Obsidian

Edit buttons open files right in Obsidian, VS Code, Cursor, Windsurf, Zed, or VSCodium. With any other app (iA Writer, Typora, BBEdit, TextEdit), they open the file itself.

<!-- SelfStart OS grows out of Leadership OS starter by Allie Thu: https://github.com/alliethu/leadership-os-starter and https://alliethu.com/tinkering/leadership-os -->
"""


JOB_BOARDS = """# Job boards

The job boards the Job board panel reads, once a day. Add any board that offers a feed (RSS, Atom, or JSON). Look for an RSS link on a board's search page, often at the bottom, then paste it here.

## Boards

- [Remotive, Education](https://remotive.com/api/remote-jobs?category=education)
- [Remotive, Project management](https://remotive.com/api/remote-jobs?category=project-management)
- [We Work Remotely, Management](https://weworkremotely.com/categories/remote-management-and-finance-jobs.rss)

## Fit

- Looking for: program manager, program lead, programs, education, outreach, community, engagement, learning
- Skip: intern, engineer, developer, sales, account executive
- Places: remote, usa, united states, minnesota, minneapolis
"""
FILES["me/job-boards.md"] = JOB_BOARDS


# A fresh start: every file with its headings and empty tables, nothing filled in.
BLANK = {
    "me/_profile.md": """# My profile

- Name: {name}
- Pronouns: {pronouns}
- Headline:
- Location:
- Website:
- LinkedIn:

## In my words

## Focus areas

- Job search:
- People:

## Intent

## Target roles

## Target organizations

## Background (public only)

## Skills

## Beyond work

## Working preferences

- Detail:
- Challenge:
- Cadence:
- Voice: use {pronouns} for me.

## Boundaries
""",
    "me/weekly-digest.md": f"""# Weekly digest

- Week of: {d(0)}
- Last updated: {d(0)}
- Next review: Friday {d(4)}

## At a glance

| Area | Current state | Next checkpoint |
| --- | --- | --- |

## People

- Goal: connect with at least one person a week (coffee, event, or meaningful outreach)

### Open plans

| Person | Status | Next step | Follow-up date |
| --- | --- | --- | --- |

## Decisions

### Confirmed this week

### Needed

## Commitments

| Owner | Commitment | Due or checkpoint | Status | Source |
| --- | --- | --- | --- | --- |

## A note for this week

## Interpretations to test

## Open questions
""",
    "me/decisions-log.md": FILES["me/decisions-log.md"].split("| --- | --- | --- | --- | --- | --- |\n")[0] + "| --- | --- | --- | --- | --- | --- |\n" + "\n## Entry guidance" + FILES["me/decisions-log.md"].split("## Entry guidance")[1],
    "me/done-log.md": FILES["me/done-log.md"].split("\n## ")[0] + "\n",
    "me/goals.md": "# Goals OS\n\nThe goals you set for each week, newest first. Set them on the Goals page, or write them here.\n",
    "me/gut-feelings.md": "# Gut feeling\n\nClaude's suggested goal for each area and week, written in the Friday review.\n",
    "me/links.md": f"# Links\n\nLinks worth keeping that don't have another home.\n\n- Last updated: {d(0)}\n\n## Links\n\n| Title | Link | Tags | Note | Added |\n| --- | --- | --- | --- | --- |\n",
    "me/events.md": f"# Events\n\nThe events you go to and what each led to. Newest first.\n\n- Last updated: {d(0)}\n",
    "me/job-boards.md": JOB_BOARDS.split("## Boards")[0] + "## Boards\n\n## Fit\n\n- Looking for:\n- Skip: intern\n- Places: remote\n",
    "workstreams/job-search/digest.md": f"""# Job search

- Status: active
- Last updated: {d(0)}

## Purpose

## Target companies

| Company | Why it fits | Design system | People you know | Status | Next step |
| --- | --- | --- | --- | --- | --- |

## Applications

| Company | Role | Link | Status | Applied | Next step | Notes | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Recruiting firms

| Firm | Website | What they do | Status | Links | Notes |
| --- | --- | --- | --- | --- | --- |

## Open questions
""",
    "workstreams/job-search/log.md": "# Job search log\n\nDated entries, append only. Newest at the bottom.\n",
    "workstreams/job-search/focus-companies.md": "# Focus companies\n\nThe companies to put real energy into. Your order is the order of the sections.\n",
}
for k in ("me/focus-cards.md", "me/zines.md", "me/people-os.md", "me/do-next-order.md", "settings.md"):
    BLANK[k] = FILES[k]


def main():
    """--blank writes a fresh start instead of the example: --blank --name Sea --pronouns she/her."""
    files = FILES
    if "--blank" in sys.argv:
        arg = lambda k, dflt: sys.argv[sys.argv.index(k) + 1] if k in sys.argv[:-1] else dflt
        files = {k: v.replace("{name}", arg("--name", "")).replace("{pronouns}", arg("--pronouns", "they/them")) for k, v in BLANK.items()}
    wrote, kept = 0, 0
    if "--blank" in sys.argv and FORCE:
        # Starting for real after the tour: the example's own files (the example's people, project, and review) go too.
        gone = 0
        for rel in FILES:
            f = ROOT / rel
            if rel not in BLANK and f.exists():
                f.unlink()
                gone += 1
                for parent in f.parents:
                    if parent == ROOT or any(parent.iterdir()):
                        break
                    parent.rmdir()
        if gone:
            print(f"Took out {gone} example files.")
    # What's example content, so the Getting started guide never counts it as yours (me/.example.json)
    marker = ROOT / "me" / ".example.json"
    if FORCE and marker.exists():   # the example's dates move with today: clear the reviews the last example wrote
        import json
        for r in json.loads(marker.read_text(encoding="utf-8")).get("reviews", []):
            if (ROOT / "me" / "reviews" / r).exists():
                (ROOT / "me" / "reviews" / r).unlink()
    if "--blank" in sys.argv:
        if FORCE and marker.exists():
            marker.unlink()
    elif FORCE or not marker.exists():
        import json, re
        prof = FILES["me/_profile.md"]
        sect = lambda md, h: (re.search(rf"^## {h}\s*\n(.*?)(?=^## |\Z)", md, re.M | re.S) or [None, ""])[1].strip()
        job = FILES["workstreams/job-search/digest.md"]
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps(dict(
            name=re.search(r"^- Name:\s*(.+)$", prof, re.M).group(1).strip(),
            words=sect(prof, "In my words"), intent=sect(prof, "Intent"),
            companies=sorted({m.strip() for m in re.findall(r"^\| ([^|]+?) \|", job, re.M)} - {"Company", "Firm", "---"}),
            people=sorted({k.split("/")[1] for k in FILES if k.startswith("people/")}),
            projects=sorted({k.split("/")[1] for k in FILES if k.startswith("workstreams/") and not k.startswith("workstreams/job-search/")}),
            project_titles=sorted({re.search(r"^# (.+)$", v, re.M).group(1) for k, v in FILES.items() if k.endswith("/digest.md") and "job-search" not in k}),
            reviews=sorted(k.split("/")[-1] for k in FILES if k.startswith("me/reviews/")),
            resume=FILES["me/resume.md"],
            goals=FILES["me/goals.md"], boards=JOB_BOARDS), indent=1), encoding="utf-8")
    for rel, text in files.items():
        f = ROOT / rel
        if f.exists() and not FORCE:
            kept += 1
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        wrote += 1
    print(f"Wrote {wrote} " + ("starter" if "--blank" in sys.argv else "example") + " files" + (f", kept {kept} that were already there (use --force to replace them)" if kept else "") + ".")


if __name__ == "__main__":
    main()
