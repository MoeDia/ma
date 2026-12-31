---
id: nvim-lsp
title: The editor understands code: language servers
part: programming
order: 782
minutes: 28
needs: [nvim-daily-keys]
---
## idea
Python tells you about a misspelt name only when the line that holds it runs, which may be the last line of a long program, or a line that runs once a month. Yet in Neovim a mark has stood beside such a line while you were still typing. An editor holds text. To know that `totl` is not a name, something must read the text as the language does: every definition, every use, every kind of value. That is a large program, and a different one for each language.

So it is not part of the editor at all.

```term language server
a separate program that reads the code of one language and answers an editor's questions about it: what is wrong here, where is this name defined, what could be typed next.
```

Neovim starts the server as a child process when you open a file of its language. From then on the two talk through a pair of pipes, in messages: Neovim sends the text and each change to it, asks questions, and draws the answers.

```term diagnostic
a problem that a language server reports: a place in the text, how serious it is, and a message. Neovim shows a letter at the left edge (E for an error, W for a warning) and the message at the end of the line.
```

Five servers are installed on this PC, and the loop at the end of the config turns them on: pyright for Python, clangd for C, rust-analyzer for Rust, lua-language-server for Lua and bash-language-server for Bash.

The keys that ask the questions are built into Neovim. They exist only in a buffer that a server reads:

```keys
K            what is the name under the cursor?
Ctrl+]       go to the place where it is defined; Ctrl+T comes back
grr          list every place that uses it
grn          rename it in all those places
]d           jump to the next problem; [d to the one before
Ctrl+W d     show this line's problem in a small window
```

The proposals for code in the completion list of the last lesson come from the server too.

One thing sets the server apart from every other program you have run on your files. The lesson on real files said that other programs read files, not buffers. That is true of the server as well: it never looks into Neovim. But Neovim sends it the text of the buffer, and every change as you make it. So the server knows what you have typed and not yet saved.

## example
Make a copy of the trip program and put a mistake into it:

```bash
cd ~/code/nvim
cp trip.py look.py
nvim look.py
```

```keys
G                    the last line
o                    a new line, in insert mode
print(totl(food))    a misspelt name
Esc                  an E stands at the left edge of the line
```

At the end of the line it says `"totl" is not defined`, and the status line shows `Diag E1`. Nothing was saved and nothing was run. See the program that found it. `$PPID` is the parent of the shell that `:!` starts, which is Neovim:

```keys
:!ps -o pid,ppid,args --ppid $PPID Enter    Neovim's children
```

```output
[No write since last change]
  PID  PPID COMMAND
26689 26678 node /usr/bin/pyright-langserver --stdio
26787 26678 ps -o pid,ppid,args --ppid 26678
```

Your numbers differ. Neovim has two children at this moment: the `ps` you asked for, and the server. `--stdio` says that it talks over its standard input and output. Now use it:

```keys
Enter          back to the text
gg             the first line
]d             the cursor jumps to totl
Ctrl+W d       a small window with the message; any motion closes it
ciw            delete the word
total Esc      the mark and the message are gone
2G             line 2
fs             the s of sum
K              a small window: what sum takes and what it gives back
G              the last line
$              its end
Ft             back to a t of total
Ctrl+]         line 1: the definition of total
Ctrl+T         back on the last line
grr            a list opens at the bottom: four places use total
:cclose Enter  the list closes
grn            the bottom line asks: New Name: total
Ctrl+U         empty the answer
add_up Enter   all four places now say add_up
:q! Enter      leave without saving
```

The rename changed the definition and three uses. Had the letters `total` also stood in a string or a comment, they would have stayed, because the server knows which words in the text are that name. A substitute with `:%s` knows only letters.

Now the case that surprises: what the server does not see. Each of these lines fails when Python runs it. Predict which of them get a mark:

```python
nights = [80, 95, 80]
print(len(nights, 2))
print(nights[5])
print(nights[0] / 0)
```

Only the second line gets one: `Expected 1 positional argument`. The server reads the code and never runs it. It knows that `len` takes one argument. It does not follow values, so it does not know that the list has three items or that dividing by zero fails.

## deeper
The two processes, and one real exchange between them, shortened:

```picture
 nvim                                         pyright-langserver
 (the buffer)                                 (its own copy)
      |                                               |
      |-- didOpen:  uri = ".../look.py",              |
      |             text = "def total(prices):\n..." ->|
      |-- didChange: the text after each edit ------->|
      |                                               |
      |-- id 2: textDocument/diagnostic ------------->|
      |<- id 2: message = '"totl" is not defined',    |
      |         start = { line = 8, character = 6 }   |
      |                                               |
      |-- hover? definition? rename? ---------------->|
      |<- an answer with the same id -----------------|
        a pipe each way; every message is JSON
```

The messages are the JSON of the lesson on JSON, written into a pipe as in the lesson on pipes. Each question carries a number, and the answer carries the same number, so many can be under way at once. Lines are counted from 0 in the messages: `line = 8` is line 9 on your screen. Because any editor can write such messages and any server can answer them, one server serves every editor, and Neovim needs no knowledge of Python.

The config's part is small. The plugin nvim-lspconfig is a folder of tables, one for each server: the command that starts it, the file types it reads, and the names that mark a project's top folder. `vim.lsp.enable` tells Neovim to use a table. `:checkhealth vim.lsp` shows the servers that run now and all five tables.

That top folder matters. A server looks upwards from your file for a marker such as `.git`. If it finds one, the folder is the project, and questions such as "where is this used?" cover every file below it. If not, the server knows only the files you have open.

On this PC the five differ in what they can do. The Bash server gives help and completion but marks no problems, because the checker it would call is not installed. The Rust server needs a project made by cargo. The Lua server reads every file as the Lua of the `lua` command. One line of the config tells it to accept the name `vim`, so that Lua files written for Neovim carry no warning on it. It accepts the name without knowing what the table holds.

Saving is one more question. The config's format plugin asks the server to put the buffer into a set layout before each `:w`. The servers for C, Rust and Lua do it; those for Python and Bash do not. For C and Lua the layout is the one this course prints: `~/.clang-format` asks for four spaces in C, and `~/.editorconfig` for two in Lua. So a file typed as printed stays as typed, and a line typed another way is put right as you save. `:ConformInfo` shows what applies to the buffer you are in.

## exercise
1. Open `look.py`. At the end, type the four lines of the example's last block. Predict, then check: how many diagnostics does the status line count? Jump between them with `]d` and `[d`.
2. Save with `:w` and run with `:!python3 %`. Predict first: which line stops the program, the marked one or the first of the three that fail?
3. Delete the four lines again and save. Put the cursor on `prices` in line 1 and rename it to `amounts` with `grn`. How many places changed? Predict, then try: does `u` undo all of them?
4. A project of two files. In a new folder `~/code/nvim/shop`, run `git init`. Write `prices.py` with the two lines of the function `total` from `trip.py`. Write `main.py` with `from prices import total`, an empty line, and `print(total([3, 4]))`. Run `python3 main.py`.
5. Open `nvim main.py`, put the cursor on a `total` with `/total`, and rename it to `add_up`. Type `:ls`. What does it show about `prices.py`, a file you never opened? Predict what `:w` followed by `:!python3 %` would print. Then type `:wa` instead, and run the program.
6. Change one thing, in your head: the folder has no `.git`. What would step 5 have changed, and what would `python3 main.py` say afterwards?

```hint
For step 2: Python runs lines in order and stops at the first one
that fails. For step 5: a rename is an edit to buffers, and other
programs read files. For step 6: with no marker, the server knows
only the files that are open.
```

```answer
1. One: Diag E1, on print(len(nights, 2)). The other two lines
   are right in form and wrong only in their values.

2. The marked line, because it comes first of the three:
   TypeError: len() takes exactly one argument (2 given)
   Remove it, and the next run stops at print(nights[5]) with
   IndexError: list index out of range. The server found one of
   three mistakes; running the program finds them one at a time.

3. Two places: the name in the brackets of line 1 and its use in
   line 2. One u undoes both: a rename arrives as one change.

4. python3 main.py prints 7.

5. :ls lists prices.py with h and +: the server said that the
   name is defined there, so Neovim loaded that file into a
   hidden buffer and changed it. Both buffers are changed and
   neither file is. :w would write main.py alone, and python3
   would stop with

   ImportError: cannot import name 'add_up' from 'prices'

   because the file prices.py would still say total. :wa writes
   both, and :!python3 % prints 7.

6. Without .git the server would know only main.py. The rename
   would change the two lines of main.py and leave prices.py
   alone, even after :wa. python3 would stop with the same
   ImportError as in step 5, and no :w could repair it: the
   definition would have to be renamed by hand.
```

## quiz
```quiz
q: In Neovim, a misspelt function name in a Python file is marked as "not defined" before the file is saved or run. Python itself was not started. What found the mistake, and how did it get the text?
a: A language server, a separate program that Neovim started as a child process. Neovim sends it the buffer's text when the file is opened and every change after that, as messages through a pipe. The server reads that copy as the language would and sends back the problems it finds.
```

```quiz
q: A language server marks `len(names, 2)` as an error but puts no mark on `names[5]`, although the list has three items and both lines fail when run. Why the difference?
a: The server reads the code and never runs it. That `len` takes one argument follows from its definition, which the server has read. Whether index 5 exists depends on the value the list holds at that moment, and values exist only while the program runs.
```

```quiz
q: In Neovim, why is renaming a function with the language server's `grn` safer than `:%s/total/add_up/g`?
a: The substitute changes letters: it also hits the same letters in strings, comments and longer names. The server knows which words in the text are that one name, by the rules of the language, changes only those, and does so in every file of the project.
```

```quiz
q: After a rename with a language server in Neovim, a second file that was never opened appears in `:ls` with a `+`. You save with `:w`, run the program, and get an import error. What happened and what is missing?
a: The name was also used in that file, so Neovim loaded it into a hidden buffer and changed it there. A rename edits buffers, and the program reads files. `:w` wrote only the buffer in the window, so one file has the new name and the other the old. `:wa` writes all changed buffers; then the files agree again.
```

```quiz
q: One Python language server works with many different editors, and one editor works with servers for many languages. What makes that possible?
a: They talk in an agreed form of messages: JSON, written through pipes, with questions such as "definition of the name at this place" and numbered answers. An editor needs to know the messages, not the language; a server needs to know the language, not the editor.
```

```quiz
q: A language server finds every use of a function when the file lies in a git repository, but only the uses in open files when it lies in a plain folder. Why?
a: A server looks upwards from the file for a marker of a project's top folder, such as `.git`. With a marker, it reads all files below that folder. Without one, it has no project and knows only the texts the editor has sent it.
```

## mistakes
- Taking "no marks" for "no mistakes". The server checks names, calls and kinds of value, not what the program does with its data. Run the program and its tests.
- Pressing `K` or `grn` in a text file and getting nothing useful. Those keys ask a server, and none reads plain text. They work in files of the five languages.
- Renaming across files and saving with `:w`. That writes one buffer. The other files are changed buffers that were never written, and the program fails on the old name. Type `:wa`.
- Typing a new name after `grn` without clearing the old one. The prompt starts with the old name in it, and the result is both joined. Press `Ctrl+U` first.
- Being surprised that a line you laid out your own way in a C, Rust or Lua file looks different after `:w`. The server put it into the set layout on the way. That is the config at work, and `u` shows what changed.

## recap
- A language server is a separate process that reads code as its language does; Neovim starts it and exchanges JSON messages with it through pipes.
- Neovim sends it the buffer's text and every change, so problems are marked while you type, before saving or running.
- `K`, `Ctrl+]`, `grr`, `grn`, `]d` and `Ctrl+W d` are questions to the server; the answers respect the language's rules for names.
- The server reads and never runs: mistakes that depend on values show only when the program runs.
- A marker such as `.git` tells the server where the project begins, and so how far its answers reach.

## next
Next: a whole coding session, where the finder, the server, a test, the diff and a commit each do one part of a single loop.
