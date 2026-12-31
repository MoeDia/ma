---
id: agents-worktrees
title: Worktrees, one repository in several folders
part: agents
order: 80
minutes: 25
needs: [agents-headless]
---
## idea
Two agents in one folder go wrong: each edits against its own old copy of the files, and they overwrite each other. The cure is a folder for each. A second clone would give one, but a clone is a second repository. Its commits stay in it until they are pushed or fetched, and two clones can each hold a branch with the same name and different commits.

You know what a repository's folder is made of. The files you see were filled in from one commit. `.git` holds the store of objects, the branches, a `HEAD` that names the branch you are on, and the index. Only the last two belong to the folder you work in. The store and the branches could serve many folders, and git lets them.

```term worktree
one more working folder of the same repository. It has its own files, its own `HEAD` and its own index, and it shares the object store and the branches with the first folder.
```

```keys
git worktree add ../NAME -b BRANCH    a new folder beside this one, on a new branch
git worktree list                     every folder of the repository, and its branch
git worktree remove ../NAME           take the folder away; its branch stays
```

Three rules follow from the sharing.

- A commit made in any worktree is in the one store at once. The other folders see it in `git log --all` with no push and no fetch.
- A branch can be checked out in one worktree only. Each folder stands on a branch of its own.
- A new worktree is filled from a commit, so it holds the tracked files and nothing else. Untracked and ignored files, such as `CLAUDE.local.md`, are not in it.

For agents this is the missing piece: one worktree, one branch, one agent, one job. Their work cannot collide while they work. It meets later, at a merge, where git shows every clash and you decide.

Claude Code can make the worktree itself. `claude --worktree NAME`, or `-w NAME`, makes the folder `.claude/worktrees/NAME/` inside the project on a new branch `worktree-NAME`, and starts the session there. When you leave, it looks at what the worktree holds. If there are changes or commits, it asks whether to keep the folder or to remove it together with its branch.

The details are in [the documentation](https://code.claude.com/docs/en/worktrees), and `git worktree -h` lists git's own commands.

## example
Give the practice project a second folder, for work on a `--max` option.

```bash
cd ~/code/agents-demo
git worktree add ../agents-demo-max -b max
git worktree list
```

```output
Preparing worktree (new branch 'max')
HEAD is now at bc8e8b4 a skill, and a hook that guards commits
/home/you/code/agents-demo     bc8e8b4 [main]
/home/you/code/agents-demo-max bc8e8b4 [max]
```

Your codes differ. One repository, two folders, each on its own branch, both at the same commit. Now look at what git wrote. Predict: is `.git` in the new folder a folder?

```bash
cat ../agents-demo-max/.git
cat .git/HEAD .git/worktrees/agents-demo-max/HEAD
```

```output
gitdir: /home/you/code/agents-demo/.git/worktrees/agents-demo-max
ref: refs/heads/main
ref: refs/heads/max
```

It is a file of one line. It points back into the first folder's `.git`, where a small folder holds what is private to the new worktree: its `HEAD`, which names `max`, and its index. There is no second `objects` folder anywhere.

Work in the new folder, then look from the old one. Predict what `cat hello.txt` prints there, and whether the log shows the new commit.

```bash
cd ../agents-demo-max
echo two >> hello.txt
git commit -q -a -m "hello.txt says two"
cd ../agents-demo
cat hello.txt
git --no-pager log --oneline --all | head -n 2
```

```output
one
97075da hello.txt says two
bc8e8b4 a skill, and a hook that guards commits
```

The file in the first folder is untouched: its `HEAD` still names `main`, and `main` has not moved. The commit is visible all the same, because both folders read one store.

Two cases that surprise.

```bash
git switch max
wc -l CLAUDE.local.md ../agents-demo-max/CLAUDE.local.md
```

```output
fatal: 'max' is already used by worktree at '/home/you/code/agents-demo-max'
 1 CLAUDE.local.md
wc: ../agents-demo-max/CLAUDE.local.md: No such file or directory
 1 total
```

git refuses to put `max` into a second folder. And your private notes are not in the new worktree: the file is ignored, so it is in no commit, and a worktree is filled from a commit.

Clean up. The change to `hello.txt` was only for looking, so the branch goes too. `-D` deletes a branch whose commits were never merged.

```bash
git worktree remove ../agents-demo-max
git branch -D max
git worktree list
```

```output
Deleted branch max (was 97075da).
/home/you/code/agents-demo bc8e8b4 [main]
```

## deeper
What is stored once, and what is stored for each folder:

```picture
 ~/code/agents-demo/                  ~/code/agents-demo-max/
   hello.txt  score.py  ...             hello.txt  score.py  ...
   .git/        a folder                .git       a file, one line:
     objects/   every commit,             gitdir: .../.git/worktrees/
                tree and blob                     agents-demo-max
     refs/      every branch                          |
     HEAD       ref: main                             |
     index      staged here                           |
     worktrees/                                       |
       agents-demo-max/   <---------------------------+
         HEAD   ref: max
         index  staged there
```

The three rules can be read from this picture. A commit is an object, and there is one `objects` folder, so every worktree has it the moment it is written. A branch is one small file in `refs`. If two folders stood on the same branch, a commit in one would move that file, and the other folder's files and index would no longer match the branch its `HEAD` names. git prevents the state by refusing the checkout. And a new folder is filled from a tree, which lists tracked files only.

A worktree also costs little, for the reason a branch costs little. No object is copied. Only the files of one commit are written out.

Know what a worktree does not separate. It is not a fence: an agent in it runs as you and can read and write any folder you can. It separates files, and nothing else. Two agents that both start a server on port 8000, or both write to one database, still collide. And they draw on the same usage.

The missing untracked files have a price. A file of secrets, a folder of downloaded packages and the build output are all absent, so the first build in a new worktree starts from nothing. What is committed is there: `CLAUDE.md`, and `.claude/` with the deny rules and the hook, so those hold in every worktree.

Two details about `claude --worktree`. The folder it makes lies inside the project, so add `.claude/worktrees/` to `.gitignore`, or `git status` lists it as untracked. And where a repository has a remote, the new branch starts from the remote's main branch and not from the commit you stand on, unless a setting says otherwise. Commits you have not pushed are then missing in the worktree. `git log --oneline -1` in the new folder shows where it began.

Removing a worktree is the one step that can lose work. `git worktree remove` refuses while the folder holds uncommitted changes. Commits are safe as long as their branch exists.

## exercise
Work in `~/code/agents-demo`.

1. Make a worktree for notes: `git worktree add -q ../agents-demo-notes -b notes`. Predict what `git worktree list` prints, then run it.
2. In the new folder, write a file and commit it: `cd ../agents-demo-notes`, `echo "ideas for score.py" > notes.txt`, `git add notes.txt`, `git commit -q -m "a notes file"`, `cd ../agents-demo`. Predict: is `notes.txt` in this folder now? Does `git log --oneline --all` show the commit here? Check both.
3. Change one thing: leave an uncommitted file in the worktree with `echo draft > ../agents-demo-notes/draft.txt`. Predict what `git worktree remove ../agents-demo-notes` does. Then delete the draft, remove the worktree, and delete the branch with `git branch -D notes`.
4. Prepare the project for Claude's own worktrees: `echo ".claude/worktrees/" >> .gitignore`, then `git commit -q -a -m "ignore agent worktrees"`.
5. Start `claude -w try-one --permission-mode manual`. Ask `add a line saying two to hello.txt`, allow the edit, and type `/exit`. If you are asked, keep the worktree. Predict what `git worktree list`, `git branch` and `cat hello.txt` show, then run them. Read the change with `git -C .claude/worktrees/try-one diff`, and clean up: `git worktree remove --force .claude/worktrees/try-one` and `git branch -D worktree-try-one`.

```hint
For each question, ask where the thing is stored: in the shared
object store, in a branch, or only as a file in one folder. A
commit is in the store. A file you have not committed is only in
its folder.
```

```answer
1. /home/you/code/agents-demo       bc8e8b4 [main]
   /home/you/code/agents-demo-notes bc8e8b4 [notes]
   Two folders, two branches, the same commit. Your code differs.

2. notes.txt is not in ~/code/agents-demo: this folder stands on
   main, and main has not moved. The log shows the commit:
   ac1e3ae a notes file
   It is in the shared store, on the branch notes.

3. fatal: '../agents-demo-notes' contains modified or untracked
   files, use --force to delete it
   git will not throw away a file that is in no commit. After
   rm ../agents-demo-notes/draft.txt the remove works without a
   word, and git branch -D notes prints
   Deleted branch notes (was ac1e3ae).
   The commit with notes.txt is now on no branch. That was the
   wish here; for work you want, merge before you delete.

4. git status --short prints nothing afterwards.

5. git worktree list shows a second line for
   /home/you/code/agents-demo/.claude/worktrees/try-one on the
   branch [worktree-try-one]. git branch lists worktree-try-one.
   cat hello.txt prints only "one": the edit was made in the
   worktree's own hello.txt. The diff there shows the added line
   "+two", or nothing if the agent committed it, in which case
   git log -p -1 shows it. --force is needed for the remove while
   the change is uncommitted, and it throws the change away. If
   git answers that the worktree is locked, run
   git worktree unlock .claude/worktrees/try-one first.
```

## quiz
```quiz
q: A git repository has two worktrees. You commit in the second one. Without any push or fetch, `git log --all` in the first one shows the new commit. Why?
a: Both worktrees are folders of one repository and share one object store and one set of branches. The commit was written into that store and its branch file was moved, so every worktree can see it at once. Only the files, the `HEAD` and the index are separate for each folder.
```

```quiz
q: In a git repository with two worktrees, `git switch max` fails with "already used by worktree". Which problem does git prevent by refusing?
a: Two folders standing on the same branch. A commit in one would move the branch, and the other folder's files and index would no longer match the branch its `HEAD` names, so its next commit would silently undo work. One branch in one worktree keeps every folder in step with its own branch.
```

```quiz
q: You start an agent in a new git worktree and it reports that the project does not build, although it builds in your main folder. Nothing in the code differs. What is the likely cause?
a: A new worktree is filled from a commit and holds tracked files only. Ignored and untracked things are missing: a file of secrets, downloaded packages, earlier build output. The agent is building from nothing. Set the folder up first, or tell the agent how.
```

```quiz
q: Two coding agents work in two worktrees of one repository, and both change the same function. When do the two changes meet, and who settles it?
a: Not while they work: each has its own files and its own branch. They meet when the second branch is merged, where git reports a conflict in the lines both changed. You settle it then, with both versions in front of you, which is better than one agent silently overwriting the other.
```

```quiz
q: Someone says: "My agent runs in its own git worktree, so it cannot harm my other projects." What is wrong with that?
a: A worktree separates files of one repository, and nothing else. The agent's commands still run as you, with all your rights, and can reach any folder you can. Limits on what an agent may do come from permission rules, the mode and the kernel's permissions, not from the folder it starts in.
```

## mistakes
- Putting two agents into one folder because a worktree seemed like effort. They overwrite each other's work. One `git worktree add` is all it takes.
- Expecting an ignored file in the new worktree. It was never committed, so it is not there. Copy what the job needs, or say how to make it.
- Removing a worktree with `--force` before reading it. Uncommitted changes are gone for good. Look at `git status` and `git diff` in it first.
- Deleting the branch of work you wanted. The commits then hang on no name. Merge first, then delete with `-d`, which refuses unmerged work.
- Taking a worktree for a fence. It keeps files apart, and gives an agent no fewer rights. The rules and the mode do that.

## recap
- A worktree is one more working folder of the same repository: its own files, `HEAD` and index, with the object store and the branches shared.
- Commits made in one worktree are visible in all of them at once, and each branch is checked out in one folder only.
- A new worktree holds tracked files only. Ignored and untracked files stay behind.
- One worktree, one branch, one agent, one job: the work meets at the merge, where you can see it.
- `claude -w NAME` makes `.claude/worktrees/NAME/` on the branch `worktree-NAME`. A worktree separates files and limits nothing else.

## next
Next: undoing an agent's work, with Claude Code's own checkpoints and with git, and what neither can take back.
