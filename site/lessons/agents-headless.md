---
id: agents-headless
title: Headless, Claude as a command
part: agents
order: 70
minutes: 25
needs: [agents-extend]
---
## idea
Some jobs come back in the same form every day: sum up yesterday's commits, look over a diff before it is committed, say what a long log is complaining about. A session is the wrong shape for them. It draws a screen, waits for your words and asks you questions, so it cannot stand in a script or at the end of a pipe.

```term headless
a run of Claude Code with no screen and no conversation: `claude -p "request"` turns the loop until the model answers without a tool call, prints that answer, and ends.
```

It is the same loop. The context is built in the same way, with `CLAUDE.md`, the settings, the rules and the hooks. Three things differ, and each follows from the missing person.

The request comes from the command line. It is the argument after `-p`, and whatever arrives on standard input is added to it. So a headless run fits into a pipe:

```bash
git log --oneline -5 | claude -p "sum up these commits in two lines"
```

Nobody can be asked. In a session, a tool call that needs your yes stops the loop at a question. In a headless run the same call is refused. The refusal goes into the context like any result, and the loop goes on. So whatever the job needs must be allowed before the start: with `--allowedTools`, which takes the names and patterns you know from permission rules, such as `"Edit"` or `"Bash(git diff *)"`, with `--permission-mode`, or with allow rules in a settings file. Deny rules and hooks hold as before.

The answer goes to standard output as plain text. With `--output-format json` it is one JSON object for a script to read: the answer is in the field `result`, and `is_error` says whether the run failed.

One more thing is missing: the person who watches. In a session you see each step as it happens. A headless run shows you only its last words, and those are a model's text. What it changed has to be checked afterwards, by a command or by you.

A headless run costs usage like a session, and a script can start a hundred of them. Try every call by hand first.

`claude --help` lists the flags of the version on this PC, and [the documentation](https://code.claude.com/docs/en/headless) describes them.

## example
Ask the program first. `tr -s ' '` squeezes the runs of spaces.

```bash
claude --help | grep -A 4 -- '^  -p, --print' | tr -s ' '
claude --help | grep -A 3 -- '^  --output-format' | tr -s ' '
```

```output
 -p, --print Print response and exit (useful for
 pipes). Note: The workspace trust dialog
 is skipped when Claude is run in
 non-interactive mode (via -p, or when
 stdout is not a TTY, e.g. piped or
 --output-format <format> Output format (only works with --print):
 "text" (default), "json" (single
 result), or "stream-json" (realtime
 streaming) (choices: "text", "json",
```

The note in the second line matters, and `deeper` comes back to it.

Now the mechanism, in a stand-in you can read. It is `loop.py` from the lesson on sessions with the question taken out. In `~/code/agents`, write `headless.py`. Its first argument is the request, and the others are the commands that may run.

```python
"""The loop with nobody at the keyboard: what may run is set up front."""
import subprocess
import sys

request, allowed = sys.argv[1], sys.argv[2:]


def model(context):
    """A stand-in with three fixed rules."""
    last = context[-1]
    if last.startswith("you: "):
        return "run", "wc -l hello.txt"
    if last.endswith("refused"):
        return "say", "I could not look at hello.txt."
    return "say", "hello.txt has " + last.split()[4] + " line(s)."


context = ["rules: help with the files in this folder", "you: " + request]
while True:
    kind, text = model(context)
    if kind == "say":
        print(text)
        break
    if text.split()[0] in allowed:
        done = subprocess.run(text.split(), capture_output=True, text=True)
        context.append(f"{text} gave: {done.stdout}")
        print(f"   ran: {text}", file=sys.stderr)
    else:
        context.append(f"{text} was refused")
        print(f"   refused: {text}", file=sys.stderr)
```

Where `loop.py` had `input(...)`, this has a test against a list. Nothing in it waits. The answer goes to standard output, and the notes about each step go to standard error, so a pipe carries the answer alone.

```bash
cd ~/code/agents-demo
python3 ~/code/agents/headless.py "how long is hello.txt?" wc
echo "exit code $?"
```

```output
   ran: wc -l hello.txt
hello.txt has 1 line(s).
exit code 0
```

Now the case that surprises. Run it with nothing allowed, and predict the exit code.

```bash
python3 ~/code/agents/headless.py "how long is hello.txt?"
echo "exit code $?"
```

```output
   refused: wc -l hello.txt
I could not look at hello.txt.
exit code 0
```

Exit code 0, and the job was not done. The code reports on the run: the loop turned and ended with an answer. Whether the answer is the one you wanted is not something a loop can know. `claude -p` behaves the same way: a refused tool call does not end the run, and the model's last message may be an apology. A script that reads only `$?` takes that for success.

So a headless job needs a check that does not come from the model. In `~/code/agents`, write `lookover.sh`. It hands the uncommitted change to a headless run for a second reading. The request spans three lines inside one pair of quotes.

```bash
#!/usr/bin/env bash
# a second reader for the uncommitted change in the folder you are in
set -euo pipefail
if git diff --quiet; then
    echo "nothing has changed"
    exit 0
fi
git diff | claude -p "This is a diff of uncommitted work. List real
mistakes only, each with its file and line, the worst first. If you
find none, answer with the two words: no mistakes."
```

```bash
bash ~/code/agents/lookover.sh
```

```output
nothing has changed
```

The first decision is made by `git diff --quiet`, which answers with an exit code and costs nothing. Only when there is a change does the script spend a request. It allows no tool, because the diff arrives through the pipe and nothing else is needed. The exercise runs it on a real change.

## deeper
The two shapes side by side:

```picture
  a session                        a headless run

  you type a request               the request: an argument,
        |                          and standard input
        v                                |
  +-----------+                          v
  | the loop  |--- needs a yes?    +-----------+
  |           |    you are asked   | the loop  |--- needs a yes?
  +-----------+                    |           |    refused, and
        |                          +-----------+    it goes on
        v                                |
  answer on the screen,                  v
  then your next words             answer on standard output,
                                   an exit code, the process ends
```

Everything else is shared. A headless run reads the same `CLAUDE.md`, the same `.claude/settings.json` with its deny rules and its hooks, and the same skills. That is useful: the guard from the last lesson stands watch here too.

It also explains the note in the help. A session asks whether you trust a folder before it loads that folder's settings. A headless run cannot ask, so it does not: it loads them. In a repository you did not write, those settings can name hooks, which are programs that run as you. Run `claude -p` only where you have read `.claude/`.

A headless run cannot ask about the job either. The request has to carry the goal, the place, the limits and the proof, because there is no second message.

Allow as little as the job needs, and by pattern. `--allowedTools "Bash(git commit *)"` permits commits and no other command, where `"Bash"` would permit every command there is. The widest modes are for a machine you can throw away, here as in a session.

What makes a headless run safe to use is the code around it. Give it a clean, committed folder, so that `git diff` afterwards shows exactly what it did. Run the proof command yourself, in the script, after it returns. Let a person commit. And read `is_error` in the JSON form before trusting `result`: some failures, such as not being signed in, arrive as text on standard output.

The exit code is still worth reading. It is 0 when the run ended in order and something else when the run itself failed, so `&&` and `set -e` work as with any command. It answers "did the program run?", the question an exit code always answers. "Is the work right?" was never its question: a test run by a person can pass and prove nothing in the same way.

A headless run is saved like a session. `claude -p "..." --continue` adds a second request to the newest conversation of the folder.

## exercise
Work in `~/code/agents-demo`.

1. Predict what each prints, and which lines reach the variable: run `answer=$(python3 ~/code/agents/headless.py "how long?" wc)`, then `echo "got: $answer"`.
2. Change one thing: allow `cat` and `ls` in place of `wc`. Predict the answer and the exit code, then run it.
3. Predict before each. Run `claude -p "how many lines has hello.txt? Answer with the number only." --permission-mode manual`, then `echo $?`. Then run `claude -p "add a line saying two to hello.txt" --permission-mode manual`, then `echo $?` and `git status --short`.
4. Run the second request again with `--allowedTools "Edit"` added. Check with `git diff`, not with the answer. Then put the file back: `git restore hello.txt`.
5. Make a change for the second reader: `sed -i 's|/ len(marks)|/ 2|' score.py`. Run `bash ~/code/agents/lookover.sh`. Does the answer name the file and the fault? Which command of your own would have found it without a model? Finish with `git restore score.py`.

```hint
Go through the loop for each run: which tool call does the job
need, and is there anyone, or anything, to say yes to it? Reading
inside the project needs no yes. For step 1, remember which of
the two output channels a $( ) collects.
```

```answer
1. The line "   ran: wc -l hello.txt" appears on the screen at
   once: it went to standard error, which $( ) does not collect.
   Then:
   got: hello.txt has 1 line(s).
   Only standard output reached the variable.

2.    refused: wc -l hello.txt
   I could not look at hello.txt.
   The exit code is 0. The list allows two commands, and the job
   needed a third. Allowing much is not the same as allowing the
   right thing.

3. The first prints 1 and the exit code 0: the job needs only a
   read inside the project, and that asks nobody. The second
   prints a message that the file could not be changed, in the
   model's own words, and the exit code is again 0. git status
   --short prints nothing: the edit needed a yes, nobody was
   there, so it was refused.

4. The answer says that the line was added. git diff proves it:
   +two
   below the line "one". git restore hello.txt removes it again.
   The answer in step 3 and the answer here are both text from
   the model. Only git told you which one matched the disk.

5. The words differ at every run. A good answer names score.py
   and the division by 2 in average(). The command that finds it
   without a model is the project's check: python3 score.py 4 5 6
   prints 7.5 and not 5.0. A second reader is worth having, and
   the check costs nothing, so the check comes first.
```

## quiz
```quiz
q: A headless run of Claude Code (`claude -p`) needs to edit a file, and nothing was allowed beforehand. Nobody is at the keyboard. What happens to the edit, and what does the run do next?
a: The edit is refused, because a call that needs a yes has nobody to give it. The refusal is added to the context like a tool result, and the loop goes on: the model usually ends with a message saying that it could not make the change. The file is as it was.
```

```quiz
q: A script runs `claude -p "fix the failing test" && git commit -am fixed`. The headless run exits with code 0. Why is the commit not safe?
a: Exit code 0 says that the run ended in order, not that the work is right or even done. A refused tool call or a wrong fix ends in code 0 too. The script should run the tests itself after the run, and commit only when they pass, or leave the commit to a person who has read the diff.
```

```quiz
q: Why does a headless run of a coding agent need a more complete request than the first message of a session?
a: There is no second message. In a session the agent can ask, and you can correct it after the first step. A headless run gets one request and works from it to the end, so the goal, the place, the limits and the proof must all be in it, and every gap is filled by a guess.
```

```quiz
q: `claude -p` skips the question "do you trust this folder?" that a session asks. Why does that make it risky to run in a repository you have just downloaded?
a: The folder's own settings are loaded without your yes. They can name hooks, which are commands that Claude Code runs as you at fixed moments, and tool servers that are started as processes of yours. In a session you would have been asked first. Read the folder's `.claude/` before any headless run there.
```

```quiz
q: A script pipes a diff into a headless run of Claude Code and wants to use the answer in a later step. Why is `--output-format json` better there than the plain text, and which field should be looked at first?
a: The JSON form is one object with named fields, so a script can tell the answer from facts about the run. `is_error` should be read first: some failures arrive as text on standard output, and in the plain form they look like an answer. Only then is `result` worth using.
```

## mistakes
- Reading the exit code as "the job is done". It says the run ended. Check the result with a command of your own.
- Allowing every tool to make a script work. Then one wrong proposal runs with all your rights and nobody watching. Allow the one pattern the job needs.
- Putting a headless call into a script before trying it by hand. The first surprise then happens unseen, a hundred times. Run it in the terminal first.
- Running `claude -p` in a folder whose `.claude/` you have not read. Its hooks and servers start without a question. Read first.
- Letting the script commit or push what the run produced. Nobody has read it. Stop at the diff.

## recap
- `claude -p "request"` is the same loop with no person in it: the request comes from the command line and standard input, and the answer goes to standard output.
- A tool call that would have asked you is refused, so allow beforehand exactly what the job needs.
- The exit code reports on the run, not on the work. The model's last message is text, and the diff and the proof command are the facts.
- A headless run loads the folder's settings and hooks without the trust question.
- Wrap it in checks: a clean folder before, the proof and `git diff` after, and a person for the commit.

## next
Next: git worktrees, which give each agent its own folder of the same repository.
