# Course sites and tools for Brightspace (D2L)

Lesson pages written in Markdown, published as a website that shows inside Brightspace,
plus tools that work for any D2L course: a D2L import-package builder, narrated tutorial
videos, and accessible knowledge-check activities. Quizzes, dropboxes, discussions and
grades stay in D2L.

## What's where

```
toolkit/                       shared by every course (edit once, every course gets it)
  site/mkdocs-base.yml           theme, Markdown features, plugins
  site/theme/                    lesson-page template, assets/extra.css, assets/embed.js
  site/hooks.py                  serves shared activity files to every unit
  activities/activity-a11y.js    keyboard/touch/screen-reader support for knowledge checks
  d2l-package/                   builds any unit as a D2L import package
  tutorial-builder/              renders narrated Thonny-style walkthrough videos
  guides/                        embedding in D2L, importing a package

courses/
  ics3u/                         one folder per course
    mkdocs.yml                     course name, address, colours, lesson menu (nav)
    docs/                          the lessons: docs/unit-N/*.md, activities/, videos/
    tutorial-specs/                video scripts (JSON) for the tutorial builder
    private/                       NOT committed: raw D2L exports, course brief
  ics4u/                         starts Feb 2027 (stub)
```

## Raw D2L exports and course briefs (private)

This repository is public, so raw Brightspace exports and course briefs never go in it.

- **In the Claude project:** put them in the project files under the course code:
  `ICS4U/d2l-export/` for the export, `ICS4U/course-brief.md` for the brief
  (ICS3U's are in `ICS3U/`). Attaching the file in the project chat works too.
- **On your own computer:** `courses/<code>/private/` is ignored by git, so you can keep
  copies there safely. `*.imscc` and `D2LExport_*.zip` files are ignored anywhere.

Which export: **Course Admin > Import / Export / Copy Components > Export Components**,
select all components, and include course files. That full `.zip` has everything
(content, quizzes and question library, rubrics, dropboxes, discussions, grade items).
The Common Cartridge `.imscc` has content pages only, so it is optional.

## Working on a course

Preview on your own computer:

```
pip install -r requirements.txt
cd courses/ics3u
mkdocs serve
```

Open http://127.0.0.1:8000, and add `?embed=1` to any address to see the compact layout
students get inside D2L. Saving a change to `main` republishes the site in about a minute.

- **Edit a lesson:** open its `.md` file under `courses/<code>/docs/`. Callout boxes:
  `!!! abstract "Learning goals"`, `!!! warning "Title"`, `!!! success "Title"`, with
  the text indented 4 spaces underneath. Code goes between ```` ```python ```` and ```` ``` ````.
- **Add a lesson:** copy an existing lesson file and add it to `nav:` in the course's `mkdocs.yml`.
- **Add a knowledge check:** `docs/unit-N/activities/<name>/index.html`, and load
  `<script src="../activity-a11y.js"></script>` after the activity's own script. The
  site and the D2L package both supply that file from `toolkit/activities/`.
- **Build a D2L package for a unit:**
  `python toolkit/d2l-package/build_d2l_package.py ics3u unit-5` → `dist/ICS3U-Unit5-D2L-package.zip`.
  See `toolkit/guides/IMPORTING-D2L-PACKAGE.md`.
- **Embed a lesson in D2L:** `toolkit/guides/EMBEDDING-IN-D2L.md`.
- **Make a tutorial video:** `toolkit/tutorial-builder/README.md`; put the spec in
  `courses/<code>/tutorial-specs/` and the finished video in `docs/unit-N/videos/<lesson>/`.

## Adding a course

1. Copy `courses/ics4u/` to `courses/<code>/` (lowercase course code).
2. In its `mkdocs.yml`, set `site_name`, `site_description`, `site_url`, `extra.course.code`
   and the colours. Leave the `INHERIT:` line as it is.
3. Write lessons under `docs/` and list them in `nav:`.

## Publishing more than one course

GitHub Pages gives this repository one address. Today ICS3U is published at
https://holmesjw.github.io/ics3u/ (unchanged); other courses are built and checked on
every push but not published yet. How ICS4U gets its own address is still to be decided.

## Accessibility (AODA / WCAG 2.0 AA)

- Real headings, lists and code blocks, light and dark mode, and layouts from phone to desktop.
- Every iframe has a `title`; every embed has an "open in a new tab" link.
- Videos have English captions on by default and a full transcript on the page.
- `activity-a11y.js` adds keyboard/touch alternatives to drag-and-drop and announces feedback.

## Notes

- Built with MkDocs + Material for MkDocs. Material is in maintenance until May 2027;
  its successor, Zensical, reads the same `mkdocs.yml`, so switching later is small.
- Knowledge checks on the site are practice only and report nothing. Nothing about
  students is stored on the site.
