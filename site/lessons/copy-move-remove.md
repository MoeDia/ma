---
id: copy-move-remove
title: Copy, move, remove
part: system
order: 210
minutes: 22
needs: [files-and-paths]
---
## idea
So far the commands only looked: `ls`, `pwd` and `cd` change nothing. Now you change things. The terminal does it without questions and without a way back, so the problem of this lesson is to know exactly what each command will do before you press `Enter`.

First something to work on. `mkdir` makes a folder; `mkdir -p` also makes the missing folders on the way, and stays quiet if the folder is there already. `echo Kyoto > plan.txt` makes a file that holds one word.

```term >
in a command, sends what the command prints into the file named on its right, replacing what that file held; a later lesson covers it in full
```

Three commands change files:

```keys
cp plan.txt copy.txt    a second file with the same contents
mv plan.txt trip.txt    the same file, under another name or in another place
rm plan.txt             the file is removed
```

`cp` and `mv` take two paths: what you have, then where it goes. The second path decides what happens. If it names a folder that exists, the file goes into that folder under its own name. If not, the path is taken as the new name. That is why `mv` both moves and renames: a rename is a move to a new name in the same folder.

Folders need a word more. `cp -r` copies a folder with everything in it. `rm` refuses a folder; `rm -r` removes it with everything in it, and `rmdir` removes only an empty one.

`rm` removes for good, at once. There is no undo and no trash in the terminal, and this PC keeps no backups. `cp` and `mv` are as quiet: if the second path names a file that exists, that file is replaced without a word. The option `-i` makes all three ask first.

Two names are not what they seem on this PC. `ls` runs a program called eza, and `cat`, which prints what a file holds, runs one called bat. A later lesson shows how to see such swaps.

## example
Make a plan, copy it, rename the copy, and remove it:

```output
~ $ mkdir -p ~/Documents/trips
~ $ cd ~/Documents/trips
trips $ echo Kyoto > plan.txt
trips $ cat plan.txt
Kyoto
trips $ cp plan.txt plan-2.txt
trips $ mv plan-2.txt draft.txt
trips $ ls
draft.txt  plan.txt
trips $ rm -i draft.txt
rm: remove regular file 'draft.txt'? y
trips $ ls
plan.txt
```

`cp` made a second file. `mv` gave it a new name: no folder called `draft.txt` existed, so the second path was the name. `rm -i` asked, and `y` let it go on. None of the others printed anything. Silence means it worked.

Now the case that surprises. You want `plan.txt` in a folder `japan`, and you forget to make the folder:

```output
trips $ mv plan.txt japan
trips $ ls
japan
trips $ cat japan
Kyoto
```

No folder appeared, and `plan.txt` is gone. `mv` found no folder named `japan`, so it took the word as a new name: your file is now called `japan`. Put it back, make the folder, and give the very same command again:

```output
trips $ mv japan plan.txt
trips $ mkdir japan
trips $ mv plan.txt japan
trips $ ls japan
plan.txt
```

One command, two results. The rule from the idea explains both: the meaning of the second path depends on what is already there. When you mean a folder, you can say so with a `/` at the end, as in `mv plan.txt japan/`. Then `mv` refuses if no such folder exists.

## deeper
In the lesson on paths, a folder was a table of names. Each name in the table leads to a numbered record on the disk, and the record leads to the data. `ls -li` shows the number in front of each line; read only that number and the name at the end:

```output
trips $ cd japan
japan $ ls -li
34047 .rw-r--r-- 6 you 31 Dec 10:51 plan.txt
japan $ cp plan.txt copy.txt
japan $ mv plan.txt first.txt
japan $ ls -li
38940 .rw-r--r-- 6 you 31 Dec 10:52 copy.txt
34047 .rw-r--r-- 6 you 31 Dec 10:51 first.txt
japan $ mv first.txt plan.txt
japan $ rm copy.txt
japan $ cd ..
```

Your numbers will differ. The copy has a new number: it is a second file, with its own data. The moved file kept its number under the new name: it is the same file, and only a line of the table changed.

```picture
 the table of the folder          on the disk

 plan.txt   --> 34047 ----------> Kyoto

 cp plan.txt copy.txt             the data is written a second time
 copy.txt   --> 38940 ----------> Kyoto

 mv plan.txt first.txt            one line of the table is rewritten
 first.txt  --> 34047 ----------> Kyoto

 rm copy.txt                      the line is taken out of the table
                38940 - - - - - > space marked as free
```

Three things follow from the picture.

Moving is quick and copying is not. `mv` inside one disk rewrites a name, so a film moves as fast as a note. `cp` must write every byte again. Only a move to another disk, such as a USB stick, has to copy first and remove after.

`rm` has no undo because it keeps nothing. It takes the name out of the table, and the system marks the space as free. Nothing records where that name once led, and the next file written may land on the same space.

A trash can is not an undo for `rm`. A file manager's trash is a hidden folder, and "delete" there is a quiet `mv` into it. `rm` does not move a file anywhere.

`cp -r` copies data too: every file in the new folder is a second file. Changing one side never changes the other.

## exercise
Work in `~/Documents/trips`, where `japan/plan.txt` holds Kyoto.

1. Copy `japan/plan.txt` as `osaka.txt`, inside `japan`.
2. Write Nara into a new file `note.txt` in `trips`. Copy it over `japan/plan.txt` with the option that asks first, and answer `n`. Predict what `cat japan/plan.txt` prints, then check.
3. Predict what `cp japan japan-2` says. Try it, then give the command that works.
4. Predict, then try: write Osaka into `japan-2/plan.txt` with `echo` and `>`. What does `japan/plan.txt` hold now?
5. Change one thing: remove `japan-2`. Predict which of `rmdir japan-2`, `rm japan-2` and `rm -r japan-2` works, and try them in that order. List the result.

```hint
With a folder as the second path, cp and mv put the file inside it under the same name. In step 4, ask whether cp -r made new names for the same files, or new files.
```

```answer
1. cp japan/plan.txt japan/osaka.txt

2. echo Nara > note.txt
   cp -i note.txt japan/plan.txt
   cp: overwrite 'japan/plan.txt'? n
   cat japan/plan.txt
   Kyoto
   You said no, so nothing was replaced.

3. cp: -r not specified; omitting directory 'japan'
   cp alone copies only files. This works:
   cp -r japan japan-2

4. echo Osaka > japan-2/plan.txt
   cat japan/plan.txt
   Kyoto
   cp -r wrote every file a second time. The two plan.txt files
   share a name and nothing else.

5. rmdir japan-2
   rmdir: failed to remove 'japan-2': Directory not empty
   rm japan-2
   rm: cannot remove 'japan-2': Is a directory
   rm -r japan-2
   Only the last one works, and it asks nothing.
   ls
   japan  note.txt
```

## quiz
```quiz
q: In a folder with no folder named `japan`, you run `mv plan.txt japan`. What is the result, and what would it be if a folder `japan` existed?
a: With no such folder, the file is renamed: it is now a file called `japan`. If the folder exists, the file moves into it and keeps its name. The second path is a folder to go into when one exists, and a new name otherwise.
```

```quiz
q: Why does `mv` move a very large file to another folder of the same disk at once, while `cp` takes time?
a: `mv` changes only the name's entry in the folders' tables; the data stays where it is. `cp` makes a second file and must write all the data again.
```

```quiz
q: Why is there no undo for `rm`, when a file manager's delete can be undone from the trash?
a: A file manager's delete moves the file into a hidden trash folder, so it can be moved back. `rm` takes the name out of the folder and the space is marked free; nothing records where the name led, so there is nothing to bring back.
```

```quiz
q: You copy a folder with `cp -r trip trip-2` and then change a file inside `trip-2`. Does the file of the same name in `trip` change?
a: No. `cp -r` writes every file a second time, so the two folders hold separate files that only share their names.
```

```quiz
q: `cp notes.txt plan.txt` is run in a folder that already holds a `plan.txt`. What happens to the old plan.txt, and how could the command have warned you?
a: It is replaced by the contents of `notes.txt`, without a word, and its old contents are gone. With `-i`, as in `cp -i notes.txt plan.txt`, `cp` asks before it replaces a file.
```

```quiz
q: Which command removes an empty folder, and which removes a folder with everything in it?
a: `rmdir` removes an empty folder and refuses a full one. `rm -r` removes a folder and all it holds, without asking.
```

## mistakes
- `rm` on the wrong name. The file is gone at once, and nothing can bring it back. Read the line before `Enter`, and use `rm -i` when in doubt.
- `cp` or `mv` onto a name that exists. The old file is replaced without a word. Add `-i`.
- Moving a file into a folder that is not there. `mv` renames the file to that word. Make the folder first, or write the folder with a `/` at the end.
- `rm -r` on a path you did not check. It removes the folder and everything below it, and asks nothing. Run `ls` on the same path first.
- Using `>` on a file you wanted to keep. `echo Nara > plan.txt` replaces what `plan.txt` held, as silently as `cp` does.

## recap
- `cp` makes a second file, `mv` gives the same file another name or place, and `rm` takes the name away.
- For `cp` and `mv` the second path is a folder to go into if such a folder exists, and a new name if not.
- A folder is a table of names: moving rewrites a line, copying writes the data again, removing takes the line out.
- `rm` keeps nothing, so there is no undo; `cp`, `mv` and `>` replace an existing file without a word.
- `-i` makes `cp`, `mv` and `rm` ask first; `-r` is needed for folders.

## next
Next you read the messages a command prints when something goes wrong, such as the ones `rmdir` and `cp` gave you here.
