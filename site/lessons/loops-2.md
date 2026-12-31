---
id: loops-2
title: Step through what happened
part: programming
order: 190
minutes: 22
needs: [loops]
---
## idea
A `for` loop does the same work once for each value of a list. Each turn stands alone: the block prints a title, and the next turn knows nothing of it. That is not enough for the questions people really ask of a list. How many pages in the whole week? Which day was the longest? Those answers belong to no single value. Something must be carried from one turn to the next.

A variable carries it. Make it before the loop, change it inside, and read it after.

```term running total
a variable made before a loop that every turn adds to, so that after the loop it holds the sum.
```

The line that does the work is `total = total + n`. It is an ordinary assignment, so the right side is worked out first: Python reads the old total, adds `n`, and gets a new number. Only then is the name `total` moved to that number. `total += n` is a shorter way to write the same line.

The same shape answers three kinds of question. A sum starts at 0 and adds each value. A count starts at 0 and adds 1 when an `if` says yes. A biggest-so-far starts as the first value and is replaced when a bigger one comes.

To understand a loop, or to find what is wrong in one, print the variables on every turn and read the lines as a table.

```term trace
the list of what each variable holds after each turn of a loop, written by print or by hand.
```

`for` suits a list, where the number of turns is known. Some loops must go on until something becomes true: until the book is finished, until the savings are enough.

```term while
a loop that checks a condition, runs its block if it is true, and then checks again; it ends when the condition is false.
```

Something in the block must change what the condition asks about. If nothing does, the loop never ends, and `Ctrl+C` stops the program.

```term break
a line inside a loop that leaves the loop at once; the program goes on after the loop.
```

Last, `range` takes a start as well. `range(1, 4)` gives 1, 2 and 3: it begins at the first number and stops before the second.

## example
The pages you read on five days. In `~/code/python`, write `grow.py`:

```python
pages = [12, 30, 0, 25, 8]
total = 0
for n in pages:
    total = total + n
    print(n, total)
print("total", total)
```

Before you run it, write the five lines of the trace on paper. Then:

```bash
python3 grow.py
```

```output
12 12
30 42
0 42
25 67
8 75
total 75
```

The left column is `n`, a new value each turn. The right column is `total`, which keeps what it had and grows. On the third turn `n` is 0, so the total stays at 42. The last line has no indent, so it runs once, after the loop.

Now a loop that does not know its number of turns. A book has 100 pages left, and you read 40 a day. Write `finish.py`, and guess the last line of the trace before you run it:

```python
left = 100
days = 0
while left > 0:
    left = left - 40
    days = days + 1
    print(days, left)
print("days", days)
```

```output
1 60
2 20
3 -20
days 3
```

Three days is right. The surprise is `-20`: the loop ran a turn that took `left` below zero. `while` asks its question only before a turn. At the start of the third turn `left` was 20, which is more than 0, so the whole block ran. Nothing watches the condition in the middle of a block.

## deeper
A loop is easier to follow as a table than as code. Each row is one turn; each column is one name. This is `grow.py`:

```picture
 turn    n    total before    total = total + n    total after
 ----   --    ------------    -----------------    -----------
   1    12          0              0 + 12               12
   2    30         12             12 + 30               42
   3     0         42             42 + 0                42
   4    25         42             42 + 25               67
   5     8         67             67 + 8                75
                                      after the loop:   75
```

Read one row from left to right and you see the rule from the lesson on variables at work: the right side is worked out with the old value, and then the name is moved. `total` is never two numbers at once.

The table also shows why the start matters. Put `total = 0` inside the block and every row begins from 0, so the last row is all that is left.

Two facts follow from `for` being an assignment that is done again each turn. First, the name after `for` is still there when the loop ends, holding the last value: after `grow.py`, `print(n)` writes 8. Second, a loop over an empty list runs no turn at all. The block is skipped, `total` stays 0, and `n` is never made, so `print(n)` then stops with a NameError.

Python has these loops built in for the common cases: `sum(pages)` is 75, `max(pages)` is 30, `min(pages)` is 0, and `len(pages)` is 5. Each one walks the list once, as your loop does. Use them when they fit. You still need your own loop when the question has a condition in it, such as the total of the days over 10 pages.

`break` ends a loop from the inside. A `for` loop over `[3, 5, 2, 8, 4]` whose block says `if n > 7: break` never reaches the 4.

A loop that never ends is not broken hardware. Python is doing what the lines say, very fast. `Ctrl+C` makes Python stop where it is, and the last line it prints is `KeyboardInterrupt`.

## exercise
The distances of five walks, in kilometres: 3, 5, 2, 8 and 4.

1. Predict first: which numbers does `python3 -c 'for n in range(2, 5): print(n)'` print? Run it.
2. In `~/code/python`, write `sum.py`. Put the five distances in a list `km`. With one loop, work out three things: the total, how many walks were longer than 4 km, and the longest walk. Print all four names on every turn, then the three answers after the loop. Before you run it, fill in the trace on paper.
3. Predict, then change one thing: move `total = 0` inside the loop, as its first line. What does the last line say now, and why? Put it back.
4. You save 15 a week and want 50. Write a `while` loop that counts the weeks. Predict both numbers it ends with: the weeks, and the money saved.

```hint
Three variables before the loop: total = 0, long_days = 0 and
longest = km[0]. The count needs an if inside the loop. The longest
needs another if: when n is bigger than longest, n becomes the longest.
For step 4, the condition is saved < 50.
```

```answer
1. 2, 3 and 4. The range starts at 2 and stops before 5.

2. sum.py:

   km = [3, 5, 2, 8, 4]
   total = 0
   long_days = 0
   longest = km[0]
   for n in km:
       total += n
       if n > 4:
           long_days += 1
       if n > longest:
           longest = n
       print(n, total, long_days, longest)
   print("total", total)
   print("long days", long_days)
   print("longest", longest)

   3 3 0 3
   5 8 1 5
   2 10 1 5
   8 18 2 8
   4 22 2 8
   total 22
   long days 2
   longest 8

   The count moves only on the turns where the if says yes. The
   longest starts as the first walk, not as 0, so it is always a
   value that is really in the list.

3. total 4. Each turn puts 0 in total and then adds one walk, so
   total only ever holds the walk of that turn. The last walk is 4.

4. saved = 0
   weeks = 0
   while saved < 50:
       saved += 15
       weeks += 1
   print(weeks, saved)

   4 60

   After three weeks saved is 45, which is still under 50, so a
   fourth turn runs. The loop ends at 60, not at 50: the condition
   is asked only before each turn.
```

## quiz
```quiz
q: In Python, a loop adds each number of a list to `total`, but the line `total = 0` is inside the loop. What does `total` hold after the loop, and why?
a: Only the last number of the list. Every turn first puts 0 back in `total`, so what the turns before had added is thrown away. The start value belongs before the loop.
```

```quiz
q: In Python, `left = 20`, then `while left > 0:` with the block `left = left - 40`. How many turns run, and what does `left` hold at the end?
a: One turn, and it holds -20. The condition is checked only before a turn; 20 > 0 is true, so the whole block runs and takes 40 away. Then -20 > 0 is false and the loop ends.
```

```quiz
q: Which numbers does Python's `range(3, 6)` give?
a: 3, 4 and 5. It starts at the first number and stops before the second.
```

```quiz
q: A Python loop finds the biggest number in a list by keeping a variable `top` and replacing it when a bigger number comes. Why is `top = 0` a poor start when the list may hold negative numbers?
a: For a list such as [-5, -2, -9] no value is bigger than 0, so `top` stays 0, a number that is not in the list. Start with the first value of the list instead.
```

```quiz
q: After the Python loop `for n in [4, 7, 9]:` has ended, what does `print(n)` write, and why does the name still exist?
a: 9. Each turn of a `for` loop is an assignment to `n`, and nothing takes the name away when the loop ends, so it keeps the last value.
```

```quiz
q: A Python `while` loop prints the same number for ever. What is the usual cause, and how do you stop the program?
a: Nothing in the block changes what the condition asks about, so the condition stays true. `Ctrl+C` stops the program; then add the line that changes the variable.
```

## mistakes
- Making the running total inside the loop. It starts again on every turn, and only the last value survives. Make it once, before the loop.
- Forgetting to change the variable a `while` asks about. The condition stays true and the loop never ends. Check that some line in the block moves it towards false.
- Expecting `while` to stop the moment its condition turns false. It checks only before each turn, so the block always finishes. If the last step must not overshoot, test inside the block with `if`.
- Starting a biggest-so-far at 0. With only negative values the answer comes out as 0, which was never in the list. Start with the first value.
- Expecting `range(1, 6)` to reach 6. It stops before its second number.

## recap
- A value that must outlive one turn lives in a variable made before the loop and changed inside it.
- `total = total + n` works out the right side with the old value first, then moves the name; `total += n` is the same.
- A trace, one row a turn, shows what a loop really does; print the variables to get one.
- `for` runs once for each value; `while` runs for as long as a condition holds, and checks it only before each turn.
- `sum`, `max`, `min` and `len` are these loops ready made.

## next
Next: the dictionary, which finds a value by a name you choose instead of by its place, and which the counting loop of this lesson will fill.
