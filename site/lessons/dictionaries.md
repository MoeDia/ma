---
id: dictionaries
title: A dictionary finds a value by its key
part: programming
order: 200
minutes: 24
needs: [loops-2]
---
## idea
A list finds a value by its place: `books[0]`, `books[1]`. That suits things in a row. It suits badly a question such as "which year did Emma come out?". With a list of titles and a second list of years you would loop through the titles to find the place, then read the same place in the other list. You would also have to keep the two lists in step for ever.

A dictionary holds the two halves together, and finds the value straight from the name.

```term dictionary
pairs of a key and its value, written between curly braces with a colon inside each pair: {"Kokoro": 1914, "Emma": 1815}.
```

```term key
the half of a pair that a dictionary finds the value by. Each key is in a dictionary once. A string or a number can be a key.
```

The square brackets you know from lists now take a key in place of a number. `years["Kokoro"]` reads the value. `years["Walden"] = 1854` is an assignment: it adds the pair if the key is new, and replaces the value if the key is there. So a dictionary grows as the program runs, and never holds one key twice.

`len(years)` counts the pairs. `"Emma" in years` asks whether that key is there. `in` looks at keys only, never at values.

Reading a key that is not there stops the program with a KeyError. When a key may be missing, `years.get("Ulysses", 0)` gives its value, or the second thing in the brackets when there is no such key.

A `for` loop over a dictionary gives its keys, in the order they were added. Most loops want both halves:

```term items
years.items() gives every pair of a dictionary; `for title, year in years.items():` puts the key in the first name and the value in the second, each turn. years.values() gives the values alone.
```

Because a dictionary can start empty, as `{}`, and grow, a loop can fill it. `counts[word] = counts.get(word, 0) + 1` is the running total of the last lesson, with one total for every different word.

## example
Books and the year each came out. In `~/code/python`, write `years.py`. Guess what the second print writes before you run it:

```python
years = {"Kokoro": 1914, "Emma": 1815}
years["Walden"] = 1854
years["Emma"] = 1816
print(years["Kokoro"])
print(len(years))
for title, year in years.items():
    print(title, year)
```

```bash
python3 years.py
```

```output
1914
3
Kokoro 1914
Emma 1816
Walden 1854
```

Lines 2 and 3 look the same and do different things. `"Walden"` was a new key, so a pair was added. `"Emma"` was there, so its value was replaced: three pairs, not four. The loop gives the pairs in the order the keys first went in, so Emma keeps her place though her value is newer.

Now three questions about what is in it. Add these lines to the end of the file and guess each answer:

```python
print("Emma" in years)
print(1914 in years)
print(years.get("Ulysses", "not here"))
print(years["Ulysses"])
```

The first five lines come as before. Then:

```output
True
False
not here
```

After those three lines Python stops, and the last line of the error is:

```output
KeyError: 'Ulysses'
```

`1914 in years` is `False` though 1914 is in plain sight: `in` asks about keys, and 1914 is a value. `.get` answered for the missing key without stopping. The square brackets did not: a KeyError names the key that was asked for and not found. Remove that last line again.

## deeper
A list that is asked `"Emma" in titles` compares the word with each value in turn, from the first. A dictionary does not search. It works out from the key itself where the pair is kept.

Python turns the key into a number, called its hash. The same key always gives the same number during a run. That number, cut down to the size of the dictionary's table, is the place to look:

```picture
 years["Emma"]

 "Emma" --> hash --> a large number --> cut to size --> place 3

  place   key         value
    0
    1     "Kokoro"    1914
    2
    3     "Emma"      1816     <-- looked at, and nothing else
    4     "Walden"    1854
    5
```

The places in the picture are invented; the real ones differ from run to run. The point is the arrow: one sum, one look. With three pairs or three million, reading by key takes about the same time. A later lesson opens this machine fully. Four things you have seen already follow from it.

Each key is there once, because the same key always leads to the same place, and a place holds one pair. Assigning again can only replace.

A key must be a value that cannot change. If a key changed after it was stored, its hash would lead to a different place and the pair would be lost. A list can change, so Python refuses it: `{["a"]: 1}` stops with a TypeError that says `unhashable type: 'list'`. Strings and numbers never change, so they are safe keys.

The dictionary works in one direction. From key to value is one look. From value to key there is no arrow: you loop over `.items()` and compare, as with a list.

The order of the pairs is kept apart from the table, as a plain record of what was added when. That is why the loop gives the pairs in the order they went in, though the places in the table are scattered.

## exercise
The ages of three people: Ada 11, Sam 30, Ken 7.

1. Predict first: does `python3 -c 'd = {"a": 1}; d["a"] = 2; d["A"] = 3; print(d)'` print one pair, two or three? Run it.
2. In `~/code/python`, write `ages.py`. Make a dictionary `ages` with Ada and Sam. On the next line add Ken by assigning. Print Ada's age by key. Loop over `ages.items()` and print each pair as `Ada is 11`, with an f-string. Last, print `ages.get("Nobody", 0)`. Predict the five lines, then run it.
3. Predict, then change one thing: add `print(ages["Nobody"])` as the last line. Which word starts the last line of the error, and what follows it? Remove the line.
4. Count words. Under the rest, start with `counts = {}` and loop over the list `["tea", "milk", "tea"]`. Each turn, add one to the count of that word and print the word and the whole dictionary. Predict the three lines.
5. Predict: what happens in step 4 if the line in the loop is `counts[word] = counts[word] + 1`?

```hint
ages = {"Ada": 11, "Sam": 30}, then ages["Ken"] = 7. The loop is
for name, age in ages.items(): and the count line reads the old count
with .get, so that a word not seen yet counts from 0:
counts[word] = counts.get(word, 0) + 1
```

```answer
1. Two pairs: {'a': 2, 'A': 3}. The second assignment replaced the
   value of "a". "A" is a different string, so it is a different key.

2. ages.py:

   ages = {"Ada": 11, "Sam": 30}
   ages["Ken"] = 7
   print(ages["Ada"])
   for name, age in ages.items():
       print(f"{name} is {age}")
   print(ages.get("Nobody", 0))

   11
   Ada is 11
   Sam is 30
   Ken is 7
   0

   Ken comes last because his key was added last.

3. KeyError: 'Nobody'. Square brackets promise that the key is there.
   When it is not, Python stops and names the key.

4. counts = {}
   for word in ["tea", "milk", "tea"]:
       counts[word] = counts.get(word, 0) + 1
       print(word, counts)

   tea {'tea': 1}
   milk {'tea': 1, 'milk': 1}
   tea {'tea': 2, 'milk': 1}

   The first tea and the milk were new keys: .get gave 0, and a pair
   was added with 1. The second tea found 1 and replaced it with 2.

5. It stops on the first turn with KeyError: 'tea'. The right side is
   worked out first, and it reads a key that is not there yet.
```

## quiz
```quiz
q: A Python dictionary is `d = {"a": 1}`. After `d["a"] = 5` and `d["b"] = 7`, how many pairs does it hold, and why?
a: Two: {"a": 5, "b": 7}. Assigning to a key that is there replaces its value; assigning to a new key adds a pair. A key is never held twice.
```

```quiz
q: In Python, `years = {"Kokoro": 1914}`. Why is `1914 in years` False?
a: `in` on a dictionary asks whether a key is there, and 1914 is a value. The keys are what the dictionary can find at once; to look for a value you loop over the pairs.
```

```quiz
q: In Python, what is the difference between `d["x"]` and `d.get("x", 0)` when the dictionary `d` has no key "x"?
a: `d["x"]` stops the program with a KeyError. `d.get("x", 0)` gives 0 and the program goes on. Use `.get` when a missing key is a normal case.
```

```quiz
q: Why can a Python dictionary with a million pairs read one key about as fast as a dictionary with three?
a: It does not search the pairs. It turns the key into a number, its hash, and that number says where the pair is kept, so one look is enough whatever the size.
```

```quiz
q: Python refuses a list as a dictionary key but accepts a string. What is the reason?
a: The place of a pair is worked out from its key, so a key must never change. A list can be changed after it is made; a string cannot. A changed key would lead to the wrong place.
```

```quiz
q: A Python loop counts words with `counts[w] = counts.get(w, 0) + 1`. What goes wrong if it says `counts[w] = counts[w] + 1` instead, starting from an empty dictionary?
a: It stops with a KeyError on the first word. The right side is worked out first, and it reads a key that has not been added yet. `.get(w, 0)` gives 0 for a new word.
```

## mistakes
- Reading a key that may be missing with square brackets. The program stops with a KeyError. Use `.get` with a fallback, or ask `in` first.
- Looking for a value with `in`. It answers about keys, so `1914 in years` is `False`. Loop over `.items()` to search the values.
- Looping over the dictionary itself and expecting pairs. `for x in years` gives only the keys. Write `for title, year in years.items()`.
- Writing the same key twice inside the braces and expecting two pairs. The later value replaces the earlier one, and Python says nothing.
- Spelling a key with different capitals. `"emma"` and `"Emma"` are two keys, as they are two strings.

## recap
- A dictionary holds pairs and finds a value from its key in one look, however many pairs there are.
- `d[key] = value` adds a pair or replaces the value; a key is there once.
- `d[key]` stops with a KeyError for a missing key; `d.get(key, other)` gives `other` instead.
- `in` and a plain `for` see the keys; `.items()` gives both halves.
- `counts[w] = counts.get(w, 0) + 1` counts things: one running total for each key.

## next
Next: what a name really is, and why a second name for the same list or dictionary sees every change made through the first.
