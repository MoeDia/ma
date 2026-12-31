---
id: review-1
title: Review: nothing new, all together
part: programming
order: 220
minutes: 28
needs: [dictionaries]
---
## idea
Nothing new here. This lesson puts the tools of the Python lessons so far side by side and trains a skill that the single lessons could not: reading a program that somebody else wrote, and knowing what it prints before it runs.

Each tool you have answers one question.

- A variable remembers one value under a name.
- A list keeps many values in the order they came.
- A dictionary finds a value by a key you chose.
- `if` runs a block only when a condition is true.
- `for` runs a block once for each value; `while` runs it until a condition turns false.
- A variable made before a loop carries a total, a count or a best-so-far from turn to turn.
- A comprehension builds a new collection from an old one.
- `sorted` with a key puts values in the order that matters.

Under all of them lies one rule: a name points at an object. An assignment moves a name. `append`, and an assignment to a key or a place, change an object, and every name that points at it sees the change.

A real program is these tools in some order, and the hard part is the order, not the tools. So read a program the way Python runs it. First find the data: which names hold lists or dictionaries, and what is in them? Then find the variables that are made before a loop and changed inside it: they hold the answer. Then go through the loop by hand, one turn a row, and write down what each of those variables holds. Last, read the lines after the loop, which use the finished values.

Writing goes the same way, one step at a time. Write one line, run it, read what it says. When the output surprises you, print the variable you are unsure of. The program shows what it holds, and that is often not what you thought it held.

Read the indents too. A line inside the block runs once for each turn. A line back at the left edge runs once, after the loop.

## example
A shelf, read in one go. Before you run it, do the four reading steps on paper and write down the three lines you expect. In `~/code/python`, save it as `shelf-review.py`:

```python
books = {"Kokoro": 248, "Snow Country": 175, "Emma": 474}
pages = 0
long_ones = []
for title, n in books.items():
    pages += n
    if n > 200:
        long_ones.append(title)
print("pages", pages)
print("long", sorted(long_ones))
print("shortest", min(books, key=lambda title: books[title]))
```

```bash
python3 shelf-review.py
```

```output
pages 897
long ['Emma', 'Kokoro']
shortest Snow Country
```

The data is one dictionary: titles as keys, page counts as values. Two variables are made before the loop: `pages`, a running total that starts at 0, and `long_ones`, a list that starts empty. The loop takes one pair a turn. Every turn adds to the total. Only the turns where the `if` says yes change the list. After the loop, `sorted` makes a new list in A to Z order for printing, which is why Emma is in front though Kokoro went in first. `min` asks the lambda for the page count of each title and gives the title with the smallest answer.

Now the case that surprises. Guess the output of this line:

```bash
python3 -c 'a = [3, 1, 2]; b = a; b.sort(); print(a)'
```

```output
[1, 2, 3]
```

`a` was sorted, though the line says `b.sort()`. Two lessons meet here. `b = a` gave one list two names, and `.sort()` changes a list in place.

## deeper
The trace of the example is the whole truth about it. Three names change as the loop runs, so the table has a column for each:

```picture
 turn   title            n     pages   long_ones
 ----   -------------   ---    -----   ------------------
 start                            0    []
   1    Kokoro          248     248    ['Kokoro']
   2    Snow Country    175     423    ['Kokoro']
   3    Emma            474     897    ['Kokoro', 'Emma']
```

A table like this is what Python itself keeps while it runs: the table of names from the lesson on variables, changed one line at a time. Reading code means running that table in your head. When a program is too long for that, print the row at the end of the block and let Python draw the table for you.

For any line you do not understand, three questions settle it.

Which names exist at this line, and what does each point at? A name exists only after the line that assigns it has run. A NameError means the answer was "not yet", or that the spelling differs.

Does the line move a name or change an object? `pages += n` moves the name `pages` to a new number. `long_ones.append(title)` changes the list. `sorted(long_ones)` does neither: it builds a new list and leaves both the name and the old list alone.

How many times does the line run? Once at the left edge. Once a turn inside a loop. Never, if it is under an `if` that says no, or in a loop over nothing.

The questions also explain where each mistake of the earlier lessons comes from. A total that is reset every turn is a line that runs too often. A total printed on every turn is the same. A backup list that changes with the original is two names for one object. A sorted list that turns into `None` is a method that changed its object and had nothing to give back.

## exercise
Work in `~/code/python`. Step 1 uses this program. Do not type it in yet:

```python
stock = {"tea": 4, "milk": 0, "juice": 2}
order = ["tea", "juice", "tea", "water"]
missing = []
for item in order:
    if stock.get(item, 0) > 0:
        stock[item] = stock[item] - 1
    else:
        missing.append(item)
print(stock)
print(missing)
print(sorted(stock, key=lambda item: stock[item]))
```

Step 4 uses these three lines, which follow a dictionary `desks`:

```text
names = list(desks)
ordered = names.sort()
print(ordered[0])
```

1. Read, then run. Trace the first program on paper and write down its three lines of output. Then save it as `puzzle.py`, run it, and compare.
2. Write `review.py`. Make a dictionary `desks`: code 3, web 1, games 2, the windows open on each desk. Loop over its pairs. Each turn prints the name, its windows, and `busy` if more than 2, else `quiet`. Keep a running total and print `total 6` after the loop. Then print the busiest desk with `max`, and the names sorted from fewest windows to most. Run after each step.
3. Predict, then change one thing: add `"music": 3` to the dictionary. Which desk does `max` give now, and why?
4. Find the bug. The three lines above should print the first name in A to Z order, and stop with a TypeError instead. Say why from what you know, then repair them.

```hint
In the puzzle, .get(item, 0) answers 0 for a thing that is not in
stock at all, so it takes the else. In step 4, ask what .sort()
gives back, and what [0] of that would mean.
```

```answer
1. {'tea': 2, 'milk': 0, 'juice': 1}
   ['water']
   ['milk', 'juice', 'tea']

   The trace, one row a turn:

   item    stock                                   missing
   tea     {'tea': 3, 'milk': 0, 'juice': 2}       []
   juice   {'tea': 3, 'milk': 0, 'juice': 1}       []
   tea     {'tea': 2, 'milk': 0, 'juice': 1}       []
   water   {'tea': 2, 'milk': 0, 'juice': 1}       ['water']

   water is not a key, so .get gave 0 and the else block ran. The
   last line sorts the keys by their values: 0, 1, 2.

2. review.py:

   desks = {"code": 3, "web": 1, "games": 2}
   total = 0
   for name, windows in desks.items():
       total += windows
       if windows > 2:
           print(f"{name} {windows} busy")
       else:
           print(f"{name} {windows} quiet")
   print("total", total)
   print("busiest", max(desks, key=lambda name: desks[name]))
   print(sorted(desks, key=lambda name: desks[name]))

   code 3 busy
   web 1 quiet
   games 2 quiet
   total 6
   busiest code
   ['web', 'games', 'code']

3. Still code. code and music both have 3, and max keeps the first
   of equal answers. The total becomes 9, and the sorted list ends
   with 'code', 'music', in the order they have in the dictionary.

4. names.sort() puts the list in order in place and gives back
   None, so ordered is None, and None has no place 0:
   TypeError: 'NoneType' object is not subscriptable
   Repair: ordered = sorted(names), or sort and then use names[0].
```

## quiz
```quiz
q: A Python program makes `total = 0` before a `for` loop and a line `print(total)` sits indented inside the loop, after the adding. The list has four numbers. How many lines are printed, and what do they show?
a: Four lines, one for each turn, showing the total so far after each number. A line inside the block runs once a turn. To print only the final total, move the line back to the left edge, after the loop.
```

```quiz
q: In Python, `a = [3, 1, 2]`, then `b = a`, then `b.sort()`. What does `print(a)` write, and which two rules explain it?
a: [1, 2, 3]. `b = a` makes a second name for the same list; it copies nothing. `.sort()` changes the list in place. So the one list is sorted, and both names show it.
```

```quiz
q: In Python, `stock = {"tea": 4}`. What does `stock.get("water", 0) > 0` work out to, and what would `stock["water"] > 0` do instead?
a: False: `.get` answers 0 for a missing key, and 0 > 0 is false. `stock["water"]` would stop the program with a KeyError, because square brackets require the key to be there.
```

```quiz
q: When reading a Python loop you did not write, why look first for the variables that are made before the loop and changed inside it?
a: They are the only things that carry anything from one turn to the next, so they hold what the loop is working out. Following them turn by turn, in a trace, shows what the loop does.
```

```quiz
q: For a line of Python inside a program, what does the question "does it move a name or change an object?" decide?
a: Who else is affected. Moving a name, as `x = x + 1` does, affects that name only. Changing an object, as `items.append(1)` does, shows through every name that points at the same object.
```

## mistakes
- Running a program to find out what it does, without a guess. You learn what happened and not why. Write down the expected output first; the lesson is in the difference.
- Reading the loop and skipping the lines before it. The start values decide the answer. Read what each carried variable holds before the first turn.
- Tracing in your head past three variables. One slips, and the rest is wrong. Write the table on paper, or print the row inside the loop.
- Indenting the final print. It then runs once a turn. Lines that report the finished answer belong at the left edge.
- Keeping the answer of a method that changes in place, as in `x = names.sort()`. The answer is `None`. Use the list itself afterwards, or `sorted`.

## recap
- Read a program in the order Python runs it: the data, the carried variables, the loop turn by turn, then the lines after.
- A trace table, one row a turn and one column a name, is what the program really does.
- Ask of any line: which names exist here, does it move a name or change an object, and how often does it run?
- Predict before every run; the surprise shows what you have not understood yet.

## next
Next: functions, which give a piece of work like these loops a name, so that it is written once and run wherever it is needed.
