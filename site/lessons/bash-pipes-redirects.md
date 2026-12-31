---
id: bash-pipes-redirects
title: Pass the answer along
part: programming
order: 590
minutes: 22
needs: [bash-loops, copy-move-remove]
---
## idea
Small programs do one job each: `sort` sorts lines, `head` keeps the first few, `wc` counts. Alone, each is a small thing. The problem is how to join them, so that one's answer becomes the next one's question, without any of them knowing about the others.

The answer is that every program is started with three places already open, and it only ever talks to those.

```term stdin
standard input, place number 0: where a program reads from. At the prompt it is your keyboard.
```

```term stdout
standard output, place number 1: where a program writes its answer. At the prompt it is the terminal.
```

```term stderr
standard error, place number 2: where a program writes its complaints. At the prompt it is the terminal too, which is why answers and errors look alike on the screen.
```

A program does not know what is on the other end of a place. It writes to number 1, and whatever was put there receives it. So the shell can change the places before the program starts, and the program works the same.

```term redirect
a sign that joins one of a command's places to a file: `a > f` sends a's stdout into f, replacing what f held; `a >> f` adds to the end of f; `a < f` makes a read f as its stdin; `a 2> f` sends its stderr into f.
```

```term pipe
`a | b`: a's stdout is joined to b's stdin, so what a prints is what b reads. Both run at the same time.
```

`head -n 1` keeps the first line of what it reads, so `sort trip.txt | head -n 1` shows the first name in alphabetical order. No file is made between them.

One rule follows from the shell doing its work first: a file named after `>` is emptied before the program runs. `sort f > f` empties `f`, and then `sort` reads nothing.

## example
In `~/code/bash`, type:

```bash
cd ~/code/bash
echo "Kyoto" > trip.txt
echo "Osaka" >> trip.txt
echo "Kobe" >> trip.txt
sort trip.txt | head -n 1
wc -l < trip.txt
```

```output
Kobe
3
```

`>` made `trip.txt` new with one line, and each `>>` added one more. `sort` wrote three sorted lines into the pipe, and `head` kept the first. `wc -l` counted the lines it read from its stdin; it never saw the name `trip.txt`, so it printed only the number.

Now the case that surprises. Ask `ls` for one file that is there and one that is not, and send the answer to a file:

```bash
ls trip.txt nothing.txt > found.txt
cat found.txt
```

```output
ls: cannot access 'nothing.txt': No such file or directory
trip.txt
```

The complaint still reached the screen, though you sent the output to a file. `>` moves only place 1. The complaint went to place 2, which still points at the terminal. `found.txt` holds only the real answer, `trip.txt`. That is the reason there are two places for writing: a file or a pipe full of answers stays clean, and you still see what went wrong.

## deeper
Inside the system a place is a small number called a file descriptor, and each process has its own table of them. Every running program has a folder that shows its table. `/proc/self/fd` is that folder for whichever program looks at it:

```bash
ls -l /proc/self/fd
ls -l /proc/self/fd | cat
```

Read the ends of the lines. The first command shows 0, 1 and 2 all pointing at something like `/dev/pts/0`: that file is your terminal window. In the second, number 1 points at `pipe:[...]` instead. (Number 3 is `ls` itself, reading the folder.) Nothing else changed, and `ls` did not choose it. bash made the pipe, started both programs, and gave each one an end:

```picture
 at the prompt              sort trip.txt | head -n 1

 0 <-- keyboard             sort                    head
 1 --> terminal             0 <-- keyboard
 2 --> terminal             1 --> pipe ==========>  0 <-- pipe
                            2 --> terminal          1 --> terminal
                                                    2 --> terminal
```

A pipe is a small buffer in memory, kept by the kernel: about 64 KB on this PC. When it is full, the writer is made to wait until the reader takes some. When the reader ends, the writer is told to stop. This is why `yes | head -n 2` prints two lines and ends, though `yes` alone prints `y` for ever: `head` took two lines and left, and the kernel stopped `yes`.

It also explains the order of the rule in the idea. To set up `> f`, bash opens `f` for writing, and opening a file that way cuts it to nothing. That happens while bash prepares the command, before `sort` exists.

`2> errors.txt` is the same redirect as `>`, with the number of the place written in front; `>` alone is short for `1>`. Together with the exit code you already know, a program reports in three ways: its answer on place 1, its complaints on place 2, and a number that says whether it worked.

## exercise
Work in `~/code/bash`. Your `packing.txt` holds two lines, passport and charger.

1. Predict first: after `echo "one" > test.txt`, then `echo "two" >> test.txt`, then `echo "three" > test.txt`, what does `cat test.txt` show? Try it, then `rm test.txt`.
2. Write `pipe-count.sh` with three commands: sort `packing.txt` and keep its first line in `first.txt`; print `first.txt`; print how many lines `packing.txt` has, using `<`. Run it.
3. Predict, then change it: with `tail -n 1` in place of `head -n 1`, which word does `first.txt` hold?
4. Run `ls packing.txt nothing.txt > out.txt 2> err.txt`. Before you look: what is on the screen, and what is in each file?

```hint
The last > throws away everything before it. For the script, the first line is a pipe whose end goes into a file: sort ... | head ... > first.txt. In step 4, count the places: where do 1 and 2 point now?
```

```answer
1. Only "three". The second > replaced the whole file, both lines.

2. pipe-count.sh:

   #!/usr/bin/env bash
   sort packing.txt | head -n 1 > first.txt
   cat first.txt
   wc -l < packing.txt

   chmod +x pipe-count.sh
   ./pipe-count.sh

   charger
   2

   In the first line the > belongs to head, the last program of the
   pipe: it is head's place 1 that points at the file.

3. passport. Sorted, charger comes first and passport last; tail keeps
   the last line, and > replaced the old content of first.txt.

4. Nothing is on the screen: both writing places point at files.
   out.txt holds packing.txt. err.txt holds
   ls: cannot access 'nothing.txt': No such file or directory
```

## quiz
```quiz
q: In bash, what is the difference between `a > f` and `a >> f`?
a: `>` empties the file f first and writes a's output into it; `>>` keeps what f holds and adds the output at the end.
```

```quiz
q: In bash you run `sort list.txt > list.txt` to sort a file in place. What does the file hold afterwards, and why?
a: Nothing. bash opens the file for writing, which empties it, before `sort` starts; `sort` then reads an empty file. Write to a new file and `mv` it over the old one.
```

```quiz
q: A command's output is sent to a file with `>`, but an error message still shows on the screen. Why?
a: `>` moves only standard output, place 1. Errors are written to standard error, place 2, which still points at the terminal. `2>` moves that one.
```

```quiz
q: `ls nothing.txt | wc -l` prints the error and then 0. Why 0, when a line of text came out of ls?
a: The line was an error, written to stderr. The pipe carries only stdout, which was empty, so `wc` counted no lines.
```

```quiz
q: How does a program such as `sort` know whether it is writing to the screen, a file or a pipe?
a: It does not need to know. It writes to its place number 1; the shell decided what that place leads to before the program started.
```

```quiz
q: Why does `yes | head -n 3` end, when `yes` alone never stops?
a: `head` reads three lines and ends. A pipe with no reader is closed, and the kernel stops the program that still writes to it.
```

## mistakes
- Using `>` when you meant `>>`. The older lines are gone at once, with no question asked, because opening the file for `>` empties it. Use `>>` to add.
- Writing into the file you read, as in `sort f > f`. The file is emptied before the program reads it. Write to a new file, then `mv` it over the old one: `sort f > f.new && mv f.new f`.
- Expecting a pipe to carry errors. Only stdout goes into the pipe; stderr still shows on the screen. `a 2>&1 | b` sends both, by pointing place 2 at wherever place 1 points.
- Giving a file name to a program and then wondering why its output differs from the `<` form. `wc -l f` prints `3 f`; `wc -l < f` prints `3`, as it never learned the name.

## recap
- Every program starts with three places: 0 to read from, 1 for answers, 2 for complaints.
- The shell joins those places to files (`<`, `>`, `>>`, `2>`) or to another program (`|`) before the program starts; the program never knows.
- `>` empties the file first. `>>` adds to it.
- A pipe carries stdout only, the two programs run together, and when the reader leaves, the writer is stopped.

## next
Next: a small project that builds a packing report with a script, where the pipe and the redirect do the joining.
