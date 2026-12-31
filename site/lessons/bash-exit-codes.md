---
id: bash-exit-codes
title: Every command answers with a number
part: programming
order: 560
minutes: 22
needs: [bash-variables-quotes]
---
## idea
You know that every command leaves an exit code behind: 0 when it went well, another number when it did not. bash keeps the last one in `$?`, and the `$` of your prompt turns red from it. Until now that number was for you to look at. In a script nobody is looking. The problem is that a script must decide by itself what to do after each command: go on, do something else, or stop and report.

A program reports in two ways. Its text is for people. Its exit code is for programs: one small number, the same in every language, with nothing to read and cut apart. So a script asks a command a question and looks only at the code. Many commands have an option for exactly this. `grep -q` prints nothing at all and only answers: 0 for "a line was found", 1 for "no line", 2 for "something went wrong".

Two signs act on a code.

```term &&
`A && B` runs B only if A ended with 0. Read it as "and then".
```

```term ||
`A || B` runs B only if A ended with any other code. Read it as "or else".
```

Each sign looks at one thing: the code of the command that ran last. Every command replaces `$?`, even an `echo`, so a code you need later is saved at once: `code=$?`.

A script is a command too, and it has a code of its own.

```term exit
`exit N` ends the script at once, with the code N. Without it, a script ends with the code of the last command it ran.
```

That second sentence is a trap. A script that ends with an `echo` reports 0, whatever went wrong above it, because the `echo` worked. A script that others can build on says `exit 1` when it failed.

Which number means what is the choice of each program, written in its man page under EXIT STATUS. Only 0 is fixed. There is one way to succeed and there are many ways to fail, so success gets the one number and failure all the others.

## example
Make the practice folder if it is not there, and a packing list of two lines:

```bash
mkdir -p ~/code/bash && cd ~/code/bash
printf 'passport\ncharger\n' > packing.txt
grep -q passport packing.txt
echo $?
grep -q umbrella packing.txt
echo $?
grep -q passport nothing.txt
echo $?
```

```output
0
1
grep: nothing.txt: No such file or directory
2
```

`-q` kept `grep` quiet, and the code carried the whole answer. "Not on the list" and "there is no list" are different numbers, and a script can tell them apart. The complaint about the missing file still came, as it is meant for you.

Now let bash act on the code. Predict which of these three lines print something:

```bash
grep -q passport packing.txt && echo "passport: packed"
grep -q umbrella packing.txt && echo "umbrella: packed"
grep -q umbrella packing.txt || echo "umbrella: missing"
```

```output
passport: packed
umbrella: missing
```

The second line printed nothing: `grep` gave 1, so `&&` skipped the `echo`. The third printed for the same reason: `||` runs its right side when the left did not give 0.

Now the case that surprises. It is tempting to join both signs into "if found, do this, or else say that":

```bash
grep -q passport packing.txt && cp packing.txt /nowhere/ || echo "missing"
```

```output
cp: cannot create regular file '/nowhere/': Not a directory
missing
```

The passport is on the list, and the line still said `missing`. `grep` gave 0, so `cp` ran. `cp` failed, and `||` saw the code of `cp`, the command that ran last. The line never meant "else". The next lesson has the real thing, `if`.

## deeper
bash reads such a chain from left to right and keeps one number in mind, the last code:

```picture
 grep -q passport packing.txt && cp ... /nowhere/ || echo "missing"

 run grep                              last code: 0
 &&  is the last code 0?    yes  ->    run cp       last code: 1
 ||  is the last code 0?    no   ->    run echo     last code: 0

 the signs never ask which command gave the code
```

Where does the number come from? It is the last thing a process does. A program ends by handing the kernel one small number, and the kernel keeps it in the record of the process until the parent collects it. That is the rule from the lesson on processes, and it explains three details.

The number is one byte. Only 0 to 255 fit, and a larger one loses its upper part: `bash -c 'exit 300'` leaves 44 in `$?`, which is 300 minus 256. `bash -c` runs the quoted text in a child bash.

Some codes are not chosen by any program. bash itself reports 127 when it found no command of that name and 126 when it found a file that could not be run. A process ended by a signal has no chance to choose, and bash shows 128 plus the signal's number, as you saw with 130 after `Ctrl+C`. Python showed you the same event as a negative return code.

And `exit` ends the shell that reads it. In a script that is the script's own bash. Typed at the prompt it ends your shell, and the terminal closes. In a file you load with `source` it also ends your shell, because your shell is the one reading. So `exit` belongs in scripts, not in files meant for `source`.

Honest codes are what lets small scripts be joined into larger ones. This PC does it. The `update` function in `~/.bashrc` runs its package steps and then, after `&&`, the script `icons`, which rebuilds the icon theme: that second part runs only when the first worked. `type update` prints it.

## exercise
Work in `~/code/bash`, with `packing.txt` from the example.

1. Predict first: type `false`, a command that does nothing and fails. Which colour is the `$` now? Then type `echo $?` twice. Why do the two answers differ?
2. Write `packed.sh` with five lines: the shebang; `item="passport"`; a line that runs `grep -q` for the item in `packing.txt` and then, only if it was found, prints `passport: packed` and ends the script with code 0; a line that prints `passport: missing`; and `exit 1`. Use the variable in all three places. Make it runnable, run it, and print its code. Then run `./packed.sh && echo "ready to go"`.
3. Change `passport` to `umbrella` in the script. Before you run it, say what it prints, what `echo $?` shows, and whether `ready to go` appears.
4. Change one thing: remove the last line, `exit 1`. Predict what `./packed.sh && echo "ready to go"` prints now. Why? Put the line back.
5. Predict the three codes: `./packing.txt`, then `packd.sh` with the name mistyped like this, then `bash -c 'exit 256'`. Print `$?` after each.

```hint
For step 2, a chain of two && does it: A && B && C runs C only if
A and B both gave 0. For step 4, ask which command is now the last
one the script runs, and what its code is. For step 5: one file is
found and cannot be run, one name is not found at all, and 256 does
not fit into one byte.
```

```answer
1. The $ is red. The first echo $? prints 1, the code of false.
   The second prints 0: it shows the code of the first echo, which
   worked. Every command replaces $?.

2. packed.sh:

   #!/usr/bin/env bash
   item="passport"
   grep -q "$item" packing.txt && echo "$item: packed" && exit 0
   echo "$item: missing"
   exit 1

   chmod +x packed.sh
   ./packed.sh
   echo $?

   passport: packed
   0

   ./packed.sh && echo "ready to go" prints both lines.

3. umbrella: missing, then echo $? shows 1. grep gave 1, so && skipped
   the echo and the exit 0, and the script went on to its last two
   lines. ready to go does not appear: && saw the 1.

4. umbrella: missing
   ready to go

   The last command of the script is now the echo, and it worked,
   so the script ends with 0. It says "missing" to you and "all
   well" to every program that asks. The text and the code must
   agree, and exit 1 is what makes them.

5. ./packing.txt       bash: ./packing.txt: Permission denied
                       126: found, but it has no x bit
   packd.sh            bash: packd.sh: command not found
                       127: no command of that name
   bash -c 'exit 256'  0: 256 minus 256. A code of 256 looks like
                       success to the parent.
```

## quiz
```quiz
q: In bash you run `false` and then `echo $?` twice. The first prints 1 and the second 0. Why?
a: `$?` holds the exit code of the command that ran last. The first `echo` shows the code of `false`. The second shows the code of the first `echo`, which worked. A code that is needed later must be saved at once, as in `code=$?`.
```

```quiz
q: In bash, `grep -q passport list.txt && cp list.txt /nowhere/ || echo "missing"` prints "missing" although the word is in the file. Why?
a: `&&` and `||` look only at the code of the command that ran last. `grep` gave 0, so `cp` ran; `cp` failed, and `||` saw that failure and ran the `echo`. The chain is not an if-else: the right side of `||` also runs when the middle command fails.
```

```quiz
q: A bash script checks something, prints "check failed" with `echo` as its last line, and has no `exit`. Another script runs it as `./check.sh && ./deploy.sh`. What happens after a failed check, and why?
a: `deploy.sh` runs. A script without `exit` ends with the code of its last command, and the `echo` worked, so the script reports 0. It needs `exit 1` after the message.
```

```quiz
q: A program ends with `exit 300` (or `sys.exit(300)` in Python). What does `echo $?` show in bash, and why?
a: 44. An exit code is one byte, so only 0 to 255 fit; 300 loses its upper part and 300 minus 256 is left. A code of 256 would even arrive as 0, which means success.
```

```quiz
q: Why do scripts use `grep -q word file` and the exit code, when they could read what grep prints?
a: The exit code is made for programs: one number with a fixed meaning (0 found, 1 not found, 2 error), with nothing to cut apart. Printed text is made for people and can change with options and versions. `-q` prints nothing, so the code is the whole answer.
```

```quiz
q: In bash, what do the exit codes 126, 127 and 130 tell you, and who chose them?
a: bash chose them, not the program. 127: no command of that name was found. 126: a file was found but could not be run, for example for lack of the x bit. 130: the program was ended by signal 2, INT, which Ctrl+C sends, since 130 is 128 plus 2.
```

## mistakes
- Reading `$?` one command too late. It already holds the code of the command in between. Save it at once: `code=$?`.
- Using `A && B || C` as if-else. C also runs when B fails. Use `if` when both branches matter.
- Ending a script with an `echo` after a failure. The script reports 0. Put `exit 1` after the message.
- Taking 0 for "false" or "nothing". In the shell, 0 is the one code that means it worked.
- Putting `exit` into a file that is loaded with `source`. It ends the shell that reads the file, which is your own, and the terminal closes.

## recap
- The exit code is a program's answer for other programs: 0 for success, 1 to 255 for the kinds of failure it defines.
- `A && B` runs B after a 0, `A || B` after anything else; both look only at the last code.
- `$?` is replaced by every command.
- A script ends with its last command's code unless `exit N` says otherwise, so a failed script must say `exit 1`.
- The code is one byte, collected by the parent; 126, 127 and 128 plus a signal's number come from bash itself.

## next
Next: `if`, which reads an exit code and chooses between two blocks, and the command `[`, which exists to give such a code.
