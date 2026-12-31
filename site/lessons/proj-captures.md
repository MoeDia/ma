---
id: proj-captures
title: The captures project, told in commits
part: programming
order: 1380
minutes: 35
needs: [rust-small-tool]
---
## idea
You know how to make a history: one idea in each commit, and a message that says it. You know how to look at one step with `git show`. This lesson turns that round. The problem: a project you open for the first time, or your own after a year, is a folder of finished files. The files show what the program is. They do not show in which order it grew, which line answers which trouble, or why a strange check is there. The history holds those answers, if it was written to be read.

Four commands read it:

- `git log --oneline --reverse` lists the steps with the oldest on top. The plain log starts at `HEAD` and walks back from parent to parent, so the newest comes first; `--reverse` turns the finished list round.
- `git log --stat` adds, under each commit, the files it touched and how many lines went in and out.
- `git log --oneline -- FILE` keeps only the commits that changed that one file.
- `git blame FILE` goes down to single lines.

```term git blame
a command that prints a file with, in front of every line, the short code of the commit that last wrote that line.
```

From a line you get a code, and `git show` on that code gives the message: the reason the line exists.

A history is readable when it has three properties. The first you know: one idea in each commit. The second is the message.

```term subject and body
the two parts of a commit message. The subject is the first line and says what the commit does. The body, after an empty line, says why, when the diff cannot show it.
```

`git commit -m "subject" -m "body"` writes both. `--oneline` shows only the subject.

The third property: every commit runs. Its tests pass. Then any step of the story can be visited and tried, by you or by a command.

Over the next lessons you make six small projects, each carrying one such idea. The first, captures, counts the screenshots of each month. A screenshot on this PC is named after its moment, like `2026-12-18_14-05-31.png`, so the month is in the name.

## example
Make the project, and write the test before the code, as the lesson on tests taught:

```bash
mkdir -p ~/code/projects/captures && cd ~/code/projects/captures
git init -q
nvim test_names.py
```

```python
from captures import month

assert month("2026-12-18_14-05-31.png") == "2026-12"
print("ok")
```

`python3 test_names.py` fails with `No module named 'captures'`, as it should. Save that step, then write `captures.py`:

```bash
git add test_names.py
git commit -q -m "add a test for month"
nvim captures.py
```

```python
def month(name):
    return name[:7]
```

The first seven characters of the name are the year, a dash and the month. Run the test, save the second step, and read the story from its start:

```bash
python3 test_names.py
git add captures.py
git commit -q -m "find the month in a screenshot's name"
git log --oneline --reverse
```

```output
ok
13219a5 add a test for month
e94f1fa find the month in a screenshot's name
```

Your codes differ, because your name and the time are part of what is hashed. Now the case that surprises. A history is more than a list of messages: every step is still there, whole, and can be put back into the folder. Go to the first step and run its test. Predict what you see.

```bash
git switch -q --detach HEAD~1
ls
python3 test_names.py
git switch -q main
```

```output
ModuleNotFoundError: No module named 'captures'
```

`ls` shows no `captures.py`: the folder holds the first snapshot, and in that snapshot the project does not run. The history proves that the test came first, at a price: one of its steps is broken. Anyone who visits it, and any command that tests it, meets a failure that says nothing about the code. So from here on, a test and the code that makes it pass go into one commit. You still write the test first and watch it fail. You commit when it passes.

## deeper
The finished project will have five commits. Lay them out as a table, with one column for each commit and one row for each file:

```picture
                13219a5   e94f1fa   7d15e6f    f76356e   4012f50
                a test    month     refuse     count     README
                alone               notes.txt

 test_names.py    +4        .       +1         +4 -1       .
 captures.py                +2      +6 -1      +18         .
 sample/                                       4 files     .
 README.md                                                 +11

 oldest  <----- each commit names the one on its left -----  HEAD
```

Each reading command is a walk over this table. `git log` starts at the right and follows the parents to the left. `--stat` prints one column. A commit stores whole files and no changes, as the lesson on diffs showed, so the numbers are worked out when you ask, from a commit and its parent.

`git log -- captures.py` is the row of that file: the commits where the row has an entry. Git finds them without reading the file. Each commit names a tree, and the tree holds the name of the file's blob. That name is the hash of the content, so two equal names mean equal content, and the commit is skipped.

`git blame` walks one row line by line. A line stays with the newest commit until git reaches a commit whose parent does not have that exact line. Here the rule from the lesson on diffs returns: git has no idea of a changed line. A line with one new space in front is an old line taken out and a new line put in. So blame names the commit that last touched a line, which is not always the one that thought of it. The diff of the named commit shows, with a minus, what stood there before.

Three limits. The history shows what was committed and nothing of what was tried between two commits. A message is a claim written by a person; the diff is the fact. And a project saved as one large commit has a table with one column: every line is blamed on it, and there is no order to read.

The third property pays off with `git bisect run` from the lesson on halving: it runs a command at commits of its choice and reads the exit code. A commit that fails for a reason of its own sends that search the wrong way.

## exercise
Work in `~/code/projects/captures`, with the two commits of the example. Each step ends in one commit that holds the test and the code together.

1. The third commit. Predict first: what does `month("notes.txt")` give now? Add the line `assert month("notes.txt") is None` to the test and watch it fail. Change `month`: only a name that starts like a screenshot (four digits, a dash, two digits, a dash, two digits, an underscore) has a month, and any other name gives `None`. `re.search` with `^` at the start of the pattern does it. Commit both files with the subject `ignore names that are not screenshots` and a body that says why.
2. The fourth commit. Write `count(names)`: it returns a dictionary from each month to the number of names in it, and skips names without a month. Test it with the list below and with an empty list. Then make the file a command: under the guard, list the folder named by the first argument and print each month with its count, in order. Make a folder of empty sample files to try it on, and commit everything with the subject `count the screenshots of each month`.

```bash
mkdir sample
touch sample/2026-11-03_09-15-00.png sample/2026-11-20_18-40-12.png
touch sample/2026-12-18_14-05-31.png sample/notes.txt
python3 captures.py sample
```

3. The fifth commit. Write `README.md`: a line `# captures`, one sentence that says what the project does, and the two commands that run it and test it. Commit it.
4. Now read. Predict how many lines `git log --oneline -- captures.py` prints, then run it. Run `git log --stat --oneline`: which commit was the largest step?
5. Predict which commit stands in front of the line `return name[:7]`, then run `git --no-pager blame -s -L 6,9 captures.py`. `-s` leaves out the author and the date, and `-L 6,9` keeps lines 6 to 9. Take the code in front of line 7 and run `git --no-pager show --stat` on it. What does the body tell you that the diff could not?
6. Visit every step. Predict what each of the five prints:

```bash
for c in $(git log --reverse --format=%h); do
    git switch -q --detach "$c"
    python3 test_names.py 2>&1 | tail -n 1
done
git switch -q main
```

7. Change one thing in thought, and predict again. Suppose step 1 had been two commits: the new test line alone, and then the fix. How many lines would the loop print, and which would be errors?

```hint
The pattern is r"^\d{4}-\d{2}-\d{2}_". The test list is
["2026-11-03_09-15-00.png", "notes.txt", "2026-11-20_18-40-12.png"]
and count gives {"2026-11": 2} for it. counts.get(m, 0) + 1 is
the running total from the lesson on dictionaries. p.name is the
last part of a path p, and Path(...).iterdir() gives the paths in
a folder. --format=%h prints only each commit's short code.
```

```answer
1. "notes.t": the first seven characters of any name.

   git commit -am "ignore names that are not screenshots" \
       -m "month gave notes.t for notes.txt, which is no month."

2. captures.py:

   import re
   import sys
   from pathlib import Path


   def month(name):
       if re.search(r"^\d{4}-\d{2}-\d{2}_", name):
           return name[:7]
       return None


   def count(names):
       months = {}
       for name in names:
           m = month(name)
           if m is not None:
               months[m] = months.get(m, 0) + 1
       return months


   if __name__ == "__main__":
       names = [p.name for p in Path(sys.argv[1]).iterdir()]
       months = count(names)
       for m in sorted(months):
           print(m, months[m])

   test_names.py:

   from captures import count, month

   assert month("2026-12-18_14-05-31.png") == "2026-12"
   assert month("notes.txt") is None
   names = ["2026-11-03_09-15-00.png", "notes.txt",
            "2026-11-20_18-40-12.png"]
   assert count(names) == {"2026-11": 2}
   assert count([]) == {}
   print("ok")

   python3 captures.py sample prints:

   2026-11 2
   2026-12 1

   git add captures.py test_names.py sample
   git commit -m "count the screenshots of each month"

   For your own shots: python3 captures.py ~/Pictures/Screenshots.
   The folder exists once you have taken a screenshot.

3. README.md:

   # captures

   Counts the screenshots in a folder, month by month.

   Run:

       python3 captures.py sample

   Tests:

       python3 test_names.py

4. Three lines: the first and the last commit did not touch the
   file.

   f76356e count the screenshots of each month
   7d15e6f ignore names that are not screenshots
   e94f1fa find the month in a screenshot's name

   The largest step is the fourth: 6 files changed, 22
   insertions(+), 1 deletion(-).

5. e94f1fa 6) def month(name):
   7d15e6f 7)     if re.search(r"^\d{4}-\d{2}-\d{2}_", name):
   7d15e6f 8)         return name[:7]
   7d15e6f 9)     return None

   The line was written in the second commit, and blame names the
   third. The third commit moved it four spaces to the right, and
   for git that is an old line out and a new line in.

   git --no-pager show --stat 7d15e6f prints the author, the date,
   and then:

       ignore names that are not screenshots

       month gave notes.t for notes.txt, which is no month.

    captures.py   | 7 ++++++-
    test_names.py | 1 +
    2 files changed, 7 insertions(+), 1 deletion(-)

   The diff shows that a check was added. Only the body says which
   wrong answer made it necessary.

6. ModuleNotFoundError: No module named 'captures'
   ok
   ok
   ok
   ok

   Only the first step, the test alone, cannot run.

7. Six lines, two of them errors: the first as before, and the
   third, AssertionError, where the new claim stood without the
   code that keeps it.
```

## quiz
```quiz
q: `git log` lists the newest commit first. Why does it come out in that order, and which option shows a project's story from its beginning?
a: Git starts at `HEAD` and follows each commit to its parent, so it meets the newest first. `git log --reverse` turns the finished list round and puts the oldest on top.
```

```quiz
q: In a git repository, `git blame` names commit B in front of a line that was first typed in the older commit A. Commit B only indented that line. Why does blame name B?
a: Git compares whole lines. An indented line has different bytes, so for git the old line was removed and a new one added in B. Blame names the last commit that touched a line; the diff of B shows, with a minus, what stood there before.
```

```quiz
q: A git history has a commit that holds only a new test, which fails, and the code that makes it pass comes in the next commit. What is the cost of saving it that way?
a: The project does not run at that commit. Anyone who visits it meets a failure that is no bug, and `git bisect run`, which tests commits by a command's exit code, can be sent the wrong way. Commit the test together with the code that makes it pass.
```

```quiz
q: A project is saved in git as one commit named "final" that holds every file. What can `git log --stat`, `git log -- FILE` and `git blame` no longer tell a reader?
a: Nothing about how it grew. There is one step, so there is no order, every file was "changed" in that step, and every line is blamed on it. The reader cannot learn which part came first or why any line exists.
```

```quiz
q: In a git repository with forty commits, `git log --oneline -- notes.py` prints two lines. What does that say, and how can git tell without reading the file forty times?
a: Only two commits changed `notes.py`. For each commit git compares the name of the file's blob with the name in the parent's tree. The name is the hash of the content, so equal names mean an unchanged file.
```

```quiz
q: A commit changes `if n > 0` to `if n >= 0`, and its message is the one word "fix". What is missing, and where in a commit message does it belong?
a: The reason: which wrong answer the old line gave. The subject should say what the commit does, and a body under it, written with a second `-m`, should say why, because the diff shows the change and not the trouble that caused it.
```

## mistakes
- Saving a whole project as one commit named `final`. Nobody can read how it grew or go back to a step. Commit each idea when its test passes.
- Committing a failing test alone, to prove it came first. That step of the history cannot run. Write the test first, and commit it with the code that makes it pass.
- A subject that says `fix` or `changes`. The log becomes a list of words that tell nothing. Say what the commit does, and add a body when the reason is not in the diff.
- Taking the commit that blame names for the origin of a line. It is the last commit that touched the line, and that may have been an indent. Look at that commit's diff for what stood there before.
- Forgetting `git switch main` after a visit to an old commit. You stand on no branch, and new commits there belong to none. Switch back before you work.

## recap
- A history that is written to be read tells the order in which a program grew and the reason for each part.
- `git log --reverse` reads it from the start, `--stat` shows where each step worked, `-- FILE` follows one file, and `git blame` leads from a line to its commit and message.
- A readable history has one idea in each commit, a subject that says what and a body that says why, and tests that pass at every step.
- Every commit is a whole snapshot that can be put back into the folder and run.

## next
Next: the bookshelf project, whose README makes claims about the code that you test like the code itself.
