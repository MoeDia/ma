---
id: nvim-his-config
title: Your editor's config, line by line
part: programming
order: 740
minutes: 25
needs: [nvim-never-stuck]
---
## idea
For many lessons Neovim has numbered your lines, closed your brackets and kept your undo history. None of that is fixed inside Neovim. A bare Neovim, started with `nvim --clean`, does none of it. Every editor has this problem: hundreds of behaviours that each person wants differently, which must be kept somewhere and applied at every start.

Many programs keep a list of `name = value` lines, as in the lesson on settings. Neovim's answer is stronger: its settings are a program. At every start it runs one Lua file, `~/.config/nvim/init.lua`, from the first line to the last, once. What that program did is your editor. You can read it now, because it is the Lua of the last lessons: tables, functions, `require`, `pcall`, a `for` over `ipairs`.

Inside Neovim, Lua has one global table that plain `lua` lacks: `vim`. Everything the file does goes through it.

```term option
one named setting of Neovim's, with a value: `number` is true or false, `scrolloff` is a number. `vim.o.name = value` sets one from Lua, and `:set name?` shows one.
```

```term leader
the key that begins your own key combinations. The file sets it to Space, so `<leader>f` in the file means Space, then f.
```

```term plugin
a folder of Lua files, kept outside Neovim itself, that adds one feature to the editor. On this PC each one is a git repository in `~/.local/share/nvim/lazy`.
```

The file has five parts, in this order:

1. The leader: one line, `vim.g.mapleader = " "`.
2. The options: about twenty lines of the form `o.name = value`.
3. The plugin manager: a few lines that fetch lazy.nvim, the plugin that manages the other plugins, if it is not there yet.
4. The plugin list: one call, `require("lazy").setup({ ... })`, with one table for each plugin.
5. The colours, and the language servers that read your code.

The order is not free. A program's line works with what the lines above it made, and a settings program is no different. The example shows what that means when two lines change places.

## example
Open the real file, to read and not to change. Keep it open beside this page:

```bash
nvim ~/.config/nvim/init.lua
```

Parts 1 and 2 are the top of the file:

```lua
vim.g.mapleader = " "
local o = vim.o
o.number = true
o.relativenumber = true
```

`vim.g` is a table of Neovim's global variables, and `mapleader` is the one Neovim reads when a key is written with `<leader>`. `local o = vim.o` is a second name for the options table, to save typing. Each line after it sets one option. Ask Neovim what the program left behind:

```keys
:set scrolloff?            the bottom line answers scrolloff=6
:verbose set scrolloff?    the same, and the file that set it last
Enter                      the message goes away
:help 'scrolloff'          what the option means; :q closes the help
```

Part 3 starts at `local lazypath`. `vim.fn.stdpath("data")` is `~/.local/share/nvim`. `vim.uv.fs_stat` gives `nil` for a path that does not exist, so the `if` runs only on the very first start: it clones lazy.nvim with git and checks out the exact commit that `lazy-lock.json` names. Part 4 is a table of tables. One entry of it:

```lua
{ "<leader>f", "<cmd>FzfLua files<cr>",     desc = "files" },
```

That is a key, what it runs, and a word about it. The extra spaces only line it up with the two entries below it. Part 5, near the end of the file, has a loop you can read whole. Its first line is one long line in the file, broken here to fit:

```lua
for _, server in ipairs({ "clangd", "rust_analyzer", "lua_ls",
  "bashls", "pyright" }) do
  pcall(vim.lsp.enable, server)
end
```

Leave with `:q`. Now a config of your own, three statements long, to test what order does. Save this as `init.lua` in `~/code/nvim`:

```lua
vim.g.mapleader = " "
vim.o.scrolloff = 6
vim.keymap.set("n", "<leader>f", "<cmd>FzfLua files<cr>",
  { desc = "files" })
```

`-u init.lua` starts Neovim with this file in place of yours, and `--headless` runs it with no screen. The two `lua` lines print an option, and what Space f does in normal mode:

```bash
cd ~/code/nvim
nvim --clean -u init.lua --headless \
  +'lua io.stdout:write(vim.o.scrolloff, "\n")' \
  +'lua io.stdout:write("[", vim.fn.maparg("<Space>f", "n"), "]\n")' +q
```

```output
6
[<Cmd>FzfLua files<CR>]
```

Now move the leader line to the end of the file, save, and predict the second answer before you run the same command again:

```output
6
[]
```

Space f does nothing. `vim.keymap.set` read the leader at the moment it ran, found none, and used Neovim's default leader, a backslash. The key was made as backslash f. The line that set the leader ran later and changed nothing that was already made. That is why the real file sets the leader before anything else.

## deeper
What happens between pressing Enter on `nvim` and the first screen:

```picture
 nvim starts
   |
   v
 runs ~/.config/nvim/init.lua, top to bottom, once
   |
   |  vim.g.mapleader = " "        a variable is set
   |  o.number = true ...          options are set
   |  rtp:prepend(lazypath)        one folder joins the runtime path
   |  require("lazy").setup(...)   each plugin's folder joins it too
   |  colorscheme("void")          colors/void.lua is found and run
   |  vim.lsp.enable(server)       servers will start for their files
   v
 shows the file you asked for

 ~/.config/nvim          yours: init.lua, colors/, lazy-lock.json
 ~/.local/share/nvim     fetched: lazy/ holds one folder per plugin
 ~/.local/state/nvim     made while you work: undo, swap files, logs
```

`vim.o` looks like a table of values, but it holds none. It has a metatable, as in the lesson on metatables. Reading `vim.o.scrolloff` runs its `__index` function, which asks Neovim for the option. Writing runs `__newindex`, which hands the value to Neovim, and Neovim checks it. That is why a wrong value fails on that line and not later.

```term runtime path
the list of folders Neovim searches for its Lua modules, colour schemes and help. `:set runtimepath?` shows it.
```

`require("lazy")` works by the rule you know from the lesson on modules, with one change: Neovim's `require` also looks in the `lua` folder of every entry on the runtime path. The line `vim.opt.rtp:prepend(lazypath)` puts lazy.nvim's folder first on that list, so the next line finds `lua/lazy/init.lua` inside it. Then lazy.nvim does the same for each plugin in the list. A plugin, seen from Neovim, is one more folder on the runtime path.

Not every plugin is loaded at start. The entry for fzf-lua carries `keys`, so lazy.nvim makes only the three keys and waits. The first press of one of them loads the plugin and then runs it. `:Lazy` shows which plugins are loaded and what loaded each one.

`lazy-lock.json` pins each plugin to one commit, by its hash, as in the lesson on commits. A fresh clone and yours are then the same code, and nothing changes until you ask with `:Lazy update`.

When a line fails, Neovim prints the file and the line and still starts, with whatever ran before the failure. One kind of mistake is different: if the file is not well formed Lua, nothing in it runs, as with a SyntaxError in Python.

## exercise
1. Open `nvim ~/.config/nvim/init.lua`. Predict from the file, then check with `:set name?`: the values of `shiftwidth`, `relativenumber` and `clipboard`. One answer is not what the file says: ask `:verbose set shiftwidth?` what set it. Which of the options you see makes `5j` land on the line marked 5 at the left?
2. `:Lazy` counts eight plugins: the seven of the list, and lazy.nvim itself. Predict from the list: one of them is not loaded right now. Which, and why? Type `:Lazy` and read the two headings, then close the list with `q`.
3. Press Space, then f. A list of files opens: close it with Esc. Open `:Lazy` again. What changed, and what does the text after the plugin's name tell you? Close with `q`, then leave with `:q`.
4. In `~/code/nvim`, write `broken.lua` with three lines: `vim.o.scrolloff = 6`, then `vim.o.shiftwidth = "four"`, then `vim.o.number = true`. Predict the two values the command below prints, then run it. Its first `\n` only puts the answer on a line of its own, below any error.
5. Change one thing: make line 2 `vim.o.shiftwidth = = 4`. Predict the two values again, then run the same command.

```bash
nvim --clean -u broken.lua --headless \
  +'lua io.stdout:write("\nscrolloff ", vim.o.scrolloff)' \
  +'lua io.stdout:write(" number ", tostring(vim.o.number), "\n")' +q
```

```hint
In step 2, look for the plugin whose table holds a list named keys.
In step 4, the lines above a failing line have already run, and the
lines below it never do. In step 5, ask whether the file is Lua at
all: Neovim must read the whole file before it can run line 1.
```

```answer
1. relativenumber and clipboard=unnamedplus, as the file says.
   For an on-or-off option, :set shows the bare name when it is on
   and the name with "no" in front when it is off. But
   shiftwidth=2, where the file says 4. :verbose names what set
   it last: /usr/share/nvim/runtime/plugin/editorconfig.lua.
   ~/.editorconfig is a settings file for the whole home folder,
   which editors read by themselves, and it says that Lua files
   are indented by two spaces. init.lua set 4 for the editor, and
   Neovim then set 2 for this one buffer, because it holds a Lua
   file. In a Python file the answer is 4.
   relativenumber makes each line show its distance from the
   cursor, so 5j lands on the line marked 5. number makes the
   cursor's own line show its real number.

2. fzf-lua. Its table has keys, so lazy.nvim made the three keys
   and left the plugin unloaded. :Lazy says Loaded (7) and
   Not Loaded (1), and lists fzf-lua with its three keys.

3. Now it says Loaded (8). The line for fzf-lua ends with
   <leader>f: the thing that loaded it was that key.

4. The screen shows an error, then the answer:

   Error in /home/you/code/nvim/broken.lua:
   E5113: Lua chunk: [string "?"]:221: Invalid 'shiftwidth':
   expected a valid type, got String
   stack traceback:
           [C]: in function 'nvim_set_option_value'
           [string "?"]:221: in function '__newindex'
           /home/you/code/nvim/broken.lua:2: in main chunk
   scrolloff 6 number false

   Line 1 ran, so scrolloff is 6. Line 2 failed, so line 3 never
   ran and number is still off. The traceback shows the metatable
   at work: your line 2 called __newindex, which called Neovim.
   The number 221 may differ on your PC.

5. Error in /home/you/code/nvim/broken.lua:
   E5112: Lua chunk: /home/you/code/nvim/broken.lua:2: unexpected
   symbol near '='
   scrolloff 0 number false

   The file is not well formed, so not one line ran: scrolloff is
   Neovim's own default, 0. A badly formed init.lua means an editor
   with no settings at all until you repair that line.
```

## quiz
```quiz
q: Neovim's settings file `init.lua` sets the leader key at its very top, before any key is defined. What would go wrong if that line were moved to the end of the file?
a: A key written with `<leader>` is built at the moment its line runs, with the leader that is set at that moment. With the leader line at the end, every key above it would be made with the default leader, a backslash, and Space followed by the letter would do nothing.
```

```quiz
q: In Neovim's Lua, `vim.o.scrolloff = "six"` fails at once, on that line. A plain Lua table would store any value. What makes `vim.o` different?
a: `vim.o` has a metatable. Writing a key runs its `__newindex` function, which hands the value to Neovim, and Neovim checks that it fits the option. Reading runs `__index`, which asks Neovim for the current value. The table itself stores nothing.
```

```quiz
q: A Neovim plugin is listed in `init.lua`, yet `:Lazy` shows it as not loaded after start. How can its keys still work?
a: The plugin manager made the keys at start without loading the plugin. The first press of one of those keys loads the plugin's folder and then runs the command. Plugins that are rarely used cost no start-up time that way.
```

```quiz
q: Line 30 of a Neovim `init.lua` calls a function that does not exist. Which settings does the editor have after it starts?
a: Those from lines 1 to 29. The file is a program that runs from the top; an error stops it at that line, Neovim prints the file and line, and starts with what had already run. Only a file that is not well formed Lua runs nothing at all.
```

```quiz
q: How does `require("lazy")` in Neovim find a module that lives in `~/.local/share/nvim/lazy/lazy.nvim`, a folder plain Lua knows nothing about?
a: Neovim's `require` also searches the `lua` folder of every entry on the runtime path. The config puts that folder on the runtime path first, with `vim.opt.rtp:prepend`, and then calls `require`.
```

```quiz
q: You change a line in `~/.config/nvim/init.lua` and save. The editor you are in behaves as before. Why?
a: Neovim runs the file once, at start. Saving changes the file on the disk, not what the running program already did. Close Neovim and start it again.
```

## mistakes
- Changing the file and expecting the change at once. The file ran when Neovim started. Leave and start Neovim again.
- Ignoring an error at start because the editor still opens. Everything below the failing line did not run, so keys and plugins may be missing. Read the file name and line number in the message and repair that line.
- Removing a plugin's table to tidy the file. Its keys and features go with it, and other lines may call it. Read what the plugin does first, and copy the file before you edit it.
- Putting a new line that uses `<leader>` above the leader line, or one that calls a plugin above the plugin list. A line can only use what the lines above it made.
- Editing files under `~/.local/share/nvim/lazy`. Those folders belong to the plugin manager, which replaces them on an update. Your own changes go in `init.lua`.

## recap
- Neovim's settings are a Lua program, `~/.config/nvim/init.lua`, run once at every start from top to bottom.
- Order matters: the leader comes before the keys, and the runtime path before `require`.
- `vim.o` is a table whose metatable passes every read and write to Neovim, so a wrong value fails on its own line.
- A plugin is a folder on the runtime path; lazy.nvim fetches each one at the commit the lock file names and loads some only when first used.
- An error stops the file at that line and the editor starts with what ran before it; a file that is not well formed runs nothing.

## next
Next: the editor's moves, the keys that take the cursor to the place you are looking at.
