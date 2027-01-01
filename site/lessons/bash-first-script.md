---
id: bash-first-script
title: The terminal's orders in a file
part: programming
order: 10
minutes: 20
needs: [terminal-first-steps]
---
## idea
At the prompt, a command lives for one Enter. A job of five commands, done every morning, means typing five lines in the right order every morning. The problem is how to keep a set of commands, so that the work is typed once and run many times.

The answer is a text file. Every line you can type at the prompt can stand in a file instead, and bash can read the file as it reads your typing: one line, run it, the next line.

```term script
a text file of shell commands, run from the top line down.
```

Two small things appear in almost every script. `echo` prints the words after it. A line that starts with `#` is a comment: bash skips it, so it is a note for people.

A new file is only text. To start it like a program, by its name, it needs two things.

The first is the execute bit, the `x` from the lesson on permissions. A new file has `rw-` for you and no `x`, and `chmod +x` adds it. You saw the kernel refuse a file without it there.

The second is a first line that says which program can read the file.

```term shebang
the first line of a script, such as `#!/usr/bin/env bash`: the two characters `#!`, then the program that is to read the file.
```

When you run the file, the kernel looks at its first two bytes. `#!` means: this file is text for another program. The kernel starts the program named on that line and hands it the file's path. Here that is `/usr/bin/env`, which looks for `bash` along `PATH` and starts it. That bash reads your file.

You run the script as `./morning.sh`. The `./` means this folder. A bare `morning.sh` is looked for only in the folders of `PATH`, as you saw in the lesson on what happens when you press Enter, and `~/code/bash` is not one of them.

One fact explains most surprises with scripts. The bash that reads the file is a new process, started for this one run. It is not the bash of your prompt. It did not read `~/.bashrc`, so it has none of your aliases, and it has its own current folder.

## example
Open a terminal with `Super+Enter`. Make a practice folder and open a new file in the editor:

```bash
mkdir -p ~/code/bash && cd ~/code/bash
nvim morning.sh
```

Press `i` and type these lines. Then press Esc, type `:wq` and press Enter:

```bash
#!/usr/bin/env bash
# morning.sh: two orders, one file
echo "Good morning"
echo "Today the terminal works for me"
```

Guess what the first command below says, then run all three:

```bash
./morning.sh
chmod +x morning.sh
./morning.sh
```

```output
bash: ./morning.sh: Permission denied
Good morning
Today the terminal works for me
```

The first try failed: the file had no `x`, so the kernel refused to start it. After `chmod +x` the same line worked. The comment printed nothing. Each `echo` printed its words without the quotes.

Now the case that surprises. Write `go.sh` the same way, and give it the x bit:

```bash
#!/usr/bin/env bash
cd /tmp
pwd
```

```bash
chmod +x go.sh
./go.sh
pwd
```

```output
/tmp
/home/you/code/bash
```

Inside the script, `cd` worked: its `pwd` printed `/tmp`. Your prompt did not move. The script's bash was a separate process with its own current folder. It moved, printed and ended, and its folder ended with it.

The scripts that your keys call are made the same way. Look at the first line of one:

```bash
head -n 1 ~/.local/bin/clock
```

```output
#!/bin/bash
```

## deeper
This is what happens between Enter and the first line of output:

```picture
 you type ./morning.sh and press Enter

 bash (your prompt)      asks the kernel: run the file ./morning.sh
   |
 kernel                  x bit set?            no: Permission denied
   |                     first two bytes #! ?  yes: read the line
   v
 /usr/bin/env bash ./morning.sh     env finds bash along PATH
   |
   v
 bash ./morning.sh       a new process: reads the file line by line,
   |                     runs each line, ends with an exit code
   v
 bash (your prompt)      was waiting; draws the prompt again
```

The kernel does not know bash. It runs whatever the first line names and adds the file's path as the last word. You can see that with a program that is not a shell at all. A file whose first line is `#!/usr/bin/cat`, once it has the x bit, prints itself: the kernel ran `/usr/bin/cat` with the file's path, and that is what `cat` does with a path.

The picture also explains `bash morning.sh`. There you start bash yourself and give it the file as a word. The file is only read, never started, so it needs no `x` and its first line is skipped as a comment.

Two more rules of the new bash:

- A line that fails does not stop the script. bash prints the error and goes on to the next line, exactly as the prompt would if you typed the lines one by one.
- The script ends with the exit code of its last command. That is the number your prompt reads to colour the `$`: red after a failure, the accent colour otherwise.

A program made by a compiler starts with other bytes, not `#!`. The kernel loads such a file into memory and runs it directly. The lessons on C show how such a file is made.

## exercise
1. Predict first: what does `echo ls` print, the word `ls` or your files? Try it.
2. In `~/code/bash`, write `hello.sh` with four lines: the shebang, `echo "Good evening"`, `echo "In this folder:"`, and `ls`. Give it the x bit and run it. Then type `ls` at the prompt. The two lists look different: why?
3. Predict, then try: `chmod -x hello.sh`, then `./hello.sh`, then `bash hello.sh`. Which of the two runs? Put the bit back with `chmod +x hello.sh`.
4. Predict, then change one thing: make the first line `#!/usr/bin/cat` and run `./hello.sh`. What is on the screen? Put the first line back.

```hint
The first line is exactly #!/usr/bin/env bash, with no space or empty
line before the #. For step 2, ask which bash ran the ls of the
script, and whether it knows your aliases. For step 4, the kernel
runs the program named on the first line and gives it the file's path.
```

```answer
1. The word ls. echo prints its words; it never runs them.

2. hello.sh:

   #!/usr/bin/env bash
   echo "Good evening"
   echo "In this folder:"
   ls

   chmod +x hello.sh
   ./hello.sh

   Good evening
   In this folder:
   go.sh  hello.sh  morning.sh

   At the prompt, ls is an alias for eza, which draws the names in
   colour. The script's bash is a new process that never read
   ~/.bashrc, so it has no aliases: its ls is the plain program
   /usr/bin/ls.

3. ./hello.sh says: bash: ./hello.sh: Permission denied
   The kernel will not start a file without the x bit.
   bash hello.sh runs. bash is the program that is started, and it
   only reads hello.sh, which needs r and not x.

4. The screen shows the file itself:

   #!/usr/bin/cat
   echo "Good evening"
   echo "In this folder:"
   ls

   The kernel ran /usr/bin/cat ./hello.sh. cat prints the file it
   is given and runs nothing.
```

## quiz
```quiz
q: A bash script holds the line `cd /tmp`. You run the script from your home folder. Which folder is your prompt in afterwards, and why?
a: Still your home folder. A script is read by a new bash process with its own current folder. The `cd` moved that process, which then ended; the bash of your prompt never moved.
```

```quiz
q: On Linux you run a script with `./tidy.sh`. What does the kernel do with the script's first line, `#!/usr/bin/env bash`?
a: It sees the bytes `#!`, so it starts the program named after them, `/usr/bin/env`, with `bash` and the script's path as its words. `env` finds bash along PATH, and that bash reads the file.
```

```quiz
q: A script has no execute permission. Why does `./tidy.sh` fail with "Permission denied" while `bash tidy.sh` runs it?
a: `./tidy.sh` asks the kernel to start the file, and the kernel refuses a file without the `x` bit. In `bash tidy.sh` the program that is started is bash; the file is only read as text, which needs the read bit alone.
```

```quiz
q: At your prompt `ls` shows coloured names, because it is an alias. The same `ls` inside a bash script prints plain names. Why?
a: Aliases are set in `~/.bashrc`, which only the bash of your prompt read. The script is run by a new bash that did not read that file, so `ls` there is the plain program found along PATH.
```

```quiz
q: The second line of a five-line bash script fails with an error. What happens to lines three, four and five?
a: They run. bash prints the error and goes on with the next line, as it would if you typed the lines one by one at the prompt. The script's exit code is that of its last command.
```

```quiz
q: Why do you type `./hello.sh` and not `hello.sh` to run a script in the folder you are in?
a: A bare name is looked for only in the folders listed in PATH, and your current folder is not one of them, so bash says "command not found". `./` gives a path, this folder, and a path is not looked up.
```

## mistakes
- Forgetting `chmod +x`. The run ends with "Permission denied", because the kernel starts only files that carry the `x` bit. Give it once; the bit stays with the file.
- Typing `hello.sh` with no `./`. bash says "command not found", as the current folder is not in `PATH`. Type `./hello.sh`.
- A space or an empty line before `#!`. The kernel looks at the first two bytes only, so the shebang is then an ordinary comment. It must be the very start of the file.
- Writing a script to change folder for you. Its `cd` moves the script's own process and is forgotten when it ends. A thing that must change your prompt's bash belongs in `~/.bashrc.local`, as an alias or a function.
- Expecting your aliases inside a script. The script's bash never read `~/.bashrc`. Write the real program name, with its options, in the script.

## recap
- A script is a text file of commands; bash reads it from the top, one line at a time.
- `./name` asks the kernel to start the file: that needs the `x` bit, and a first line `#!` naming the program that reads it.
- A script runs in a new bash process: it has no aliases, and its `cd` does not move your prompt.
- A failed line does not stop a script, and the script's exit code is that of its last command.

## next
Next: why a project keeps its history, and what git gives you for keeping it.
