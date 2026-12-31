---
id: bash-small-script
title: A small script that finds things
part: programming
order: 620
minutes: 24
needs: [bash-functions-args, fzf-fd-ripgrep]
---
## idea
At the prompt you find things by eye: `rg` shows the lines, `fd` shows the names, `fzf` lets you pick one, and you read the screen and decide what to type next. A script has no eyes. The problem is how a script takes a finder's answer and goes on with it: counts it, keeps it in a name, or chooses a path by it.

There are three joints, and you know two.

- The pipe hands a tool's lines to the next program: `rg -l red . | wc -l`.
- The exit code is a yes or a no: `if rg -q red .`.
- The third puts a tool's output into the line itself.

```term command substitution
`$(command)`: bash runs the command, takes what it printed on stdout, and writes that text in the place where the sign stands. `n=$(wc -l < file)` puts the count into `n`.
```

You used it once, in `tmp=$(mktemp)`. With it a name can hold the answer of a whole pipe, and a string can hold an answer in its middle: `"$f has $(wc -l < "$f") lines"`.

What each finder gives a script:

- `rg PATTERN PATH` prints the lines that fit. `-l` prints only the names of the files, `-c` the number of fitting lines, and `-q` nothing. It answers 0 when something was found and 1 when nothing was.
- `fd PATTERN PATH` prints one path on each line; `-e sh` chooses by ending. It answers 0 even when it finds nothing.
- `fzf` reads lines on its stdin, lets the person at the keyboard choose, and prints the chosen line. It answers 0 after Enter and 130 after Esc. A script with `fzf` in it stops and waits for you.

In a script, give `rg` and `fd` the folder to search, even when it is `.`, and start with the strict line of the last lesson.

## example
Make a small folder of its own, so that other files are not counted:

```bash
mkdir -p ~/code/bash/find && cd ~/code/bash/find
printf 'red\nblue\n' > a.txt
printf 'red\n' > b.txt
n=$(rg -l red . | wc -l)
echo "red is in $n files"
fd -e txt . | sort | while read -r f
do
  echo "$f has $(wc -l < "$f") lines"
done
```

```output
red is in 2 files
a.txt has 2 lines
b.txt has 1 lines
```

bash ran the pipe inside `$( )` first and wrote its answer, `2`, into the assignment. In the loop, `fd` printed two paths, the loop read them line by line as it read `need.txt` in the packing report, and each turn ran `wc` for one file.

Now the case that surprises. Run the same search twice, once alone and once through a pipe:

```bash
rg red .
rg red . | sort
```

```output
./a.txt
1:red

./b.txt
1:red
./a.txt:red
./b.txt:red
```

One command, two shapes. (The two files may come in either order.) Alone, `rg` grouped the lines under each file's name, in colour, with line numbers. In the pipe it wrote one plain line for each match, the file's name in front. `rg` looked at its place 1 before it wrote. The plain shape is what a pipe and `$( )` receive, and it is the one to plan for: every line stands alone, so `cut -d: -f1` or `sort` can work on it.

## deeper
The lesson on pipes said that a program does not know what its place 1 leads to. That is true of its work, and here is where the simple story ends: a program can ask the kernel one question about a place, namely whether it is a terminal. Many do. `rg`, `fd` and `eza` use colour and a layout for people when the answer is yes, and plain lines when it is no. Your scripts can ask too: the test `[ -t 1 ]` is true when place 1 is a terminal.

`rg` asks the same about place 0. With no path given, it searches the current folder, unless its stdin is a pipe or a file. Then it behaves as a filter and searches what arrives there. Inside a `while read ... done < list.txt` loop, a bare `rg word` would read the rest of the list, the trap you saw with `grep` in the packing report. A path, even `.`, settles the question.

Which joint fits which need:

```picture
 the script needs                 joint        example

 the lines, for another tool      a pipe       rg -l red . | wc -l
 the text, in a name or a line    $( )         n=$(rg -c red a.txt)
 a yes or a no                    exit code    if rg -q red .; then
 a choice made by a person        fzf, $( )    f=$(fd . | fzf)
```

In the last row, `fzf` draws its list on the terminal directly and writes only the chosen line to place 1. That is why you can see the list although place 1 leads into `$( )`.

The exit codes need care under `set -e`. An assignment takes the code of the command inside its `$( )`. So `n=$(rg -c green a.txt)` in a strict script ends the script when nothing is found: `rg` answers 1, the assignment fails, and `set -e` stops. And `rg -c` has a habit of its own. When no line fits, it prints nothing at all, not `0`. `n=$(rg -c green a.txt || echo 0)` handles both: `||` runs `echo 0` only after the failure, so `n` holds a number in every case.

Each tool decides what its codes mean. `fd` answers 0 with an empty list; `rg` answers 1. The section EXIT STATUS of a tool's `man` page says which, and `rg --help` and `fd --help` list the options.

## exercise
Work in `~/code/bash`. `packing.txt` holds passport and charger.

1. Predict: in the example, search for `blue` in place of `red`. What does the `echo` line print?
2. Write `seek.sh`. It starts with the strict line and the `die` function of the last lesson, with `seek:` in the message. It calls `die` unless there is exactly one argument. Then it keeps the argument in `word`, counts the lines of `packing.txt` that hold it with `rg -c` into `n`, and prints the word, a colon, a space and the count. `./seek.sh passport` prints `passport: 1`.
3. Predict, then run: `./seek.sh umbrella; echo "code $?"`.
4. Repair the script so that it prints `umbrella: 0`.
5. Write `pick.sh`: strict line, then `file=$(fd -e sh . ~/code/bash | sort | fzf) || exit 0`, then an `echo` that prints the file's path and its number of lines. Run it and choose a script with Enter.
6. Change one thing and predict: run `pick.sh` again and press Esc. Then take `|| exit 0` away, press Esc again, and print the code.

```hint
The script's own first argument is $1: word=$1. For step 3, think
of what rg -c prints and answers when no line fits, and what
set -e does with a failed assignment. In step 6, fzf answers 130
after Esc.
```

```answer
1. "blue is in 1 files". Only a.txt holds blue.

2. #!/usr/bin/env bash
   set -euo pipefail

   die() {
     echo "seek: $1" >&2
     exit 1
   }

   [ $# -eq 1 ] || die "give one word"
   word=$1
   n=$(rg -c "$word" packing.txt)
   echo "$word: $n"

   chmod +x seek.sh
   ./seek.sh passport

   passport: 1

3. Only "code 1". No line fits, so rg printed nothing and
   answered 1. The assignment took that code, and set -e ended
   the script before the echo.

4. n=$(rg -c "$word" packing.txt || echo 0)

   ./seek.sh umbrella

   umbrella: 0

5. #!/usr/bin/env bash
   set -euo pipefail

   file=$(fd -e sh . ~/code/bash | sort | fzf) || exit 0
   echo "$file has $(wc -l < "$file") lines"

   After Enter on funcs.sh, for example:

   /home/you/code/bash/funcs.sh has 13 lines

   Your number depends on what you wrote.

6. With || exit 0: Esc closes the list, nothing is printed, and
   the code is 0. fzf answered 130, the assignment failed, and
   || ran exit 0: leaving without a choice is not an error.
   Without it, set -e stops the script at the failed
   assignment, and echo "code $?" shows 130.
```

## quiz
```quiz
q: In bash, what does `n=$(rg -l red . | wc -l)` do, step by step?
a: bash first runs the pipe inside `$( )`: `rg -l` prints the names of the files that hold red, and `wc -l` counts those lines. bash takes the text that the pipe printed, the count, and writes it where the sign stood, so the assignment puts the number into `n`.
```

```quiz
q: `rg word .` typed at the prompt prints file names as headings with line numbers under them. The same command inside `$( )` or before a pipe gives plain lines of the form `file:text`. Why?
a: rg asks whether its stdout is a terminal. If it is, it uses colours and a grouped layout for a person to read. If it is a pipe or a file, it writes one plain line for each match, which other programs can cut and sort.
```

```quiz
q: A strict bash script (`set -e`) holds `n=$(rg -c word notes.txt)`, and the word is not in the file. What happens, and how do you get the number 0 in that case?
a: The script stops at that line. With no match `rg -c` prints nothing and answers 1; the assignment takes that code and `set -e` ends the script. `n=$(rg -c word notes.txt || echo 0)` prints 0 when rg fails, and the assignment succeeds.
```

```quiz
q: Why should a script write `rg word .` with the dot, and not a bare `rg word`?
a: With no path, rg decides by its stdin: at a terminal it searches the current folder, but when stdin is a pipe or a file it searches that input. In a loop fed by `< file`, or in a pipe, a bare rg would read the wrong thing. A path settles it.
```

```quiz
q: A script holds `file=$(fd . | fzf)`. The output of fzf goes into the name `file`, so how can the person still see the list and choose?
a: fzf draws its list on the terminal directly and reads the keys from there. Only the line that was chosen is written to its stdout, and that is the text `$( )` puts into `file`.
```

## mistakes
- Spaces round the `=` in `n = $(...)`. bash then runs a command called `n`. Write `n=$(...)`.
- Expecting `rg -c` to print 0. With no match it prints nothing and answers 1. Add `|| echo 0` inside the `$( )` when you need a number.
- Planning a script from what `rg` or `fd` shows at the prompt. In a pipe their output is plain. Pipe the command into `head` to see the shape a script will get.
- Leaving the quotes off `"$word"` or `"$file"`. A value with a space is split, and the search or the file name breaks.
- Treating Esc in `fzf` as a failure. A person who chooses nothing has made a choice. Catch it with `|| exit 0`.

## recap
- A script joins finders by a pipe (lines to the next tool), by `$( )` (text into a name or a line) and by the exit code (yes or no).
- `rg` answers 0 for found and 1 for nothing; `rg -c` prints nothing for no match; `fd` answers 0 either way.
- Programs can ask whether their stdout is a terminal, and many print a plainer shape into a pipe.
- Give `rg` and `fd` a path in scripts, quote every name, and decide what a "no" from each tool should mean.

## next
Next: `$( )` opened up, with its relatives: arithmetic, text fed to a command from the script itself, and commands that run in a shell of their own.
