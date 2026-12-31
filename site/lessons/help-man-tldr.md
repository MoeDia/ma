---
id: help-man-tldr
title: Ask the command itself
part: system
order: 230
minutes: 20
needs: [reading-errors]
---
## idea
This PC has well over a thousand commands, and most take dozens of options. Nobody keeps that in their head, and guessing is a bad habit with commands like `rm`. The problem is to find out what a command can do, exactly, without leaving the terminal.

The answer is that every command carries its own description. There are three places to ask, from the quickest to the most complete.

```term --help
an option most programs accept: they print how to call them and what their options mean, and end without doing anything else
```

```term man page
the manual of a command: every option, what it reads and writes, what its exit codes mean
```

```term tldr
a short page of common, ready examples for a command
```

Help and manuals start with a line that shows the shape of a correct command:

```text
Usage: wc [OPTION]... [FILE]...
```

Three signs are all you need to read such a line. Square brackets mean the part may be left out. Three dots mean it may be given more than once. A word in capitals stands for something you put in its place. So `wc`, `wc -l note.txt` and `wc -l -w a.txt b.txt` all fit.

Most options have two spellings: a short one with one dash and one letter, `-l`, and a long one with two dashes and a word, `--lines`. Short ones may be joined: `-lw` is `-l -w`.

`man wc` opens the manual in a pager.

```term pager
a program that shows long text one screen at a time; here it is less
```

```keys
Space      one screen down
b          one screen back
/word      search for word; then n jumps to the next match
g, G       to the top, to the end
q          leave
```

Three more ways to ask:

```keys
man -k word     search the one-line descriptions of all manuals
help cd         for the commands bash does itself, such as cd and pwd
tldr wc         a short page of examples for wc
```

## example
Work in `~/Documents/trips`, where `note.txt` holds the word Nara. Ask `wc` what it does. Its help begins like this:

```output
trips $ wc --help
Usage: wc [OPTION]... [FILE]...
  or:  wc [OPTION]... --files0-from=F
Print newline, word, and byte counts for each FILE, and a total line if
more than one FILE is specified.  A word is a non-zero-length sequence of
printable characters delimited by white space.
```

Further down it lists the options, these three among them:

```output
  -c, --bytes            print the byte counts
  -l, --lines            print the newline counts
  -w, --words            print the word counts
```

Now use what it said:

```output
trips $ wc note.txt
1 1 5 note.txt
trips $ wc -l note.txt
1 note.txt
trips $ wc -lw note.txt
1 1 note.txt
trips $ wc --lines note.txt
1 note.txt
```

With no option, `wc` printed three counts, in the order its help names: lines, words, bytes. Nara is one line, one word, and five bytes: four letters and the mark that ends the line. `-l` kept only the lines, `-lw` is `-l` and `-w` joined, and `--lines` is the long spelling of `-l`.

When you do not know the name of a command, search the manuals for the job:

```output
trips $ man -k rename
git-mv(1) - Move or rename a file, a directory, or a symlink
mv(1) - move (rename) files
rename(1) - rename files
```

Now the case that surprises. Ask about `ls` in two ways:

```output
trips $ ls --help
A modern replacement for ls

Usage: eza [OPTIONS] [FILE]...
```

`man ls`, though, opens a page that begins `ls - list directory contents` and lists other options. The two answers describe two different programs.

## deeper
The surprise has one cause: who answers.

```picture
 you type       bash first swaps the name    who answers

 ls --help  --> eza ... --help           --> eza itself prints its help
                                             and ends

 man ls     --> (no swap: here ls is     --> man finds the page named ls:
                 only a word given            the manual of the plain ls,
                 to man)                      a program you are not running
```

`--help` is not a service of the shell. It is an option like `-l`: the program receives it, prints its own description, and ends. So the answer always comes from the program that really runs, and that is why every help looks a little different. On this PC the name `ls` runs eza, as an earlier lesson said, so the manual that fits is `man eza`, and for `cat` it is `man bat`.

It also explains the commands with no manual. `cd` is not a program; bash does it itself. There is no file to ask and no page to open: `man cd` answers `No entry for cd in the manual`. bash describes its own commands with `help cd`.

A manual page is a file that came with the program's package. `man` finds the file, lays it out, and hands it to the pager. The pages are sorted into numbered sections, and the number shows in brackets: `mv(1)` is a command, `foot.ini(5)` describes a settings file. `man foot.ini` opens the page for the terminal's settings.

Every page has the same parts, so you can jump: NAME is one line, SYNOPSIS is the usage, DESCRIPTION or OPTIONS lists the options, and many pages have EXIT STATUS. That last part answers the question the last lesson left open. In `man grep` it says that 1 means no line was selected.

The usage line also holds rules you met as surprises. `cp --help` shows two shapes, `cp [OPTION]... SOURCE DEST` and `cp [OPTION]... SOURCE... DIRECTORY`: a new name, or a folder to go into. SOURCE and DEST have no brackets, so both are needed, which is the error `cp` gave when one was missing.

One limit. The `tldr` on this PC keeps its pages in a collection that it downloads the first time it runs, so the first use needs the network. `tldr -s wc` prints the page and ends; without `-s` it stays open, and `?` shows its keys. tldr shows common cases only. Check a rare option in the manual before you trust it.

## exercise
1. Open the manual of `wc`. Search it for the option that counts words. Leave the manual.
2. Predict: `wc -c note.txt` prints which number for the file that holds Nara? Check in the help what `-c` counts, then run it.
3. The last lesson used `xbps-query -Rs cowsay`. Open `man xbps-query` and find out what `-R` and `-s` each mean.
4. You want to see only the first lines of a long file and do not know the command. Find it with `man -k` and the words `"first part"`.
5. Change one thing: run `help pwd`, then `man cd`. Predict which of the two answers, and why.

```hint
Inside a manual, / starts a search, Enter runs it, n goes to the next match and q leaves. In step 3, -Rs is two short options joined; search for each alone, for example /-s, and press n until you reach its own entry.
```

```answer
1. man wc
   /words  Enter     the match is at  -w, --words  print the word counts
   q

2. 5. The help says  -c, --bytes  print the byte counts : four
   letters and the mark that ends the line.
   wc -c note.txt
   5 note.txt

3. man xbps-query
   -R is "Enable repository mode": look in Void's package list, not
   only at what is installed. -s, --search PATTERN searches packages
   by name and short description. Joined: search the package list.

4. man -k "first part"
   head(1) - output the first part of files
   The command is head; man head tells the rest.

5. help pwd answers, with a short description from bash itself.
   man cd answers
   man: No entry for cd in the manual.
   cd and pwd are done by bash itself, so bash describes them.
   No separate program named cd came with a manual page.
```

## quiz
```quiz
q: A help text begins "Usage: wc [OPTION]... [FILE]...". What do the square brackets, the three dots and the capital letters tell you?
a: Square brackets mean the part may be left out, three dots mean it may be repeated, and a word in capitals stands for something you put in its place. So `wc` may be run with no option and no file, or with several of each.
```

```quiz
q: On this PC `ls --help` describes a program called eza, while `man ls` describes a different ls. Why do the two disagree?
a: The name `ls` is swapped for eza by bash before the command runs, and `--help` is answered by the program that really runs. `man ls` only looks up a manual page named ls; `man` knows nothing of the shell's swap. The page that fits is `man eza`.
```

```quiz
q: `man cd` says there is no entry for cd. Why does a command you use every day have no manual, and where is it described?
a: `cd` is not a separate program: bash does it itself, so no program file and no manual page came with it. bash describes its own commands with `help cd`.
```

```quiz
q: You need a command that does a certain job, for example renaming files, but you do not know its name. How do you find it from the terminal?
a: `man -k rename` searches the one-line descriptions of all manual pages and lists the pages that match, such as `mv(1) - move (rename) files`. Then `man mv` tells the rest.
```

```quiz
q: A command ends with exit code 1 and you want to know what 1 means for that program. Where do you look?
a: In its manual page, under EXIT STATUS: open `man` with the command's name and search with `/EXIT`. Each program chooses its own codes, so only its own manual can say.
```

```quiz
q: Which key leaves a manual page, and which starts a search inside it?
a: `q` leaves. `/` followed by a word and `Enter` searches, and `n` jumps to the next match.
```

## mistakes
- Guessing an option because another command uses it. `-l` counts lines in `wc` and means something else elsewhere. Look it up.
- Sitting stuck in a manual. The pager waits for a key; `q` leaves.
- Typing `help wc`. `help` knows only the commands bash does itself. For a program, use `wc --help` or `man wc`.
- Reading `man ls` or `man cat` on this PC and wondering why an option fails. Those names run eza and bat here. Ask the program itself with `--help`, or read `man eza` and `man bat`.
- Trusting an example without knowing its options. Check each one in the manual first, above all for commands that remove or replace.

## recap
- Every command describes itself: `--help` is quick, `man` is complete, `tldr` gives examples.
- A usage line shows the shape of a correct command: brackets may be left out, dots may repeat, capitals are yours to fill in.
- `--help` is answered by the program that really runs; `man` looks up a page by name; `help` covers what bash does itself.
- In the pager, `/` searches, `n` goes on, `q` leaves; `man -k` finds a command by the job it does.

## next
Next you look inside the box: the processor, the memory and the disk that every command so far has been using.
