---
id: proj-wordfreq
title: Project: the word counter
part: programming
order: 700
minutes: 35
needs: [lua-modules-require]
---
## idea
You build one program from the Lua of the last six lessons: it reads a text and prints its most frequent words, the most frequent first. Plan it as you planned the tally in Python, by asking which shape the data has at each step.

The text arrives as one string. The question "which words?" turns it into words, one at a time. The question "how often each?" needs a number found by a word: a table used as a map. The question "which are most frequent?" needs an order, and a map has none, so the words go into a list that is then sorted. String, map, sorted list: three shapes, and one tool for each step between them.

The first step needs a way to say what a word is.

```term pattern
Lua's own short way to describe a piece of text. `%a` stands for one letter, `%d` for one digit, `%s` for one blank such as a space, and a `+` after any of them means "one or more". It is a smaller language than the regular expressions you used in Python, and `%` does the work the backslash does there.
```

```term gmatch
`for word in text:gmatch("%a+") do` gives every piece of the text that fits the pattern, one each turn, from left to right.
```

The second step is one line: `counts[word] = (counts[word] or 0) + 1`. A word met for the first time is a missing key, which reads as `nil`, and `or 0` turns that into a start of 0. It is Python's `counts.get(w, 0) + 1`, built from two rules you know.

The third step uses `table.sort` with a rule of your own.

```term order function
a function handed to `table.sort` as its second argument. It takes two items and returns true when the first must come before the second. `function(a, b) return a > b end` sorts from large to small.
```

Two more tools. `io.read("a")` reads everything from standard input as one string, so the program works at the end of a pipe or with `<`. And `arg` is the list of words after the file name on the command line, all strings: `arg[1]` is the first.

Build it in pieces and run after each one. The counting goes into a module that neither reads nor prints, so each of its functions can be tried alone.

## example
Watch the counting line work on something small. Make the project's folder and write `trace.lua` in it. Guess the last line:

```bash
mkdir -p ~/code/lua/wordfreq && cd ~/code/lua/wordfreq
nvim trace.lua
```

```lua
local counts = {}
for word in ("the tea, the bread!"):gmatch("%a+") do
  counts[word] = (counts[word] or 0) + 1
  print(word, counts[word])
end
print(counts.the, counts.tea, counts.milk)
```

```bash
lua5.4 trace.lua
```

```output
the	1
tea	1
the	2
bread	1
2	1	nil
```

Each row is one turn. The comma, the spaces and the `!` are not letters, so they end a piece and belong to none. On rows 1, 2 and 4 the word was a new key, and `or 0` supplied the start. On row 3 the key was there and held 1. The table was never told the words in advance, and a word that never came, `milk`, reads as `nil`.

Now the case that surprises. Predict the pieces:

```bash
lua5.4 -e 'for w in ("Do not stop: café, 2 cups"):gmatch("%a+") do
  io.write("[", w, "] ") end print()'
```

```output
[Do] [not] [stop] [caf] [cups] 
```

`io.write` writes its values with nothing between and no new line. The digit is gone, as the pattern asked for letters. But `café` lost its last letter. `%a` tests one byte at a time, and it knows only the letters a to z and A to Z. The two bytes of `é` are not among them, so they ended the word. The program you build counts English words, and now you know where it stops being right.

## deeper
The whole program is a chain of shapes:

```picture
 "The tea, the bread"                one string
        |   text:lower():gmatch("%a+")
        v
 the   tea   the   bread             words, one each turn
        |   counts[word] = (counts[word] or 0) + 1
        v
 { the = 2, tea = 1, bread = 1 }     a map, in no order
        |   pairs into a list, then table.sort with a rule
        v
 { "the", "bread", "tea" }           a list of names, ranked
        |   string.format("%-8s %3d", ...)
        v
 the        2                        lines on standard output
```

The sort is where the care goes. In Python you gave `sorted` a key function, called once on every item. Lua's sort asks your function about two items at a time: "does a come before b?" Three facts decide how to write it.

The function must be strict. It may never say yes both ways round, so it must return false for two items that rank the same. Written with `>=`, it says yes both ways for equal counts, and `table.sort` stops with "invalid order function for sorting" or leaves the list in a wrong order.

Lua's sort is not stable. Python's sort keeps equal items in their old order; Lua's may leave them in any order. And the old order here comes from `pairs`, which changes from run to run. So a rule that compares only the counts prints the words with equal counts differently each time. The cure is a second rule for ties: when the counts are equal, the name decides.

The order function is a closure. It is written inside `ranked` and uses `counts`, a local of that function, as an upvalue. `table.sort` knows nothing of `counts`. It only calls what it was given.

The cost is small. Each word is one lookup in a hash table, which takes the same time however many keys there are, so counting is one pass over the text. Sorting n names takes about n times log n steps, as in the lesson on sorting.

The same job can be done with the pipe from the lesson on text tools, `sort | uniq -c | sort -n -r`, once the text is one word per line. The Lua program adds its own idea of a word, and a module that any other Lua file can `require`.

## exercise
Work in `~/code/lua/wordfreq`. First make the text, a file `note.txt` with these two lines:

```text
The boat leaves at six. The tea is hot and the bread is warm.
Take the tea, take the bread, and do not miss the boat.
```

1. Write `words.lua`, a module with `M.count(text)`. It makes the text lower case, walks its words with `gmatch("%a+")`, and returns the table of counts. Try it alone before going on: `lua5.4 -e 'local w = require("words") local c = w.count("The tea, the bread") print(c.the, c.tea, c.milk)'`. Predict the three values.
2. Add `M.ranked(counts)`. It collects the names into a list, sorts the list with an order function (higher count first; for equal counts, the name that comes first in the alphabet), and returns the list.
3. Write `main.lua`. It requires the module, counts `io.read("a")`, and prints the first 5 names with their counts, using `string.format("%-8s %3d", name, counts[name])`. Run `lua5.4 main.lua < note.txt`.
4. Let the first word after the file name set how many lines are shown, with 5 when it is missing. Run `lua5.4 main.lua 3 < note.txt`.
5. Predict, then change one thing: take `:lower()` out of `count`. What are the first two lines now? Put it back.
6. Predict, then change one thing: replace the body of the order function with `return counts[a] >= counts[b]`. Run it twice. Put the right body back.

```hint
The order function: if counts[a] ~= counts[b] then return
counts[a] > counts[b] end, and after that return a < b. In main.lua,
tonumber(arg[1]) or 5 gives the limit, and math.min(limit, #names)
is the smaller of the two, so a short text does not print nil.
```

```answer
1. words.lua so far:

   local M = {}

   function M.count(text)
     local counts = {}
     for word in text:lower():gmatch("%a+") do
       counts[word] = (counts[word] or 0) + 1
     end
     return counts
   end

   return M

   The test prints 2	1	nil: lower() made "The" and "the" one
   key, and milk is not in the text.

2. Before return M:

   function M.ranked(counts)
     local names = {}
     for name in pairs(counts) do
       names[#names + 1] = name
     end
     table.sort(names, function(a, b)
       if counts[a] ~= counts[b] then
         return counts[a] > counts[b]
       end
       return a < b
     end)
     return names
   end

3. and 4. main.lua:

   local words = require("words")

   local limit = tonumber(arg[1]) or 5
   local counts = words.count(io.read("a"))
   local names = words.ranked(counts)

   for i = 1, math.min(limit, #names) do
     local name = names[i]
     print(string.format("%-8s %3d", name, counts[name]))
   end

   lua5.4 main.lua < note.txt

   the        6
   and        2
   boat       2
   bread      2
   is         2

   With 3 after the name, only the first three lines appear.
   arg[1] is the string "3", and tonumber makes it a number.
   With no word there, arg[1] is nil, tonumber gives nil, and the
   or supplies 5.

5. the        4
   The        2

   Without lower(), "The" and "the" are two keys. "The" also
   sorts before "and": in a comparison of strings, every capital
   letter comes before every small one.

6. lua5.4: ./words.lua:16: invalid order function for sorting

   For two words with equal counts, >= says "a before b" and also
   "b before a". No order can satisfy both, and the sort notices.
   The line number is that of the table.sort call in your file.
```

## quiz
```quiz
q: In Lua, a table `counts` maps words to numbers. What does `counts[w] = (counts[w] or 0) + 1` do for a word that is not yet a key, and why is the `or 0` needed?
a: It adds the key with the value 1. A missing key reads as `nil`, and `nil + 1` is an error; `or 0` replaces the `nil` with 0 first. For a word that is already a key, `or` keeps its count.
```

```quiz
q: A Lua program sorts words by count with `table.sort(names, function(a, b) return counts[a] > counts[b] end)`. Words with equal counts come out in a different order on each run. Why, and what is the cure?
a: Lua's sort is not stable, and the list was filled by `pairs`, whose order changes between runs. The function gives no rule for ties. Add one: when the counts are equal, return `a < b`.
```

```quiz
q: In Lua, `("café au lait"):gmatch("%a+")` gives the pieces "caf", "au" and "lait". Where did the é go?
a: `%a` tests single bytes and accepts only the letters a to z and A to Z. In UTF-8, é is two bytes that are not among them, so they are treated like a space or a comma: they end the word.
```

```quiz
q: Why is a Lua table of word counts put into a list before it is ranked, when the counts are already in the table?
a: A map has no order: `pairs` walks it as the hash table lies. `table.sort` works on a list, the places 1 to n. So the keys are collected into a list, and the list is sorted by looking each count up in the map.
```

```quiz
q: An order function for Lua's `table.sort` is written as `return a >= b`. What is wrong with it?
a: For two equal items it answers true both ways round, which no order can satisfy. The sort may stop with "invalid order function for sorting" or give a wrong result. Use `>` so that equal items give false.
```

```quiz
q: A word-counting module in Lua has a function that takes a string and returns a table, and it never reads a file or prints. What is gained by that?
a: The function can be tried alone with any string, from the command line or a test, and any program can require it: one that reads a file, one that reads a pipe, or an editor plugin. Reading and printing stay in the small file that starts the program.
```

## mistakes
- Writing `counts[w] + 1` with no `or 0`. The first time, the key is missing, and Lua stops with "attempt to perform arithmetic on a nil value (field '?')". Write `(counts[w] or 0) + 1`.
- Sorting the map itself. `table.sort(counts)` sees no places 1, 2, 3 and does nothing. Collect the keys into a list and sort that.
- Forgetting `:lower()`. `The` and `the` are counted apart. Lower the text before it is cut into words.
- Running `lua5.4 main.lua note.txt` without the `<`. The program reads standard input, which is the keyboard, and waits. Ctrl+C stops it; then give it the file with `<`.
- Comparing with `>=` or `<=` in an order function. Equal items must give false. Use `>` or `<`, and a second rule for ties.

## recap
- Plan a program by the shapes of its data: here a string, a map from word to count, and a sorted list of names.
- `text:gmatch(pattern)` gives each matching piece in turn; `%a+` is a run of the letters a to z, in either case.
- `(t[k] or 0) + 1` counts, because a missing key reads as `nil`.
- `table.sort(list, f)` asks `f` whether a comes before b; `f` must be false for equal items, and ties need their own rule because the sort is not stable.
- A module that only computes can be tested alone and used by any program.

## next
Next: errors, how one stops a Lua program, and how `pcall` catches it.
