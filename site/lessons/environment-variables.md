---
id: environment-variables
title: What every program is told: the environment
part: system
order: 246
minutes: 24
needs: [jobs-and-signals]
---
## idea
A program needs facts about the place it runs in. Where is your home? Which editor do you like? Which language should messages be in, and in which folders are programs found? Handing all of that to every command as words on the line would be unbearable. The problem is how to tell every program the same background facts without typing them.

The answer builds on something you know: a new process starts as a copy of its parent.

```term variable
a name under which bash keeps a piece of text. `city=Kyoto` sets it, with no spaces around the `=`. `$city` gives the text back. `$?`, `$$` and `$PATH` are variables you have used.
```

```term environment
a list of `NAME=value` texts that every process carries. When a process starts a child, the child receives a copy of the list.
```

```term export
the bash command that puts a variable into the environment of the shell, so that children started from then on receive it. A variable that is not exported stays inside bash.
```

So a fact set once, high in the process tree, reaches everything started below it. That is inheritance, and it has one direction: down, at the moment of birth. A child gets a copy. What the child changes in its copy never travels back to the parent, and never sideways to another terminal.

Two programs show the list as a child sees it: `env` prints all of it, `printenv NAME` prints one value.

Some names every program understands. `HOME` is your home folder and `USER` your name. `PATH` is the search list from two lessons back. `LANG` is the language and the character rule, here `en_US.UTF-8`. `EDITOR` and `PAGER` name the programs to use when something needs you to edit or to scroll: here `nvim` and `less`.

Where do they come from on this PC? Two files in your home. `~/.bash_profile` is read once, by the shell that logs you in at start-up. `~/.bashrc` is read by every shell that opens in a terminal. The first also reads the second, and then starts Sway. Sway, every terminal and every program are descendants of that one shell, so they all carry what the two files exported.

One more form sets a variable for a single command: `NAME=value command`. The value goes into that child's copy and nowhere else.

## example
Set a variable and ask two ways. `echo` is a builtin: bash itself answers. `printenv` is a program: a child answers.

```bash
city=Kyoto
echo $city
printenv city
export city
printenv city
```

```output
Kyoto
Kyoto
```

Three commands asked, and only two lines came out. The first `printenv` printed nothing: the variable existed only inside bash, and the child was never given it. After `export`, the child received it.

Now start a child shell by typing `bash`, change the value there, and come back with `exit`.

```bash
bash
echo $city
city=Nara
echo $city
exit
echo $city
```

```output
Kyoto
Nara
exit
Kyoto
```

The second shell started with a copy that said Kyoto. It changed its copy to Nara. When it ended, its copy ended with it, and the first shell still says Kyoto.

Last, the case that surprises: a value that exists for one command only. `date` reads the variable `TZ` to learn which time zone to print.

```bash
date
TZ=UTC date
echo $TZ
```

```output
Thu Dec 31 08:09:23 AM +04 2026
Thu Dec 31 04:09:24 AM UTC 2026

```

The second `date` printed another zone's time, and the last line is empty: your shell never had a `TZ`. bash put it only into the copy handed to that one `date`. Your times differ.

## deeper
The road a variable travels on this PC:

```picture
 the shell that logs you in
   reads ~/.bash_profile and ~/.bashrc:   PATH  EDITOR  LANG ...
        |
        | copy
        v
      sway --copy--> foot --copy--> bash --copy--> date
                                     |
                                     | city=Kyoto, exported here
                                     +--copy--> printenv   sees city
      sway --copy--> firefox                    does not see city
```

A copy is made only when a process is born. That one rule explains the cases that puzzle people. A terminal that is already open does not notice a change to `~/.bashrc`: its shell read the file when it started. A second terminal does not know a variable you exported in the first: they are siblings, and nothing flows sideways. A program started from the launcher is a child of the desktop, not of your shell. To give every program a new value, put the `export` line in `~/.bash_profile` and log in again.

What is the environment, physically? A block of text placed in the memory of the new process, each entry ended by the byte 0. The kernel copies it and never reads it. A name means something only because programs agree to look for it. You can see the block a process was started with in the file `/proc/PID/environ`; `hexdump -C` shows the 00 bytes between the entries.

It is the same kind of thing as the working folder in the record of a process: a private entry, copied from the parent at birth, changed only from inside. That is also why `export` has to be a builtin.

Some names on this PC start with `XDG_`. They are agreed among desktop programs. `XDG_RUNTIME_DIR` is `/run/user/1000`, a folder kept in memory for small files that should not outlive your session; the scripts behind the rail keep their notes there. `XDG_CONFIG_HOME` would say where settings go. It is not set here, and programs then fall back to the agreed default, `~/.config`. An absent variable is an answer too.

The simple story ends here: not every `$name` is in the environment. `HISTSIZE` is set in `~/.bashrc` without `export`, so `echo $HISTSIZE` prints it and `printenv HISTSIZE` prints nothing. Only bash needs it.

## exercise
1. Predict what each prints, then run them: `echo $EDITOR`, `printenv EDITOR`, `echo $HISTSIZE`, `printenv HISTSIZE`.
2. Set `trip=Osaka` without exporting. Start a child with `bash`, run `echo $trip`, and `exit`. Predict the result first.
3. Now `export trip`, start `bash` again, and run `echo $trip`. Inside the child, run `export trip=Kobe`, then `exit`. Predict what `echo $trip` prints in the first shell.
4. Change one thing: open a second terminal with `Super+Enter` and run `printenv trip` there. Predict the result and say why.

```hint
Ask each time: which process holds this value, and was the process that answers born from it afterwards? echo is answered by the shell you type in. printenv is always a child.
```

```answer
1. echo $EDITOR        nvim
   printenv EDITOR     nvim     (exported in ~/.bashrc)
   echo $HISTSIZE      50000
   printenv HISTSIZE   nothing: set without export, it stays in bash

2. bash
   echo $trip          an empty line: the child shell was not given it
   exit

3. export trip
   bash
   echo $trip          Osaka: now the child received a copy
   export trip=Kobe
   exit
   echo $trip          Osaka: the child changed its own copy, which
                       ended with it. Nothing travels back up.

4. printenv trip       nothing. The new terminal was started by Sway,
   not by your shell. It is a sibling, and it carries only what the
   log-in shell exported long before trip existed.
```

## quiz
```quiz
q: In bash you type `name=value` and then start a program that looks for `name` in its environment. The program does not find it. What is missing, and why?
a: `export name`. A plain variable lives only inside bash. Only exported variables are in the environment, the list a child process receives a copy of.
```

```quiz
q: A script you run sets `PATH` to something else for its own needs. After it ends, is the `PATH` of your shell changed? Why?
a: No. The script ran as a child process with a copy of the environment. It changed its copy, and the copy ended with it. Nothing flows from a child back to its parent.
```

```quiz
q: You add an `export` line to `~/.bashrc`. A terminal that was already open does not have the new variable, but a newly opened one does. Why?
a: A shell reads `~/.bashrc` once, when it starts. The open terminal's shell had already read the old file. The new terminal started a new shell, which read the new one.
```

```quiz
q: After running `TZ=UTC date`, the command `echo $TZ` prints an empty line. Why is the variable not set?
a: The form `NAME=value command` puts the variable only into the environment of that one command. The shell's own variables are untouched.
```

```quiz
q: You export a variable in a terminal and then start a program from the desktop's launcher. The program does not see the variable. Why not?
a: The environment is inherited down the process tree at the moment a process starts. The launcher's programs are children of the desktop, not of your terminal's shell, so they never receive that shell's variables.
```

```quiz
q: Which command prints the value of one environment variable as a child process receives it?
a: `printenv NAME`. It is a separate program, so it shows exactly what was handed down, unlike `echo $NAME`, which the shell answers from its own variables.
```

## mistakes
- Putting spaces around the `=`. `city = Kyoto` makes bash look for a command named `city`, and it answers `command not found`. Write `city=Kyoto`.
- Writing the `$` when setting. `$city=Nara` first swaps in the old value and then tries to run `Kyoto=Nara` as a command. The `$` is only for reading.
- Forgetting `export` and wondering why a program ignores the setting. Check with `printenv NAME`: if it prints nothing, children do not get it.
- Setting `PATH=/some/folder`. That replaces the whole search list, and every program in that shell becomes `command not found`. The damage is in one process: open a new terminal. To add a folder, keep the old value, as the line in `~/.bash_profile` does.
- Expecting a change to reach programs that already run. Each has its copy from the moment it started. Start them again.

## recap
- Every process carries an environment, a list of `NAME=value` texts, and a child gets a copy of its parent's list when it starts.
- `export` puts a shell variable into that list; without it the variable stays inside bash.
- Copies flow down only: never back to the parent, never across to another terminal.
- `NAME=value command` sets a variable for that one command.
- On this PC the values come from `~/.bash_profile` and `~/.bashrc`, read by the shell that starts the desktop, so everything inherits them.

## next
Next: the keys that save typing, `Tab` and the history, the list of old commands whose length is the `HISTSIZE` you just met.
