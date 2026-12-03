"""
Tidies the project folder. Run it once from the project folder (next to index.html):

    python reorganize.py

Before:  everything loose in the main folder.
After:
    index.html, syllabus.html, pyq.html, exams.html, timetable.html, about.html
    README.md
    assets/css/style.css
    assets/js/        nav.js viewer.js pyq.js syllabus.js semesters.js exams.js timetable.js learn.js
    assets/icons/     favicon.png apple-touch-icon.png
    tools/            make_zips.py
    pyq/ syllabus/ exams/ timetable/    (the PDFs, left exactly where they are)
    .github/workflows/build-zips.yml

The PDF folders and the six page URLs do not move, so no shared link breaks.
It also rewrites every path that points at a moved file. Safe to run twice.
"""

import pathlib
import re
import shutil
import subprocess

JS_FILES = ["nav.js", "viewer.js", "pyq.js", "syllabus.js",
            "semesters.js", "exams.js", "timetable.js", "learn.js"]


def move(src, dst):
    s, d = pathlib.Path(src), pathlib.Path(dst)
    if not s.exists():
        return
    d.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(["git", "mv", src, dst], check=True, capture_output=True)
    except Exception:
        shutil.move(src, dst)  # not tracked by git yet
    print("moved  ", src, "->", dst)


def rewrite(path, pairs, regex=False):
    p = pathlib.Path(path)
    if not p.exists():
        return
    text = p.read_text(encoding="utf-8")
    new = text
    for old, repl in pairs:
        new = re.sub(old, repl, new) if regex else new.replace(old, repl)
    if new != text:
        p.write_text(new, encoding="utf-8")
        print("edited ", path)


# 1. Move files
move("style.css", "assets/css/style.css")
for name in JS_FILES:
    move(name, "assets/js/" + name)
move("favicon.png", "assets/icons/favicon.png")
move("apple-touch-icon.png", "assets/icons/apple-touch-icon.png")
move("make_zips.py", "tools/make_zips.py")

# 2. Point every page at the new locations
js_names = "|".join(re.escape(n[:-3]) for n in JS_FILES)
for page in sorted(pathlib.Path(".").glob("*.html")):
    rewrite(page, [
        (r'href="style\.css(\?[^"]*)?"', r'href="assets/css/style.css\1"'),
        (r'src="(' + js_names + r')\.js(\?[^"]*)?"', r'src="assets/js/\1.js\2"'),
        (r'href="favicon\.png"', 'href="assets/icons/favicon.png"'),
        (r'href="apple-touch-icon\.png"', 'href="assets/icons/apple-touch-icon.png"'),
    ], regex=True)

# 3. CSS: font files (only if the fonts folder is still used)
rewrite("assets/css/style.css", [
    (r"url\((['\"])fonts/", r"url(\1../../fonts/"),
], regex=True)

# 4. ZIP script and workflow
rewrite("tools/make_zips.py", [('JS_FILE = "pyq.js"', 'JS_FILE = "assets/js/pyq.js"')])
rewrite(".github/workflows/build-zips.yml", [
    ("python make_zips.py", "python tools/make_zips.py"),
    ('"pyq.js"', '"assets/js/pyq.js"'),
    ('"make_zips.py"', '"tools/make_zips.py"'),
])

# 5. Old unused files
for old in ["style-old.css", "script.js"]:
    p = pathlib.Path(old)
    if p.exists():
        try:
            subprocess.run(["git", "rm", "-q", old], check=True, capture_output=True)
        except Exception:
            p.unlink()
        print("removed", old)

print("\nDone. Check with: git status")
print("From now on, rebuild ZIPs with:  python tools/make_zips.py")
