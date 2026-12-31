---
id: proj-habits
title: The habit tracker and its .gitignore
part: programming
order: 1410
minutes: 30
needs: [proj-site]
---
## idea
In the bookshelf project a file that was missing from the commits made a visitor's first command fail. This project has the opposite problem: files in the folder that must never reach a commit. As long as they are only untracked, every `git status` lists them with `??`, the real news drowns among them, and one `git add .` puts them all into the next commit. You met the cure in one line during the coding session: a `.gitignore`. This lesson is about how it decides.

```term ignored file
a file that git does not track and that matches a pattern in `.gitignore`. `git status` does not list it, and `git add .` does not add it.
```

A `.gitignore` holds one pattern on a line. The patterns are the globs of the shell, with a few rules about slashes:

- `days.txt` matches that name in the top folder and in every folder below it.
- `/days.txt`, with a slash in front, matches only beside the `.gitignore` itself.
- `__pycache__/`, with a slash at the end, matches folders only.
- `*.log` matches every name that ends in `.log`. The star stands for any characters except a slash.
- `!keep.log` makes an exception to an earlier line, and a line that starts with `#` is a note.

One rule stands above the patterns: they are asked about untracked files only. A file that is already in a commit stays tracked, whatever the list says.

Three kinds of file belong on the list. The first is what a program makes again by itself: Python's `__pycache__`, a compiled program, cargo's `target`. The second is what is yours alone, such as the days you marked in a tracker. The third is a secret, such as a key, and a secret is better kept outside the project folder altogether.

The `.gitignore` itself is committed, so every clone has the same list. Make it the first commit of a project, before anything can slip in.

```term git check-ignore
a command that says whether git ignores a name. With `-v` it prints the file, the line number and the pattern that decided.
```

The project is a habit tracker. Its code is for everyone, and the days it records are yours.

## example
A practice folder with five things in it, of which one is source code:

```bash
mkdir -p ~/code/git/ignore-try && cd ~/code/git/ignore-try
git init -q
mkdir __pycache__ old
touch habits.py days.txt old/days.txt run.log __pycache__/habits.pyc
git status --short
```

```output
?? __pycache__/
?? days.txt
?? habits.py
?? old/
?? run.log
```

Write three patterns, and ask for the status with the ignored names shown too. Predict what becomes of `old/days.txt`.

```bash
printf '__pycache__/\n/days.txt\n*.log\n' > .gitignore
git status --short --ignored
git check-ignore -v days.txt old/days.txt run.log
```

```output
?? .gitignore
?? habits.py
?? old/
!! __pycache__/
!! days.txt
!! run.log
.gitignore:2:/days.txt	days.txt
.gitignore:3:*.log	run.log
```

`!!` marks an ignored name. `check-ignore` names the line that decided: line 2 for `days.txt`, line 3 for `run.log`. For `old/days.txt` it prints nothing, and `old/` is still listed with `??`. The slash in front of `/days.txt` ties the pattern to the top folder. Without it, both files would be ignored.

Now the case that surprises. Commit what is left, then make the classic mistake: commit a key, and put it on the list afterwards.

```bash
git add .
git commit -q -m "start"
echo "door code 4321" > key.txt
git add key.txt
git commit -q -m "add the key"
echo "key.txt" >> .gitignore
echo "door code 9999" > key.txt
git status --short
git check-ignore -v key.txt
```

```output
 M .gitignore
 M key.txt
```

The key is on the list, and git still reports every change to it. `check-ignore` prints nothing: for git the name is not ignored. The file was added before the pattern existed, so it is tracked, and the list is never asked about a tracked file. `git add .` was safe here only because the `.gitignore` was written first.

## deeper
For every name it meets in the folder, git asks two questions, in this order:

```picture
 a name in the folder
        |
        v
 is it in the index?  --- yes --->  tracked: compared at every
        |                           status; the list is not asked
        no
        v
 does a pattern match? -- yes --->  ignored: not listed, and not
        |                           taken by "git add ."
        no
        v
 untracked: listed with ??, and taken by "git add ."
```

The index is the record of the next commit, from the lesson on commits. A file is in it from its first `git add`. So the list filters only the search for new files. It was never a rule about what a repository may hold.

That explains both cures. `git rm --cached FILE` takes a file out of the index and leaves it in the folder. After the next commit the first question answers no, and the pattern works. `git add -f FILE` goes the other way: it adds a file although a pattern matches. The list keeps honest mistakes out. It stops nobody who insists.

It also explains what the list cannot do. A commit is a whole snapshot and never changes. The commit named "add the key" holds the key for ever, and every clone has it. Ignoring the file afterwards only stops new versions from following. A secret that was committed once must be replaced by a new one.

Patterns can live in three places. The `.gitignore` in the top folder is shared with every clone. A `.gitignore` inside a folder speaks for that folder and below. And `.git/info/exclude` holds patterns for your clone alone, never committed: the place for the leftovers of your own tools.

The list has other readers. `fd` and `rg`, and with them the finder keys of Neovim, skip what it names, as the lesson on those tools said. So an ignored file is also a file your searches do not show, until you add `fd -I` or `rg --no-ignore`.

Where the simple story ends: ignored does not mean safe. An ignored file is in no commit, so no clone has it. `days.txt` exists once, in your folder. If it matters, it needs the backup that the lesson on backups described, because git will not help.

## exercise
1. Make `~/code/projects/habits` with `git init -q`. The first commit is the `.gitignore`: one pattern for Python's cache folder and one for a file `days.txt` in the top folder, each with a note above it that says which kind of file it is.
2. The test first, in `test_habits.py`. A text of marks stands for the days, `x` for a day done and a dot for a day missed. `streak(days)` is the number of days done in a row at the end: 3 for `"xx.xxx"`, 0 for `"xx."`, 0 for an empty text. Watch it fail, write `streak` in `habits.py`, and commit both with `git add .`. Before the commit, predict what `git status --short` shows after the test has run.
3. Make it a command. `python3 habits.py done` adds an `x` to `days.txt` beside the program, `python3 habits.py missed` adds a dot, and with no word it changes nothing. Each time it prints `streak`, the number and the marks. A missing `days.txt` counts as no days. Commit the program, then mark four days: done, done, missed, done. Predict what `git status --short` prints, and what it prints with `--ignored`.
4. Write a README that answers the five questions. Under Data, say that the file is the reader's own and is not in the repository. Copy `check.sh` from the bookshelf project. Predict: the clone has no `days.txt`. Does the check pass? Run it and commit. `git ls-files` lists the files git tracks: predict its lines.
5. Back in `~/code/git/ignore-try`, cure the key. Run `git rm --cached key.txt`, then `git status --short`, then commit with `git commit -am "stop tracking the key"`. Predict each: is `key.txt` still in the folder? What does `git check-ignore -v key.txt` print now?
6. Change the question and predict again: is the old door code gone from the repository? Look with `git log --oneline -- key.txt` and `git show` on the older of the two codes.

```hint
days.split(".") cuts the text at each dot, and [-1] is the last
piece: the marks after the last dot. Path(__file__).parent /
"days.txt" is the file beside the program, and it has .exists(),
.read_text() and .write_text(). For step 4, remember why the
bookshelf's clone failed, and what your program does when the
file is missing.
```

```answer
1. .gitignore:

   # made again by Python
   __pycache__/
   # mine alone: the days I marked
   /days.txt

   git add .gitignore
   git commit -m "keep caches and my own days out of git"

2. test_habits.py:

   from habits import streak

   assert streak("xx.xxx") == 3
   assert streak("xx.") == 0
   assert streak("") == 0
   print("ok")

   git status --short shows two lines, and no __pycache__, though
   Python made that folder when the test ran:

   ?? habits.py
   ?? test_habits.py

3. habits.py:

   import sys
   from pathlib import Path

   DAYS = Path(__file__).parent / "days.txt"


   def streak(days):
       return len(days.split(".")[-1])


   if __name__ == "__main__":
       days = ""
       if DAYS.exists():
           days = DAYS.read_text().strip()
       if len(sys.argv) > 1:
           if sys.argv[1] == "done":
               days += "x"
           else:
               days += "."
           DAYS.write_text(days + "\n")
       print("streak", streak(days), days)

   The four runs print:

   streak 1 x
   streak 2 xx
   streak 0 xx.
   streak 1 xx.x

   git status --short prints nothing: the program is committed,
   and the only new file is ignored. With --ignored:

   !! __pycache__/
   !! days.txt

4. README.md:

   # habits

   Marks each day as done or missed, and counts the days done in
   a row.

   Needs: Python 3, and nothing else.

   Run:

       python3 habits.py

   It prints your streak and your days. With done or missed after
   it, it marks today first.

   Tests:

       python3 test_habits.py

   Data: your days are kept in days.txt, beside the program: x
   for a day done, a dot for a day missed. The file is yours
   alone. Git ignores it, and the program starts it when it is
   missing.

   ./check.sh passes, and the visitor sees an empty tracker:

   streak 0
   ok
   the README is true

   The bookshelf's clone failed because its program needed a file
   that was in no commit. Here the program does not need one.
   A project with private data has to work without it.

   git ls-files:

   .gitignore
   README.md
   check.sh
   habits.py
   test_habits.py

5. git rm --cached prints rm 'key.txt', and the status shows

    M .gitignore
   D  key.txt

   The D in the left column says that the next commit drops the
   file. It is still in the folder: ls shows it. After the commit
   the file is untracked, the pattern is asked, and check-ignore
   prints

   .gitignore:4:key.txt	key.txt

6. No. The log shows two commits, with your own codes:

   95b95ee stop tracking the key
   4692c09 add the key

   git show on the older one prints the line +door code 4321.
   The commit is a snapshot and cannot change, and every clone
   holds it. The door needs a new code.
```

## quiz
```quiz
q: A file is committed to a git repository, and afterwards its name is written into `.gitignore`. Does git stop reporting changes to it? Why?
a: No. The patterns are asked only about files git does not track. This file is in the index, so git compares it at every status and never consults the list. `git rm --cached FILE` takes it out of the index and keeps it in the folder; after the next commit the pattern works.
```

```quiz
q: In a `.gitignore`, what is the difference between the patterns `notes.txt` and `/notes.txt`?
a: `notes.txt` matches that name in the top folder and in every folder below it. `/notes.txt` matches only the file beside the `.gitignore` itself, because a slash in front ties the pattern to that folder.
```

```quiz
q: A password was committed to a git repository by mistake. The owner deletes the file, adds its name to `.gitignore` and commits. Is the password safe now?
a: No. The earlier commit is a whole snapshot that still holds the file, and every clone has that commit. Ignoring a name only keeps new versions out. The password must be changed.
```

```quiz
q: A git project ignores its data file because the data is private. What must the program do so that a visitor's fresh clone still runs, and what should the README say?
a: The program must work when the file is missing, for example by starting with no data, because the clone does not have it. The README should say where the data is kept and that it is not part of the repository.
```

```quiz
q: You cannot tell why git leaves a file out of `git status`. Which command names the cause, and what does it print?
a: `git check-ignore -v NAME`. It prints the file that holds the pattern, the line number and the pattern itself, such as `.gitignore:3:*.log`. If it prints nothing, no pattern matches or the file is tracked.
```

```quiz
q: A file is listed in `.gitignore`, and the folder that holds the project is deleted by accident. A clone of the repository exists on another disk. Is the file in the clone?
a: No. An ignored file is in no commit, and a clone holds only commits. The file existed once, in the lost folder. Data that matters and is ignored needs a backup of its own.
```

## mistakes
- Writing the `.gitignore` after the first `git add .`. What is tracked stays tracked, and the cache or the data is in the history. Commit the `.gitignore` first.
- Hiding a secret in the project with a pattern. One `git add -f`, or one commit made before the pattern, and it is out for good. Keep secrets outside the project folder.
- Leaving the `.gitignore` itself untracked. The next clone has no list, and its first `git add .` takes everything. Commit it like any other file.
- Writing `days.txt` when you mean one file in the top folder. The pattern also hides every `days.txt` in the folders below. Put a slash in front.
- Taking ignored for backed up. No commit holds an ignored file. Back up what matters by other means.

## recap
- A `.gitignore` is a list of glob patterns, one on a line, for names git should neither list nor add.
- The patterns are asked about untracked files only: what is already tracked stays tracked until `git rm --cached` takes it out of the index.
- Three kinds of file belong on the list: what a program makes again, what is yours alone, and secrets, which are safer outside the folder.
- `git check-ignore -v` names the pattern that decides, and `git status --ignored` shows what is left out.
- The list keeps mistakes out of future commits and changes nothing in the commits that exist.

## next
Next: the snake game, a loop of input, update and draw around one struct, with its tests run by `make test`.
