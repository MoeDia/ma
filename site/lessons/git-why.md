---
id: git-why
title: Why history is kept
part: programming
order: 20
minutes: 18
needs: [bash-first-script]
---
## idea
A file holds only its latest state. Change a working script on Tuesday, break it, save it, and Monday's good version is gone: the new bytes replaced the old ones. The usual answer is copies made by hand, `script-old.sh` and `script-old-2.sh`. Copies do not say what changed, or why, or which of them worked, and they are only made when you remember.

Git is a program that keeps the history of a folder. When you ask, it records the state of the folder's files as one saved step. It keeps every step, so you can look back, compare two steps, and bring an old one back. The steps follow one another in a line, and the line has a name.

```term commit
one saved step of a project: its files as they were at that moment, a message, who made it and when.
```

```term repository
a folder whose history git keeps. The history lives in a hidden folder named `.git` inside it.
```

```term branch
a name for a line of commits in a repository. The first one here is called `main`.
```

`git init` makes a folder into a repository: it creates `.git`, and that is all it does. `git status` asks git what it sees there now. Inside a repository, the prompt on this PC shows the branch name in grey after the folder name.

Three facts about how git works explain most of what follows.

Git is not a service. Nothing runs in the background and nothing watches your files. Git runs when you type `git`, does one thing, and ends. So nothing is saved until you ask.

The whole history is in `.git`, on your own disk. Git needs no network and no account for any of this.

Git finds the repository by looking for `.git` in the folder you are in, then in the folder above, and so on upwards. Every folder under a repository's top folder therefore belongs to it. Outside, git has nothing to work on and says so.

## example
Open a terminal with `Super+Enter`. Make a practice folder, and in it a new repository called `notes`:

```bash
mkdir -p ~/code/git && cd ~/code/git
git init notes
cd notes
git status
```

```output
Initialized empty Git repository in /home/you/code/git/notes/.git/
On branch main

No commits yet

nothing to commit (create/copy files and use "git add" to track)
```

The prompt now reads `notes main $`. Add a file, and ask again:

```bash
echo "passport" > list.txt
git status
```

```output
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	list.txt

nothing added to commit but untracked files present (use "git add" to track)
```

Git sees `list.txt` and says it is untracked: the file is in the folder, and git has recorded nothing about it. Still no commits. Seeing a file is not saving it.

Now look at the hidden folder. A name that starts with a dot is hidden, and `ls -a` lists hidden names too:

```bash
ls -a
ls .git
```

```output
.git  list.txt
hooks  info  objects  refs  config  description  HEAD
```

Last, the case that surprises. Predict what each `git status` says:

```bash
mkdir deep && cd deep
git status --short
cd ~/code/git
git status --short
```

```output
?? ../list.txt
fatal: not a git repository (or any of the parent directories): .git
```

`--short` gives one line for each file; `??` is its mark for untracked. Inside `deep`, git found no `.git`, looked one folder up, and found it: `deep` is part of `notes`. In `~/code/git`, git looked there, in `~/code`, in your home and so on up to `/`, and found none. The folder `notes` being one step below does not count: git only looks upwards.

## deeper
A repository is two things in one folder: your files, and git's record of them.

```picture
 ~/code/git/notes/               the repository's top folder
 |
 |-- list.txt                    your files: you edit these
 |-- deep/
 |
 `-- .git/                       git's files: git edits these
     |-- HEAD                    which branch you are on
     |-- objects/                every saved file and commit
     |-- refs/                   the names of branches
     `-- config                  settings for this repository only
```

`hooks`, `info` and `description` are rarely touched. `HEAD` is a one-line text file; `cat .git/HEAD` prints `ref: refs/heads/main`. That line is where the prompt's `main` comes from. `objects` holds no saved files yet, since there are no commits, and it grows with every commit. A later lesson opens these files one by one. Until then, look, and change nothing in `.git` by hand.

Because the history is ordinary files in one folder, the rules from the lessons on files apply to it:

- Rename or move the top folder, and the history moves with it. Nothing in `.git` holds the folder's own name.
- Copy the top folder with `cp -r`, and you have a second, complete repository with the whole history.
- Delete `.git`, and your files stay as they are, but every saved step is gone. Nothing else on this PC holds them.
- Delete one of your own files after it was committed, and git can bring it back, because a copy is in `objects`.

The model has a limit. Git compares text line by line, which suits scripts, programs and notes. It can store a photo or a film too, but it cannot say what changed inside one, and it keeps every version whole. A repository is for the text you write, not for large files that programs produce.

## exercise
1. Predict first: in a new, empty repository, what does `ls` show, and what does `ls -a` show? In `~/code/git`, run `git init try` and look.
2. Make a folder `proj` in `~/code/git`, go into it, and run `git init` there with no name after it. Ask for the status and read the prompt.
3. Predict, then try: from inside `proj`, run `git -C ~/code/git/notes status --short`. `-C` and a folder make git act as if you had gone there first. Which repository answers, and what does it say?
4. Predict, then change one thing: go to your home with `cd` and run `git status`. What does git say, and why is that the answer you want?
5. Think it through: you delete the `.git` folder of a repository and keep the other files. What is lost and what stays? Which is worse to delete by mistake, `list.txt` or `.git`?

```hint
git init with a name makes that folder; without a name it uses the
folder you are in. For step 4, follow git's search: your home, then
/home, then /. For step 5, ask where the commits are kept.
```

```answer
1. cd ~/code/git
   git init try
   ls try          shows nothing
   ls -a try       shows .git

2. mkdir proj
   cd proj
   git init
   git status      On branch main, No commits yet, nothing to commit

   The prompt reads: proj main $

3. notes answers, though you stand in proj:

   ?? list.txt

   -C moved git to notes before it began its search for .git.
   (deep is not listed: it is empty, and git records files, not
   empty folders.)

4. fatal: not a git repository (or any of the parent directories): .git

   Your home has no .git, and neither has any folder above it. That
   is right: the three repositories are folders under ~/code/git,
   and git never looks downwards. If git answered here, your whole
   home would be one repository.

5. The files stay, exactly as they are now. Every commit is lost,
   for good. list.txt can be brought back from a commit once there
   is one; a deleted .git cannot be brought back from anywhere. So
   .git is the worse one to lose.
```

## quiz
```quiz
q: You edit a file inside a git repository and save it in the editor. Has git recorded the new version? Why, or why not?
a: No. Git is not a service and does not watch files. It runs only when you type a git command, and it records a step only when you ask for a commit.
```

```quiz
q: You stand in `~/code/git/notes/deep/more`, three folders below a repository's top. You type `git status`. How does git know which repository you mean?
a: It looks for a folder named `.git` where you stand, then in each folder above in turn, and uses the first one it finds. Every folder below a repository's top folder belongs to that repository.
```

```quiz
q: A repository's folder is renamed from `notes` to `diary` with `mv`. What happens to its history?
a: Nothing: it is all still there. The history is kept in the `.git` folder inside, which moved along with everything else, and nothing in it depends on the name of the folder above.
```

```quiz
q: Someone runs `git init` in their home folder by mistake. What changes, and what does it look like at the prompt?
a: A `.git` folder appears in the home, so git's upward search finds it from every folder below. The whole home is now one repository, and the prompt shows a branch name everywhere.
```

```quiz
q: In a git repository, what is lost when the `.git` folder is deleted, and what is kept?
a: The files you see are kept as they are. All the commits, the whole history, are lost, because `.git` was the only place that held them.
```

## mistakes
- Running `git init` in your home folder. Every folder under your home then counts as part of one huge repository. Run it only in a project's own folder. If it happened and you made no commits there, `rm -rf ~/.git` undoes it; read the path twice before you press Enter.
- Deleting `.git` to "start over". The files stay but the history is gone for good. To start a new idea, keep the history and make a new commit.
- Expecting git to save by itself. Nothing is kept until you commit, however often you save the file in the editor.
- Running git one folder above the repository and reading "not a git repository" as a broken repository. Git only looks upwards. `cd` into the project, or use `git -C` with its folder.
- Making a repository inside another repository's folder. The outer one then treats the inner folder as a foreign thing and does not record its files. Keep each project in its own folder, side by side.

## recap
- A commit is a saved step of a whole folder; git keeps every commit, so any old state can be seen again.
- All of the history is in the hidden `.git` folder: move or copy the project and it comes along; delete `.git` and it is gone.
- Git is a program you run, not a service: nothing is recorded until you ask.
- Git finds the repository by looking for `.git` from where you stand upwards, never downwards.

## next
Next, your first commit: you choose what goes in, then save it with a message.
