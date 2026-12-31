---
id: fzf-fd-ripgrep
title: Find a file, a word, a name
part: system
order: 270
minutes: 24
needs: [bash-moves]
---
## idea
The tree under your home holds thousands of files, and you rarely remember a whole path. You remember a piece: part of a file's name, or a word that stands inside it, or nothing exact, though you would know the file if you saw its name in a list. Those are three different questions, and the problem is that no single search answers all of them. This PC has one small tool for each.

```term fd
finds files and folders by name. It walks from the working folder down through every folder below it, tests each name against the text you give, and prints the paths that fit.
```

```term ripgrep
the command `rg`: finds text inside files. It makes the same walk, opens each file, tests every line, and prints the file, the number of the line and the line.
```

```term pattern
the text a search tool looks for. In `fd` and `rg` a few signs in it have a meaning of their own: `.` stands for any one character, `^` for the start and `$` for the end.
```

Both tools leave things out on purpose. They skip hidden names, the ones that start with a dot. Inside a git project they skip what its `.gitignore` file lists. `rg` also skips binary files, since they hold no lines to show. `-H` makes `fd` include hidden names; `--hidden` does it for `rg`.

Both judge capital letters by one rule. A pattern typed all in small letters fits any mix of capitals. One capital letter in the pattern makes the search exact.

The third tool is fzf, which you met behind `Ctrl+R`. It takes a list of lines, shows it, and narrows it while you type; the letters only have to appear in that order. `Enter` hands back the chosen line. On this PC fzf gives bash three keys:

- `Ctrl+T` lists the files and folders below you. The one you pick is written into your line at the cursor.
- `Alt+C` lists the folders below you. The one you pick becomes your working folder.
- `Ctrl+R` searches the history.

Typed alone, `fzf` lists your files by asking `fd` for them; `fzf -f text` prints what would match, without opening the list.

## example
Make three small files, then ask each tool. `printf` writes the text, and each `\n` in it is a newline.

```bash
mkdir -p ~/try/notes ~/try/books
cd ~/try
printf 'buy rice\ncall home\n' > notes/todo.txt
printf 'read chapter 3\nbuy tea\n' > notes/study.txt
printf 'chess book\n' > books/chess.txt
fd txt
rg buy
fzf -f stud
```

```output
books/chess.txt
notes/study.txt
notes/todo.txt
notes/todo.txt
1:buy rice

notes/study.txt
2:buy tea
notes/study.txt
```

`fd txt` printed every path whose name holds `txt`. `rg buy` found two lines in two files: under each file's name, the number of the line and the line. The two files may come in the other order, because `rg` reads several files at once on separate cores. `fzf -f stud` picked the one path that holds the letters s, t, u, d in that order.

The tools do not overlap. Ask each the other's question:

```bash
fd tea
rg todo
```

Both print nothing. No name holds `tea`: it is a word inside a file, and `fd` never opens files. No line holds `todo`: it is a name, and `rg` looks only at contents.

Now the case that surprises. Add one capital letter.

```bash
rg Buy
rg -i Buy
```

```output
notes/todo.txt
1:buy rice

notes/study.txt
2:buy tea
```

`rg Buy` printed nothing, and the output above is all from the second command. The files say `buy`. A pattern with a capital is exact, so `Buy` fits no line. `-i` switches the rule off: capitals never matter.

## deeper
fzf is a filter in the middle. It does not search the disk; something else makes the list:

```picture
 fd --type f --hidden ...  --lines-->  fzf  --chosen line-->  bash
                                        ^
                                        | you type: letters in order
                                     keyboard
```

When nothing is handed to it, fzf runs the command in the variable `FZF_DEFAULT_COMMAND`. It is exported in `~/.bashrc`, so fzf, a child of your shell, inherits it; `printenv FZF_DEFAULT_COMMAND` shows it. That command asks `fd` for hidden files too, which is why `fzf` lists a file that plain `fd` skips. For `Ctrl+T` and `Alt+C`, fzf walks the folders itself, hidden ones included. What `Ctrl+T` returns is put on your line by readline, as if you had typed it.

`fd` tests a name, not a path. `fd notes` prints the folder `notes/` and none of the files in it, because their own names do not hold `notes`.

Both tools start where you stand and go down. From `~/try/books`, `fd txt` finds one file. A folder as a last word moves the start: `fd txt ~/try`, `rg buy ~/try`.

The pattern is a small language, called a regular expression, which a later lesson teaches. One sign matters today. `.` fits any character, so `rg 3.5` finds `3.5` and also `315`. `rg -F` takes the pattern as plain text.

The `.gitignore` rule holds only inside a git project. In an ordinary folder such a file changes nothing. Inside a project it hides build results from every search, and `fd -I` or `rg --no-ignore` shows them again.

Skipping is also what makes both fast: hidden folders, ignored folders and binary files are never read, and the rest is shared among the cores. `rg` knows a binary file by a byte 0 in it, the sign from the lesson on text.

## exercise
Work in `~/try`.

1. Type `bat ` with a space after it, and press `Ctrl+T`. Type `ches`, press `Enter`, look at the line, and press `Enter` again.
2. Predict what each prints, then run them: `rg -l tea` (`-l` prints only the names of the files), `fd tea`, `fd notes`.
3. Press `Alt+C`, type `boo`, press `Enter`. Predict what `fd txt` prints now, and what `fd txt ~/try` prints. Come back with `cd ~/try`.
4. Change one thing. Make a file with `printf 'page 315\nprice 3.5\n' > notes/numbers.txt`. Predict what `rg 3.5` prints, then what `rg -F 3.5` prints. Remove the file again with `rm notes/numbers.txt`.

```hint
For each search ask: does this tool look at names or inside files, and where does it start? In step 4, read the pattern sign by sign: what does the dot stand for?
```

```answer
1. Ctrl+T writes the chosen path on the line: bat books/chess.txt
   Enter runs it, and bat shows the file: chess book

2. rg -l tea      notes/study.txt     the only file with that word
   fd tea         nothing: no name holds tea
   fd notes       notes/              the folder. The files in it are
                  not listed: fd tests each name, not the whole path.

3. Alt+C moved you: the prompt reads books $
   fd txt         chess.txt           the search starts where you stand
   fd txt ~/try   /home/you/try/books/chess.txt
                  /home/you/try/notes/study.txt
                  /home/you/try/notes/todo.txt

4. rg 3.5         notes/numbers.txt
                  1:page 315
                  2:price 3.5
   The dot fits any character, so 315 fits too.
   rg -F 3.5      notes/numbers.txt
                  2:price 3.5
   -F takes the dot as a dot.
```

## quiz
```quiz
q: You know a file's name contains "invoice". Another time you know only that a file contains the word "invoice". Which tool answers each question on this PC, and why are two tools needed?
a: `fd invoice` for the name, `rg invoice` for the word inside. `fd` tests the names of files and never opens them; `rg` reads the lines inside files and does not look at names.
```

```quiz
q: `rg report` finds lines that say Report, REPORT and report. `rg Report` finds only the lines that say Report. What rule decides?
a: A pattern typed all in small letters fits any mix of capitals. As soon as the pattern holds one capital letter, the search is exact. `-i` makes capitals never matter.
```

```quiz
q: In your home folder, `fd bashrc` prints nothing although the file `.bashrc` is there. Why, and what finds it?
a: The name starts with a dot, so the file is hidden, and `fd` skips hidden names. `fd -H bashrc` includes them.
```

```quiz
q: `rg 3.5` prints a line that says "page 315". Why does it match, and how do you search for the exact text 3.5?
a: In a pattern a dot stands for any one character, so `3.5` fits 3, any character, 5. `rg -F 3.5` takes the pattern as plain text.
```

```quiz
q: In fzf you type `ntd`, and the line `notes/todo.txt` stays in the list although "ntd" appears nowhere in it. Why?
a: fzf does not look for the letters side by side. A line fits when it holds the typed letters in the same order, with anything between them: n, then t, then d.
```

```quiz
q: You stand in `~/try/books` and run `rg buy`. It prints nothing, although files in `~/try/notes` hold the word. Why?
a: `rg` searches from the working folder downwards, and `notes` is not below `books`. Give the starting folder as the last word, `rg buy ~/try`, or move up first.
```

## mistakes
- Searching for a file's name with `rg`. It looks inside files and prints nothing. Names are a job for `fd`.
- Adding a capital letter out of habit. `rg Rice` no longer finds `rice`. Type the pattern in small letters, or add `-i`.
- Expecting hidden files in the result. `fd` and `rg` skip names that start with a dot. Add `-H` to `fd`, `--hidden` to `rg`.
- Treating the pattern as plain text when it holds a dot or another sign. The sign is read as part of the pattern language. Use `rg -F` for plain text.
- Handing text to `rg` through a `|` and expecting it to search your files. With a pipe it reads only what was passed in. Drop the pipe, or name a folder.

## recap
- `fd` tests names, `rg` tests lines inside files, and fzf narrows any list you give it.
- Both search from the working folder downwards, and skip hidden names, what a project's `.gitignore` lists, and (for `rg`) binary files.
- Small letters in a pattern fit any capitals; one capital makes the search exact.
- A pattern is not plain text: `.` fits any character, and `rg -F` switches that off.
- `Ctrl+T` writes a picked path into the line, `Alt+C` moves into a picked folder, `Ctrl+R` picks from the history.

## next
Next: `cd`, `ls` and `cat` again, because on this PC three newer tools stand behind those old names.
