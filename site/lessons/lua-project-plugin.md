---
id: lua-project-plugin
title: Project: a small Neovim plugin
part: programming
order: 810
minutes: 35
needs: [lua-nvim-autocmds-commands, lua-modules-require, lua-errors-pcall]
---
## idea
Your editor runs eight plugins, and each came from somewhere else. That can make a plugin look like a special kind of thing. It is not. You have every part already: a module is a file that returns a table, `require` finds it and runs it once, the runtime path tells Neovim's `require` where to look, and a command or a key is an entry that holds a function. A plugin is those parts in an agreed arrangement. In this lesson you make one: `:TopWords` shows the most frequent words of the buffer you are in.

The arrangement is a folder with a `lua` folder inside it, and the module in there:

```text
topwords/                    the plugin: this folder joins the runtime path
  lua/
    topwords/
      init.lua               found by require("topwords")
      words.lua              found by require("topwords.words")
  test.lua                   the test of the part that needs no editor
```

The counting is done. The word counter's module from `~/code/lua/wordfreq` does it, and the plugin takes a copy of that file. What remains is the plan of the new module, and that plan is the lesson. It has two layers.

```term pure function
a function whose result depends only on its arguments and which changes nothing outside itself. It does no reading and no printing, and it needs no editor. The same input always gives the same output, so it can be tested with one `assert`.
```

The first layer is pure: `top(text, limit)` takes a string and returns the lines to show. The second layer is the only one that touches Neovim: `show` reads the buffer and prints, and `setup` makes the command and the key.

```term setup
the function a plugin offers for switching it on: `require("name").setup(options)`. Loading the module only defines functions. Nothing in the editor changes until `setup` is called, and its one argument is a table of the user's choices.
```

The split pays twice. The pure layer can be tested by `lua` alone, in a second, with no screen. And the layer that needs the editor becomes so thin that reading it is enough to trust it.

## example
Make the folders, copy the counter in, and write the pure layer. In the plugin, the counter's module has the name `topwords.words`: the dot is a folder, as in the lesson on modules.

```bash
mkdir -p ~/code/lua/topwords/lua/topwords && cd ~/code/lua/topwords
cp ../wordfreq/words.lua lua/topwords/
nvim lua/topwords/init.lua
```

```lua
local words = require("topwords.words")

local M = {}

function M.top(text, limit)
  local counts = words.count(text)
  local names = words.ranked(counts)
  local lines = {}
  for i = 1, math.min(limit, #names) do
    local name = names[i]
    lines[i] = string.format("%-8s %3d", name, counts[name])
  end
  return lines
end

return M
```

Now the test, `test.lua`, in the plugin's top folder. Its first line adds the plugin's `lua` folder to the places where plain `lua` looks, as the lesson on modules showed:

```lua
package.path = "./lua/?.lua;./lua/?/init.lua;" .. package.path
local topwords = require("topwords")

local lines = topwords.top("The tea, the bread. THE end", 2)
assert(#lines == 2, "wanted 2 lines, got " .. #lines)
assert(lines[1] == "the        3", lines[1])
assert(lines[2] == "bread      1", lines[2])
assert(#topwords.top("", 5) == 0)
print("ok")
```

```bash
lua test.lua
nvim --clean -l test.lua
```

```output
ok
ok
```

The same file passed twice, under two different Luas: the `lua` command, and the LuaJIT inside Neovim, which is the one that will run the plugin. Run both every time. A line with `//` would pass the first and stop the second.

Now the case that surprises. The module works, so use it from Neovim as a plugin would be used. Write `try.lua` and predict its three lines:

```lua
local ok, err = pcall(require, "topwords")
print(ok, #err)

vim.opt.rtp:prepend(".")
local topwords = require("topwords")
print(topwords.top("tea and tea", 1)[1])
print(package.loaded["topwords.words"] ~= nil)
```

```bash
nvim --clean -l try.lua
```

```output
false 488
tea        2
true
```

The first `require` failed, though the file is two folders below you. `pcall` caught the error, a message of 488 characters that lists every place searched, and `lua/topwords/init.lua` is not among them. Neovim does not look in the folder you stand in. It looks in the `lua` folder of each entry on the runtime path. `vim.opt.rtp:prepend(".")` puts this folder on that path, and the same `require` then succeeds. That one line is what "installing a plugin" comes to. The last line shows that the counter came along: loading `topwords` ran its first line, which required `topwords.words`.

## deeper
The finished plugin, and who calls what:

```picture
 you type :TopWords 3          you press Space t
        |                             |
        v                             v
 command table                 keymap table        entries made by
  TopWords -> function          <Space>t -> function   setup(opts)
        |                             |
        +-------------+---------------+
                      v
        show(limit)                  touches Neovim:
          reads the buffer's lines   nvim_buf_get_lines, print
                      |
                      v
        top(text, limit)             pure: string in, list out
          words.count, words.ranked  tested by test.lua, no editor
```

Everything above the last box is thin. `show` has four lines and no decision in it except which limit to use. That is the aim of the plan: push every decision down into the pure layer, where a test can reach it, and leave above it only code that is too plain to be wrong.

Why `setup`, and not work done when the module loads? Because loading should be safe. `test.lua` required the module under plain `lua`, where no `vim` exists, and nothing went wrong, because `vim` appears only inside functions that the test never calls. A line with `vim` at the top level of `init.lua` would run during `require` and stop the test. It would also take the choice from the user: with `setup`, the config decides whether the plugin is switched on, and with which options.

You have used this agreement all along. In your config, the entry for gitsigns ends in `opts = {}`. It means: put that plugin's folder on the runtime path, then call `require("gitsigns").setup({})`. The plugin manager does for its folders what your `rtp:prepend` and `setup` do for one.

The options are kept in a local table of the module, `options`. `setup` writes it and `show` reads it: both are closures over the same upvalue. And since `require` runs a module once and stores it in `package.loaded`, there is one such table for the whole editor.

Two limits, both inherited. The counter knows only the letters a to z, so `café` counts as `caf`, as the word counter's lesson showed. And `show` prints, so more lines than the message area holds end in a "Press ENTER" prompt. A plugin that showed its result in a window of its own would need more of the API. The plan would not change.

## exercise
Work in `~/code/lua/topwords`.

1. Add the editor layer to `init.lua`. Below `local M = {}`, a local table `options` with `limit = 5`. A function `M.show(limit)`: it reads the buffer's lines with `vim.api.nvim_buf_get_lines(0, 0, -1, false)`, joins them with `table.concat(lines, "\n")`, calls `M.top` with the given limit or else `options.limit`, and prints the result joined with `"\n"`. A function `M.setup(opts)`: it stores `opts.limit` if there is one, makes the command `TopWords` with `nargs = "?"`, which means one word or none, and, if `opts.key` is set, binds that key in normal mode to a function that calls `M.show()`.
2. Predict: does `lua test.lua` still pass, now that the file is full of `vim`? Run both tests.
3. Replace the contents of `try.lua`: set the leader to Space, put `.` on the runtime path, require the plugin, and call `setup({ limit = 2, key = "<leader>t" })`. Then `vim.cmd("edit ../wordfreq/note.txt")`, `vim.cmd("TopWords")`, `vim.cmd("TopWords 1")` and `vim.cmd.normal(" t")`. Predict the five lines of output, then run `nvim --clean -l try.lua`.
4. Predict, then change one thing: add the line `vim.g.topwords = true` directly below `local M = {}`. Run `lua test.lua`. Take the line out.
5. Use it in your real editor, for one session. Open `nvim ~/code/lua/wordfreq/note.txt`. Type `:TopWords` first: what does Neovim say? Then type `:set rtp^=~/code/lua/topwords`, then `:lua require("topwords").setup({ key = "<leader>t" })`, then `:TopWords` and `Space t`. Ask where the key came from with `:verbose nmap <Space>t`.
6. Keep it, if you want it. In `~/.config/nvim/init.lua`, add one line to the plugin list, directly above the line that reads `}, {`. The line is `{ dir = "~/code/lua/topwords", opts = { key = "<leader>t" } },`. Start Neovim again and type `:Lazy`. What has changed in its first lines? To undo, delete the line.

```hint
In setup, begin with opts = opts or {} so that setup() with no
argument works. The command's function gets a table o, and
tonumber(o.args) is nil when no number was typed, which is what
show wants for "use the default". For step 4, ask which lines of a
module run during require.
```

```answer
1. init.lua, complete:

   local words = require("topwords.words")

   local M = {}

   local options = { limit = 5 }

   function M.top(text, limit)
     local counts = words.count(text)
     local names = words.ranked(counts)
     local lines = {}
     for i = 1, math.min(limit, #names) do
       local name = names[i]
       lines[i] = string.format("%-8s %3d", name, counts[name])
     end
     return lines
   end

   function M.show(limit)
     local buffer = vim.api.nvim_buf_get_lines(0, 0, -1, false)
     local text = table.concat(buffer, "\n")
     local lines = M.top(text, limit or options.limit)
     print(table.concat(lines, "\n"))
   end

   function M.setup(opts)
     opts = opts or {}
     options.limit = opts.limit or options.limit
     vim.api.nvim_create_user_command("TopWords", function(o)
       M.show(tonumber(o.args))
     end, { nargs = "?", desc = "show the most frequent words" })
     if opts.key then
       vim.keymap.set("n", opts.key, function()
         M.show()
       end, { desc = "show the most frequent words" })
     end
   end

   return M

2. Both print ok. The word vim stands only inside show and
   setup. Defining a function does not run its body, and the
   test calls only top.

3. try.lua:

   vim.g.mapleader = " "
   vim.opt.rtp:prepend(".")
   local topwords = require("topwords")
   topwords.setup({ limit = 2, key = "<leader>t" })

   vim.cmd("edit ../wordfreq/note.txt")
   vim.cmd("TopWords")
   vim.cmd("TopWords 1")
   vim.cmd.normal(" t")

   the        6
   and        2
   the        6
   the        6
   and        2

   Two lines from the command with the limit that setup stored,
   one from the command with its own limit, two from the key.

4. lua: ./lua/topwords/init.lua:4: attempt to index a nil value
   (global 'vim')
   The line is at the top level, so require runs it, and plain
   lua has no vim. The test of the pure layer is broken by a
   line that has nothing to do with it.

5. First E492: Not an editor command: TopWords. Nothing has
   called setup, so the command table has no such entry. After
   the two lines, :TopWords shows

   the        6
   and        2
   boat       2
   bread      2
   is         2

   and Space t shows the same. :verbose nmap <Space>t names the
   function by its file, ~/code/lua/topwords/lua/topwords/init.lua,
   with the description below it. In a new Neovim all of it is
   gone: the two lines ran in one editor only.

6. :Lazy now begins with Total: 9 plugins, and topwords stands
   under Loaded. The plugin manager put the folder on the
   runtime path and called setup with your opts, as it does for
   the others. The lock file does not change: a folder
   given with dir is not fetched from anywhere. Saving changed
   no other line of init.lua: the file is already in the layout
   the Lua server is set to. If Neovim starts with an error
   after the edit, open the file with
   nvim --clean ~/.config/nvim/init.lua and compare your line
   with the one above.
```

## quiz
```quiz
q: A Lua module for Neovim is split into a function that turns a string into a list of lines, and a function that reads the buffer and prints. Why is that split worth making?
a: The first function is pure: it needs no editor, so a plain test can call it with known text and compare the result. All decisions can live there. The second function is then a few plain lines that only pass data in and out, short enough to check by reading.
```

```quiz
q: In Neovim, `require("topwords")` fails with "module not found", although the file `lua/topwords/init.lua` lies below the current folder. What is missing, and which line supplies it?
a: The folder that holds `lua` is not on the runtime path. Neovim's `require` searches the `lua` folder of each runtime path entry, not the folders below the current one. `vim.opt.rtp:prepend(folder)` adds it, and a plugin manager does the same for each plugin.
```

```quiz
q: Why do Neovim plugins written in Lua offer a `setup(options)` function, when they could do their work as soon as the module is loaded?
a: So that loading is harmless and switching on is a choice. `require` then only defines functions, which lets a test load the module with no editor at all, and the user's config decides whether to call `setup` and with which options.
```

```quiz
q: A Lua module meant for Neovim has the line `vim.g.ready = true` at its top level. Its pure functions are tested with the plain `lua` command. What happens, and why?
a: The test stops at `require` with "attempt to index a nil value (global 'vim')". Top-level lines run when the module is loaded, and plain `lua` has no `vim` table. Inside a function body the same line would do no harm until that function is called.
```

```quiz
q: A test file for a Neovim plugin's pure Lua code passes with `lua test.lua`. Why run it with `nvim --clean -l test.lua` as well?
a: The plugin will run in Neovim's own Lua, LuaJIT, which differs from the `lua` command: it has no `//` operator and no `utf8` library, for example. Code can pass under one and fail under the other, so the test must also pass under the Lua that will run it.
```

## mistakes
- Putting the module beside `test.lua` and not under `lua/NAME/`. Plain `lua` finds it there, and Neovim never does. The `lua` folder is where Neovim's `require` looks.
- Letting a line with `vim` run at the top level of the module. The module can then be loaded only inside Neovim, and its tests need the editor. Keep `vim` inside functions.
- Making the command or the key when the module loads. The user can no longer choose. Make them in `setup`.
- Testing only through the editor. Each check then needs a buffer, a command and your eyes. Put the decisions in a pure function and `assert` on its result.
- Writing `opts.limit` in `setup` without `opts = opts or {}`. `setup()` with no argument then stops with an attempt to index a nil value.

## recap
- A plugin is a folder on the runtime path with a module under `lua/NAME/`; `require("NAME")` finds `init.lua` there.
- Split the module: pure functions that compute, and a thin layer that touches the editor.
- `setup(options)` switches the plugin on; loading alone changes nothing.
- Test the pure part with `lua` and with `nvim --clean -l`, because the two Luas differ.
- The plugin manager's `opts = {}` means: put the folder on the runtime path and call `setup` with this table.

## next
Next comes a new language with a different idea, SQL: a table, and the question you ask it.
