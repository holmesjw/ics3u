# Importing a unit package into Brightspace (D2L)

The example below is ICS3U Unit 5; any course and unit works the same way.

## ICS3U Unit 5

`ICS3U-Unit5-D2L-package.zip` holds the same Unit 5 lessons as the website, as normal
D2L HTML topics. Rebuild it any time from the Markdown with
`python toolkit/d2l-package/build_d2l_package.py ics3u unit-5` (output goes to `dist/`).

## What it adds

- One new module: **Unit 5 Lists (package version)**, with 8 HTML topics (overview + 5.1–5.7).
- One new folder in Manage Files: `Unit5-package/` (pages, knowledge checks, videos, captions).
- Nothing else. It doesn't change your existing Unit 5 module, files, dropboxes, quizzes,
  discussions or grades.

## Steps

1. **Try it in a sandbox or dev course first if you have one.**
2. **Course Admin > Import / Export / Copy Components > Import Components > Start.**
3. Upload the zip. When D2L lists the components, choose **Select all components**, then **Continue**.
4. When it finishes, open **Content**. The new module is at the bottom. Set it to
   **hidden** (draft) while you compare it with the current module and the website.

## Comparing the two options

| | Website (embedded) | D2L package |
|---|---|---|
| Updating a lesson | Edit the Markdown; live in ~1 minute everywhere | Edit the Markdown, rebuild, re-import (or edit in D2L and lose sync) |
| Completion tracking | Topic opened | Topic opened (same) |
| Works if the site is down | No | Yes |
| Students need to leave D2L | No (shown inside D2L) | No |
| Video storage | Website host | D2L course files |

## Things to check after importing

- The videos play and the **CC** button shows captions (D2L sometimes serves `.vtt` files
  with the wrong type; if captions are missing, tell Claude).
- The knowledge checks load inside each topic.
- If you re-import an updated package, delete the old module and `Unit5-package/`
  folder first, or D2L will make a second copy.
