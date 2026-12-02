# Showing a lesson page inside Brightspace (D2L)

Each lesson has its own address, for example
`https://<your-site>/unit-5/5.6-power-tools-for-lists/`. Copy it from the address bar
when you have the lesson open.

When a page is shown inside D2L it switches to a compact layout automatically: no site
menu or header, just the lesson, with an "Open this lesson in a new tab" link at the top.

## Option A (recommended): a Link topic

1. In the Unit 5 module, click **Upload / Create > Create a Link**.
2. **Title:** the lesson name, e.g. `5.6 Power Tools for Lists`.
3. **URL:** the lesson address.
4. Leave **Open as External Resource** *unchecked*, so the page shows inside D2L.
5. Click **Create**. Then set release dates and conditions on the topic as usual.

D2L gives a Link topic the full content area, so students see the whole page with no
inner scroll box.

## Option B: inside an existing HTML topic

Use this if you want D2L text around the lesson (for example a due-date reminder above it).

1. Edit the topic, click **Insert Stuff > Enter Embed Code**, and paste:

   ```html
   <iframe src="https://<your-site>/unit-5/5.6-power-tools-for-lists/"
           title="5.6 Power Tools for Lists lesson"
           style="width:100%; height:2400px; border:0;" allowfullscreen></iframe>
   <p><a href="https://<your-site>/unit-5/5.6-power-tools-for-lists/" target="_blank">Open this lesson in a new tab</a></p>
   ```

2. Adjust the height so the lesson fits without an inner scroll bar.

## Things to know

- **Completion tracking:** D2L records that a student opened the topic, not how far
  they read. Release conditions work the same way they do now.
- **Assessments stay in D2L:** keep 5.8 and 5.9 as dropbox topics, the Code Showcase as a
  discussion, and quizzes in Quizzes. Lesson pages link students there.
- **Knowledge checks no longer report to the gradebook.** They were SCORM packages that
  sent a practice score to D2L. If you were using those scores, keep that activity as a
  D2L SCORM topic instead.
- **If a page shows blank inside D2L,** use the "Open as External Resource" option on the
  Link topic (opens in a new tab) and tell Claude, so we can check the site's settings.
