---
id: binary-search
title: Halving: binary search
part: programming
order: 382
minutes: 25
needs: [big-o]
---
## idea
Someone thinks of a number from 1 to 1000, and answers each guess with "higher" or "lower". Guessing 1, 2, 3 in turn can take a thousand guesses. Guessing 500 first cannot fail to help: whatever the answer, half the numbers are gone. Then 250 or 750, and so on. Ten guesses are always enough, because 1000 can be halved only ten times before one number is left.

The trick needs one thing: order. "Lower" removes every number above the guess only because the numbers are in order. A search in a list has the same choice. The last lesson's search walked from the front, O(n), because it knew nothing about where a value might be. In a sorted list, one look at the middle says which half the value must be in.

```term binary search
a search in a sorted list that looks at the middle value and then goes on in the half that can still hold the wanted value. Each step halves what is left, so n values need about log n steps.
```

The code keeps two numbers, `low` and `high`: the first and the last place where the value could still be. Call the places between them the window. One promise holds from start to end: if the value is in the list at all, it is inside the window. Each step looks at the middle place, `mid = (low + high) // 2`, and has three outcomes. The value is there: done. The middle value is too small: the wanted one can only be to the right, so `low = mid + 1`. Too large: `high = mid - 1`. Both moves keep the promise and make the window smaller. When `low` passes `high`, the window is empty, and the promise says the value is not in the list.

A set also finds a value fast, in one look. A sorted list answers questions a set cannot: which value is nearest, how many lie between two limits, where a new value belongs. Python ships binary search in a module.

```term bisect
a standard library module for sorted lists. `bisect.bisect_left(items, x)` gives the place where x is, or where it would have to go to keep the order. It finds that place by halving.
```

## example
In `~/code/python`, write `find.py`. The `print` inside the loop shows the window at every step:

```python
def find(items, want):
    low = 0
    high = len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        print(f"  low {low:>2}  high {high:>2}  mid {mid:>2}: {items[mid]}")
        if items[mid] == want:
            return mid
        if items[mid] < want:
            low = mid + 1
        else:
            high = mid - 1
    return None


nums = [3, 8, 12, 17, 21, 26, 30, 35, 41, 47, 52, 58, 63, 70, 76]
print(find(nums, 12))
print(find(nums, 40))
```

There are fifteen values. Before you run it, work out on paper which places the search for 12 looks at.

```bash
python3 find.py
```

```output
  low  0  high 14  mid  7: 35
  low  0  high  6  mid  3: 17
  low  0  high  2  mid  1: 8
  low  2  high  2  mid  2: 12
2
  low  0  high 14  mid  7: 35
  low  8  high 14  mid 11: 58
  low  8  high 10  mid  9: 47
  low  8  high  8  mid  8: 41
None
```

The search for 12 looked at 35, 17, 8 and then 12, and returned its place, 2. The window went from fifteen places to seven, to three, to one. The search for 40 also took four looks. Its last window was the single place 8, which holds 41. That is too large, so `high` became 7, below `low`, and the loop ended. Four looks proved that 40 is nowhere among fifteen values. A walk needs fifteen.

Now count at a larger size. Write `halfsteps.py`, which looks for a value larger than all the others, the worst case for both methods:

```python
def walk_steps(items, want):
    steps = 0
    for x in items:
        steps += 1
        if x == want:
            break
    return steps


def half_steps(items, want):
    low = 0
    high = len(items) - 1
    steps = 0
    while low <= high:
        mid = (low + high) // 2
        steps += 1
        if items[mid] == want:
            break
        if items[mid] < want:
            low = mid + 1
        else:
            high = mid - 1
    return steps


for size in (1000, 1000000):
    items = list(range(size))
    print(size, walk_steps(items, size), half_steps(items, size))
```

```output
1000 1000 10
1000000 1000000 20
```

A thousand times the input cost the walk a thousand times the steps, and cost the halving ten more.

Last, the module. `bisect_left` returns a place even for a value that is missing:

```python
import bisect

nums = [3, 8, 12, 17, 21, 26, 30, 35, 41, 47, 52, 58, 63, 70, 76]
print(bisect.bisect_left(nums, 41))
print(bisect.bisect_left(nums, 40))
print(bisect.bisect_left(nums, 99))
print(bisect.bisect_left(nums, 51) - bisect.bisect_left(nums, 20))
```

```output
8
8
15
6
```

41 is at place 8. 40 is not in the list, and place 8 is where it would go. 99 would go at the end, place 15, which is one past the last value. The last line counts the values from 20 to 50 without looking at them: ten values are below 51, four are below 20, and the difference is 6.

## deeper
The search for 12, drawn. L, M and H are `low`, `mid` and `high`:

```picture
 place   0  1  2  3  4  5  6  7  8  9 10 11 12 13 14
 value   3  8 12 17 21 26 30 35 41 47 52 58 63 70 76

 step 1  L                    M                    H    35 > 12
 step 2  L        M        H                            17 > 12
 step 3  L  M  H                                         8 < 12
 step 4        *                                        12 found
```

In step 4 all three stand on place 2. That window of one place is where most mistakes with this code are made, and the promise explains each of them.

Write `while low < high` and the loop stops while one place is still in the window. That place is never looked at, so a value that is in the list is reported missing. Write `high = mid` in place of `high = mid - 1` and the window stops shrinking: with `low` and `high` both at 8, `mid` is 8, and `high` stays 8 for ever. The middle place has been looked at, so it must leave the window. Each line of the loop is there for one of two reasons: to keep the value inside the window, or to make the window smaller.

The third mistake is not in the code. On a list that is not sorted, the search throws away halves that may hold the value. It gives a wrong answer and no error, because nothing in it checks the order.

Why log n? Count how often a size can be halved. 2 doubled 10 times is 1024, 20 times is about a million, and 30 times is about a thousand million. So thirty looks search a thousand million sorted values.

Sorting is not free: the next lesson shows it costs O(n log n). For one search in an unsorted list, a walk is cheaper than sorting first. Sort when many searches will follow. And keeping a list sorted has its own cost: `bisect.insort(items, x)` finds the place by halving, but putting the value in moves every later value, an O(n) step like the `pop(0)` of the lesson on queues.

Halving is wider than lists. It works wherever one test can tell you which half holds the answer: the guessing game, a word in a printed dictionary, and a later lesson's hunt for the change that broke a program.

## exercise
Work in `~/code/python`, with `find.py` from the example.

1. Predict the lines of the trace for `find(nums, 63)`, then for `find(nums, 5)`. Add the two calls and run it.
2. Without running anything: how many looks, at most, does a sorted list of 100 values need? And a list of a thousand million?
3. Predict, then change one thing: write `while low < high:` in the loop. Which of the searches for 12, 40 and 63 now gives a wrong answer, and at which window does each stop? Put `<=` back.
4. With `bisect`, and the same `nums`: predict `bisect.bisect_left(nums, 0)`, and then the number of values from 30 to 60. Check both with `python3`.
5. Write `guess.py`, the game from the start of this lesson, with the program as the guesser. It keeps `low = 1` and `high = 100`. While `low` is less than `high`, it asks `Is it more than MID? (y/n)` with `input`. On `y`, `low` becomes `mid + 1`; otherwise `high` becomes `mid`. After the loop it prints the number and how many questions it asked. Think of 73 and play. Then explain why `high = mid` and `low < high` are right here, when they were mistakes in `find.py`.

```hint
For step 2, count the doublings: 2, 4, 8, ... until you pass the
size. For step 3, follow the trace until low and high are equal,
and ask whether that place was looked at. For step 5, ask what
the answer "no" says about mid itself: is mid ruled out?
```

```answer
1. find(nums, 63):

     low  0  high 14  mid  7: 35
     low  8  high 14  mid 11: 58
     low 12  high 14  mid 13: 70
     low 12  high 12  mid 12: 63
   12

   find(nums, 5):

     low  0  high 14  mid  7: 35
     low  0  high  6  mid  3: 17
     low  0  high  2  mid  1: 8
     low  0  high  0  mid  0: 3
   None

2. Seven for 100, because 2 doubled 7 times is 128, the first
   power of 2 above 100. Thirty for a thousand million.

3. 12 and 63 are now reported as None, though both are in the
   list. Each search stops when low and high are equal, at place 2
   and at place 12, without looking at that last place. 40 still
   gives None, which is right, but only by luck.

4. bisect.bisect_left(nums, 0) is 0: it would go in front of
   everything. From 30 to 60:

   python3 -c 'import bisect
   nums = [3, 8, 12, 17, 21, 26, 30, 35, 41, 47, 52, 58, 63, 70, 76]
   print(bisect.bisect_left(nums, 61) - bisect.bisect_left(nums, 30))'

   6

   Twelve values are below 61 and six are below 30.

5. guess.py:

   low = 1
   high = 100
   questions = 0
   while low < high:
       mid = (low + high) // 2
       questions += 1
       answer = input(f"Is it more than {mid}? (y/n) ")
       if answer == "y":
           low = mid + 1
       else:
           high = mid
   print("It is", low, "after", questions, "questions")

   For 73 the questions are about 50, 75, 63, 69, 72, 74 and 73,
   and the last line is: It is 73 after 7 questions

   Here the number is certainly in the window, and "no" means "it
   is mid or less", so mid must stay in. The loop can stop when one
   number is left, because that number is the answer and needs no
   further look. In find.py a look at mid settled mid for good, and
   the value might be missing, so the last place had to be looked
   at. The lines differ because the promise differs.
```

## quiz
```quiz
q: A sorted list holds a million values. About how many looks does a binary search need to find a value or prove it is missing, and why so few?
a: About 20. Every look at the middle throws away half of what is left, and a million can be halved only about 20 times before nothing is left. The steps grow as O(log n).
```

```quiz
q: What happens when a binary search is run on a list that is not sorted?
a: It can report a value as missing that is in the list, with no error. The search throws away a half on the strength of one comparison, and that is only right when everything on one side of the middle is smaller and everything on the other is larger.
```

```quiz
q: A binary search keeps `low` and `high` and loops `while low <= high`. What goes wrong if the test is written `low < high`?
a: The loop stops when one place is still inside the window, and that place is never looked at. A value that sits there is reported missing.
```

```quiz
q: In a binary search loop, the middle value is larger than the wanted one and the code says `high = mid` where it should say `high = mid - 1`. What can happen, and why?
a: The loop can run for ever. When `low` and `high` are equal, `mid` is the same place, and `high = mid` changes nothing, so the window never shrinks. The middle place has been looked at and must be taken out of the window.
```

```quiz
q: In Python, `bisect.bisect_left(nums, x)` on a sorted list returns 4 for an `x` that is not in the list. What does the 4 tell you?
a: Four values are smaller than `x`, and place 4 is where `x` would have to go to keep the list sorted. The function gives a place whether or not the value is there.
```

```quiz
q: A program must answer "is this word in the list?" many times, and another must answer "which words lie between these two?". For which is a set the better tool, and for which a sorted list with binary search?
a: A set for the first: it finds an exact value in one look. A sorted list for the second: a set keeps no order, and halving finds where each limit falls among the sorted values in about log n steps.
```

## mistakes
- Searching a list that is not sorted. No error appears, and values that are there are reported missing. Sort first, or check that the data arrives sorted.
- Writing `while low < high` in a search that may not find its value. The last place is skipped. Use `<=`, so that a window of one place is still looked at.
- Writing `high = mid` or `low = mid` after looking at `mid`. The window may stop shrinking and the loop never ends. The place that was looked at leaves the window: `mid - 1`, `mid + 1`.
- Taking the result of `bisect_left` as "found". It is only a place. The value is there if the place is inside the list and `items[place] == x`.
- Sorting a list in order to search it once. The sort costs more than a walk. Sort when many searches follow.

## recap
- In sorted data, one look at the middle rules out half of what is left, so a search takes about log n steps: 20 for a million.
- Keep a window from `low` to `high` that must hold the value if it is there; every step keeps that promise and shrinks the window.
- The off-by-one mistakes all break the promise or stop the shrinking.
- `bisect.bisect_left` gives the place where a value is or belongs, which also answers "how many are smaller" and "how many lie between".
- Halving needs order, and getting order costs a sort.

## next
Next: how sorting works, with two methods written by hand, one quadratic and one that reaches O(n log n) by halving.
