---
id: lua-tables-lists
title: Lua tables as lists
part: programming
order: 660
minutes: 25
needs: [lua-strings]
---
## idea
Python gives you a list, a dictionary, a tuple and a set. Lua gives you one container and builds everything from it. Seeing how a list is made from it explains every habit of Lua's lists that Python's do not have.

```term table
Lua's one container: a set of pairs, each a key and its value. A key can be a number, a string or almost any other value, but never `nil`. Curly braces make a new, separate table each time they run.
```

A list is not a type of its own. It is a table whose keys happen to be the whole numbers 1, 2, 3 and so on with no gap. `{ "Kokoro", "Emma" }` is short for `{ [1] = "Kokoro", [2] = "Emma" }`. Three things follow from that.

Places count from 1. That is a habit the whole language keeps: braces number from 1, and so do `#`, `ipairs`, `table.insert` and the places in a string. `books[0]` is only a key nobody set.

There is no "out of range". A table answers `nil` for any key it does not hold, so `books[0]` and `books[99]` are `nil` where Python stops with an IndexError.

A list cannot hold `nil`. Storing `nil` under a key removes the key, so `nil` in the middle of a list is a gap, called a hole.

```term #
`#t` is the length of the list in the table t: the place n that holds a value while place n + 1 holds `nil`. With no holes there is exactly one such place.
```

```term ipairs
`for i, v in ipairs(t) do` walks the keys 1, 2, 3 and so on. Each turn it gives the place and the value, and it stops at the first place that holds `nil`.
```

The tools are few. `t[#t + 1] = v` and `table.insert(t, v)` both add at the end. `table.remove(t)` takes the last value out and returns it. `table.remove(t, 1)` takes the first, and every later value moves down one place. `table.concat(t, ", ")` joins a list of strings, and `table.sort(t)` puts a list in order, in place.

A name points at a table as a Python name points at a list: `local b = a` makes a second name for one table. But `==` between two tables asks only whether they are the same table, which is what Python writes as `is`.

## example
In `~/code/lua`, write `books.lua`. Guess the first two lines of output:

```lua
local books = { "Kokoro", "Emma", "Walden" }
print(books[1], books[0], books[4])
print(#books, books[#books])
table.insert(books, "Ulysses")
books[#books + 1] = "Sanshiro"
for i, title in ipairs(books) do
  print(i, title)
end
print(table.remove(books), #books)
print(table.remove(books, 1), books[1])
print(table.concat(books, ", "))
```

```bash
lua5.4 books.lua
```

```output
Kokoro	nil	nil
3	Walden
1	Kokoro
2	Emma
3	Walden
4	Ulysses
5	Sanshiro
Sanshiro	4
Kokoro	Emma
Emma, Walden, Ulysses
```

Place 0 and place 4 gave `nil`, with no error. The last item is `books[#books]`; Lua has no `books[-1]`. Both ways of adding put the value at place `#books + 1`. `table.remove(books)` handed back the last title, and the length fell to 4. `table.remove(books, 1)` handed back the first, and Emma moved down to place 1.

Now the case that surprises. Write `holes.lua` and predict the first line:

```lua
local a = { "x", "y", "z" }
local b = a
b[2] = nil
print(#a, a[1], a[2], a[3])
for i, v in ipairs(a) do print(i, v) end
print(a == b, { "x" } == { "x" })
```

```output
3	x	nil	z
1	x
true	false
```

`b` is a second name for the same table, so the change shows through `a`. Storing `nil` at place 2 did not close the gap. It left a hole: two values remain, `#a` still says 3, and `ipairs` stops after one. The last line shows `==` on tables. `a` and `b` are one table. The two tables written with braces hold the same content and are still two tables, so they are not equal.

## deeper
`#` does not count the values. Lua keeps the values of places 1, 2, 3 in a row of slots, as an array does, and `#` searches that row for a border: a slot that holds a value, followed by `nil`. It looks at the last slot first. If that one is `nil`, it halves the row again and again, the way binary search does, until it finds a border.

```picture
 a ---.     +---+-------+
       >--> | 1 | "x"   |   ipairs: 1 holds a value, 2 is nil: stop
 b ---'     | 2 | nil   |
            | 3 | "z"   |   #: the last slot holds a value and
            +---+-------+      nothing follows it: answer 3
```

That search is fast: it takes a few steps even for a million items, where counting would take a million. The price is the rule about holes. A list with a hole has more than one border, here after 1 and after 3, and Lua promises only that `#` is one of them. Which one depends on how the table was built. So the rule is: keep lists free of holes, and the questions "how long?" and "where does `ipairs` stop?" always have the same answer.

To take a value out of the middle, use `table.remove(t, i)`. It moves each later value down one place, which costs a step for each of them: removing the first of a million is a million moves, the linear cost from the lesson on big-O. Removing the last costs one step, so a table makes a good stack and a slow queue.

A key that does not continue the row is not part of the list. After `t[5] = "e"` on a list of three, `#t` is still 3 and `ipairs` never reaches 5. The pair is in the table all the same, kept in its second part, which the next lesson opens.

Because `==` compares identity, there is no built-in way to ask whether two lists hold the same values, and none to copy one. Both are a short loop: `for i, v in ipairs(a) do copy[i] = v end`.

When you need the places but not `ipairs`, count: `for i = 1, #t do` runs `i` from 1 to the length, and `for i = #t, 1, -1 do` runs backwards.

## exercise
1. Predict, then check with `lua5.4 -e`: `local t = { "tea", "milk" }  print(t[0], t[1], t[3], #t)`.
2. Write `list.lua`. Make a local `shelf` holding Kokoro and Emma. Add Walden with `table.insert`. Walk it with `ipairs` and print each place and title with `string.format("%d %s", i, title)`. Then print the last title without writing its place as a number.
3. Predict, then change one thing: put `table.remove(shelf, 1)` before the loop. What does the loop print now?
4. Predict the three values:

```lua
local a = { "x", "y" }
local b = a
table.insert(b, "z")
local c = { "x", "y", "z" }
print(#a, a == b, a == c)
```

5. Make a real copy of `a` named `copy` with a loop, insert `"w"` into the copy, and print `#a` and `#copy`.
6. Predict what this prints, and say how to remove the first item so that the list stays whole:

```lua
local t = { "a", "b", "c" }
t[1] = nil
print(#t)
for i, v in ipairs(t) do
  print(i, v)
end
```

```hint
A missing key is nil, never an error. ipairs stops at the first nil,
starting from place 1. For the copy, start from an empty table {} and
store each value under the same place.
```

```answer
1. nil	tea	nil	2
   Places 0 and 3 are keys nobody set.

2. local shelf = { "Kokoro", "Emma" }
   table.insert(shelf, "Walden")
   for i, title in ipairs(shelf) do
     print(string.format("%d %s", i, title))
   end
   print(shelf[#shelf])

   1 Kokoro
   2 Emma
   3 Walden
   Walden

3. 1 Emma
   2 Walden
   and the last line is still Walden. Kokoro is gone and the others
   moved down: the places are always 1 to the length.

4. 3	true	false
   b is a second name for a's table, so the insert shows in a and
   the two are the same table. c holds equal content in another
   table, and == on tables asks only "the same table?".

5. local copy = {}
   for i, v in ipairs(a) do
     copy[i] = v
   end
   table.insert(copy, "w")
   print(#a, #copy)        3	4

6. It prints 3 and nothing else. Place 1 is a hole now, so ipairs
   stops before its first turn, while # finds the border after
   place 3. table.remove(t, 1) removes the first item and moves b
   and c down to places 1 and 2.
```

## quiz
```quiz
q: In Lua, what does `books[0]` give for the list `{ "Kokoro", "Emma" }`, and why is it not an error as in Python?
a: nil. A Lua list is a table with the keys 1, 2 and so on, and a table answers `nil` for any key it does not hold. 0 is only a key nobody set.
```

```quiz
q: A Lua list `t` holds "a", "b", "c". After `t[2] = nil`, why should you no longer trust `#t`?
a: The list now has a hole. `#t` finds a place that holds a value and is followed by `nil`, and there are two such places, 1 and 3; Lua promises only one of them. `ipairs` stops at 1.
```

```quiz
q: In Lua, `local a = { 1, 2 }` and `local c = { 1, 2 }`. What does `a == c` give, and what would Python say for two such lists?
a: false. `==` on tables asks whether both sides are the very same table, like Python's `is`. Python's `==` compares the contents and says True.
```

```quiz
q: In Lua, why is `table.remove(t)` fast and `table.remove(t, 1)` slow on a long list?
a: Removing the last value touches one place. Removing the first makes every later value move down one place to keep the keys 1, 2, 3 without a gap, so the work grows with the length.
```

```quiz
q: In Lua, a list `t` has three items and you run `t[5] = "e"`. What are `#t` and the last value `ipairs` reaches?
a: 3, and the third value. Key 5 is stored in the table, but place 4 holds `nil`, so the list ends at 3 for both `#` and `ipairs`.
```

```quiz
q: Why can a Lua list not hold `nil` as one of its items, when a Python list can hold `None`?
a: In a table, storing `nil` under a key removes the key: "holds nil" and "is not there" are one state. A `nil` in the middle is therefore a hole, and `ipairs` stops at it.
```

## mistakes
- Counting from 0. `t[0]` is `nil`, and a loop from 0 misses the last item. The first item is `t[1]`, the last is `t[#t]`.
- Removing an item with `t[i] = nil`. That leaves a hole, and `#` and `ipairs` no longer agree. Use `table.remove(t, i)`.
- Copying with `b = a`. Both names are one table. Build a new table with a loop.
- Comparing two lists with `==` to see whether their contents match. It is true only for the same table. Compare the lengths, then each place in a loop.
- Expecting an error for a wrong place. `t[i]` with a bad `i` gives `nil`, and the error comes later, far from the cause. Check `i` against `#t` when it comes from outside.

## recap
- A table is a set of key and value pairs, and Lua's only container; a list is a table with the keys 1 to n.
- A missing key reads as `nil`, and storing `nil` removes a key, so a list cannot hold `nil` and has no "out of range" error.
- `#t` finds a border by searching, and `ipairs` stops at the first `nil`; they agree only when the list has no holes.
- Add with `table.insert(t, v)`, remove with `table.remove`, which keeps the places whole.
- Names point at tables, and `==` asks whether two names point at the same one.

## next
Next: the same table with names for keys, a map, and what `pairs` and `#` make of it.
