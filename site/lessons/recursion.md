---
id: recursion
title: A function that calls itself
part: programming
order: 300
minutes: 25
needs: [scope]
---
## idea
A loop walks a row: each value of a list, each line, each number of a range. Some things are not a row. A box can hold things and other boxes, and those boxes hold more boxes. A folder holds files and folders. You cannot write one loop inside another for each level, because you do not know how many levels there are.

Such a thing has one helpful property: each part has the same shape as the whole. A box inside a box is still a box. So a function that can deal with a box can deal with the inner boxes by the same work. It calls itself.

```term recursion
a function that calls itself to do a smaller piece of the same job, and builds its own answer from the answer to that piece.
```

Nothing new is needed in Python for this. A call inside a function's body is an ordinary call, even when the name is the function's own. The lesson on stacks showed what a call does: it pushes a new frame on the call stack, with its own local names. So each call of a recursive function has its own `n`, and the calls do not disturb each other. The caller waits, as every caller does, until the call it made returns.

Two things keep a recursion from going on for ever.

```term base case
the case a recursive function answers at once, without calling itself. Every chain of calls must end in one.
```

The second is progress: every call must hand on a smaller problem than it was given, so that the base case is reached. `countdown(n - 1)` moves towards 0. `countdown(n)` goes nowhere.

To write a recursive function, ask two questions. Which case is so small that the answer is known? And if a smaller case were already answered, how would this one follow from it? Then trust the call: read `sum_to(n - 1)` as "the sum up to n - 1", without following it down in your head.

## example
In `~/code/python`, write `countdown.py`:

```python
def countdown(n):
    if n == 0:
        print("go")
        return
    print(n)
    countdown(n - 1)


countdown(3)
```

```bash
python3 countdown.py
```

```output
3
2
1
go
```

`countdown(3)` prints 3 and calls `countdown(2)`, which prints 2 and calls `countdown(1)`, and so on. `countdown(0)` is the base case: it prints `go` and returns without another call.

Now the case that surprises. Add one line to the function, after the call and at the same indent: `print("back in", n)`. Guess the output before you run it.

```output
3
2
1
go
back in 1
back in 2
back in 3
```

The new line runs three times, in the opposite order. When `countdown(0)` returns, the call for 1 is still waiting at the line after its call, with its own `n` of 1. It prints, ends, and lets the call for 2 go on. Every call still had work to do after the call it made. Lines before the recursive call run on the way down. Lines after it run on the way back up.

A recursion earns its place on things with levels. Write `boxes.py`. `isinstance(thing, list)` is `True` when `thing` is a list:

```python
def count(box):
    n = 0
    for thing in box:
        if isinstance(thing, list):
            n += count(thing)
        else:
            n += 1
    return n


print(count(["pen", "map"]))
print(count(["pen", ["cup", ["key", "coin"]], "map"]))
```

```output
2
5
```

A list is a box. `count` walks one box: a plain thing adds 1, and an inner box adds whatever `count` says is in it. The base case has no `if` of its own here: a box with no boxes inside makes no further call. The second line went three levels deep, and the function never mentions levels.

## deeper
Here is the call stack while the changed `countdown(3)` runs, at its highest point and on the way back:

```picture
 going down               at the bottom            coming back

                          countdown   n = 0
            (push)        countdown   n = 1        (pop) "back in 1"
 countdown  n = 2         countdown   n = 2        (pop) "back in 2"
 countdown  n = 3         countdown   n = 3        (pop) "back in 3"
 <module>                 <module>                 <module>
```

Four frames of the same function are on the stack at once, each with its own `n`. This is the scope rule doing real work: if the calls shared one `n`, the call for 3 would find 0 in it when it woke up.

A function that returns a value builds its answer on the way back. With `return n + sum_to(n - 1)` and the base case `sum_to(0)` giving 0, `sum_to(3)` cannot finish its sum until `sum_to(2)` has answered. The answers come back as 0, then 1, then 3, then 6, each frame adding its own `n` to what came up from below.

The stack is why a recursion can fail even when it is right. Python allows about 1000 frames. A recursion with no base case, or one that never moves towards it, fills the stack and stops with `RecursionError: maximum recursion depth exceeded`. So does a correct `sum_to(2000)`: the chain is longer than the stack allows. The traceback of such an error is the stack you filled, shortened to a line such as `[Previous line repeated 996 more times]`.

That gives the rule for choosing. For a row, however long, use a loop: it needs one frame. `sum_to` is clearer as a running total. For a shape with levels, such as boxes in boxes or the folders of a disk, use recursion: the depth is small even when there are many things, and the call stack remembers where you were on each level without any work from you. A loop can do the same job only by keeping its own stack in a list.

## exercise
A sum, built on the way back.

1. Predict first: how many lines does `countdown(2)` print in the first version of `countdown.py`? How many frames of `countdown` are on the call stack when `go` is printed?
2. In `~/code/python`, write `sumto.py` with a function `sum_to(n)` that returns the sum of the whole numbers from 1 to `n`. The base case: `sum_to(0)` is 0. Every other case is `n` plus the sum up to `n - 1`. Print `sum_to(4)`.
3. Add `print("called with", n)` as the first line of the function. Predict the order of the lines, then run it.
4. Predict, then change one thing: call `sum_to(n)` in place of `sum_to(n - 1)`. Run `python3 sumto.py 2>&1 | tail -n 1` and read the line. Put `n - 1` back. Then predict what `sum_to(-1)` does, and what `sum_to(2000)` does. Try both the same way.
5. Copy `boxes.py` to `total.py` with `cp boxes.py total.py`. Change the function so that it adds up the numbers in boxes of numbers, and call it `total`. `total([1, [2, [3, 4]], 5])` should give 15. Which single line of the body must change?

```hint
sum_to has three lines in its body: an if for the base case, the
return under it, and return n + sum_to(n - 1). For step 4, ask of
each call: does it move towards 0, and how long is the chain? In
step 5, a plain thing no longer adds 1.
```

```answer
1. Three lines: 2, 1, go. Three frames of countdown: the calls for
   2, 1 and 0. The first two are waiting.

2. sumto.py:

   def sum_to(n):
       if n == 0:
           return 0
       return n + sum_to(n - 1)


   print(sum_to(4))

   10

3. called with 4
   called with 3
   called with 2
   called with 1
   called with 0
   10

   Every call prints on the way down, before it calls. The sums are
   made on the way back, and only the outermost answer is printed.

4. With sum_to(n) the line is
   RecursionError: maximum recursion depth exceeded
   The problem never gets smaller, so the base case is never
   reached. sum_to(-1) fails the same way: -1, -2, -3 move away
   from 0. sum_to(2000) is correct and still fails: it needs 2001
   frames, and Python allows about 1000.

5. total.py:

   def total(box):
       n = 0
       for thing in box:
           if isinstance(thing, list):
               n += total(thing)
           else:
               n += thing
       return n


   print(total([1, [2, [3, 4]], 5]))

   15

   Only the line under else changes, from n += 1 to n += thing
   (and the function's name, in two places). The walking of the
   levels stays as it was.
```

## quiz
```quiz
q: What two things does every recursive function need so that it ends?
a: A base case, which answers at once without calling itself, and progress: every call must pass on a smaller problem, so that the chain of calls reaches the base case.
```

```quiz
q: A recursive Python function prints `n`, then calls itself with `n - 1`, then prints `n` again, and stops calling at 0. Called with 2, in which order do the numbers 2 and 1 appear?
a: 2, 1, 1, 2. The prints before the call run on the way down. The prints after it run on the way back up, as each waiting call wakes in the opposite order.
```

```quiz
q: A recursive Python function is called with 3 and calls itself with 2, 1 and 0. Why does the call for 3 still find 3 in its `n` when the others have finished?
a: Each call has its own frame on the call stack with its own local names. The four calls have four separate `n`s, so the inner calls cannot change the outer one.
```

```quiz
q: A correct recursive Python function that goes one call deeper for each number stops with RecursionError when called with 5000. Why, and what is the cure?
a: Every call in progress takes a frame on the call stack, and Python allows about 1000. A chain of 5000 calls does not fit. Write it as a loop, which needs one frame however long the row is.
```

```quiz
q: When is recursion a better choice than a loop?
a: When the data has levels of the same shape, such as lists inside lists or folders inside folders. The depth is not known in advance, and the call stack remembers the place on each level. For a plain row of values a loop is simpler and has no depth limit.
```

```quiz
q: A Python function `count(box)` walks a list, adds 1 for each plain value, and adds `count(thing)` for each value that is itself a list. Where is its base case?
a: A list that holds no lists. The loop then never reaches the line that calls `count`, so the function returns without calling itself. A base case does not have to be an `if` at the top.
```

## mistakes
- No base case, or one that is never reached. The calls pile up until Python stops with RecursionError. Write the base case first, and check that every call moves towards it.
- Passing the same value on, as in `countdown(n)`. The problem does not shrink. Pass a smaller one, such as `n - 1` or an inner list.
- Forgetting `return` in front of the recursive call. The inner answer is worked out and dropped, and the function returns `None`. Write `return n + sum_to(n - 1)`.
- Expecting the calls to share their local names. Each call has its own. Hand values down as arguments and up with `return`.
- Using recursion for a long plain row. It works until the row is longer than the stack allows. Use a loop.

## recap
- A recursive function calls itself on a smaller piece and builds its answer from the answer to that piece.
- It needs a base case, and every call must move towards it.
- Each call has its own frame and its own names; lines after the call run on the way back, in the opposite order.
- The call stack holds about 1000 frames, so deep chains stop with RecursionError.
- Use a loop for a row and recursion for things with levels.

## next
Next: reading a file, so that a program can work on data that was there before it started.
