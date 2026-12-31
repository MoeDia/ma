---
id: git-log-diff
title: Reading what changed
part: programming
order: 50
minutes: 24
needs: [git-commit]
---
## idea
`git status --short` says that a file changed: an `M` in one of two columns. It does not say what changed. Before you save a step you want to see exactly which lines go into it, and later you want to see what an old commit did. Reading two versions of a file side by side and searching for the difference with your eyes does not work beyond a few lines.

Git does the comparing. It takes two versions, finds the lines they share, and shows only the lines that differ, with a little of what surrounds them.

```term diff
the lines that differ between two versions of a file: `-` in front of a line that is only in the old version, `+` in front of a line that is only in the new one.
```

```term hunk
one block of a diff: a line that starts with `@@` and says where in the file the block is, then a few unchanged lines, then the lines that differ.
```

A diff always has two sides, and the command says which two. This is the whole map:

- `git diff` compares the working tree with the index: what you changed and have not added. It is the right column of the short status.
- `git diff --staged` compares the index with the last commit: what the next commit will hold. It is the left column.
- `git show` compares a commit with its parent, under the commit's message. With no name after it, it shows `HEAD`, the newest.
- `git diff A B` compares any two commits.

A commit can be named by its short code. It can also be named from where you stand: `HEAD~1` is the parent of `HEAD`, and `HEAD~2` the one before that.

`git log` walks the chain from `HEAD` backwards, parent by parent. `--oneline` gives one line each, `-n 3` stops after three, and `-p` adds every commit's diff.

Git has no idea of a changed line. A line you edited appears twice: the old one with a minus, the new one with a plus.

One shortcut: `git commit -a` runs `git add` on every tracked file that changed, then commits. `-am "..."` joins it with the message. It skips files git does not track yet.

## example
The trip project holds two commits: the broken program and the fix. Ask what the fix was. `--no-pager` prints the plain form:

```bash
cd ~/code/python/trip
git --no-pager show
```

```output
commit 2488caf56ff4ef87a89f04f142a77d58c4566975
Author: you <you@example.com>
Date:   Thu Dec 31 04:03:59 2026 +0000

    fix total

diff --git a/trip.py b/trip.py
index 5bfca22..09ad37c 100644
--- a/trip.py
+++ b/trip.py
@@ -2,5 +2,5 @@ km = [120, 80, 100]
 hours = [1.5, 1, 2]
 total = 0
 for k in km:
-    total = k
+    total = total + k
 print(round(total / sum(hours), 1), "km/h")
```

Your commit's name and date differ. Read the diff from its top. `--- a/trip.py` is the old side, `+++ b/trip.py` the new side. Skip the `index` line. `@@ -2,5 +2,5 @@` says: this hunk shows 5 lines of the old file from line 2, and 5 lines of the new file from line 2. The text after it is a nearby line from above, to help you find the place. Lines with a space in front are the same on both sides. The whole repair is one line out and one line in.

Now type `git show` without `--no-pager`. On this PC git sends diffs through delta, which draws the same facts differently:

```output
Δ trip.py
────────────────────────────────────────────────────────────

───────────────────────┐
•  km = [120, 80, 100] │
───────────────────────┘
  2 ⋮  2 │hours = [1.5, 1, 2]
  3 ⋮  3 │total = 0
  4 ⋮  4 │for k in km:
  5 ⋮    │    total = k
    ⋮  5 │    total = total + k
  6 ⋮  6 │print(round(total / sum(hours), 1), "km/h")
```

There are no signs. The two columns are line numbers, old and new. A line with only an old number was taken out, and it is red. A line with only a new number was put in, and it is green. The rule under the file name runs the width of your terminal.

Now the case that surprises, in the `shelf` repository, where the third book still waits in the working tree. Predict what each of the three diffs shows:

```bash
cd ~/code/git/shelf
git --no-pager diff
git add books.txt
git --no-pager diff
git --no-pager diff --staged
```

The first prints a hunk that ends in `+Nine Rivers`. The second prints nothing at all. The third prints the same hunk as the first. Nothing was lost in the middle: `git add` copied the change into the index, so the working tree and the index became equal, and plain `git diff` compares exactly those two. Finish with `git commit -m "add a third book"`.

## deeper
Each form of the command compares two of the places from the last lesson:

```picture
 working tree           index                   HEAD       HEAD~1
 (the folder)           (the next commit)       (newest)   (its parent)
      |                     |                      |           |
      +----- git diff ------+                      |           |
      |                     +- git diff --staged --+           |
      |                                            +- git show +
      +--------------- git diff HEAD --------------+
```

The long line at the bottom is the one form the idea left out: `git diff HEAD` compares the folder with the last commit and passes over the index.

A commit stores whole files, not changes. So a diff is not read from anywhere: git works it out at the moment you ask, from two full versions. That is why any two commits can be compared, however far apart, and why `git show` can present a commit as a change although no change is stored.

The comparing is done line by line. Git looks for the longest runs of lines that are equal on both sides and reports the rest. Three results follow from that rule.

- Change one character and the whole line is shown, once as taken out and once as put in.
- Move a paragraph and it is shown as taken out in one place and put in at another. Git does not know that it moved.
- Spaces count. A line that only lost its four leading spaces is a different line. In Python that changes what the program does, as the stray `print` in the project showed.

A file git does not track is not in the index at all, so `git diff` has no old side for it and shows nothing. A new file appears in `git diff --staged` after `git add`, with every line marked as put in.

When a diff or a log is longer than the window, it opens in a pager: Space for the next page, `q` to leave. In delta's view, `n` jumps to the next commit, file or hunk, and `N` to the one before. A short one is printed and the prompt returns.

## exercise
1. In `~/code/git/try`, the commit holds `one` and the file holds `two`. Predict the plain diff: how many lines are marked, and with which signs? Check with `git --no-pager diff`.
2. Predict, then run `git add a.txt`. What do `git diff` and `git diff --staged` show now? Commit with the message `change one to two`.
3. In `~/code/git/proj`, open `greet.sh` in Neovim and change `hi` to `hello there`. Read the diff. Make a new file with `echo plan > plan.txt`. Predict what `git commit -am "greet in full"` puts into the commit, then run it and look at `git status --short`. Remove `plan.txt` again with `rm plan.txt`.
4. Predict, then change one thing: what does `git diff HEAD~1 HEAD` show in `proj`? And with the two names the other way round?
5. Find the slip. A friend's diff reads `-echo "Packed: passport"`, `+echo "Packed: passport and charger"`, then `-ls ~/trip`, `+ls ~/trp`. They commit it as "mention the charger". What else did they change, and what does it break?

```hint
Step 2: which two places does each form compare, and which two are
equal after git add? Step 3: -a adds changed files that git already
tracks. Step 4: the first name is the old side. Step 5: read each
minus line against the plus line under it, letter by letter.
```

```answer
1. Two lines: -one and +two. An edited line is one line out and
   one line in.

2. git diff shows nothing: the folder and the index are equal.
   git diff --staged shows -one and +two: the index against the
   last commit.

   git commit -m "change one to two"

3. The plain diff, from git --no-pager diff:

   @@ -1,2 +1,2 @@
    #!/usr/bin/env bash
   -echo "hi"
   +echo "hello there"

   git commit -am "greet in full"
   [main 489ad05] greet in full
    1 file changed, 1 insertion(+), 1 deletion(-)

   git status --short
   ?? plan.txt

   Only greet.sh went in. plan.txt was never added, so git does not
   track it, and -a passes over it.

4. The same hunk as in step 3: hi out, hello there in. HEAD~1 is
   the old side. With HEAD first and HEAD~1 second the signs swap:
   -echo "hello there" and +echo "hi". A diff has a direction.

5. They also changed ~/trip to ~/trp, a slip of the fingers. The
   script now fails on that line: ls says the folder does not
   exist. The message mentions only the charger. Reading the diff
   before the commit would have shown the second pair.
```

## quiz
```quiz
q: In git you change a file and run `git add` on it. Then `git diff` prints nothing. Where did the change go, and which command shows it?
a: It is in the index. Plain `git diff` compares the working tree with the index, and after `git add` those two are equal. `git diff --staged` compares the index with the last commit and shows the change.
```

```quiz
q: You change one word in a ten-word line of a file. How does a git diff show that, and why?
a: As two lines: the whole old line with a minus and the whole new line with a plus. Git compares line by line and knows only equal lines and different lines, not changes inside a line.
```

```quiz
q: A git commit stores the full content of its files, not the changes. How can `git show` still display a commit as a list of changed lines?
a: Git computes the diff when you ask, by comparing the commit's files with those of its parent commit. Nothing about the change is stored; it follows from the two snapshots.
```

```quiz
q: A diff hunk starts with `@@ -8,4 +8,6 @@`. What does that line tell you about the two versions of the file?
a: The hunk shows 4 lines of the old version starting at its line 8, and 6 lines of the new version starting at line 8. So here the new version is two lines longer.
```

```quiz
q: You create a new file in a git repository and run `git diff`. Nothing about the new file appears. Why, and how do you see it?
a: Git does not track the file yet, so it is not in the index and plain `git diff` has nothing to compare it with. After `git add`, `git diff --staged` shows it, every line marked as put in.
```

```quiz
q: In git, what does the name `HEAD~1` mean, and what does `git diff HEAD~1 HEAD` show?
a: `HEAD~1` is the parent of the commit you stand on. The command shows what the newest commit changed: the same lines `git show` prints under the message.
```

## mistakes
- Committing without reading the diff. The stray print or the slip of the fingers goes into the history under a message that does not mention it. Run `git diff` before `git add`, or `git diff --staged` after it.
- Taking an empty `git diff` to mean that nothing changed. It only says the working tree equals the index. The change may be added already: look with `git diff --staged` or the status.
- `git commit -a` with a new file in mind. A file never added is not tracked, so `-a` leaves it out and the commit is incomplete. `git add` the new file by name first.
- Taking the red lines for errors. Red means taken out, green means put in. Neither says right or wrong.
- Giving the two commits of `git diff A B` in the wrong order. The diff then reads backwards: what was added looks taken out. The older one goes first.

## recap
- A diff shows only the lines that differ between two versions: `-` is the old side, `+` the new side, and an edited line appears as both.
- `git diff` is folder against index, `git diff --staged` is index against last commit, `git show` is a commit against its parent.
- Git stores whole files and computes every diff when asked, line by line.
- On this PC delta draws diffs with two columns of line numbers and colours; `git --no-pager` gives the plain form.
- Read the diff before every commit.

## next
Next, a branch: a second line of commits, where an idea can be tried without touching `main`.
