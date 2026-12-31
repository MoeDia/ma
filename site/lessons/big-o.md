---
id: big-o
title: How work grows with the input
part: programming
order: 380
minutes: 25
needs: [data-structures]
---
## idea
A program that answers at once for ten books can take minutes for a hundred thousand. You have met the reason twice already. The lesson on queues timed `pop(0)` and found that it slows down as the list grows. The lesson on hash tables showed that `in` walks a list but looks at one place of a set. What you lack is a way to say such things exactly, and to predict them before the program is slow.

Seconds are no use for that. They change with the PC, with the version of Python, and with what else is running. Something else stays the same everywhere: how many basic steps the program takes, such as comparisons, additions and looks at one place. So count steps. And since every input is different, ask one question about the count: when the input grows, how does it grow? The size of the input is called `n`.

```term big-O
a short way to say how the number of steps grows with the size n of the input. O(n) means the steps grow in proportion to n. It tells the shape of the growth, not the time.
```

Five shapes cover almost everything you will write:

```keys
O(1)        constant: the same work whatever the size
O(log n)    logarithmic: one more step each time the input doubles
O(n)        linear: twice the input, twice the work
O(n log n)  a little more than linear: what good sorting costs
O(n * n)    quadratic: twice the input, four times the work
```

```term quadratic
growing with the square of the input, n * n. Ten times the input costs a hundred times the steps. It comes from doing a walk over the input once for each item of the input.
```

Big-O drops the small print on purpose. A walk that does three things for each item takes 3 * n steps, and it is still called O(n): at twice the input it is twice the work, and that is the part that decides how a program ages. Only the fastest-growing part is kept.

Two rules read the shape from code. A loop over the input is O(n). A loop inside a loop multiplies: n turns of n steps each is O(n * n). The hard part is seeing the loops that are not written as loops.

## example
In `~/code/python`, write `growth.py`. It counts the steps of a search that walks a list from the front:

```python
def steps(items, want):
    n = 0
    for x in items:
        n += 1
        if x == want:
            break
    return n


for size in (10, 100, 1000):
    items = list(range(size))
    print(size, steps(items, 0), steps(items, size - 1), steps(items, -1))
```

The three searches look for the first value, the last value, and a value that is not there. Guess the row for 1000 before you run it.

```bash
python3 growth.py
```

```output
10 1 10 10
100 1 100 100
1000 1 1000 1000
```

The first value is found in one step at any size. The last one costs a step for each item, and so does a value that is missing, because only a full walk can prove it is not there. Big-O states the worst case unless it says otherwise, so this search is O(n).

Now a loop inside a loop. To find out whether a list holds any value twice, compare each value with every later one. Write `pairs.py`, which only counts those comparisons:

```python
def pairs(items):
    steps = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            steps += 1
    return steps


for size in (10, 100, 1000):
    print(size, pairs(list(range(size))))
```

```output
10 45
100 4950
1000 499500
```

Ten times the input, about a hundred times the steps. The exact count is n * (n - 1) / 2, about half of n * n. Big-O drops the half and calls it O(n * n), because the half does not change what a bigger input does.

Last, the loop you cannot see, measured in real time. `time.perf_counter()` gives the reading of a fine clock in seconds, and the difference of two readings is how long the lines between took. Write `shared.py`:

```python
import time


def shared(a, b):
    count = 0
    for x in a:
        if x in b:
            count += 1
    return count


for n in (1000, 2000, 4000, 8000):
    a = list(range(n))
    b = list(range(n, 2 * n))

    start = time.perf_counter()
    shared(a, b)
    as_list = time.perf_counter() - start

    start = time.perf_counter()
    shared(a, set(b))
    as_set = time.perf_counter() - start

    print(f"{n:>5} {as_list * 1000:8.2f} {as_set * 1000:8.2f}")
```

`shared` counts how many values of `a` are also in `b`. It is called twice with the same values, once with `b` as a list and once as a set. The times are printed in thousandths of a second; `8.2f` writes a number 8 characters wide with two digits after the point. On this PC:

```output
 1000     5.77     0.02
 2000    22.35     0.06
 4000    89.60     0.07
 8000   347.51     0.23
```

Your numbers will differ. The shape will not. In the middle column each doubling costs about four times as much: quadratic, though `shared` has one `for`. The second loop is inside `x in b`, which walks the list. With a set, `in` is one look, and the whole function is linear. The right column is too small to measure well, so it jumps about, but from the first row to the last it grows about as the input does. At 8000 values the same function is more than a thousand times faster, and the gap doubles with every doubling.

## deeper
Here are the shapes as step counts. The first column, n itself, is the linear one, and O(1) would be a column of ones:

```picture
         n    log n    n log n            n * n
        10        3         33              100
       100        7        664           10 000
      1000       10      9 966        1 000 000
 1 000 000       20 19 931 569    1 000 000 000 000
```

Read the last row as time. A plain Python loop on this PC does about 30 million simple steps a second. A linear pass over a million items takes a thirtieth of a second, and n log n takes under a second. The quadratic count would take about nine hours. No faster PC rescues that. A PC ten times as fast turns nine hours into one, and a better method turns it into a second.

The loops hidden in Python's own tools are the ones to know. These walk the whole list, so each is O(n): `x in a_list`, `a_list.index(x)`, `a_list.count(x)`, `max`, `min` and `sum`. So are `pop(0)`, from the lesson on queues, and `insert(0, x)`, which both move every value. `sorted` is O(n log n). These are O(1): reading `a_list[i]`, `append`, `pop()` from the end, `len`, and a look in a dictionary or a set. Put an O(n) tool inside a loop over the same data and you have written a quadratic program in two lines.

Loops that follow each other add, and the larger wins. Building a set from a list is one walk, and using it in a loop is another: n + n steps, still O(n).

Big-O is honest about growth and silent about three things. It hides the size of a step, so for small inputs a method with a worse shape can be the faster one. It usually states the worst case, and the usual case may be kinder: the search from the front needs half a walk on average, which is still O(n). And it counts steps, not memory. The lesson on hash tables showed the price of the set: several times the memory of the list.

So use it to choose, then measure. If the input is ten items and always will be, any shape will do.

## exercise
Work in `~/code/python`.

1. Predict the row `growth.py` would print for a size of 2000. Then change the line with the sizes to try it.
2. Predict what `pairs.py` prints for sizes 30 and 60, using n * (n - 1) / 2. How many times more steps does twice the input cost? Change the sizes and run it.
3. Name the shape of each, for a list `nums` and a set `known` of n values each: `nums[0]`, then `sum(nums)`, then a loop over `nums` that asks `x in known` each turn, then a loop over `nums` that calls `nums.count(x)` each turn.
4. Write `halve.py`: for each `n` in `(1000, 1000000)`, set `left = n` and `turns = 0`, and while `left` is more than 1, replace `left` by `left // 2` and add 1 to `turns`. Print `n` and `turns`. Predict the two counts first. Then predict the count for 2000000.
5. Predict, then change one thing in `shared.py`: make the second list `b = list(range(n))`, so that every value of `a` is in it. Does the middle column get smaller? Does its shape change? Put the line back.

```hint
In step 3, ask of each tool whether it must walk the list. In
step 4, count how often 1000 can be halved before 1 is reached:
500, 250, 125, 62, ... In step 5, a value that is found stops the
walk early, on average half way.
```

```answer
1. 2000 1 2000 2000. One step for the first value, a full walk
   for the last and for the missing one.

2. 435 and 1770. Twice the input costs about four times the steps
   (1770 / 435 is 4.07).

3. nums[0] is O(1): one look, by place.
   sum(nums) is O(n): one walk.
   The loop with x in known is O(n): n turns of one look each.
   The loop with nums.count(x) is O(n * n): count walks the whole
   list, once for each of the n turns.

4. halve.py:

   for n in (1000, 1000000):
       turns = 0
       left = n
       while left > 1:
           left = left // 2
           turns += 1
       print(n, turns)

   1000 9
   1000000 19

   A thousand times the input, and ten more turns. For 2000000 it
   is 20: doubling the input adds one turn. That is the shape
   O(log n), and the next lesson builds a search on it.

5. On this PC:

    1000     3.10     0.03
    2000    10.27     0.08
    4000    40.33     0.11
    8000   163.80     0.34

   About half the time, because each walk now stops where it finds
   the value, on average half way through. The shape is the same:
   four times the work for twice the input. Half of n * n is still
   O(n * n).
```

## quiz
```quiz
q: A Python function has one `for` loop over a list `a`, and inside it the test `if x in b`, where `b` is another list of the same size. Why is the function quadratic, and what one change makes it linear?
a: `x in b` on a list is a hidden loop: it walks `b` until it finds the value. So each of the n turns costs up to n steps. Make `b` a set, where `in` is one look whatever the size.
```

```quiz
q: A program takes 2 seconds on 10 000 items. About how long does it take on 100 000 items if it is O(n), and if it is O(n * n)?
a: About 20 seconds if linear: ten times the input, ten times the work. About 200 seconds if quadratic: ten times the input, a hundred times the work.
```

```quiz
q: Comparing every item of a list with every later item takes n * (n - 1) / 2 steps. Why is that called O(n * n) and not "half of n * n"?
a: Big-O keeps only the shape of the growth. With or without the half, twice the input costs four times the steps, and that is what decides how the program behaves as the input grows. Fixed factors and smaller terms are dropped.
```

```quiz
q: What does big-O say about a program, and what does it not say?
a: It says how the number of steps grows as the input grows. It does not give seconds, it hides how large one step is, and it says nothing about small inputs or about memory.
```

```quiz
q: A loop halves a number until it reaches 1. It takes about 10 turns for 1000. About how many for 1 000 000, and what is this shape called?
a: About 20. Each doubling of the input adds one turn, and a million is a thousand doubled ten more times. The shape is O(log n).
```

```quiz
q: A search walks a Python list from the front. How many steps does it take in the best case and in the worst, and which one does O(n) describe?
a: One step when the value is first; n steps when it is last or missing, since only a full walk proves a value is not there. O(n) describes the worst case.
```

## mistakes
- Reading O(n) as a time. It is the shape of the growth; two O(n) programs can differ a hundred times in seconds.
- Counting only the loops you wrote. `in` on a list, `count`, `index`, `max` and `pop(0)` are walks too. Inside a loop they make the work quadratic.
- Testing with ten items and trusting the result. A quadratic program is fast on small inputs. Try it at ten times the size and see how the time grows.
- Making code harder to read to save steps where the input is small. Shape matters for big inputs. For a list of ten, write the clearest thing.
- Expecting a faster PC to cure a quadratic program. It divides the time by a fixed number, and the next growth of the input takes it back.

## recap
- Count steps, not seconds, and ask how the count grows with the size n of the input.
- One walk is O(n); a walk for each item is O(n * n); halving is O(log n); one look is O(1).
- Big-O keeps the fastest-growing part and drops fixed factors: it tells the shape, not the time.
- Python's `in` on a list, `count`, `index`, `max`, `sum` and `pop(0)` are hidden walks; a set or a dictionary answers `in` in one look.
- Choose the method by its shape, then measure with `time.perf_counter()`.

## next
Next: binary search, which finds a value in a sorted list by halving, the O(log n) shape of the last exercise put to work.
