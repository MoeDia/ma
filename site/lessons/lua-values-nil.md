---
id: lua-values-nil
title: Lua values, local, and nil
part: programming
order: 640
minutes: 22
needs: [bash-pipes-redirects]
---
## idea
Neovim's settings and plugins are files in a second language, Lua. A second language is learnt fastest by asking where it differs from the first, and what rule lies behind each difference.

Much is as in Python. A value has a type, and `type(x)` names it. A name points at a value, so after `x = 3` you may write `x = "three"`. `and`, `or` and `not` are spelt the same. The look differs a little: `--` starts a comment, `~=` means "not equal", and a block ends with the word `end`. Indentation means nothing to Lua; it is there for you.

Three rules differ, and each one explains a bug you will meet.

The first is about where a name lives. In Python, an assignment inside a function makes a local name. In Lua, an assignment makes or changes a global name, unless the name was declared with `local`.

```term local
`local x = 1` makes a name that exists from that line to the `end` of the block it is in: a function, an `if`, a loop, or the whole file. A name assigned without `local` is global: every function and every file of the program can read and change it.
```

The second is about a name nobody set. Python stops with a NameError. Lua hands you a value.

```term nil
Lua's value for "nothing here", and the only value of its type. A name that was never given a value holds nil. So does a `local` declared without a value.
```

The third is about truth. In an `if`, only `nil` and `false` count as false. Every other value counts as true, and that includes `0` and the empty string `""`, which Python treats as false. Lua asks one question, "is there a value here?", and zero is a value.

`a or b` gives `a` unless `a` is `nil` or `false`; then it gives `b`. That makes `or` the usual way to write a default: `owner or "nobody"`.

Run a file with `lua first.lua`. On this PC `lua` is Lua 5.4; `lua -v` prints the version. An older Lua, 5.1, is also on the disk as `lua5.1`, because a part of Neovim needs it.

## example
Make a folder for Lua, and in it write `first.lua`. Guess each line of output before you run it:

```bash
mkdir -p ~/code/lua && cd ~/code/lua
nvim first.lua
```

```lua
local title = "Kokoro"
local pages = 248
local owner
print(type(title), type(pages), type(owner), type(print))
print(owner)
if 0 then print("0 counts as true") end
if "" then print("the empty string counts as true") end
if owner then print("yes") else print("nil counts as false") end
print(owner or "nobody", pages or 100)
```

```bash
lua first.lua
```

```output
string	number	nil	function
nil
0 counts as true
the empty string counts as true
nil counts as false
nobody	248
```

`print` puts a tab between its values. `owner` was declared and given nothing, so it holds `nil`, and the type of `nil` is called nil too. `print` itself is a value, of the type function. The last line shows `or` at work: `owner` is `nil`, so the second value is taken; `pages` holds a value, so it is kept.

Now the case that surprises. Write `typo.lua`, with two spelling mistakes left in on purpose:

```lua
local pages = 248
pagse = pages + 10
print(pages, pagse, pagees)
if pages > 100 then
  local long = true
  print(long)
end
print(long)
```

```output
248	258	nil
true
nil
```

No line failed. `pagse = ...` has no `local` and names nothing that exists, so Lua made a new global. Reading `pagees`, which nobody set, gave `nil`. The `long` made inside the `if` ended at that block's `end`. The last line asks for a different `long`, a global nobody set: `nil` again. Python has no blocks of this kind: there, a name made inside an `if` lives on after it.

## deeper
Both surprises come from one mechanism. Lua keeps every global name as a key in one table. A table is Lua's dictionary, and two lessons on you will use it for everything. This one is the global table, and it can be reached under the name `_G`.

```picture
 the global table, _G              locals of typo.lua
 +----------+-------------+        +-------+-------+
 | "print"  | a function  |        | pages |  248  |
 | "type"   | a function  |        +-------+-------+
 | "pagse"  | 258         |        inside the if block only:
 +----------+-------------+        +-------+-------+
   "pagees"  no such key: nil      | long  | true  |
   "long"    no such key: nil      +-------+-------+
```

A name is looked for among the locals of the block, then of the blocks around it, and last in the global table. Assigning to a global stores a key there. Reading a global looks the key up, and a table answers `nil` for a key it does not hold. That is the whole reason a misspelt name is silent: to Lua it is a question about a key, and "not there" is a fair answer.

```bash
lua -e 'x = 5  print(_G.x, _G.y, _G.print == print)'
```

```output
5	nil	true
```

Even `print` is only a key in that table. A local is not in any table. When Lua reads the file, it gives each local a numbered slot and turns every use of the name into that number. So a local is faster than a global, nothing outside its block can reach it, and two files can each have a local `count` without meeting.

The lesson on scope said that every Python name belongs to one table. Lua has the same idea with a different default: Python makes a name local to its function unless you say otherwise, and Lua makes it global unless you say `local`.

As Python does, Lua reads the whole file and checks its form before it runs one line. A missing `end` stops the file before anything prints. A misspelt name cannot be caught at that stage, because any name may be a global that some other file sets later.

The silence ends when `nil` is used: `nil + 1` stops with "attempt to perform arithmetic on a nil value", and calling a misspelt function stops with "attempt to call a nil value (global 'pritn')". Read such a message as "this name was never set".

## exercise
1. Predict the output of this file, then write it as `truth.lua` and run it:

```lua
local stock = 0
local note = ""
local owner
if stock then print("a") end
if note then print("b") end
if owner then print("c") end
print(stock or 10, owner or "nobody")
```

2. Write `vals.lua`: a local `title` holding "Emma", a local `pages` holding 474, and a local `owner` with no value. Print `title`, then `type(pages)`, then `type(owner)`. Add `if owner then print("lent out") else print("on the shelf") end`. Predict the four lines and run it.
3. Predict, then change one thing: give `owner` the value `false`. Which lines change? Then give it the value `0`.
4. Predict what this prints, and say where each printed value was stored:

```lua
local n = 1
if n then
  local n = 2
  m = n
end
print(n, m)
```

5. A setting may be `true`, `false` or not set, and not set should mean `true`. Why is `local quiet = setting or true` wrong? Write a correct test.

```hint
Only nil and false are false. A local ends at the end of its block,
and a second local with the same name hides the first only inside
that block. For step 5, try the line with setting = false in your
head: which value does or hand back?
```

```answer
1. a
   b
   0	nobody

   0 and "" are values, so both ifs run. owner is nil, so "c" is
   not printed. stock or 10 keeps the 0; in Python, 0 or 10 is 10.

2. local title = "Emma"
   local pages = 474
   local owner
   print(title)
   print(type(pages))
   print(type(owner))
   if owner then print("lent out") else print("on the shelf") end

   Emma
   number
   nil
   on the shelf

3. With false, the third line becomes boolean and the fourth stays
   on the shelf: false is the other false value. With 0, the third
   line is number and the fourth becomes lent out, because 0 counts
   as true.

4. 1	2
   The inner n is a second local that lives only inside the if; it
   held 2. m has no local, so it is a key in the global table and
   outlives the block. The outer n was never touched.

5. When setting is false, or skips it and hands back true: a
   setting that says no is read as yes. or cannot tell false from
   nil. Ask for nil alone:

   local quiet = setting
   if quiet == nil then quiet = true end
```

## quiz
```quiz
q: In Lua, which values count as false in an `if`, and what does `if 0 then print("yes") end` do?
a: Only `nil` and `false` are false. `0` is a value like any other, so the line prints yes. The same holds for the empty string.
```

```quiz
q: A Lua file has `local pages = 248` and later the line `pagse = pages + 10`, with a spelling mistake. Why does Lua not stop with an error?
a: An assignment to a name that was not declared with `local` makes a global. To Lua the misspelt name is a new key in the global table, holding 258. Nothing was wrong by its rules.
```

```quiz
q: In Lua, `local long = true` is written inside an `if` block. What does `print(long)` show after the block's `end`, and why?
a: nil. A local exists only up to the `end` of its block. After it, the name `long` is looked up as a global, and a global nobody set gives `nil`.
```

```quiz
q: In Lua, what does `print(count or 10)` show when `count` is 0, and why is that different from Python?
a: 0. `or` gives its first value unless that value is `nil` or `false`, and in Lua 0 counts as true. In Python 0 counts as false, so the same line gives 10.
```

```quiz
q: Why is reading a misspelt global name in Lua not an error, when the same mistake in Python is a NameError?
a: Lua's globals are keys in one table, and a table answers `nil` for a key it does not hold. The error comes only later, when the `nil` is used in arithmetic, indexed or called.
```

```quiz
q: A Lua run stops with "attempt to call a nil value (global 'pritn')". What does the message tell you?
a: The name `pritn` was never set, so reading it gave `nil`, and `nil` cannot be called. It is almost always a spelling mistake, here for `print`.
```

## mistakes
- Leaving out `local`. The name becomes a global that any function or file can overwrite, and a misspelt assignment makes a second variable without a word. Write `local` every time you make a name.
- Treating `0` or `""` as false, as in Python. The `if` runs. Compare with the value you mean: `if stock == 0 then`.
- Writing `!=`. Lua's sign for "not equal" is `~=`; `!=` stops the file with a syntax error before any line runs.
- Using `x or default` for a value that may rightly be `false`. `or` replaces `false` as well as `nil`. Test `x == nil`.
- Trying these lessons' code inside Neovim and reading the differences as mistakes. Neovim runs its own Lua of the older 5.1 kind, where a few things from these lessons are missing; a later lesson lists them.

## recap
- A name is global unless it is declared with `local`; a local lives to the `end` of its block.
- Globals are keys in one table, so a name nobody set reads as `nil` and a misspelt assignment makes a new global.
- Only `nil` and `false` are false; `0` and `""` are true.
- `a or b` gives `a` unless it is `nil` or `false`, which is how defaults are written.
- A message with "a nil value" in it means a name or a key was never set.

## next
Next: strings, where `#` counts bytes, two dots join, and `+` turns text into numbers.
