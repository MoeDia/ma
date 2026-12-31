#!/usr/bin/env python3
"""Build the offline learning site from site/ into rootfs/usr/local/share/learn/.

Lessons are Markdown files in the format of docs/lesson-format.md. Standard library only.
  build-site.py          build
  build-site.py --check  build into a temporary folder and fail if the committed site differs
  build-site.py --lint [ID...]  say where lessons fall short of the format's measures (all, or those named)
"""
import filecmp
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site"
OUT = ROOT / "rootfs/usr/local/share/learn"
PARTS = [("system", "Linux and this system"), ("programming", "Programming"), ("agents", "Agents"),
         ("projects", "Projects"), ("typing", "Typing"), ("chess", "Chess")]
SECTIONS = ["idea", "example", "deeper", "exercise", "quiz", "mistakes", "recap", "next"]
SHORT = ["idea", "example", "exercise", "quiz", "mistakes", "next"]   # lessons not yet deepened
RECALL = (1, 6, 24)   # a lesson asks again one question from the lessons this many places before it
HIDDEN = {"answer": "show answer", "hint": "show hint"}


class LessonError(Exception):
    pass


def inline(text: str) -> str:
    """Inline Markdown: `code`, **bold**, [text](https://url). Everything else is escaped."""
    out, pos = [], 0
    for m in re.finditer(r"`([^`]+)`|\*\*([^*]+)\*\*|\[([^\]]+)\]\((https?://[^)\s]+)\)", text):
        out.append(html.escape(text[pos:m.start()]))
        if m.group(1) is not None:
            out.append(f"<code>{html.escape(m.group(1))}</code>")
        elif m.group(2) is not None:
            out.append(f"<strong>{html.escape(m.group(2))}</strong>")
        else:
            out.append(f'<a href="{html.escape(m.group(4))}">{html.escape(m.group(3))}</a>')
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return "".join(out)


def block(kind: str, arg: str, body: str) -> str:
    """One fenced block."""
    esc = html.escape(body.rstrip("\n"))
    if kind == "quiz":
        q = re.search(r"^q:\s*(.*)$", body, re.M)
        a = re.search(r"^a:\s*(.*(?:\n(?!q:).*)*)", body, re.M)
        if not q or not a:
            raise LessonError("quiz block needs q: and a:")
        return (f'<div class="quiz"><p>{inline(q.group(1))}</p>'
                f'<details><summary>show answer</summary><p>{inline(a.group(1).strip())}</p></details></div>')
    if kind in HIDDEN:
        return f'<details class="{kind}"><summary>{HIDDEN[kind]}</summary><pre>{esc}</pre></details>'
    if kind == "term":
        return f'<p class="term"><dfn>{html.escape(arg)}</dfn> {inline(body.strip())}</p>'
    if kind == "keys":
        rows = []
        for line in body.rstrip("\n").splitlines():
            key, *what = re.split(r"\s{2,}", line.strip(), maxsplit=1)
            rows.append(f"<tr><td><kbd>{html.escape(key)}</kbd></td><td>{inline(what[0] if what else '')}</td></tr>")
        return f'<table class="keys">{"".join(rows)}</table>'
    label = kind or "text"
    return f'<figure class="code"><figcaption>{html.escape(label)}</figcaption><pre>{esc}</pre></figure>'


def markdown(md: str) -> str:
    """The Markdown subset lessons use: ## headings, paragraphs, - lists, fenced blocks."""
    out, para, items, kind, first = [], [], [], ["ul"], [1]

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            # a numbered list that goes on after a block keeps its numbers
            start = f' start="{first[0]}"' if kind[0] == "ol" and first[0] > 1 else ""
            out.append(f"<{kind[0]}{start}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{kind[0]}>")
            items.clear()

    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        fence = re.match(r"^```(\w*)\s*(.*)$", line)
        if fence:
            flush()
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            if i == len(lines):
                raise LessonError("unclosed ``` block")
            out.append(block(fence.group(1), fence.group(2), "\n".join(body) + "\n"))
        elif line.startswith("## "):
            flush()
            name = line[3:].strip()
            out.append(f'<h2 id="{html.escape(name)}">{html.escape(name)}</h2>')
        elif re.match(r"^\s*([-*]|\d+\.) ", line):
            ordered = "ol" if re.match(r"^\s*\d+\.", line) else "ul"
            if para or (items and kind[0] != ordered):
                flush()
            kind[0] = ordered
            if not items:
                first[0] = int(re.match(r"^\s*(\d+)", line).group(1)) if ordered == "ol" else 1
            items.append(re.sub(r"^\s*([-*]|\d+\.) ", "", line))
        elif not line.strip():
            flush()
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def read_lesson(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise LessonError("missing --- header")
    meta = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        value = re.sub(r"\s+#.*$", "", value).strip()
        meta[key.strip()] = value
    needs = meta.get("needs", "[]").strip("[]")
    lesson = {
        "id": meta.get("id", ""), "title": meta.get("title", ""), "part": meta.get("part", ""),
        "order": int(meta.get("order", "0") or 0), "minutes": int(meta.get("minutes", "0") or 0),
        "needs": [n.strip() for n in needs.split(",") if n.strip()], "body": m.group(2),
    }
    if lesson["id"] != path.stem:
        raise LessonError(f"id '{lesson['id']}' differs from the file name")
    if lesson["part"] not in dict(PARTS):
        raise LessonError(f"unknown part '{lesson['part']}'")
    prose = re.sub(r"^```.*?^```", "", lesson["body"], flags=re.M | re.S)   # headings inside code are code
    found = re.findall(r"^## (\w+)", prose, re.M)
    if found not in (SECTIONS, SHORT):
        raise LessonError(f"sections {found} must be {SECTIONS}")
    lesson["quizzes"] = re.findall(r"^```quiz\s*\n(.*?)^```", lesson["body"], re.M | re.S)
    return lesson


def recall(ordered: list, i: int) -> str:
    """Questions from earlier lessons, asked again at growing distances: each lesson's first
    question comes back one lesson later, its second six later, its third twenty-four later.
    Each names its lesson as a link, so a reader who cannot answer can open that lesson again."""
    asked = []
    for k, gap in enumerate(RECALL):
        if i - gap >= 0 and ordered[i - gap]["quizzes"]:
            old = ordered[i - gap]
            quiz = block("quiz", "", old["quizzes"][k % len(old["quizzes"])])
            asked.append(quiz.replace("</p>", f' <span class="from">· <a href="{old["id"]}.html">{html.escape(old["title"])}</a></span></p>', 1))
    if not asked:
        return ""
    return '<h2 id="recall">recall</h2><p class="from">From earlier lessons. Answer each from memory, then open it.</p>' + "".join(asked)


def words(text: str) -> int:
    """Words of prose; a term's definition counts, other blocks do not."""
    count, inside = 0, ""
    for line in text.splitlines():
        if line.startswith("```"):
            inside = "" if inside else (line[3:].split() or ["text"])[0]
        elif inside in ("", "term"):
            count += len(line.split())
    return count


def lint(names: list) -> int:
    """Where lessons fall short of docs/lesson-format.md. Measures only: it reads no meaning."""
    short = 0
    for path in sorted((SRC / "lessons").glob("*.md")):
        if names and path.stem not in names:
            continue
        try:
            lesson = read_lesson(path)
        except LessonError as e:
            print(f"{path.stem}: {e}")
            short += 1
            continue
        parts = dict(zip(*[iter(re.split(r"^## (\w+)\n", re.sub(r"^```.*?^```", lambda m: m.group().replace("\n## ", "\n ## "), lesson["body"], flags=re.M | re.S), flags=re.M)[1:])] * 2))
        said = []
        if "deeper" not in parts:
            said.append("not deepened yet")
        else:
            for name, low, high in (("idea", 200, 450), ("deeper", 150, 400)):
                if not low <= words(parts[name]) <= high:
                    said.append(f"{name} has {words(parts[name])} words ({low}-{high})")
            if not 3 <= len(re.findall(r"^- ", parts["recap"], re.M)) <= 5:
                said.append("recap needs 3-5 lines")
            if not 4 <= len(lesson["quizzes"]) <= 6:
                said.append(f"{len(lesson['quizzes'])} quiz questions (4-6)")
            if "```answer" not in parts["exercise"]:
                said.append("exercise has no answer")
            if len(re.findall(r"^- ", parts["mistakes"], re.M)) < 3:
                said.append("mistakes needs 3 or more")
            long = [l for b in re.findall(r"^```(?:picture|output|text|bash|python|c|rust|lua|sql|html|css|js)\b.*?\n(.*?)^```", lesson["body"], re.M | re.S) for l in b.splitlines() if len(l) > 76]
            if long:
                said.append(f"{len(long)} lines in blocks wider than 76 characters")
        if lesson["title"][:1] in "\"'":
            said.append("the title is in quotes, which would show on the page")
        if said:
            short += 1
            print(f"{path.stem}: " + "; ".join(said))
    print(f"{short} lessons fall short")
    return 0


def sequence(lessons: dict) -> list:
    """Order inside each part by `order`, each lesson preceded by whatever it needs (recursively)."""
    ordered, placed = [], set()

    def visit(lesson, path):
        if lesson["id"] in placed:
            return
        if lesson["id"] in path:
            raise LessonError("circular needs: " + " -> ".join(path + [lesson["id"]]))
        for n in sorted((lessons[n] for n in lesson["needs"] if n in lessons and lessons[n]["part"] == lesson["part"]),
                        key=lambda l: (l["order"], l["id"])):
            visit(n, path + [lesson["id"]])
        placed.add(lesson["id"])
        ordered.append(lesson)

    for part, _ in PARTS:
        for lesson in sorted((l for l in lessons.values() if l["part"] == part), key=lambda l: (l["order"], l["id"])):
            visit(lesson, [])
    return ordered


def page(title: str, body: str, depth: int, script: str = "") -> str:
    up = "../" * depth
    tail = f'<script src="{up}assets/{script}"></script>' if script else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{html.escape(title)}</title><link rel="stylesheet" href="{up}assets/style.css"></head>
<body data-root="{up}">
{body}
<script src="{up}assets/app.js"></script>{tail}
</body></html>
"""


def build(out: Path) -> int:
    if out.exists():
        shutil.rmtree(out)
    (out / "lessons").mkdir(parents=True)
    lessons, errors = {}, []
    for path in sorted((SRC / "lessons").glob("*.md")):
        try:
            lesson = read_lesson(path)
            lesson["html"] = markdown(lesson["body"])
            lessons[lesson["id"]] = lesson
        except LessonError as e:
            errors.append(f"{path.name}: {e}")
    for l in lessons.values():
        for n in l["needs"]:
            if n not in lessons:
                errors.append(f"{l['id']}.md: needs unknown lesson '{n}'")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    ordered = sequence(lessons)
    for i, l in enumerate(ordered):
        # data-after: the lesson before it, which must be finished for this one to count
        after = f' data-after="{ordered[i - 1]["id"]}"' if i else ""
        body = (f'<main><article><p class="label">{html.escape(dict(PARTS)[l["part"]]).lower()} · {l["minutes"]} min</p>'
                f'<h1>{html.escape(l["title"])}</h1>{recall(ordered, i)}{l["html"]}'
                f'<button class="finish" data-id="{l["id"]}"{after}><kbd>enter</kbd>finish</button></article></main>')
        (out / "lessons" / f'{l["id"]}.html').write_text(page(l["title"], body, 1), encoding="utf-8")
    ids = html.escape(json.dumps([l["id"] for l in ordered], separators=(",", ":")))
    home = (f'<main class="day" id="day" data-lessons="{ids}"><p class="count"></p>'
            '<button><kbd>enter</kbd>start</button><p class="state"></p></main>')
    (out / "index.html").write_text(page("learn", home, 0), encoding="utf-8")
    (out / "typing.html").write_text(page("typing", '<main id="trainer"></main><script src="typing/stages.js"></script>', 0, "typing.js"), encoding="utf-8")
    (out / "chess.html").write_text(page("chess", '<main class="chess"><section id="board"></section><aside id="panel"></aside></main><script src="chess/puzzles.js"></script><script src="assets/chess-rules.js"></script>', 0, "chess.js"), encoding="utf-8")
    shutil.copytree(SRC / "assets", out / "assets")
    # data as scripts: Firefox does not let file:// pages fetch() local files
    for data, name in (("typing/stages.json", "STAGES"), ("chess/puzzles.json", "PUZZLES")):
        src = SRC / data
        if src.exists():
            (out / data).parent.mkdir(parents=True, exist_ok=True)
            payload = json.dumps(json.loads(src.read_text(encoding="utf-8")), separators=(",", ":"))
            (out / data).with_suffix(".js").write_text(f"window.{name}={payload};\n", encoding="utf-8")
    print(f"{len(ordered)} lessons")
    return 0


def same_tree(a: Path, b: Path) -> bool:
    cmp = filecmp.dircmp(a, b)
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return False
    return all(same_tree(a / d, b / d) for d in cmp.common_dirs)


def main() -> int:
    if "--lint" in sys.argv:
        return lint(sys.argv[sys.argv.index("--lint") + 1:])
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            if build(Path(tmp) / "learn"):
                return 1
            if not OUT.exists() or not same_tree(Path(tmp) / "learn", OUT):
                print("the built site differs from rootfs/usr/local/share/learn: run tools/build-site.py", file=sys.stderr)
                return 1
        return 0
    return build(OUT)


if __name__ == "__main__":
    sys.exit(main())
