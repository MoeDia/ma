---
id: git-rebase
title: Replaying a branch on newer work
part: programming
order: 730
minutes: 30
needs: [git-branches, git-remote]
---
## idea
A branch `idea` began at some commit of `main`. While you worked on it, `main` gained a commit of its own. You know one way to bring the two lines together: a merge, which makes a commit with two parents. The history then shows a fork and a join for every small branch, for ever. Often you would rather have the history you would have had if you had started the branch today: one straight line, your commits after main's newest.

```term replay
to take the change one commit made, the difference between it and its parent, and make the same change on top of another commit. The result is a new commit.
```

```term rebase
`git rebase main`, typed on a branch: git finds the commit where the branch left `main`, replays each of the branch's commits since then, in order, on top of main's newest commit, and then moves the branch name to the last copy.
```

A rebase does not move commits, because nothing can. A commit's name is a hash of its content, and its parent's name is part of that content. The same change on a new parent is therefore a new commit with a new name. The old commits stay in the store, unchanged, with no branch leading to them.

Afterwards `main` can be fast-forwarded to the branch: `git switch main`, then `git merge idea`. No merge commit is needed, because the branch now starts at main's newest commit.

Each replayed commit is a small merge, so each can stop with a conflict. You settle it as in a merge: edit the file, `git add` it, then `git rebase --continue`. `git rebase --abort` puts everything back as it was before the rebase began.

```term ORIG_HEAD
a name git sets just before a rebase, a merge or a reset moves a branch: the commit the branch stood on before. `git reset --hard ORIG_HEAD` undoes a finished rebase.
```

One rule limits all this. Rebase only commits that nobody else has. The remote, and anyone who fetched from it, still hold the old commits. Your branch no longer leads to them, so the two histories part. For a branch others have, bring `main` in with `git merge main`: it adds a commit and replaces none.

## example
A new repository in which `main` moves on while `idea` is being written:

```bash
cd ~/code/git
git init -q replay
cd replay
echo "bread" > list.txt
git add list.txt
git commit -q -m "start the list"
git switch -q -c idea
echo "tea" > drinks.txt
git add drinks.txt
git commit -q -m "add tea"
echo "milk" >> drinks.txt
git commit -q -am "add milk"
git switch -q main
echo "butter" >> list.txt
git commit -q -am "add butter"
git switch -q idea
git log --oneline --graph --all
```

```output
* 9d217c7 (HEAD -> idea) add milk
* 1608d77 add tea
| * c36eaf0 (main) add butter
|/  
* 257e171 start the list
```

Your codes differ, here and below. Write down the code of your `add tea`. Now replay, and predict which lines of the graph keep their code:

```bash
git rebase main
git log --oneline --graph --all
git log --oneline ORIG_HEAD
```

```output
Successfully rebased and updated refs/heads/idea.
* a615a17 (HEAD -> idea) add milk
* a28dc0d add tea
* c36eaf0 (main) add butter
* 257e171 start the list
9d217c7 add milk
1608d77 add tea
257e171 start the list
```

One straight line. The two commits of `main` kept their codes. `add tea` and `add milk` have new ones: they are copies, made on top of `add butter`. The last three lines show the old pair, reached through `ORIG_HEAD`. They still exist, and their line still starts at `start the list`. Finish as planned:

```bash
git switch -q main
git merge idea
git branch -d idea
```

Git answers `Fast-forward`, and the branch name is deleted.

Now a conflict. A branch changes the butter, and so does `main`:

```bash
git switch -q -c evening
echo "salted butter" >> list.txt
git commit -q -am "add salted butter"
git switch -q main
echo "olive oil" >> list.txt
git commit -q -am "add olive oil"
git switch -q evening
git rebase main
cat list.txt
```

Among the lines git prints is `CONFLICT (content): Merge conflict in list.txt`, and the file reads:

```output
bread
butter
<<<<<<< HEAD
olive oil
||||||| parent of b9f502e (add salted butter)
=======
salted butter
>>>>>>> b9f502e (add salted butter)
```

Look at which side is called `HEAD`. You stand on `evening`, yet `HEAD` is main's line, the olive oil. In a rebase git builds the new line starting from `main`, and your commit is the thing being brought in. The sides are the other way round from a merge. Both lines are wanted here, so open `list.txt` in Neovim, delete the four marker lines, and save. Then:

```bash
git add list.txt
git rebase --continue
```

Neovim opens with the commit's message; `:wq` keeps it. Git ends with `Successfully rebased and updated refs/heads/evening.`

## deeper
The first rebase of the example, as commits:

```picture
 before:
            1608d77 --- 9d217c7   <-- idea
           / add tea    add milk
  257e171
           \
            c36eaf0   <-- main
            add butter

 after git rebase main, typed on idea:

            1608d77 --- 9d217c7   no branch leads here now
           /
  257e171
           \
            c36eaf0 --- a28dc0d --- a615a17   <-- idea
            ^ main      add tea     add milk
                        copies: new parent, so new names
```

`git cat-file -p` on the old and the new `add tea` shows what a copy is. The message and the author line are the same. The parent differs. The tree differs too: the new commit's files include the butter, which the old one never had. The committer line carries a new time, since git records who made a commit and when, apart from who wrote the change.

Each replay uses the three-version rule of a merge. The base is the old parent of the commit being replayed. One side is where the new line has got to. The other side is the commit itself. That is why the middle part of the markers says "parent of", and why `HEAD` is the new line.

While a rebase runs, `HEAD` points at no branch. Git builds the copies first and moves the branch name only at the very end. So an abort is safe: the branch name never moved, and the copies made so far are dropped. The unfinished state is kept in the folder `.git/rebase-merge`, as a waiting merge is kept in `MERGE_HEAD`.

The old commits are what the lesson on undoing called commits left behind. The reflog leads to them for weeks. After that git may clear them away.

Now the rule about sharing, from the mechanism. Suppose `idea` was pushed before the rebase. The remote's `idea` points at the old commits. Yours points at the copies, which do not descend from them. Moving the remote's name would not be a fast-forward, so `git push` is refused, as in the lesson on remotes.

There is one case where a rebase is the right tool with a remote. You have commits you never pushed, and the remote has new ones. Plain `git pull` stops and asks how to join them. `git pull --rebase` fetches and then replays your unpushed commits on top of `origin/main`. Nobody else has those commits, so nothing shared is replaced, and the next `git push` is a fast-forward.

A rebase that ends without a conflict proves as little as a clean merge. Every copy is a state of the files that never existed before and was never run. Run the program afterwards.

## exercise
Work in `~/code/git/replay`, on `main`, after the example.

1. Predict first: you rebased `idea` in the example. Which lines will differ between `git cat-file -p` of your old `add tea` and of the new one, and which will be the same? Check with the two codes from your screen.
2. Bring `evening` into `main` and delete the branch. Then make a branch `lamp` with one commit that adds a file `lamp.txt`. Go back to `main` and commit a new file `news.txt`. Switch to `lamp`. Predict the first two lines of `git log --oneline` now, and the first three after `git rebase main`. Then run both.
3. Undo the rebase with `git reset --hard ORIG_HEAD` and look at `git log --oneline --graph --all`. Then rebase again, fast-forward `main` to `lamp`, and delete `lamp`.
4. Give the repository a remote and a second user: `git init -q --bare ../replay.git`, then `git remote add origin ../replay.git`, `git push -q -u origin main`, and `git clone -q ../replay.git ../replay2`. In `replay2`, add the line `jam` to `list.txt`, commit and push. Back in `replay`, add the line `juice` to `drinks.txt` and commit. Predict what `git pull` does now. Run it.
5. Run `git pull --rebase`, then `git log --oneline -n 3`, then `git push`. Which commit has a new code, and why was it safe to replace?
6. Say why. You pushed a branch yesterday and a friend fetched it. Today you rebase it on `main`. What does `git push` answer, and what would you have typed to bring `main` in without that trouble?

```hint
A copy has the same change and message, on another parent. In step
2, a branch's log shows only commits it leads to. In step 4, each
side has a commit the other lacks.
```

```answer
1. The tree and parent lines differ, and the time at the end of
   the committer line. The author line and the message are the
   same. The new commit has another parent, and its files include
   main's butter, so its tree is another object.

2. git switch -q main
   git merge -q evening
   git branch -d evening
   git switch -q -c lamp
   echo "lamp" > lamp.txt
   git add lamp.txt
   git commit -q -m "add lamp"
   git switch -q main
   echo "news" > news.txt
   git add news.txt
   git commit -q -m "add news"
   git switch -q lamp
   git log --oneline -n 2      add lamp, add salted butter
   git rebase main
   git log --oneline -n 3      add lamp, add news, add salted butter

   Before, lamp did not lead to "add news" at all. After, the
   copy of "add lamp" sits on top of it, with a new code.

3. git reset --hard ORIG_HEAD
   git log --oneline --graph --all

   * 2ea285c (HEAD -> lamp) add lamp
   | * 63bb3e7 (main) add news
   |/  
   * bd10239 add salted butter

   The fork is back, with the old code of "add lamp": the name
   lamp points at the old commit again. Then:

   git rebase main
   git switch -q main
   git merge lamp              Fast-forward
   git branch -d lamp

4. cd ../replay2
   echo "jam" >> list.txt
   git commit -q -am "add jam"
   git push -q
   cd ../replay
   echo "juice" >> drinks.txt
   git commit -q -am "add juice"
   git pull

   It fetches, then stops:
   fatal: Need to specify how to reconcile divergent branches.

   main has "add juice", origin/main has "add jam", and neither
   can be slid onto the other. git status says the two have
   diverged.

5. git pull --rebase
   git log --oneline -n 3      add juice, add jam, add lamp
   git push

   "add juice" has a new code: it was replayed on top of "add
   jam". It existed only in this repository, so no one holds the
   old one. The push is a fast-forward and is accepted.

6. ! [rejected]  idea -> idea (non-fast-forward)
   The remote and the friend hold the old commits, and your
   copies do not descend from them. git merge main, typed on the
   branch, would have added one commit on top of the old ones,
   and the push would have been a fast-forward.
```

## quiz
```quiz
q: After `git rebase main` on a branch, the branch's commits have new codes. Why can git not keep the old ones?
a: A commit's name is a hash of its content, and the content includes its parent's name. Replayed on a new parent, each commit is a new object with a new name. The old commits stay in the store, unchanged.
```

```quiz
q: In git, a branch `idea` has two commits and `main` has one that `idea` lacks. What does the history look like after `git merge idea` on main, and what after `git rebase main` on idea followed by a fast-forward of main?
a: The merge adds a commit with two parents, so the history shows a fork and a join. The rebase copies idea's two commits onto main's newest commit, so the history is one straight line with no merge commit.
```

```quiz
q: During `git rebase main` on your branch, a conflict shows `<<<<<<< HEAD` above one version. Whose version is that, and why?
a: main's side, not yours. A rebase builds the new line starting at main's newest commit and brings your commits in one at a time, so `HEAD` is the new line so far and the other side is your commit.
```

```quiz
q: You rebased a git branch and regret it. Is the old state lost, and how do you get it back?
a: It is not lost. The old commits are still in the store, and `ORIG_HEAD` and the reflog lead to them. `git reset --hard ORIG_HEAD` points the branch at its old commit again.
```

```quiz
q: Why is it safe to run `git pull --rebase` when you have unpushed commits, but harmful to rebase a branch you pushed yesterday?
a: A rebase replaces commits with copies. Unpushed commits exist only in your repository, so nobody is left holding the old ones. Pushed commits are in the remote and in other people's clones, and your copies no longer descend from them.
```

```quiz
q: A git rebase stopped at a conflict and you would rather not settle it now. What do you type, and why does it lose nothing?
a: `git rebase --abort`. Git moves the branch name only at the very end of a rebase, so the branch still points at its old commits; the abort only drops the copies made so far.
```

## mistakes
- Rebasing a branch others already have. Their commits and your copies part ways, and your push is refused. Merge `main` into the branch.
- Typing `git rebase main` while standing on `main`. Git answers that the branch is up to date, because there is nothing to replay. Switch to your branch first.
- Reading the conflict markers as in a merge. In a rebase `HEAD` is the branch you replay onto, and the lower part is your own commit.
- Leaving a rebase half done. `git status` says a rebase is in progress, and new commits land on no branch. Finish with `git rebase --continue`, or go back with `git rebase --abort`.
- Trusting a clean rebase. The copies were never run. Test after it, as after a merge.

## recap
- A rebase replays a branch's commits on top of another commit and moves the branch name to the copies; the history becomes one line.
- The copies are new commits with new names; the old ones stay in the store, and `ORIG_HEAD` and the reflog lead back to them.
- Each replay is a small merge and can conflict; `HEAD` is then the new line and the other side is your commit.
- Rebase only commits nobody else has; for a shared branch, merge.
- `git pull --rebase` replays your unpushed commits after the remote's new ones.

## next
Next: your own Neovim config, read line by line, with the Lua you now know.
