---
id: agents-rewind
title: Undo, and what it cannot take back
part: agents
order: 90
minutes: 25
needs: [agents-worktrees]
---
## idea
An agent can change ten files in a minute, and some of those changes will be wrong. You need a way back that is as quick as the agent, and you need to know exactly how far it reaches. There are two layers. Claude Code keeps its own, and git is the one underneath.

```term checkpoint
a copy that Claude Code keeps of a file as it was before its edit tools changed it. A new checkpoint begins with every prompt of yours that starts a turn.
```

Type `/rewind`, or press `Esc` twice at an empty prompt, and a list of your prompts appears. Pick one. Then choose what goes back to that point: the files, the conversation, or both.

These are two separate things. Putting the files back is an act on the disk. Putting the conversation back is an act on the context: everything after the chosen prompt is cut out, and the model no longer sees it. That is the one way to take a wrong turn out of the context without starting empty.

The reach of a checkpoint has three edges.

- It covers what Claude's own edit tools did. A file changed only by a shell command, such as `sed`, `mv`, `rm` or a formatter, was never copied, and it stays as it is.
- It covers files. A commit that was pushed, a row in a database, a message that was sent or a file removed in another folder are not files of this project, and no list brings them back.
- It belongs to one session and is kept for a limited time. It is a quick step back, not a history.

So git stays the floor. git compares the folder with the last commit and sees every change, whoever made it and with whatever tool. The habit has four steps.

1. Commit before you hand over a job, so that the folder is clean.
2. Let the agent work.
3. Read `git status` and `git diff`.
4. Keep the work with a commit, or throw it away.

Throwing away takes two commands, because git treats two kinds of file differently. `git restore .` puts every tracked file back as it is in the last commit. A file the agent newly made is untracked, and `git restore` leaves it alone.

```term git clean
the git command that removes untracked files. `git clean -n` only lists what would go, and `git clean -f` removes it. Ignored files are left alone.
```

## example
A model of the mechanism first. In `~/code/agents`, write `rewind.py`. It plays one turn of an agent with two kinds of tool, and only one of them keeps the old text.

```python
"""A stand-in for checkpoints: only the edit tool keeps the old text."""
import subprocess
import sys
from pathlib import Path

kept = {}


def edit(name, text):
    """The edit tool: keep the old text the first time, then write."""
    path = Path(name)
    if name not in kept:
        kept[name] = path.read_text()
    path.write_text(text)


def shell(*command):
    """A shell command: it changes what it likes, and nothing is kept."""
    subprocess.run(command, check=True)


def rewind():
    for name, old in kept.items():
        Path(name).write_text(old)
        print("put back:", name)


edit("hello.txt", "one\ntwo\n")
shell("sed", "-i", "s/5.0/6.0/", "CLAUDE.md")
shell("cp", "hello.txt", "notes.txt")
if sys.argv[1:] == ["rewind"]:
    rewind()
```

The turn does three things: an edit to `hello.txt` with the edit tool, a `sed` that changes a number in `CLAUDE.md`, and a `cp` that makes a new file. Run it in the practice project with the rewind at the end. Predict what git still sees afterwards.

```bash
cd ~/code/agents-demo
git status --short
python3 ~/code/agents/rewind.py rewind
git status --short
```

```output
put back: hello.txt
 M CLAUDE.md
?? notes.txt
```

The first `git status` printed nothing: the folder was clean, which is step 1 of the habit. The rewind put back the one file that the edit tool had touched. Two changes are still on the disk, and the rewind does not know of them. git does. Look at the one inside a tracked file.

```bash
git --no-pager diff
```

```output
diff --git a/CLAUDE.md b/CLAUDE.md
index 09d4de4..7d8333f 100644
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -1,6 +1,6 @@
 # Notes for this project
 
 - score.py prints the average of the marks given on the command line.
-- Check every change: python3 score.py 4 5 6 must print 5.0
+- Check every change: python3 score.py 4 5 6 must print 6.0
 - Bad input ends in a message and exit code 2, never in a traceback.
 - Standard library only. Ask before adding a file.
```

Your codes in the `index` line may differ. One character changed, in the line that says how every change is checked. A rewind would have left it, and a summary would not have mentioned it. Now throw the rest away. Predict what the second `git status` prints.

```bash
git restore .
git status --short
git clean -n
git clean -f
git status --short
```

```output
?? notes.txt
Would remove notes.txt
Removing notes.txt
```

`git restore .` put `CLAUDE.md` back and left `notes.txt`, because that file is in no commit and git has nothing to restore it to. `git clean -n` named it, `git clean -f` removed it, and the last status is empty. Run `-n` first every time: `git clean -f` removes your own untracked files as readily as an agent's.

## deeper
Who can take back what:

```picture
 what was changed                       /rewind     git
 ------------------------------------------------------------------
 a tracked file, by the edit tools      yes         yes: restore
 a tracked file, by a shell command     no          yes: restore
 a new file, by the edit tools          check       yes: clean
 a new file, by a shell command         no          yes: clean
 the conversation                       yes         not its business
 a commit the agent made                no          yes: reset, revert
 work you had not committed             may be      no, it was never
                                        lost        stored
 a push, a sent message, a database     no          no
```

The first two rows are the model you ran. One detail goes further than the model's name suggests: once the edit tools have touched a file, a rewind writes the kept text over whatever is there. Later changes to that same file are undone too, a shell command's and your own. That is the row "may be lost". If you edit a file in Neovim while a session works on it, a rewind can take your lines with it.

For a new file that the edit tools made, do not rely on a rule from memory. Look with `git status` after a rewind. That is the point of having two layers: the lower one shows what the upper one left.

Files and conversation can be put back separately, and each choice leaves a mismatch to think about. Put back only the files, and the context still holds the edits as done: tell Claude, or put back both. Put back only the conversation, and the files hold work that the context no longer mentions. That is useful when the work is right and the talk went astray, as long as you know it.

Rewinding the conversation ties to the lesson on context. A failed attempt that stays in the context steers every later answer. Cut it out and ask again in better words, and the model starts from the clean point.

Checkpoints are saved with the session, so they survive `claude -c`. They are not kept for ever: a session keeps a limited number, and old session data is removed after some weeks. git's own safety net, the reflog, is of the same kind: it also forgets after some weeks. A commit on a branch is what lasts.

The last row has no undo anywhere. What has left this PC, or was changed in a system that keeps no history for you, stays done. The only protection there is before the act: a deny rule, the manual mode, and reading a command before you allow it. Sort actions by this question before you let an agent run freely: can I take it back?

## exercise
Work in `~/code/agents-demo`. Start with `git status --short` printing nothing.

1. Predict the three lines of `git status --short` after `python3 ~/code/agents/rewind.py`, run with no argument. Check, then clean up with `git restore .` and `git clean -f`.
2. Change one thing: at the end of the three tool lines in `rewind.py`, add `shell("sed", "-i", "s/one/ONE/", "hello.txt")`. Now a shell command changes a file that the edit tool touched before. Predict what `cat hello.txt` prints after `python3 ~/code/agents/rewind.py rewind`. Clean up as in step 1, and take the line out again.
3. Sort six actions by who can undo them, `/rewind`, git, both or nobody: Claude edits `score.py` with its edit tool; Claude runs a formatter over ten files; Claude runs `git commit`; Claude runs `git push`; Claude writes a row into a database; you type three lines into the conversation that you wish it had never seen.
4. Start `claude --permission-mode manual`. Ask `add a line saying two to hello.txt` and allow the edit. Then type `! echo three >> CLAUDE.md`, which runs a shell command of your own. Press `Esc` twice at the empty prompt, pick your first request, and choose to put back code and conversation. Type `/exit`. Predict what `cat hello.txt` and `git status --short` show, check, and finish with `git restore .`.

```hint
For every change, ask two questions. Did Claude's own edit tools
make it? Then a checkpoint holds the old text. Is it a change to
a file in this folder at all? If not, neither layer can reach it.
```

```answer
1.  M CLAUDE.md
    M hello.txt
   ?? notes.txt
   Without the rewind, all three changes are there, and git lists
   every one: two changed tracked files and one new file.

2. one
   The rewind writes the kept text over the file, so the line
   "two" from the edit tool and the "ONE" from sed are both gone.
   A checkpoint does not undo single edits. It puts a file back to
   its old content, whatever happened to it since.

3. The edit to score.py: both. The formatter: git only, since a
   shell command made the changes. git commit: git only, with
   reset or revert, and the reflog keeps the commit. git push:
   nobody on this PC; the commits are on the server, and a revert
   can only add a commit that turns them round. The database row:
   nobody, unless the database keeps its own history. Your three
   lines: /rewind only, by putting the conversation back to the
   prompt before them. They stay in the session's file on this PC
   until that is cleaned up.

4. cat hello.txt prints "one": the edit tool made that change, so
   the checkpoint put the file back. git status --short prints
   " M CLAUDE.md": your echo was a shell command, no checkpoint
   holds the old text, and the line "three" is still there. git
   restore . removes it. The wording of the choices in the list
   differs between versions.
```

## quiz
```quiz
q: In a Claude Code session, the agent edits one file with its edit tool and changes a second file by running `sed` in the shell. You rewind to before that turn. Which file comes back, and why?
a: Only the first. A checkpoint is a copy that the edit tools keep of a file before they change it. The shell command changed the second file without any copy being taken, so there is nothing to put back. `git diff` still shows that change, and `git restore` undoes it.
```

```quiz
q: After an agent's turn you run `git restore .` to throw its work away, and `git status` still lists a file with `??`. Why is it still there, and what removes it?
a: `git restore` puts tracked files back to their committed content. A file the agent newly made is untracked: it is in no commit, so git has nothing to restore it to and leaves it. `git clean -n` lists such files and `git clean -f` removes them.
```

```quiz
q: In Claude Code you rewind only the files to an earlier point and keep the conversation. Why can the next answers of the model be confused?
a: The context still holds the tool calls and results that say the edits were made. The files on the disk say otherwise, and the model knows a file only through what is in its context. Say that the files were put back, have them read again, or rewind the conversation too.
```

```quiz
q: An agent is about to run a command that sends an e-mail to a customer list. Neither a checkpoint nor git can help afterwards. Why not, and where does the protection have to be?
a: Both undo changes to files in the project. A sent message is an effect outside this PC, and no copy kept here can bring it back. The protection must come before the act: a rule that denies or asks for such commands, a mode that asks, and a person who reads the command before allowing it.
```

```quiz
q: Why should you commit your own unfinished work before handing the same folder to a coding agent?
a: A commit is the point that `git diff` compares with. With a clean folder, the diff afterwards shows exactly the agent's work, and `git restore` throws away only that. With uncommitted work in the folder, your changes and the agent's are mixed in one diff, a restore destroys both, and a rewind can overwrite lines of yours in files the agent edited.
```

## mistakes
- Trusting `/rewind` after the agent ran shell commands that change files. Those changes stay. Run `git status` after every rewind.
- Handing over a job with uncommitted work in the folder. Your changes and the agent's cannot be told apart, and one undo takes both. Commit first.
- Running `git clean -f` without `-n` first. It removes every untracked file, your own notes included. List, read, then remove.
- Editing a file yourself while a session works on it, then rewinding. The kept text is written over your lines. Leave the files to the agent until the turn is done.
- Thinking everything can be undone. A push, a sent message and a changed database stay done. Keep those behind a question or a deny rule.

## recap
- A checkpoint keeps the old text of files that Claude's edit tools change. `/rewind` puts files, conversation or both back to one of your prompts.
- It does not cover a file changed only by a shell command, and nothing outside the project's files.
- git sees every change in the folder, whoever made it. `git restore .` puts tracked files back and `git clean` removes new ones.
- Commit before the agent starts. The diff afterwards is then exactly its work.
- What leaves this PC cannot be taken back, so that is where a question or a deny rule belongs.

## next
Next: which model does the work, how hard it thinks, and the usage limit, as three sides of one trade-off.
