---
id: terminal-first-steps
title: The terminal opens
part: system
order: 180
minutes: 20
needs: [six-keys]
---
## idea
So far every order went through a key that was bound in advance: `Super+D`, `Super+S`. A key can do only the one thing it was bound to. The terminal removes that limit. You write the order as a line of words, so you can ask for anything any program can do.

`Super+Enter` opens one. Two programs are at work in it, and the difference matters from the first day.

```term terminal
a window that shows text and passes on what you type; on this PC it is foot. It runs no commands itself
```

```term shell
the program inside the terminal that reads each line you type and runs it; here it is bash
```

```term prompt
the text the shell prints when it is ready for your next line
```

The prompt here is short: the name of the folder you are in, in the accent colour taken from your wallpaper, then `$`. Your home folder shows as `~`. The `$` has the accent colour too when the last command went well, and is red when it failed. You type after it and press `Enter`.

```term command
one line for the shell: the name of a program first, then the words it is given, with spaces between
```

```term option
a word in a command that starts with - and changes how the program works, such as -a
```

The shell works in a loop: it prints the prompt, reads your line, runs it, waits until the program ends, and prints the prompt again. While a program runs there is no prompt.

Three commands find your way. `pwd` prints the folder you are in. `ls` lists what it holds, folders first. `cd` and a folder's name moves into it; `cd` alone takes you home. Big and small letters differ: `LS` is not `ls`.

A few keys belong to foot, not to the shell:

```keys
Ctrl+Shift+C    copy the text you marked with the mouse
Ctrl+Shift+V    paste
Ctrl+=          bigger text; Ctrl+- smaller; Ctrl+0 back to normal
Ctrl+Shift+N    a second terminal
```

The mouse wheel scrolls back through what has gone past. `Ctrl+C` does not copy here: it stops the program that is running.

## example
Open a terminal with `Super+Enter` and type each line after the `$`, then `Enter`:

```output
~ $ pwd
/home/you
~ $ ls
Documents  Downloads  Music  Pictures  Videos
~ $ cd Pictures
Pictures $ ls
Screenshots  Wallpapers
Pictures $ cd
~ $ LS
bash: LS: command not found
~ $
```

`pwd` answered with the full name of your home. `ls` listed it. `cd Pictures` printed nothing, and that is normal: a command that has nothing to report stays silent. The proof that it worked is the prompt, which now starts with `Pictures`. `cd` alone went home. `LS` failed, because no program has that name, and the `$` after it is red.

Notice who spoke in the last answer: `bash:`. The shell itself reported that it found nothing to run.

Now the case that surprises. `sleep 5` is a program that waits five seconds and ends. Start it, and while it waits, type `pwd` and press `Enter`:

```output
~ $ sleep 5
pwd
~ $ pwd
/home/you
```

Your letters showed at once, yet nothing answered. The shell was in the waiting step of its loop, so nobody was reading. The line was kept. When `sleep` ended, bash printed its prompt, found the line waiting, and ran it. A terminal that seems dead is usually a shell waiting for a program.

## deeper
foot and bash are joined by a line that carries letters both ways:

```picture
 keyboard --> Sway --> foot  <===== the line =====>  bash
                       draws the letters,            reads a line,
                       scrolls, copies,              starts the program,
                       changes the text size         waits, prompts again
                                                       |
                                                       +-- pwd, ls, sleep
```

It is the same division as on the desktop. Sway receives every key first, keeps the `Super` chords for itself and passes the rest to the window in front. foot does that again one step down: it keeps its own chords, such as `Ctrl+Shift+C`, and sends every other key along the line. The shell never learns that you made the text bigger.

The line has a name, and you can ask for it. `tty` prints it, and `ps` lists the programs that are using it:

```bash
tty
ps
```

```output
/dev/pts/1
  PID TTY          TIME CMD
15003 pts/1    00:00:00 bash
15037 pts/1    00:00:00 ps
```

Your numbers will differ. Two programs were on the line at that moment: bash, and `ps` itself, which bash had started and was waiting for. foot is not in the list, because it sits at the other end. The first column is the number the system gives every running program.

Open a second terminal and run `tty` there: it prints another name. Each terminal has its own line and its own bash. A `cd` in one moves only that shell.

`Ctrl+C` travels down the line like any key. The system, which keeps the line, does not hand that one to a program as a letter. It tells the program that is running in front to stop. bash is only waiting, so bash stays and prints a new prompt. This is why copy needs `Shift` in a terminal: `Ctrl+C` was already taken.

One limit of the picture: a few commands, `cd` among them, are not programs that bash starts. bash does them itself. A later lesson shows how to tell which is which.

## exercise
1. Go into `Downloads`, print where you are, and come home.
2. Predict: you run `sleep 30` and press `Ctrl+C` after a few seconds. What comes back, and what colour is the `$`? Try it.
3. Type `nothinghere` and press `Enter`. Read who answers. Then run `pwd` and watch the `$`.
4. Predict, then try: open a second terminal with `Super+Enter`. In the first, run `cd Pictures`. In the second, run `pwd`. What does it print?
5. Change one thing: in the first terminal press `Ctrl+=` twice. Does the second terminal change? Press `Ctrl+0`.

```hint
The key that stops a program is the one that copies in other places. For step 4, count the shells: how many are there, and which one did you tell to move?
```

```answer
1. cd Downloads     the prompt reads Downloads $
   pwd              /home/you/Downloads
   cd               the prompt reads ~ $

2. The prompt comes back at once, with ^C printed where you pressed
   the keys. The $ is red: sleep did not finish its job, it was
   stopped, and a stopped program counts as failed.

3. bash: nothinghere: command not found
   bash answers, because it found no program of that name. The next
   $ is red. After pwd it has its colour back: the colour tells only
   about the last command.

4. /home/you
   There are two shells, one in each terminal, and each has its own
   folder. cd moved the first one only.

5. No. The text size belongs to that foot window; it is one of the
   keys foot keeps for itself. Ctrl+0 puts it back.
```

## quiz
```quiz
q: A terminal window on this PC involves two programs, foot and bash. What does each of them do?
a: foot is the terminal: it draws the text, scrolls, copies, and passes your keys on. bash is the shell inside it: it prints the prompt, reads the line you typed, runs it, waits, and prints the prompt again.
```

```quiz
q: The $ of the bash prompt on this PC is red. What does that tell you, and when does it change back?
a: The command before it failed, or was stopped. The colour speaks only about the last command, so it takes the accent colour again after the next command that goes well.
```

```quiz
q: While `sleep 30` runs in a terminal, you type `pwd` and press Enter. Nothing answers until sleep ends, and then pwd runs. Why?
a: The shell runs one command at a time and waits for it to end before it reads again. The typed line is kept on the line between terminal and shell, and bash reads it as soon as it is back at the prompt.
```

```quiz
q: Why is copy Ctrl+Shift+C in the terminal and not Ctrl+C as in other programs?
a: In a terminal `Ctrl+C` already has a job: it stops the program that is running. The terminal keeps the chord with `Shift` for itself and passes plain `Ctrl+C` down to the shell's side.
```

```quiz
q: Two terminals are open, both in the home folder. In the first you run `cd Pictures`. What does `pwd` print in the second, and why?
a: The home folder, such as `/home/you`. Each terminal has its own shell, and each shell has its own current folder. `cd` moved only the shell it was typed into.
```

```quiz
q: In bash, what does `cd` do with nothing after it?
a: It takes you back to your home folder, from anywhere.
```

## mistakes
- Pressing `Ctrl+C` to copy. It stops the running program. Mark the text and press `Ctrl+Shift+C`.
- Typing the `$` you saw in an example. The shell reads it as the name of a program and answers `bash: $: command not found`. Type only what follows it.
- Typing `Cd` or `LS`. Big and small letters differ, and bash finds no such program. Commands are in small letters.
- Typing into a terminal with no prompt and thinking it is broken. A program is still running, and the shell is waiting for it. Wait, or stop it with `Ctrl+C`.
- Expecting an answer from every command. Many print nothing when all went well. Look at the prompt: its folder and the colour of the `$`.

## recap
- The terminal, foot, shows text and passes keys; the shell inside it, bash, reads your line and runs it.
- A command is a program's name followed by words; the shell runs it, waits, and prompts again.
- The prompt shows the folder you are in, and a red `$` means the last command failed.
- `pwd` says where you are, `ls` lists it, `cd` moves, and `cd` alone goes home.
- `Ctrl+C` stops the running program; copy and paste are `Ctrl+Shift+C` and `Ctrl+Shift+V`.

## next
Next you learn how a path names any place on this PC, from the very top of the tree down to your own files.
