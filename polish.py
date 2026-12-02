"""


It does three things, and is safe to run more than once:
  1. Adds a description, link-preview text (title + description, no image),
     a theme colour and a favicon to every page's <head>.
  2. Turns each page's big hero heading into a real <h1>
     (one <h1> per page, which screen readers and search engines expect).
  3. Updates style.css so the <h1> looks exactly like the old <h2>.

Needs favicon.png and apple-touch-icon.png in the same folder.
If you ran an earlier version of this script, running this one cleans that up
(switches the favicon and removes the preview image tags).
"""

import pathlib
import re

SITE = "https://hivector.github.io/1st-year/"

ICON_TAGS = (
    '<link rel="icon" href="favicon.png" type="image/png">\n'
    '    <link rel="apple-touch-icon" href="apple-touch-icon.png">'
)

PAGES = {
    "index.html": "Syllabus, previous year papers, exam documents and class timetables for SATI Vidisha first-year students.",
    "syllabus.html": "First-year syllabus for SATI. Semester one and two, one PDF per subject.",
    "pyq.html": "Previous year question papers for first-year subjects, grouped by year, with search and ZIP download.",
    "exams.html": "Exam timetable, academic calendar, grading system and marking schemes for first-year students.",
    "timetable.html": "Branch-wise class timetables for first-year students.",
    "about.html": "About the first-year archive, a student-made collection of syllabus, papers and exam documents.",
}

for name, description in PAGES.items():

    path = pathlib.Path(name)

    if not path.exists():
        print("skipped (not found):", name)
        continue

    html = path.read_text(encoding="utf-8")
    original = html

    # 1. Head tags
    if 'property="og:title"' not in html:

        match = re.search(r"<title>(.*?)</title>", html)

        if not match:
            print("skipped (no <title>):", name)
            continue

        title = match.group(1)
        url = SITE if name == "index.html" else SITE + name

        tags = f"""
    <meta name="description" content="{description}">
    <meta name="theme-color" content="#0a0a0a">
    {ICON_TAGS}

    <meta property="og:type" content="website">
    <meta property="og:site_name" content="SATI Archive">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{description}">
    <meta property="og:url" content="{url}">
    <meta name="twitter:card" content="summary">"""

        html = html.replace(match.group(0), match.group(0) + tags, 1)

    # Clean up after the earlier version of this script (no-ops otherwise)
    html = html.replace(
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">', ICON_TAGS
    )
    html = re.sub(r'\n[ \t]*<meta property="og:image"[^>]*>', "", html)
    html = html.replace('content="summary_large_image"', 'content="summary"')

    # 2. Hero heading: <h2> -> <h1>
    def to_h1(m):
        return m.group(0).replace("<h2", "<h1").replace("</h2>", "</h1>")

    html = re.sub(r'<section class="hero">.*?</section>', to_h1, html, flags=re.S)

    if html != original:
        path.write_text(html, encoding="utf-8")
        print("updated:", name)
    else:
        print("already done:", name)

# 3. CSS: make .hero h1 look like the old .hero h2
css = pathlib.Path("style.css")

if css.exists():
    text = css.read_text(encoding="utf-8")
    if ".hero h2" in text:
        css.write_text(text.replace(".hero h2", ".hero h1"), encoding="utf-8")
        print("updated: style.css")
    else:
        print("already done: style.css")

print("\nDone. Check with: git diff --stat")
