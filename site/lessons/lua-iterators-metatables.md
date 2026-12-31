---
id: lua-iterators-metatables
title: Lua iterators and metatables
part: programming
order: 720
minutes: 28
needs: [lua-errors-pcall]
---
## idea
Two questions are still open. How does `for i, v in ipairs(t) do` work, when `ipairs` is only a function? And how does `title:upper()` find `upper`, when a string is not a table? The answers are alike: at fixed moments Lua calls something that you can supply.

The first moment is each turn of a `for ... in` loop. `for k in f do` calls `f()` before every turn. The value it returns goes into `k`, and the loop ends when that value is `nil`.

```term iterator
a function that returns the next value each time it is called, and `nil` when none is left. A closure is the natural way to write one: its upvalue remembers the place.
```

Python does this with `iter`, `next` and the StopIteration exception. Lua does it with a plain function and `nil`. That is one more reason a list cannot hold `nil`: to a loop, `nil` means "the end".

The second moment is when a table is asked for something it cannot do by itself.

```term metatable
an ordinary table attached to another table with `setmetatable(t, mt)`. When t cannot do what is asked, Lua looks in mt for a field with a fixed name that starts with two underscores, and uses what it finds.
```

```term __index
the metatable field Lua turns to when a key is read that the table does not hold. If `__index` is a table, the key is looked up there. If it is a function, Lua calls it with the table and the key, and its result is the answer.
```

You met this idea in Python: `len(x)` calls `x.__len__()`, and `==` calls `__eq__`. There the hooks live in the class. In Lua they live in the metatable, and the names are similar: `__index` for a missing key that is read, `__newindex` for a missing key that is assigned, `__tostring` for `print`, `__eq` for `==`, `__add` for `+`, `__call` for calling the table like a function.

`__index` is the one used most, for two jobs. A table of defaults stands behind a table of settings. And one table of functions stands behind many tables of data, which is how Lua makes objects that share methods.

For that second job there is one more piece of the colon. `function Book:left()` is short for `function Book.left(self)`, as `b:left()` is short for `b.left(b)`.

## example
In `~/code/lua`, write `upto.lua`. Predict the second line of output:

```lua
local function upto(n)
  local i = 0
  return function()
    i = i + 1
    if i <= n then
      return i
    end
  end
end

for k in upto(3) do
  io.write(k, " ")
end
print()

local step = upto(2)
local a, b, c = step(), step(), step()
print(a, b, c)
```

```bash
lua5.4 upto.lua
```

```output
1 2 3 
1	2	nil
```

`upto(3)` ran once and returned a closure. The loop called that closure four times. Three calls returned a number. In the fourth, `i` was 4, the `if` was false, and the function returned nothing, which the loop reads as `nil`. The last lines do the loop's work by hand: the third call gives `nil`.

Now a table that answers for keys it does not hold. Write `meta.lua` and predict the third line:

```lua
local defaults = { colour = "red", size = 9 }
local cfg = setmetatable({ size = 12 }, { __index = defaults })
print(cfg.size, cfg.colour, cfg.shape)
cfg.colour = "blue"
print(cfg.colour, defaults.colour)
cfg.colour = nil
print(cfg.colour)
for k, v in pairs(cfg) do print(k, v) end
print(getmetatable("").__index == string)
```

```output
12	red	nil
blue	red
red
size	12
true
```

`cfg` holds `size`, so 12 is its own answer and the 9 behind it is never asked for. It holds no `colour`, so Lua went to the metatable, found a table under `__index`, and looked there. `shape` is in neither. The assignment put `colour` into `cfg` itself and left `defaults` alone. Removing the key did not leave `nil`: the default showed through again. `pairs` walks only what `cfg` itself holds. The last line answers the second question of this lesson. Every string has a metatable whose `__index` is the table `string`, so `title:upper()` is a missing-key lookup that ends at `string.upper`.

## deeper
Reading `t.key`, in full:

```picture
 t.key
   |
   v
 t holds the key? ------------yes----> its value
   | no
   v
 t has a metatable with __index? --no--> nil
   | yes
   v
 __index is a table?   --yes--> start again at the top with that table
 __index is a function? ------> call it with (t, key); use the result
```

The hook is used only for a key the table does not hold. That is why a setting of your own wins over a default, and why the search can pass through several tables in a row.

One table of functions behind many tables of data is a class. In the lesson on classes, a dot looked in the object first and in its class second. Here you build that rule yourself:

```lua
local Book = {}
Book.__index = Book

function Book.new(title, pages)
  return setmetatable({ title = title, pages = pages, read = 0 }, Book)
end

function Book:left()
  return self.pages - self.read
end

local a = Book.new("Emma", 474)
a.read = 74
print(a:left(), rawget(a, "left"))
```

```output
400	nil
```

`a:left()` is `a.left(a)`. The table `a` holds no `left`, as `rawget` shows: it reads a key without any hook. Its metatable is `Book`, whose `__index` is `Book` itself, and there `left` is found. The data is in each book and the functions are in one place.

`__index` as a function computes the answer, and with `__newindex` it lets a table be a front for something else. Neovim's `vim.o` is such a table. It is empty. Reading `vim.o.shiftwidth` calls a function that asks the editor for the option, and assigning to it calls another that sets the option.

Two limits. `#` and `pairs` see only what the table itself holds, never what stands behind it. And `__newindex` is called only for a key that is not yet there; assigning to a present key stores as usual.

The loop has a fuller form, which saves a closure. `ipairs(t)` returns three values: a function, the table, and 0. Each turn the loop calls the function with the table and the last place, and gets back the next place and its value, or `nil` after the last.

## exercise
1. Predict, then check with `lua5.4 -e`: with `local t = setmetatable({}, { __index = { a = 1 } })`, what does `print(t.a, t.b, #t)` show?
2. Write `iter.lua`. `evens(n)` returns an iterator that gives 2, 4, 6 and so on up to `n`. Loop over `evens(6)` and print each number.
3. In the same file make `local opts = setmetatable({}, { __index = { tabs = 4 } })`. Print `opts.tabs`. Set `opts.tabs = 2` and print it. Then set `opts.tabs = nil` and predict the third print.
4. Predict what this iterator gives for the lists `{ "a", "b", "c" }` and `{ "a", false, "c" }`, and for a list of three whose second place was set to `nil`. Then try it.

```lua
local function each(t)
  local i = 0
  return function()
    i = i + 1
    return t[i]
  end
end
```

5. Write `strict.lua`: give the global table `_G` a metatable whose `__newindex` is a function taking the table and the name, which raises `error("no local for " .. name, 2)`. Below it, write `local pages = 248`, then the misspelt `pagse = pages + 10`. Predict what happens now, and which line the message names.

```hint
A hook is used only when the key is missing from the table itself.
A loop ends at nil and at nothing else. In step 5 the misspelt name
is a key that _G does not hold yet, so the assignment goes to
__newindex, and level 2 blames the line that made the assignment.
```

```answer
1. 1	nil	0
   a is found behind the table, b is nowhere, and # counts only
   what the table itself holds.

2. and 3. iter.lua:

   local function evens(n)
     local i = 0
     return function()
       i = i + 2
       if i <= n then
         return i
       end
     end
   end
   for k in evens(6) do
     print(k)
   end
   local opts = setmetatable({}, { __index = { tabs = 4 } })
   print(opts.tabs)
   opts.tabs = 2
   print(opts.tabs)
   opts.tabs = nil
   print(opts.tabs)

   It prints 2, 4, 6, then 4, 2 and 4, one on each line. The 2
   was stored in opts itself and hid the default. Removing it
   made the key missing again, so the default answered.

4. a b c for the first. For the second, a, false and c: false is
   a value, and only nil ends a loop. For the third, only a: the
   hole at place 2 is nil, and the loop takes it for the end.

5. setmetatable(_G, {
     __newindex = function(_, name)
       error("no local for " .. name, 2)
     end,
   })
   local pages = 248
   pagse = pages + 10

   lua5.4: strict.lua:7: no local for pagse

   and a traceback. Globals are keys of _G, and pagse was a new
   key, so the assignment called the hook. The silent mistake of
   the first Lua lesson is now an error at the line that made it.
   The local on line 6 never touches _G.
```

## quiz
```quiz
q: In Lua, how does a loop written as `for k in f do` know when to stop?
a: It calls `f()` before each turn and puts the result in `k`. When the result is `nil`, or nothing is returned, the loop ends. No other value ends it, not `false` and not 0.
```

```quiz
q: A Lua table `cfg` has a metatable whose `__index` is a table of defaults holding `colour = "red"`. After `cfg.colour = "blue"`, what do `cfg.colour` and the default hold, and why?
a: "blue" and "red". An assignment stores the key in `cfg` itself. `__index` is used only for reading a key that `cfg` does not hold, so the default is untouched and is now hidden.
```

```quiz
q: In Lua, a string is not a table, yet `("moon"):upper()` works. Through what does the lookup of `upper` go?
a: Through the metatable that all strings share. Its `__index` is the table `string`, so reading the key `upper` on a string ends at `string.upper`, and the colon passes the string as the first argument.
```

```quiz
q: In Lua, `Book.__index = Book`, and `a` is a table whose metatable is `Book`. What happens, step by step, in `a:left()`?
a: It means `a.left(a)`. `a` holds no key `left`, so Lua looks at its metatable's `__index`, which is the table `Book`, and finds `Book.left` there. That function is called with `a` as `self`.
```

```quiz
q: A Lua table has defaults behind it through `__index`. Why does `pairs` on the table not list the default keys?
a: `pairs`, like `#`, walks only what the table itself holds. `__index` is a hook for reading one missing key; it does not make the keys part of the table.
```

```quiz
q: A Lua iterator walks a list by returning `t[i]` for i = 1, 2, 3 and so on. The list is `{ "a", "b", "c" }` with place 2 set to `nil`. What does a loop over it reach, and why?
a: Only "a". At place 2 the iterator returns `nil`, and `nil` is the loop's sign for the end. The value at place 3 is never asked for.
```

## mistakes
- Ending an iterator with `false` or 0. Only `nil` ends the loop, so it runs for ever. Return nothing when the values are used up.
- Putting `__index` in the table itself instead of in its metatable. It is then an ordinary key and nothing looks at it. Pass it in the second argument of `setmetatable`.
- Forgetting `Book.__index = Book`. The objects get the metatable but no place to look, and `a:left()` stops with "attempt to call a nil value (method 'left')".
- Calling a method with a dot: `a.left()`. `self` is then `nil` and the body fails. Use the colon, which passes `a`.
- Expecting `#` or `pairs` to see defaults. They look at the table itself.

## recap
- `for k in f do` calls `f` each turn and stops at `nil`; an iterator is a function, usually a closure that remembers its place.
- A metatable is a table of hooks that Lua consults when a table cannot do what is asked.
- `__index` answers for missing keys only: a table there is searched, a function there is called.
- `Class.__index = Class` plus `setmetatable(obj, Class)` gives many tables one shared set of methods; `obj:m()` is `obj.m(obj)`.
- Strings find their methods the same way, and Neovim's `vim.o` is an empty table with hooks.

## next
Next: back to git for one tool, rebase, which replays the commits of a branch on top of newer work.
