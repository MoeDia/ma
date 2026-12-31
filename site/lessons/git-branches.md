---
id: git-branches
title: A branch as a safe experiment
part: programming
order: 60
minutes: 24
needs: [git-log-diff]
---
## idea
So far every commit went onto one line, `main`. That is fine for small steps you are sure of. An idea you are not sure of is another matter: it may take five commits, and it may fail. If those commits go onto `main`, the main line holds half-done work for days, and giving up means taking five commits back out.

A branch solves this by being very little. It is a name that points at one commit. `main` is such a name, and you can make more.

`git switch -c dessert` makes a new name, `dessert`, pointing at the commit you stand on, and moves you onto it. `HEAD`, which says where you stand, now names `dessert`. Nothing is copied and no file changes.

From then on one rule does all the work: a new commit moves the branch that `HEAD` names, and no other. Commits made on `dessert` push `dessert` forward. `main` stays where it was, still pointing at the old commit.

`git switch main` moves `HEAD` back to `main` and makes the files in the folder equal to main's commit. The work on `dessert` leaves the folder, and it is safe in the commits. `git branch` lists the names, with a star by yours. The prompt shows it too.

If the idea is good, it comes back into `main`.

```term merge
bringing the commits of another branch into the branch you stand on: `git merge dessert`, typed on `main`.
```

```term fast-forward
the simplest merge: your branch has no commits the other one lacks, so git only moves your branch's name forward to the other's commit.
```

Once merged, the second name is of no more use, and `git branch -d dessert` deletes it. The commits stay: `main` points at them now. If the idea was bad, you switch to `main` and leave the branch alone, and `main` never saw it. For a branch whose commits were never merged, `-d` refuses, so that work is not lost by accident.

Making a branch costs almost nothing, so make one for every idea that is more than one sure step.

## example
A menu, with a dessert tried on its own branch:

```bash
cd ~/code/git
git init -q menu
cd menu
echo "soup" > menu.txt
git add menu.txt
git commit -q -m "start with soup"
git switch -c dessert
echo "cake" >> menu.txt
git commit -q -am "add cake"
git log --oneline
```

```output
Switched to a new branch 'dessert'
623be21 (HEAD -> dessert) add cake
df55db2 (main) start with soup
```

The log shows the two names. `dessert` moved forward with the new commit, and `main` still points at the first one. Go back and look, then merge:

```bash
git switch -q main
cat menu.txt
git merge dessert
cat menu.txt
git branch -d dessert
```

```output
soup
Updating df55db2..623be21
Fast-forward
 menu.txt | 1 +
 1 file changed, 1 insertion(+)
soup
cake
Deleted branch dessert (was 623be21).
```

On `main` the cake was gone from the file, and after the merge it was back. `Fast-forward` says that no new commit was made: the name `main` moved from `df55db2` to `623be21`.

Now the case that surprises. Start a second idea, edit the file, and switch back before committing. Predict what `cat` shows on `main`:

```bash
git switch -q -c drinks
echo "tea" >> menu.txt
git switch main
cat menu.txt
```

```output
M	menu.txt
Switched to branch 'main'
soup
cake
tea
```

The tea came along to `main`. It was never committed, so it was on no branch: it was only in the working tree, and a repository has one working tree for all its branches. Git warned with `M menu.txt`: this file carries a change. Put the tea where it belongs, and look again:

```bash
git switch -q drinks
git commit -q -am "add tea"
git switch -q main
cat menu.txt
```

Now `main` shows soup and cake only. The tea is in a commit, and that commit is on `drinks`. Leave `drinks` unmerged: the next lesson needs it.

## deeper
A branch is a small text file in `.git` that holds one commit's full name. `HEAD` is another, and it holds the name of a branch:

```bash
cat .git/HEAD
cat .git/refs/heads/main
```

```output
ref: refs/heads/main
623be21951e782f3db0ec36a8c35eb6bfb94b13c
```

Your forty characters differ. The second file is 41 bytes long, the name and a line end, and that is all a branch is. This is the menu after the last command of the example:

```picture
 df55db2 <---- 623be21 <---- 43a14a5
 soup          add cake      add tea
                  ^             ^
                 main         drinks
                  ^
                 HEAD
```

Every command of this lesson is a change to those small files. `git switch -c` writes a new file with the current commit's name in it and points `HEAD` at it. `git commit` writes the new commit's name into the file `HEAD` names. A fast-forward merge writes the other branch's commit name into yours. `git branch -d` removes a file. The commits themselves, from the lesson on commits, are never changed, because their names are hashes of their content.

`git switch` does a second thing: it makes the index and the folder equal to the commit of the branch you go to. It rewrites only the files that differ between the two commits. That explains the tea. `menu.txt` was the same in both commits, so git left the file alone, with your edit in it. Had the file differed between the two branches, git would have refused to switch, with "Your local changes to the following files would be overwritten", and changed nothing.

Deleting a branch deletes a name, never a commit. After a merge the commits are still reachable from `main`. `git branch -D`, with a capital letter, deletes a name even when no other name leads to its commits. They then have no name at all. Git keeps such commits for some weeks before it clears them away, and the lesson on undoing shows how to find them in that time.

## exercise
1. In `~/code/git/try`, `a.txt` holds `two`, committed on `main`. Predict: you make a branch `idea`, change the file to `three` there, commit, and switch back to `main`. What does `a.txt` hold? Do it, with the message `change two to three`.
2. Predict, then try: what does `cat .git/HEAD` print now, and what after `git switch idea`? Switch back to `main` afterwards. Leave `idea` unmerged.
3. In `~/code/git/proj`, make a branch `shout`. In Neovim, change `hello there` in `greet.sh` to `HELLO THERE`. Commit with the message `shout the greeting`. Run `./greet.sh` on `shout`, then on `main`. Merge `shout` into `main`, run it once more, and delete the branch.
4. Predict, then change one thing: in `menu`, on `main`, run `git branch -d drinks`. What does git do? Why is that the helpful answer?
5. You want to rename every file of a project and are not sure it is a good idea. On `main`, or on a branch? Say what you do if it turns out badly.

```hint
git switch puts the files of the branch you go to into the folder.
HEAD holds the name of the branch you are on. For step 4, ask
whether any other name leads to the commit "add tea".
```

```answer
1. git switch -c idea
   echo three > a.txt
   git commit -am "change two to three"
   git switch main
   cat a.txt               two

   main still points at the commit that holds two. three is in a
   commit that only idea leads to.

2. ref: refs/heads/main, then ref: refs/heads/idea. Switching
   rewrites that one line (and the files that differ).

3. git switch -c shout
   nvim greet.sh           (change the words, then :wq)
   git commit -am "shout the greeting"
   ./greet.sh              HELLO THERE
   git switch main
   ./greet.sh              hello there
   git merge shout         Updating ..., Fast-forward
   ./greet.sh              HELLO THERE
   git branch -d shout     Deleted branch shout (was eeb3bb3).

   The same command printed two things on two branches: the folder
   holds the files of the branch you stand on.

4. error: the branch 'drinks' is not fully merged

   Nothing is deleted. The commit "add tea" can be reached only
   through the name drinks. Without the name it would be lost from
   view, so -d refuses and names the -D that would force it.

5. On a branch. If it turns out badly: git switch main, and main
   is as it was before the experiment. The branch can stay for a
   later look or be deleted with -D once you are sure.
```

## quiz
```quiz
q: In git, what exactly is created when you run `git switch -c idea`, and why is it fast even in a project with thousands of files?
a: A small file holding the name of the commit you stand on, and `HEAD` is pointed at it. No project file is copied: a branch is only a name for a commit.
```

```quiz
q: You are on branch `idea` in git and make a commit. What happens to the branch `main`?
a: Nothing. A new commit moves only the branch that `HEAD` names, here `idea`. `main` keeps pointing at the commit it pointed at before.
```

```quiz
q: On a git branch you edit a file but do not commit. You switch to another branch, and your edit is still in the file. Why is it there?
a: An uncommitted edit belongs to no branch. It lives in the working tree, and a repository has one working tree for all its branches. Only commits belong to branches, so commit first if the work should stay on its branch.
```

```quiz
q: `git merge idea` prints "Fast-forward". What did git do, and under which condition is that possible?
a: It moved your branch's name forward to idea's newest commit and made no new commit. That is possible when your branch has no commits of its own since `idea` began, so idea's line simply continues yours.
```

```quiz
q: Why does `git branch -d idea` refuse to delete a branch whose commits were never merged?
a: The branch name is the only thing that leads to those commits. Deleting it would leave them with no name, as good as lost. `-d` protects them; `-D` deletes the name anyway.
```

```quiz
q: After merging a git branch into `main` you delete the branch. Are its commits deleted too?
a: No. Deleting a branch removes a name, not commits. After the merge, `main` leads to the same commits, so they remain in the history.
```

## mistakes
- Trying a risky idea on `main`. When it fails, the main line is full of commits to take back. Make a branch first; giving up is then one `git switch main`.
- Switching with uncommitted edits and thinking they stayed behind. They travel with the folder. Commit on the branch before you switch, and read the `M` lines that `git switch` prints.
- Forgetting which branch you are on, and committing there. Look at the prompt, or at the first line of `git status`, before every commit.
- Forcing a delete with `git branch -D` to make the refusal go away. That drops the only name of commits never merged. Use `-d`, and read why it refuses.
- Thinking a branch is a copy of the project. It is one line in a small file. The files in the folder change when you switch because git rewrites them from the commit.

## recap
- A branch is a name that points at one commit; `HEAD` names the branch you are on.
- A new commit moves the branch `HEAD` names and no other, so work on a branch leaves `main` untouched.
- `git switch` changes `HEAD` and rewrites the folder from that branch's commit; uncommitted edits belong to no branch.
- `git merge` brings a branch's commits into yours; a fast-forward only moves the name.
- Deleting a branch deletes a name. `-d` refuses when that name is the only way to its commits.

## next
Next: what a merge does when both branches have moved, and what to do when the two changed the same line.
