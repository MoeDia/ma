---
id: least-privilege
title: Only the access the job needs
part: programming
order: 630
minutes: 24
needs: [security-basics-2]
---
## idea
You can now write scripts that remove files, rewrite them in place and walk whole trees. Every one of them runs with all of your rights, because a process acts as the user who started it. A script that only counts lines is allowed to delete your home. The problem is the distance between what a job needs and what it is able to do. Inside that distance, a typing mistake, a bug or a program somebody tricked does its damage.

```term least privilege
the habit of giving a person, a program or a key only the access its job needs, for only as long as it needs it. A fault can then harm no more than that access allows.
```

It does not make faults less likely. It makes them smaller. You have met the idea in pieces: daily work as yourself and not as root, a key file with the bits 600, a home that other users cannot enter. This lesson is the question behind all of them, asked before the work starts: what does this job need?

The question has three parts.

- Who runs it? You, root, or a user made for this one job. Root passes every check, so root is the last choice.
- What may it touch? To read is less than to write. One file is less than a folder, and a folder less than the tree.
- How far does it reach, and for how long? A right or a secret given to one command ends with that command. One that is given to the whole terminal waits there for every later mistake.

```term read-only
said of a file that has no write bit set, such as one with the bits `r--r--r--`, 444. Opening it for reading works; opening it for writing is refused, for its owner too.
```

Taking a right away costs one command, and you can give it back with another. So the practical rule is to start from little. Make the file read-only, run the script as yourself, and hand the key to one command. Add a right only when the job fails for lack of it. The refusal names what was missing.

## example
In `~/code/security`, make a ledger and take away every write bit:

```bash
mkdir -p ~/code/security && cd ~/code/security
printf 'paid\n' > ledger.txt
chmod 444 ledger.txt
echo oops >> ledger.txt
wc -l < ledger.txt
```

```output
bash: ledger.txt: Permission denied
1
```

The slip was stopped, and the counting job never noticed: it asks only to read.

Now the case that surprises. Guess what the file holds afterwards:

```bash
sed -i 's/paid/unpaid/' ledger.txt
cat ledger.txt
stat -c '%a %n' ledger.txt
```

```output
unpaid
444 ledger.txt
```

A read-only file was changed, and it is still read-only. You know both halves of the reason. `sed -i` does not write into the file: it makes a new file beside it and renames that over the old name. And putting a name into a folder asks the folder's `w` bit, never the bits of the file that is replaced. The bits 444 guard the bytes of one file. The list of names belongs to the folder.

The third part of the question, how far a secret reaches. `secrets.sh` and `key.py` are here from the lessons on keys. Guess the three lines:

```bash
python3 key.py
(source secrets.sh; python3 key.py)
python3 key.py
```

```output
no key: set APP_KEY
key of 6 characters
no key: set APP_KEY
```

The round brackets made a subshell. It read the key, started the one program that needs it, and ended. Your terminal never held the key, so nothing you start later can receive it.

## deeper
The damage a fault can do is bounded by the access of the process it happens in:

```picture
 a fault in ...                     can harm at most ...

 a script you run                   your own files and your keys
 the same script under sudo         every file on the PC
 a job that opened one file         still all your files: the rights
   only to read                     belong to the user, not the job
 the service chronyd                what the user chrony may write
 a program that holds a key         whatever the key opens, also on
                                    other computers
```

The third row is where the simple story ends. On this PC, rights are given to users. A program you start is you, as the lesson on keys said. You cannot hand `wc` your home "for reading only". What you can set is narrower: the bits of single files and folders, what is in the environment, and whether root is involved at all.

That is why the strong form of least privilege is a user of its own. Void uses it for its services. `ps -eo user=,comm=` lists each process with its user, and on this PC it shows `chronyd` running as `chrony` and the lights program as `_lights`. The file `/etc/sv/lights/run` shows how: root does a few lines of setup, and then `chpst -u _lights` starts the program as a user who may open four device files and nothing in your home. A fault in the lights program cannot read your key file, because the kernel answers `_lights` as it answers any stranger.

The rules for sudo follow the same habit. One of the two rule files on this PC names three programs that may run without a password, `zzz`, `reboot` and `poweroff`, and not "everything". And sudo forgets your password after five minutes, which is the "how long" part.

For a script, the habit comes down to where the rights are asked for. A script that needs root for one of its ten lines puts `sudo` on that line. Run the whole script under sudo, and nine lines that needed nothing can now harm everything, and the files they make belong to root.

Read-only bits do not stop root, and they do not stop you from giving the bit back. They are a guard against slips, not against intent. A copy on another disk is what guards against loss.

## exercise
Work in `~/code/security`.

1. Close the gap the example showed. Run `mkdir archive`, `mv ledger.txt archive/` and `chmod a-w archive`. Predict the result of each, then try: `sed -i 's/unpaid/paid/' archive/ledger.txt`, then `rm archive/ledger.txt` (answer its question with `y`), then `cat archive/ledger.txt`.
2. Predict: can you still add a new file to `archive`? Try `touch archive/new.txt`. Then give yourself the folder's write bit back with `chmod u+w archive`.
3. Run `ps -eo user=,comm= | grep -v -e root -e "$USER" | sort -u`. It lists the processes that run neither as root nor as you. Pick `chronyd`: what could a fault in it harm, compared with the same program run as root?
4. Decide, and say why. A script counts the lines of a log: which access to the log does it need? A script of ten lines needs root for one line that restarts a service: where does `sudo` go? A program needs `APP_KEY` once a day: `source secrets.sh` in `~/.bashrc.local`, or brackets round one command?
5. Change one thing and predict: run `source secrets.sh` without brackets, then `python3 key.py`, then `bash -c 'echo ${#APP_KEY}'`, which prints the length of the key as a new bash sees it. Then `unset APP_KEY`.

```hint
For step 1, ask of each command whether it changes the folder's
list of names, changes the file's bytes, or only reads. In step 5,
source runs the export in your own shell, and every child gets a
copy of what is exported.
```

```answer
1. sed: couldn't open temporary file archive/sedXXXXXX:
   Permission denied
   rm: remove write-protected regular file
   'archive/ledger.txt'? y
   rm: cannot remove 'archive/ledger.txt': Permission denied

   unpaid

   sed -i and rm both change the folder's list of names, and the
   folder has no w bit now. (The six letters after "sed" are
   random, and rm's question is one line on the screen.) cat
   only reads, which the folder's r and x and the file's r
   allow. The file is now guarded twice: its own bits stop
   writing into it, the folder's bits stop replacing it.

2. touch: cannot touch 'archive/new.txt': Permission denied

   No. That is the price: a folder that cannot lose a name
   cannot gain one. It suits an archive, not a workplace.

3. chrony   chronyd
   dbus     dbus-daemon
   _lights  lights
   nobody   nanoklogd
   nobody   socklog
   polkitd  polkitd

   Your list may differ by a line. As the user chrony, a faulty
   chronyd can change only what chrony may write: its own few
   files, and the clock. It cannot read your home, which is
   drwx------ for you. As root it could read and change every
   file on the PC.

4. The log: read only. It counts and never changes, so a
   read-only log costs it nothing and a bug in it cannot spoil
   the log.
   sudo goes on the one line. The other nine run as you, and a
   slip in them stops at your own files.
   The brackets. In ~/.bashrc.local, every terminal and every
   program started from one would carry the key all day, for a
   job that takes a second.

5. key of 6 characters
   6

   Without the brackets your own shell holds the key, and the
   new bash received a copy without asking for it. So would any
   other program started from this terminal, until unset.
```

## quiz
```quiz
q: On Linux a file has the bits 444 and stands in a folder you may write. `sed -i 's/a/b/' file` changes its content without any error. How is that possible, and what would prevent it?
a: `sed -i` writes a new file and renames it over the old name. That is a change to the folder's list of names, which needs the folder's write bit and never asks the file's bits. Taking the write bit off the folder (`chmod a-w folder`) prevents it.
```

```quiz
q: What does the principle of least privilege promise: fewer mistakes, or something else?
a: Something else: smaller damage. A fault in a process can do no more than the access of that process allows. Giving each job only what it needs sets a limit on what a mistake, a bug or a tricked program can harm.
```

```quiz
q: A script of twenty lines needs root for one line. Why is `sudo` on that one line better than running the whole script with sudo?
a: Under sudo every line runs as root, which passes all permission checks: a slip in any of the twenty lines can harm any file on the PC, and files the script makes belong to root. With sudo on one line, the other nineteen run as you and stop at your own files.
```

```quiz
q: In bash, `(source secrets.sh; python3 app.py)` gives the program its key. Why does a program started from the same terminal afterwards not get the key?
a: The round brackets run a subshell, a copy of the shell. `source` exported the key into the copy's environment, the program inherited it from there, and the copy ended. The terminal's own shell never held the key, so its later children have nothing to inherit.
```

```quiz
q: On Void, why does a service such as the clock's run as a user of its own and not as root or as you?
a: A process has the rights of its user. As its own user the service can touch only the few files that user may write, so a fault in it cannot read your home or change the system. As root it would pass every check; as you it could read all your files and keys.
```

```quiz
q: You start a program that should only read one file in your home. Which files can it really read, and why?
a: Every file you can read. The kernel checks the user of a process, not what the program was meant to do, and a program you start runs as you. To limit it further, the files' own bits, the environment, or a separate user must do the work.
```

## mistakes
- Trusting the bits 444 to keep a file as it is. In a folder you may write, the file can be replaced or removed. Take the write bit off the folder as well when the names must stay.
- Putting `sudo` in front of a whole script because one line needs it. Every line then runs as root. Put `sudo` on that line, inside the script.
- Exporting a key in `~/.bashrc.local` for one program's sake. Every program in every terminal inherits it. Give it to the one command, in a subshell or as `NAME=value command`.
- Making a file read-only and then being puzzled when your own edit is refused. The owner's bits bind the owner too. Give the bit back for the edit with `chmod u+w FILE`, and take it away again.
- Giving more access "to be safe" after a refusal. Read the message first: it names the file and the right that was missing. Give that one.

## recap
- A process has all the rights of its user, so the damage of any fault is bounded by that user's access.
- Ask three things of a job: who runs it, what it may touch, and how far and how long a right or a secret reaches.
- Read-only bits guard a file's bytes; the folder's write bit guards its name. A stable file needs both.
- Keep root to single lines and secrets to single commands.
- Services get users of their own, so that a fault in one stays in one.

## next
Next: a new language, Lua, starting with its values, the word `local`, and `nil`.
