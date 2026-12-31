---
id: lua-errors-pcall
title: Lua errors and pcall
part: programming
order: 710
minutes: 25
needs: [lua-modules-require]
---
## idea
In Python an exception is a value that climbs the call stack, ending each function on its way, until a `try` catches it or the program stops. Lua has the same climb. What differs is how you raise and catch, and how seldom you need to.

```term error
`error(value)` stops the running function, and each function that called it in turn, until something catches the value. The value is usually a string. Lua puts the file name and line in front of a string, so you can see where it was raised.
```

Lua has no `try` statement. Catching is done by an ordinary function that calls another function for you.

```term pcall
`pcall(f, a, b)` calls `f(a, b)` and always returns. If the call went well, it returns `true` and then f's results. If an error was raised anywhere inside, it returns `false` and the error value. The name is short for protected call.
```

So the pattern is `local ok, result = pcall(f, x)`, then `if not ok then`. There is no `except ValueError:`. One `pcall` catches every error, and you look at the value to decide what it was. If it is not yours to handle, pass it on with `error(value, 0)`.

The second difference is a habit of the language. A failure that a correct program must expect, such as a file that is not there or text that is not a number, is not raised at all. The function returns `nil`, and often a message as a second result. `tonumber("lots")` gives `nil`. `io.open("nothing.txt")`, which opens a file, gives `nil` and "No such file or directory", where Python's `open` raises. The caller tests the result and decides.

`error` is kept for the other kind of failure: the program itself is wrong, or cannot sensibly go on.

```term assert
`assert(v, message)` returns all its arguments when `v` counts as true. When `v` is `nil` or `false`, it raises an error with the message.
```

`assert` joins the two styles. `local f = assert(io.open(name))` says: this file must open, and if it does not, stop here with the reason. The `nil` and its message become the two arguments of `assert`.

An error nobody catches ends the program. `lua5.4` writes the message and a traceback to standard error and exits with code 1.

## example
In `~/code/lua`, write `half.lua`. Predict every line, and where the program ends:

```lua
local function half(n)
  if n % 2 ~= 0 then
    error("odd number: " .. n)
  end
  return n // 2
end

print(pcall(half, 8))
print(pcall(half, 7))
local ok, result = pcall(half, 7)
if not ok then
  print("could not halve:", result)
end
print("still running")
print(half(7))
print("never reached")
```

```bash
lua5.4 half.lua
```

```output
true	4
false	half.lua:3: odd number: 7
could not halve:	half.lua:3: odd number: 7
still running
lua5.4: half.lua:3: odd number: 7
stack traceback:
	[C]: in function 'error'
	half.lua:3: in local 'half'
	half.lua:15: in main chunk
	[C]: in ?
```

The first call went well: `true`, then the result. The second raised an error inside `pcall`, which turned it into two return values, `false` and the message. The program went on. On line 15 `half(7)` was called with no `pcall` around it, and the same error ended the program. Read the traceback from the top: `error` was called on line 3 in `half`, which was called on line 15 of the file. `echo $?` now prints 1.

Now the cases that surprise. Write `values.lua` and predict the first two lines:

```lua
print(io.open("nothing.txt"))
print(pcall(tonumber, "lots"))
local ok, e = pcall(error, { code = 404, text = "no such page" })
print(ok, type(e), e.code)
print(pcall(function() local t = nil; return t.x end))
local f = assert(io.open("nothing.txt"))
print("never reached")
```

```output
nil	nothing.txt: No such file or directory	2
true	nil
false	table	404
false	values.lua:5: attempt to index a nil value (local 't')
lua5.4: values.lua:6: nothing.txt: No such file or directory
```

A missing file raised nothing: `io.open` returned `nil`, a message, and the system's number for the failure. `pcall(tonumber, "lots")` says `true`, because no error happened. The `nil` after it is tonumber's answer. An error value can be a table, and it arrives unchanged, so it can carry a code. The errors Lua raises itself are caught like your own. And `assert` turned the `nil` and message of the first line into an error, which ended the program, with a traceback after the line shown.

## deeper
The stack at the moment of an error, in a program where `main` calls `pcall(load_file)`, which calls `parse`:

```picture
 before the error                 after it

 error("bad text")
 parse                 dropped
 load_file             dropped
 pcall  <-- mark  ..............  pcall returns false, "bad text"
 main chunk                       main chunk goes on
```

`pcall` leaves a mark on the stack. `error` drops every call above the nearest mark and makes that `pcall` return. The dropped functions do not finish and return nothing. With no mark at all, the stack is dropped down to `lua5.4` itself, which prints and exits.

This explains the commonest mistake. `pcall(half(7))` calls `half(7)` first, to work out the argument, as every call works out its arguments. The error is raised before `pcall` has started, so there is no mark. Hand over the function and its arguments apart: `pcall(half, 7)`.

The position in front of a string comes from a second argument, the level. `error(msg)` and `error(msg, 1)` name the line where `error` was called. `error(msg, 2)` names the line that called your function, which is right when the caller passed something bad: the mistake is theirs. `error(msg, 0)` adds nothing. A value that is not a string is never changed.

When `pcall` returns, the calls that led to the error are gone, so the traceback is lost. `xpcall(f, debug.traceback)` is `pcall` with one thing more: a function that is called at the place of the error, before anything is dropped. `debug.traceback` builds the same text `lua5.4` prints, and it comes back as the second value.

Lua has no `finally`. Code after the `pcall` runs on both paths, so put the cleanup there.

Because `pcall` is a function, any function can go into it, `require` included. `pcall(require, "name")` returns `false` when a module is missing, and a config can carry on without it. That matters in Neovim, where an error in the config file stops the rest of the file from running.

Catch little, as in Python. A `pcall` around a whole program hides spelling mistakes: a misspelt name is `nil`, calling it is an error, and the error is swallowed with the rest.

## exercise
1. Predict, then check with `lua5.4 -e`: `print(pcall(tonumber, "lots"))`. Did anything fail?
2. Write `safe.lua`. `check(n)` raises `error("too small")` when `n` is below 10, and returns `n` otherwise. Print `pcall(check, 50)` and `pcall(check, 3)`. Predict both lines, with the position.
3. Change one thing and predict: `error("too small", 0)`. Then change it to `error({ code = 7 })`, take both results of `pcall(check, 3)` into names, and print the `ok` and the code.
4. Predict what `print(pcall(check(3)))` does when added at the end, and why. Run it, then take the line out.
5. Write `number.lua`. `read_number(text)` returns the number, or `nil` and the message `"not a number: "` joined to the text. Print `read_number("248")` and `read_number("lots")`. Then add `local n = assert(read_number("lots"))` and a last line that prints "never reached". Predict the output and what `echo $?` shows afterwards.

```hint
pcall's first result says whether an error was raised, not whether
the answer is useful. In step 4, ask which call runs first. In step
5, return nil, "..." gives two results, and assert receives both.
```

```answer
1. true	nil
   Nothing was raised. tonumber reports a bad string by returning
   nil, so pcall says true and hands the nil on.

2. local function check(n)
     if n < 10 then
       error("too small")
     end
     return n
   end
   print(pcall(check, 50))
   print(pcall(check, 3))

   true	50
   false	safe.lua:3: too small

3. With the 0:    false	too small
   With the table:

   local ok, e = pcall(check, 3)
   print(ok, e.code)

   false	7

   Lua adds a position only to a string, and only when the level
   is not 0. A table arrives as it was raised.

4. The program stops with safe.lua:3: too small and a traceback.
   check(3) runs first, to make pcall's argument, and its error is
   raised before pcall begins. Nothing catches it.

5. local function read_number(text)
     local n = tonumber(text)
     if n == nil then
       return nil, "not a number: " .. text
     end
     return n
   end
   print(read_number("248"))
   print(read_number("lots"))
   local n = assert(read_number("lots"))
   print("never reached")

   248
   nil	not a number: lots
   lua5.4: number.lua:10: not a number: lots

   and a traceback. echo $? shows 1. The function left the choice
   to its caller; assert was the caller's way of saying "stop".
```

## quiz
```quiz
q: In Lua, what does `pcall(f, 7)` return when `f` raises an error, and what does the program do next?
a: It returns `false` and the error value. The program goes on with the line after the `pcall`: the error ended `f` and everything `f` had called, but nothing outside the `pcall`.
```

```quiz
q: A Lua program has `print(pcall(half(7)))`, and `half(7)` raises an error. Why does the program stop, though `pcall` is there?
a: Arguments are worked out before a call starts. `half(7)` runs first, outside any protection, and its error is raised before `pcall` begins. Write `pcall(half, 7)`: the function and its argument, handed over apart.
```

```quiz
q: In Lua, `io.open("nothing.txt")` on a missing file does not raise an error. What does it do, and what does that say about how Lua treats failures?
a: It returns `nil` and a message. Failures a correct program must expect are returned as `nil` for the caller to test. `error` is for a program that is wrong or cannot go on. `assert(io.open(name))` turns the first kind into the second.
```

```quiz
q: In Lua, `print(pcall(tonumber, "lots"))` shows `true nil`. Why true?
a: `pcall`'s first result says only whether an error was raised. `tonumber` raised none: it answered `nil`, its way of saying the text is not a number. The `nil` is the result, passed on after the `true`.
```

```quiz
q: A Lua function raises `error("bad size", 2)`. What does the 2 change, and when is it the right choice?
a: The message is given the line that called the function, not the line of the `error` call. That is right when the caller passed a bad value: the place to fix is the call.
```

```quiz
q: After a Lua `pcall` returns false, the traceback of the error cannot be had any more. Why, and which call keeps it?
a: By the time `pcall` returns, the calls between it and the error have been dropped from the stack. `xpcall(f, debug.traceback)` calls the second function at the place of the error, before the stack is dropped, and returns its text.
```

## mistakes
- Writing `pcall(f(x))` in place of `pcall(f, x)`. The call happens before `pcall` starts, and the error is not caught.
- Using the second value without testing the first. When `ok` is false, the second value is an error, not a result. Test `ok` every time.
- Raising an error for a failure the caller should expect, such as a key that is not there. Return `nil` and a message, and let the caller choose.
- Ignoring a returned `nil`. `local f = io.open(name)` and then `f:read("a")` fails later with "attempt to index a nil value (local 'f')", far from the cause. Test the result, or wrap the call in `assert`.
- Wrapping everything in one `pcall`. A spelling mistake is caught with the rest and the program is quietly wrong. Protect the one call that may fail.

## recap
- `error(value)` drops every call up to the nearest `pcall`; with none, the program ends with a traceback and exit code 1.
- `pcall(f, ...)` returns `true` and the results, or `false` and the error value. It takes the function and the arguments apart.
- Expected failures are returned as `nil` and a message; errors are for a program that is wrong.
- `assert(v, message)` raises when `v` is `nil` or `false`, and so turns a returned failure into an error.
- A string error gets a position unless the level is 0; any other value arrives unchanged.

## next
Next: how a `for` loop asks a function for its next value, and metatables, the hook by which a table answers for keys it does not hold.
