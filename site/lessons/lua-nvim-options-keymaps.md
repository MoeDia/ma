---
id: lua-nvim-options-keymaps
title: Lua in Neovim: options and keymaps
part: programming
order: 790
minutes: 25
needs: [lua-iterators-metatables, nvim-daily-keys]
---
## idea
You have read your editor's config, and you know that a key is an entry in a table. So far both were things to look at. The next step is to make them: a setting the way you want it, a key that does a job of yours. The question each time is the same. Which Lua line does it, and what does Neovim keep after the line has run?

Two things in `vim` cover most of a config.

```term vim.o
the table through which Lua reads and sets Neovim's options. `vim.o.shiftwidth = 2` does what `:set shiftwidth=2` does. It stores nothing itself: its metatable passes every read and write on to Neovim.
```

```term vim.keymap.set
the function that makes one entry in a keymap table. It takes the mode, the keys, the action, and a table of extras such as `desc`, the entry's description.
```

The mode is a letter, `"n"` for normal and `"i"` for insert, or a list of letters. The keys are written as in the config: `<leader>` for the leader, `<C-s>` for Ctrl+S, `<CR>` for Enter. The action is one of two things. It can be a string of keys, as if you typed them. Or it can be a Lua function, and then Neovim keeps the function and calls it at every press. A function that is handed over to be called later is a callback, and since it can use the locals around it, it is the closure from the lesson on closures, put to daily use.

A line of Lua can reach Neovim in three ways, and they differ in when it runs:

- Typed after `:lua` in a running Neovim, it runs now, and is forgotten when Neovim closes. `:lua =vim.o.shiftwidth` prints a value.
- Written into `~/.config/nvim/init.lua`, it runs at every start.
- Written into a file of its own and run with `nvim -l`, it runs in a Neovim with no screen, which then ends. That is how these lessons practise.

```term nvim -l
`nvim -l file.lua` runs a Lua file inside Neovim without opening a screen, and then exits. With `--clean` in front, your config is left out, so the file starts from Neovim's own defaults.
```

Neovim's Lua is not the `lua` of the last lessons. It is LuaJIT, a fast Lua of the older 5.1 kind, built into the editor. The files look the same, and a handful of things differ. The deeper part lists them.

## example
In `~/code/lua`, write `opts.lua`. Guess each printed line before you run it:

```lua
print(vim.o.shiftwidth, vim.o.number)
vim.o.shiftwidth = 2
vim.o.number = true
print(vim.o.shiftwidth, vim.o.number)
print(rawget(vim.o, "shiftwidth"))

vim.g.mapleader = " "
local presses = 0
vim.keymap.set("n", "<leader>c", function()
  presses = presses + 1
  print("pressed " .. presses)
end, { desc = "count the presses" })

local entry = vim.fn.maparg("<Space>c", "n", false, true)
print(entry.lhs, entry.desc, type(entry.callback))
vim.cmd.normal(" c")
vim.cmd.normal(" c")
```

```bash
nvim --clean -l opts.lua
```

```output
8 false
2 true
nil
<Space>c count the presses function
pressed 1
pressed 2
```

The first line shows Neovim's own defaults, since `--clean` left your config out. The two assignments changed the options, as the second line shows. The third line is the metatable at work: `rawget` reads the table without its hooks and finds nothing in it. The value lives in Neovim.

`vim.fn.maparg` looks one entry up and returns it as a table. Its `lhs`, the keys, reads `<Space>c`: the word `<leader>` was replaced by the leader when the entry was made. Its `callback` is your function. `vim.cmd.normal(" c")` presses Space and c as if typed in normal mode, twice. Neovim found the entry and called the function each time, and the function still had its `presses`, though the line that made it had long finished.

The Lua server that reads along while you type knows nothing of Neovim: it reads every file as plain Lua. One line of your config, the one that begins `vim.lsp.config("lua_ls"`, tells it to accept the name `vim`. Without that line every `vim` here would carry the warning `Undefined global vim`, and for plain Lua the warning would be true. Try it:

```bash
lua opts.lua
```

```output
lua: opts.lua:1: attempt to index a nil value (global 'vim')
stack traceback:
	opts.lua:1: in main chunk
	[C]: in ?
```

The table `vim` exists only inside Neovim. Saving leaves the file as you typed it, because the listings here are in the layout the Lua server is set to: two spaces.

Now the case that surprises. An option is not always one value. Add these lines to the file, and predict the last two prints:

```lua
vim.cmd("edit one.txt")
vim.bo.shiftwidth = 4
vim.cmd("edit two.txt")
print(vim.bo.shiftwidth)
vim.cmd("buffer one.txt")
print(vim.bo.shiftwidth)
```

```output
2
4
```

`shiftwidth` belongs to a buffer. `vim.bo` sets it for the buffer you are in and for no other, so `two.txt` still had the 2 from above, and `one.txt` kept its 4.

## deeper
Where an option's value lives decides which table sets it:

```picture
 Neovim
 +-- global values ------------  vim.o.name    like :set
 |     scrolloff = 6, ignorecase = true, ...
 |
 +-- buffer one.txt -----------  vim.bo.name   like :setlocal
 |     shiftwidth = 4, expandtab, filetype
 +-- buffer two.txt
 |     shiftwidth = 2, ...
 |
 +-- window 1 -----------------  vim.wo.name   like :setlocal
       number, relativenumber, cursorline

 keymap table, normal mode
   keys        action                      extras
   <Space>c    function (your closure)     desc = "count the presses"
   <Space>q    "<Cmd>quit<CR>"             desc = "quit"
```

Some options are one value for the whole editor. Others exist once for each buffer, or once for each window, with a global value that new buffers and windows start from. `vim.o` sets the global value and the one of the place you are in, as `:set` does. `vim.bo` and `vim.wo` set only the local one. This is how a Python file can indent by four and another file by two in the same Neovim. Your Lua files do: the config sets 4 for the editor, and Neovim sets 2 for each Lua buffer, as `~/.editorconfig` asks. For an option that is a list, `vim.opt` takes and gives a Lua table: `vim.opt.rtp:prepend(lazypath)` in the config is such a call.

An entry in the keymap table is a small record: mode, keys, action, extras. `vim.keymap.set` writes one, replacing any entry with the same mode and keys, and `vim.keymap.del(mode, keys)` removes one. With `buffer = 0` among the extras, the entry exists for the current buffer only. Neovim makes the `K` of the language server that way at the moment a server attaches, which is why `K` shows no box in a plain text file.

What differs in Neovim's Lua, on this PC, from the `lua` command:

- Every number is a float. `10 / 2` prints `5`, and `3.0` prints as `3`. Whole numbers are exact only up to 2 to the power 53. There is no `math.type`, `math.tointeger` or `math.maxinteger`.
- `//` does not exist. Write `math.floor(a / b)`.
- `<const>` and `<close>` do not exist.
- The library `utf8` and the function `string.pack` do not exist.
- `string.format("%d", 2.5)` gives `2`, where `lua` raises an error.
- `print(a, b)` puts a space between the values, where `lua` puts a tab.

A line that uses none of these runs the same in both. That is worth keeping in mind for the last lesson of this part, where a module is tested with one and used in the other.

## exercise
1. Predict: `vim.o.number = true` is the Lua form of which `:set` command? And which `:lua` line shows the value of `scrolloff` in your running editor? Try the second in a Neovim started the usual way.
2. In a running Neovim with a file open, type `:lua vim.o.relativenumber = false`. What changes on the screen? Close Neovim and open it again. Is the change still there? Why?
3. Write `maps.lua`. Set the leader to Space and `shiftwidth` to 4. Bind `<leader>q` in normal mode to the string `"<Cmd>quit<CR>"` with `desc = "quit"`. Look the entry up with `vim.fn.maparg("<Space>q", "n", false, true)` and print the shift width and the entry's `lhs`, `rhs` and `desc` on one line. Run it with `nvim --clean -l maps.lua`.
4. Add a key for two modes at once: `<C-s>` in normal and insert mode runs `"<Cmd>write<CR>"`, with `desc = "save"`. Predict what `vim.fn.maparg("<C-s>", "i", false, true).desc` prints, and whether `vim.fn.maparg("<C-s>", "x")`, asked for the mode of marked text, is the empty string.
5. Change one thing: move the leader line below the `vim.keymap.set` for `<leader>q`. Predict what `entry.lhs` would be if you looked it up as `"\\q"`, and what the lookup of `"<Space>q"` gives now.
6. Predict, then add to the file and run: `print(7 / 2, 10 / 2, math.floor(7 / 2), utf8)`. What would `lua` print for the same line?

```hint
For step 2, think of when init.lua runs. For step 4, a list of
modes makes one entry in each of those tables and in no other.
For step 5, the word <leader> is replaced when the line runs, by
the leader of that moment, and the default leader is a backslash.
```

```answer
1. :set number. :lua =vim.o.scrolloff prints 6, the value your
   config set.

2. The numbers at the left become plain line numbers at once. In
   a new Neovim they are relative again: the :lua line changed
   the running editor only, and init.lua ran again at the start
   and set relativenumber to true.

3. and 4. maps.lua:

   vim.g.mapleader = " "
   vim.o.shiftwidth = 4
   vim.keymap.set("n", "<leader>q", "<Cmd>quit<CR>",
     { desc = "quit" })
   local k = vim.fn.maparg("<Space>q", "n", false, true)
   print(vim.o.shiftwidth, k.lhs, k.rhs, k.desc)

   vim.keymap.set({ "n", "i" }, "<C-s>", "<Cmd>write<CR>",
     { desc = "save" })
   print(vim.fn.maparg("<C-s>", "i", false, true).desc)
   print(vim.fn.maparg("<C-s>", "x") == "")

   nvim --clean -l maps.lua prints:

   4 <Space>q <Cmd>quit<CR> quit
   save
   true

   The entry was made in the tables for normal and insert mode.
   The table for marked text has none, and maparg gives "" for a
   key with no entry.

5. The entry is made with the leader of that moment, which is
   the default backslash: its lhs is \q. The lookup of <Space>q
   gives an empty table, so k.lhs is nil and the print shows
   4 nil nil nil. Setting the leader afterwards changes no entry
   that exists.

6. Neovim prints 3.5 5 3 nil: one kind of number, so 10 / 2
   shows as 5, and there is no utf8 table. lua prints
   3.5	5.0	3	table: 0x... with tabs between, a float for the
   division, and the utf8 library as a table.
```

## quiz
```quiz
q: In Neovim's Lua, a key is bound with `vim.keymap.set("n", "<leader>c", function() n = n + 1 end)`, where `n` is a local of the file. The file finished running long ago. Why can pressing the key still change `n`?
a: The function is a closure: it keeps the local `n` it was written next to as an upvalue. Neovim stored the function in its keymap table and calls it at every press, so the function and its `n` live as long as the entry does, long after the file's last line ran.
```

```quiz
q: In Neovim, what is the difference between typing `:lua vim.o.scrolloff = 10` in the running editor and writing `vim.o.scrolloff = 10` into `init.lua`?
a: The first runs now and changes the running editor; at the next start it is gone. The second changes nothing now, because `init.lua` already ran, and takes effect at every start from the next one on. The line is the same; when it runs differs.
```

```quiz
q: In Neovim's Lua, `vim.bo.shiftwidth = 4` is run while one file is shown. A second file is opened and still indents by 2. Why did the setting not carry over?
a: `shiftwidth` is an option that exists once for each buffer, and `vim.bo` sets it for the current buffer only. The second buffer started from the global value. `vim.o.shiftwidth = 4` would set the global value as well, as `:set` does.
```

```quiz
q: A Lua file runs correctly with `nvim -l` but fails with `lua`: "attempt to index a nil value (global 'vim')". Another runs with `lua` but fails in Neovim at a line with `//`. What explains both?
a: They are two different Lua programs. The table `vim` exists only inside Neovim. And Neovim's Lua is LuaJIT, of the older 5.1 kind, which has one number type and no `//` operator, while the `lua` command is 5.4. A file must fit the Lua that runs it.
```

```quiz
q: In Neovim, `vim.fn.maparg("<Space>w", "n", false, true)` returns a table for an entry that was made with the keys `"<leader>w"`. Why does the table say `<Space>w` and not `<leader>w`?
a: `<leader>` is not stored. When `vim.keymap.set` runs, it replaces the word with the leader key of that moment and stores the result. That is also why the leader must be set before the keys that use it.
```

## mistakes
- Setting an option with `vim.o` and expecting other buffers to follow, or with `vim.bo` and expecting all buffers to follow. Know where the option lives: `:help 'name'` says global, local to buffer, or local to window in its first lines.
- Making a key without `desc`. It works, and in a month `:FzfLua keymaps` shows a function with no words beside it. Write the description, always.
- Passing the result of a call as the action: `vim.keymap.set("n", "<leader>c", count())`. That runs `count` once, now, and binds what it returned. Pass the function itself, without brackets.
- Testing a file for Neovim with `lua`, or the other way round. The two differ: `vim` exists in one, `//` and `utf8` in the other.
- Binding a key that Neovim already uses, such as a plain `s` or `d`. The entry hides the built-in command. Ask first with `:verbose nmap` and the keys, and read `:help` for the key.

## recap
- `vim.o.name = value` sets an option; the table stores nothing and passes the write to Neovim. `vim.bo` and `vim.wo` set an option for one buffer or window.
- `vim.keymap.set(mode, keys, action, extras)` writes one entry into a keymap table; the action is a string of keys or a Lua function that Neovim calls at each press.
- A function given as an action is a closure, and keeps its locals for as long as the entry exists.
- The same line runs now with `:lua`, at every start in `init.lua`, and without a screen with `nvim -l`.
- Neovim's Lua is LuaJIT: floats only, no `//`, no `utf8`, and a `vim` table that plain `lua` lacks.

## next
Next: autocommands and commands of your own, where Neovim calls your function when something happens, not when a key is pressed.
