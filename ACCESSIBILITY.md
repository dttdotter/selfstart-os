# Accessibility

Your notes and your dashboard should be usable by people with disabilities, including people who use assistive technology. We want everyone to be able to read, adapt, and contribute to this starter without needing a particular app or way of working.

## Scope and current status

This project is a collection of Markdown documents, templates, and AI skills, plus a dashboard: HTML pages built from the Markdown by `scripts/build_dashboard.py`. The core practice remains readable in a plain text editor without the dashboard, Copilot, or a plugin. See [README.md](README.md) and [ARCHITECTURE.md](ARCHITECTURE.md) for the project structure and portability principles.

As of 2026-10-22, this statement does not establish accessibility conformance or verified screen reader support. Accessibility also depends on the editor, Markdown renderer, or AI app you choose; this repository cannot guarantee those tools' behavior.

## Contributing accessible content

When adding or changing documentation, templates, or skills:

- Use descriptive headings in a logical hierarchy and links that make sense out of context.
- Keep instructions clear, concise, and available as text, not only in an image, diagram, or recording.
- Add meaningful text alternatives for informative images. Explain diagrams in nearby prose.
- Keep tables simple, with column headers. Prefer a list or prose when a table would be difficult to navigate.
- Do not rely on color, symbols, or visual position alone to communicate meaning.
- Keep the practice usable without a specific app, plugin, or AI model.

For documentation changes, check both the source and rendered Markdown. Check heading navigation, link purpose, and whether the content remains understandable without diagrams. When checking with a keyboard or screen reader, record the tool and environment used and any barriers found; do not treat an automated check alone as proof of accessibility.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the broader contribution guidelines.

## Reporting a barrier

**[Report a barrier, no account needed](https://dottdotter.com/accessibility.html#report-selfstart)**: a short form on Dott's site that goes straight to Dott, who maintains SelfStart OS. Your name is optional.

Or, if you have a GitHub account, [open an accessibility issue on GitHub](https://github.com/dttdotter/selfstart-os/issues/new?title=Accessibility%3A%20&body=%2A%2AWhat%20were%20you%20trying%20to%20do%2C%20and%20where%3F%2A%2A%20%28the%20file%2C%20page%2C%20or%20section%29%0A%0A%0A%2A%2AWhat%20happened%2C%20and%20what%20did%20you%20expect%20instead%3F%2A%2A%0A%0A%0A%2A%2AYour%20editor%20or%20browser%2A%2A%20%28and%2C%20if%20it%20helps%2C%20your%20assistive%20technology%20and%20its%20version%29%0A%0A%0A%2A%2AAn%20idea%20for%20fixing%20it%2A%2A%20%28optional%29%0A%0A%0AYou%20don%27t%20need%20to%20share%20a%20disability%20or%20diagnosis.%20Please%20leave%20out%20private%20notes%2C%20other%20people%27s%20information%2C%20and%20passwords.), with these questions ready to answer.

Include what you can:

- The affected file or section and what you were trying to do.
- What happened and what you expected instead.
- Your editor or browser and, if relevant, assistive technology and version.
- A suggested improvement, if you have one.

You do not need to disclose a disability or diagnosis. Share only a minimal, sanitized example, never your private notes, other people's information, credentials, or private message transcripts. Follow [PRIVACY.md](PRIVACY.md).

## Reference

This statement draws on the [Open Source Accessibility Framework](https://github.com/open-source-accessibility/Open-Source-Accessibility-Framework), consulted on 2026-10-22. It is a starting point for incremental improvement, not a claim of certification or completion of the framework.

## The dashboard, feature by feature

The dashboard pages are built to work for as many people as possible. The screenshots show the made-up example, Airyka Acorn.

### Settings you can change on any page

Open Settings (the sliders button at the top right) for:

- **Theme:** System, Light, or Dark. System follows your computer.
- **Vibe:** five color and type themes, each with a light and dark version.
- **High contrast:** solid borders on every card and button, and stronger colors.
- **Boot screen:** turn the opening animation off.
- **Animations:** turn motion off everywhere. It starts off if your computer asks for reduced motion.

Your choices are remembered in your browser.

![The Settings panel open over the dashboard: Theme (System, Light, Dark), Vibe (Breton, Garden, Asawa, Lavender, Terminal), and switches for High contrast, Boot screen, and Animations.](docs/images/settings.png)

### Keyboard and focus

Everything works by keyboard. Tab moves through every link, button, and field in reading order, and a thick focus ring shows where you are. Menus and dialogs close with Escape and return focus to the button that opened them. Each page starts with a skip link to the main content.

![The dashboard with the A clear day tile focused, showing a thick ring around it.](docs/images/focus.png)

### High contrast

High contrast in Settings adds solid borders to every card, button, and tile, and uses stronger color for text and icons. In Windows High Contrast and other forced colors modes, the pages use your system's colors.

![The dashboard with high contrast on: every card and button has a solid outline.](docs/images/high-contrast.png)

### Motion

Motion is never needed to use anything. The welcome's seeds and seedling, the boot screen, and other small animations stay still when your computer asks for reduced motion, or when Animations is off in Settings. Then everything appears in its finished state.

### Light, dark, and five vibes

Every vibe has a light and dark version, and text meets WCAG AA contrast against its real background in all ten. `zsh scripts/check_contrast.sh` checks this in headless Chrome after any change to colors or styles, and anything it flags gets fixed.

![The same dashboard in the five vibes: Breton, Garden, Asawa, Lavender, and Terminal.](docs/images/vibes.png)

### Phones and zoom

Pages reflow to a single column on a narrow screen or at high zoom, with no sideways scrolling, and side gutters that grow with the window.

![The dashboard at phone width, in one column.](docs/images/phone.png)

### Screen readers

- Pages use headings in order, landmarks, and labeled regions, so you can move by heading or region.
- Buttons and links say what they do, even when they show only an icon.
- Decorative pictures, like the hand-drawn sketches and the seeds, are hidden from screen readers. The OS badge in the logo and headings is read as "OS".
- Saving, moving a card, and other changes are announced in a polite live region.

### Clear choices

- Each page has one primary button, so the most important action is always clear. Everything else is secondary.
- Color never carries meaning alone: states also have a word or an icon, like Goal met or On track.
- Pulldown menus have room for their arrow, and fields are large with visible labels.
- The SelfStart wordmark uses Atkinson Hyperlegible Next, a typeface designed for low vision readers.
- Buttons that would change your notes still work when a page is opened as a file: they say how to start SelfStart OS, or copy a prompt instead.

These are design goals checked by hand and by script, not a conformance claim. If something gets in your way, please report it as above.

---

SelfStart OS grows out of [Leadership OS starter](https://github.com/alliethu/leadership-os-starter) by [Allie Thu](https://alliethu.com/tinkering/leadership-os). Thank you, Allie.
