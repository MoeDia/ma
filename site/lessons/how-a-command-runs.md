---
id: how-a-command-runs
title: What happens when you press Enter
part: system
order: 240
minutes: 24
needs: [help-man-tldr]
---
## idea
When you press `Enter`, bash receives the line as bytes and cuts it into words. The first word says what to run, and the rest are handed to it. The problem is that the first word is only a name. `ls`, `cd`, `update` and `shot` are four different kinds of thing on this PC, and one name can exist as several kinds at once. bash needs a fixed order to decide.

```term alias
a short name that bash swaps for a longer text before it does anything else. Aliases are set in `~/.bashrc`.
```

```term function
a named piece of shell code, also set in `~/.bashrc`. bash runs it itself.
```

```term builtin
a command that is part of bash, with no program file of its own, such as `pwd`, `echo` and `type`.
```

```term PATH
a list of folders, joined by `:`. When the word is none of the three above, bash looks in each folder in turn, from left to right, for a program file with that name. The first one found wins.
```

So the order is: alias, function, builtin, then the folders of `PATH`. On this PC `ls` is an alias for `eza --group-directories-first`, `cat` for `bat -pp`, `top` for `btop`, and `vi` and `vim` for `nvim`. `update` is a function. `shot`, `level` and `power`, the scripts behind your keys, are program files in `~/.local/bin`, the first folder of your `PATH`. The system's programs are in `/usr/bin`, further right.

```term process
a program while it runs: a copy of it in memory, at work. The file on the disk is only the recipe.
```

For a program file, bash asks the kernel to start a new process from it, waits until that process ends, reads its exit code and draws the prompt again. For an alias, a function or a builtin there is no new process: bash does the work itself.

Why have builtins at all? Some commands must change the shell itself. The working folder belongs to the shell; a separate program could change only its own. So changing folder has to happen inside bash.

Three tools show what a name is. `type` names the kind. `command -v` prints only where it is found. `command ls` runs `ls` with aliases and functions skipped.

## example
Ask bash about four names.

```bash
type ls
type pwd
type shot
command -v btop
```

```output
ls is aliased to `eza --group-directories-first'
pwd is a shell builtin
shot is /home/you/.local/bin/shot
/usr/bin/btop
```

Each answer is one of the kinds. For `shot` and `btop`, bash found nothing among aliases, functions and builtins, so it searched `PATH`. `echo $PATH` prints that list as one line. On this PC it is `/home/you/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/bin:/usr/sbin:/sbin:/bin`. bash walked it from the left and stopped at the first folder that holds the name. The last three are other names for `/usr/bin` on Void.

Now the case that surprises. Put a program in the folder you are standing in, and run it by name. `date` prints the date; copy it under a new name.

```bash
mkdir -p ~/Documents/trips
cd ~/Documents/trips
cp /usr/bin/date today
today
./today
rm today
```

```output
bash: today: command not found
Thu Dec 31 08:02:55 AM +04 2026
```

The file is there, and bash says it finds no such command. A bare name is looked for only in the folders of `PATH`, and your working folder is not one of them. A word with a `/` in it is a path, and for a path bash does no search: `./today` means "the file `today` in this folder", so it runs. Your date and time zone differ.

## deeper
The whole road from `Enter` to the next prompt:

```picture
 you type   ls -l Documents   and press Enter

 1 cut into words      ls | -l | Documents
 2 alias?              yes: eza --group-directories-first -l Documents
 3 function, builtin?  no
 4 search PATH         ~/.local/bin no, /usr/local/sbin no,
                       /usr/local/bin no, /usr/bin/eza yes
 5 new process         the kernel makes a copy of bash; the copy
                       is replaced by /usr/bin/eza, loaded from disk
 6 bash waits          eza prints, ends, leaves exit code 0
 7 prompt              bash puts the code in $? and draws the $
```

If step 4 finds nothing, bash prints `command not found` and sets the exit code 127 itself: the number you met when reading errors. If the word names a folder, bash moves into it, because this PC switches that on in `~/.bashrc`.

Step 5 explains the builtins. The new process starts as a copy of bash, with its own copy of the working folder. Whatever it changes there dies with it. `type cd` shows that `cd` on this PC is a function; it ends in bash's own builtin for the same reason.

After a search succeeds, bash remembers the place, and `type` then says `hashed`. It does not search again in that terminal. If the file is moved or removed, bash still goes to the old place and fails with `No such file or directory`. `hash -r` makes it forget.

How does the kernel run a file in step 5? It reads the first bytes, as `file` did in the last lesson. A program built for the processor starts with the byte 7f and the letters ELF. A script starts with the two characters `#!`, followed by the path of the program that reads it: the first line of `shot` is `#!/bin/sh`. The kernel then starts that program and hands it the script.

One limit: aliases belong to the shell you type in. A script is read by a fresh shell that does not load them. Inside a script, `cat` is the real `/usr/bin/cat`, not bat.

## exercise
1. Predict the kind of each name, then check with `type`: `echo`, `cat`, `update`, `level`, `cd`.
2. Compare `ls -l /usr/bin/date` with `command ls -l /usr/bin/date`. Which program answered each time?
3. Put a program where `PATH` looks: `cp /usr/bin/date ~/.local/bin/today`. Predict what `today` does now, from this folder and from `/`. Try both, then ask `type today`.
4. Change one thing: `rm ~/.local/bin/today`, and predict what `today` prints now. Run it. Then run `hash -r` and try once more.

```hint
For step 3, look at the first folder in the output of echo $PATH. For step 4, read the message with care: who speaks, and which path does it name? Think about what bash remembers after a search.
```

```answer
1. type echo      echo is a shell builtin
   type cat       cat is aliased to `bat -pp'
   type update    update is a function, and its body follows
   type level     level is /home/you/.local/bin/level
   type cd        cd is a function (it calls zoxide, then the builtin)

2. ls -l /usr/bin/date
   .rwxr-xr-x 121k root 26 May  2025 /usr/bin/date
   command ls -l /usr/bin/date
   -rwxr-xr-x 1 root root 121216 May 26  2025 /usr/bin/date
   The first is eza, through the alias. command skipped the alias, so
   bash searched PATH and ran /usr/bin/ls. The size and date change
   with updates.

3. today prints the date from any folder: ~/.local/bin is in PATH,
   so the search finds it wherever you stand.
   type today     today is hashed (/home/you/.local/bin/today)

4. today
   bash: /home/you/.local/bin/today: No such file or directory
   Not "command not found": bash did not search. It went to the place
   it remembered, and the file is gone.
   hash -r
   today
   bash: today: command not found
   Now bash searched PATH again and found nothing.
```

## quiz
```quiz
q: In bash, the same name exists as an alias, as a builtin and as a program in a PATH folder. Which one runs when you type the name, and why?
a: The alias. bash checks aliases first, then functions, then builtins, and searches the PATH folders last. It stops at the first kind that matches.
```

```quiz
q: Why does changing the working folder have to be done by the shell itself, and cannot be done by a separate program?
a: A separate program runs as its own process with its own working folder. It could change only that, and the change would end with it. The shell's folder can only be changed from inside the shell.
```

```quiz
q: A program file named `report` is in your working folder. Typing `report` gives "command not found", but `./report` runs it. Why?
a: A bare name is searched only in the folders listed in PATH, and the working folder is not in that list. `./report` contains a `/`, so bash takes it as a path and runs that file without searching.
```

```quiz
q: PATH is `/home/you/.local/bin:/usr/bin`. You save your own script named `wc` in `/home/you/.local/bin`. What happens when you type `wc`, and how do you still run the system's one?
a: Your script runs: bash searches the PATH folders from left to right and stops at the first match. The system's program still runs by its full path, `/usr/bin/wc`.
```

```quiz
q: bash answers a command with "command not found" and the exit code 127. What did bash try before it gave up?
a: It checked whether the first word was an alias, a function or a builtin, then looked in every folder of PATH for a program file with that name. Nothing matched, so bash itself reported the failure with code 127.
```

```quiz
q: In your terminal `cat` is an alias for another program. A script you run also uses `cat`. Which program runs inside the script?
a: The real `cat` from a PATH folder. Aliases are loaded only by the shell you type in; a script is read by a new shell that does not have them.
```

## mistakes
- Running a program in the working folder by its bare name. bash searches only `PATH` and says `command not found`. Type `./name`.
- Naming your own script after a system command and putting it in `~/.local/bin`. It is found first and hides the real one. Check a new name with `type` first: `not found` means it is free.
- Editing `~/.bashrc` and expecting open terminals to change. Each shell reads the file once, when it starts. Open a new terminal, or run `source ~/.bashrc`.
- Reading `command not found` as "not installed". It also appears for a misspelt name and for a program that is outside `PATH`. Check the spelling, then `type`.

## recap
- bash decides what the first word is in a fixed order: alias, function, builtin, then the folders of `PATH` from left to right.
- A bare name is searched only in `PATH`; a word with `/` is a path and is run without a search.
- A program file runs as a new process, and bash waits for it and keeps its exit code; aliases, functions and builtins run inside bash.
- `type` tells which kind a name is, and `command` skips aliases and functions.

## next
Next: processes, the running programs themselves: how they are numbered, who started whom, and what they do while they wait.
