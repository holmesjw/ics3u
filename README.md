# ICS3U course site (Unit 5 pilot)

Lesson pages for ICS3U, written in Markdown and published as a static website that is
shown inside Brightspace (D2L). Quizzes, dropboxes, discussions and grades stay in D2L.

## What's where

```
mkdocs.yml                  site settings and the lesson menu (nav)
docs/index.md               course home page
docs/unit-5/index.md        Unit 5 overview
docs/unit-5/5.x-*.md        one file per lesson  <- edit these
docs/unit-5/activities/     knowledge-check mini apps (HTML/JS), one folder each
docs/unit-5/videos/         walkthrough videos + captions (.vtt) + transcripts
docs/assets/                site-wide CSS and JS (embedded layout, auto-sizing)
overrides/main.html         adds the "Open this lesson in a new tab" link
EMBEDDING-IN-D2L.md         how to put a lesson into a D2L content topic
tools/build_d2l_package.py  builds the same unit as a D2L import package (dist/)
IMPORTING-D2L-PACKAGE.md    how to import that package and compare the two options
```

## Editing a lesson

Open the lesson's `.md` file and edit the text. Markdown basics:

- `## Heading`, `**bold**`, `*italic*`, `` `code` ``
- Code samples go between ```` ```python ```` and ```` ``` ````
- Callout boxes: `!!! abstract "Learning goals"`, `!!! warning "Title"`,
  `!!! success "Title"`, with the box's text indented 4 spaces underneath.

When the site is on GitHub, saving a change (commit to `main`) republishes it in about a
minute, and every D2L topic that shows that page updates on its own. No re-uploading.

## Previewing on your own computer

```
pip install -r requirements.txt
mkdocs serve
```
Then open http://127.0.0.1:8000. Add `?embed=1` to any address to see the compact
layout students get inside D2L.

## Adding a lesson

1. Copy an existing lesson file, e.g. `docs/unit-5/5.3-changing-and-adding-items.md`.
2. Add it to the `nav:` list in `mkdocs.yml`.
3. Knowledge checks go in `docs/unit-5/activities/<name>/index.html`; add
   `<script src="../activity-a11y.js"></script>` after the activity's own script so it
   works with a keyboard and touch screen.

## Accessibility (AODA / WCAG 2.0 AA)

- Real headings, lists and code blocks (no styled `<div>`s), light and dark mode, and
  sizing that works from phone to desktop.
- Every iframe has a `title`; every embed has an "open in a new tab" link.
- Videos have English captions on by default and a full transcript on the page.
- `activity-a11y.js` adds keyboard/touch alternatives to the drag-and-drop activities
  and announces feedback to screen readers.

## Notes

- Built with MkDocs + Material for MkDocs. Material is in maintenance until May 2027;
  its successor, Zensical, reads this same `mkdocs.yml`, so switching later is small.
- The knowledge checks used to report a SCORM score to D2L. On this site they are
  practice only and report nothing. Nothing about students is stored on the site.
