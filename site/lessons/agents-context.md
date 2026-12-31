---
id: agents-context
title: Context: what Claude knows right now
part: agents
order: 25
minutes: 25
needs: [agents-claude-md]
---
## idea
The context window has a largest size, and a session only ever adds to it. That is the problem of this lesson. A long job produces more text than fits. And well before the window is full, a crowded context costs you: every request carries all of it, and the model weighs all of it, including the three wrong attempts from an hour ago.

Four things go into the context.

- What is loaded at the start: Claude Code's own instructions, the tools, your `CLAUDE.md` files.
- Your messages and Claude's answers.
- Every file that is read.
- The output of every command that is run.

The last two are the large ones. One read of a long file, or one `git log -p`, can outweigh an hour of conversation.

```term compaction
replacing the conversation so far with a summary of it, to make room. Claude Code does it by itself when the context is nearly full, and `/compact` does it when you say so.
```

The summary is written by the model. It is shorter than what it replaces, so something is left out, and you do not choose what, unless you say it: `/compact keep the check command and the list of changed files`.

Two commands make room, and each has a price. A third shows where the room went.

```keys
/compact    go on with the same job; details of the conversation are lost
/clear      start an empty conversation; the model knows nothing of the old
/context    show how full the context is, and with what
```

Better than making room is not filling it: ask for the ten lines that matter and not the whole file, and hand large searches to a helper with a context of its own, which a later lesson shows.

One rule sorts what lasts from what does not. Whatever is on the disk survives everything: files, commits, `CLAUDE.md`. Whatever exists only in the conversation can be lost: a decision you reached together, a rule you typed, the reason for a choice. So before a long job goes on, and before every `/clear`, have the state written down: in a commit message, or in a notes file.

The working habit that follows is one job for one session. A session that does one thing rarely fills its window. When the job changes, type `/clear`: the old conversation would only crowd the new job.

## example
A model of the mechanism, small enough to read. In `~/code/agents`, write `window.py`. Its context is a list of items, its window is 1500 characters where the real one is far larger, and its summary is crude: the first 30 characters of each item.

```python
import subprocess
from pathlib import Path

LIMIT = 1500


def size(context):
    return sum(len(text) for _, text in context)


def start():
    """What every session begins with: read from the disk each time."""
    return [("start", Path("CLAUDE.md").read_text())]


def compact(context):
    """A stand-in summary: the first 30 characters of each item."""
    short = [text[:30] for kind, text in context if kind != "start"]
    return start() + [("summary", " / ".join(short))]


def add(context, kind, text):
    context.append((kind, text))
    print(f"{kind:8}{len(text):6}   context: {size(context)}")
    if size(context) > LIMIT:
        context[:] = compact(context)
        print(f"   over {LIMIT}, compacted to {size(context)}")


context = start()
add(context, "you", "Add a --max option to score.py that prints the "
                    "highest mark. Leave average() alone, add no import.")
add(context, "file", Path("score.py").read_text())
log = subprocess.run(["git", "log", "-p"], capture_output=True, text=True)
add(context, "output", log.stdout)
add(context, "claude", "The option is added and the check prints 5.0.")
for kind, text in context:
    print(f"{kind}: {text!r}"[:72])
print("rule still known:", any("no import" in t for _, t in context))
```

The program plays one short session: the notes are loaded, you ask, a file is read, a command is run, Claude reports. `add` puts each item into the context and compacts when the window is over its limit. Predict which item is the largest, and what the last line prints.

```bash
cd ~/code/agents-demo
python3 ~/code/agents/window.py
```

```output
you         98   context: 374
file       363   context: 737
output    2207   context: 2944
   over 1500, compacted to 372
claude      45   context: 417
start: '# Notes for this project\n\n- score.py prints the average of the
summary: 'Add a --max option to score.py / import sys\n\n\ndef average(m
claude: 'The option is added and the check prints 5.0.'
rule still known: False
```

Your numbers differ with your `score.py` and your commits. The command's output is the largest item by far: here six times the file and more than twenty times your request. It pushed the window over its limit.

After the compaction two things are true at once. The notes from `CLAUDE.md` are whole, because `start` read them from the disk again. Your request is cut: its goal is still there, and its limits are gone. The model would go on working with no trace of "add no import", and it would not know that anything is missing.

## deeper
The same event in a real session:

```picture
 before                               after compaction
 +------------------------------+     +------------------------------+
 | instructions, tools          |     | instructions, tools          |
 | CLAUDE.md                    |     | CLAUDE.md   (read from disk) |
 +------------------------------+     +------------------------------+
 | your request, with limits    |     | summary of the conversation, |
 | file score.py                | --> | written by the model         |
 | output of git log -p         |     +------------------------------+
 | Claude's answers             |     |                              |
 | three more rounds ...        |     |      room for new work       |
 +------------------------------+     +------------------------------+
   full                                 files on the disk: unchanged
```

Claude Code's real summary is far better than thirty characters an item. It is written by the model, and it keeps your requests and the important pieces of code. It is still shorter than the original, and detailed instructions from early in the conversation are what tends to fall out. What is loaded at the start is handled apart: the instructions stay, and the project's `CLAUDE.md` is read from the disk again. Notes that came in later, such as the `CLAUDE.md` of a subfolder, are part of the conversation and can be summarised away until that folder is read again.

Why does a small session do better than a large one, even when the window is not full? There are three reasons, each from a rule you know.

The model sees only its context, and it weighs all of it. A failed attempt that is still there is part of the text the next answer is built on.

A file in the context is a copy from the moment of reading. The longer the session, the more of its copies are out of date.

And every request carries the whole context. If each step adds about the same amount, step 50 sends fifty times what step 1 sent, so the total over a session grows with the square of its length, the growth you measured for a loop inside a loop. The service softens this by reusing its work on a start that did not change. The direction stays.

The split between context and disk is one you have met. A program's variables live in memory and are gone when it ends; what it wrote to a file stays. The context is the session's memory. Treat it like memory: short-lived, limited, and no place for the only copy of anything.

## exercise
Work in `~/code/agents-demo` with `window.py`.

1. Move the rule to where it lasts: run `echo "- Add no import to score.py." >> CLAUDE.md`. Predict the last line of `python3 ~/code/agents/window.py`, then run it. Undo the edit with `git restore CLAUDE.md`.
2. Change one thing: set `LIMIT = 5000`. Predict whether a compaction happens, the last line, and the final size of the context. What did the larger window cost?
3. Start `claude`. Type `/context` and note how much is in use before you have asked anything. Ask `show me what git log -p prints`. Type `/context` again. Which part grew?
4. Type `/compact keep the check command`, then `/context`. Then type `/clear`, then `/context`. After `/clear`, what is still listed, and why?
5. Type `/exit`. Name what of this session is left on the PC, and what a new `claude` would know of it.

```hint
In the model, start() runs again at every compaction, and it
reads the file as it is on the disk at that moment. For step 4,
think of what every new conversation begins with.
```

```answer
1. rule still known: True
   The rule is now in CLAUDE.md, and the notes are read from the
   disk again after the compaction. The same rule, typed into the
   request, was cut away. This is the reason to move a rule you
   keep repeating into the file.

2. No compaction, and the last line is True: nothing was lost.
   The final size is about 2990 where it was 417, and every later
   request would carry all of it, the whole log included. A big
   window loses less and costs more for each step.

3. The context is not empty at the start: the instructions, the
   tools and your CLAUDE.md are in it. After the question, the
   part for messages and tool results has grown by the size of
   the log, far more than by your one line.

4. After /compact the conversation part is smaller: a summary
   stands where the log was. After /clear it is empty, and what
   remains is what every new conversation starts with: the
   instructions, the tools, the notes. Those are loaded each time
   and are not part of any conversation.

5. On the PC: the project's files, the commits, CLAUDE.md, and
   the saved session, which claude -r can open again. A new
   claude knows only what is loaded at the start. It can learn
   the rest the way anyone can, by reading the files and the git
   log.
```

## quiz
```quiz
q: In a long Claude Code session you typed an important rule early on: "never change the public function names". Hours later Claude renames one. The rule was followed before. What probably happened, and where should the rule have been?
a: The context was compacted: the conversation was replaced by a shorter summary, and the rule was not in it. The model did not disobey; the rule was no longer in its input. A rule that must last belongs in the project's `CLAUDE.md`, which is read from the disk again after a compaction.
```

```quiz
q: During a session with a coding agent, which usually takes more of the context: an hour of typed conversation, or one command whose output is four thousand lines? What follows for how you ask for things?
a: The command. Every tool result goes into the context as text, and a long output is far larger than typed messages. So ask for what you need: the failing test's lines and not the whole run, a search and not a whole file.
```

```quiz
q: You finished fixing a bug in a Claude Code session and now want help with an unrelated feature. Should you type `/compact` or `/clear`, and why?
a: `/clear`. A summary of the bug hunt is of no use to the new job, and it would still take room and pull the model's answers towards the old topic. `/compact` is for going on with the same job when its context is too full.
```

```quiz
q: Before typing `/clear` in the middle of a large task, what should you make sure of, and why is asking the agent to "remember" not enough?
a: That the state of the task is written to the disk: a commit with a clear message, or a notes file with what is done and what is next. After `/clear` the model's context is empty, and it has no other memory. Only what is in files can be read back.
```

```quiz
q: Two sessions do the same twenty small tasks. One does them all in a single conversation; the other clears the context after each task. Why does the first one send much more text in total?
a: Every request carries the whole context so far. In the single conversation the results of all earlier tasks ride along with every later request, so the total grows roughly with the square of the length. With a clear after each task, every request carries only one task's text.
```

## mistakes
- Letting Claude print whole files and full logs "to be safe". Each one stays in the context for the rest of the session. Ask for the part you need.
- Keeping the only copy of a decision in the conversation. A compaction or a `/clear` can remove it. Have it written into a file or a commit.
- Typing `/clear` in the middle of a job with nothing written down. The files stay, but the plan and the reasons are gone. Save the state first, or use `/compact` with a line that says what to keep.
- Going on in one session all day. Old attempts and old copies of files steer the new work. One job, one session.
- Reading a compaction as a harmless tidy-up. The model cannot tell you what the summary left out. Repeat the limits that matter after it, or keep them in `CLAUDE.md`.

## recap
- The context holds what is loaded at the start, the conversation, every file read and every command's output, and the last two fill it fastest.
- When it is nearly full, the conversation is replaced by a summary. The summary is shorter, so something is lost, and you choose what only if you say so.
- What is on the disk survives: files, commits, `CLAUDE.md`. What is only in the conversation does not.
- `/compact` continues a job with less detail, `/clear` starts empty, and `/context` shows what is using the room.
- One job in one session keeps the context small, the answers sharp and the cost low.

## next
Next: permission modes, the line between what Claude Code runs by itself and what it asks you about first.
