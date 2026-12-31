---
id: lua-functions-closures
title: Lua functions and closures
part: programming
order: 680
minutes: 26
needs: [lua-tables-maps]
---
## idea
In Python, `def` is an assignment: it makes a function object and points a name at it. Lua is the same. `local function area(w, h) ... end` makes a function value and a local name for it. The value can be stored in a table field, handed to another function, or returned, like a number.

Three things work differently from Python.

The number of arguments is never checked. A parameter that got no argument holds `nil`, and arguments beyond the parameters are dropped. Python stops with a TypeError in both cases. A default is written with the `or` from the first Lua lesson: `greeting = greeting or "hello"`.

A function can return several values, and they are several values, not one tuple: `return w * h, 2 * (w + h)`. The caller takes them with `local a, around = area(3, 4)`. Where fewer are wanted, the rest are dropped, and where more are wanted, the missing ones are `nil`. One rule governs calls inside a list of values: only the last call in the list gives all its results. A call in any other position, or one wrapped in brackets, gives its first result only.

The third is an idea the Python lessons did not need. A function written inside another function may use the outer function's locals, and it can go on using them after the outer function has returned.

```term upvalue
a local variable of an outer function that an inner function uses. The inner function holds the variable itself, not a copy of the value it had at some moment.
```

```term closure
a function value together with its upvalues. The variables stay alive as long as the function does, even when the call that made them has ended.
```

This gives a function a memory of its own, with no global and no table. Each call of the outer function makes fresh locals, so each closure it returns has its own. Lua written for Neovim does this all the time: a function is handed over now, to be called later, on a key press or when a plugin loads, and it still sees the locals of the file that made it.

Write `local function`, as you write `local` for every name. A bare `function name()` makes a global.

## example
In `~/code/lua`, write `funcs.lua`. Predict the second and third lines of output:

```lua
local function area(w, h)
  return w * h, 2 * (w + h)
end
local a, around = area(3, 4)
print(a, around)
print(area(3, 4), "end")
print((area(3, 4)))

local function greet(name, greeting)
  greeting = greeting or "hello"
  return greeting .. ", " .. name
end
print(greet("you"), greet("you", "good night", "extra"))
print(greet())
```

```bash
lua funcs.lua
```

```output
12	14
12	end
12
hello, you	good night, you
lua: funcs.lua:11: attempt to concatenate a nil value (local 'name')
```

The first `print` shows both results. In the second, the call is not last in the list, so it gave one value. In the third, the extra brackets cut it to one. `greet("you")` left `greeting` as `nil`, and `or` put the default in. The argument `"extra"` was dropped without a word. `greet()` was allowed too: the call began, `name` held `nil`, and the error came from inside the function, at the join.

Now a function that remembers. Write `counter.lua` and predict its first line:

```lua
local function counter()
  local n = 0
  return function()
    n = n + 1
    return n
  end
end
local a = counter()
local b = counter()
print(a(), a(), a(), b())
print(debug.getupvalue(a, 1))
print(debug.getupvalue(b, 1))
```

```output
1	2	3	1
n	3
n	1
```

`counter` ran twice and ended twice, yet each `n` is still there. `a` counts with its own `n`, and `b` with another. `debug.getupvalue(f, 1)` shows the name and the present value of a function's first upvalue. It is a tool for looking, not for programs.

## deeper
The lesson on scope said that every call has its own table of local names, thrown away when the call ends. Lua keeps a call's locals in slots that are freed at the end of the call, with one exception. If a function made during the call still uses a local, Lua moves that variable into a small box of its own, and the function keeps an arrow to the box.

```picture
 a ----> closure                       b ----> closure
         code:  n = n + 1                      code:  the same code
                return n
         upvalue n ----> [ 3 ]                 upvalue n ----> [ 1 ]

 counter() ran twice. Each run made its own n. The code exists
 once; each closure pairs it with the box from its own run.
```

The arrow points at the variable, and two consequences follow from that.

Two functions made in the same call share the box. If one changes the variable, the other sees the change. That is how a pair of functions can keep private state between them: nothing else in the program has an arrow to it.

A closure sees the variable's value at the time it is called, not at the time it was made:

```lua
local price = 3
local function cost(n)
  return n * price
end
price = 4
print(cost(2))
```

```output
8
```

A `for` loop makes a fresh loop variable each turn. Functions made in three turns of `for i = 1, 3 do` hold three different boxes, and return 1, 2 and 3.

`local function f` is short for two steps: `local f`, then `f = function ... end`. The name exists before the body is read, so the body can call `f`, which recursion needs. With `local f = function ... end` the body is read before `f` exists. A call to `f` inside it then means a global `f`, and stops with "attempt to call a nil value (global 'f')".

A function that reaches no `return` gives back no value at all. Where a value is needed, as in `local x = f()`, the missing value becomes `nil`.

Functions also explain the last piece of the table. `function ops.double(n) ... end` is an assignment to the field `double`, and `ops.double(21)` reads the field and calls what it finds. `string.format` is this and nothing more.

## exercise
1. Predict, using `area` from the example: `print(area(2, 5), area(2, 5))`. Then `local x, y, z = area(2, 5)` and `print(x, y, z)`.
2. Write `greet.lua` with two local functions. `double(n)` returns `n * 2`. `shout(text, times)` returns the text in capitals, repeated `times` times with a space between, and once when `times` is not given; `text:rep(3, " ")` repeats with a space. Print `double(21)`, `shout("tea")` and `shout("tea", 3)`.
3. Predict what `print(double())` does. Which line does the error name, the call or the body?
4. Write `adder.lua`. `adder(k)` returns a function that adds `k` to its argument. Make `plus5` and `plus1` and print `plus5(10)` and `plus1(10)`. Which variable does each keep alive? Check with `debug.getupvalue`.
5. Write `tally.lua`. `tally()` makes a local `total` of 0 and returns two functions: `add(n)` adds to the total and `show()` returns it. Call `tally()` twice, to get `add, show` and `add2, show2`. Call `add(5)` and `add(7)`. Predict `print(show(), show2())`.

```hint
Only the last call in a list gives all its results. A missing
argument is nil inside the function. In step 5, both functions are
written inside tally and use the same local; the function ends with
return add, show.
```

```answer
1. 10	10	14
   The first call is not last in the list, so it gives one value;
   the last call gives both. Then 10	14	nil: two values came
   back for three names, and the third name got nil.

2. local function double(n)
     return n * 2
   end
   local function shout(text, times)
     times = times or 1
     return text:upper():rep(times, " ")
   end
   print(double(21), shout("tea"), shout("tea", 3))

   42	TEA	TEA TEA TEA

3. It stops with: greet.lua:2: attempt to perform arithmetic on a
   nil value (local 'n'). The call itself is allowed; n is nil
   inside, and the error names the line of the body.

4. local function adder(k)
     return function(x)
       return x + k
     end
   end
   local plus5 = adder(5)
   local plus1 = adder(1)
   print(plus5(10), plus1(10))
   print(debug.getupvalue(plus5, 1))

   15	11
   k	5

   Each keeps the k of the call that made it: adder ran twice, so
   there are two variables named k.

5. local function tally()
     local total = 0
     local function add(n)
       total = total + n
     end
     local function show()
       return total
     end
     return add, show
   end
   local add, show = tally()
   local add2, show2 = tally()
   add(5)
   add(7)
   print(show(), show2())

   12	0

   add and show came from one call and share one total. The second
   call made another total, which nobody added to.
```

## quiz
```quiz
q: A Lua function is defined with two parameters and called with one argument. What happens, and how does that differ from Python?
a: The call runs, and the second parameter holds `nil`. Lua never checks the number of arguments; extra ones are dropped. Python refuses the call with a TypeError.
```

```quiz
q: A Lua function `f` returns two values. Why does `print(f(), "x")` show only the first of them?
a: Only the last call in a list of values gives all its results. Here the call is followed by another value, so it is cut to one. `print("x", f())` would show both.
```

```quiz
q: In Lua, `counter()` returns a function that adds 1 to a local `n` of `counter` and returns it. You make `a = counter()` and `b = counter()`. What does `print(a(), a(), b())` show, and why?
a: 1, 2 and 1. Each call of `counter` makes a new variable `n`, and each returned function keeps the one from its own call. `a` and `b` share code and nothing else.
```

```quiz
q: A Lua function uses an outer local `price`, which is 3 when the function is made. Then `price = 4` runs. Which price does the function use when it is called, and why?
a: 4. A closure holds the variable itself, not a copy of its value. It reads the variable at the moment of the call.
```

```quiz
q: In Lua, why can a function written as `local f = function(n) ... f(n - 1) ... end` not call itself, when `local function f(n)` can?
a: In the first form the function body is read before the local `f` exists, so `f` inside it means a global, which is `nil`. `local function f` declares the name first and then assigns the function to it.
```

```quiz
q: What is a closure, and what would be lost if Lua threw away a function's locals at the end of every call?
a: A closure is a function value together with the outer local variables it uses. Those variables outlive the call that made them. Without that, a returned function could not remember anything, such as a counter's count.
```

## mistakes
- Forgetting `return`. The function gives back nothing, and the caller's name holds `nil`. Check the last line of the body.
- Expecting an error for a missing argument at the call. The error comes later, inside the function, when the `nil` is used. Read the message's "(local 'name')" to see which parameter was empty.
- Putting a call with several results in the middle of a list and expecting all of them. Only the last call expands. Take the results into names first.
- Leaving out `local` before `function`. The function becomes a global that any file can replace. Write `local function`.
- Expecting two counters to share a count. Each call of the maker has its own variables. Make one counter and hand it to everyone who needs it.

## recap
- A function is a value: a name, a table field or an argument can hold it.
- Arguments are not counted: missing ones are `nil`, extra ones are dropped, and `x = x or default` fills a gap.
- A function returns any number of values; only the last call in a list gives all of them.
- A closure is a function with the outer locals it uses; it holds the variables themselves, and each call of the maker makes new ones.
- `local function` makes the name before the body, so the function can call itself.

## next
Next: modules, where a whole file is one function that returns a table, and `require` runs it once.
