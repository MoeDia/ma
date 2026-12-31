---
id: sorting-algorithms
title: How sorting works
part: programming
order: 384
minutes: 30
needs: [binary-search]
---
## idea
You have called `sorted` in a dozen programs, and the last two lessons leaned on it: binary search needs a sorted list, and the table of shapes said that good sorting costs O(n log n). Why that much, and not O(n)? Why not O(n * n)? The answer is in how the work is done. This lesson writes two methods by hand and counts their steps. The step counted is the comparison of two values, the one thing every sort must do.

The first method is the one people use on a hand of cards.

```term insertion sort
a way to sort a list in place: take each value in turn and move it left, past every larger value, until it meets one that is not larger. Everything left of the value being moved is already in order.
```

A value at the far right of a list of n may have to pass n - 1 others, so in the worst case the comparisons add up to 1 + 2 + ... + (n - 1). That is the n * (n - 1) / 2 you counted in `pairs.py`: quadratic.

The second method is built on two facts. A list of one value is sorted. And two sorted lists can be joined into one sorted list in a single walk: look at the front of both, take the smaller, and repeat.

```term merge
to make one sorted list from two sorted lists by repeatedly taking the smaller of their two front values. It costs one comparison for each value taken, at most.
```

```term merge sort
a way to sort a list: cut it in half, sort each half by the same method, and merge the two results. It is a recursion whose base case is a list of one value or none.
```

Cutting needs one piece of Python you have not used yet.

```term slice
a new list made from part of a list. `items[:3]` holds the values at places 0, 1 and 2, and `items[3:]` holds the rest. The first number is where to start, the second is where to stop before, and a missing number means the end on that side.
```

The halving is the same halving as in binary search, and it is where the `log n` comes from.

## example
In `~/code/python`, write `sorts.py`. The first version holds insertion sort, with a `print` that shows the list after each value has been put in its place. The function changes the list it is given and returns the number of comparisons:

```python
def insertion_sort(items):
    steps = 0
    for i in range(1, len(items)):
        j = i
        while j > 0:
            steps += 1
            if items[j - 1] <= items[j]:
                break
            items[j - 1], items[j] = items[j], items[j - 1]
            j -= 1
        print(i, items)
    return steps


nums = [5, 2, 8, 1, 9]
print(insertion_sort(nums))
print(nums)
```

Guess the four lists, and the count, before you run it.

```bash
python3 sorts.py
```

```output
1 [2, 5, 8, 1, 9]
2 [2, 5, 8, 1, 9]
3 [1, 2, 5, 8, 9]
4 [1, 2, 5, 8, 9]
6
[1, 2, 5, 8, 9]
```

`i` is the place of the value being put in, and `j` follows it as it moves. The swap line is the unpacking from the lesson on tuples. In turn 1 the 2 swapped with the 5: one comparison. In turn 2 the 8 was compared with the 5 and stayed. In turn 3 the 1 walked past the 8, the 5 and the 2, three comparisons. In turn 4 the 9 stayed. Six in all. The list `nums` itself was changed: the function was handed the list, not a copy.

Now merge sort. Take the `print(i, items)` line out, and add this function under the first one. It returns two things: a new sorted list, and the count.

```python
def merge_sort(items):
    if len(items) <= 1:
        return items, 0
    mid = len(items) // 2
    left, steps_left = merge_sort(items[:mid])
    right, steps_right = merge_sort(items[mid:])
    steps = steps_left + steps_right
    out = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        steps += 1
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:], steps
```

Replace the three lines at the bottom with `print(merge_sort([5, 2, 8, 1, 9, 4, 7, 3]))` and run it:

```output
([1, 2, 3, 4, 5, 7, 8, 9], 17)
```

Read the function as the lesson on recursion taught: trust the two calls. After them, `left` and `right` are sorted. The `while` loop is the merge: `i` and `j` point at the fronts of the two halves, and the smaller front value is taken. When one half runs out, the loop ends, and what is left of the other half is already in order, so the last line adds it whole. One of the two slices there is always empty.

Now the race. Put `import random` and `import time` at the top of the file, and replace the bottom line with:

```python
random.seed(1)
for n in (1000, 2000, 4000):
    nums = [random.randint(1, 1000000) for k in range(n)]

    a = nums.copy()
    start = time.perf_counter()
    steps_a = insertion_sort(a)
    ms_a = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    b, steps_b = merge_sort(nums)
    ms_b = (time.perf_counter() - start) * 1000

    ok = a == b and b == sorted(nums)
    print(f"{n:>5} {steps_a:>8} {ms_a:6.1f} {steps_b:>6} {ms_b:4.1f}", ok)
```

Each row is a size, then the comparisons and the thousandths of a second of insertion sort, then the same two for merge sort, then whether both agree with `sorted`. On this PC:

```output
 1000   252388   13.0   8724  0.7 True
 2000   997309   55.2  19416  1.6 True
 4000  3971917  233.9  42706  3.3 True
```

Your times will differ. With the same seed the counts should not. Each doubling costs insertion sort four times the steps and merge sort a little more than twice. At 4000 values the gap is a factor of 93 in steps, and it grows with every doubling.

## deeper
Merge sort on eight values, first cutting, then merging:

```picture
 [5, 2, 8, 1, 9, 4, 7, 3]                     cutting: 3 levels
 [5, 2, 8, 1]          [9, 4, 7, 3]
 [5, 2]    [8, 1]      [9, 4]    [7, 3]
 [5] [2]   [8] [1]     [9] [4]   [7] [3]      base case: 1 value

 [2, 5]    [1, 8]      [4, 9]    [3, 7]       merging: 4 steps
 [1, 2, 5, 8]          [3, 4, 7, 9]           merging: 6 steps
 [1, 2, 3, 4, 5, 7, 8, 9]                     merging: 7 steps
```

That is where n log n comes from. On every level of merging, all n values are taken once, so a level costs at most n comparisons. The number of levels is the number of times n can be halved: log n, as in binary search. Eight values have 3 levels and cost 4 + 6 + 7 = 17. A million values have 20 levels, so about 20 million comparisons, where insertion sort would need some 250 thousand million.

Insertion sort on random values does half its worst case: each value walks past about half of those before it, n * n / 4 in all. The table shows it: 1000 * 1000 / 4 is 250 000.

The surprise is the best case. Give insertion sort a list that is already sorted, and every value needs one comparison to see that it can stay: n - 1 steps, O(n). Merge sort takes its full course whatever the input. So on data that is nearly in order, the quadratic method wins.

Python's own sort is built on that. It is a merge sort that first looks for stretches that are already in order, rising or falling. Stretches that are too short are made longer with insertion sort, which is the faster method on a few dozen values. Then the stretches are merged. It needs n - 1 comparisons on a sorted list and about n log n at worst, and it runs inside the interpreter's own machine code, far faster than a loop written in Python. It is also stable, as the lesson on sorting with keys said: equal values keep their order. Both methods here are stable too, because of the `<=`: of two equal values, the left one stays in front.

Merge sort pays in memory. It builds new lists at every level, while insertion sort moves values inside the one list. And no method that works by comparing two values at a time can beat n log n in the worst case. In real programs, call `sorted`. The value of writing these by hand is knowing what that call costs.

## exercise
Work in `~/code/python`, with `sorts.py` as it stands at the end of the example.

1. On paper: insertion sort runs on `[4, 1, 3, 2]`. Write the list after each of the three turns, and the number of comparisons.
2. On paper: merge `[1, 4, 9]` with `[2, 3, 10]`. Which pairs are compared, in order? What does the last line of `merge_sort` add after the loop?
3. Predict the row for 8000 values: about how many comparisons for each method? Add 8000 to the sizes and run it. It takes about a second.
4. Predict, then change one thing: add the line `nums.sort()` under the line that makes `nums`, so both methods are given sorted input. What are the two step counts for 1000 values now? Then make it `nums.sort(reverse=True)` and predict again. Take the line out.
5. Predict, then change one thing: in `merge_sort`, write `if len(items) == 0:` as the base case. What happens, and why? Put it back.

```hint
For step 3, use the shapes: four times the steps for one method,
a little more than twice for the other. For step 4, ask how far
each value has to walk left. For step 5, follow a list of one
value: what are its two halves?
```

```answer
1. After turn 1: [1, 4, 3, 2], one comparison.
   After turn 2: [1, 3, 4, 2], two: 3 passes 4, then meets 1.
   After turn 3: [1, 2, 3, 4], three: 2 passes 4 and 3, meets 1.
   Six comparisons in all.

2. 1 with 2 (take 1), 4 with 2 (take 2), 4 with 3 (take 3), 4 with
   10 (take 4), 9 with 10 (take 9). Five comparisons, and the left
   list is used up. The last line adds what is left of the right
   list, [10], and an empty slice of the left one.

3.  8000 16042437  983.3  93673  7.1 True

   About 16 million and about 94 thousand: four times the row for
   4000 on one side, a little more than twice on the other.

4. Sorted input:

    1000      999    0.0   4932  0.5 True
    2000     1999    0.1  10864  1.1 True
    4000     3999    0.1  23728  2.2 True

   Insertion sort needs n - 1 comparisons: each value is compared
   once with its left neighbour and stays. Merge sort still cuts
   and merges everything. On sorted data the quadratic method is
   the faster one.

   Sorted from large to small:

    1000   499500   24.1   5044  0.5 True
    2000  1999000  107.1  11088  1.1 True
    4000  7997999  458.0  24179  2.4 True

   The worst case for insertion sort: every value walks all the
   way to the front, n * (n - 1) / 2 comparisons. (The last count
   is one short of that: three of the 4000 random values happen to
   be the same number, and the third of them stops one step early.)

5. The program stops with a long traceback that ends in
   RecursionError: maximum recursion depth exceeded

   A list of one value is no longer a base case. It is cut into an
   empty list and a list of one value, and that list of one is cut
   again, for ever. The problem handed on is not smaller, so the
   base case is never reached.
```

## quiz
```quiz
q: Merge sort on n values costs about n log n comparisons. Where does the n come from, and where the log n?
a: The list is halved until the pieces hold one value, which takes log n levels. On each level of merging, all n values are taken once, at one comparison each at most. So the cost is n for each of log n levels.
```

```quiz
q: An insertion sort is given a list that is already sorted. How many comparisons does it need for n values, and why?
a: n - 1. Each value is compared once with its left neighbour, found to be no smaller, and left where it is. This best case is O(n), though the worst case is quadratic.
```

```quiz
q: Sorting 1000 random values by insertion sort takes about 250 000 comparisons. About how many for 4000 values, and why?
a: About 4 million. Insertion sort is quadratic: four times the input costs sixteen times the work.
```

```quiz
q: In Python, what do the slices `items[:2]` and `items[2:]` give for `items = [5, 2, 8, 1, 9]`, and is `items` changed?
a: `[5, 2]` and `[8, 1, 9]`. A slice starts at the first number and stops before the second, and a missing number means the end on that side. Each slice is a new list; `items` is as it was.
```

```quiz
q: A merge of two sorted lists ends its loop as soon as one list is used up. Why can the rest of the other list be added without any more comparisons?
a: The rest is already in order, and every value in it is at least as large as everything taken so far, because the smaller front value was taken each time.
```

```quiz
q: A recursive merge sort uses the base case `if len(items) == 0` where it should use `if len(items) <= 1`. What happens when it runs, and why?
a: It stops with a RecursionError. A list of one value is cut into an empty list and a list of one value, so the same problem is handed on for ever and the call stack fills up.
```

## mistakes
- Writing your own sort in a real program. Python's `sorted` is correct, stable and far faster. Write one by hand to understand the cost, then use the built-in.
- Leaving the base case of a recursive sort too narrow. A list of one value must be returned as it is, or the cutting never ends.
- Forgetting the rest after a merge loop. The loop stops when one half is used up, and the values still waiting in the other half are lost. Add both leftovers.
- Expecting a function that sorts in place to leave the caller's list alone. `insertion_sort(nums)` changes `nums` itself. Hand over `nums.copy()` when the old order is still needed.
- Judging a method by one kind of input. Insertion sort is O(n) on sorted data and quadratic on reversed data. Try random, sorted and reversed input.

## recap
- Insertion sort moves each value left past the larger ones: about n * n / 4 comparisons on random data, n - 1 on sorted data.
- Merge sort halves the list, sorts the halves by recursion and merges them: n comparisons on each of log n levels.
- Halving gives the log n, as in binary search; touching every value on every level gives the n.
- Python's sort is a merge sort that uses stretches already in order, and it is the one to use.
- `items[:mid]` and `items[mid:]` are slices: new lists from part of a list.

## next
Next: trees and graphs, data where things point at other things, walked with the recursion of merge sort and with a queue.
