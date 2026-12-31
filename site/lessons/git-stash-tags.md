---
id: git-stash-tags
title: Put work aside, and name a moment
part: programming
order: 66
minutes: 24
needs: [git-undo]
---
## idea
Two small problems are left over from the lessons on branches and commits, and both are solved by one more kind of name.

The first: you are in the middle of an edit, the file is half done, and you need a clean folder now. Perhaps you must switch branch and git refuses, as in the lesson on branches: "Please commit your changes or stash them". Perhaps you want to run the program as it was before your edit. A commit of half-done work is not what you want on the branch, and `git restore` would destroy the edit.

The second: a commit's name is forty characters that nobody can say or remember, and a branch name moves on with every commit. Neither can stand for "the version I handed in on Friday".

```term stash
a place where git keeps uncommitted changes off every branch. `git stash` moves your changes there and leaves the folder clean; `git stash pop` brings them back.
```

```term tag
a name for one commit that never moves, such as `v1.0`. A tag can be used wherever a commit's code can.
```

`git stash` takes the changes to tracked files, in the folder and in the index, saves them, and makes both equal to the last commit. `git stash list` shows what is put aside, newest first. `git stash pop` puts the newest back and removes it from the list. `-m` gives a stash a message.

A stash is for minutes. It has no place in the history, and it is easy to forget. Work that must wait longer belongs in a commit on its own branch, with a message such as "half done: fifth book". You can amend or reset that commit later, with the commands of the last lesson.

Tags come in two kinds. `git tag NAME` makes a light tag: the name and nothing else. `git tag -a NAME -m "..."` makes an annotated tag, which also records who made it, when, and a message. `git tag` lists them. Use annotated tags for versions: `git describe` counts only those.

`git describe` names the commit you stand on by the nearest tag before it. Programs use it to print their own version.

## example
The `shelf` repository has four books in four commits. Start a fifth, write a note in a new file, and put the work aside. Predict what the status shows afterwards:

```bash
cd ~/code/git/shelf
echo "Glass Harbour" >> books.txt
echo "ask for the red one" > wish.txt
git stash -m "half a fifth book"
git status --short
git stash list
```

```output
Saved working directory and index state On main: half a fifth book
?? wish.txt
stash@{0}: On main: half a fifth book
```

`books.txt` is back at four lines and has no mark. The surprise is `wish.txt`: it is still in the folder. A stash takes changes to files git tracks, and git has never tracked this one. `git stash -u` takes untracked files too. Now bring the work back:

```bash
git stash pop
git status --short
rm wish.txt
```

The status shows ` M books.txt` again, and `?? wish.txt`, which never left. The list is empty.

Now a tag. Predict which commit it names: the folder holds five books, the last commit four.

```bash
git tag -a v1.0 -m "four books on the shelf"
git describe
git commit -q -am "add a fifth book"
git describe
git log --oneline -n 2
```

```output
v1.0
v1.0-1-g19b916b
19b916b (HEAD -> main) add a fifth book
141e12b (tag: v1.0) add a fourth book
```

A tag names a commit, not the folder, so `v1.0` is the commit with four books. The uncommitted fifth book played no part. After the next commit, `main` moved on and the tag stayed. `v1.0-1-g19b916b` reads: one commit after `v1.0`, at the commit `19b916b`. The `g` only marks what follows as a git code. Your code differs.

The tag works wherever a commit is expected. `git diff v1.0 HEAD` shows what changed since that version, and `git show v1.0` prints the tag's message and the commit under it.

## deeper
Branches, tags and the stash are the same thing three times: a small file in `.git/refs` that holds a commit's name. They differ only in who moves them.

```picture
 3965b36 <-- 045d807 <-- 489aa4c <-- 141e12b <-- 19b916b
                                        ^           ^
                                      v1.0         main <-- HEAD
                                    (never moves)  (moves at each commit)

 git describe:   v1.0 - 1 - g19b916b
                  |     |       |
        the nearest tag |       this commit's short code
               commits since the tag
```

A branch moves because `HEAD` names it, and a commit moves whatever `HEAD` names. `HEAD` never names a tag, so nothing moves a tag. That is the whole difference between `.git/refs/heads/main` and `.git/refs/tags/v1.0`.

A light tag's file holds the commit's name. An annotated tag's file holds the name of a small record of its own, with the tagger, the date, the message and the commit's name inside. That record is why `git show v1.0` can print "four books on the shelf".

You can look at a tagged version in the folder with `git switch --detach v1.0`. `HEAD` then holds a commit's name directly and names no branch. Look, run, compare, and do not commit there: a commit made in that state moves no branch. `git switch main` comes back.

A stash is a commit as well. `git stash` commits your changes on no branch, writes the commit's name into `.git/refs/stash`, and does a hard reset. The list is the reflog of that one name. Two results follow. A stash is as safe as a commit while `.git` lives. And `git stash pop` is a merge of that commit into your folder, so it can conflict like any merge, with the same markers. Git then says "The stash entry is kept", so nothing is lost: settle the file, and remove the entry with `git stash drop`.

Stashes do not belong to a branch. One made on `main` pops onto any branch you stand on. That is useful when you began an edit on the wrong branch: stash, switch, pop.

## exercise
1. In `~/code/git/proj`, add a line with `echo 'echo "wait"' >> greet.sh`. Predict what `./greet.sh` prints now, what it prints after `git stash`, and what after `git stash pop`. Check all three. Then drop the edit with `git restore greet.sh`.
2. Predict, then try: make a new file with `echo x > new.txt` and run `git stash`. What does git answer, and why? Remove the file.
3. Tag the commit you stand on with `git tag -a v1.0 -m "greets and says bye"`. Add a line with `echo 'echo "see you"' >> greet.sh` and commit it with the message `say see you`. Predict what `git describe` prints, then check.
4. Predict, then change one thing: give the new commit a light tag with `git tag v1.1`. What does `git describe` print now? And `git describe --tags`? Delete the light tag with `git tag -d v1.1`, make `v1.1` again as an annotated tag, and run `git describe` once more.
5. You must stop for a week in the middle of a change to three files. Stash or branch? Give two reasons.

```hint
A stash takes changes to tracked files only. git describe looks for
the nearest annotated tag and counts the commits since. For step 5,
ask what you will see in a week that tells you the work exists.
```

```answer
1. With the edit:      HELLO THERE, bye, wait
   After git stash:    HELLO THERE, bye
   After git stash pop: HELLO THERE, bye, wait

   The stash emptied the folder of the edit, so the script ran as
   committed, and the pop put the edit back.

2. No local changes to save

   new.txt is untracked, and nothing else is changed, so there is
   nothing a stash would take. git stash -u would take it.

3. git describe prints v1.0-1-gd09ff53, with your own code: one
   commit after v1.0.

4. git describe still prints v1.0-1-gd09ff53. It passes over light
   tags. git describe --tags counts them and prints v1.1.

   git tag -d v1.1
   git tag -a v1.1 -m "says see you"
   git describe            v1.1

   Standing exactly on an annotated tag, describe prints the tag
   alone.

5. A branch, with a commit. The branch shows in git branch and the
   commit has a message, so in a week you can see that the work
   exists and what it was. A stash has no place in the log and is
   easy to forget, and a pop after a week of other commits is more
   likely to conflict.
```

## quiz
```quiz
q: In git you have edited a tracked file and also created a brand-new file. You run `git stash`. Which of the two is still in the folder afterwards, and why?
a: The new file. A stash takes changes to files git tracks. The new file was never added, so git does not track it and leaves it where it is. `git stash -u` includes untracked files.
```

```quiz
q: A git branch and a git tag are both names for a commit. After you make a new commit on the branch, where does each name point, and why?
a: The branch points at the new commit: a commit moves the branch that `HEAD` names. The tag still points at the old commit, because `HEAD` never names a tag and nothing else moves one.
```

```quiz
q: `git describe` prints `v2.1-3-g4f8a2c1`. What do the three parts say?
a: The nearest annotated tag before the commit you stand on is `v2.1`; you are 3 commits after it; and the commit's short code is `4f8a2c1`. The `g` only marks the code as git's.
```

```quiz
q: Why is unfinished work that must wait a week better kept as a commit on a branch than in a git stash?
a: A branch has a name you see in `git branch`, and its commit has a message and a place in the log. A stash sits outside the history, belongs to no branch, and is easily forgotten or popped in the wrong place.
```

```quiz
q: `git stash pop` reports a conflict. What happened to the stashed work, and what do you do?
a: A pop merges the stashed changes into the folder, and that merge hit a place both sides changed. The stash entry is kept, so nothing is lost. Settle the marked file as in any merge, then remove the entry with `git stash drop`.
```

```quiz
q: You run `git tag v1.0` while your folder holds uncommitted edits. Does the tag include those edits?
a: No. A tag names a commit, here the last one, and the edits are in no commit. To tag the edits, commit them first and tag the new commit.
```

## mistakes
- Using the stash as a store. Five stashes later nobody knows what `stash@{3}` was. Stash for minutes; for anything longer, commit on a branch.
- Stashing and forgetting. The folder looks clean, so the work seems finished or lost. Run `git stash list` when something is missing.
- Expecting a new file to be stashed. It stays in the folder, because git does not track it. Add it first, or use `git stash -u`.
- Tagging before committing. The tag lands on the last commit, without the edits you meant. Commit, check the log, then tag.
- Light tags for versions. `git describe` does not count them, and they record neither a date nor a reason. Use `git tag -a` with a message.

## recap
- `git stash` puts uncommitted changes to tracked files aside and cleans the folder; `git stash pop` brings them back.
- A stash is a commit on no branch: safe, but outside the history, so use it for minutes only.
- A tag is a name for one commit that never moves; an annotated tag also holds who, when and why.
- `git describe` names a commit as tag, commits since, and short code.
- Branch, tag and stash are all small files holding a commit's name; only a branch is moved by committing.

## next
Next: a second copy of the repository in another place, and how commits travel between the two.
