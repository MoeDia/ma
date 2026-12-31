---
id: bash-if-test
title: If the test says yes
part: programming
order: 570
minutes: 22
needs: [bash-exit-codes]
---
## idea
`&&` and `||` act on an exit code, but the last lesson ended with their limit: `A && B || C` is not "if A then B, else C", because C also runs when B fails. A script needs a real choice between two blocks of commands, where the second block depends on the question alone. The problem is how to write that in a language whose only yes and no are exit codes.

bash answers with a keyword that runs a command and looks at its code.

```term if
`if COMMAND; then ... else ... fi` runs the command. If its exit code is 0, the lines after `then` run. If not, the lines after `else` run, when there are any. `fi` closes it. `elif COMMAND; then` adds a further question in between.
```

Any command can stand after `if`. `if grep -q passport packing.txt; then` is complete as it is. There is no special kind of value for true and false, as in Python. There is only: did this command give 0?

Most questions are not about a word in a file, though. Is this name a file? Is this number larger than that one? For those, one small command exists whose only job is to answer with a code.

```term [
a command, also called `test`. It reads its words as a question and gives 0 for yes and 1 for no. It prints nothing. Its last word must be `]`.
```

The common questions:

- `[ -f NAME ]` is yes for an existing file, `[ -d NAME ]` for a folder, `[ -e NAME ]` for either.
- `[ -z "$text" ]` is yes for an empty text, `[ -n "$text" ]` for one that is not empty.
- `[ "$a" = "$b" ]` is yes when two texts are the same, `!=` when they differ.
- `[ "$a" -eq "$b" ]` compares two whole numbers; so do `-ne`, `-lt`, `-le`, `-gt` and `-ge`: not equal, less than, less or equal, greater than, greater or equal.
- `!` as the first word turns the answer round: `[ ! -f NAME ]`.

Because `[` is a command, the rules for commands apply to it. Its words are separated by spaces, so `[-f x]` is no test at all. And bash expands and splits its line before `[` starts, so every variable inside it stands in double quotes.

## example
In `~/code/bash`, with `packing.txt` from the last lesson:

```bash
cd ~/code/bash
if grep -q passport packing.txt; then echo "packed"; else echo "missing"; fi
[ -f packing.txt ]
echo $?
[ -d packing.txt ]
echo $?
n=3
if [ "$n" -gt 2 ]; then echo "big"; else echo "small"; fi
type [
```

```output
packed
0
1
big
[ is a shell builtin
```

The first line used `grep` itself as the question. The two bare tests printed nothing, and their codes say yes, it is a file, and no, it is not a folder. `if` did nothing new with `[`: it ran a command and read its code. `type` confirms that `[` is a command, one that bash carries inside itself for speed.

Now the case that surprises. A variable that is empty, perhaps from a typing mistake, and a test without quotes. Predict both codes:

```bash
file=""
[ -f $file ]
echo $?
[ -f "$file" ]
echo $?
```

```output
0
1
```

The first test says yes: a file with no name exists. It does not, of course. Without quotes the empty value vanished from the line, and `[` received only two words, `-f` and `]`. With one word to judge, `[` asks whether that word is an empty text, and `-f` is not empty. With quotes, `[` received an empty word after `-f`, looked for a file of that name, and said no.

## deeper
`if` and `[` are two separate things that meet only in the exit code:

```picture
 if [ "$n" -gt 2 ]; then echo "big"; else echo "small"; fi

 1 bash expands the line          [ 3 -gt 2 ]
 2 bash runs the command [        with the words  3  -gt  2  ]
 3 [ compares and ends            exit code 0
 4 if reads the code              0: run the then block
                                  not 0: run the else block
```

Everything odd about `[` follows from step 2: it is an ordinary command that sees only finished words.

That is why the spaces matter. `[-f packing.txt]` makes bash look for a command named `[-f`, and it answers "command not found". Without the last word, `[` complains: "missing `]'".

It is why `[ 10 > 9 ]` goes wrong without a sound. `>` is a redirect, taken by bash before the command starts. `[` receives the one word `10`, says yes because it is not empty, and its empty output is sent into a new file named `9`. Numbers are compared with words, `-gt` and `-lt`, because the signs were taken.

And it is why text and numbers have different words. `[ 07 = 7 ]` is no, since the two texts differ. `[ 07 -eq 7 ]` is yes, since the numbers are equal.

`[` has a third answer. When it cannot understand its words, as in `[ ten -gt 2 ]`, it prints a complaint and gives 2. To `if`, 2 is "not 0", so the `else` block runs. A broken test looks like a no. Read the messages of a script, not only its result.

bash has a second form, `[[ ... ]]`. It is part of the language, not a command, so bash does not split the variables inside it, and it can match patterns. Most scripts of this PC use `[`, which every shell understands, and a few use `[[` where they need its extras. This course writes `[`, since it shows how the pieces work.

In a script an `if` is written over several lines. A line end can stand wherever a `;` stands:

```bash
if [ -f packing.txt ]; then
  echo "packing list found"
else
  echo "no packing list"
fi
```

The indent is for the reader. bash looks only at the words `then`, `else` and `fi`.

## exercise
Work in `~/code/bash`. `packing.txt` holds the lines passport and charger.

1. Predict first: what do `[ 2 -gt 5 ]` and then `echo $?` show? Why does the test itself print nothing?
2. Write `packing-check.sh`. With one `if` and an `else`, it prints `packing list found` when `packing.txt` is a file. When it is not, it prints `no packing list` and ends with code 1. Run it and print its code.
3. Predict, then change it: with `-d` in place of `-f`, what does it print, and what is its code? Put `-f` back.
4. Make it answer a second question. Set `item="passport"` at the top. If there is no packing list, the script says so and ends with code 2. Otherwise, if `grep -q` finds the item, it prints `passport: packed`. Otherwise it prints `passport: missing` and ends with code 1. Use `if`, `elif` and `else`. Try it with `passport` and with `umbrella`.
5. Change one thing, in an empty folder: `mkdir t && cd t`. Predict the code of `[ 9 > 10 ]`, then run it and look with `ls`. What happened? Then run the test as it was meant. Leave with `cd ..` and `rm -r t`.

```hint
A test only answers with its code. In step 4, the first question is
"is the file missing", which is [ ! -f packing.txt ]; the second
question is not a [ at all, since grep can answer by itself. In
step 5, read the line as bash does: which sign does bash take for
itself before [ starts?
```

```answer
1. Nothing, then 1. 2 is not greater than 5, so the code is 1.
   A test never prints: its whole answer is the code.

2. packing-check.sh:

   #!/usr/bin/env bash
   if [ -f packing.txt ]; then
     echo "packing list found"
   else
     echo "no packing list"
     exit 1
   fi

   chmod +x packing-check.sh
   ./packing-check.sh
   echo $?

   packing list found
   0

3. no packing list, and the code is 1. packing.txt exists, but -d
   asks whether it is a folder.

4. #!/usr/bin/env bash
   item="passport"
   if [ ! -f packing.txt ]; then
     echo "no packing list"
     exit 2
   elif grep -q "$item" packing.txt; then
     echo "$item: packed"
   else
     echo "$item: missing"
     exit 1
   fi

   With passport: passport: packed, code 0.
   With umbrella: umbrella: missing, code 1.
   The three ends have three codes, so a caller can tell "missing"
   from "there was no list to look in".

5. The code is 0, and ls shows a new file named 10. bash took
   > 10 as a redirect. [ received the single word 9, which is not
   empty, so it said yes, and its empty output went into the file.
   The test as it was meant:

   [ 9 -gt 10 ]
   echo $?

   1
```

## quiz
```quiz
q: In bash, what does `if` examine to decide between its `then` block and its `else` block?
a: The exit code of the command written after `if`. Code 0 runs the `then` block, any other code runs the `else` block. The command can be `[`, `grep -q` or any other program.
```

```quiz
q: In bash, the variable `file` is empty. Why does `[ -f $file ]` answer yes (code 0) while `[ -f "$file" ]` answers no?
a: Unquoted, the empty value disappears, and `[` receives only `-f` and `]`. With a single word it tests whether that word is non-empty, and `-f` is. Quoted, `[` receives an empty word after `-f` and looks for a file of that name, which does not exist.
```

```quiz
q: In bash, `[ 10 > 9 ]` gives code 0 and `[ 9 > 10 ]` also gives code 0. Why, and what else did the two commands do?
a: `>` is a redirect, which bash takes for itself before `[` starts. Each test received one non-empty word and said yes, and its empty output was sent into a new file, named `9` and `10`. Numbers are compared with `-gt` and `-lt`.
```

```quiz
q: Why does bash say "command not found" for `[-f notes.txt]`?
a: `[` is a command, and commands are separated from their words by spaces. Without the space, bash reads `[-f` as the name of a command, and no such command exists. Write `[ -f notes.txt ]`, with a space after `[` and before `]`.
```

```quiz
q: In bash, `[ 07 = 7 ]` says no and `[ 07 -eq 7 ]` says yes. What is the difference?
a: `=` compares two texts, and the texts `07` and `7` are not the same. `-eq` compares two numbers, and 07 and 7 are the same number.
```

```quiz
q: A bash script holds `if [ "$count" -gt 2 ]; then ... else ... fi`, and `count` holds the text `ten`. Which block runs, and what is the danger?
a: The `else` block. `[` cannot read `ten` as a number, prints "integer expected" and gives code 2, and to `if` every code other than 0 means no. A broken test looks like an honest no, so the message on the screen must be read.
```

## mistakes
- Writing `[-f file]` or `[ -f file]`. `[` is a command and `]` its last word, so each needs spaces around it.
- Leaving a variable unquoted inside `[`. An empty value vanishes, or a value with a space becomes two words, and the test asks another question. Write `"$name"`.
- Comparing numbers with `=`, `<` or `>`. `=` compares text, and `<` and `>` are redirects. Use `-eq`, `-lt`, `-gt`.
- Forgetting `fi`. bash waits for it, and the prompt shows `>`. Type `fi` and Enter, or press `Ctrl+C` to start again.
- Using `A && B || C` for a real choice. C also runs when B fails. `if` decides on A alone.

## recap
- `if` runs a command and chooses by its exit code: 0 runs `then`, anything else runs `else`.
- `[` is an ordinary command that answers a question with its code; it needs spaces, a last word `]`, and quoted variables.
- `-f`, `-d`, `-e` ask about names, `-z` and `-n` about text, `=` compares text, `-eq`, `-lt`, `-gt` compare numbers.
- bash expands the line and takes its redirects before `[` starts; that explains every odd result of a test.
- A test that fails to understand its words gives 2, and `if` treats that as no.

## next
Next: loops, which run the same commands for each item of a list, with an `if` inside for the ones that differ.
