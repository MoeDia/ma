---
id: standard-library
title: What Python already brings
part: programming
order: 344
minutes: 28
needs: [modules-imports]
---
## idea
In the lesson on dictionaries you wrote a loop that counts words: an empty dictionary, a `for`, and `counts[w] = counts.get(w, 0) + 1`. It works. It is also a job that thousands of programs need, and so it has been written already, tested far more than your copy ever will be, and put where every Python program can import it.

That place is the standard library: about two hundred modules that are installed with Python. On this PC they sit in `/usr/lib/python3.14`, most of them as plain `.py` files. You have used five so far: `collections`, `json`, `csv`, `pathlib` and `sys`. Before you write a helper, ask whether it is there. The hard part is knowing what to ask for, so here is a first map, by need:

```keys
collections   Counter counts things; defaultdict groups them
itertools     pairs, orderings and other ways to walk through values
random        numbers and choices made by chance
math          square roots, rounding up and down, pi
statistics    the mean, the middle value and the spread of numbers
textwrap      breaks long text into lines of a given width
shutil        copies and moves files, finds programs, measures disks
```

No one keeps all of it in their head. What you keep is the map and three ways to look, none of which needs the network. `dir(module)` lists the names in a module. `help(thing)` shows what its writer wrote about it. `python3 -m pydoc NAME`, typed at the shell, shows the same help for a module or for one function, and `q` leaves it.

```term Counter
a dictionary from collections that counts. Counter(a_list) holds each different value as a key and the number of times it came as the value. A key that is not there reads as 0.
```

```term defaultdict
a dictionary from collections that makes a start value for a key the first time the key is read. defaultdict(list) starts every new key with an empty list.
```

```term seed
the number that the random module starts its calculation from. The same seed gives the same row of "chance" numbers. Without one, Python takes a different start on every run.
```

## example
Counting and grouping. In `~/code/python`, write `common.py`, and guess the third line and the last line of the output:

```python
from collections import Counter, defaultdict

words = ["tea", "milk", "tea", "juice", "tea", "milk"]

counts = Counter(words)
print(counts)
print(counts.most_common(1))
print(counts["water"])

by_length = defaultdict(list)
for w in words:
    by_length[len(w)].append(w)
print(dict(by_length))
print(by_length[9], len(by_length))
```

```bash
python3 common.py
```

```output
Counter({'tea': 3, 'milk': 2, 'juice': 1})
[('tea', 3)]
0
{3: ['tea', 'tea', 'tea'], 4: ['milk', 'milk'], 5: ['juice']}
[] 4
```

`Counter(words)` did the whole counting loop, and prints the most common first. `most_common(1)` gives a list with the top pair. `counts["water"]` is 0 where a plain dictionary would stop with a KeyError.

The grouping loop has no "is this key new?" test. The first time `by_length[3]` was read there was no key 3, so the defaultdict made an empty list, stored it, and handed it over for the `append`. The last line shows the price. Only reading `by_length[9]` made a key 9, and the dictionary now has four keys.

Numbers and chance, in `chance.py`. Guess which of the last three lines are equal:

```python
import math
import random
import statistics

walks = [3, 5, 2, 8, 4]
print(statistics.mean(walks), statistics.median(walks))
print(math.sqrt(16), math.floor(2.7), math.ceil(2.1))

random.seed(7)
print(random.randint(1, 6), random.choice(walks))
print(random.randint(1, 6), random.choice(walks))
random.seed(7)
print(random.randint(1, 6), random.choice(walks))
```

```output
4.4 4
4.0 2 3
3 5
4 3
3 5
```

The mean is the sum divided by the count. The median is the middle value when the numbers are sorted. `floor` rounds down and `ceil` rounds up. `randint(1, 6)` is a throw of a die and `choice` picks one value of a list. The third and the fifth line are equal, because each follows `seed(7)`: the "chance" starts again from the same place.

Last, looking something up:

```bash
python3 -m pydoc textwrap.shorten
```

```output
Help on function shorten in textwrap:

textwrap.shorten = shorten(text, width, **kwargs)
    Collapse and truncate the given text to fit in the given width.
```

More lines follow, with two examples of use. Press `q` to leave.

## deeper
`Counter` and `defaultdict` are dictionaries. They are the same hash table, with the same keys, `in` and `.items()`. One rule is changed, the rule for a key that is not there:

```picture
 reading a key "x" that is not there

 dict           d["x"]           KeyError
 dict           d.get("x", 0)    0, and d is unchanged
 Counter        c["x"]           0, and c is unchanged
 defaultdict    g["x"]           a new start value, and g now has "x"
```

So ask `"x" in g` when you only want to know, and print `dict(g)` to see a defaultdict plainly.

The `random` module does not use chance. It calculates: each number is worked out from the one before by a fixed rule that makes the row look patternless. The seed is where the row starts. With no seed given, Python takes a start from the system that differs on every run. A fixed seed is useful, because a program that uses chance can then be run again with the same results while you look for a fault. One warning: these numbers can be predicted by someone who has seen enough of them. They suit games and samples, not passwords. The `secrets` module is for those.

The tools in `itertools` hand out their values one at a time, as `range` and a generator expression do. Printing `itertools.combinations(people, 2)` shows an object, not the pairs; wrap it in `list()` or loop over it. `combinations` gives each group once whatever the order, so three people make three pairs. `permutations` counts each order, and gives six.

`shutil.which("python3")` answers `/usr/bin/python3`. It walks the folders of `PATH` as the shell does in the lesson on how a command runs. `shutil.copy(a, b)` and `shutil.move(a, b)` are `cp` and `mv` from inside a program, and `shutil.disk_usage("/")` gives the total, used and free bytes of a disk.

Because most of the library is plain Python, you can read it. `statistics.__file__` is `/usr/lib/python3.14/statistics.py`, and its `mean` is a function with a `def` line like yours. The help that `pydoc` shows is the string its writer put under that `def` line. `math` is one of the exceptions: it is compiled code, for speed, and has no `.py` file to read.

## exercise
Work in `~/code/python`.

1. Predict first: what does `python3 -c 'from collections import Counter; print(Counter("coffee").most_common(2))'` print? A string is walked letter by letter.
2. Write `rolls.py`. Set the seed to 1. Make a list of 600 throws of a die with a comprehension. Count them with a `Counter`, and print each face from 1 to 6 with its count, in order. Last, print the mean of the throws. Before you run it: about what count do you expect for each face, and about what mean?
3. Predict, then change one thing: remove the seed line and run the program twice. What changes, and what stays about the same?
4. Find out without the network. Run `python3 -m pydoc statistics` and find the function that gives the most common value of a list. Try it on `[1, 1, 2]`.
5. Predict both numbers, then check: `len(list(itertools.combinations("abcd", 2)))` and the same with `permutations`.
6. Predict what this prints: `g = defaultdict(list)`, then `g["a"]`, then `print(len(g))`.

```hint
A throw is random.randint(1, 6), and the comprehension repeats it
for n in range(600). sorted(counts) gives the faces in order. With
six faces that are equally likely, each gets about a sixth of the
throws. In step 5, write the pairs of a, b, c and d down by hand.
```

```answer
1. [('f', 2), ('e', 2)]. The letters f and e come twice each, c and
   o once. Equal counts keep the order in which they were first
   seen.

2. rolls.py:

   import random
   import statistics
   from collections import Counter

   random.seed(1)
   rolls = [random.randint(1, 6) for n in range(600)]
   counts = Counter(rolls)
   for face in sorted(counts):
       print(face, counts[face])
   print(statistics.mean(rolls))

   1 104
   2 102
   3 103
   4 94
   5 113
   6 84
   3.4366666666666665

   About 100 for each face, and a mean near 3.5, the middle of 1
   to 6. The counts are not exactly 100: that is what chance looks
   like.

3. The six counts and the mean are different on every run, because
   each run starts from another seed. They stay near 100 and near
   3.5.

4. The table at the top of the help lists mode, "most common value".
   python3 -c 'import statistics; print(statistics.mode([1, 1, 2]))'
   prints 1.

5. 6 and 12. Four letters make six pairs: ab, ac, ad, bc, bd, cd.
   permutations counts ab and ba as two, so twelve.

6. 1. Reading g["a"] made the key "a" with an empty list, though
   nothing was put in.
```

## quiz
```quiz
q: What is Python's standard library, and why look there before writing a helper function yourself?
a: It is the set of modules installed with Python itself, about two hundred of them. What it offers is already written and well tested, and other people recognise it when they read your program, so using it means less code and fewer faults.
```

```quiz
q: In Python, `g = defaultdict(list)`. A program runs `if g["tea"]:` only to check whether anything is stored under "tea". What side effect does that have, and what should it ask instead?
a: Reading a missing key of a defaultdict makes the key, here with an empty list, so the dictionary grows by one key at each such check. Ask `"tea" in g`, which only looks.
```

```quiz
q: A Python program calls `random.seed(5)` and prints three random numbers. What happens when it is run a second time, and why?
a: It prints the same three numbers. The `random` module calculates its numbers by a fixed rule from a starting number, the seed, so the same seed gives the same row. Without a seed line, each run starts differently.
```

```quiz
q: How do a Python `Counter` and a plain dictionary differ when a key that is not there is read with square brackets?
a: The plain dictionary stops with a KeyError. The Counter gives 0 and stays unchanged, because something never counted has been seen zero times.
```

```quiz
q: You are offline and want to know what Python's `textwrap` module can do and how to call one of its functions. Name two ways to find out.
a: `python3 -m pydoc textwrap` at the shell shows the module's help, and `python3 -m pydoc textwrap.fill` shows one function. Inside Python, `dir(textwrap)` lists its names and `help(textwrap.fill)` shows the same text.
```

```quiz
q: From a group of four people, `itertools.combinations(group, 2)` gives 6 results and `itertools.permutations(group, 2)` gives 12. Why the difference?
a: A combination is a choice where the order does not count, so Ada with Sam is the same pair as Sam with Ada. A permutation counts each order, so every pair is there twice.
```

## mistakes
- Writing a counting or grouping loop by hand every time. It works, and it is more lines to get wrong. Use `Counter` and `defaultdict`.
- Reading a defaultdict to see whether a key is there. The read makes the key. Use `in`.
- Printing an `itertools` result and seeing `<itertools.combinations object ...>`. The values are made one at a time. Wrap the call in `list()`.
- Using `random` for a password or a secret code. Its numbers follow a rule and can be predicted. Use the `secrets` module.
- Expecting the same random numbers on every run without setting a seed. Each run starts differently. Call `random.seed` with a number when a run must be repeatable.

## recap
- The standard library is installed with Python: look there before you write a helper.
- `Counter` counts and `defaultdict` groups; both are dictionaries with a different rule for a missing key.
- `random` calculates its numbers from a seed, so a fixed seed repeats a run.
- `math` and `statistics` do the sums; `itertools` walks through pairs and orderings; `textwrap` and `shutil` handle text and files.
- `dir`, `help` and `python3 -m pydoc` show what a module offers, with no network.

## next
Next: dates and times with the `datetime` module, where doing the sums by hand goes wrong fastest.
