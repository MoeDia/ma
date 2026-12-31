---
id: lua-modules-require
title: Lua modules and require
part: programming
order: 690
minutes: 24
needs: [lua-functions-closures]
---
## idea
A program that grows needs more than one file, and a file needs a way to offer its functions to another. Python's answer was `import`: run the file once and reach its top-level names with a dot. Lua has no special machinery for this. It builds the same thing from two parts you already have, a function and a table.

To Lua, a whole file is the body of one function. Running the file is calling that function. Its `local` names are the function's locals, and like any function it can end with `return`.

```term module
a Lua file that builds a table of functions and returns it. By habit the table is a local named `M`, and the file's last line is `return M`.
```

```term require
`require("shapes")` finds the file `shapes.lua`, runs it once, and returns what the file returned. Any later `require("shapes")` in the same run returns the same value without running the file again.
```

So `local shapes = require("shapes")` gives you the module's table, and `shapes.area(3, 4)` is a table lookup followed by a call. The name on the left is yours to choose.

Three things differ from Python.

Only what the file returns comes out. A `local` in the module stays inside its file: no other file can name it. In Python every top-level name of a module is reachable; in Lua, privacy is the default and the table `M` is the list of what is offered.

A name the module assigns without `local` is a different matter. It goes into the one global table, and every file of the program sees it. This is the strongest reason for the rule "always `local`".

The search starts from the folder you stand in, not from the folder of the program. Python looks beside the program's own file first. Lua tries a list of patterns, and the one that finds your files is `./?.lua`, where `.` is the current folder and `?` stands for the name.

The name is written without `.lua`. A dot in it means a folder: `require("shelf.words")` looks for `shelf/words.lua`.

## example
In `~/code/lua`, write the module `shapes.lua`:

```lua
print("loading shapes")
local M = {}

local function square(n)
  return n * n
end

function M.area(w, h)
  return w * h
end

function M.circle(r)
  return 3.14 * square(r)
end

return M
```

Then write `use.lua` beside it. Predict how often "loading shapes" appears, and the last line:

```lua
local shapes = require("shapes")
local again = require("shapes")
print(shapes.area(3, 4), shapes.circle(2))
print(shapes == again, package.loaded.shapes == shapes)
print(shapes.square, square)
```

```bash
lua5.4 use.lua
```

```output
loading shapes
12	12.56
true	true
nil	nil
```

The file ran once, though it was required twice. Both names point at one table, and the same table sits in `package.loaded` under the key `shapes`. `M.circle` could use `square`, because both were made in the same file. `use.lua` cannot: `square` is not a field of the table, and as a name it is a global nobody set.

Now the case that surprises. Run the same program from your home folder:

```bash
cd ~
lua5.4 code/lua/use.lua
```

The output begins with these lines, and lists a few more places:

```output
lua5.4: code/lua/use.lua:1: module 'shapes' not found:
	no field package.preload['shapes']
	no file '/usr/share/lua/5.4/shapes.lua'
	no file '/usr/share/lua/5.4/shapes/init.lua'
	no file '/usr/lib/lua/5.4/shapes.lua'
	no file '/usr/lib/lua/5.4/shapes/init.lua'
	no file './shapes.lua'
	no file './shapes/init.lua'
```

Lua found `use.lua`, because you gave its path. The module was looked for in every place on the list, and `./shapes.lua` now meant a file in your home folder. Go back with `cd ~/code/lua` and it works again.

## deeper
What `require(name)` does, in order:

```picture
 require("shapes")
    |
    v
 1. package.loaded["shapes"] holds a value? --yes--> return it
    | no
    v
 2. try each pattern of package.path, with ? replaced by the name:
       /usr/share/lua/5.4/shapes.lua    ...    ./shapes.lua
    none exists --> error "module 'shapes' not found", with the list
    |
    v
 3. read the first file found as one function, and call it
    |
    v
 4. store what it returned in package.loaded["shapes"]; return that
```

Every part is an ordinary value. `package.path` is a string of patterns with `;` between them, and `lua5.4 -e 'print(package.path)'` shows it. `package.loaded` is a table, and step 1 is a plain lookup in it. That is why a module is shared: every file that requires it is handed the one table from `package.loaded`, as every Python file that imports a module gets the one module. A change one file makes to a field is seen by all.

Because these are ordinary values, you can act on them. `package.loaded.shapes = nil` removes the entry, so the next `require` runs the file again and builds a new table. A program can add a place to search by putting a pattern in front: `package.path = "/home/you/code/lua/?.lua;" .. package.path`.

If the file returns nothing, step 4 stores `true`, since there must be something to find next time. The caller then holds `true` in place of a table, and the first use stops with "attempt to index a boolean value".

Lua's own libraries are entries in the same table. `package.loaded.string` is the table `string`. They were put there before your first line ran.

Neovim uses `require` unchanged and only searches elsewhere: in the `lua` folder inside each of its runtime folders. This PC's config has the line `require("lazy").setup({ ... })`. Read it with what you know: find the module `lazy`, get its table, read the field `setup`, and call it with one table as the argument. A pattern ending in `?/init.lua` lets a module be a folder: its `init.lua` is the file that runs.

## exercise
Work in `~/code/lua`.

1. Write the module `mathx.lua` with one function on `M`: `double(n)` returns `n * 2`. Write `calc.lua`, which requires it and prints `mathx.double(21)`. Run `lua5.4 calc.lua`.
2. In `mathx.lua`, add a `local function secret()` that returns 1, and a line `total = 0` with no `local`. Predict what `print(mathx.secret, secret, total)` at the end of `calc.lua` shows.
3. Put `print("mathx runs")` on the first line of `mathx.lua`. At the end of `calc.lua` add `local again = require("mathx")` and `print(again == mathx)`. Predict how often "mathx runs" appears.
4. Predict, then change one thing: put `package.loaded.mathx = nil` on the line before `local again`. What changes, and why?
5. Take that line out again, and delete `return M` from `mathx.lua`. Predict what happens, then run it. Put the line back afterwards.

```hint
mathx.lua starts with local M = {} and ends with return M. A local
stays in its file. A name without local goes into the global table
of the whole program. require looks in package.loaded first.
```

```answer
1. mathx.lua:

   local M = {}
   function M.double(n)
     return n * 2
   end
   return M

   calc.lua:

   local mathx = require("mathx")
   print(mathx.double(21))

   42

2. nil	nil	0
   secret is a local of the module's file: it is not a field of
   the table, and in calc.lua the bare name is an unset global.
   total was assigned without local, so it is a global, and
   calc.lua sees it.

3. Once, as the first line of the output, and the last line is
   true. The second require found the table in package.loaded
   and did not run the file.

4. "mathx runs" appears twice, and the last line is false. With
   the entry removed, require ran the file again, and the file
   built a new table. mathx still points at the old one.

5. mathx runs
   lua5.4: calc.lua:2: attempt to index a boolean value (local
   'mathx')

   The file ran but returned nothing, so require stored and
   returned true. true has no field double.
```

## quiz
```quiz
q: A Lua program calls `require("shapes")` in three different files. How many times does `shapes.lua` run, and how does Lua know?
a: Once. `require` first looks in the table `package.loaded` under the key "shapes". After the first run the module's value is stored there, and every later call returns it without running the file.
```

```quiz
q: A Lua module file has a helper written as `local function square(n)`. Why can a file that requires the module not call `square`, and how would the module offer it?
a: A file is run as one function, and its locals stay inside it. Only the returned table comes out. To offer the helper, store it in that table: `M.square = square`.
```

```quiz
q: `lua5.4 use.lua` works in the program's folder, but `lua5.4 code/lua/use.lua` from the home folder stops with "module 'shapes' not found". Why?
a: `require` searches the patterns in `package.path`, and the one that finds your own files is `./?.lua`, which starts at the folder you stand in, not at the program's folder. From home, `./shapes.lua` does not exist.
```

```quiz
q: A Lua module file ends without `return M`. What does `require` hand back, and what error follows?
a: `true`. The file returned nothing, and `require` stores `true` so that the module counts as loaded. The first use, such as `mathx.double(21)`, stops with "attempt to index a boolean value".
```

```quiz
q: Two Lua files both require the same module and one of them sets a field in the module's table. Does the other file see the change, and why?
a: Yes. Both were handed the same table from `package.loaded`. There is one table with two names, and a change to it shows through both.
```

```quiz
q: A Lua module assigns `count = 0` at its top level with no `local`. What is wrong with that, when the module works?
a: `count` becomes a global, a key in the one global table of the whole program. Any other file that uses a global `count` now reads or overwrites the same value. With `local` it stays inside the module.
```

## mistakes
- Forgetting `return M`. `require` gives back `true`, and the first call fails with "attempt to index a boolean value".
- Writing `require("mathx.lua")`. The dot means a folder, so Lua looks for `mathx/lua.lua`. Leave the ending out.
- Running the program from another folder. `./?.lua` starts where you stand. `cd` into the project's folder first.
- Leaving `local` off a helper or a variable in a module. It lands in the global table, where every file sees it and can break it.
- Editing a module and expecting a running program to notice. The table in `package.loaded` is from the first load. Start the program again.

## recap
- A file is run as one function; a module is a file that returns a table of what it offers.
- `require(name)` returns `package.loaded[name]` if it is there; otherwise it finds the file through `package.path`, runs it once, and stores the result.
- Locals of a module are private, its table is shared by all who require it, and its globals leak to everyone.
- The search for your own files starts at the current folder, and the name has no `.lua`.
- `require("name").setup({ ... })` in Neovim's config is a lookup, then a call with a table.

## next
Next: a project that puts strings, both kinds of table, a function and a module to work, counting the words of a text.
