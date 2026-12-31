---
id: files-and-paths
title: Paths name places
part: system
order: 190
minutes: 20
needs: [terminal-first-steps]
---
## idea
In the last lesson `cd Pictures` worked from your home and nowhere else. A name alone says too little: this PC holds hundreds of thousands of files, and many share a name. The problem is how to name one exact place, in a way that every program understands.

The answer starts with one tree. Every file and folder on this PC hangs in it, and its top is a folder named only `/`. There are no drive letters: a second disk or a USB stick shows up as one more folder somewhere in the tree.

```term path
the names of the folders on the way to a file or folder, joined by /, such as Pictures/Screenshots
```

```term absolute path
a path that starts with /, at the top of the tree; it names the same place from anywhere
```

```term working folder
the folder a running program is in; for the shell, pwd prints it and the prompt shows its last name
```

```term relative path
a path with no / in front; it starts in the working folder
```

So `/home/you/Pictures/Screenshots` is absolute: it works wherever you are. `Pictures/Screenshots` is relative: it works only when the working folder is your home.

Three short names help:

```keys
~     your home; bash replaces it with /home/ and your name
..    the folder above
.     the folder itself
```

Because `~` becomes an absolute path, `~/Pictures` works from anywhere too.

Paths use `/`, never `\`. A name can hold spaces, but the shell splits a line at spaces, so such a name must be put in quotes: `"My Notes"`.

One thing is special on this PC: `cd` also remembers the folders you visit and can jump to one by a part of its name. A later lesson shows that. Every other command has no memory: for `ls`, a relative path always starts where you are. So this lesson tests paths with `ls`.

## example
Look at the top of the tree, then walk down and back up:

```output
~ $ ls /
bin   dev  home  lib32  lost+found  mnt  proc  run   sys  usr
boot  etc  lib   lib64  media       opt  root  sbin  tmp  var
~ $ cd /usr/share
share $ pwd
/usr/share
share $ cd ..
usr $ ls Pictures
"Pictures": No such file or directory (os error 2)
usr $ ls ~/Pictures
Screenshots  Wallpapers
usr $ cd ~/Music
Music $ ls ../Pictures
Screenshots  Wallpapers
```

`ls /` listed the top folder; your home is inside `home`. `cd /usr/share` used an absolute path, and the prompt shows only its last name. `cd ..` went one folder up. From `/usr`, the relative path `Pictures` means `/usr/Pictures`, which does not exist. `~/Pictures` works there, because it never depended on where you were. In the last line, `..` from `Music` is your home, and `Pictures` is found in it.

Now the case that surprises. `echo` prints back the words it is given, so it shows what bash made of a line:

```output
~ $ echo ~/Pictures
/home/you/Pictures
~ $ ls "~/Pictures"
"~/Pictures": No such file or directory (os error 2)
```

`echo` never saw a `~`. bash replaced it before `echo` started. Inside quotes bash replaces nothing, so `ls` was given the name `~` as it stands and looked for a folder really called `~` in the working folder. The short name `~` belongs to the shell, not to the tree.

## deeper
A path is a list of steps, and the system takes them one at a time. A folder is a table of names. For each name in the path, the system looks it up in the folder it has reached, and goes on from what it finds:

```picture
 /home/you/Pictures/Screenshots

  start at /          look up "home"         found, a folder
  in /home            look up "you"          found, a folder
  in /home/you        look up "Pictures"     found, a folder
  in .../Pictures     look up "Screenshots"  found: this is the place

 Pictures/Screenshots

  start at the working folder of the program that asks
```

The only difference between absolute and relative is the first line: where the walk starts.

The walk stops at the first step that fails, and the message tells which kind of failure it was:

```output
~ $ ls /etc/nothing/x
"/etc/nothing/x": No such file or directory (os error 2)
~ $ ls /etc/hostname/x
"/etc/hostname/x": Not a directory (os error 20)
```

In the first, the name `nothing` is not in the table of `/etc`. In the second, `hostname` is there, but it is a file, and a walk cannot go through a file.

`.` and `..` are not tricks of the shell. They are real names in the table of every folder, and `ls` hides them unless you ask twice for all:

```output
Pictures $ ls -aa
.  ..  Screenshots  Wallpapers
```

`..` is an entry that leads to the folder above. At the top there is nothing above, so the `..` of `/` leads back to `/`.

The working folder is not one setting for the whole PC. Every running program has its own, as you saw with two terminals in the last lesson. A relative path is short because it leans on that folder, and for the same reason it can mean two different places in two terminals. When a command that worked a minute ago says `No such file or directory`, check `pwd` first.

## exercise
1. Start at home with `cd`. Using relative paths only, go into `Pictures`, then from there into `Music` in one command. Print where you are.
2. Predict: you run `cd /` and then `cd ..`. What does `pwd` print? Try it.
3. Predict each, then try, staying in `/usr/share` the whole time: `ls .`, `ls ..`, `ls ~`.
4. Still in `/usr/share`, list your screenshots folder in three ways: with an absolute path, with `~`, and with a relative path that climbs up first.
5. Change one thing: put the `~` path of step 4 in double quotes. Predict what `ls` says.

```hint
From Pictures, Music is next door: up one, then down. For the relative path in step 4, count the folders between /usr/share and the top: each one is a .. on the way up.
```

```answer
1. cd
   cd Pictures
   cd ../Music        up to your home, then into Music
   pwd                /home/you/Music

2. /
   The top has nothing above it: its .. leads back to itself.

3. ls .     what /usr/share holds: . is the folder itself
   ls ..    what /usr holds: one step up
   ls ~     your home: bash put /home/you in its place, so the
            working folder played no part

4. ls /home/you/Pictures/Screenshots      (with your own name)
   ls ~/Pictures/Screenshots
   ls ../../home/you/Pictures/Screenshots
   Two steps up from /usr/share is /, and the walk goes down again
   from there.

5. "~/Pictures/Screenshots": No such file or directory (os error 2)
   Inside quotes bash does not replace ~, so ls looked for a folder
   really named ~ inside /usr/share.
```

## quiz
```quiz
q: On this PC, is `~/Downloads` an absolute or a relative path, and what makes it so?
a: Absolute. Before the command runs, bash replaces `~` with `/home/` and your name, so the program receives a path that starts at `/` and works from any folder.
```

```quiz
q: Your working folder is /home/you/Music. Where does `ls ../Pictures` look, step by step?
a: In `/home/you/Pictures`. The path is relative, so the walk starts in `Music`. `..` leads up to `/home/you`, and `Pictures` is looked up there.
```

```quiz
q: In bash, `ls ~/Pictures` lists a folder, but `ls "~/Pictures"` says No such file or directory. Why?
a: `~` is replaced by the shell, and inside quotes the shell replaces nothing. `ls` was given the name `~` itself and looked for a folder with that name in the working folder.
```

```quiz
q: The command `ls notes/plan.txt` works in one terminal and says No such file or directory in another. Nothing was deleted. What differs?
a: The working folder. A relative path starts in the working folder of the shell that runs the command, and each terminal's shell has its own. `pwd` in both shows the difference.
```

```quiz
q: `ls /etc/nothing/x` answers "No such file or directory", and `ls /etc/hostname/x` answers "Not a directory". What does the system do with a path that explains the two answers?
a: It walks the path one name at a time and stops at the first step that fails. `nothing` is not found in `/etc`. `hostname` is found, but it is a file, and the walk cannot continue through a file.
```

```quiz
q: In a path, what do the names `.` and `..` mean?
a: `.` is the folder itself and `..` is the folder above it. Both are real entries in every folder.
```

## mistakes
- Typing `cd..` with no space. bash looks for a program named `cd..` and finds none. Put a space: `cd ..`.
- Mixing up `/` and `~`. `/` is the top of the whole tree; `~` is only your home, which is `/home/` and your name.
- Using a relative path from the wrong folder. It leans on the working folder, so the same words name another place. Run `pwd`, or use a path that starts with `/` or `~`.
- Typing a name with a space bare, as in `ls My Notes`. The shell splits it, and `ls` looks for two things, `My` and `Notes`. Quote it: `ls "My Notes"`.
- Putting `~` inside quotes. Then bash leaves it alone and the program looks for a folder named `~`. Keep the `~` outside: `~/"My Notes"`.

## recap
- Everything on this PC hangs in one tree whose top is `/`; a path is the list of names on the way to a place.
- An absolute path starts at `/` and means the same place from anywhere; a relative path starts in the working folder.
- The system follows a path one name at a time and stops at the first name it cannot follow.
- `..` is the folder above and `.` the folder itself; `~` is your home, put in by bash before the program runs.
- Every running program has its own working folder, so check `pwd` when a relative path fails.

## next
Next you look inside your home: which folders the desktop uses, and where programs keep their settings out of sight.
