"""Every empty state in SelfStart OS, in one place, so the words are easy to tune.

EMPTY holds the cards a new person meets first: (icon, headline, one sentence, the next step's label, where it goes).
- The icon is a name from ICONS in build_dashboard.py.
- The next step is a page (a path from the repo root, like "pages/people.html#add-person"), a prompt to copy
  for Claude ("prompt:..."), or None for no button.
- Words in braces, like {name}, are filled in when the page is built.

QUIET holds the one-liners for small slots, like an empty column on the job board.

Keep each one kind, clear, and a little playful: say what will show up here, and the one thing that starts it.
Never make someone feel behind. pages/empty-states.html shows every one of them together.
"""

EMPTY = {
    # Dashboard
    "dashboard_people": ("coffee", "No one on your radar yet",
                         "Add someone you'd like to catch up with, and they show up here when it's time.",
                         "Add a person", "pages/people.html#add-person"),

    # People
    "people": ("people", "Your people go here",
               "Former teammates, friends, that person you clicked with at a meetup. Add one, and SelfStart OS helps you keep in touch.",
               None, None),

    # Events
    "events_going": ("week", "Nothing on the calendar",
                     "Signed up for a meetup, a talk, or a workshop? Add it, and you get a prep button and Add to Calendar.",
                     None, None),
    "events_past": ("done", "No events behind you yet",
                    "After you go to one, capture it, and what it led to (people, leads, ideas) lands here.",
                    None, None),
    "event_library": ("book", "The library opens after your first event",
                      "Every event you go to gets shelved here by month, with its notes and the people you met.",
                      "See what's coming up", "pages/events.html"),

    # Links
    "links": ("link", "Your link shelf is empty",
              "Articles, talks, tools, that job board you always forget. Save one, and it lands here with a picture.",
              None, None),

    # Activity
    "activity": ("updated", "Fresh paint, nothing to show yet",
                 "Finish a task, meet someone, or save a link, and the last two weeks start filling in here.",
                 None, None),

    # Weekly reviews
    "reviews": ("review", "Your first review is on Friday",
                "Twenty calm minutes: what moved, what's next, who you're meeting. Each one lands here to look back on.",
                "Copy the review prompt", "prompt:/weekly-review"),

    # Zine archive
    "zines": ("printer", "The shelf is waiting for No. 1",
              "Print this week's zine, and every issue lands here, newest first.",
              "Print this week", "pages/weekly-summary.html"),

    # Decisions log
    "decisions": ("signpost", "No decisions logged yet",
                  "When you make a call, big or small, Claude writes it here with the reason, so future you knows why.",
                  None, None),

    # Profile
    "profile": ("person", "Tell SelfStart OS who you are",
                "A few lines about you and what you're looking for make everything smarter. The job board, Card OS, Futurecast, and your weekly review all read them.",
                "Ask Claude to interview me",
                "prompt:Interview me to fill in my profile in me/_profile.md. Ask one question at a time: what I do, in my own words, "
                "what I'm looking for next, target roles and organizations, my skills, and how I like to work. Show me the profile before saving."),

    # Card OS
    "card_os": ("star", "No cards to deal yet",
                "Card OS deals your profile as a deck of cards. Fill in your profile, and your deck appears.",
                "Fill in my profile", "pages/me/profile.html"),

    # Job search
    "target_companies": ("flag", "No target companies yet",
                         "Name a few places you'd love to work, and each one gets a status and a next step.",
                         "Ask Claude to build my list",
                         "prompt:Help me build a target company list for my job search. Read my profile in me/_profile.md, suggest 8 to 10 companies "
                         "with why each fits, and add the ones I approve to Target companies in workstreams/job-search/digest.md."),
    "focus_companies": ("star", "Pick a few to focus on",
                        "Focus companies get your real energy: a fit score, the people you know there, and a page each.",
                        "Ask Claude to suggest some",
                        "prompt:Suggest 3 to 5 focus companies from my Target companies in workstreams/job-search/digest.md, with a fit score "
                        "for each, and add the ones I approve to workstreams/job-search/focus-companies.md."),

    # Job board panel
    "job_board_none": ("briefcase", "Pick a board or two",
                       "Add the job boards you like, and the best fits show up here each morning.",
                       "Add a job board", "pages/me/job-boards.html"),
    "job_board_waiting": ("timer", "Your boards are warming up",
                          "The first jobs arrive with the next rebuild. Or run python3 scripts/fetch_jobs.py to read them now.",
                          None, None),
    "job_board_no_fit": ("search", "Nothing quite right today",
                         "None of today's jobs match what you're looking for. New ones come in every day, or try widening your Looking for words.",
                         "Change what fits", "pages/me/job-boards.html"),
}

QUIET = {
    # Do next columns
    "today": "Today's wide open.",
    "week": "Nothing else this week. Breathe.",
    "anytime": "Nothing undated.",
    "next": "Next week is a blank page.",
    "later": "Nothing further out yet.",
    "done_week": "Nothing marked done yet this week. The first one feels great.",
    # Job tracker columns
    "job_saved": "Nothing saved yet. Spot a job you like? Save it here.",
    "job_progress": "Nothing in the works.",
    "job_applied": "No applications out yet.",
    "job_interview": "No interviews yet. They'll come.",
    "job_declined": "No declines. Lucky you.",
    "job_archived": "Nothing archived.",
    # Events tabs
    "events_maybe": "No maybes right now.",
}
