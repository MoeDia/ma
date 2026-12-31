---
id: bash-strict-mode
title: A script that stops at the first failure
part: programming
order: 612
minutes: 26
needs: [bash-functions-args]
---
## idea
At the prompt, bash goes on after a failed command, because you are there to read the error and decide. A script keeps that habit, as your first script showed: a line fails, bash prints the error, and the next line runs. Nobody decides anything. If the failed line was a `cd`, the lines after it now work in the wrong folder. The problem is that a script by default has no idea of "something went wrong, stop".

Three settings give it one. `set` switches a setting on for the bash that reads the line, so they stand right below the shebang.

```term set -e
ends the script as soon as a command answers with a code that is not 0. A command whose code is being tested, by `if`, `while`, `&&` or `||`, does not count.
```

```term set -u
makes it an error to use a name that was never set. Without it, a mistyped name is silently empty text.
```

```term pipefail
`set -o pipefail`: a pipe fails when any of its programs fails. Without it, the exit code of a pipe is that of its last program alone.
```

The three are written as one line: `set -euo pipefail`.

Stopping early raises a second problem. A script that stops in the middle leaves its half-done work behind, such as a temporary file.

```term trap
`trap 'COMMANDS' EXIT` tells bash to run the commands when the script ends, whatever the reason: its last line, an `exit`, a stop by `set -e`, or Ctrl+C.
```

Temporary files come from `mktemp`. It makes a new empty file in `/tmp` with a random name, readable by you alone, and prints the name. `tmp=$(mktemp)` puts that name into `tmp`: bash runs the command in the brackets and writes what it printed in its place. A later lesson looks at that sign closely.

Last, the script's own complaints. They belong on stderr, place 2, where errors of other programs go. `echo "message" >&2` does it: for this one `echo`, place 1 is pointed at wherever place 2 points.

## example
A script with three faults. In `~/code/bash`, write `blind.sh` and give it the x bit:

```bash
#!/usr/bin/env bash
cd ~/code/bash/nowhere
echo "tidying $PWD"
echo "would remove: $taget/notes"
cat nothing.txt | wc -l
echo "done"
```

`$PWD` is the name in which bash keeps the current folder. Run it:

```bash
./blind.sh; echo "code $?"
```

```output
./blind.sh: line 2: cd: /home/you/code/bash/nowhere: No such file or
directory
tidying /home/you/code/bash
would remove: /notes
cat: nothing.txt: No such file or directory
0
done
code 0
```

The first error is one line on your screen. Read what happened. The `cd` failed and the script went on in the folder it started in. The name `target` was mistyped, so `$taget` was empty and the path became `/notes`, at the top of the tree. `cat` failed, `wc` counted nothing, and the pipe counted as a success. The script said `done` and answered 0. With `rm` in place of `echo`, it would have removed the wrong things.

Now add `set -euo pipefail` as the second line and run it again:

```output
./blind.sh: line 3: cd: /home/you/code/bash/nowhere: No such file or
directory
code 1
```

One error, and nothing after it ran.

Now the case that surprises. Write `quiet.sh`, and guess its output:

```bash
#!/usr/bin/env bash
set -euo pipefail
echo "checking"
grep -q umbrella packing.txt
echo "umbrella is packed"
```

```output
checking
```

The script ended after one line, with code 1 and no message. `grep` answered 1, which only means "not found". `set -e` cannot tell a "no" from a breakdown: it sees a plain command with a code that is not 0, and stops. bash prints nothing for that. A command whose "no" is a normal answer belongs in an `if`, where its code is tested and `set -e` leaves it alone.

## deeper
`set -e` looks at the exit code of each command, and at where the command stands:

```picture
 where the failing command stands       does set -e stop the script?

 alone on a line                        yes
 last in a pipe                         yes
 earlier in a pipe                      only with pipefail
 the test of an if or a while           no: its code is being read
 left of && or ||                       no: its code is being read
 in a function called from one of
 those tested places                    no, for the whole function
```

The last row is where the simple story ends. Inside a function that an `if` calls, `set -e` is off, and a failed line in its middle is passed over as in the old days. Strict mode is a net under the script. It does not replace testing the things that may fail: `[ -f "$1" ]` before the file is read, `[ $# -eq 1 ]` before `$1` is used.

`set -u` is the same kind of help as Python's NameError. A typing mistake stops the script at the line where it is, in place of travelling on as empty text. For a name that may rightly be missing, `"${1:-}"` means "the first argument, or empty text if there is none".

A `trap` is not run by any line. bash keeps the text and runs it at the moment the process is about to end. That includes an end by a signal such as INT from Ctrl+C or TERM from `kill`, which bash catches for this purpose. It cannot include KILL, which no program is told about. The script's exit code stays what it was before the trap ran. The single quotes matter: `$tmp` in the text is expanded when the trap runs.

Why `mktemp` and not a fixed name such as `/tmp/work.txt`? Everyone may write in `/tmp`. Two copies of your script would overwrite each other's file, and another user could put a file there first under that name. A random name, made new with the bits `rw-------`, closes both.

`>&2` keeps a promise from the lesson on pipes: answers on place 1, complaints on place 2. Run `./script | wc -l`, and a message sent to stderr still shows on the screen and is not counted as data.

## exercise
Work in `~/code/bash`, with `blind.sh` in its strict form.

1. Make the first fault go away with `mkdir nowhere`. Predict what `./blind.sh; echo "code $?"` prints now, then run it.
2. Repair the second fault: add the line `target=old` above the first `echo`, and correct the spelling. Predict the output and the code, then run.
3. Change one thing and predict: take `pipefail` away, so that the line reads `set -eu`. What is the last line of output, and the code? Put it back, then `rmdir nowhere`.
4. Write `sortfile.sh`. It sorts the file named by its one argument, in place. It starts with the strict line, and a function `die` that prints `sortfile:` and its first argument to stderr and then exits with code 1. It calls `die` when the number of arguments is not 1, and when the argument is not a file. Then it makes a temporary file, sets a trap that removes it, sorts into it, and copies the result back with `cat "$tmp" > "$1"`.
5. Try it three ways: with no argument, with `nothing.txt`, and with `trip.txt`. Then predict: what does `./sortfile.sh nothing.txt | wc -l` show?

```hint
A test and a call fit on one line: [ $# -eq 1 ] || die "give one
file name". The left side of || is a tested place, so set -e does
not stop there. The trap line comes right after mktemp, before
anything can fail.
```

```answer
1. tidying /home/you/code/bash/nowhere
   ./blind.sh: line 5: taget: unbound variable
   code 1

   The cd worked, so the script got one line further. set -u
   stopped it at the mistyped name.

2. tidying /home/you/code/bash/nowhere
   would remove: old/notes
   cat: nothing.txt: No such file or directory
   0
   code 1

   The whole pipe ran: wc printed 0. Then pipefail made the pipe
   fail because cat had failed, and set -e stopped the script
   before "done".

3. The last line is "done" and the code is 0. The pipe's code is
   now that of wc alone, which worked, so set -e saw no failure.

4. #!/usr/bin/env bash
   set -euo pipefail

   die() {
     echo "sortfile: $1" >&2
     exit 1
   }

   [ $# -eq 1 ] || die "give one file name"
   [ -f "$1" ] || die "no such file: $1"

   tmp=$(mktemp)
   trap 'rm -f "$tmp"' EXIT

   sort "$1" > "$tmp"
   cat "$tmp" > "$1"
   echo "sorted $1"

5. ./sortfile.sh              sortfile: give one file name
   ./sortfile.sh nothing.txt  sortfile: no such file: nothing.txt
   ./sortfile.sh trip.txt     sorted trip.txt

   trip.txt now holds Kobe, Kyoto, Osaka.

   ./sortfile.sh nothing.txt | wc -l shows the message and then
   0. The message went to stderr, past the pipe, to the screen.
   wc got no lines on its stdin.
```

## quiz
```quiz
q: A bash script starts with `set -e`. Its third line is `grep -q word notes.txt`, and the word is not in the file. What happens, and how should the line be written?
a: The script ends there with code 1 and prints nothing: grep's "not found" is a code that is not 0, and `set -e` stops at any such code from a plain command. Put the grep in an `if`, where its code is tested and does not stop the script.
```

```quiz
q: Without `set -o pipefail`, what is the exit code of `cat missing.txt | wc -l`, and why can that hide a fault in a script?
a: 0. A pipe's exit code is that of its last program, and `wc` worked: it counted no lines. The failure of `cat` is lost, so `set -e` and `&&` see a success. With pipefail the pipe fails when any program in it fails.
```

```quiz
q: A bash script holds `dir=backup` and later `rm -r "$dri/old"`, with the name mistyped. What does `rm` receive without `set -u`, and what happens with it?
a: Without it, `$dri` is empty text, so rm receives `/old`, a path at the top of the tree. With `set -u`, bash stops the script at that line with "dri: unbound variable" before rm starts.
```

```quiz
q: A bash script makes a temporary file and removes it in its last line. Why is `trap 'rm -f "$tmp"' EXIT` better?
a: The last line is reached only if nothing stops the script before it. The trap runs when the script ends for any reason: the last line, an `exit`, a stop by `set -e`, or Ctrl+C. The file is removed in every case.
```

```quiz
q: Why does a script print its error messages with `echo "..." >&2` and not with a plain `echo`?
a: A plain echo writes to stdout, where the script's real output goes. In a pipe or a redirect the message would be mixed into the data and vanish from the screen. `>&2` sends it to stderr, which stays on the terminal.
```

```quiz
q: Under `set -e`, a function is called as `if build; then ...`. A command in the middle of `build` fails. Does the script stop?
a: No. The function runs in a tested place, and `set -e` is off for everything inside it. The function goes on after the failed command, and `if` reads only the code of its last command.
```

## mistakes
- Trusting `set -e` to catch everything. It skips tested places and whole functions called from them. Test what may fail yourself, and treat strict mode as a net.
- Leaving a plain `grep` or `[ ... ]` on a line of its own under `set -e`. A "no" ends the script without a word. Put it in an `if`, or after it write `|| true` when the answer does not matter.
- Using `$1` under `set -u` without checking `$#` first. A call with no argument dies with "unbound variable", which tells the user nothing. Test `[ $# -eq 1 ]` and print your own message.
- Setting the trap after the work. A failure before the `trap` line leaves the temporary file behind. Set it right after `mktemp`.
- Double quotes round the trap's text. `"$tmp"` is then expanded when the trap is set, not when it runs. Use single quotes.

## recap
- By default a script goes on after a failed line; `set -euo pipefail` below the shebang makes it stop.
- `-e` stops at a failed plain command, `-u` at a name never set, and `pipefail` lets a failure inside a pipe count.
- A code that is not 0 in a tested place (`if`, `while`, `&&`, `||`) never stops the script.
- `trap '...' EXIT` runs its commands however the script ends; use it to remove what `mktemp` made.
- The script's own errors go to stderr with `>&2`.

## next
Next: a small script that finds things with `rg` and `fd`, built with these habits.
