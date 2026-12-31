---
id: lua-tables-maps
title: Lua tables as maps
part: programming
order: 670
minutes: 25
needs: [lua-tables-lists]
---
## idea
A list was a table whose keys are 1, 2, 3. Nothing says a key must be a number. Give the same table strings for keys and it does the work of a Python dictionary. There is no second type to learn, only a second way to write the keys.

```term map
a table used to find a value by a name or another key that is not a place number. Lua has no separate type for it.
```

`{ title = "Kokoro", pages = 248 }` is short for `{ ["title"] = "Kokoro", ["pages"] = 248 }`. The short form works when the key is a plain word.

```term field
a key that is a plain word, and its value. `book.title` is short for `book["title"]`: the dot always means the string written after it.
```

The rules are the ones you met with lists, and here they replace a good deal of Python:

- Reading a key that is not there gives `nil`. Python stops with a KeyError and offers `.get`; Lua needs neither.
- Assigning to a new key adds the pair. Assigning `nil` removes it.
- So "the key is missing" and "the key holds nil" are one state. There is no `in`: you ask `book.year ~= nil`.

```term pairs
`for key, value in pairs(t) do` walks every pair of a table, the numbered ones too. The order is not promised and can differ from one run to the next.
```

A Python dictionary remembers the order in which its keys were added. A Lua table does not. When order matters, put the keys in a list and sort the list.

`#` knows only the list. On a table of names it gives 0, however many fields there are. To count fields, walk them with `pairs` and add one each turn.

A value may be a table, and then dots chain: `trip.hotel.city`. Reading a missing field is safe, but going on through it is not. `trip.flight` is `nil`, and `trip.flight.city` stops with an error, because `nil` has no fields.

## example
In `~/code/lua`, write `book.lua`. Guess the last line before you run it:

```lua
local book = { title = "Kokoro", pages = 248 }
print(book.title, book["title"], book.year)
book.year = 1914
book.pages = nil
local n = 0
for key, value in pairs(book) do
  n = n + 1
  print(key, value)
end
print(n, #book)
```

```bash
lua5.4 book.lua
```

```output
Kokoro	Kokoro	nil
title	Kokoro
year	1914
2	0
```

The dot and the brackets found the same value. `year` was missing, so it read as `nil`; the assignment then added it. `pages = nil` removed that pair, so the loop met two fields. Run the file a few times: `title` and `year` change places now and then. `#book` is 0, because no key is a place number.

Now the cases that surprise. Write `keys.lua` and predict the first two lines:

```lua
local book = { title = "Kokoro", year = 1914 }
local field = "year"
print(book[field], book.field)
local t = { "Kokoro", "Emma", owner = "you" }
t["1"] = "a string key"
print(#t, t[1], t["1"], t.owner)
local trip = { hotel = { city = "Kyoto" } }
print(trip.hotel.city, trip.flight)
print(trip.flight.city)
```

```output
1914	nil
2	Kokoro	a string key	you
Kyoto	nil
lua5.4: keys.lua:9: attempt to index a nil value (field 'flight')
```

`book[field]` used the value of the variable, the string "year". `book.field` asked for a key spelt f-i-e-l-d, and there is none. The table `t` is a list and a map at once: two places and two named keys. The number 1 and the string `"1"` are different keys, so both are kept. The last line is the error to remember. It names the field that was `nil`, which tells you where in the chain to look.

## deeper
Inside, a table has two parts. Keys that continue the row 1, 2, 3 live in an array part, a row of slots as in the last lesson. Every other key lives in a hash part.

```picture
 local t = { "Kokoro", "Emma", owner = "you" }     t["1"] = ...

 t ----> array part            hash part
         +---+----------+      +---------+----------------+
         | 1 | "Kokoro" |      | "owner" | "you"          |
         | 2 | "Emma"   |      | "1"     | "a string key" |
         +---+----------+      +---------+----------------+
         # and ipairs look       pairs walks the array part,
         only here               then this part, slot by slot
```

The hash part is the hash table from the Python lessons, the same machine as a dictionary. A whole number is worked out from the key, and it says which slot to look in, so a lookup takes the same time in a table of ten fields or ten thousand. `pairs` walks the slots as they lie, and Lua mixes a number chosen at the start of each run into the hash of every string. That is why the order can change between runs, and why no program may depend on it.

A Python key must be a value that cannot change, so a list cannot be a key. Lua allows a table as a key, and it is safe, because Lua does not hash the table's content. It hashes which table it is. The content may change freely, and two tables with equal content are two different keys, as they are unequal under `==`.

Now look back. `string.format` is the field `format` of a table named `string`. `_G`, where globals live, is a table whose fields are the global names, so `_G.string.format` is that same function. In Lua nearly every dot is a table lookup, and a library is a table of functions.

```bash
lua5.4 -e 'print(type(string), string["format"]("%d", 7))'
```

```output
table	7
```

Two limits. A key cannot be `nil`: `t[nil] = 1` stops with "table index is nil". Reading `t[nil]` is allowed and gives `nil`. And do not add new keys to a table while `pairs` walks it: the table may be rebuilt to make room, and the walk loses its place. Changing or removing the fields that are there is safe.

A map from a value to `true` is Lua's set. `seen[word] = true` records a word, and `if seen[word] then` asks whether it was recorded, because a missing key is `nil` and `nil` counts as false.

## exercise
1. Predict, then check with `lua5.4 -e`: `local t = { a = 1 }  t.b = t.a + 1  t.a = nil  print(t.a, t.b, #t)`.
2. Write `stock.lua`. Make a local `stock` with `apples = 3` and `pears = 5`. Add `plums = 2`. Remove `pears`. Print `stock.apples`, `stock.plums` and `stock.pears` on one line. Then count the fields that are left and print the count.
3. Print every fruit with its number in alphabetical order: collect the keys into a list, sort it with `table.sort`, and walk the list. Will this output ever change between runs?
4. Predict, then add: `local key = "apples"` and `print(stock.key, stock[key], stock["key"])`.
5. Predict the two numbers: `local t = { "a", "b", x = 1 }`, then `t[3] = "c"`, then `t[5] = "e"`. What is `#t`, and how many pairs does `pairs` walk?
6. Write `seen.lua`. From the list tea, milk, tea, tea, count how many different drinks there are, using a second table as a set.

```hint
A removed key reads as nil, and # sees only places 1, 2, 3 with no
gap. For step 3: names[#names + 1] = name inside a pairs loop, then
table.sort(names), then ipairs. For step 6: seen[vote] is nil the
first time a drink comes up.
```

```answer
1. nil	2	0
   b was made from a before a was removed. No key is a place.

2. local stock = { apples = 3, pears = 5 }
   stock.plums = 2
   stock.pears = nil
   print(stock.apples, stock.plums, stock.pears)

   local n = 0
   for name in pairs(stock) do
     n = n + 1
   end
   print(n)

   3	2	nil
   2

3. local names = {}
   for name in pairs(stock) do
     names[#names + 1] = name
   end
   table.sort(names)
   for _, name in ipairs(names) do
     print(name, stock[name])
   end

   apples	3
   plums	2

   It never changes: the list is sorted, and ipairs walks a list
   in order. The name _ is a habit for a value you do not use.

4. nil	3	nil
   stock.key and stock["key"] both ask for a key spelt k-e-y.
   stock[key] uses the variable's value, "apples".

5. 3 and 5. Place 3 continues the list, so # is 3. Key 5 does
   not, since place 4 is nil, but it is a pair like any other:
   pairs walks 1, 2, 3, 5 and x.

6. local votes = { "tea", "milk", "tea", "tea" }
   local seen = {}
   local kinds = 0
   for _, vote in ipairs(votes) do
     if not seen[vote] then
       seen[vote] = true
       kinds = kinds + 1
     end
   end
   print(kinds)            2
```

## quiz
```quiz
q: In Lua, `local field = "year"` and a table `book` has the key "year". What is the difference between `book[field]` and `book.field`?
a: `book[field]` uses the value of the variable, so it reads the key "year". `book.field` is short for `book["field"]`: the dot always means the word written after it, and that key does not exist, so it gives nil.
```

```quiz
q: A Lua table holds `{ apples = 3, plums = 2 }`. Why does `#` give 0 for it, and how do you count its fields?
a: `#` looks only for the places 1, 2, 3 of a list, and this table has none. Walk the table with `pairs` and add one to a counter each turn.
```

```quiz
q: In Lua, `trip.flight` prints nil, but `trip.flight.city` stops the program. Why is one safe and the other not?
a: Reading a missing key of a table gives `nil`. The second line then asks `nil` for a field, and `nil` is not a table: "attempt to index a nil value (field 'flight')". Test the middle first: `if trip.flight then`.
```

```quiz
q: A Lua program prints a table's fields with `pairs`, and the lines come in a different order on the next run. Is that a bug in the program?
a: Only if the program needs an order. `pairs` walks the slots of a hash table, and the hash of a string differs from run to run. For a fixed order, collect the keys into a list, sort it, and walk the list.
```

```quiz
q: In Lua, how do you remove a key from a table, and how do you ask whether a key is present?
a: Assign `nil` to it: `t.key = nil`. A missing key reads as `nil`, so presence is `t.key ~= nil`. Lua has no separate state for a key that is present and holds nil.
```

```quiz
q: A Python list cannot be a dictionary key, yet a Lua table can be a key in another table. What makes that safe?
a: Lua hashes which table it is, not what it holds. Changing the content cannot move the key, and two tables with equal content are simply two different keys.
```

## mistakes
- Writing `t.key` when `key` is a variable. The dot means the literal word. Use `t[key]`.
- Using `#` to count a map. It sees only the list part and says 0. Count with a `pairs` loop.
- Chaining through a field that may be missing. `a.b.c` stops when `a.b` is `nil`. Test the middle, or write `a.b and a.b.c`.
- Relying on the order of `pairs`. It can change between runs. Sort a list of the keys.
- Testing presence with `if t.key then` when the value may be `false`. Both `false` and a missing key take the else branch. Compare with `nil`.

## recap
- A map is the same table as a list, with other keys; `t.name` is short for `t["name"]`.
- A missing key reads as `nil`, assigning adds, and assigning `nil` removes.
- `pairs` walks every pair in no promised order; `#` and `ipairs` see only the list part.
- Number keys in a row live in an array part and all other keys in a hash table, both inside the one table.
- Libraries such as `string`, and the globals themselves, are tables: a dot is a table lookup.

## next
Next: functions, which are values that can sit in a table, and closures, functions that remember.
