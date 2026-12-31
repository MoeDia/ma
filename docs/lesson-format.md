# Lesson format

One Markdown file per lesson in `site/lessons/`, named `<id>.md`. `tools/build-site.py` turns them into the offline site in `rootfs/usr/local/share/learn/`. `python3 tools/build-site.py --lint <id>` says where a lesson falls short of the measures below.

A lesson's aim is understanding: the reader can say how the thing works, predict what it will do in a case the lesson did not show, and explain why. Keys and commands to remember come second.

## Header
```
---
id: services-runit            # lower case, digits and -; equals the file name
title: Services start and stop with runit
part: system                  # system | programming | agents | projects | typing | chess
order: 120                    # position inside the part (gaps of 10)
minutes: 20                   # honest reading + doing time
needs: [what-void-is]         # ids that must come first (may be empty)
---
```

## Sections, in this order
1. `## idea`: what it is, why it exists, and how it works, in plain words. 200–450 words. Start from something the reader already knows from an earlier lesson. Name the problem the thing solves before the thing. Each new word gets a ` ```term ` block where it first appears.
2. `## example`: a worked example the reader can type, with exactly what they will see. Then say why each line did what it did. A second, short example may show the case that surprises.
3. `## deeper`: one level down: what the machine really does, the rule behind the behaviour, the limit where the simple story stops being true. 150–400 words. Where a picture helps, draw it in a ` ```picture ` block. Tie it to at least one earlier lesson by its idea ("the same channel a pipe uses").
4. `## exercise`: one task in steps: first predict, then do, then change one thing and predict again. A ` ```hint ` and an ` ```answer ` follow; the answer shows the commands or code, what the screen shows, and why.
5. `## quiz`: 4–6 ` ```quiz ` blocks, each `q:` then `a:`. At most two ask for a bare fact. The rest ask why, what happens if, or to apply the idea to a case the lesson did not show. Every answer gives its reason. **Every question must make sense alone**, without the lesson open, because the site asks the first three again in later lessons (see Recall).
6. `## mistakes`: 3–5 common mistakes as a list: what people do, what happens and why, what to do instead.
7. `## recap`: 3–5 list lines: what to keep if all else is forgotten. Each line is a whole thought, not a heading.
8. `## next`: one sentence naming what comes next and how it builds on this.

## Blocks
- ` ```bash `, ` ```python `, ` ```lua `, ` ```c `, ` ```rust `, ` ```sql `, ` ```html `, ` ```css `, ` ```js `, ` ```text `: code, shown as a terminal window.
- ` ```keys `: one key or command per line, then two or more spaces, then what happens.
- ` ```output `: what the screen shows, copied from a real run.
- ` ```picture `: a drawing made of characters (boxes, arrows, a table of memory). At most 72 characters wide.
- ` ```term <word> `: a definition of `<word>`, one paragraph.
- ` ```hint `: a hint, hidden until revealed.
- ` ```answer ` and ` ```quiz `: hidden until revealed.
- Inline: `code`, **bold** (sparingly), [links](https://…) only to official documentation. No other Markdown: no `###`, no tables, no nested lists, no italics. Lines in blocks stay under 77 characters.

## Recall
The site adds a `recall` section to the top of every lesson by itself: one question from the lesson before, one from six lessons back, one from twenty-four back (a lesson's first, second and third question). Nothing is written for it; it is why every question must stand alone ("In bash, which sign…", not "Which sign…").

## Rules
- **True on this PC.** Every command, key, path and output is run or checked on this system before it is written: Void Linux, runit, xbps, Sway, foot, bash, and the apps and keys in `docs/decisions.md`. Only programs in `install/packages.txt` (and what they bring) are used. No other distribution, init system, package manager or desktop is named.
- Output is real. The user is `you`, the home is `/home/you`; numbers that differ from PC to PC (sizes, PIDs, dates) are said to differ.
- No names of earlier projects, people, the course's history, or this repo. No "we", "our system": it is "this PC" or "Void". Sample data uses plain invented things (a trip, a shelf of books, a packing list), never real people.
- Plain English, short sentences, second person. No filler, no jokes that age, no praise of the reader.
- Say true things only. Where the simple story is not the whole truth, `deeper` says where it ends. Never simplify into something false.
- Nothing grades the reader: no automatic checks, no scores.
- A lesson changes nothing outside the reader's home unless that is its subject, and then it says how to undo it.
