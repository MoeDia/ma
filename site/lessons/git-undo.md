---
id: git-undo
title: Undo in git: restore, revert, reset
part: programming
order: 64
minutes: 28
needs: [git-merge-conflicts]
---
## idea
An editor has one undo key. Git has several undo commands, and choosing the wrong one is how work gets lost. They stop being confusing once you ask one question first: in which of the three places is the thing you want to take back? The working tree, the index and the commits each have their own way back.

Two words are new.

```term revert
to make a new commit that does the opposite of an older one. The older commit stays in the history.
```

```term reflog
git's own diary of every commit `HEAD` has pointed at in this repository, newest first. `git reflog` prints it.
```

In the working tree: you edited a file and want the edit gone. `git restore FILE` copies the file from the index over your version. This is the one undo in this lesson that truly destroys something, because the edit was never stored anywhere in git.

In the index: you ran `git add` too early. `git restore --staged FILE` copies the file's last committed version into the index. The file in your folder is not touched, so nothing is lost.

In the newest commit: the message has a slip, or a file was forgotten. `git commit --amend` makes a new commit from the index and puts it in the place of the last one.

In an older commit: `git revert COMMIT` works out the diff of that commit, turns it round, and commits the result. Nothing old is touched.

The branch itself: `git reset` moves the name of your branch to another commit. `git reset --soft HEAD~1` moves only the name: the index and the folder stay, so the dropped commit's changes wait in the index. `git reset --hard HEAD~1` moves the name and then overwrites the index and the folder from that commit.

Commits that a reset or an amend leaves behind are not deleted. They have lost their branch name, and the reflog still lists them.

## example
The `shelf` repository holds three books in three commits. First the two undos before a commit. Predict each status:

```bash
cd ~/code/git/shelf
echo "Scribble" >> books.txt
git restore books.txt
git status --short
echo "Paper Boats" >> books.txt
git add books.txt
git restore --staged books.txt
git status --short
```

```output
 M books.txt
```

The first status printed nothing: `git restore` put the committed file back, and the scribble is gone for good. The second shows `M` on the right. The fourth book was taken out of the index again, and it is still in the file.

Now commit it with a slip in the message, repair the message, and then take the whole commit back with a revert:

```bash
git commit -q -am "add a forth book"
git commit -q --amend -m "add a fourth book"
git revert --no-edit HEAD
git log --oneline -n 3
```

```output
[main cc46b3c] Revert "add a fourth book"
 Date: Thu Dec 31 04:12:05 2026 +0000
 1 file changed, 1 deletion(-)
cc46b3c (HEAD -> main) Revert "add a fourth book"
141e12b add a fourth book
489aa4c add a third book
```

Your codes and the date differ. The commit with the slip is not in the log: the amended one stands in its place. The revert did not remove a commit. It added one, whose diff is the fourth book's diff turned round: one line out. `books.txt` holds three books again.

Now the case that surprises. Throw both commits away with a hard reset, then ask the reflog:

```bash
git reset --hard HEAD~2
git log --oneline -n 1
git reflog -n 4
```

```output
HEAD is now at 489aa4c add a third book
489aa4c (HEAD -> main) add a third book
489aa4c (HEAD -> main) HEAD@{0}: reset: moving to HEAD~2
cc46b3c HEAD@{1}: revert: Revert "add a fourth book"
141e12b HEAD@{2}: commit (amend): add a fourth book
2bfddc6 HEAD@{3}: commit: add a forth book
```

The log ends at the third book, as if the rest had never been. The reflog shows every place `HEAD` has been, and all are still there: the revert, the amended commit, and even `2bfddc6`, the commit with the slip that the amend replaced. Bring the fourth book back by its code, with your code in place of this one:

```bash
git reset --hard 141e12b
```

`books.txt` has four lines again, and the log has four commits.

## deeper
Each undo moves content against the direction of `git add` and `git commit`, or moves a name:

```picture
 working tree             index                   commits
      |                     |                        |
      | ----- git add ----> | ---- git commit -----> |
      |                     |                        |
      | <-- git restore --- | <- restore --staged -- |
      |    (edit is lost)   |    (nothing is lost)   |

                           name of     index      folder
                           the branch
 git reset --soft  C       moves to C  kept       kept
 git reset         C       moves to C  from C     kept
 git reset --hard  C       moves to C  from C     from C
 git revert        C       one new commit that undoes C
 git commit --amend        one new commit in place of the last
```

The rule behind the table is from the lesson on commits: a commit can never be changed, because its name is a hash of its content. So no command here edits a commit. Amend makes a new commit with the same parent and moves the branch name to it. Reset only moves the name. The commits left behind keep existing, without a branch name. That is the same state as after `git branch -D`, from the lesson on branches.

The reflog is a plain text file in `.git/logs`. Every time `HEAD` moves, git adds a line to it. `HEAD@{1}` means where `HEAD` was one move ago. Entries are kept for at least 30 days, and git clears commits away only when no name and no reflog line leads to them.

So what is truly lost?

- An edit that was never added or committed, once `git restore` or `git reset --hard` overwrites the file. Git never had a copy.
- A file git never tracked, once you `rm` it.
- The reflog itself, and every commit with it, if `.git` is deleted. They are kept nowhere else.

Anything that was once committed can be reached for weeks.

Between revert and reset the question is who has the commits. Reset and amend change which commits your branch leads to. That is harmless for commits only you have. For commits you have already shared, as the lesson on remotes will show, use revert: it only adds.

## exercise
1. In `~/code/git/proj`, spoil the script with `echo "oops" >> greet.sh`. Predict the mark in `git status --short`, then undo the edit and check.
2. Make a file with `echo "notes" > todo.txt` and `git add` it. Predict the mark. Take it out of the index again and predict the mark once more. Then `rm todo.txt`.
3. Add a line with `echo 'echo "bye"' >> greet.sh` and commit with `-am "add by"`. Note the code in `git log --oneline -n 1`. Predict: after `git commit --amend -m "say bye at the end"`, is the code the same? Check.
4. Predict, then try: run `git reset --soft HEAD~1`. What do `git log --oneline -n 1`, `git status --short` and `cat greet.sh` show? Commit again with the same message.
5. Predict, then change one thing: run `git reset --hard HEAD~1` instead. What does `cat greet.sh` show now? Find the lost commit with `git reflog -n 3` and bring it back.
6. In `~/code/git/try`, write `four` into `a.txt` and commit. Then undo that commit with a revert. How many commits did the log gain in this step, and what does `a.txt` hold?

```hint
restore copies towards the folder, restore --staged towards the
index. A new message means new content, and the code is a hash.
For step 5, the line HEAD@{1} of the reflog is where HEAD stood
before the reset: git reset --hard takes a code or HEAD@{1}.
```

```answer
1.  M greet.sh, then git restore greet.sh, and the status is empty.
   The oops line is gone for good; it was never in git.

2. A  todo.txt after git add.
   git restore --staged todo.txt
   ?? todo.txt: untracked again, and the file itself is untouched.

3. git commit -am "add by"
   git log --oneline -n 1         cb2d225 (HEAD -> main) add by
   git commit --amend -m "say bye at the end"
   git log --oneline -n 1         ba1204d (HEAD -> main) say bye ...

   The code changed. The message is part of what is hashed, so the
   amended commit is a new commit that took the old one's place.

4. git reset --soft HEAD~1
   git log --oneline -n 1         eeb3bb3 (HEAD -> main) shout the ...
   git status --short             M  greet.sh
   cat greet.sh                   three lines, bye among them

   Only the name main moved back. The bye line is still in the
   folder and in the index, ready to be committed again:

   git commit -m "say bye at the end"

5. git reset --hard HEAD~1
   cat greet.sh                   two lines: the bye line is gone

   git reflog -n 3
   eeb3bb3 (HEAD -> main) HEAD@{0}: reset: moving to HEAD~1
   61dbbc2 HEAD@{1}: commit: say bye at the end
   eeb3bb3 (HEAD -> main) HEAD@{2}: reset: moving to HEAD~1

   git reset --hard HEAD@{1}
   HEAD is now at 61dbbc2 say bye at the end

   The script has three lines again. The commit was never deleted;
   main had only stopped pointing at it.

6. echo "four" > a.txt
   git commit -am "make it four"
   git revert --no-edit HEAD
   cat a.txt                      three, after two and a half

   The log gained two commits: make it four, and
   Revert "make it four". Both stay in the history.
```

## quiz
```quiz
q: In git you edit a file, do not add or commit it, and run `git restore` on it. Can the edit be recovered with the reflog? Why?
a: No. The reflog lists commits that `HEAD` has pointed at. An edit that was never added or committed was never stored in git, so once `git restore` overwrites the file there is no copy anywhere.
```

```quiz
q: What is the difference between `git reset --soft HEAD~1` and `git reset --hard HEAD~1` for the files in your folder?
a: `--soft` moves only the branch name back one commit; the index and the folder keep their content, so the dropped commit's changes are still there, staged. `--hard` also overwrites the index and the folder from the older commit, so those changes leave the folder.
```

```quiz
q: After `git commit --amend` with a corrected message, the last commit has a different short code. Why, when only the message changed?
a: A commit's name is a hash of all it holds, the message included. Git cannot edit a commit, so amend makes a new commit with the new message and moves the branch to it. The old commit still exists and is listed in the reflog.
```

```quiz
q: A wrong git commit is five commits back in the history, and other people already have that history. Which undo fits, `git revert` or `git reset --hard`, and why?
a: `git revert`. It adds a new commit that undoes the wrong one and leaves every existing commit in place. A reset would drop the five newer commits from your branch and make your history differ from everyone else's.
```

```quiz
q: You ran `git reset --hard HEAD~3` in git and now regret it. The three commits are missing from `git log`. How do you get them back, and why is that possible?
a: Run `git reflog`, find the line from before the reset, and `git reset --hard` to its code (or to `HEAD@{1}`). Reset only moved the branch name; the commits still exist, and the reflog remembers where `HEAD` was.
```

```quiz
q: You ran `git add` on a file too early and want it out of the next commit without losing your edits. Which command, and what does it copy where?
a: `git restore --staged` with the file's name. It copies the file's version from the last commit into the index. The working tree is not touched, so the edits stay in the file.
```

## mistakes
- Using `git restore FILE` to "see the old version". It overwrites your edits at once, with no question and no way back. To look, use `git diff`; restore only what you mean to throw away.
- `git reset --hard` with uncommitted work in the folder. The reflog brings back commits, not edits that were never committed. Commit first, or check `git status --short` before any hard reset.
- Amending or resetting commits that others already have. Your branch then leads to different commits than theirs. For shared history, undo with `git revert`.
- Thinking a revert deletes a commit. It adds one. The wrong commit and its revert both stay, which is the honest record of what happened.
- Deleting the project folder and starting again after a bad reset. The reflog inside `.git` was the way back, and it went with the folder.

## recap
- Ask where the thing is: `git restore` for the folder, `git restore --staged` for the index, amend for the newest commit, revert for an older one.
- No command changes a commit. Amend and reset make the branch name point elsewhere; revert adds a commit.
- `--soft` keeps index and folder, `--hard` overwrites both.
- The reflog lists everywhere `HEAD` has been, so anything once committed can be found again for weeks.
- Only what was never committed is truly lost.

## next
Next: how to put unfinished work aside for a moment, and how to give a commit a name that people can read.
