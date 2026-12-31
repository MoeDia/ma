---
id: reading-errors
title: Read the error, not the panic
part: system
order: 220
minutes: 20
needs: [copy-move-remove]
---
## idea
In the last lesson `rmdir` and `cp` refused to do something and each printed one line. A command that fails cannot stop and explain itself at length. It has one line to tell you what went wrong. The problem is to get everything out of that line.

Almost every error line is one short sentence in three parts:

```text
mv: cannot stat 'japn': No such file or directory
```

First who spoke: `mv`. Then what it tried and on which name: it could not look up `japn`. Last the reason. Fix the name, not the reason: here the folder is `japan`, misspelt.

The reasons are few, and every program uses the same ones:

```keys
No such file or directory    a name on the path is not there
Not a directory              the path goes through something that is a file
Is a directory               a file was needed, and the name is a folder
File exists                  something of that name is already there
Directory not empty          the folder still holds something
Permission denied            it is there, but you may not do this to it
```

Besides the line, every command leaves a number behind.

```term exit code
a number every command hands to the shell when it ends: 0 means it went well, anything else means it did not
```

The shell keeps the last exit code under the name `$?`. `echo $?` prints it, and the red `$` of the prompt is drawn from it. Which number a program uses for which failure is its own choice. Three come from bash itself: `127` means no program of that name was found, `126` means it was found but could not be run, and `130` means you stopped it with `Ctrl+C`.

`command not found` has two causes: the name is misspelt, or the program is not installed. Void's package list tells which:

```bash
xbps-query -Rs cowsay
```

A line that starts with `[*]` is a package that is installed; `[-]` is one Void has and this PC does not.

When a command prints many lines of errors, read the first. One mistake often causes the lines below it.

## example
Work in `~/Documents/trips` from the last lesson. Two failures, and the number each leaves:

```output
trips $ mv japn japan-old
mv: cannot stat 'japn': No such file or directory
trips $ echo $?
1
trips $ pfetchh
bash: pfetchh: command not found
trips $ echo $?
127
trips $ echo $?
0
```

`mv` spoke for itself and ended with 1. For `pfetchh` it was bash that spoke: no program was ever started, so only the shell could report it. Then the surprise: the second `echo $?` printed 0. `$?` holds the code of the last command, and by then the last command was the first `echo`, which went well. Read the code at once, or it is gone.

Now ask four programs for a file that is not there:

```output
trips $ rm nothing.txt
rm: cannot remove 'nothing.txt': No such file or directory
trips $ wc -l nothing.txt
wc: nothing.txt: No such file or directory
trips $ cat nothing.txt
[bat error]: 'nothing.txt': No such file or directory (os error 2)
trips $ ls nothing.txt
"nothing.txt": No such file or directory (os error 2)
```

The beginnings differ. `cat` is answered by bat, the program that name runs on this PC, and `ls` gives no name at all. But the name of the file and the reason are in every line, and the reason is the same sentence each time. Two of the lines even show a number for it: 2.

## deeper
The four programs agree because none of them wrote that sentence. A program cannot touch a file by itself. It asks the system, and the system does the work or answers with a number that says why not:

```picture
 rm nothing.txt

   rm  -- "take away the name nothing.txt" -->  the system
                                                walks the path,
   rm  <------------- "no: 2" ----------------  finds no such name

   rm prints    rm: cannot remove 'nothing.txt': No such file or directory
                |   |                            |
                who what it tried, on which name the sentence for number 2

   rm ends, and hands the shell its exit code: 1
```

Number 2 always reads `No such file or directory`, 13 reads `Permission denied`, 20 reads `Not a directory`. The sentences come from one list that all programs share, which is why learning six of them covers nearly every failure with files. The walk is the one from the lesson on paths: the system follows the path name by name, and the number says how the walk failed.

Do not mix up the two numbers. The system's number explains why one request failed. The exit code is the program's own summary when it ends. For the same missing file, `rm` ended with 1 and `ls` with 2.

A program may also do part of its work and still fail:

```output
trips $ wc -l note.txt nothing.txt
1 note.txt
wc: nothing.txt: No such file or directory
1 total
trips $ echo $?
1
```

One file was counted, one was not, and the exit code reports the failure. The answer lines and the error line come out mixed here, but they travel separately, and a later lesson uses that to keep them apart.

Here the simple story ends: an exit code other than 0 does not always mean that something broke. `grep` prints the lines of a file that hold a word. When no line does, it prints nothing and ends with 1, and the `$` turns red. Nothing is wrong: 1 is how `grep` says "none found". What a number means is written in each program's manual, the subject of the next lesson.

## exercise
Work in `~/Documents/trips`, where the folder `japan` holds two files.

1. Predict the reason each of these will give, then run them: `mkdir japan`, `rmdir japan`, `mkdir /usr/mine`.
2. Run `cat japan`. Who speaks, and what is wrong?
3. Predict the two numbers: run `rm japan`, then `echo $?`, then `echo $?` again.
4. Find out whether a program named `cowsay` is installed, and if not, whether Void has a package for it. Do not install it.
5. Change one thing: run `ls japan/plan.txt/x`. Predict the reason first. It is not "No such file or directory".

```hint
For step 1, ask what is already there, and whose folder /usr is. For step 4, run the name and read who answers; then search the package list. For step 5, walk the path name by name: what kind of thing is plan.txt?
```

```answer
1. mkdir: cannot create directory ‘japan’: File exists
   rmdir: failed to remove 'japan': Directory not empty
   mkdir: cannot create directory ‘/usr/mine’: Permission denied
   The first two name what is in the way. The third: /usr is there,
   but it belongs to the system, and you may not add to it.

2. [bat error]: 'japan' is a directory.
   bat speaks, because cat runs bat on this PC. A file was needed
   and the name is a folder.

3. rm: cannot remove 'japan': Is a directory
   1
   0
   The first echo printed rm's code. The second printed the code of
   the first echo, which went well.

4. cowsay
   bash: cowsay: command not found      (echo $? prints 127)
   xbps-query -Rs cowsay
   [-] cowsay-3.8.4_1     Configurable speaking/thinking cow ...
   bash spoke, so no program was started. [-] means Void has the
   package and it is not installed. The version may differ.

5. "japan/plan.txt/x": Not a directory (os error 20)
   The walk reached plan.txt, which is there but is a file, and a
   path cannot go on through a file.
```

## quiz
```quiz
q: A command prints "mv: cannot stat 'japn': No such file or directory". What are the three parts of this line, and which one do you fix?
a: Who spoke (`mv`), what it tried and on which name (it could not look up `japn`), and the reason (no such file or directory). You fix the name: check its spelling and the folder you are in.
```

```quiz
q: In bash a command fails. You run `echo $?` and it prints 1. You run `echo $?` again and it prints 0. Why?
a: `$?` holds the exit code of the last command only. The second time, the last command was the first `echo`, which went well, so the code is 0.
```

```quiz
q: Different programs, such as rm, wc and ls, end their error with the very same words, "No such file or directory". Why?
a: A program asks the system to do the work on a file, and the system answers a failure with a number. The sentence for each number comes from one list that all programs share, so the wording is the same whoever prints it.
```

```quiz
q: bash answers "frobnicate: command not found". What are the two possible causes, and how do you tell them apart on Void?
a: The name is misspelt, or the program is not installed. `xbps-query -Rs frobnicate` searches Void's package list: `[*]` marks an installed package, `[-]` one that exists but is not installed, and no line means no such package.
```

```quiz
q: `grep Tokyo plan.txt` prints nothing and the $ of the prompt turns red. Is something broken?
a: No. The red `$` only says the exit code was not 0. `grep` ends with 1 when no line holds the word. What a code means is each program's own choice, written in its manual.
```

```quiz
q: Which exit code means that a command went well?
a: 0. Any other number means it did not, and the program chooses which.
```

## mistakes
- Reading only the last line of a long error. The first line is usually the cause and the rest follow from it. Scroll up with the mouse wheel.
- Changing the command's options when the error names a file. The name, or the folder you are in, is what to fix. Run `pwd` and `ls`.
- Running the command again and again, hoping. The same line gives the same error. Read the message once, slowly, and change one thing.
- Reading `$?` after another command. It then holds that command's code. Print it straight after the command you care about.
- Blaming the program you typed when another one answered. `bash:` in front means no program was started; `[bat error]` means `cat` ran bat.

## recap
- An error line says who spoke, what it tried on which name, and why; fix the name first.
- The reasons are a short shared list, because the system answers every failed request with a number and all programs print the same sentence for it.
- Every command ends with an exit code: 0 for success, and `$?` holds the last one only.
- `127` from bash means no such program: a misspelling, or a package that `xbps-query -Rs` can find.
- A red `$` means "not 0", and for some programs that is an answer, not a breakage.

## next
Next you learn where every command explains itself: its help, its manual and short examples.
