---
id: lua-nvim-autocmds-commands
title: Lua in Neovim: autocommands and commands
part: programming
order: 800
minutes: 25
needs: [lua-nvim-options-keymaps]
---
## idea
A key runs your function when you press it. That covers what you remember to do. It does not cover what should happen every time, without you: tidy a file before each save, set the indent whenever a Lua file opens, redraw a status line when a server attaches. For those you would have to stand watch. Neovim can watch for you, because it already announces what it does.

```term event
a named moment in Neovim's work. `BufWritePre` comes before a buffer is written to its file, `BufWritePost` after it, `FileType` when a buffer's kind of file becomes known. `:help autocmd-events` lists them all.
```

```term autocommand
a function that Neovim calls each time an event happens. `vim.api.nvim_create_autocmd(event, options)` makes one. In the options, `pattern` narrows it to some files and `callback` is the function.
```

So an autocommand is the keymap of the last lesson with one part changed. There the entry said: on these keys, call this function. Here it says: on this event, call this function. Neovim keeps the entries in a table for each event and walks through it when the event comes. The callback gets one argument, a table about the event, with fields such as `file` and `buf`.

There is a third way to be called: by name.

```term user command
a colon command of your own. `vim.api.nvim_create_user_command(name, action, options)` makes one, and the name must begin with a capital letter, which keeps it apart from Neovim's own commands.
```

Key, event, name: three tables in Neovim, and each entry holds a function of yours. The work itself belongs in one plain function. The key, the autocommand and the command are three thin ways to reach it.

One more word is needed, because entries pile up.

```term augroup
a named group of autocommands. Making the group again with `clear = true` removes what it held, so a file that runs twice does not leave every autocommand in the table twice.
```

`vim.api` is Neovim's API: the functions it offers for other code to call. Their names all begin with `nvim_`, and `:help` knows each one with brackets: `:help nvim_create_autocmd()`.

## example
The job: cut the spaces at the ends of lines, before every save of a text file. In `~/code/lua`, write `events.lua`. The last lines play the user: they open two files, fill them and save.

```lua
local function trim()
  local lines = vim.api.nvim_buf_get_lines(0, 0, -1, false)
  for i, line in ipairs(lines) do
    lines[i] = line:gsub("%s+$", "")
  end
  vim.api.nvim_buf_set_lines(0, 0, -1, false, lines)
end

local group = vim.api.nvim_create_augroup("mine", { clear = true })

vim.api.nvim_create_autocmd("BufWritePre", {
  group = group,
  pattern = "*.txt",
  callback = function(ev)
    print("before the write: " .. ev.file .. ", buffer " .. ev.buf)
    trim()
  end,
})

vim.api.nvim_create_user_command("Trim", trim, { desc = "cut spaces" })

vim.cmd("edit log.txt")
vim.api.nvim_buf_set_lines(0, 0, -1, false, { "tea   ", "bread " })
vim.cmd("silent write")

vim.cmd("edit log.md")
vim.api.nvim_buf_set_lines(0, 0, -1, false, { "tea   ", "bread " })
vim.cmd("silent write")
vim.cmd("Trim")
print("[" .. vim.api.nvim_get_current_line() .. "]")
```

`trim` shows what a buffer is to Lua: a list of strings, one for each line. `nvim_buf_get_lines(0, 0, -1, false)` returns that list. The first `0` means the current buffer, and `0, -1` means from the first line to the last. `line:gsub("%s+$", "")` replaces a piece that fits a pattern: `%s+` is one or more blanks, and `$` ties it to the end of the string. Predict what the two files hold afterwards, then run it and look with `cat -A`, which shows each line's end as `$`:

```bash
nvim --clean -l events.lua
cat -A log.txt log.md
```

```output
before the write: log.txt, buffer 1
[tea]
tea$
bread$
tea   $
bread $
```

One save, one call: the pattern `*.txt` let the event through for `log.txt` and held it back for `log.md`. The callback ran before the write, as `Pre` says, so the file on the disk never had the spaces. `log.md` was written with them. `:Trim` then cleaned the buffer, as the line in brackets shows, but nothing saved after it, and the file kept its spaces: a buffer is not its file.

Now the case that surprises. A config is run more than once in practice, and a function that sets things up may be called twice. Write `twice.lua` and predict how many lines it prints:

```lua
local function setup()
  vim.api.nvim_create_autocmd("User", {
    pattern = "Ping",
    callback = function(ev)
      print("got " .. ev.match)
    end,
  })
end

setup()
setup()
vim.api.nvim_exec_autocmds("User", { pattern = "Ping" })
```

```bash
nvim --clean -l twice.lua
```

```output
got Ping
got Ping
```

One event, two lines. `User` is an event that Neovim never fires itself. It is there for code to fire by hand with `nvim_exec_autocmds`, under a name of its choosing in `pattern`. Each `setup()` added an entry, and Neovim called both. With a save in place of a print, every save would do its work twice. The exercise repairs it.

## deeper
What Neovim does when you type `:w` in a text file, with the example's entry in place:

```picture
 :w
  |
  v
 event BufWritePre -----> table of entries for BufWritePre
  |                        group    pattern   callback
  |                        Conform  *         format on save  <- called
  |                        mine     *.txt     your function   <- called
  v
 the buffer's lines are written to the file
  |
  v
 event BufWritePost ----> its entries, in the order they were made
  |
  v
 "log.txt" 2L, 10B written
```

Every entry whose pattern fits is called, in the order the entries were made, and each is handed a table like this one, printed with `vim.inspect`:

```output
{
  buf = 1,
  event = "BufWritePre",
  file = "log.txt",
  group = 26,
  id = 43,
  match = "/home/you/code/lua/log.txt",
  win = 1000
}
```

`match` is what the pattern was tested against. For file events that is the full path, and for `FileType` it is the kind of file, such as `lua`. `buf` is the buffer's number from `:ls`. Because the callback is a closure, it also has every local of the file that made it.

The first row of the picture is real. In your editor, `:autocmd BufWritePre` lists an entry in the group `Conform` with the words `[Format on save]`: that is all "format on save" is. `:autocmd LspAttach` shows the status line waiting for a server, to draw its `LSP +`. A running Neovim with your config holds about 330 such entries, and most of what feels built in is one of them. `FileType` entries are how a Python buffer gets a shift width of 4 while a text buffer keeps the global value. The two spaces of your Lua files arrive the same way: `:autocmd nvim.editorconfig` shows the entries that read `~/.editorconfig` whenever a file is opened.

An error inside a callback does not stop the rest. Neovim prints `Error in BufWritePre Autocommands` with the Lua message and the line, goes on to the next entry, and then writes the file. That is the right order for an editor, and it means a broken callback can fail at every save without stopping you, so read the message once.

This is the idea of `trap` from the lesson on bash's strict mode, made general. There, bash called your commands on one event, the script's end. Here a program with hundreds of events lets you put a function on any of them.

Two limits. A callback runs inside the editor, and nothing else happens until it returns: a slow one makes every save slow. And a callback that changes the buffer inside an event about changes can set off itself. Keep callbacks short, and let them call a function that does one thing.

## exercise
1. Predict: in `twice.lua`, the first line of `setup` becomes `local group = vim.api.nvim_create_augroup("mine", { clear = true })`, and the autocommand gets `group = group`. How many lines print now? Do it and run.
2. Change one thing: `clear = false`. Predict, run, and put `true` back.
3. Add an autocommand to the group, inside `setup`: on `FileType` with the pattern `"lua"`, its callback sets `vim.bo.textwidth = 72`, the width at which Neovim breaks a line you are typing, and prints `"a " .. ev.match .. " file: " .. ev.file`. After the lines that fire `Ping`, add `vim.cmd("edit x.lua")` and a print of `vim.bo.filetype` and `vim.bo.textwidth`, then the same two lines for `x.txt`. Predict the output. The two files are never written, so none appears on the disk.
4. Make a user command `Greet` that takes one word and prints `"hi "` and the word: give it the options `{ nargs = 1 }`, and read the word as `o.args` in a function with one parameter `o`. Run it with `vim.cmd("Greet you")`.
5. Predict what each of these prints, then add them: `print(pcall(vim.cmd, "Greet"))` and `print(pcall(vim.api.nvim_create_user_command, "greet", print, {}))`.
6. In your real editor, type `:autocmd BufWritePre`. Which group and which words in square brackets do you find? Then type `:lua vim.api.nvim_create_user_command("Hi", function() print("hi") end, {})` and `:Hi`. Close Neovim, open it, and type `:Hi` again. What happens, and why?

```hint
For step 2, clear = false makes the group if it is missing and
otherwise leaves it as it is. For step 5, pcall returns false and
the message when the call raises an error. For step 6, ask when
the line ran and where it was written down.
```

```answer
1. One line: got Ping. The second setup() made the group again
   with clear = true, which removed the first entry before the
   new one was added.

2. Two lines again. The group exists, nothing is removed, and
   the second entry is added beside the first. A group helps
   only when it is cleared.

3. and 4. The file, twice.lua:

   local function setup()
     local group = vim.api.nvim_create_augroup("mine",
       { clear = true })
     vim.api.nvim_create_autocmd("User", {
       group = group,
       pattern = "Ping",
       callback = function(ev)
         print("got " .. ev.match)
       end,
     })
     vim.api.nvim_create_autocmd("FileType", {
       group = group,
       pattern = "lua",
       callback = function(ev)
         vim.bo.textwidth = 72
         print("a " .. ev.match .. " file: " .. ev.file)
       end,
     })
   end

   setup()
   setup()
   vim.api.nvim_exec_autocmds("User", { pattern = "Ping" })

   vim.cmd("edit x.lua")
   print(vim.bo.filetype, vim.bo.textwidth)
   vim.cmd("edit x.txt")
   print(vim.bo.filetype, vim.bo.textwidth)

   vim.api.nvim_create_user_command("Greet", function(o)
     print("hi " .. o.args)
   end, { nargs = 1 })
   vim.cmd("Greet you")

   It prints:

   got Ping
   a lua file: x.lua
   lua 72
   text 0
   hi you

   Opening x.lua fired FileType with the match lua, and the
   callback set that buffer's text width. x.txt is of the kind
   text, the pattern did not fit, and its buffer kept Neovim's
   default of 0, which means that no line is broken.

5. Two lines, each wider than this box:

   false [string "?"]:480: nvim_exec2(), line 1: Vim:E471:
   Argument required: Greet
   false Invalid command name (must start with uppercase):
   'greet'

   With nargs = 1 the command insists on its one word. And a
   name in small letters is refused when the command is made.

6. The group Conform, with [Format on save]. When a language
   server is attached there is a second entry, made by Neovim
   for the server. :Hi prints hi. After a restart, :Hi gives
   E492: Not an editor command: Hi. The :lua line ran in that
   one editor and was written nowhere. To keep a command, its
   line must be in init.lua, which runs at every start.
```

## quiz
```quiz
q: A Neovim config makes an autocommand on `BufWritePre` with no group. The config file is run a second time in the same session. What happens at the next save, and what prevents it?
a: The callback runs twice, because the second run added a second entry beside the first. Putting the autocommand in an augroup made with `clear = true` prevents it: making the group again removes its old entries first.
```

```quiz
q: In Neovim, a keymap, an autocommand and a user command can all run the same Lua function. What differs between the three?
a: Only what sets the call off. A keymap calls the function when its keys are pressed, an autocommand when its event happens, a user command when its name is typed after a colon. Each is an entry in one of Neovim's tables that holds the function.
```

```quiz
q: A Neovim autocommand on `BufWritePre` removes the spaces at line ends. Why does the saved file never contain them, although the user typed them into the buffer?
a: `BufWritePre` is announced before the buffer is written. The callback changes the buffer's lines first, and then Neovim writes the buffer, already changed, to the file. On `BufWritePost` the file would have been written with the spaces.
```

```quiz
q: An autocommand in Neovim is made with `pattern = "*.txt"` on a file event. The user saves `notes.md`. Is the callback called? What is the pattern compared with?
a: No. For file events the pattern is compared with the file's name, and `notes.md` does not fit `*.txt`. For other events the pattern means something else: for `FileType` it is the kind of file, such as `lua`.
```

```quiz
q: In a running Neovim, a user command is made by typing a `:lua` line, and it works. After a restart it is gone. Why, and where must the line go?
a: A typed `:lua` line runs once in that editor and is stored nowhere. The table of commands is rebuilt at every start from what the config runs. The line belongs in `init.lua`, or in a module that `init.lua` requires.
```

## mistakes
- Making autocommands without a group, or with `clear = false`. Each further run of the file adds every entry again, and the work is done twice, then three times.
- Using `BufWritePost` to change what is saved. The file is on the disk by then. The change stays in the buffer and marks it as changed again. Use `BufWritePre`.
- Doing slow work in a callback. The editor waits for it at every event. Keep callbacks short.
- Naming a user command in small letters. Neovim refuses the name: it must begin with a capital.
- Forgetting `nargs`. Without it the command takes no argument and answers a word with `E488: Trailing characters`. Use `nargs = 1`, or `"*"` for any number of words.

## recap
- An autocommand is an entry in a table: on this event, for files that fit this pattern, call this function.
- The callback gets a table about the event: `file`, `buf`, `match` and more.
- An augroup made with `clear = true` keeps a file that runs twice from adding its autocommands twice.
- A user command is a function reached by a name with a capital letter; `o.args` holds what was typed after it.
- Put the work in one plain function; keys, events and commands only call it.

## next
Next: you put this to work in a plugin of your own, a Lua module that Neovim finds on its runtime path and that you test without the editor.
