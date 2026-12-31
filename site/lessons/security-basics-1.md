---
id: security-basics-1
title: Secrets stay out of the code
part: programming
order: 510
minutes: 22
needs: [deployment-basics]
---
## idea
Sooner or later a program needs a value that others must not know: the key of a web service, the password of a database.

```term secret
a key, a token or a password: a piece of text that proves who you are. Whoever holds it can act as you.
```

The first place that comes to mind is a line in the program, `KEY = "abc123"`. The problem is that code travels. It is committed, pushed, copied to another PC and shown to anyone who helps with it, and a secret in the code goes everywhere the code goes. It also stays. A commit stores whole files, and git keeps every commit, so removing the line later does not remove the key from the history.

The rule that solves it: the code holds only a name, and the value is handed to the program when it starts. You know the channel already. Every process carries an environment, a list of `NAME=value` texts copied from its parent at birth. `APP_KEY=abc123 python3 key.py` puts one more entry into the copy of that one child.

Python offers its copy of the list after `import os`.

```term os.environ
the environment Python was started with, as a value that works like a dictionary of strings. `os.environ["HOME"]` gives a value, and a missing name raises a `KeyError`. `os.environ.get("NAME")` gives `None` for a missing name.
```

A program that cannot work without its key should stop at once and say so. `sys.exit("no key")` does that: it prints the text on stderr and ends the program with exit code 1.

Arriving safely is half the job. A secret also leaks after it has arrived, in three common ways:

- Printing it. Output ends up in files, screenshots and bug reports. Print what proves it arrived, such as its length.
- Typing it. bash saves each line you run in `~/.bash_history`, unless the line starts with a space.
- Passing it as a word after the command. The words of every running command can be read by every user of the PC.

## example
Make a folder, and save this as `key.py` in it:

```python
import os
import sys

key = os.environ.get("APP_KEY")
if key is None:
    sys.exit("no key: set APP_KEY")
print("key of", len(key), "characters")
```

Run it without a key, then with a made-up one, then ask your shell for the value:

```bash
mkdir -p ~/code/security && cd ~/code/security
python3 key.py
echo $?
APP_KEY=abc123 python3 key.py
echo "[$APP_KEY]"
```

```output
no key: set APP_KEY
1
key of 6 characters
[]
```

The first run found no `APP_KEY`, so `.get` gave `None` and `sys.exit` ended the program with code 1. The second run received the entry in its copy of the environment. Your shell never had it: the brackets are empty. The file `key.py` holds no secret and can be shown to anyone.

Now the case that surprises. Make a small repository in which the key was written into the code, noticed, and removed in the next commit:

```bash
git init -q leak && cd leak
printf 'KEY = "abc123"\nprint(len(KEY))\n' > app.py
git add app.py
git commit -q -m "add the app"
printf 'import os\n\nprint(len(os.environ["APP_KEY"]))\n' > app.py
git add app.py
git commit -q -m "read the key from the environment"
grep abc123 app.py
git log -p | grep abc123
```

```output
-KEY = "abc123"
+KEY = "abc123"
```

The first `grep` printed nothing: the file as it is now holds no key. The second searched the history. `git log -p` prints every commit with its diff, and the key is there twice, once where it was added and once where it was taken out. The first commit still stores the old `app.py` whole. Anyone who has the repository has the key. That is why a secret that was pushed counts as stolen: you make a new key at the service and retire the old one. A new commit cannot do that for you.

Go back with `cd ..` when you have read it.

## deeper
Where a value stands decides who can read it:

```picture
 where the key stands            who can read it      for how long

 a line in the code              everyone who gets    for ever: every
                                 the code             commit keeps it

 a word after the command        every user of        while it runs
 python3 app.py abc123           this PC

 the environment                 you and root         while it runs
 APP_KEY=abc123 python3 app.py

 a file with the bits            you and root         until you
 rw-------                                            remove it
```

The middle two rows are not opinion. They are permission bits you can read. The kernel shows each process as a folder under `/proc`, and two files in it hold the words of the command and the environment. bash keeps the PID of the last background command in `$!`:

```bash
APP_KEY=abc123 sleep 60 &
ls -l /proc/$!/cmdline /proc/$!/environ
kill $!
```

```output
-r--r--r-- 1 you you 0 Dec 31 11:20 /proc/3725/cmdline
-r-------- 1 you you 0 Dec 31 11:20 /proc/3725/environ
```

Your PID and time differ. `cmdline` has `r` for the owner, the group and all others, which is how `ps` can show any user the commands of all. `environ` has `r` for the owner alone. So the environment is the better of the two channels. A program that takes its key as an argument shows it to every account on the PC, the services' accounts too.

The simple story ends here: the environment is not a safe. Root reads everything. Every child of the process gets a copy, so a program you start from a shell that exported the key holds the key too. And both forms above put the value on a line you typed, which bash writes to `~/.bash_history`. That file is `rw-------`, so only you can read it, but the key now lies on the disk in plain text. The next lesson moves the key into a file made for it, so that no typed line holds it.

## exercise
Use only made-up values such as `abc123`.

1. Predict first: what does this line print when `APP_KEY` is not set? Try it, and say why `key.py` uses `.get`.

```bash
python3 -c 'import os; print(os.environ["APP_KEY"])'
```

2. Find the leak. Run `APP_KEY=abc123 python3 key.py` once more, then `grep abc123 ~/.bash_history`. Now run the program with another value, `xyz789`, and a space in front of the line. Predict what `grep xyz789 ~/.bash_history` shows.
3. Read the environment of a running program. Start `APP_KEY=abc123 sleep 60 &`. The entries in `environ` end with the byte 0, and `tr '\0' '\n'` turns each of those into a new line. Run `tr '\0' '\n' < /proc/$!/environ | grep APP_KEY`, then `kill $!`.
4. Change one thing. Type `export APP_KEY=abc123`, then run `python3 key.py`, then `bash -c 'python3 key.py'`, which starts a child bash that runs the quoted line and ends. Predict both. Which programs started from this terminal hold the key now? Remove it again with `unset APP_KEY` and check with `python3 key.py`.

```hint
Square brackets on a dictionary raise an error for a missing key.
For step 2, remember the two rules of the history: which lines are
never saved? For step 4, an exported variable is in the environment
of the shell itself, and every child gets a copy of that.
```

```answer
1. A traceback that ends with

   KeyError: 'APP_KEY'

   The square brackets raise for a missing name. That stops the
   program too, but with a traceback in place of a sentence. .get
   gives None, and the program can say what is missing.

2. grep abc123 ~/.bash_history shows every line you typed that
   holds abc123, and among them

   APP_KEY=abc123 python3 key.py

   The program printed no secret. The line you typed leaked it.
   (Run the grep a second time and it finds itself as well: it was
   a typed line with abc123 in it.)
   grep xyz789 ~/.bash_history shows nothing at first: a line that
   starts with a space is not saved. The grep line itself is saved,
   so search with care.

3. APP_KEY=abc123
   You may read it because the process is yours. Another user gets
   "Permission denied" for this file, and can still read cmdline.

4. python3 key.py           key of 6 characters
   bash -c 'python3 key.py' key of 6 characters
   export put the entry into the shell's own environment. Every
   program started from this terminal from now on gets a copy, and
   so does everything those programs start. After unset APP_KEY:

   no key: set APP_KEY
```

## quiz
```quiz
q: A key was written into a program, committed and pushed. The next commit removes the line. Why is the key still not secret, and what has to be done?
a: A commit stores whole files and git keeps every commit, so the older commit still holds the key, and everyone with the repository can read it there. The key counts as stolen: make a new one at the service and retire the old one.
```

```quiz
q: You run `APP_KEY=abc123 python3 key.py` in bash and then `echo $APP_KEY`. What does the echo print, and why?
a: An empty line. `NAME=value command` puts the entry only into the environment of that one child. The shell itself never held the variable.
```

```quiz
q: In Python, what is the difference between `os.environ["APP_KEY"]` and `os.environ.get("APP_KEY")` when the variable is not set?
a: The square brackets raise a `KeyError`, which ends the program with a traceback unless it is caught. `.get` gives `None`, so the program can test for it and stop with a message of its own.
```

```quiz
q: A program can take its key as a word on the command line or from an environment variable. Which is safer against other users of the same PC, and why?
a: The environment. The words of a running command are readable by every user (`/proc/PID/cmdline`, which `ps` reads), while `/proc/PID/environ` is readable only by the process's owner and root.
```

```quiz
q: A program reads its key from the environment and never prints it. You typed `APP_KEY=abc123 python3 key.py`. Where is the key stored now, although the program ended?
a: In `~/.bash_history`. bash saves each line you run in that plain text file. A line typed with a space in front is not saved, and a key kept in a file never needs to be typed at all.
```

```quiz
q: Why is `print(len(key))` a good check that a secret arrived, and `print(key)` a bad one?
a: Output is copied into logs, files, screenshots and bug reports, and stays there. The length shows that a value arrived and is the size you expect, without revealing it.
```

## mistakes
- A key written in the code "for now". It goes with the next commit and stays in the history. Read it from the environment from the first line on.
- Deleting a pushed key in a new commit and calling it fixed. The old commit still holds it. Replace the key itself.
- `print(key)` while looking for a bug. The secret lands on the screen and in whatever keeps the output. Print `len(key)`.
- Passing the key as an argument, as in `python3 app.py abc123`. `ps` shows the line to every user while the program runs. Use the environment.
- Using `export` in a terminal and then working on there. Every program started from that shell gets the key. Give it to one command, or close the terminal when done.

## recap
- A secret in the code goes wherever the code goes, and git history keeps it after the line is removed.
- The code holds a name; the value arrives through the environment, which Python reads with `os.environ`.
- The environment of a process is readable by its owner and root only; the words of its command are readable by everyone.
- A secret also leaks through output and through the typed line in `~/.bash_history`.
- A leaked key is replaced, not hidden.

## next
Next: a file that only you can read, so that the key is never typed, and the permission bits that guard it.
