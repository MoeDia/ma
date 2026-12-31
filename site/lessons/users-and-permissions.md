---
id: users-and-permissions
title: Who may read, write and run
part: system
order: 294
minutes: 28
needs: [the-file-tree]
---
## idea
The tree is shared. Your files, the system's settings and the services' data all hang in it, and many programs run at once: yours, and services that started before you logged in. The problem is that something must decide, for every file, which programs may read it, change it or run it. Without that, any program could read any password or empty any folder.

The kernel decides, each time a file is opened, by comparing who the process is with what the file allows.

```term user
an account, known to the kernel by a number, the UID. The names, such as `you` or `root`, are for people; the file `/etc/passwd` says which name goes with which number.
```

```term group
a named set of users with a number of its own, the GID. Every file belongs to one group, and being a member gives you what the file allows its group.
```

Most users on this PC are not people. Services get users of their own: the clock's service runs as `chrony`, the lights' as `_lights`. A fault in one of them can then only harm what that user may touch.

Every process carries a UID and a list of GIDs. A child gets them from its parent, as it gets the environment. Everything you start descends from your login, so all of it runs as you. The command `id` prints who that is.

Every file carries an owner, a group and nine bits.

```term permission bits
nine switches on every file and folder: read (r), write (w) and execute (x), once for the owner, once for the group and once for all others. They are written in that order, as in `rwxr-xr--`.
```

The check uses the first set that fits, and only that one. If the process's UID is the file's owner, the owner's three bits decide. If not, and one of the process's groups is the file's group, the group's three decide. Otherwise the others' three do.

The three letters mean different things on a file and on a folder:

```picture
      on a file               on a folder

 r    read its bytes          list the names in it
 w    change its bytes        add, remove and rename names in it
 x    run it as a program     enter it and reach what is inside
```

`chmod` changes the bits, and only a file's owner may do that. `chmod u-w plan.txt` takes write away from the owner (`u`); `g` is the group, `o` the others, `a` all three; `+` gives a bit and `-` takes it.

## example
See who you are, make a file, and read its line.

```bash
id
mkdir -p ~/try/perm && cd ~/try/perm
echo Kyoto > plan.txt
ls -lg
```

```output
uid=1000(you) gid=1000(you) groups=1000(you),4(wheel),12(audio),
13(video),25(input),993(bluetooth),994(_pipewire),996(_seatd),
997(socklog)
.rw-r--r-- 6 you you 31 Dec 07:58 plan.txt
```

`id` prints one long line, folded here. You are user 1000, your own group has the same name, and you are a member of eight more; the numbers above 900 may differ on your PC. The line from `ls` starts with the kind of thing (`.` a file, `d` a folder), then the nine bits: `rw-` for the owner, `r--` for the group, `r--` for the others. Then come the size, the owner and, because of `-g`, the group.

Take your own write bit away and try to write. Predict the result first.

```bash
chmod u-w plan.txt
echo Osaka > plan.txt
chmod u+w plan.txt
```

```output
bash: plan.txt: Permission denied
```

You own the file, and that did not help: the owner's bits said no. Owning a file means you may change its bits, which the third line did.

Now a program. The first line of this small file names the program that reads the rest; the second line is the work.

```bash
echo '#!/bin/sh' > hello
echo 'echo hello' >> hello
./hello
chmod +x hello
./hello
ls -lg hello
```

```output
bash: ./hello: Permission denied
hello
.rwxr-xr-x 21 you you 31 Dec 07:58 hello
```

`>>` adds a line to the end of a file. `./hello` asks the kernel to run the file in this folder, and the kernel refuses any file without an x bit. `chmod +x` gave x to all three sets, and the same line ran.

Last, the case that surprises. Make the plan read-only and remove it:

```bash
chmod a-w plan.txt
rm plan.txt
```

```output
rm: remove write-protected regular file 'plan.txt'? y
```

Type `y` and the file is gone, though nobody may write to it. Removing a file does not change its bytes. It takes a name off the folder's list, so it is the folder's w bit that counts. `rm` only asks out of care.

## deeper
Each set of three bits is also one digit: r counts 4, w counts 2, x counts 1.

```picture
  .  r w x   r - x   r - -
  |  4+2+1   4+0+1   4+0+0
  |    7       5       4         chmod 754 FILE
  |  owner   group   others
  kind:  . file   d folder   l link   c, b device
```

So `chmod 644` is `rw-r--r--`, `chmod 755` is `rwxr-xr-x` and `chmod 600` keeps a file to yourself. The digits set all nine bits at once; the letters change only the ones you name. `stat -c '%a %A %n' FILE` prints both forms.

Where do the bits of a new file come from? A program that makes a file asks for `rw-rw-rw-`, and for `rwxrwxrwx` when it makes a folder. Then the kernel removes the bits named in the process's umask. Yours is `022`: no w for the group, no w for the others. That leaves 644 for files and 755 for folders. The umask belongs to the process and is handed to its children, like the working folder.

To open `/home/you/try/perm/plan.txt` the kernel walks the path, as in the last lesson, and it needs x on every folder on the way. Your home is `drwx------`. No other user's process can get through it, whatever the bits of the files inside. One folder guards the whole branch.

Groups are how devices are shared without making anyone the administrator. The sound card's device files are `crw-rw---- root audio`, and you are in `audio`, so your programs can play sound. The disk's is `brw-rw---- root disk`, and you are not in `disk`, so no program of yours can read the raw disk.

Three limits. The check happens when a file is opened: a program that already has it open keeps its access after a `chmod`. The file stores numbers, not names: a disk carried to another PC shows whichever names that PC gives those numbers. And one user is never checked at all: UID 0, the subject of the next lesson.

## exercise
Work in `~/try/perm`.

1. Make a folder and a file in it: `mkdir box`, then `echo passport > box/list.txt`. Predict what breaks after `chmod a-x box`: `ls box`, `cat box/list.txt`, `cd box`? Try all three.
2. Now `chmod 300 box`: the owner has w and x but no r. Predict the same two, `ls box` and `cat box/list.txt`, then try.
3. Put it back with `chmod 755 box`. Make `plan.txt` again with `echo Kyoto > plan.txt`, then `chmod 044 plan.txt`. The others may read it. May you? Predict, try `cat plan.txt`, then give yourself the bits back.
4. Run `umask 077`, then `echo x > secret.txt` and `ls -l secret.txt`. Predict its bits. Close this terminal when you are done: the new umask lives only in this shell.

```hint
On a folder, r is the list of names and x is the way through. For step 3, the kernel uses the first set that fits you and never looks at the next one.
```

```answer
1. ls box
   list.txt
   cat box/list.txt
   [bat error]: 'box/list.txt': Permission denied (os error 13)
   cd box
   bash: cd: box: Permission denied

   r is still there, so the names can be listed. Without x nothing
   inside can be reached and the folder cannot be entered. (cat is
   bat on this PC, hence the form of its message.)

2. ls box
   Permission denied: box - code: 13
   cat box/list.txt
   passport

   The other way round: with x you can reach a file whose name you
   know, but without r you cannot ask for the list. ls adds a line
   saying that it skipped the folder.

3. cat plan.txt
   [bat error]: 'plan.txt': Permission denied (os error 13)

   You are the owner, so the owner's bits (---) decide, and the
   r of the others is never looked at. You still own the file:

   chmod 644 plan.txt

4. ls -l secret.txt
   .rw------- 2 you 31 Dec 07:58 secret.txt

   The program asked for rw-rw-rw-, and umask 077 removed all the
   bits of the group and the others. A new terminal starts again
   with 022.
```

## quiz
```quiz
q: On Linux a file has the bits rw-r----- and belongs to the user you and the group audio. A process runs as another user who is a member of audio. May it read the file? May it write it?
a: It may read and not write. It is not the owner, but one of its groups is the file's group, so the group's bits r-- decide.
```

```quiz
q: On Linux, why can you remove a file that you are not allowed to write?
a: Removing takes a name off the folder's list and does not touch the file's bytes. It needs the w bit (and x) on the folder, not on the file.
```

```quiz
q: `./hello` answers "Permission denied", but `sh hello` runs the same file. Why does one work and not the other?
a: `./hello` asks the kernel to start the file as a program, which needs its x bit. With `sh hello` the program started is sh, which only reads the file, so the r bit is enough.
```

```quiz
q: A folder has the bits rwxr-x---. What can its owner, a member of its group and anyone else do with it?
a: The owner can list it, enter it and add or remove names. A group member can list and enter but not change the names. Anyone else can do nothing, not even reach a file inside whose name they know.
```

```quiz
q: You own a file whose bits are ---r--r--. Can you read it, and can you fix it?
a: You cannot read it: the kernel uses the first set that fits, the owner's, and that is empty. You can fix it, because the owner may always change the bits with chmod.
```

```quiz
q: With a umask of 022, which bits does a new file get, and why?
a: rw-r--r--, or 644. The program asks for rw-rw-rw-, and the kernel removes the bits in the umask: write for the group and write for the others.
```

## mistakes
- Answering "Permission denied" with `chmod 777`. It works because it lets every user and every service write the file, which is the opposite of what the bits are for. Read `ls -lg` and `id`, find the one bit that is missing, and give only that.
- Checking only the file. A readable file behind a folder without x cannot be reached. `namei -l PATH` prints the bits of every folder on the way.
- Using `chmod -R 644` on a folder with folders in it. The folders lose x and nothing inside can be reached. `chmod -R u=rwX,go=rX FOLDER` gives x only to folders and to files that are programs already.
- Typing `./script` for a new script and reading the refusal as a broken script. A new file has no x bit, because the umask rule starts from `rw-`. Run `chmod +x` once.
- Expecting a new group to count at once. A process keeps the groups it started with, so log out and in again after you are added to one.

## recap
- Every process runs as a user (UID) with groups (GIDs); every file has an owner, a group and nine bits.
- The kernel uses the first set that fits: owner, else group, else others.
- On a file r, w and x mean read, change and run. On a folder they mean list, change the names, and pass through.
- Removing or renaming a file is a change to its folder.
- `chmod` sets the bits by letter (`u+x`) or by digit (`644`); the umask decides the bits of new files.

## next
Next you meet the one user the kernel never refuses, root, and `sudo`, which lends you its rights for one command.
