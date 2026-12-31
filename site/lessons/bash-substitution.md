---
id: bash-substitution
title: A command inside a command
part: programming
order: 622
minutes: 27
needs: [bash-small-script]
---
## idea
A pipe joins the output of one command to the stdin of another. Many joins have another shape. The answer of a command is needed as a word in the middle of a line. A number must be worked out. Several lines of text must go into a command from the script itself. A program wants two file names where you have two commands. The problem is that a line of bash is only words, and each of these needs something put where a word goes.

bash solves all of them in the way it solved globs: it rewrites the line before the command starts. The lesson on stars and braces called that expansion. These are four more signs of the same kind:

- `$(command)`, command substitution. You used it in the last lesson. bash runs the command and writes its output into the line.
- `$((sum))`, arithmetic. bash works out the sum and writes the result: `$((7 * 6))` becomes `42`. Inside it, names are written without `$`, and only whole numbers exist.
- `<(command)`, process substitution. bash runs the command and writes into the line the name of a file from which its output can be read.

```term here-document
lines of text in a script that are fed to a command's stdin: `command << END`, then the lines, then `END` alone on a line. bash expands `$name` and `$( )` in the lines, unless the first `END` is written in quotes.
```

Three of the signs run a command, and that command needs a shell to run in. bash does not use itself for this.

```term subshell
a copy of the running bash, made as a child process. It starts with all the names, functions and the current folder of the original. What it changes ends with it.
```

You can ask for a subshell yourself with round brackets: `(cd /tmp; ls)` lists `/tmp`, and the shell that ran the line has not moved.

One rule from the lesson on the environment covers every subshell: a child gets a copy, and nothing travels back up. The only way out of a subshell is what it prints and its exit code.

## example
In `~/code/bash`, make the two lists as they should be now:

```bash
cd ~/code/bash
printf 'passport\ncharger\n' > packing.txt
printf 'passport\ncharger\numbrella\nsandwich\n' > need.txt
n=$(wc -l < need.txt)
echo "$n needed, $((n - $(wc -l < packing.txt))) missing"
(cd find; wc -l a.txt)
pwd
```

```output
4 needed, 2 missing
2 a.txt
/home/you/code/bash
```

In the second `echo`, a command substitution stands inside an arithmetic sign: bash worked from the inside out, 2 first, then 4 - 2. The round brackets ran `cd` and `wc` in a subshell, in the folder `find`, and `pwd` shows that your shell stayed where it was.

A here-document, typed at the prompt. The `>` appears until the line `END`:

```bash
city=Kyoto
cat << END
Trip to $city
packed: $(wc -l < packing.txt) of $n
END
```

```output
Trip to Kyoto
packed: 2 of 4
```

Process substitution. `diff` compares two files, and it wants two names. Here it gets two commands:

```bash
diff <(sort need.txt) <(sort packing.txt)
```

```output
3,4d2
< sandwich
< umbrella
```

`diff` marks with `<` the lines that only the first file has: lines 3 to 4 of the sorted need list are missing from the packing list. No sorted copy was written to the disk.

Now the case that surprises. Count the lines of `need.txt` in a loop:

```bash
count=0
cat need.txt | while read -r item
do
  count=$((count + 1))
done
echo "$count"
```

```output
0
```

The loop ran four times and counted to 4, in a subshell. Each side of a pipe runs in a subshell of its own, so the `count` that grew was a copy, and it ended with the loop. Your shell's `count` was never touched. Feed the loop with `done < need.txt` and no pipe, and the same lines print 4: a redirect makes no subshell.

## deeper
What bash does for `n=$(rg -l red . | wc -l)`:

```picture
 bash, running your script
   │ 1 makes a pipe and a subshell whose place 1 is the pipe
   ├── bash (subshell)
   │     ├── rg -l red .
   │     └── wc -l          writes "2" and a line end
   │ 2 reads the pipe until the subshell has ended
   │ 3 takes the line ends off the end of the text
   │ 4 writes the text into the line:     n=2
   v
 goes on with the next line
```

Step 3 is why `"$(pwd)/notes"` has no line end in its middle. Step 4 is an ordinary expansion, so the result is treated like the value of a name. Unquoted, it is split into words at spaces and line ends: `echo $(cat packing.txt)` prints `passport charger` on one line. In double quotes it stays whole, line ends and all. Quote `"$( )"` as you quote `"$name"`.

Where subshells are made:

```picture
 runs in a subshell                runs in the shell itself

 $( command )                      a line of the script
 ( commands )                      a function
 each side of  a | b               a loop fed by  done < file
 <( command )                      { commands; }
```

A subshell differs from a program you start. A program receives only the exported names, as the lesson on the environment showed. A subshell is bash copying itself, so it has every name and every function, exported or not. In both cases nothing comes back.

`<(sort need.txt)` becomes a word such as `/dev/fd/63`; `echo <(true)` shows it. That is a name in the folder of open places you looked at in the lesson on pipes. bash made a pipe, started `sort` in a subshell with its place 1 on the pipe, and gave `diff` the name under which the other end can be opened. `diff` reads it as a file. Such a name can be read once, from start to end, since a pipe keeps nothing.

Arithmetic is whole numbers only, of 64 bits. `$((7 / 2))` is 3, like `//` in Python, `%` gives the rest, and `$((1.5 + 1))` is a syntax error. For sums with fractions, use `awk` or Python.

A here-document is a redirect whose source is the script itself: bash hands the lines to the command's place 0. With `<< 'END'` in quotes, the lines go through as they are, which is the form for text that holds `$` signs.

## exercise
Work in `~/code/bash`, with the two lists of the example.

1. Predict both, then run: `echo "$(echo one; echo two)"` and the same without the double quotes.
2. Predict, then run: `n=3`, then `echo "$((n + 1)) $((n * n)) $((17 / 5))"`, then `echo "$n"`.
3. Write `count.sh`. It starts with the strict line. It puts the number of lines of `need.txt` into `total`, with `wc`. It counts in `packed` how many lines of `need.txt` are whole lines of `packing.txt`, with a `while read` loop and `grep -qxF`. Then one `cat` with a here-document prints three lines: `needed: 4`, `packed: 2`, `missing: 2`.
4. Change one thing and predict the three lines: feed the loop with `cat need.txt |` in front of `while`, in place of `< need.txt` after `done`. Then put it back.
5. Predict, then run: `x=1; (x=2; echo "in $x"); echo "out $x"`.
6. Run `echo <(sort need.txt)`. What is the word, and why can `diff` read from it?

```hint
total=$(wc -l < need.txt) gives the bare number. The running count
is packed=$((packed + 1)), inside an if. For step 4, ask in which
process the loop runs, and which process runs the cat with the
here-document.
```

```answer
1. Quoted: two lines, one and two. Unquoted: one line, "one
   two". The line end between them was treated as a place to
   split words, and echo joined its words with a space.

2. 4 9 3, then 3. 17 / 5 is 3 because only whole numbers exist.
   Working out a sum does not change n; only an assignment does.

3. count.sh:

#!/usr/bin/env bash
set -euo pipefail

total=$(wc -l < need.txt)
packed=0
while read -r item
do
  if grep -qxF "$item" packing.txt; then
    packed=$((packed + 1))
  fi
done < need.txt

cat << END
needed: $total
packed: $packed
missing: $((total - packed))
END

   The closing END stands at the very start of its line.

4. needed: 4
   packed: 0
   missing: 4

   The loop is now one side of a pipe, so it ran in a subshell.
   Its packed reached 2 and ended with it. The script's own
   packed is still 0 when the here-document is expanded.

5. in 2, then out 1. The brackets made a subshell with a copy
   of x. The copy was changed and ended.

6. /dev/fd/63, or a name like it. It is the name of an open
   place that leads to a pipe; sort writes into the other end.
   diff opens the name as it would open any file.
```

## quiz
```quiz
q: In bash, a variable is set to 0, then `cat list.txt | while read -r line; do count=$((count + 1)); done` runs over five lines. What does `echo "$count"` print afterwards, and why?
a: 0. Each side of a pipe runs in a subshell, a copy of the shell. The loop counted to 5 in the copy's `count`, and the copy ended with the pipe. Feeding the loop with `done < list.txt` keeps it in the shell itself, and the count is 5.
```

```quiz
q: Why does `(cd /tmp; ls)` leave your shell in the folder it was in, while `cd /tmp; ls` moves it?
a: Round brackets run their commands in a subshell, a child process that starts as a copy of the shell. The `cd` changes the current folder of that child only, and the child ends at the closing bracket.
```

```quiz
q: A file holds three lines. What is the difference between `echo $(cat file)` and `echo "$(cat file)"`?
a: Unquoted, the output is split into words at spaces and line ends, and `echo` prints the words on one line with spaces between. In double quotes the text stays one word with its line ends inside, so three lines are printed.
```

```quiz
q: What does bash put on the command line in place of `<(sort a.txt)`, and what kind of program needs that?
a: A file name such as `/dev/fd/63`, which leads to a pipe that `sort` writes into. It serves programs that want file names as arguments and cannot take two inputs from one stdin, such as `diff <(sort a.txt) <(sort b.txt)`.
```

```quiz
q: In bash, what do `$((7 / 2))` and `$((1.5 * 2))` give?
a: The first gives 3: bash arithmetic knows only whole numbers and drops the rest of a division. The second is a syntax error for the same reason. For fractions, use awk or Python.
```

```quiz
q: A script holds `cat << 'END'`, then the line `cost: $5`, then `END`. What is printed, and what would change without the quotes round the first END?
a: `cost: $5`, exactly as written: a quoted end word switches expansion off in the lines. Without the quotes bash expands `$5`, the script's fifth argument, which is usually empty, and prints `cost: `.
```

## mistakes
- Setting a name inside a subshell and reading it outside: in `( )`, in `$( )`, or in a loop on the right of a pipe. The change is lost with the copy. Let the subshell print its result and catch it with `$( )`, or feed the loop with `< file`.
- Leaving `$( )` unquoted. Output with spaces or several lines is split into words. Write `"$( )"` unless you want the words.
- Writing spaces as in `$ (date)` or `< (sort f)`. The signs are `$(` and `<(` with nothing between. With a space bash reports a syntax error near `(`.
- Indenting the closing `END` of a here-document. bash looks for a line that holds the end word and nothing else; an indented one is taken as text, and the document runs on to the end of the file.
- Doing sums with fractions in `$(( ))`. Only whole numbers exist there. Use `awk` or Python.

## recap
- `$( )`, `$(( ))` and `<( )` are expansions: bash replaces them with text, a number or a file name before the command starts.
- A subshell is a copy of the shell in a child process: `$( )`, `( )`, `<( )` and each side of a pipe run in one, and none of their changes come back.
- Quote `"$( )"` to keep the output whole; the line ends at its end are always removed.
- A here-document feeds lines of the script to a command's stdin; quote the end word to switch expansion off.
- Bash arithmetic is whole numbers only.

## next
Next: least privilege, the habit of giving a script, a program or a key only the access its job needs.
