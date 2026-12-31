---
id: proj-sitecheck
title: Project: the site check in a window
part: programming
order: 1150
minutes: 40
needs: [textual-widgets, web-publish]
---
## idea
`publish.py` builds `~/code/public`, and you then look at it in a browser and believe it is whole. Looking finds what you look at. A link on a page you did not open, a file that slipped in, a path that starts with `/`: each stays unseen until a visitor meets it. This project writes the looking down as a program, so that it is done the same way every time, on every file.

No idea in it is new. It joins the regular expressions, paths, tests, exit codes and Textual of earlier lessons. Build it in five pieces, in a folder of its own, `~/code/sitecheck`:

1. The tests, first: `test_sitecheck.py` says what the check must find, on tiny sites the tests build themselves.
2. The check: `sitecheck.py` holds one function, `check(folder)`. It gives back a report: the number of files, their bytes, the name of the largest, and a list of problems.
3. The command: run alone, the same file prints the report and ends with exit code 1 when there is a problem.
4. The screen: `site_tui.py`, a Textual app that shows the report in the desktop's colours, and checks again on `r`.
5. A test that drives the screen with a pilot.

Three kinds of problem come straight from the last lessons. A file is missing: a page names it and it is not in the folder. A reference leaves the folder: it starts with `/`. A stray lies in the folder: anything that is not a page, a stylesheet, a script or a picture.

The order of the pieces is the point. `check` knows nothing of terminals, colours or keys. It takes a folder and returns data. So a test can call it, a script can call it, and a screen can call it, and none of them needs the others.

```term tmp_path
a parameter that a pytest test function may name. pytest then makes a fresh, empty folder for that one test and passes its path, as a `Path`. A test can write any files there, and no test sees the files of another.
```

With `tmp_path` a test builds a site of two files, runs `check` on it, and compares the report with what it should be. Your real site is never touched by a test.

## example
The heart of the check is one question about each reference in a page: is this a file of the folder, and which one? This script asks it for a few lines of HTML. Save it as `refs.py` in `~/code/sitecheck` and predict the word for each of the seven:

```python
import re

page = """<link rel="stylesheet" href="style.css">
<a href="log.html#day-2">Log</a> <a href="/books">Books</a>
<a href="https://voidlinux.org/">Void</a> <a href="#top">Top</a>
<ul hx-get="/authors"></ul> <img src="seal.svg" alt="">"""

for ref in re.findall(r'(?:href|src|hx-get)="([^"]*)"', page):
    if ref.startswith(("http://", "https://", "#")):
        kind = "not a file of this folder"
    elif ref.startswith("/"):
        kind = "leaves the folder"
    else:
        kind = "the file " + ref.split("#")[0]
    print(ref.ljust(22), kind)
```

```bash
mkdir -p ~/code/sitecheck && cd ~/code/sitecheck
python3 refs.py
```

```output
style.css              the file style.css
log.html#day-2         the file log.html
/books                 leaves the folder
https://voidlinux.org/ not a file of this folder
#top                   not a file of this folder
/authors               leaves the folder
seal.svg               the file seal.svg
```

- The pattern reads: one of three attribute names, then `="`, then everything up to the next quote. `(?:...)` groups the three names without keeping them, so `findall` returns only the part in the plain brackets: the value.
- `startswith` takes a tuple and answers True if the text starts with any of them. A full URL points to another site. A reference that is only `#top` points into the page itself.
- `log.html#day-2` is the file `log.html`. The part after `#` names a place inside the page and is never sent to a server, so it is cut off before the file is looked for. A check that forgets this calls a good link broken.
- `hx-get` is read like `href`: on a file server, what htmx asks for must be a file too.

## deeper
One function, three users:

```picture
                      sitecheck.py
                      check(folder)  -->  Report
                         ^       ^       ^
                         |       |       |
  the command            |       |       |          site_tui.py
  prints the report,  ---+       |       +---  shows the report,
  exit code 0 or 1               |             r checks again
                                 |
                      test_sitecheck.py
                      builds a folder in tmp_path,
                      compares the Report
```

The report is data, not text. Had `check` printed its findings, the screen would have to read printed lines back, and a test would compare long strings that break when a word changes. A dataclass with four fields can be compared with `==`, field by field, which is the `__eq__` it was given for free.

The exit code turns the command into a part for other programs. `python3 sitecheck.py ~/code/public && echo ready` prints `ready` only for a clean folder, by the rule of `&&` you know from bash. A build script can refuse to go on in the same way.

The screen has one method that changes it, `action_recheck`, and that method runs at the start and on `r`. A reactive value earns its place when several methods change one thing. Here a plain method is enough, and simpler to read.

The test of the screen does what you would do by hand: it makes a broken folder, starts the app on it, looks at the list, repairs the folder, presses `r` and looks again. A pilot inside a pytest test needs no new tool. The test function is plain, and it runs an `async def` of its own with `asyncio.run`.

The limits belong to the tool's truth. A regular expression is not a browser. It misses a value in single quotes, finds a link inside a comment, and cannot know of a request that a script builds while it runs. `check` reads one folder and no folders inside it. And a clean report says that these three kinds of fault were not found, not that the site is good: whether the words are right, the `alt` true and the colours readable is still yours to judge. A check narrows where you must look. It does not replace looking.

## exercise
Work in `~/code/sitecheck`. Run the tests after every piece.

1. Piece 1, the tests. Write `test_sitecheck.py`. Import `check` from `sitecheck`. Write a helper `make(folder, pages)` that takes a dictionary of file names and texts and writes each file into the folder. Then three tests, each with the parameter `tmp_path`: a site of two pages that link to each other has 2 files and no problems; a page with `<img src="seal.svg" alt="">` and no such file has the one problem `missing: index.html: seal.svg`; a page with `<ul hx-get="/books"></ul>` has the one problem `leaves the folder: index.html: /books`. Predict what `uvx pytest -q` says now, and run it.
2. Piece 2, the check. Write `sitecheck.py`: a dataclass `Report` with `files`, `total`, `largest` and `problems`; a function `size(path)`; and `check(folder)`. It lists the files of the folder, sorted. For each `.html` page it takes the references as in the example, but looks for the file with `(folder / ref).is_file()`, without cutting anything off. Run the tests until all three pass.
3. Piece 3, the command. Under `if __name__ == "__main__":`, check the folder named in `sys.argv[1]`, print one line like `8 files, 57295 bytes, the largest is htmx.min.js`, then each problem, and leave with `sys.exit(1)` if there are problems, else 0. Predict what it prints for `~/code/public`, and for `~/code/web`. Run both, with `echo $?` after each.
4. A new rule, test first. Write a test: `index.html` and a file `todo.txt` give the one problem `stray: todo.txt`. See it fail. Then make it pass: everything in the folder that is a folder itself, or whose `suffix` is not one of `.html`, `.css`, `.js`, `.svg`, is a stray.
5. A fault, test first. A link `log.html#day-2` to a page that exists must be no problem. Write the test, predict what the failing run shows, run it, and repair `check`.
6. Piece 4, the screen. Write `site_tui.py`: a class attribute `folder = Path.home() / "code" / "public"`; two Statics with the ids `summary` and `problems`, and a Footer; a binding from `r` to `recheck`; `on_mount` calls `self.action_recheck()`. That action runs `check`, updates both Statics, shows `no problems` for an empty list, and sets the class `bad` on `#problems` with `set_class(len(report.problems) > 0, "bad")`. The CSS: the desktop's ground and text, the summary in `#8f8f8f`, the problems in green `#62b086`, and in red `#f58e84` with the class `bad`. Run it with `uv run --with textual site_tui.py`.
7. Break the site and predict. In a second terminal, `rm ~/code/public/seal.svg`, then press `r` in the app. How many lines turn up, and why that many? Build the folder again with `uv run python3 publish.py` in `~/code/shelf-server`, and press `r`.
8. Piece 5. Write `test_site_tui.py`: one test that does step 7 in a `tmp_path`, with a pilot. Set `app.folder = tmp_path` before `run_test`. Run all tests with `uvx --with textual pytest -q`.

```hint
For step 1, think about what Python does at the import line
when there is no sitecheck.py yet. max(files, key=size) gives
the largest file; guard it for an empty folder. For step 5, the
part after # never names a file: ref.split("#")[0] is what is
left. For step 7, count the pages that show the seal.
```

```answer
1. One error and no test run: ModuleNotFoundError: No module
   named 'sitecheck'. The tests are written against a file that
   does not exist yet. That is the first red.

sitecheck.py, after step 5:

import re
import sys
from dataclasses import dataclass
from pathlib import Path

ALLOWED = {".html", ".css", ".js", ".svg"}


@dataclass
class Report:
    files: int
    total: int
    largest: str
    problems: list[str]


def size(path):
    return path.stat().st_size


def check(folder):
    folder = Path(folder)
    entries = sorted(folder.iterdir())
    files = [p for p in entries if p.is_file()]
    problems = []
    for entry in entries:
        if entry.is_dir() or entry.suffix not in ALLOWED:
            problems.append(f"stray: {entry.name}")
    for page in files:
        if page.suffix != ".html":
            continue
        refs = re.findall(r'(?:href|src|hx-get)="([^"]*)"',
                          page.read_text())
        for ref in refs:
            if ref.startswith(("http://", "https://", "#")):
                continue
            if ref.startswith("/"):
                problems.append(
                    f"leaves the folder: {page.name}: {ref}")
            elif not (folder / ref.split("#")[0]).is_file():
                problems.append(f"missing: {page.name}: {ref}")
    largest = max(files, key=size).name if files else ""
    total = sum(size(p) for p in files)
    return Report(len(files), total, largest, problems)


if __name__ == "__main__":
    report = check(sys.argv[1])
    print(f"{report.files} files, {report.total} bytes,",
          f"the largest is {report.largest}")
    for line in report.problems:
        print(line)
    sys.exit(1 if report.problems else 0)

test_sitecheck.py:

from sitecheck import check


def make(folder, pages):
    for name, text in pages.items():
        (folder / name).write_text(text)


def test_clean(tmp_path):
    make(tmp_path, {"index.html": '<a href="log.html">Log</a>',
                    "log.html": '<a href="index.html">Home</a>'})
    report = check(tmp_path)
    assert report.files == 2
    assert report.problems == []


def test_missing(tmp_path):
    make(tmp_path, {"index.html": '<img src="seal.svg" alt="">'})
    assert check(tmp_path).problems == [
        "missing: index.html: seal.svg"]


def test_leaves(tmp_path):
    make(tmp_path, {"index.html": '<ul hx-get="/books"></ul>'})
    assert check(tmp_path).problems == [
        "leaves the folder: index.html: /books"]


def test_stray(tmp_path):
    make(tmp_path, {"index.html": "<p>Hello</p>", "todo.txt": "bank"})
    assert check(tmp_path).problems == ["stray: todo.txt"]


def test_part_of_a_page(tmp_path):
    make(tmp_path, {"index.html": '<a href="log.html#day-2">Day 2</a>',
                    "log.html": '<h2 id="day-2">Day 2</h2>'})
    assert check(tmp_path).problems == []

3. ~/code/public, with your own number of bytes, and exit 0:
   8 files, 57295 bytes, the largest is htmx.min.js

   ~/code/web, exit 1. The first line counts more files if
   practice pages of earlier lessons still lie there, and they
   may add lines of their own. These two are always among them:
   leaves the folder: index.html: /books
   leaves the folder: shelf.html: /authors

   The working folder asks a program for its two lists. That is
   what the build replaces, and the check says so.

5. One test fails, and pytest shows both sides of the ==:
   Left contains one more item:
   'missing: index.html: log.html#day-2'
   The check looked for a file with a # in its name. Cutting
   the reference at the # repairs it, and five tests pass.

site_tui.py:

from pathlib import Path

from textual.app import App
from textual.widgets import Footer, Static

from sitecheck import check


class SiteCheck(App):
    CSS = """
    Screen { background: #000000; color: #cccccc; }
    #summary { color: #8f8f8f; }
    #problems { color: #62b086; }
    #problems.bad { color: #f58e84; }
    """
    BINDINGS = [("r", "recheck", "Check again")]

    folder = Path.home() / "code" / "public"

    def compose(self):
        yield Static(id="summary")
        yield Static(id="problems")
        yield Footer()

    def on_mount(self):
        self.action_recheck()

    def action_recheck(self):
        report = check(self.folder)
        self.query_one("#summary").update(
            f"{report.files} files, {report.total} bytes, "
            f"the largest is {report.largest}")
        problems = self.query_one("#problems")
        problems.update("\n".join(report.problems) or "no problems")
        problems.set_class(len(report.problems) > 0, "bad")


if __name__ == "__main__":
    SiteCheck().run()

7. Three red lines: missing: index.html: seal.svg, and the same
   for log.html and shelf.html. One file is gone, and three
   pages name it. The summary says 7 files. After the build and
   r, the list is one green line again: no problems. Neither of
   your two files changed: they show what is in the folder.

8. test_site_tui.py:

import asyncio

from site_tui import SiteCheck


def test_red_then_green(tmp_path):
    (tmp_path / "index.html").write_text('<img src="seal.svg" alt="">')

    async def drive():
        app = SiteCheck()
        app.folder = tmp_path
        async with app.run_test() as pilot:
            problems = app.query_one("#problems")
            assert problems.has_class("bad")
            assert problems.content == "missing: index.html: seal.svg"
            (tmp_path / "seal.svg").write_text("<svg/>")
            await pilot.press("r")
            assert not problems.has_class("bad")
            assert problems.content == "no problems"

    asyncio.run(drive())

   uvx --with textual pytest -q ends with: 6 passed
```

## quiz
```quiz
q: A function that checks a folder of web pages could print its findings, or return them as a data object. A command, a test and a screen should all use it. Why is returning data the better design?
a: Each user needs the findings in a different form: the command prints lines, the screen fills widgets, the test compares values. If the function printed, the other two would have to read printed text back, and every change of a word would break them. Returned data can be formatted by each user in its own way, and a test can compare it exactly with `==`.
```

```quiz
q: A link checker looks for the file named by each `href`. A page links to `log.html#day-2`, and `log.html` exists. A careless checker reports the link as broken. What did it forget?
a: The part after `#` is not part of the file's name. It names a place inside the page, the browser handles it by itself, and it is never sent to a server. The checker must cut the reference at the `#` and look for `log.html`. An `href` that is only `#top` names no file at all and should be skipped.
```

```quiz
q: A pytest test function is written as `def test_missing(tmp_path):`. Where does `tmp_path` come from, and why is it better for a test of file-handling code than a folder in your home?
a: pytest sees the parameter's name and passes a fresh, empty folder that it made for this one test, as a `Path`. The test builds exactly the files it needs there, so its result does not depend on what happens to lie in a real folder, no test sees another test's files, and nothing of yours can be damaged.
```

```quiz
q: A script `sitecheck.py` ends with `sys.exit(1 if report.problems else 0)`. What does `python3 sitecheck.py public && echo ready` print for a folder with a missing file, and why?
a: It prints the report and no `ready`. A missing file makes the list of problems non-empty, so the script ends with exit code 1. In bash, `&&` runs the command on its right only when the one on its left ended with 0. The exit code lets other programs act on the result without reading the printed text.
```

```quiz
q: A link check built on a regular expression reports "no problems" for a site. Name two faults of the site that such a tool cannot have ruled out, and say why.
a: Any two of these. A request that a script builds while it runs: the text of the page does not hold it. A reference written in single quotes, if the pattern looks for double quotes. Pages in folders inside the folder, if only the top is read. And everything that is not a matter of files: a wrong word, an `alt` that describes the wrong picture. A clean report means only that the faults it looks for were not found.
```

## mistakes
- Importing Textual in `sitecheck.py`, or printing inside `check`. The plain command and the tests then need a terminal app, or have to read printed text. Keep the function free of both: it takes a folder and returns a report.
- Writing the code first and the tests "later". A test that has never failed has not shown that it can. Write the test, see it fail, then make it pass.
- Testing against `~/code/public`. The test passes or fails with whatever is in that folder today. Build the files the test needs in `tmp_path`.
- Running `uvx pytest -q` once `test_site_tui.py` exists. It stops with "No module named 'textual'". Add `--with textual`, as with `uv run`.
- Reading a clean report as proof. The tool finds three kinds of fault in one folder. Open the pages too.

## recap
- A check written as a program looks at every file the same way every time; your eyes look only where you look.
- Keep the working part a function that takes input and returns data; commands, tests and screens are thin layers around it.
- A test builds its own small world in `tmp_path` and compares the result exactly.
- Write the failing test first for each new rule and each fault found.
- An exit code makes a tool usable by other programs, and a pilot makes a screen testable without a terminal.

## next
Next comes a different kind of language: your first C program, which `gcc` turns into machine code before it runs.
