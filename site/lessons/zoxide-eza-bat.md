---
id: zoxide-eza-bat
title: cd, ls and cat, a little smarter
part: system
order: 280
minutes: 24
needs: [fzf-fd-ripgrep]
---
## idea
`cd`, `ls` and `cat` are the three commands you type most, and each has a weak spot. `cd` wants the path every time, though you work in the same few folders. `ls` prints bare names and tells you nothing about them. `cat` pours a file onto the screen without a mark of where a line begins. The problem is to mend all three without learning three new names.

You know the mechanism that allows it: before bash looks for a program, it checks its aliases and functions. On this PC `~/.bashrc` puts a newer tool behind each old name.

```term zoxide
a program that keeps notes on the folders you visit, with a score for each, and answers a few typed letters with the folder that fits best.
```

**cd is zoxide.** A real path works as always: `cd ~/Documents`. Words that name no folder where you stand become a question to the notes: `cd docu` goes to the best-scoring folder whose own name holds `docu`, in capitals or not. zoxide knows only folders you have been in. `cd -` goes back to the folder before. `cdi` opens an fzf list of all the folders in the notes.

```term eza
a program that lists a folder as `ls` does, with colours, and with sizes and dates that are easy to read.
```

**ls is eza.** Four short names are aliases for it:

- `ls`: the names, folders first.
- `ll`: one line each, with kind, size, owner and date.
- `la`: the same, hidden names included.
- `tree`: the folders below you as a drawing, two levels deep.

```term bat
a program that shows a file as `cat` does, and can add colours for the language the file is written in, line numbers and a frame.
```

**cat is bat.** `cat file` runs `bat -pp`: the contents in colour, with no frame, no numbers and no stopping. `bat file` gives the full view: a frame, the file's name, a number before every line, and a pager when the file is longer than the window. Manual pages pass through bat too, which is why `man` shows colours.

## example
Teach zoxide a folder, leave, and come back by a piece of its name.

```bash
cd ~/Documents
cd /
cd docu
pwd
```

```output
/home/you/Documents
```

From `/`, `docu` names no folder, so the notes were asked, and `Documents` was in them from the first line.

Now the case that surprises. Try a folder you have never opened in a terminal, then visit it once and try again.

```bash
cd templ
cd ~/Templates
cd /
cd templ
pwd
```

```output
zoxide: no match found
/home/you/Templates
```

The folder was there all along. zoxide does not search the disk: it reads its notes, and a folder gets into the notes only by your standing in it.

Next, the listing and the two ways to read a file.

```bash
cd ~/try
ll notes
tree
cat notes/todo.txt
bat notes/todo.txt
```

```output
.rw-r--r-- 23 you 31 Dec 08:14 study.txt
.rw-r--r-- 19 you 31 Dec 08:14 todo.txt
.
├── books
│   └── chess.txt
└── notes
    ├── study.txt
    └── todo.txt
buy rice
call home
─────┬──────────────────────────────────────────────────────
     │ File: notes/todo.txt
─────┼──────────────────────────────────────────────────────
   1 │ buy rice
   2 │ call home
─────┴──────────────────────────────────────────────────────
```

In `ll`, the first sign is the kind: `.` for a file, `d` for a folder. The letters after it say who may read and change it, which a later lesson explains. Then come the size in bytes, the owner, the date of the last change and the name. Your dates differ, and bat's frame is as wide as your window.

## deeper
`type cd` shows that `cd` is a function. This is what it does:

```picture
 you type   cd docu
               |
 the function: is "docu" a folder from here?   yes --> go there
               | no
               v
 zoxide query docu        reads the notes in ~/.local/share/zoxide
               |             8.0  /home/you/Documents   <-- best fit
               |             4.0  /home/you/try
               v
 prints /home/you/Documents
               |
 bash's own builtin moves the shell there
```

zoxide is a separate program, so it cannot change the folder of your shell; only bash can. It prints a path, and the function hands that path to the builtin. Run `zoxide query docu` yourself and you get the path and stay where you are.

How do folders get into the notes? `echo $PROMPT_COMMAND` prints `_prompt; history -a;__zoxide_hook`. That variable holds what bash runs before every prompt, and here it is three things you have met: draw the prompt with its coloured `$`, red after a failure, add the last command to the history file, and tell zoxide where you now stand.

The score is the count of your visits, weighted by how fresh the last one is: multiplied by 4 within the last hour, by 2 within a day, halved within a week, and divided by 4 after that. `zoxide query -ls` prints every folder with its score. With several words, as in `cd try no`, each must appear in the path in that order, and the last one in the folder's own name.

bat and eza both ask one question before they print: is my output a terminal? A colour is bytes too: the byte 27 and a short code, which a terminal obeys and does not draw. In a file or a pipe those bytes would be rubbish. So when the output goes anywhere else, both write plain text. `head -n 1` keeps the first line of what it is handed, and `bat notes/todo.txt | head -n 1` gives `buy rice` with no frame.

Two limits. Aliases exist only in the shell you type in: a script that says `ls` or `cat` gets the old programs. And zoxide's answer is a guess: a short word can fit a folder you did not mean.

## exercise
1. Go to `~/try/notes` by its full path, then to `/tmp`. Predict where `cd notes` takes you from there, and try.
2. Predict the size of `todo.txt` in bytes before you look: it holds the lines `buy rice` and `call home`. Check with `ll`.
3. Show `todo.txt` once without and once with line numbers.
4. Predict what `cd no try` does from `/tmp`, and what `cd try no` does. Try both.
5. Change one thing: run `zoxide query -ls` and find `notes`. Leave and come back to it twice more with `cd /tmp` and `cd notes`, and predict its new score before you look again.

```hint
Count every character of the two lines, the spaces and the ends of the lines too. For step 4, the words must appear in the path in the order you type them. For step 5, each arrival counts as one visit, and a visit within the last hour counts four times.
```

```answer
1. cd ~/try/notes
   cd /tmp
   cd notes           the prompt reads notes $, and pwd prints
                      /home/you/try/notes: /tmp holds no folder named
                      notes, so zoxide's notes were asked.

2. 19. "buy rice" is 8 bytes and "call home" is 9, and each line ends
   with a newline byte: 8 + 1 + 9 + 1.
   ll                 .rw-r--r-- 19 you 31 Dec 08:14 todo.txt

3. cat todo.txt       the two lines, plain: cat is bat -pp
   bat todo.txt       the same lines in a frame, numbered 1 and 2

4. cd /tmp
   cd no try          zoxide: no match found
   cd try no          lands in /home/you/try/notes
   The path holds "try" before "no", not after it.

5. Each return adds one visit, and each visit of the last hour counts
   four times. If the line read 12.0 /home/you/try/notes, it reads
   20.0 after two more arrivals. Your numbers differ.
```

## quiz
```quiz
q: The program zoxide runs as a separate process. Why can it not move your shell into another folder, and how does `cd` on this PC still end up there?
a: A process can change only its own working folder. zoxide only prints the path of the best match; `cd` is a shell function that takes that path and gives it to bash's own builtin, which moves the shell.
```

```quiz
q: You have never opened `~/Videos` in a terminal. From `/` you type `cd vid` on this PC. What happens, and why?
a: `zoxide: no match found`. zoxide does not search the disk. It reads its notes of folders you have stood in, and `Videos` is not in them yet. Visit it once by its path.
```

```quiz
q: On this PC `cat` is the program bat, which can print colours and frames. Why does `cat list.txt | wc -l` still count the lines correctly?
a: bat checks whether its output is a terminal. Into a pipe or a file it writes only the plain bytes of the file, with no colour codes and no frame.
```

```quiz
q: Two folders fit `cd rep`. One you visited 30 times, the last time two weeks ago. The other you visited twice, both in the last hour. Which does zoxide choose?
a: The second. The score is the number of visits weighted by freshness: 30 divided by 4 is 7.5 for a last visit more than a week old, and 2 multiplied by 4 is 8 for one within the hour.
```

```quiz
q: On this PC, what is the difference between `cat notes.txt` and `bat notes.txt`?
a: Both are bat. `cat` is an alias for `bat -pp`: plain contents, never paged. `bat` alone adds a frame, the file's name and line numbers, and uses a pager when the file is longer than the window.
```

```quiz
q: After each command, before the prompt appears, bash on this PC runs what is stored in `PROMPT_COMMAND`. Name one thing that would stop working if that variable were emptied.
a: Any of three: the prompt would no longer be redrawn with the folder's name and the coloured `$`, commands would no longer be added to the history file at once, and zoxide would no longer learn the folders you visit.
```

## mistakes
- Expecting zoxide to find a folder you have never opened. It has no note of it. Go there once by its path.
- Typing a very short word, such as `cd n`. It may fit a folder you did not mean. Read the prompt after a jump, or use `cdi` and pick.
- Expecting line numbers from `cat`. Here `cat` is the plain view. `bat file` shows the numbers.
- Reading a long file with `cat` and losing the top. `cat` never pages. Use `bat file`, scroll, and leave with `q`.
- Copying a command with `ls` or `cat` into a script and expecting the look of your terminal. Scripts do not have the aliases and run the old programs.

## recap
- On this PC `cd` is a function around zoxide, `ls`, `ll`, `la` and `tree` are aliases for eza, and `cat` is an alias for `bat -pp`.
- zoxide notes every folder you stand in and scores it by visits and freshness; `cd word` jumps to the best fit, and a real path always wins.
- zoxide only prints a path; bash's builtin does the moving.
- bat and eza write colours to a terminal and plain text to a pipe or a file.

## next
Next: `*`, `?` and braces, the signs with which bash writes lists of file names for you before any program starts.
