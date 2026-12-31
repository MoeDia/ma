---
id: security-basics-2
title: Keys need permissions
part: programming
order: 520
minutes: 22
needs: [security-basics-1]
---
## idea
The last lesson left a problem open. The key reaches the program through the environment, but somebody still types it, and bash saves typed lines. The way out is to write the key once, into a file, and let the shell read that file. No line you type holds the key any more.

Now the key lies on the disk as plain text, and one thing alone decides who can read it: the file's permission bits. You know them: nine switches, `rwx` for the owner, the group and all others, which the kernel checks each time a process opens the file. A new file gets `rw-r--r--`, or 644, because your umask removes only the two write bits. Every user of the PC may read such a file, and the services have users too.

On this PC your home is `drwx------`, so no other user gets as far as your files. Do not let a key lean on that alone. A file keeps its bits when `cp` copies it to a folder outside your home, and the folder above can be opened one day. A key file is given `600`, `rw-------`, so that it is closed by itself.

The file holds one line, `export APP_KEY=abc123`. Running it as a script would not help: the script's bash is a child, and what a child exports ends with it.

```term source
`source FILE` makes the shell you are typing in read the file and run its lines itself, with no child process. A single dot, `. FILE`, is the same command.
```

You used it for `~/.bashrc.local`. The file is read, not started, so it needs `r` and no `x`.

The folder matters as well. The `w` bit of a folder is the right to add, remove and rename the names in it. In a folder that others may write, a `600` file cannot be read by them, but it can be replaced by a file of theirs with the same name, and your next `source` would run their lines. So a folder of keys gets `700`.

## example
Go to `~/code/security`, where `key.py` from the last lesson is. Open `nvim secrets.sh`, press `i`, type the one line `export APP_KEY=abc123`, press Esc, type `:wq` and press Enter. The key went through the editor, so no command line held it. Then:

```bash
cd ~/code/security
stat -c '%a %A %n' secrets.sh
chmod 600 secrets.sh
stat -c '%a %A %n' secrets.sh
```

```output
644 -rw-r--r-- secrets.sh
600 -rw------- secrets.sh
```

The file was born readable by all, and `chmod 600` closed it. Now the case that surprises. Predict which of these three runs finds the key:

```bash
python3 key.py
bash secrets.sh
python3 key.py
source secrets.sh
python3 key.py
```

```output
no key: set APP_KEY
no key: set APP_KEY
key of 6 characters
```

`bash secrets.sh` ran without an error and changed nothing. A new bash read the file, exported `APP_KEY` into its own environment and ended. It is the rule you saw when a script's `cd` did not move your prompt: a child cannot change its parent. `source` made your own shell run the line, so your shell holds the variable now, and `python3` got a copy.

Every program you start from this terminal gets that copy too. When the work is done, type `unset APP_KEY` or close the terminal.

## deeper
The check happens in the kernel, at the moment a process opens the file:

```picture
 process of user you (UID 1000)          file secrets.sh
   open secrets.sh to read    ------>    owner 1000, bits rw- --- ---
                                         UID is the owner: rw- decides
                                         r is set: opened

 process of a service (UID 969)
   open secrets.sh to read    ------>    not the owner, not in the
                                         group: --- decides
                                         Permission denied
```

The picture shows the limit of the whole method. The kernel compares users, not programs. Every program you start runs as you, so every one of them may read your key file: a game, a script copied from somewhere, a tool with a bug. The bits protect you from other users. They do not protect you from what you run. Root's processes skip the check. And this PC's disk is not encrypted, so someone who starts the PC from another disk reads the file whatever its bits say.

Three more facts follow from where the bits are kept: with the file, in its file system, on this disk.

- There is a moment between making the file and `chmod 600`. For a real key, close the door first: `touch FILE`, then `chmod 600 FILE`, then write into it. Writing into a file does not change its bits. Or work in a terminal where you typed `umask 077`, so that new files start as `600`.
- git does not record these bits. It stores only whether a file may be run. A `600` file that is committed comes out of a clone as `644`. A key file does not belong in a repository at all.
- A folder's `w` bit decides about names, as said above. Renaming a file onto another one is a change to the folder, so the bits of the file that is replaced are never asked.

A key in the environment and a key in a file are the same secret in two places. The file is where it rests, and the environment is how it travels to one program.

## exercise
Work in `~/code/security`, with made-up values only.

1. Predict first: `secrets.sh` has the bits `rw-------`, with no `x`. Does `source secrets.sh` still work? Does `./secrets.sh`? Try both and explain the difference.
2. Play the other user. Make the key file read-only for yourself with `chmod 400 secrets.sh`. Try to add a line: `echo 'export APP_KEY=changed' >> secrets.sh`. Then write a second file and move it over the first. `-f` tells `mv` not to ask:

```bash
echo 'echo "this is not your file"' > other.sh
mv -f other.sh secrets.sh
source secrets.sh
```

3. Before you look: what are the bits of `secrets.sh` now? Check with `stat -c '%a %A %n' secrets.sh .` (the dot is the folder). Which bit allowed the replacing? Then make the key file again as in the example, with `600`.
4. Change one thing: does the `600` survive git? Make a throwaway repository, commit a copy of the key file, clone it and look:

```bash
git init -q bits
cp secrets.sh bits/
cd bits
git add secrets.sh
git commit -q -m "a made-up key"
cd ..
git clone -q bits bits2
stat -c '%a %n' bits/secrets.sh bits2/secrets.sh
```

   Predict the two numbers first. Remove both folders afterwards with `rm -rf bits bits2`.

```hint
For step 1, ask which program opens the file in each case, and
whether the file is read or started. For steps 2 and 3, a file's bits
guard its content; which bits guard the list of names in a folder?
mv made no change to the old file: it changed what the name points
at.
```

```answer
1. source secrets.sh works: your shell opens the file to read it,
   and r is set for you. ./secrets.sh says

   bash: ./secrets.sh: Permission denied

   because that asks the kernel to start the file, which needs x.
   It would not help anyway: the script would run in a child.

2. The echo with >> is refused:

   bash: secrets.sh: Permission denied

   The file has no w, not even for you. The mv works without a
   word, and source then prints

   this is not your file

   Your shell ran a line you did not expect, from a file you had
   made read-only.

3. 644 -rw-r--r-- secrets.sh
   755 drwxr-xr-x .

   The name secrets.sh now belongs to the file that was other.sh,
   with that file's bits. The read-only file was never changed: the
   folder was, and the folder has w for you. Here only you have
   that w, so only you could do it. In a folder with w for others,
   they could. For a folder of keys: chmod 700.

   nvim secrets.sh       the line export APP_KEY=abc123
   chmod 600 secrets.sh

4. 600 bits/secrets.sh
   644 bits2/secrets.sh

   cp kept the bits. git did not: it stores the content and whether
   the file may be run, and the clone made a new file under your
   umask. Anyone who clones gets the key, readable by all.
```

## quiz
```quiz
q: A file `secrets.sh` holds the line `export APP_KEY=abc123`. You run `bash secrets.sh` and then a program that reads APP_KEY from the environment. It finds nothing. Why, and which command works?
a: `bash secrets.sh` starts a child shell. The export changed that child's environment, which ended with it; a child cannot change its parent. `source secrets.sh` makes your own shell run the line, so programs started afterwards receive the variable.
```

```quiz
q: On Linux a key file has the bits `rw-------` and lies in a folder with the bits `rwxrwxrwx`. What can another user do to it, and what not?
a: They cannot read or change its content: the file's bits give them nothing. They can remove it or replace it with a file of their own under the same name, because the folder's `w` bit decides about names. The folder needs `700`.
```

```quiz
q: A file with the bits `rw-------` belongs to you. A program you downloaded and started reads it without any error. Why did the permission bits not stop it?
a: The kernel compares users, not programs. Every process you start carries your UID, so it is the owner and the owner's `rw-` applies. The bits guard against other users only.
```

```quiz
q: You commit a file with the mode 600 to a git repository, and someone clones it. Which mode does their copy have, and why?
a: 644, with the usual umask. git stores a file's content and whether it may be run, not the other permission bits. The clone creates a new file, and it gets the bits every new file gets.
```

```quiz
q: Why can `source secrets.sh` read a file that has no execute bit, while `./secrets.sh` is refused?
a: `source` makes the running shell open the file and read its lines, which needs only the read bit. `./secrets.sh` asks the kernel to start the file as a program, and the kernel refuses a file without `x`.
```

```quiz
q: You write a real key into a new file and run `chmod 600` on it a minute later. What was wrong in between, and how do you avoid it?
a: The file was born with 644, so for that minute every user could read it. Make the empty file first, give it 600, and then write the key; or set `umask 077` in that terminal so that new files start closed.
```

## mistakes
- Running `bash secrets.sh` to load a key. A child shell runs the export and ends. Use `source secrets.sh`.
- Writing the key first and closing the file afterwards. For that time it was readable by all. Make the file, `chmod 600` it, then write.
- Guarding the file and forgetting the folder. In a folder that others may write, the file can be swapped for another. Give a folder of keys `700`.
- Committing the key file. git does not keep `600`, and the history keeps the key for good. Keep the file outside every repository.
- Reading `600` as "safe". It keeps other users out. Every program you start is you, and may read the file.

## recap
- A key rests in a file with the bits `600`, in a folder with `700`; the environment only carries it to the program.
- `source FILE` runs a file's lines in your own shell, so its exports stay; a script run as a child cannot give you anything.
- A file's bits guard its content, and the folder's `w` bit guards its name: a read-only file can still be replaced.
- The kernel checks the user, not the program, so the bits do not protect a key from what you run yourself.
- Permission bits stay with the file on this disk; git does not carry them.

## next
Next: a project that puts the last lessons together, a small tested tool that starts by its name and refuses to run without its key.
