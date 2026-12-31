---
id: git-commit
title: A commit, one idea
part: programming
order: 30
minutes: 22
needs: [git-why]
---
## idea
A repository records nothing until you ask. The next question is what goes into the step you ask for. At the moment you want to save, a folder often holds more than one thing: a finished fix, a half-written idea, a file of scratch notes. If a commit took the whole folder as it stands, every commit would be a mixture, and no message could say what it is.

So git keeps a place between your files and the history, where the next commit is put together. That makes three places, and four words for them.

```term working tree
the files of a repository as they are in the folder now: what you see and edit.
```

```term index
git's record of what the next commit will hold, also called the staging area. `git add` copies a file's content into it.
```

```term commit message
one short sentence that says what a commit does, written as an order: "add the first book".
```

```term HEAD
git's name for the commit you stand on: the newest commit of the branch you are on.
```

A commit takes two commands. `git add books.txt` copies the content of `books.txt`, as it is at that moment, into the index. `git commit -m "..."` makes a commit from the index, not from the folder. Changes you did not add stay in the working tree, untouched and unsaved.

`git status --short` shows each file with two marks. The left mark compares the index with the last commit: what the next commit will change. The right mark compares the working tree with the index: what you changed and have not added. `A` is a new file, `M` a modified one, a space means no difference, and `??` is a file git does not track yet.

Choosing first is what lets a commit hold one idea, so that its message can say it in one sentence. Two changes, two commits.

Git writes who made each commit. Tell it once with `git config --global user.name` and `git config --global user.email`. They are written into `~/.gitconfig` and count for every repository on this PC. Any name and address work for practice.

`git log --oneline` lists the commits, newest first: a short code and the message for each.

## example
Tell git who you are, with your own name in place of `you`:

```bash
git config --global user.name "you"
git config --global user.email "you@example.com"
```

Then give a list of books its first saved step:

```bash
cd ~/code/git
git init -q shelf
cd shelf
echo "The Long Road" > books.txt
git status --short
git add books.txt
git status --short
git commit -m "add the first book"
git status --short
```

```output
?? books.txt
A  books.txt
[main (root-commit) 3965b36] add the first book
 1 file changed, 1 insertion(+)
 create mode 100644 books.txt
```

`-q` made `git init` quiet. The first status showed an untracked file. After `git add` the left mark is `A`: the index holds a new file. `git commit` answered with the branch, the commit's short code and the message. Your code differs from `3965b36`; the reason is below. The last status printed nothing: the working tree, the index and the newest commit are the same.

Now the case that surprises. Add a second book, `git add` it, then add a third and forget to `git add` again. `>>` puts a line at the end of a file. Predict the marks before each status:

```bash
echo "A Winter Garden" >> books.txt
git add books.txt
echo "Nine Rivers" >> books.txt
git status --short
git commit -q -m "add a second book"
git status --short
git log --oneline
```

```output
MM books.txt
 M books.txt
045d807 (HEAD -> main) add a second book
3965b36 add the first book
```

`MM` says: the index differs from the last commit (two lines against one), and the working tree differs from the index (three lines against two). `git add` took a copy of the file as it was then. The third book was written later, so it is not in the commit, and the right `M` is still there afterwards. The commit's message is true by luck. `(HEAD -> main)` marks the commit you stand on, and says that `main` names it.

## deeper
The three places, after the last command of the example:

```picture
 working tree           index                  commits
 (the folder)           (the next commit)      (the history)

 books.txt    git add   books.txt  git commit  3965b36 <--- 045d807
 3 lines     -------->  2 lines   --------->   1 line       2 lines
                                                              ^
                                                         main, HEAD
```

A commit is not a list of changes. It holds four things: the full content of every file in the index, the name of the commit before it (its parent), who made it and when, and the message. In the picture an arrow points from a commit to its parent. `git log` with no option shows each commit's full name, author, date and message.

That name is forty characters, the digits 0 to 9 and the letters a to f. Nobody chooses it. Git computes it from the four things the commit holds, as a hash: the fingerprint from the lesson on hashes and keys, where the same bytes always give the same result and any change gives a different one. The short code is its first seven characters.

Three facts follow from that rule.

- Your codes differ from the ones printed here, because your name and the time of your commit differ, and both are part of what is hashed.
- A commit cannot be edited. Change one letter of a file or the message and the name changes too: it is a different commit.
- Each commit holds its parent's name. So the newest commit's name depends on the whole chain before it, back to the first, which is marked `(root-commit)` because it has no parent.

A file is tracked once it has been added. From then on git compares it at every status. A file never added stays `??` and is in no commit, however long it sits in the folder.

`git commit` without `-m` opens Neovim for the message. Press `i`, type the sentence, press Esc, then type `:wq` and Enter. Leaving with `:q!` gives an empty message, and git then makes no commit.

## exercise
1. In `~/code/git/try`, run `echo one > a.txt`. Predict the marks of `git status --short` now, and again after `git add a.txt`. Check both.
2. Predict, then change one thing: run `echo two > a.txt`, and look at the status. Commit with the message `add a`, and look again. Which word does the commit hold, and how do the marks tell you?
3. In `~/code/git/proj`, write a script `greet.sh` with two lines, the shebang and `echo "hi"`. Give it the x bit and run it. Commit it with the message `add greet`. Read what `git commit` prints, then run `git log --oneline`.
4. Choose: you fixed a typo in `greet.sh` and wrote a new file `plan.txt` about something else. One commit or two? Write the `git add` and `git commit` lines you would type, in order.

```hint
The left mark is the index against the last commit; the right mark
is the folder against the index. For step 2, ask what git add copied,
and when. For step 4, ask whether one sentence can say both changes.
```

```answer
1. ?? a.txt     before git add: not tracked
   A  a.txt     after: a new file in the index

2. AM a.txt     the index has a new file (one); the folder differs
                from the index (two)

   git commit -m "add a"
   [main (root-commit) 56714d5] add a
    1 file changed, 1 insertion(+)
    create mode 100644 a.txt

    M a.txt     after the commit

   The commit holds one. git add copied the file while it said one.
   The right M is still there after the commit: the folder (two) is
   not what was saved. Leave it so; the lesson on diffs uses it.

3. cd ~/code/git/proj
   nvim greet.sh          (i, the two lines, Esc, :wq)
   chmod +x greet.sh
   ./greet.sh             hi
   git add greet.sh
   git commit -m "add greet"

   [main (root-commit) 13926c6] add greet
    1 file changed, 2 insertions(+)
    create mode 100755 greet.sh

   git log --oneline
   13926c6 (HEAD -> main) add greet

   Your code differs. Mode 100755 means git recorded the x bit;
   books.txt in the example had 100644, a file with no x.

4. Two commits, one idea each:

   git add greet.sh
   git commit -m "fix a typo in the greeting"
   git add plan.txt
   git commit -m "add a plan"
```

## quiz
```quiz
q: In git you run `git add list.txt`, then change `list.txt` again, then run `git commit`. Which version of the file is in the commit, and why?
a: The version from the moment of `git add`. `git add` copies the file's content into the index, and `git commit` saves the index, not the folder. The later change stays in the working tree until you add it too.
```

```quiz
q: `git status --short` prints `MM notes.txt`. What does each of the two letters compare?
a: The left `M` says the index differs from the last commit: there is something added, ready for the next commit. The right `M` says the working tree differs from the index: there are newer changes not yet added.
```

```quiz
q: Two people commit exactly the same file with exactly the same message. Why do their two git commits still have different names?
a: A commit's name is a hash of everything it holds: the files, the parent, the message, and also the author and the time. Their names and times differ, so the hashes differ.
```

```quiz
q: Why does git have an index at all, when it could save the whole folder at every commit?
a: So that you can choose. A folder often holds several unrelated changes at once; by adding only some of them you make a commit that holds one idea, which one sentence can describe.
```

```quiz
q: You run `git commit -m "fix"` and git answers "no changes added to commit". The file is changed in the folder. What is missing, and where does the change sit?
a: `git add` is missing. The change is only in the working tree; the index still equals the last commit, so there is nothing to save. Add the file, then commit.
```

```quiz
q: Can a git commit be changed after it is made, keeping its name? Give the reason.
a: No. The name is a hash of the commit's content, so any change gives a different name, which is a different commit. Later commits hold the old name as their parent, so they would no longer fit either.
```

## mistakes
- `git commit` before `git add`. Git says "no changes added to commit", or "nothing added to commit" when the file is new, and saves nothing: the index holds nothing new. Add first.
- Changing a file after `git add` and committing at once. The commit holds the older copy. Run `git status --short` before every commit: a mark on the right means the folder holds something the commit will not.
- `git add .` out of habit. The dot means this folder and everything in it, so scratch files and half-done work go into the commit too. Add files by name, or read the status after adding.
- One commit for two changes. Its message cannot say both in one sentence, and later you cannot take back one without the other. Add and commit them one at a time.
- A message like "stuff" or "changes". In a month it says nothing. Write what the commit does: "add the first book".

## recap
- There are three places: the working tree you edit, the index that holds the next commit, and the commits.
- `git add` copies a file as it is now into the index; `git commit` saves the index. A change made after `git add` is not in the commit.
- The two marks of `git status --short` are index against last commit, then folder against index.
- A commit holds the whole content, its parent's name, the author, the time and a message; its name is a hash of all of them, so it can never be changed quietly.
- One idea for each commit, with a message that says it.

## next
Next: a small project with a bug in it on purpose, where git records the broken program first and the fix second.
