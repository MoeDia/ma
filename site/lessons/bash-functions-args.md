---
id: bash-functions-args
title: A function in a script, with arguments
part: programming
order: 610
minutes: 24
needs: [bash-pipes-redirects]
---
## idea
The packing report holds its test and its message in the middle of a loop. To check a second list you would copy those lines and change one word, and then a correction must be made in two places. The problem is the same one Python's `def` solved: give a few lines a name, and let the part that differs come in from outside.

```term shell function
a name for a group of commands, kept in bash's memory: `name() { commands; }`. Writing the name runs the commands, like any command. You met one at the prompt: `update` is a function.
```

```term argument
a word written after the name of a command, script or function, handed to it as input. In `line passport yes` the arguments are `passport` and `yes`.
```

A function has no list of parameter names. Its arguments arrive in numbered places:

```term positional parameter
one of the names `$1`, `$2`, `$3` and so on, which hold the arguments in order. `$#` holds how many there are, and `"$@"` stands for all of them, each kept as one word.
```

A script gets its arguments the same way: after `./funcs.sh red blue`, the script's `$1` is `red`. During a function call the numbered names belong to the function. When it ends, the script's own come back.

An argument you leave out is not an error. Its place is empty, and `$#` is one smaller.

A function answers as every command does: what it prints goes to its stdout, so it can stand in a pipe, and it ends with an exit code, so it can stand after `if`. The code is that of its last command, or `return N` ends it with the code N.

Here the likeness to Python stops. A bash function does not hand back a value. It prints, and it answers with a code.

Two more rules. bash stores a function when it reads the definition, and runs nothing then, so the definition must come before the first call. And a name set inside a function is the script's own name unless it is declared with `local`.

## example
Type a function at the prompt and call it. After the first line bash shows `>` until the closing brace:

```bash
cd ~/code/bash
say() {
  echo "$1 is $2"
}
say passport packed
say umbrella missing
say "sun cream" packed | tr a-z A-Z
```

```output
passport is packed
umbrella is missing
SUN CREAM IS PACKED
```

Each call set `$1` and `$2` anew. The quotes made `sun cream` one argument, and the pipe took the function's output like any program's.

A function that asks a question answers with its exit code:

```bash
has() { grep -qxF "$1" packing.txt; }
has passport; echo "code $?"
if has umbrella; then echo yes; else echo no; fi
```

```output
code 0
no
```

`has` ends with the code of `grep`, its last command, and `if` reads it.

Now the case that surprises. Guess the last line before you run this:

```bash
count() {
  n=$#
  echo "$n words"
}
n=10
count a b c
echo "$n"
```

```output
3 words
3
```

Your `n` was 10, and the function changed it. In Python a name assigned inside a function is the function's own. In bash there is one set of names for the whole shell unless you say otherwise. Write `local n=$#` in the function, and the last line prints 10.

## deeper
A script and a function look alike from outside: a name, then arguments. Inside they differ in one thing that explains all the rest. A script is run by a new bash process. A function runs inside the bash that calls it.

```picture
                    a script: ./go.sh        a function: go
 runs in            a new bash process       the bash that calls it
 its cd             ends with the process    stays
 names it sets      end with the process     stay, unless local
 arguments          $1 $2 ... $#             $1 $2 ... $#
 ends with          exit N                   return N
```

In the lesson on your first script, `go.sh` held `cd /tmp` and your prompt did not move. Put the same line in a function, `go() { cd /tmp; }`, call `go`, and the prompt is in `/tmp`: no second process exists whose folder could be forgotten. This is why something that must change your shell is written as a function, and why functions you type at the prompt live only until that terminal closes. To keep one, put it in `~/.bashrc.local`.

The last row holds a trap. `exit` ends the process. In a function inside a script, `exit 1` therefore ends the whole script, at once. `return 1` ends only the function.

During a call, bash sets the numbered names aside and puts them back afterwards:

```picture
 ./funcs.sh red blue             $1=red       $2=blue  $#=2
   line passport yes
     inside line                 $1=passport  $2=yes   $#=2
   back in the script            $1=red       $2=blue  $#=2
```

So a function cannot see the script's arguments unless they are passed on: `line "$1" packed` hands the script's first argument to the function.

`"$@"` exists because of word splitting. Unquoted, `$@` gives all arguments and then cuts each one at its spaces, so `sun cream` becomes two words. In double quotes, `"$@"` gives exactly the words that came in. `for item in "$@"` is the loop over all arguments.

`type NAME` shows what a name is, as you saw with `update`: for a function it prints the stored body.

## exercise
Work in `~/code/bash`. `packing.txt` holds passport and charger.

1. Predict: with the example's `say`, what does `say charger` print?
2. Write `funcs.sh`: the shebang, then a function `line` that prints its first argument, a colon and a space, then its second argument. Call it twice so that the script prints `passport: yes` and `charger: no`. Make it runnable and run it.
3. Add a third call, `line umbrella`. Predict the line, then run.
4. Make it useful. Remove the three calls. Add the function `has` from the example. Then loop over all the script's arguments with `for item in "$@"`, and print `line "$item" packed` or `line "$item" missing` by what `has` answers. Run `./funcs.sh passport umbrella`.
5. Predict the number of lines, then run: `./funcs.sh passport "sun cream"`.
6. Change one thing and predict again: take the quotes off `"$@"` in the script, and run the line of step 5. Put them back.

```hint
On one line: line() { echo "$1: $2"; } needs the spaces inside the
braces and the ; before the closing brace. In step 4 the if reads
has "$item" directly, with no brackets. For step 6, count the
words after the unquoted value is split.
```

```answer
1. "charger is " with nothing after it. $2 is empty.

2. #!/usr/bin/env bash
   line() { echo "$1: $2"; }
   line passport yes
   line charger no

   chmod +x funcs.sh
   ./funcs.sh

   passport: yes
   charger: no

3. "umbrella: " with nothing after the colon and the space.

4. #!/usr/bin/env bash
   line() { echo "$1: $2"; }
   has() { grep -qxF "$1" packing.txt; }

   for item in "$@"
   do
     if has "$item"; then
       line "$item" packed
     else
       line "$item" missing
     fi
   done

   ./funcs.sh passport umbrella

   passport: packed
   umbrella: missing

5. Two lines:

   passport: packed
   sun cream: missing

   The quotes at the prompt made one argument, and "$@" kept
   it whole.

6. Three lines:

   passport: packed
   sun: missing
   cream: missing

   Unquoted, the value sun cream was split at its space into
   two words, and the loop ran three times.
```

## quiz
```quiz
q: A bash script holds `n=10`, then calls a function whose body is `n=$#`, with three arguments. What does `echo "$n"` print after the call, and what one word prevents it?
a: 3. A name set in a bash function is the script's own name, so the function overwrote it. `local n=$#` makes the name belong to the function, and the script's `n` stays 10.
```

```quiz
q: A script file with the line `cd /tmp` does not move your prompt, but a shell function with the same line does. Why?
a: A script is run by a new bash process with its own current folder, which ends with it. A function runs inside the bash that calls it, so its `cd` moves that very shell.
```

```quiz
q: In a bash function, what is the difference between `return 1` and `exit 1`?
a: `return 1` ends the function with code 1 and the script goes on after the call. `exit 1` ends the whole process, so inside a function it stops the script at once.
```

```quiz
q: A script is run as `./check.sh passport "sun cream"`. How many times does `for item in "$@"` run its body, and how many times `for item in $@`?
a: Twice with `"$@"`: it gives each argument as one word. Three times with `$@`: the unquoted value is split at spaces, so `sun cream` becomes two words.
```

```quiz
q: How does a bash function give a result to the code that called it, since it cannot hand back a value as a Python function does?
a: In two ways. It prints to stdout, which a pipe or a redirect can take. And it ends with an exit code, the code of its last command or of `return N`, which `if`, `&&` and `||` read.
```

```quiz
q: A bash script calls `greet` on line 2 and defines `greet() { ... }` on line 5. What happens, and why?
a: Line 2 fails with "command not found". bash reads a script one command at a time, and a function exists only after its definition has been read. Define functions above the first call.
```

## mistakes
- Calling a function above its definition. bash has not stored it yet and says "command not found". Put definitions at the top of the script.
- Writing `line("passport", "yes")`. bash arguments are plain words after the name, cut at spaces: `line passport yes`.
- Setting names in a function without `local`. They overwrite the script's names of the same spelling, and the fault shows far from its cause. Declare every name a function sets with `local`.
- Using `exit` to leave a function. It ends the whole script. Use `return`.
- Leaving the quotes off `"$1"` or `"$@"`. An argument with a space is split into several words. Quote them every time.

## recap
- A function is a named group of commands; its arguments arrive as `$1`, `$2`, with `$#` for the count and `"$@"` for all.
- A function runs inside the shell that calls it: its `cd` and its names stay, unless the names are `local`.
- It answers like a command: output on stdout, and an exit code from its last command or from `return`.
- Define before the first call, and quote `"$1"` and `"$@"`.

## next
Next: three settings that make a script stop at the first failure, and a way to clean up when it stops.
