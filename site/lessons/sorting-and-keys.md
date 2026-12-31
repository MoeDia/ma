---
id: sorting-and-keys
title: Sorting by what matters
part: programming
order: 206
minutes: 26
needs: [comprehensions]
---
## idea
A list keeps its values in the order they were added, and a dictionary keeps its pairs the same way. That is rarely the order you want to read them in. You want the titles from A to Z, the shortest walk first, the choice with the most votes on top. Putting values in order is sorting, and Python does the work. Your part is to say what "in order" means.

There are two ways to ask, and the difference is the one from the lesson on names and objects. `sorted(titles)` builds a new list in order and leaves `titles` alone. It accepts a list, a dictionary, a set or a string, and always gives a list. `titles.sort()` is a list method that puts the list itself in order, in place, and gives nothing back.

With nothing more said, values are compared as `<` compares them: numbers by size, strings character by character, so every capital comes before every small letter. Often that is not the order that matters. Then you hand over a rule, in the form of a function: a piece of work with a name that takes a value and gives one back, as `len` does.

```term key function
a function given as `key=` to sorted, .sort, min or max. Python calls it once on every value and compares the answers instead of the values. `key=len` sorts by length.
```

Note what is handed over: `len`, with no brackets. `len("Emma")` is a call and gives 4. `len` alone is the function itself, a value like any other, and `sorted` does the calling. `reverse=True` turns the finished order around.

A ready-made function does not always exist. To sort pairs by their second half, you write a small one on the spot.

```term lambda
a function written in one line where it is needed: `lambda pair: pair[1]` takes one value, here called pair, and gives back pair[1]. The name before the colon is yours to choose.
```

```term tuple
a few values held together in round brackets, such as ("Emma", 1815). Its parts are read by place, like a list's: pair[0], pair[1]. It cannot be changed. The pairs that .items() gives are tuples.
```

Two tuples compare place by place, as two strings compare letter by letter: the first parts decide, and the second parts are asked only when the first are equal. `min` and `max` accept `key=` too, and give the one value whose answer is smallest or largest.

## example
In `~/code/python`, write `order.py`. Guess each line, above all the third:

```python
titles = ["Walden", "emma", "Kokoro", "Ulysses"]
print(sorted(titles))
print(sorted(titles, key=str.lower))
print(sorted(titles, key=len))
print(sorted(titles, key=len, reverse=True))
print(titles)
```

```bash
python3 order.py
```

```output
['Kokoro', 'Ulysses', 'Walden', 'emma']
['emma', 'Kokoro', 'Ulysses', 'Walden']
['emma', 'Walden', 'Kokoro', 'Ulysses']
['Ulysses', 'Walden', 'Kokoro', 'emma']
['Walden', 'emma', 'Kokoro', 'Ulysses']
```

The plain sort puts `emma` last: a small `e` has a larger number than any capital. `.lower()` is the twin of `.upper()`, and `str.lower` names that method without calling it, so the second line compares `walden`, `emma`, `kokoro` and `ulysses`, and prints the titles as they really are. By length, Walden and Kokoro both answer 6; they stay in the order they had. The last line shows that `titles` was never touched.

Now a dictionary. Add these lines:

```python
years = {"Kokoro": 1914, "Emma": 1815, "Walden": 1854}
print(sorted(years))
print(sorted(years.items(), key=lambda pair: pair[1]))
print(max(years, key=lambda title: years[title]))
print(sorted(["10", "9", "2"]))
```

The new lines print:

```output
['Emma', 'Kokoro', 'Walden']
[('Emma', 1815), ('Walden', 1854), ('Kokoro', 1914)]
Kokoro
['10', '2', '9']
```

`sorted(years)` loops over the dictionary, so it gets the keys. With `.items()` each value is a tuple, and the lambda answers with its year, so the pairs come oldest first. The second lambda is given a title and answers with its year, so `max` gives the title with the largest year: the key decides, and the title is what comes back. The last line is the classic trap. Those are strings, and strings compare character by character: `"1"` comes before `"2"`, so `"10"` comes before `"2"`. `key=int` sorts them as numbers.

## deeper
`sorted` with a key does three things. It calls the key function once on every value and writes the answer beside it. It puts the rows in order of the answers. It hands back the values, without the answers:

```picture
 sorted(titles, key=len)

 value       key           key   value
 "Walden"     6             4    "emma"
 "emma"       4    sort     6    "Walden"     equal keys keep
 "Kokoro"     6   ------>   6    "Kokoro"     their old order
 "Ulysses"    7             7    "Ulysses"
```

The values themselves are never compared, only the answers. That is why the key must answer with things that `<` can compare with each other. A list that mixes numbers and strings has no order: `sorted([3, "a"])` stops with a TypeError that says `'<' not supported`.

```term stable sort
a sort in which values with equal keys keep the order they had before. Python's sort is always stable.
```

Stability turns two simple sorts into one fine one. To rank by votes, with names from A to Z among equals, sort by the less important thing first, then by the more important one. The second sort keeps the first sort's order wherever votes are equal:

```picture
 start                by name               then by votes, reverse
 ("tea", 3)           ("juice", 3)          ("juice", 3)
 ("milk", 2)          ("milk", 2)           ("tea", 3)
 ("juice", 3)         ("tea", 3)            ("milk", 2)
 ("water", 2)         ("water", 2)          ("water", 2)
```

`reverse=True` keeps equal values in their old order too; it does not flip them. The other way to the same result is one sort whose key answers with a tuple, `key=lambda pair: (-pair[1], pair[0])`: votes first, negated so that the largest comes first, then the name.

`titles.sort()` gives nothing back because it changed the list in place; there is no new object to hand over. Python has a value that stands for nothing, written `None`. So `titles = titles.sort()` puts the list in order and then moves the name `titles` to `None`. The list is lost.

## exercise
The votes are counted: `{"tea": 3, "milk": 2, "juice": 3, "water": 2}`.

1. Predict first: what does `python3 -c 'print(sorted([10, 9, 2]), sorted(["10", "9", "2"]))'` print?
2. In `~/code/python`, write `rank.py`. Put the dictionary in `counts`. Print the names from A to Z. Print the pairs sorted by votes, fewest first. Print the name with the most votes, using `max`. Predict the three lines, then run it. Two names share 3 votes: which one does `max` give, and why?
3. Change one thing: make the ranking that a notice board would show. Most votes first, and names from A to Z among equals. Loop over the result and print each as `juice 3`.
4. Predict: `nums = [3, 1, 2]`, then `x = nums.sort()`, then `print(x, nums)`. What are the two things printed?

```hint
The pairs are counts.items(), and the key for votes is
lambda pair: pair[1]. For step 3, sort twice: first the pairs as they
are (tuples compare by their first part, the name), then that result
by votes with reverse=True.
```

```answer
1. [2, 9, 10] ['10', '2', '9']. Numbers go by size. Strings go
   character by character, and "1" is before "2" and "9".

2. rank.py:

   counts = {"tea": 3, "milk": 2, "juice": 3, "water": 2}
   print(sorted(counts))
   print(sorted(counts.items(), key=lambda pair: pair[1]))
   print(max(counts, key=lambda name: counts[name]))

   ['juice', 'milk', 'tea', 'water']
   [('milk', 2), ('water', 2), ('tea', 3), ('juice', 3)]
   tea

   The sort is stable: milk stays before water, and tea before
   juice, as in the dictionary. max gives tea for the same kind of
   reason: among equal answers it keeps the first one it met.

3. by_name = sorted(counts.items())
   ranked = sorted(by_name, key=lambda pair: pair[1], reverse=True)
   for name, n in ranked:
       print(name, n)

   juice 3
   tea 3
   milk 2
   water 2

   The first sort put the names in order. The second sorted by
   votes and, being stable, kept juice before tea and milk before
   water. One sort with key=lambda pair: (-pair[1], pair[0]) gives
   the same four lines.

4. None [1, 2, 3]. .sort() changed the list in place and gave back
   nothing, so x holds None. The list itself is sorted.
```

## quiz
```quiz
q: In Python, what is the difference between `sorted(items)` and `items.sort()` for a list `items`?
a: `sorted(items)` builds a new sorted list and leaves `items` as it was. `items.sort()` puts the list itself in order, in place, and gives back None. Writing `items = items.sort()` therefore loses the list.
```

```quiz
q: In Python, why does `sorted(["10", "9", "2"])` give ['10', '2', '9'], and what makes it sort by size?
a: The values are strings, and strings are compared character by character: "1" comes before "2" and "9". `sorted(["10", "9", "2"], key=int)` compares the numbers 10, 9 and 2 instead and gives ['2', '9', '10'].
```

```quiz
q: In Python's `sorted(titles, key=len)`, why is it `len` and not `len()`?
a: `key=` wants the function itself, so that `sorted` can call it once on every value. `len()` with brackets would be a call made right there, before the sort starts, and with nothing to measure it is an error.
```

```quiz
q: A Python list of pairs holds ("tea", 3), ("milk", 2), ("juice", 3) in that order. It is sorted with `key=lambda pair: pair[1]`. In what order do the three come out, and what rule decides between tea and juice?
a: milk, then tea, then juice. Tea and juice have equal keys, and Python's sort is stable: values with equal keys keep the order they had before the sort.
```

```quiz
q: In Python, what does `max(counts, key=lambda name: counts[name])` give for the dictionary `counts = {"tea": 3, "milk": 5}`, and how does it work?
a: "milk". `max` loops over the dictionary's keys and calls the lambda on each one, which answers with that key's value. It gives back the key whose answer is largest, not the answer itself.
```

```quiz
q: To rank Python pairs by score with the highest first, and by name from A to Z among equal scores, in which order do you do two sorts, and why?
a: Sort by name first, then by score with `reverse=True`. The last sort decides the main order. Because sorting is stable, pairs with equal scores keep the name order the first sort gave them.
```

## mistakes
- Writing `titles = titles.sort()`. `.sort()` gives back `None`, so the name loses its list. Write `titles.sort()` alone, or `titles = sorted(titles)`.
- Sorting numbers that are still strings, such as answers from `input`. `"10"` lands before `"9"`. Turn them into numbers first, or sort with `key=int`.
- Writing `key=len()` with brackets. That calls the function at once, with nothing in it, and stops with a TypeError. Hand over the name alone.
- Sorting a dictionary and expecting a dictionary. `sorted(counts)` gives a list of the keys. Sort `counts.items()` to keep the values with them.
- Sorting by the important thing first when sorting twice. The last sort wins. Sort by the least important key first.

## recap
- `sorted(x)` gives a new list in order; `list.sort()` orders the list in place and gives back `None`.
- `key=` is a function that Python calls once on each value; the answers are compared, the values are returned.
- `lambda value: answer` writes such a function in place; `reverse=True` turns the order around.
- Tuples compare part by part, and strings character by character, so digits in strings do not sort by size.
- The sort is stable: equal keys keep their order, so sorting twice gives a ranking with tie rules.

## next
Next: a project that counts votes with a dictionary and announces the result, using the loop, the comprehension and the sort of the last lessons.
