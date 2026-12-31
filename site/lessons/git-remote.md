---
id: git-remote
title: Sharing a repository, with a key
part: programming
order: 70
minutes: 28
needs: [git-branches]
---
## idea
Everything git knows about a project is in one `.git` folder on one disk. If that disk dies, the history dies with it. And nobody else can work on the project, nor can you from a second machine. The problem is to have the same history in two places and to move new commits between them.

Git's answer is that a repository can know other repositories.

```term remote
another repository that yours knows by a short name and an address. The usual name of the first one is `origin`.
```

```term clone
a new repository made as a copy of another, with its whole history. `git clone` makes it and records where it came from as `origin`.
```

```term push
sending commits the remote lacks, then moving the remote's branch to your newest commit.
```

```term fetch
getting commits you lack from the remote, and noting where its branches are now.
```

Copying is simple because of how commits are named. A commit's name is a hash of its content, so the same commit has the same name in every repository. Two repositories only need to compare names to know what the other lacks.

`git remote add origin ADDRESS` gives a remote its name. `git push -u origin main` sends `main` there. `-u` also records that your `main` belongs with origin's `main`, so that afterwards plain `git push` and `git pull` know where to go.

`git fetch` never touches your branch or your files. It only updates `origin/main`, your repository's note of where the remote's `main` was when you last asked. `git pull` is a fetch followed by a merge of `origin/main` into your branch.

A remote that people push to is made with `git init --bare`: it holds the history and has no working tree, because nobody edits files there.

In this lesson the remote is a folder on this PC, so everything works offline. A remote on a server differs in two ways only: its address, such as `git@host:you/proj.git`, and the need to prove who you are. Over ssh that proof is a key pair, as in the lesson on hashes and keys. The server holds your public key. Your private key stays on this PC and answers the server's test without ever being sent.

## example
Make a bare repository next to `proj`, and push to it:

```bash
cd ~/code/git
git init -q --bare remote.git
cd proj
git remote add origin ../remote.git
git push -u origin main
```

After a few lines of counting, the output ends with:

```output
To ../remote.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

Now play a second person, or yourself on another machine. Clone the remote, commit in the clone, and push from there:

```bash
cd ~/code/git
git clone -q remote.git copy
cd copy
echo 'echo "good night"' >> greet.sh
git commit -q -am "say good night"
git push -q
```

The clone knew where to push: `git clone` set up `origin` and the pairing of `main` by itself. Now the case that surprises. Go back to `proj` and ask whether it is up to date. Predict the answer:

```bash
cd ~/code/git/proj
git status
git fetch -q
git status
```

```output
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
On branch main
Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
  (use "git pull" to update your local branch)

nothing to commit, working tree clean
```

The first answer was wrong, and git was not lying. `git status` never contacts the remote. It compares `main` with `origin/main`, the note from the last contact, and that note was a commit old. `git fetch` renewed the note, and the same question got a true answer. `git pull` now moves `main` forward:

```bash
git pull -q
tail -n 1 greet.sh
```

```output
echo "good night"
```

`tail -n 1` prints a file's last line. Last, look at a key pair, made in a throw-away folder. `-N ""` means no passphrase, which is fine only for this look:

```bash
cd "$(mktemp -d)"
ssh-keygen -q -t ed25519 -N "" -C test -f key
ls -l
cat key.pub
```

Two files appear. `key` has the bits `rw-------` and is the private half. `key.pub` has `rw-r--r--` and holds one line that starts with `ssh-ed25519 AAAA` and ends with `test`. The long middle part differs every time.

## deeper
Three repositories, at the moment `copy` had pushed and `proj` had not yet fetched:

```picture
 proj (yours)             remote.git (bare)        copy (a clone)

 main         d09ff53     main  30374df  <--push-- main         30374df
 origin/main  d09ff53                              origin/main  30374df
      ^
      what proj remembers of the remote's main:
      one commit out of date until git fetch asks again
```

`origin/main` is a small file like every branch, `.git/refs/remotes/origin/main`. You cannot commit on it. Only a fetch or a push moves it. The name and address of the remote, and the pairing that `-u` made, are plain lines in `.git/config`: a settings file, like the ones in the lesson on settings.

A push does two things: it sends commits, and it asks the remote to move its branch. The remote agrees only if that is a fast-forward, the move from the lesson on branches where a name slides forward along one line. A push never merges. So when the remote has a commit you lack, the push is refused with `! [rejected] main -> main (fetch first)`. Nothing is broken. Bring the remote's commits in first, with `git fetch` and then `git merge origin/main`, and push again. Your merge commit has the remote's commit as a parent, so the move is a fast-forward once more.

On this PC plain `git pull` does both steps only when it can fast-forward. If you and the remote each have new commits, it stops and asks how to join them. `git pull --no-rebase` joins them with a merge.

This also shows why the lesson on undoing said not to amend or reset commits you have shared. The remote still holds the old commits. Your branch no longer leads to them, so your push is not a fast-forward and is refused.

Two things are not sent unless you ask. Tags: `git push origin v1.0` sends one. And the stash, the reflog and uncommitted work never leave your disk.

About keys: on a real server the public key is given once, through the server's own page. A passphrase guards the private key file itself. Whoever holds your private key is you, as far as every server is concerned. It never goes into a repository, a message or a note.

## exercise
1. Predict first: you make two commits and never push. Your disk dies. How many of those commits does the remote have?
2. In `~/code/git`, make a second bare repository `try-remote.git`. In `try`, add it as `origin`, check with `git remote -v`, push `main` with `-u`, and read `git status`. Did anything ask for a password?
3. Clone `try-remote.git` as `try2`. In `try2`, make a file with `echo "b" > b.txt`, commit it with the message `add b`, and push.
4. Predict, then try: back in `try`, write `five` into `a.txt`, commit, and run `git push`. What does git say, and why?
5. Change one thing and predict again: run `git fetch`, then `git merge --no-edit origin/main`, and push once more. Why does it work now? Look at `git log --oneline --graph -n 4`.
6. Choose and say why. A website asks you to paste a key, and you have two files: `id_ed25519` and `id_ed25519.pub`. Which one goes in? A friend keeps the other file in their project's repository, "so it is backed up". What can anyone who clones that repository do?

```hint
A push only slides the remote's branch forward. In step 4 the remote
has a commit that try lacks. In step 6, the file ending in .pub is
the half made for handing out.
```

```answer
1. None. A commit exists only in your .git until you push.

2. cd ~/code/git
   git init -q --bare try-remote.git
   cd try
   git remote add origin ../try-remote.git
   git remote -v            origin twice: for fetch and for push
   git push -u origin main  ends: branch 'main' set up to track
                            'origin/main'.
   git status               Your branch is up to date with
                            'origin/main'.

   Nothing asked for a password: the remote is a folder you own.

3. cd ~/code/git
   git clone -q try-remote.git try2
   cd try2
   echo "b" > b.txt
   git add b.txt
   git commit -q -m "add b"
   git push -q

4. cd ../try
   echo "five" > a.txt
   git commit -q -am "make it five"
   git push

    ! [rejected]        main -> main (fetch first)

   The remote's main is at "add b", a commit try does not have.
   Moving it to "make it five" would not be a fast-forward: it
   would drop "add b". A push never merges, so it is refused.

5. git fetch
   git merge --no-edit origin/main
   git push
   git log --oneline --graph -n 4

   *   88573f3 (HEAD -> main, origin/main) Merge remote-tracking ...
   |\  
   | * 3e97bc6 add b
   * | b42179c make it five
   |/  
   * bace787 Revert "make it four"

   The merge commit has "add b" as one parent, so the remote's
   main can slide forward to it. The two changes were in different
   files, so the merge needed no help.

6. id_ed25519.pub goes in. Anyone who clones the friend's
   repository holds the private key, so every server takes them
   for the friend: they can read, push and delete whatever that
   key opens. The pair must be replaced at once: make a new one
   and remove the old public key from every server.
```

## quiz
```quiz
q: `git status` says "Your branch is up to date with 'origin/main'". Does that prove the remote has no commits you lack? Explain.
a: No. `git status` does not contact the remote. It compares your branch with `origin/main`, your repository's note of where the remote's branch was at the last fetch or push. Run `git fetch` first; then the answer is current.
```

```quiz
q: `git push` is refused with "rejected ... (fetch first)". What is the cause, and what do you do?
a: The remote's branch has a commit you do not have, so moving it to your commit would not be a fast-forward, and a push never merges. Fetch, merge `origin/main` into your branch, then push again.
```

```quiz
q: What is the difference between `git fetch` and `git pull`?
a: `git fetch` only gets the remote's new commits and updates `origin/main`; your branch and your files do not change. `git pull` does a fetch and then merges `origin/main` into the branch you are on.
```

```quiz
q: Two git repositories on different machines hold the same project. How can they find out quickly which commits the other one lacks?
a: By comparing names. A commit's name is a hash of its content, so the same commit has the same name everywhere. A name the other side does not know is a commit it lacks.
```

```quiz
q: An ssh key pair is two files, for example `id_ed25519` and `id_ed25519.pub`. Which one do you give to a server, and what happens if the other one leaks?
a: The `.pub` file, the public key, goes to the server. The other is the private key: whoever holds it can prove to be you on every server that has your public key. If it leaks, make a new pair and remove the old public key everywhere.
```

```quiz
q: You tagged a commit `v1.0` in git and ran `git push`. A colleague clones the remote and finds no tag. Why?
a: A plain push sends the branch and its commits, not tags. Tags are sent when named: `git push origin v1.0`.
```

## mistakes
- Thinking a commit is safe on the remote before `git push`. A commit is on your disk only, until you push it.
- Trusting "up to date" without a fetch. It reports the state at the last contact. Fetch, then read the status.
- Answering a refused push with `git push --force`. That makes the remote drop the commits you lack, which are someone's work. Fetch and merge instead.
- Pasting the file without `.pub` into a website. That is the private key. Treat the pair as burnt: make a new one and give out its `.pub` file.
- Typing an account password for a push over ssh. The key pair is the proof. If the server refuses, check that your public key is the one it holds.

## recap
- A remote is another repository with a name and an address; commits are copied between the two and keep their names.
- `git push` sends commits and slides the remote's branch forward; it never merges, so it is refused when the remote has commits you lack.
- `git fetch` updates `origin/main`, your note of the remote's branch; `git pull` fetches and then merges.
- `git status` compares with that note, not with the live remote.
- Over ssh the server holds your public key; the private key never leaves this PC.

## next
Next: inside `.git`, where three kinds of object and a few files of names explain every git lesson so far.
