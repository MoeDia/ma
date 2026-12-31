---
id: data-structures
title: Sets and tuples
part: programming
order: 290
minutes: 24
needs: [dictionaries, scope]
---
## idea
You have two main containers. A list keeps values in a row, in the order they were added, and lets a value be there many times. A dictionary finds a value by its key. You have met two smaller ones in passing: the set, when a comprehension in curly braces dropped the repeats, and the tuple, as the pair that `.items()` gives. Each exists because a list promises too little.

Take two reading lists, yours and a friend's. Which books have you both read? With lists you loop over one and, for each title, search the whole of the other, and you keep the repeats out by hand. A set is made for these questions. It holds each value once, it answers `in` with one look instead of a walk, and two sets combine with one sign:

```keys
a | b   every value that is in a, in b, or in both
a & b   only the values that are in both
a - b   the values of a that are not in b
```

`set(a_list)` makes a set from a list. `s.add(x)` puts a value in and `s.discard(x)` takes one out. An empty set is written `set()`, because `{}` is the empty dictionary. The price of all this: a set has no order and no places, so there is no `s[0]`.

The tuple answers another worry. The lesson on names showed that a list can be changed by any part of a program that holds a name for it. Some things must stay as they are: a seat as row and number, a date as year, month and day, a lowest and a highest. A tuple is a row of values that is fixed when it is made. Nothing can be added, taken out or replaced. Because it cannot change, a tuple may be a dictionary key and may go into a set. A list may not.

The commas make the tuple; the round brackets are often left out. `return low, high` hands back one tuple of two values.

```term unpacking
an assignment with several names on the left and one tuple or list on the right: `x, y = spot` puts the first value in x and the second in y. The number of names must equal the number of values.
```

Three questions choose the container. May a value repeat? Does the order matter? Must it change later? A list answers yes, yes, yes. A tuple answers yes, yes, no. A set answers no, no, yes.

## example
Two reading lists with repeats in them. In `~/code/python`, write `books.py`, and guess the five lines:

```python
mine = ["Kokoro", "Emma", "Kokoro", "Walden"]
yours = ["Emma", "Ulysses", "Walden", "Emma"]
print(len(mine), len(set(mine)))
a = set(mine)
b = set(yours)
print(sorted(a & b))
print(sorted(a | b))
print(sorted(a - b))
print("Emma" in a, "Ulysses" in a)
```

```bash
python3 books.py
```

```output
4 3
['Emma', 'Walden']
['Emma', 'Kokoro', 'Ulysses', 'Walden']
['Kokoro']
True False
```

The list `mine` has four values and its set has three, because Kokoro is held once. `a & b` is what you have both read. `a | b` is every title either of you has read, each once. `a - b` is what only you have read. Each result is a new set, and `sorted` turns it into a list in order for printing.

Why `sorted` every time? Print a set as it is, three times:

```bash
python3 -c 'print({"tea", "milk", "juice"})'
python3 -c 'print({"tea", "milk", "juice"})'
python3 -c 'print({"tea", "milk", "juice"})'
```

```output
{'juice', 'tea', 'milk'}
{'milk', 'tea', 'juice'}
{'milk', 'tea', 'juice'}
```

Your three lines will differ from these, and perhaps from each other. A set promises which values it holds, and nothing about their order. The section below says where the order comes from.

Now tuples. Write `spot.py`:

```python
def low_high(nums):
    return min(nums), max(nums)

answer = low_high([12, 30, 0, 25, 8])
print(answer)
low, high = low_high([12, 30, 0, 25, 8])
print(low, high)

seats = {(1, 1): "Ada", (1, 2): "Sam"}
print(seats[(1, 2)])
```

```output
(0, 30)
0 30
Sam
```

The function returns one value, as every function does: a tuple that holds two. `answer` keeps the tuple whole. The line with two names on the left unpacks it. In `seats`, each key is a tuple of row and number, so one look finds who sits in row 1, seat 2.

## deeper
A set is the table of a dictionary with the values left out. The lesson on dictionaries drew it: a key is turned into a number, its hash, and that number says which place of the table to look at. A set keeps only the keys. Everything a set does follows from that table.

`in` is one look, because the value itself says where it would be. A value is held once, because the same value always leads to the same place. A value in a set must be one that cannot change, for the reason a dictionary key must not: `{["tea"]}` stops with a TypeError that ends `unhashable type: 'list'`. And there is no order, because the places come from the hashes, and the hash of a string differs from one run of Python to the next. A dictionary keeps a separate record of the order its keys were added in. A set keeps none.

A tuple is fixed in one exact sense: which objects it points at. Think of the arrows from the lesson on names:

```picture
 t = (["tea"], 2)

 t ----> ( o , o )        the two arrows can never be moved
           |   |
           v   v
       ["tea"]  2         the list they point at can still change

 t[0] = ["milk"]          TypeError: the tuple would have to change
 t[0].append("milk")      works: the list changes, the tuple does not
```

After the `append`, `print(t)` shows `(['tea', 'milk'], 2)`. The tuple still points at the same two objects, so it kept its promise. Such a tuple cannot be a dictionary key, though: a key must be unchangeable all the way down. A tuple of numbers and strings is.

Unpacking is not new either. `for title, year in years.items():` does it on every turn: each pair is a tuple, and the two names take its two parts. It also swaps two names in one line. In `a, b = b, a` the right side is worked out first, as in every assignment, into a tuple of the two old values. Then the names are moved.

Two spellings catch people. A tuple of one value needs its comma: `(3,)` is a tuple and `(3)` is the number 3 in brackets. And `{}` makes a dictionary, never a set.

## exercise
The people who came to a reading group on two days.

1. Predict first: what does `python3 -c 'print(len({"a", "b", "a"}), len(("a", "b", "a")))'` print? Run it.
2. In `~/code/python`, write `unique.py`. Start with `monday = ["Ada", "Sam", "Ken", "Sam"]` and `tuesday = ["Ken", "Mia", "Ada", "Ken"]`. Make a set of each. Print, on four lines: the length of the list `monday` and of its set; who came on both days; everyone who came at all; who came on Monday only. Sort the last three. Predict the four lines, then run it.
3. Predict, then change one thing: turn the last line around, so that it takes Monday's set away from Tuesday's. What does it print now?
4. Write `stats.py` with a function `stats(nums)` that returns two things, how many numbers there are and their sum. Call it on `[3, 5, 2, 8, 4]` and unpack the answer into `count` and `total`. Print both. Then predict what happens if the left side has three names, `count, total, extra`.
5. Predict which of these two lines works, and what the last line of the error says for the other: `d = {(1, 2): "a"}` and `d = {[1, 2]: "a"}`.

```hint
The signs are & for both, | for either and - for "in the first but
not in the second". The order of the two sets matters only for -.
A function hands back two things with return a, b and the caller
takes them apart with two names on the left of the =.
```

```answer
1. 2 3. The set holds "a" once. The tuple, like a list, keeps every
   value it was given.

2. unique.py:

   monday = ["Ada", "Sam", "Ken", "Sam"]
   tuesday = ["Ken", "Mia", "Ada", "Ken"]
   m = set(monday)
   t = set(tuesday)
   print(len(monday), len(m))
   print(sorted(m & t))
   print(sorted(m | t))
   print(sorted(m - t))

   4 3
   ['Ada', 'Ken']
   ['Ada', 'Ken', 'Mia', 'Sam']
   ['Sam']

3. ['Mia']. t - m is what Tuesday has and Monday has not. & and |
   give the same answer either way round; - does not.

4. stats.py:

   def stats(nums):
       return len(nums), sum(nums)

   count, total = stats([3, 5, 2, 8, 4])
   print(count, total)

   5 22

   With three names the program stops with
   ValueError: not enough values to unpack (expected 3, got 2)
   The tuple has two values, and unpacking needs one for each name.

5. The first works: a tuple of numbers cannot change, so it can be a
   key. The second stops with
   TypeError: cannot use 'list' as a dict key (unhashable type: 'list')
   A list can change, and a changed key would lead to the wrong place.
```

## quiz
```quiz
q: In Python, `a = {"tea", "milk"}` and `b = {"milk", "juice"}`. What are `a & b`, `a | b` and `a - b`?
a: `a & b` is {"milk"}, the values in both. `a | b` is tea, milk and juice, every value in either, each held once. `a - b` is {"tea"}, what `a` has and `b` has not.
```

```quiz
q: Why can a Python tuple such as (1, 2) be a dictionary key when the list [1, 2] cannot?
a: A dictionary finds a pair from its key's content, so a key must never change. A tuple is fixed when it is made. A list can be changed afterwards, and the changed key would lead to the wrong place, so Python refuses it.
```

```quiz
q: A Python program prints a set of three words, and the order differs each time the program runs. Is that a fault, and what do you do when the order matters?
a: It is not a fault. A set promises which values it holds and nothing about order: the places come from the hashes of the values, which differ between runs for strings. Print `sorted(the_set)` to get a list in a fixed order.
```

```quiz
q: In Python, `t = (["tea"], 2)`. Does `t[0].append("milk")` work, when a tuple cannot be changed?
a: It works. The tuple fixes which objects it points at, and it still points at the same list. The list itself is a mutable object and can grow. `t[0] = ["milk"]` would fail, because that would change the tuple.
```

```quiz
q: A Python function ends with `return low, high`. How many values does it return, and how does the caller get two names from it?
a: It returns one value, a tuple that holds two. The caller unpacks it with two names on the left: `low, high = the_function(...)`. The number of names must equal the number of values in the tuple.
```

```quiz
q: In Python, what do `{}`, `set()`, `(3)` and `(3,)` each make?
a: `{}` is an empty dictionary and `set()` is an empty set. `(3)` is the number 3 in brackets, and `(3,)` is a tuple of one value: the comma makes the tuple.
```

## mistakes
- Expecting a set to keep the order things went in, or to have places. It has neither, and `s[0]` is a TypeError. Use `sorted(s)` when you need an order.
- Writing `{}` for an empty set. That is an empty dictionary, and `.add` on it fails. Write `set()`.
- Using a list where the question is "is it in?" or "what do these two share?". The list is walked each time and repeats creep in. Make sets and use `in`, `&`, `|` and `-`.
- Trying to change a tuple, as in `p[0] = 9`. Python stops with a TypeError. Build a new tuple, or use a list if the values must change.
- Unpacking into the wrong number of names. Python stops with a ValueError that says how many values it expected and how many it got. Count the values the tuple holds.

## recap
- A set holds each value once, has no order, and answers `in` with one look; `&`, `|` and `-` compare two sets.
- A tuple is a row of values that is fixed when made, so it can be a dictionary key and can go into a set.
- A tuple fixes which objects it points at; a list inside it can still change.
- A function returns several things as one tuple, and unpacking gives each part a name.
- Choose by three questions: may a value repeat, does the order matter, must it change?

## next
Next: stacks and queues, two ways to use a row of values where the only thing that matters is which one comes out first.
