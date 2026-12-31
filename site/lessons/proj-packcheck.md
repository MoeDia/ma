---
id: proj-packcheck
title: Project: the packing report
part: programming
order: 600
minutes: 26
needs: [bash-pipes-redirects]
---
## idea
Two lists: `need.txt` holds what the trip needs, one thing on each line, and `packing.txt` holds what is in the bag. Which needed things are missing? With three lines you can see it. With sixty you will overlook one. The problem is to compare two files line by line and to give an answer that both a person and another program can read.

You have every part: a loop, an `if`, the exit code of `grep -q`, and a pipe. The project is joining them, and one new piece makes the loop read a file.

```term read
a bash builtin that takes one line from stdin and puts it in a name: `read -r item`. It answers with code 0 when it got a line and 1 when the input has ended. `-r` keeps backslashes as they are.
```

`while COMMAND` runs its body again for as long as the command answers 0. So `while read -r item` takes line after line and stops by itself at the end of the input. The loop as a whole is one command with places of its own: a `< need.txt` after `done` joins the file to the stdin of the loop, and every `read` takes the next line from it.

A script whose output other programs will read keeps three habits:

- One line for each thing, always in the same shape. Here: the item, a colon, a space, then `packed` or `missing`.
- Nothing else on stdout: no headings, no decoration. A filter cannot tell them from data.
- An exit code that sums up: 0 when everything is packed, 1 when something is missing.

Do not type the whole script and then run it. Build it in pieces, and run after each piece, as you built pipelines one stage at a time. When something is wrong, it is in the few lines you added last.

## example
In `~/code/bash`, make both lists and try the loop at the prompt:

```bash
cd ~/code/bash
printf 'passport\ncharger\n' > packing.txt
printf 'passport\ncharger\numbrella\n' > need.txt
while read -r item
do
  echo "need: $item"
done < need.txt
```

```output
need: passport
need: charger
need: umbrella
```

After you type `do`, the prompt shows `>` until `done` closes the loop. The loop ran three times. The fourth `read` found the end of the file and answered 1, and `while` stopped.

Now the test for one item, and the case that surprises. Is `port` in the bag? Guess what this prints:

```bash
grep -q port packing.txt && echo "port: packed"
```

```output
port: packed
```

Nobody packed a port. `grep` looks for its pattern anywhere in a line, and `passport` holds the letters `port`. A report built on that test calls things packed that are not. Two options make the test exact:

```bash
grep -qxF port packing.txt || echo "port: missing"
```

```output
port: missing
```

`-x` is true only when the whole line fits, and `-F` takes the pattern as fixed text, so a dot in an item's name is a dot and not "any character".

## deeper
The data moves through the finished script like this:

```picture
 need.txt --> 0  while read -r item               one grep process
                   grep -qxF "$item" packing.txt  for each line
                   echo "$item: packed"  or  "$item: missing"
                              |
                              1 --> terminal, a file, or a pipe:
                                    ./report.sh | grep -c missing
                 exit code: 0 all packed, 1 something missing
```

Three things in the picture carry rules you know.

Place 0 belongs to the loop, and everything started inside the loop gets the same place 0, as every child gets its parent's places. If a command in the body reads its stdin, it eats the lines the next `read` was to get. Leave the file name off the `grep` and it does exactly that: a filter with no file reads stdin, here the rest of `need.txt`.

The `if` asks only "0 or not". `grep` has three answers: 0 found, 1 not found, 2 could not look. When `packing.txt` does not exist, every `grep` answers 2 and complains on stderr, and the script prints `missing` for every item. On the screen you see both. In `./report.sh | grep -c missing` you get a wrong count and the complaints pass by the pipe. A careful script tests `[ -f packing.txt ]` first.

The loop starts a new `grep` process for every line of `need.txt`. For sixty lines nobody notices. But the question "which lines of one file are not in the other" can also be put to one `grep`:

```bash
grep -vxFf packing.txt need.txt
```

`-f packing.txt` reads the patterns from a file, one per line; `-x` and `-F` are as before; `-v` keeps the lines that fit none. It prints `umbrella`. One process did what the loop does with many. Keep the loop when each item needs its own message or several steps, as here. Use the filter when the bare list is enough.

## exercise
Work in `~/code/bash`. Write `report.sh` with `nvim report.sh` in three pieces, and run it after each.

1. Piece 1: the shebang `#!/usr/bin/env bash`, then the loop of the example, reading `need.txt` and echoing each item. Save, `chmod +x report.sh`, run `./report.sh`: three lines.
2. Piece 2: replace the `echo` with an `if`: `item: packed` when `grep -qxF` finds the item in `packing.txt`, `item: missing` when not. Run it.
3. Piece 3: the exit code. Set `code=0` before the loop, set `code=1` where an item is missing, and end with `exit "$code"`. Run `./report.sh; echo "code $?"`.
4. Use it. Predict each answer first: `./report.sh | grep -c missing`, then `./report.sh | grep missing | cut -d: -f1`, then `./report.sh > report.txt` and `wc -l < report.txt`.
5. Predict: after `echo sandwich >> need.txt`, what does step 4's first command print? Which lines of the script must change?
6. Change one thing and predict: take the word `packing.txt` off the `grep` line and run the script. Then put it back.

```hint
The if sits between do and done and needs its own fi before done.
The < need.txt stays after done. For step 6: with no file name,
where does grep read from, and what is left for the next read?
```

```answer
report.sh after piece 3:

#!/usr/bin/env bash
code=0
while read -r item
do
  if grep -qxF "$item" packing.txt; then
    echo "$item: packed"
  else
    echo "$item: missing"
    code=1
  fi
done < need.txt
exit "$code"

./report.sh; echo "code $?"

passport: packed
charger: packed
umbrella: missing
code 1

4. 1, then umbrella, then 3. grep -c counted the lines that
   hold "missing". cut took the part before the colon: the
   fixed shape of the lines is what makes that possible. The
   third command printed nothing: the three lines went into
   report.txt.

5. 2. No line of the script changes. The list is data in a
   file, and the loop runs once for each line it finds there.

6. One line only:

   passport: missing

   read took "passport". grep had no file, so it read the
   loop's stdin, the other three lines of need.txt, and found
   no passport there: missing. The next read found the input
   used up, and the loop ended.
```

## quiz
```quiz
q: A bash script checks `if grep -q "$item" packing.txt` and the item is `port`. The file holds only the line `passport`. Which branch runs, and which two grep options make the test exact?
a: The "found" branch: grep looks for the pattern anywhere in a line, and `passport` holds `port`. `-x` demands that the whole line fits and `-F` takes the pattern as plain text: `grep -qxF "$item" packing.txt`.
```

```quiz
q: In bash, how does the loop `while read -r line; do ...; done < list.txt` know when to stop?
a: `read` takes one line from the loop's stdin each time and answers with code 0. At the end of the file it gets nothing and answers 1. `while` runs its body only as long as its command answers 0.
```

```quiz
q: Inside a `while read ... done < list.txt` loop, a command in the body reads its stdin. The loop ends after one turn. Why?
a: The body's commands get the loop's stdin, which is the file. The command read all the lines that were left, so the next `read` found the end of the input and answered 1.
```

```quiz
q: A script prints lines like `umbrella: missing`. Why does it matter that every line has the same shape and that nothing else is printed to stdout?
a: Other programs read the output through a pipe, and a filter treats every line alike. With one fixed shape, `grep missing` and `cut -d: -f1` work on all lines. A heading or a decorated line would be counted and cut as if it were data.
```

```quiz
q: A bash script runs `if grep -q word notes.txt`, and notes.txt does not exist. Which branch runs, and why is that misleading?
a: The `else` branch. grep answers 2, "could not look", and `if` only asks whether the code is 0. The script then acts as if the word were absent, when in truth nothing was searched. Test `[ -f notes.txt ]` first.
```

## mistakes
- Testing with `grep -q "$item"` alone. A short item is found inside a longer line and is reported as packed. Use `grep -qxF` for whole lines of plain text.
- Putting `< need.txt` after `while read -r item` in place of after `done`. Then only that one `read` is joined to the file, and it opens the file anew on every turn: the loop reads the first line for ever. The redirect belongs to the whole loop.
- Forgetting `fi` before `done`. bash reports a syntax error near `done`. Close every `if` inside the loop.
- Writing `[ grep -q ... ]`. The brackets are a command of their own, and `grep` becomes one of its words. `if` takes `grep` directly: it reads any command's exit code.
- Printing a heading such as `Report:` from the script. Every filter after it must then skip that line. Keep stdout to data.

## recap
- `while read -r name; do ...; done < file` runs the body once for each line of a file, and stops when `read` answers 1.
- `grep -q` answers by exit code alone; `-x` and `-F` make it compare whole lines as plain text.
- A script that prints one plain line for each thing, in a fixed shape, can be read by `grep`, `cut`, `sort` and `wc`.
- Give the script an exit code that sums up, so that an `if` or `&&` can use it.
- Build in pieces and run after each one.

## next
Next: functions and arguments, which let one script do the same job for any file you name.
