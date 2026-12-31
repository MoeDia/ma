---
id: comprehensions
title: A loop in one line: comprehensions
part: programming
order: 204
minutes: 24
needs: [mutable-and-names]
---
## idea
In the last lesson a loop could not double a list by assigning to its loop name, so you built a new list: an empty list, a `for` line, and an `append` in the block. That shape comes back all the time. A list of prices becomes a list of prices with tax. A list of titles becomes the titles longer than four letters. Each time, three or four lines say one small thing, and the reader must take them apart to see that all they do is build a list.

Python has a way to write that shape as one value. `[n * 2 for n in pages]` is a new list. Read it from the middle: `for n in pages` is the loop you know, and the part in front of it, `n * 2`, is what each turn puts into the new list. An `if` at the end keeps only some turns: `[n for n in pages if n > 10]` lets a value in only when the condition is true. The first part shapes each value, and the last part chooses which values take part.

```term comprehension
a new list, dictionary or set written as one expression: what to make, then a for part, then an optional if part, all inside the brackets of the thing being built.
```

The brackets decide what is built. Square brackets build a list. Curly braces with a colon build a dictionary: `{t: len(t) for t in titles}`. Curly braces without a colon build a set.

```term set
values with no repeats and no promised order, written in curly braces: {4, 6}. Putting in a value that is there already changes nothing.
```

```term generator expression
a comprehension with no brackets of its own, written inside a call: sum(n for n in pages if n > 10). It makes the values one at a time for the call and builds no list.
```

Three calls suit a generator expression well. `sum(...)` adds the values up. `any(...)` is `True` when at least one value is true. `all(...)` is `True` when no value is false.

A comprehension is for building a new collection. When the block of a loop does something else, such as printing, or changing another variable, or keeping a running value from turn to turn, the plain loop is the right tool.

## example
The pages read on five days, again. In `~/code/python`, write `reading.py`, and guess the three lines:

```python
pages = [12, 30, 0, 25, 8]
doubled = [n * 2 for n in pages]
big = [n for n in pages if n > 10]
print(doubled)
print(big)
print(pages)
```

```bash
python3 reading.py
```

```output
[24, 60, 0, 50, 16]
[12, 30, 25]
[12, 30, 0, 25, 8]
```

`doubled` has one value for every value of `pages`, each changed. `big` has fewer values, each unchanged, because the `if` let three turns through. `pages` is as it was: a comprehension always makes a new object.

Now the other brackets, and the three calls. Add these lines:

```python
titles = ["Kokoro", "Emma", "Walden", "Emma"]
print({t: len(t) for t in titles})
print({len(t) for t in titles})
print(sum(n for n in pages if n > 10))
print(any(n == 0 for n in pages))
print(all(n > 0 for n in pages))
```

The new lines print:

```output
{'Kokoro': 6, 'Emma': 4, 'Walden': 6}
{4, 6}
67
True
False
```

Four titles went in and three pairs came out, because a dictionary holds a key once: the second Emma replaced the first. The set of lengths holds two values, because 6 came twice and 4 came twice. `sum` added 12, 30 and 25. One day had no pages, so `any` found its `True`, and for the same reason `all` found a `False`.

## deeper
A comprehension is the loop you would have written. Python makes an empty list, runs the `for` part, checks the `if` part on each turn, appends, and hands you the finished list:

```picture
 big = [n for n in pages if n > 10]
        1 2222222222222 333333333

 the same work, by hand:

 big = []
 for n in pages:            2   the for part: the loop itself
     if n > 10:             3   the if part: which turns count
         big.append(n)      1   the front part: what goes in
```

So everything you know about the loop holds: the order of the values is kept, and an empty list gives an empty result. One thing differs. After a plain `for` loop, the loop name still holds the last value. The name inside a comprehension lives only inside the brackets. `print(n)` after `reading.py` stops with a NameError, because that `n` never existed outside.

A generator expression goes one step further and does not build the list at all. It is a promise to make the values when asked, like `range` in the lesson on loops, which had to be wrapped in `list` to be seen. Print one and you see the promise, not the values: `print(n * 2 for n in pages)` writes `<generator object <genexpr> at` and an address. `sum` asks it for value after value and keeps only the running total. Nothing else is stored, which matters when there are millions of values.

`any` and `all` stop early, as `or` and `and` do in the lesson on comparisons. `any` stops asking at the first true value, and `all` at the first false one. That explains what they say about nothing at all: `any` of an empty list is `False`, because no true value was found, and `all` of an empty list is `True`, because no false value was found.

A comprehension has a limit of taste, not of power. It reads well while it says one thing: these values, shaped like this, when that holds. When it needs two `for` parts, a long condition, or a comment to be understood, write the loop.

## exercise
The five walks from the lesson on running totals: 3, 5, 2, 8 and 4 km.

1. Predict first: what is `[n + 1 for n in [1, 2, 3] if n != 2]`? Check with `python3 -c 'print([n + 1 for n in [1, 2, 3] if n != 2])'`.
2. In `~/code/python`, write `walks.py`. Put the distances in `km`. Print five things, each made in one line: the distances in metres; the walks longer than 4 km; the total of only those walks; whether any walk was longer than 7 km; whether all walks were longer than 2 km. Predict each line, then run it.
3. Change one thing: write the second of them again as a plain loop with `append`, under the rest, and print it. The two lines must match.
4. Predict: what does `print(n)` do as the last line of the file, if step 3 is removed again? And with step 3 in place?
5. Decide: you want to print every walk with the total so far beside it. Comprehension or loop, and why?

```hint
Metres are n * 1000. The total of some values is sum with a generator
expression: no square brackets, and the if part at the end. For any
and all, the thing in front of for is a comparison, such as n > 7.
```

```answer
1. [2, 4]. The if part drops the 2 before anything is added to it;
   1 and 3 each get one more.

2. walks.py:

   km = [3, 5, 2, 8, 4]
   print([n * 1000 for n in km])
   print([n for n in km if n > 4])
   print(sum(n for n in km if n > 4))
   print(any(n > 7 for n in km))
   print(all(n > 2 for n in km))

   [3000, 5000, 2000, 8000, 4000]
   [5, 8]
   13
   True
   False

   One walk is 8 km, so any is True. One walk is exactly 2 km, which
   is not longer than 2, so all is False.

3. long_walks = []
   for n in km:
       if n > 4:
           long_walks.append(n)
   print(long_walks)

   [5, 8]

4. Without the loop of step 3: NameError: name 'n' is not defined.
   The n of a comprehension lives only inside its brackets. With the
   loop in place it prints 4: a plain for loop leaves its name
   behind, holding the last value.

5. A loop. The total so far is a running value that each turn
   changes, and each turn prints. A comprehension builds a
   collection; it is not the place for work that changes other
   things.
```

## quiz
```quiz
q: In Python, what does `[n * n for n in [1, 2, 3, 4] if n > 2]` give, and which part of it chose the values?
a: [9, 16]. The `if n > 2` at the end lets only 3 and 4 take part; the `n * n` in front shapes each value that got through.
```

```quiz
q: In Python, `titles = ["Emma", "Kokoro", "Emma"]`. How many pairs does `{t: len(t) for t in titles}` hold, and why?
a: Two. A dictionary holds each key once, so the second "Emma" replaces the first pair with an equal one. The result is {"Emma": 4, "Kokoro": 6}.
```

```quiz
q: In Python, what is the difference between `sum([n for n in pages])` and `sum(n for n in pages)`?
a: Both give the same total. The first builds a whole list in memory and then adds it up. The second, a generator expression, hands the values to `sum` one at a time and stores no list.
```

```quiz
q: In Python, what do `any(n > 5 for n in [])` and `all(n > 5 for n in [])` give, and what rule explains both?
a: `any` gives False and `all` gives True. `any` looks for one true value and finds none. `all` looks for one false value and finds none. With nothing to look at, neither search succeeds.
```

```quiz
q: A Python file runs `squares = [n * n for n in [1, 2, 3]]` and then `print(n)`. What happens, and how does that differ from a plain `for` loop?
a: It stops with a NameError. The name inside a comprehension exists only inside its brackets. After a plain `for n in [1, 2, 3]:` loop, `n` would still exist and hold 3.
```

```quiz
q: A Python loop prints each price and adds it to a running total. Why is a comprehension the wrong tool for it?
a: A comprehension builds a new collection from values. This loop does things instead: it prints, and it changes a variable that must last from turn to turn. Work like that belongs in a plain loop.
```

## mistakes
- Putting the `if` in front, as `[if n > 10 n for n in pages]`. Python stops with a SyntaxError. The order is fixed: what to make, then `for`, then `if`.
- Expecting the old list to change. A comprehension makes a new list, so `[n * 2 for n in pages]` alone on a line builds it and drops it. Keep it in a name.
- Printing a generator expression and seeing `<generator object ...>`. The values are not made until something asks. Wrap it in `list(...)` to see them, or give it to `sum`, `any` or `all`.
- Using a comprehension only to run `print` on each value. It works, and builds a useless list of answers nobody wants. A `for` loop says what you mean.
- Packing two loops and a long condition into one line. It runs, and nobody can read it. Write the plain loop.

## recap
- `[what for name in values if condition]` is the build-a-list loop written as one value; the old list is left alone.
- The brackets choose the result: `[ ]` a list, `{k: v ...}` a dictionary, `{ ... }` a set, with no repeats.
- Without brackets inside `sum`, `any` or `all`, the values are made one at a time and no list is stored.
- The loop name of a comprehension does not exist outside it.
- Use a comprehension to build a collection, and a plain loop to do things.

## next
Next: sorting, where the order of a list is decided by a small rule you hand to Python.
