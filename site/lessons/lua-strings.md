---
id: lua-strings
title: Lua strings and string.format
part: programming
order: 650
minutes: 24
needs: [lua-values-nil]
---
## idea
In Python, `"10" + 5` is an error and `len("café")` is 4. In Lua the first is 15 and the second count is 5. Both differences follow from two rules, and with them you can predict every line of this lesson.

Rule one: the sign decides, not the values. Python looks at the types on both sides of `+` and then joins, adds or refuses. Lua has one sign for each job. `+` always means arithmetic, and a string that reads as a number is turned into one first. Joining has its own sign.

```term ..
two dots join two strings into a new one: `"ko" .. "ro"` is `"koro"`. A number on either side is turned into text first, so `10 .. 5` is `"105"`.
```

A comparison never converts: `"10" == 10` is `false`, because a string and a number are different values. To convert on purpose, `tostring(248)` gives `"248"` and `tonumber("248")` gives 248. `tonumber("lots")` gives `nil`. There is no error: `nil` is how Lua says "no answer".

Rule two: a string is a row of bytes. `#s` is its length in bytes, and every place number counts bytes, from 1. As in Python a string never changes; every operation makes a new one.

```term string method
a function from Lua's table `string`, called on a value with a colon: `title:upper()` is the same call as `string.upper(title)`. The colon hands over the value in front of it as the first argument.
```

`title:sub(1, 3)` cuts out bytes 1 to 3. Both ends are included, and a negative number counts from the end, so `title:sub(-2)` is the last two bytes.

```term placeholder
a place in a template, written as % and a letter, where `string.format` puts the next value: `%s` any value as text, `%d` a whole number, `%.2f` a number with two decimals. A number after the % sets a width: `%5d`.
```

Lua 5.4 has two kinds of number under the one type `number`.

```term float
a number with a point, kept in 64 bits as in Python: `3.5`, `5.0`. A number without a point is an integer. `/` always gives a float, `//` divides and rounds down, and `math.type(x)` says which kind `x` is.
```

## example
In `~/code/lua`, write `strings.lua`. Guess the second and third lines of output first:

```lua
local title = "Kokoro"
local line = title .. " has " .. 248 .. " pages"
print(line)
print(#title, #"café")
print(title:upper(), title:sub(1, 3), title:sub(-2))
print(string.format("%s has %d pages", title, 248))
print(string.format("%-8s|%5d|%6.2f|", title, 248, 2 / 3))
print(10 / 2, 10 // 3, 10 % 3)
```

```bash
lua5.4 strings.lua
```

```output
Kokoro has 248 pages
6	5
KOKORO	Kok	ro
Kokoro has 248 pages
Kokoro  |  248|  0.67|
5.0	3	1
```

`..` turned 248 into text and joined four pieces. `café` has four letters and five bytes, because `é` takes two bytes in UTF-8. `sub(1, 3)` is the first three bytes: there is no place 0. In the fifth line `%-8s` puts the title at the left of 8 places, `%5d` puts the number at the right of 5 places, and `%6.2f` rounds to two decimals in 6 places. `10 / 2` is `5.0`, a float, though the answer is whole. `//` on two integers gives an integer.

Now the case that surprises. Write `plus.lua` and predict each line:

```lua
print("10" + 5)
print(10 .. 5)
print("10" == 10)
print(tonumber("248") + 1, tonumber("lots"))
print("ten" + 5)
```

```output
15
105
false
249	nil
lua5.4: plus.lua:5: attempt to add a 'string' with a 'number'
```

`+` means arithmetic, so `"10"` became the number 10. `..` means joining, so both numbers became text. `==` converts nothing. `"ten"` does not read as a number, so the last line stops the program. A few more lines follow on the screen and say where it stopped.

## deeper
The string `"café"`, as Lua holds it:

```picture
 place    1     2     3     4     5
 byte     99    97    102   195   169
          c     a     f     \_____/
                               é      #"café" is 5
```

Every string function works on these bytes. `("café"):sub(4, 4)` is one byte, the first half of `é`, which is no character at all. `("café"):upper()` gives `CAFé`: it changes only the bytes of the letters a to z. For whole characters, Lua 5.4 has a small table of functions named `utf8`: `utf8.len("café")` is 4. This is the lesson on text as bytes again. Python hides the bytes behind characters, and Lua shows them.

Integers and floats meet in three places where the simple story stops.

An integer has 64 bits and no more. Python's integers have no upper limit, but in Lua the largest is `math.maxinteger`, and one more wraps round to the smallest:

```bash
lua5.4 -e 'print(math.maxinteger, math.maxinteger + 1)'
```

```output
9223372036854775807	-9223372036854775808
```

A float has the same rounding errors as in Python, since it is the same 64 bits. But `print` shows only 14 digits, so the error is hidden:

```bash
lua5.4 -e 'print(0.1 + 0.2, 0.1 + 0.2 == 0.3)'
```

```output
0.3	false
```

`string.format("%.17g", 0.1 + 0.2)` shows the stored value, `0.30000000000000004`.

`%d` takes a float only if it holds a whole value: `2.0` prints as 2, and `2.5` stops with "number has no integer representation".

Neovim runs another Lua, of the older 5.1 kind. There every number is a float, so `10 / 2` prints `5`, there is no `//` (write `math.floor(a / b)`), and no `utf8` table or `math.type`. `#`, `..` and `string.format` are the same in both.

## exercise
1. Predict each value, then check with `lua5.4 -e 'print(...)'`: `#"Zürich"`, `("Kokoro"):sub(2, 4)`, `("Kokoro"):sub(5, 99)`.
2. Write `card.lua`. Make a local `title` holding "Ulysses" and a local `pages` holding 730. With `string.format`, print `Ulysses has 730 pages`. Print the length of `title`. Then print the title padded to 10 places, followed by the number in 6 places.
3. The book is to be read in 30 days. Add one line that prints `pages / 30`, `pages // 30`, and the first of those again with one decimal. Predict all three.
4. Predict, then run: `print("7" + 1, "7" .. 1, 7 .. "" == "7", "7" == 7)`.
5. Run `lua5.4 -e 'print(string.format("%d", 2.5))'` and read the error. Change `2.5` to `2.0` and predict the result.

```hint
Count bytes, not letters, and count from 1. For each sign ask what
it means: + is arithmetic, .. is joining, == converts nothing. The
widths in step 2 are %-10s and %6d.
```

```answer
1. 7: ü takes two bytes. oko: bytes 2 to 4, both ends included.
   ro: an end past the last byte stops at the last byte.

2. local title = "Ulysses"
   local pages = 730
   print(string.format("%s has %d pages", title, pages))
   print(#title)
   print(string.format("%-10s%6d", title, pages))

   Ulysses has 730 pages
   7
   Ulysses      730

3. print(pages / 30, pages // 30,
     string.format("%.1f", pages / 30))

   24.333333333333	24	24.3

   / gives a float, shown with 14 digits. // rounds down and, with
   two integers, gives an integer. %.1f rounds to one decimal.

4. 8	71	true	false
   + made the string a number. .. made the number a string, and
   7 .. "" is the string "7". == does not convert, so the string
   "7" and the number 7 differ.

5. bad argument #2 to 'format' (number has no integer
   representation): 2.5 is not a whole value. With 2.0 it prints 2,
   since that float holds a whole value.
```

## quiz
```quiz
q: In Lua, what do `"10" + 5` and `10 .. 5` give, and what rule explains both?
a: 15 and "105". The sign decides: `+` always means arithmetic, so a string that reads as a number is converted; `..` always means joining, so numbers are turned into text.
```

```quiz
q: In Lua, `#"café"` is 5, though the word has four letters. Why?
a: `#` counts bytes, and a Lua string is a row of bytes. In UTF-8 the letter é takes two bytes. `utf8.len("café")` counts characters and gives 4.
```

```quiz
q: In Lua 5.4, what do `10 / 2` and `10 // 2` print, and why do they differ?
a: `5.0` and `5`. `/` always gives a float, even when the answer is whole. `//` divides and rounds down, and with two integers it gives an integer.
```

```quiz
q: In Lua, what does `("Kokoro"):sub(2, 4)` give, and how would Python's `"Kokoro"[2:4]` differ?
a: "oko": bytes 2 to 4, counted from 1, with both ends included. Python counts from 0 and leaves the end out, so its slice is "ko".
```

```quiz
q: A Lua program reads a line the user typed and calls `tonumber` on it. The user typed "lots". What happens, and what must the program do next?
a: `tonumber` returns `nil` and raises no error. The program must test the result before using it, or the next sum stops with an error about arithmetic on a nil value.
```

```quiz
q: In Lua 5.4, `print(0.1 + 0.2)` shows 0.3, yet `0.1 + 0.2 == 0.3` is false. How can both be true?
a: The sum is a float with a small rounding error, about 0.30000000000000004. `print` shows only 14 digits, which hides the error; `==` compares all the stored bits.
```

## mistakes
- Joining with `+`. Lua tries arithmetic: `"a" + "b"` stops with an error, and `"1" + "2"` quietly gives 3. Join with `..`.
- Comparing a typed number with a number. Text that was read or cut out is a string, and `"10" == 10` is false. Convert first with `tonumber`.
- Counting from 0 or leaving the end out, as in Python. `s:sub(1, 3)` is the first three bytes.
- Calling a method on a string written out, as in `"moon":upper()`. That is a syntax error. Put it in brackets: `("moon"):upper()`.
- Expecting a method to change the string. `s:upper()` alone makes a new string and drops it. Keep it: `s = s:upper()`.

## recap
- The sign decides: `+` is arithmetic and converts strings to numbers, `..` joins and converts numbers to text, `==` converts nothing.
- A string is a row of bytes that never changes; `#` and every place number count bytes, from 1.
- `s:name(...)` calls `string.name(s, ...)`.
- `string.format` fills `%s`, `%d` and `%.2f` in order; a width lines columns up.
- Lua 5.4 has integers of 64 bits and floats; `/` gives a float and `//` rounds down. Neovim's Lua has floats only.

## next
Next: the table, Lua's one container, used first as a list that counts from 1.
