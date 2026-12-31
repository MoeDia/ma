---
id: nvim-use-cases
title: Editing real files
part: programming
order: 770
minutes: 25
needs: [nvim-moves, first-print]
---
## idea
Until now a session with Neovim was one file: `nvim trip.py`, edit, `:wq`. Real work is never one file. A program has a test beside it, data it reads, notes about it, and the answer to "where is that function used?" lies in a file you have not opened. Leaving the editor for each of these, to `ls`, to `rg`, to run the program, costs your place every time.

Three things are needed: to find a file without typing its path, to hold several files open and step between them, and to run other programs on what you are editing.

The first you have, from the config. Three keys open a list that narrows as you type, the same way fzf narrowed your history:

```keys
Space f    the files below the folder Neovim was started in
Space g    every line, in all those files, that holds what you type
Space b    the files that are open now
```

In each list, Up and Down choose, Enter opens the choice, and Esc closes the list.

The second is already how Neovim works. The lesson on never being stuck said that you edit a buffer, a copy of the file in memory. Neovim can hold many buffers at once. Opening a second file does not close the first: its buffer stays, with its unsaved changes, its undo history and its cursor place.

```term buffer list
all the buffers Neovim holds at the moment. `:ls` shows it, and `:e name` adds a file to it and shows that file.
```

The third is the command line again:

```term shell command
`:!` followed by a command line runs it in a shell and shows what it prints. Inside it, `%` stands for the name of the file you are in: `:!python3 %`.
```

One rule ties the three together, and it is the rule of the buffer. Neovim shows you buffers. Every other program, whether `python3`, `rg` or `git`, reads files. What you have typed and not written with `:w` exists for Neovim alone.

## example
Start Neovim with no file, in the folder of the last lessons. It opens on an empty buffer with a greeting:

```bash
cd ~/code/nvim
nvim
```

```keys
:pwd Enter     the bottom line shows /home/you/code/nvim
Space f        a list of the folder's files, and a look into one
tri            the list narrows to trip.py
Enter          trip.py opens
Space g        an empty list that waits
total          every line that holds total: file, line, column, text
Down Down      the marking moves, and the look into the file follows
Enter          that file opens, with the cursor on that line
:ls Enter      the buffer list
Enter          the list goes away
Ctrl+6         the other buffer is shown; press it again to return
```

The list from `Space g` held `plan.txt:5:1:Total: three nights` as well: a pattern in small letters finds capitals here too. The buffer list looked like this. Your numbers differ, and the second file is the one you chose:

```output
  7 #h   "trip.py"                      line 1
 14 %a   "verbs.py"                     line 7
```

`%` marks the buffer in the window and `#` the one before it, which is where `Ctrl+6` goes. `h` means hidden: held in memory but not on the screen. A `+` appears here when a buffer has unsaved changes.

Now run a program without leaving. Go to `trip.py` with `Ctrl+6` if you are not in it:

```keys
:!python3 % Enter    the program's two lines appear at the bottom
Enter                back to the text
```

```output
:!python3 trip.py
hotel 255
food 95

Press ENTER or type command to continue
```

Neovim put the file's name in place of `%` before the shell saw the line. Now the case that surprises. Make the second night cheaper, do not save, and predict the total:

```keys
5G                   line 5
f9                   the 9 of 95
ciw                  the number is gone
90 Esc               nights = [80, 90, 80]
:!python3 % Enter    which total?
```

```output
:!python3 trip.py
[No write since last change]
hotel 255
food 95
```

Still 255. `python3` is another program. It opened the file `trip.py`, and the file still says 95: your 90 is in the buffer. Neovim even says so in the second line. Press Enter, then `u` to take the change back.

A shell command can also give its output to the buffer, or take the buffer as its input:

```keys
:e five.txt Enter            the file from the lesson on moves opens
:%!sort Enter                five, four, one, three, two
u                            back to one, two, three, four, five
:r !python3 trip.py Enter    the program's two lines appear as text
u                            they are gone again
:qa Enter                    close everything
```

## deeper
One Neovim, and what it starts:

```picture
 nvim, a process started in ~/code/nvim
 +------------------------------------------------------------+
 | buffers in memory            window: shows one buffer      |
 |   trip.py    #h                                            |
 |   verbs.py   %a   <------->  what you see and edit         |
 |   five.txt    h +                                          |
 +------------------------------------------------------------+
     |              |                 |                |
  Space f        Space g         :!python3 %       :%!sort
     v              v                 v                v
   fd lists      rg reads         a shell, then     buffer lines
   the files     the files        python3 reads     go to sort's
     |              |             the FILE          stdin; its
     +--> fzf draws the list                        stdout comes
                                                    back as lines
```

The three finder keys are not new programs. `Space f` starts `fd`, and `Space g` starts `rg` again at every letter you type. As at the prompt, both skip what a project's `.gitignore` names. Their output is piped into fzf, which runs inside a window of Neovim. All of them are child processes of Neovim, as in the lesson on processes, so they start from Neovim's working folder. That is why you start `nvim` in the project's folder: every list begins there. `:pwd` shows the folder.

Since `rg` reads files, `Space g` cannot find a word that exists only in an unsaved buffer. It is the rule from the idea once more.

`:%!sort` is a pipe with the buffer at both ends. Neovim writes the lines of the range to the command's standard input and replaces them with what comes out of its standard output. With that, every filter of the lessons on text tools is an editor command: `:%!sort -u`, `:2,9!column -t`, or a script of your own. The range works as in the last lesson, and one `u` undoes the whole filter. `:r !command` is the half of it that only reads: the output is put below the cursor's line.

With many buffers, three commands change their meaning a little. `:w` writes only the buffer you are in; `:wa` writes all. `:q` closes the window, and Neovim with it when it is the last one, but it refuses while any buffer has unsaved changes and names that buffer in the message. `:qa` closes all, on the same condition.

A line typed in the command area has a history. `:` and then Up brings back the last command, so running the program again is three keys.

## exercise
Work in `~/code/python`, where `hello.py` from your first program prints `Konnichiwa` and one more line.

1. `cd ~/code/python`, then `cp hello.py hi.py`, then `nvim`. Open `hi.py` with `Space f`.
2. Change the greeting with `:%s/Konnichiwa/Hello/`. Do not save. Predict the first line `:!python3 %` prints, then run it.
3. Still without saving, predict: does `Space g` with `Konnichiwa` list a line of `hi.py`? Try it, and close the list with Esc.
4. Save with `:w`. Run the program again with `:` and Up. Then repeat step 3. What changed, and why?
5. Open `hello.py` from the list of `Space g`. Type `:ls`. Which buffer carries `%`, which `#`, and which key takes you back to `hi.py`?
6. Change one thing: in `hi.py`, with the cursor on line 1, run `:r !python3 %`. Predict what the buffer holds. Is the file changed? Undo with `u`.
7. Leave with `:qa`. If Neovim refuses, read which buffer it names, and decide between `:wa` and `:qa!`.

```hint
For steps 2 to 4, ask for each program whether it reads the
buffer or the file: the substitute changed the buffer, python3
and rg read the file. For step 6, the output of the command is
put into the buffer below the cursor's line.
```

```answer
2. Konnichiwa. Above it the output says
   [No write since last change]: python3 ran the file, and the
   file still holds the old word. The buffer says Hello.

3. Yes. rg reads the files on the disk, and hi.py on the disk
   still says Konnichiwa. hello.py is listed too.

4. After :w the program prints Hello. Space g now lists
   hello.py and not hi.py: the file changed at :w, and rg sees
   the file.

5. hello.py has %a: it is in the window. hi.py has #: it was
   there before. Ctrl+6 goes to the buffer marked #.

6. The buffer holds four lines:

   print("Hello")
   Hello
   I am learning Python
   print("I am learning Python")

   The two lines the program printed were put below line 1, as
   text. Only the buffer changed, and it is no longer a Python
   program: u takes the two lines out again.

7. After the u nothing is unsaved, and :qa closes Neovim. Had a
   buffer been changed, the message would be E37 and E162 with
   the buffer's name; :wa saves every buffer, :qa! drops them.
```

## quiz
```quiz
q: In Neovim you change a number in a Python file and, without saving, run it with `:!python3 %`. The output shows the old number. Why?
a: The change is in the buffer, Neovim's copy in memory. `python3` is a separate program that opens the file on the disk, and the file changes only at `:w`. Neovim prints "No write since last change" above the output as a warning. Save first, then run.
```

```quiz
q: In Neovim's `:!python3 %`, what is `%`, and who replaces it?
a: `%` stands for the name of the file in the current window. Neovim replaces it before it hands the line to a shell, so the shell runs `python3 trip.py`. The same sign in front of a command, as in `:%s`, is a range and means "every line": its place on the command line decides.
```

```quiz
q: In Neovim you open a second file with `:e` while the first has unsaved changes. What happens to those changes, and how do you see which buffers still need saving?
a: Nothing is lost. The first buffer stays in memory, hidden, with its changes and its undo history. `:ls` lists all buffers and marks a changed one with `+`. `:wa` writes them all.
```

```quiz
q: A Neovim buffer holds a list of names in random order. What does `:%!sort` do, step by step, and how is it related to a pipe in bash?
a: Neovim starts `sort`, writes every line of the buffer to its standard input, and replaces those lines with what `sort` writes to its standard output. It is a pipe with the buffer at both ends, so any filter that works in a bash pipe works here. `u` undoes it.
```

```quiz
q: On this PC, Neovim's key Space g searches the text of all files. You start `nvim` in your home folder instead of the project folder, and the search is slow and full of unrelated lines. Why?
a: The search is done by `rg`, started by Neovim as a child process, and a child starts in its parent's working folder. It searches everything below the folder Neovim was started in. Start Neovim inside the project's folder.
```

```quiz
q: In Neovim, `:ls` shows `3 %a "notes.txt"` and `5 #h + "plan.txt"`. What do `%`, `#`, `h` and `+` say?
a: `%` is the buffer in the current window and `#` the one shown before it, which Ctrl+6 switches to. `h` means hidden: in memory, not in a window. `+` means the buffer has changes that are not written to its file.
```

## mistakes
- Running the file without saving it. The program that runs is the file on the disk. Type `:w` first, and take the line "No write since last change" as the reminder it is.
- Starting `nvim` in the wrong folder and wondering why `Space f` shows the wrong files. The lists begin at the folder Neovim was started in. Check with `:pwd`, leave, `cd` to the project and start again.
- Opening a second terminal and a second Neovim for the second file. Two editors do not share buffers, registers or undo. Open the file in the one you have, with `Space f` or `:e`.
- Typing `:q!` because `:q` refused, without reading which buffer it named. A hidden buffer may hold an hour of unsaved work. Read the name, look at the buffer, then decide.
- Using `:%!` with a mistyped command. The buffer's lines are replaced by the error text. Press `u`, and test the command with `:!` first.

## recap
- Neovim holds many buffers at once; `:ls` lists them, `Space b` and `Ctrl+6` switch, and each keeps its own changes and undo history.
- `Space f` finds files and `Space g` finds lines, by running `fd` and `rg` from the folder Neovim was started in.
- `:!command` runs a program, with `%` for the current file's name.
- Other programs read files, not buffers: save before you run or search.
- `:range!filter` pipes buffer lines through a program and takes its output back.

## next
Next: the daily keys, where the keys behind Space, the windows and the completion list turn out to be entries in one table that Neovim looks up.
