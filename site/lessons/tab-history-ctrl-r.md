---
id: tab-history-ctrl-r
title: Let the keys remember for you
part: system
order: 250
minutes: 22
needs: [how-a-command-runs]
---
## idea
Typing every name in full is slow, and one wrong letter gives `No such file or directory`. Yet most of what you type already exists somewhere: the name of a file is in a folder, the name of a program is in `PATH`, and the long command you need is one you ran yesterday. The problem is to make bash fetch what it already knows, so that you type only enough to say which one you mean.

```term completion
bash finishing a word you started. `Tab` asks for it. bash looks for every name that starts with the letters you typed, and writes as much as all of them share.
```

Which names it looks through depends on where the word stands. For the first word of a line, the candidates are commands: aliases, functions, builtins and every program in the folders of `PATH`, the four kinds you know. For a later word, they are the files and folders in your working folder, or under the path you have typed so far. After a `$`, they are variables.

With one match, the whole name appears, followed by a space, or by a `/` for a folder. With several, bash fills in the part they share and stops; a second `Tab` lists them. With none, nothing happens.

```term history
the list of commands you ran before. Each shell holds its list in memory, and a copy is kept in the file `~/.bash_history` so that it outlives the shell.
```

`Up` and `Down` walk through the list, one command at a time. `history 5` prints its last five lines. `Alt+.` writes the last word of the command before, which is often the file you want to use again.

On this PC the list holds 50000 commands, the `HISTSIZE` in `~/.bashrc`. Each command is added to the file as soon as it ends. Two rules keep the list clean: a command that you repeat removes its older copy, and a line that starts with a space is not kept at all.

```term fzf
a program that shows a list and narrows it as you type. On this PC it draws the history search.
```

`Ctrl+R` searches the history. A list of old commands opens under the prompt, the newest first. Type a few letters, from anywhere in the command, and the list narrows. `Up` and `Down` move the coloured line. `Enter` puts that command on your line without running it, so you can read or change it; a second `Enter` runs it. `Esc` gives up and leaves your line as it was.

## example
Two files whose names start alike, and what `Tab` does. `&&` runs the second command only if the first worked.

```keys
mkdir -p ~/tab-demo && cd ~/tab-demo Enter   a fresh folder
touch packing.txt packed.sh Enter           two empty files
ls pack Tab                                 nothing more: both names share only "pack"
Tab                                         bash lists the two names
i Tab                                       the line becomes ls packing.txt
Enter                                       prints packing.txt
```

```output
tab-demo $ ls pack
packed.sh    packing.txt
tab-demo $ ls packing.txt
packing.txt
```

The first `Tab` could add nothing, because after `pack` the names part ways. The letter `i` left one candidate, so the rest appeared.

Now the history, and its two rules. The fourth line starts with a space.

```bash
echo one
echo two
echo one
 echo secret
history 4
```

```output
one
two
one
secret
    3  ls packing.txt
    4  echo two
    5  echo one
    6  history 4
```

Your numbers differ. `echo one` ran twice and stands once, at the place of its last run: the repeat removed the older copy. `echo secret` ran, and the list does not hold it.

## deeper
Completion is the search of an earlier lesson, run for you. For the first word bash walks the folders of `PATH`, as it does to run a program, and collects every name that fits. That is why `pfe` and `Tab` gives `pfetch` in any folder, and why `ls pfe` and `Tab` gives nothing: as a later word, `pfe` is looked for among the files where you stand.

Its limit on this PC: bash completes commands, files and variables, and knows nothing about the options of programs. `Tab` after `ls --` does not list them. `--help` and `man` do.

The history has two homes, and they are not always the same:

```picture
 terminal A   list in memory --+
                               |  each command is added
 terminal B   list in memory --+  to the end, as it finishes
                               v
                      ~/.bash_history   (one plain text file)
                               |
                               |  read once, when a shell starts
                               v
 new terminal C   list in memory
```

Each shell adds its commands to the file at once, and reads the file only when it starts. So a command run in A is in the file, and a terminal opened afterwards knows it. Terminal B, already open, does not: its list in memory was filled before. It is the shape you met with the environment: a copy taken at the start, and no news afterwards.

The rule about repeats works on the list in memory. The file is only ever added to, so it can hold one command many times. `Ctrl+R` shows each command once all the same.

The search of `Ctrl+R` does not need the start of a command, or even neighbouring letters. The letters you type only have to appear in that order, so `mktab` finds `mkdir -p ~/tab-demo`. If something is already on your line when you press `Ctrl+R`, the search starts with it.

One consequence of the file being plain text: whatever you type as part of a command stays readable in it. A password given as a word on a command line is stored there. Start such a line with a space.

## exercise
1. Predict what `pfe` and `Tab` gives at an empty prompt, and what `ls pfe` and `Tab` gives. Try both. Clear the line with `Ctrl+C` each time.
2. Without typing it again, run the `touch` command of the example a second time, using `Ctrl+R`.
3. Find the `mkdir` command of the example the same way, change `tab-demo` to `tab-demo-2` in both places on the line, and run it.
4. Change one thing: keep this terminal, A, open. Open a second one, B, and run `echo from B` in it. Predict what `Up` shows in A. Then open a third terminal, C, and press `Up` there.

```hint
For step 1, ask where the word stands on the line. Ctrl+R puts the command on the line without running it, and the arrow keys move along the line before you press Enter. For step 4, think about when a shell reads the history file.
```

```answer
1. pfe Tab        the line becomes pfetch: as the first word, bash
                  looked through commands and found one that fits.
   ls pfe Tab     nothing. As a later word, pfe is looked for among
                  the files of the working folder, and none starts so.

2. Ctrl+R, type touch, Enter    the touch line is on your prompt
   Enter                        runs it

3. Ctrl+R, type mkdir, Enter    mkdir -p ~/tab-demo && cd ~/tab-demo
   Move with Left, type -2 after each tab-demo, then Enter.
   The prompt reads tab-demo-2 $

4. Up in A shows the last command of A, not echo from B. A filled its
   list when it started and has heard nothing since.
   Up in C shows echo from B: B added it to ~/.bash_history as it
   finished, and C read the file when it started.
```

## quiz
```quiz
q: In bash you type `ls pa` and press Tab. Nothing is added to the line. What are the two possible reasons, and how do you tell them apart?
a: Either no name in the folder starts with `pa`, or several do and they share nothing beyond `pa`. Press Tab a second time: bash lists the candidates if there are several, and shows nothing if there are none.
```

```quiz
q: In bash, a word completes with Tab when it is the first word of the line, but the same letters do not complete as the second word. Why?
a: The place decides where bash looks. For the first word it searches commands: aliases, functions, builtins and programs in PATH. For later words it searches the files and folders of the working folder.
```

```quiz
q: Two terminals are open. You run a command in the first. Pressing Up in the second does not show it, but a terminal opened afterwards does. Why?
a: Each shell keeps its history in memory and reads the history file only when it starts. The command was added to the file at once, so a new shell reads it; the shell that was already open never looks at the file again.
```

```quiz
q: On this PC, how do you run a command in bash so that it is not kept in the history, and when is that useful?
a: Start the line with a space. It is useful when the command holds something that should not stay readable in the plain text file `~/.bash_history`, such as a password.
```

```quiz
q: After pressing Ctrl+R on this PC and choosing an old command with Enter, the command does not run. Why is it built that way, and what runs it?
a: Enter only puts the command on the line, so that you can read it and change it first: an old command may no longer be what you want. A second Enter runs it.
```

## mistakes
- Typing a long file name by hand. One wrong letter gives `No such file or directory`. Type three letters and press `Tab`; if `Tab` adds nothing, the name is not what you think, and that is worth knowing before you run the command.
- Pressing `Enter` twice on a `Ctrl+R` match you have not read. The second press runs it, in the folder you are in now, not the one you were in then.
- Pressing `Up` forty times to find an old command. `Ctrl+R` and a few letters find it at once.
- Expecting `Tab` to complete a program's options. bash here completes commands, files and variables only. Read `--help` for the options.
- Typing a password as part of a command. It is saved in `~/.bash_history` as plain text. Start the line with a space, or let the program ask for it.

## recap
- `Tab` completes from names that exist: commands for the first word, files for later words; a second `Tab` lists the choices.
- The history is a list in each shell's memory, saved to `~/.bash_history` after every command and read when a shell starts.
- `Ctrl+R` searches the history with letters in order, and `Enter` puts the match on the line without running it.
- A repeated command is kept once, and a line that starts with a space is not kept.

## next
Next: the keys that move and cut inside the line itself, so that a command brought back from the history is quick to change.
