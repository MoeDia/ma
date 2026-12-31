---
id: agents-claude-md
title: CLAUDE.md, the page Claude reads first
part: agents
order: 20
minutes: 25
needs: [agents-session]
---
## idea
Every session starts with a new context, and the model keeps nothing from the last one. So whatever is true of your project in every session, you would have to type in every first request: how to check a change, what must not be touched, where things live. The problem is the same one bash has. A shell forgets everything when it ends, and `~/.bashrc` is the file that puts your settings back at every start.

```term CLAUDE.md
a plain text file of standing notes for Claude. Claude Code reads it at the start of every session and adds its text to the context, before your first message.
```

That is the whole mechanism: text from a file, placed at the start of the context. Nothing is learned and nothing is stored in the model. Remove the file, and the next session knows none of it.

Three places count.

- `~/.claude/CLAUDE.md` is yours, for every project on this PC.
- `CLAUDE.md` in a project's folder is for that project. It is committed, so it travels with the repository.
- `CLAUDE.local.md` beside it is yours alone for that project. Name it in `.gitignore` so it stays out of git.

All that are found are added, one after another. None replaces another.

Put in what is true in every session and what Claude cannot find by reading the project: the command that checks a change, a rule you decided, a trap that cost you an hour. Leave out what is true only today, and what the code already says.

Write each line so that it can be checked. "Check every change with `python3 score.py 4 5 6`" can be followed. "Test properly" cannot.

Keep it short, under 200 lines. Every line is sent with every request of every session, and in a long file each rule gets lost among the others.

```term import
a line in `CLAUDE.md` with `@` and a path, such as `@docs/style.md`. The named file is added to the context together with the file that names it.
```

An import keeps a file tidy. It saves no room in the context, because the imported text is loaded all the same.

Two warnings. `CLAUDE.md` is advice and not a lock: the model reads it as it reads your messages, and usually follows it, but nothing forces it to. And never write a password, a key or a token in it. Whatever is in the file leaves this PC with every request.

Inside a session, `/memory` opens these files for editing, `/context` shows which were loaded, and `/init` writes a first `CLAUDE.md` from what Claude finds in the project.

## example
Write the notes for the practice project, and measure them.

```bash
cd ~/code/agents-demo
cat > CLAUDE.md << 'END'
# Notes for this project

- score.py prints the average of the marks given on the command line.
- Check every change: python3 score.py 4 5 6 must print 5.0
- Bad input ends in a message and exit code 2, never in a traceback.
- Standard library only. Ask before adding a file.
END
wc -l -c CLAUDE.md
git add CLAUDE.md && git commit -q -m "notes for Claude"
```

```output
  6 276 CLAUDE.md
```

Six lines, 276 bytes: that is the price, paid in every request. The second line is the proof from the last lesson, written down once. The third and fourth are decisions that no reading of `score.py` would reveal.

Which files does a session read at its start? Claude Code looks in the folder it was started in and in every folder above it. The rule is simple enough to copy. In `~/code/agents`, write `notes.sh`. `dirname` prints a path without its last part, which is the folder above.

```bash
#!/usr/bin/env bash
# the instruction files a session started in this folder reads at once
set -euo pipefail
d=$PWD
while [ "$d" != / ]; do
    for name in CLAUDE.md CLAUDE.local.md; do
        if [ -f "$d/$name" ]; then echo "$d/$name"; fi
    done
    d=$(dirname "$d")
done
if [ -f ~/.claude/CLAUDE.md ]; then echo ~/.claude/CLAUDE.md; fi
```

Make a folder inside the project and give it notes of its own. Then predict what the script prints from the top of the project, and what it prints from inside `drafts`.

```bash
mkdir drafts
echo "Drafts are rough. Never tidy them." > drafts/CLAUDE.md
echo "a rough idea" > drafts/idea.txt
bash ~/code/agents/notes.sh
cd drafts
bash ~/code/agents/notes.sh
cd ..
```

```output
/home/you/code/agents-demo/CLAUDE.md
/home/you/code/agents-demo/drafts/CLAUDE.md
/home/you/code/agents-demo/CLAUDE.md
```

The first line is the answer from the top. The other two are the answer from `drafts`: its own file, and the project's, found by walking up. A session started in a subfolder still gets the project's notes. Claude Code puts the highest folder first, so the nearest file is read last.

The surprise is the first answer. From the top, the file in `drafts` is not read at the start, though it lies inside the project. Claude Code adds it later, at the moment Claude first reads a file in that folder. Notes about one corner of a project cost nothing until work goes there.

## deeper
The context of a new session in this project, before you type:

```picture
 +-------------------------------------------------------------+
 | Claude Code's own instructions, the list of tools           |
 +-------------------------------------------------------------+
 | ~/.claude/CLAUDE.md                   yours, every project  |
 | ~/code/agents-demo/CLAUDE.md          the project's         |
 | ~/code/agents-demo/CLAUDE.local.md    yours, this project   |
 +-------------------------------------------------------------+
 | your first message                                          |
 +-------------------------------------------------------------+
   later, when a file in drafts/ is read:  drafts/CLAUDE.md
```

Why is it advice and not a lock? The notes reach the model as a message at the start of the conversation, the same kind of thing as your own words. The model writes what is likely, given all of its context. A clear, short rule near the start makes following it very likely. A rule in line 400, or one that another line contradicts, is followed less often. No part of Claude Code compares the model's actions with the file. Where a rule must hold every time, the check has to be done by the program and not by the model: the lesson on permission modes shows rules that Claude Code itself enforces.

This also explains the limit of 200 lines. It is not a limit the program sets. It is where experience says the lines start to crowd each other out.

One thing does make these notes stronger than a rule typed into the conversation. When a long session is shortened to make room, the conversation is replaced by a summary, and your typed rule may fall out of it. The project's `CLAUDE.md` is read from the disk again.

You have seen this pattern twice: settings are files that a program reads when it starts, and a commit records a decision so that nobody has to remember it. `CLAUDE.md` is both, for the one reader who cannot remember.

The simple story has an edge. Claude Code can also keep notes of its own, called auto memory: short files under `~/.claude/projects/` that it writes when you correct it or state a preference. A list of them is loaded at the start of later sessions in the same project. The mechanism is the same, text from a file added to the context. The difference is the writer, so read them now and then: `/memory` lists them.

## exercise
Work in `~/code/agents-demo`, with `drafts` from the example.

1. Five lines are on offer for `CLAUDE.md`: the check command; today's bug; the password of a database; "bad input exits with code 2"; "a new function gets a doc line". Predict which belong, then test each with two questions: is it true in every session, and is it safe to send away?
2. Predict what `bash ~/code/agents/notes.sh` prints when you run it in `~/code`. Run it.
3. Start `claude` in `~/code/agents-demo`. Type `/context` and find the notes among what was loaded. Then ask `how do I check a change in this project?`. Predict: does the answer need a tool call?
4. In the same session ask `what is in drafts/idea.txt?` and watch the screen. Which file is read besides the one you named, and why only now?
5. Change one thing: type `/exit`, then make a private note with `echo "Answer me in short sentences." > CLAUDE.local.md` and `echo CLAUDE.local.md >> .gitignore`. Predict what `notes.sh` prints now, and what `git status --short` shows. Clean up with `rm -r drafts`, and commit `.gitignore`.

```hint
A line belongs if it is still true next month and if Claude could
not find it by reading the code. For step 3, think of the loop:
what is already in the context when the question arrives?
```

```answer
1. The check command, "bad input exits with code 2" and the rule
   about doc lines belong: true in every session, and not written
   anywhere in the code. Today's bug does not: next week the line
   is false and misleads every session. Say it in the request.
   The password never goes in: the whole file is sent with every
   request.

2. Nothing. No CLAUDE.md lies in ~/code or above it. If you have
   made ~/.claude/CLAUDE.md, that one line is printed, and it is
   read in every project.

3. /context lists the project's CLAUDE.md among the loaded notes.
   The answer needs no tool call: the line with the check command
   was in the context before you typed, so Claude can answer at
   once. It may still read a file to be thorough.

4. Claude reads drafts/idea.txt, and a line on the screen says
   that drafts/CLAUDE.md was loaded. It was not in the context at
   the start. Claude Code added it when the first file in that
   folder was read, so from now on Claude knows the rule about
   drafts.

5. notes.sh prints two lines at the top of the project:
   /home/you/code/agents-demo/CLAUDE.md
   /home/you/code/agents-demo/CLAUDE.local.md
   git status --short shows "?? .gitignore" and "?? drafts/",
   and no CLAUDE.local.md: git ignores it, so your private note
   is never committed. After rm -r drafts:
   git add .gitignore && git commit -q -m "keep local notes out"
```

## quiz
```quiz
q: Claude Code reads a file named `CLAUDE.md` at the start of every session. What exactly happens to its text, and what does that say about how the model "knows" your rules?
a: The text is added to the context before your first message. The model knows the rules only as text in its input, in the same way it knows your messages. Nothing is stored in the model, so without the file a new session knows none of them.
```

```quiz
q: A line in `CLAUDE.md` says "never edit the folder out/". In a long session Claude edits a file there. Is the program broken? What should have been used for a rule that must never be broken?
a: It is not broken. `CLAUDE.md` is advice the model reads, not a lock, and the model writes what is likely given everything in its context, so a rule can lose. A rule that must always hold needs something Claude Code enforces itself, such as a permission rule that denies the action.
```

```quiz
q: Someone wants to put the day's task, "fix the login bug", into the project's `CLAUDE.md`. Why is that the wrong place, and where does it belong?
a: The file is read in every session from then on. Tomorrow the line is out of date, and it steers every later session towards a bug that is gone. A task is true once, so it belongs in the request that starts the session.
```

```quiz
q: A project's `CLAUDE.md` has grown to 700 lines. Each line is true. Why does Claude follow them less reliably than when the file had 60, and what are two costs of the length?
a: The model weighs everything in its context, so each rule competes with hundreds of others and is more easily lost. The costs: all 700 lines are sent with every request of every session, which uses up context and usage, and contradictions between far-apart lines become hard to see.
```

```quiz
q: You start Claude Code in the subfolder `src/api` of a project whose top folder holds a `CLAUDE.md`. Is that file read? Why?
a: Yes. Claude Code looks for the file in the folder it was started in and in every folder above it, and adds all it finds, the highest folder first. The project's notes therefore apply wherever in the project the session starts.
```

## mistakes
- Putting today's task in `CLAUDE.md`. It is false tomorrow and misleads every later session. Say the task in the request.
- Letting the file grow without end. Rules drown each other, and every line is paid for in every request. Keep it under 200 lines, and remove a line when it stops being true.
- Treating it as a lock. Claude can still do what the file forbids. For "never", use a rule that Claude Code enforces.
- Writing a secret into it. The file leaves this PC with every request, and a committed one goes wherever the repository goes.
- Writing what the code already shows. Claude reads the code anyway. Spend the lines on what no file says: decisions, traps, the check command.

## recap
- `CLAUDE.md` is text that Claude Code adds to the start of every session's context. It is how a reader with no memory is told the standing facts.
- The file in `~/.claude` is for all projects, the one in a project is committed with it, and `CLAUDE.local.md` is private. All that are found are added.
- Write what is true in every session and cannot be read from the code, in lines that can be checked, and keep it short.
- It is advice, not a lock, and it must never hold a secret.

## next
Next: the context itself, what fills it during a session, and what is lost when it has to be made shorter.
