---
id: debugging-review
title: All the bug habits, together
part: programming
order: 470
minutes: 28
needs: [debugging-tools]
---
## idea
The last lessons gave you a method and four tools: the type checker, the debug print, halving and the debugger. This lesson puts them in order. The order comes from one question: who notices the bug, and when?

Some mistakes are noticed for you, before the program runs. Python refuses a file with a `SyntaxError`. The type checker reports kinds that do not fit, on every line. These cost seconds, so look there first: run `pyright file.py`, or read the marks in Neovim, before any hunt.

Some are noticed during the run. The program stops with a traceback, which names the kind of error and the line. Read its last line first, then the block above it, and climb when that line was only handed a bad value.

The rest are noticed by nobody but you. The program ends, the kinds were right, and the answer is wrong. Only an expected value, worked out by hand, shows that anything happened. For these there is the method:

- Prepare: write down what you expect.
- Repeat: one command that shows the bug every time, on the smallest input that still shows it.
- Halve: look at the middle, with a debug print or a breakpoint, to find where right turns into wrong.
- Change one thing, predict, run again, and undo what did not help.

Two more kinds stay hidden longer still. A program that was right last month and is wrong today needs an old result to compare with, and `git bisect` to find the commit. A program that is right on your input and wrong on another needs that other input.

One rule holds on every level, and this lesson's example is about it. Judge a change at the point it touches, not by the final answer. A program can hold two bugs, and two bugs can hide each other.

## example
In `~/code/python`, your typing speeds from three sessions, in words a minute. The average should be 195 / 3 = 65.0. Write `speed.py`:

```python
line = "60 72 63"
speeds = line.split()
total = 0
for s in speeds:
    total = total + int(s)
print(total / len(line))
```

```bash
python3 speed.py
```

```output
24.375
```

No error, and `pyright speed.py` reports nothing: every kind fits. So it is a job for the method. The bug repeats. Halve: a `print(f"{total=}")` after the loop shows `total=195`. Right, so the bug is below, and one line is left. `print(f"{len(line)=}")` shows `len(line)=8`: the length of the text, digits and spaces. The number of speeds is `len(speeds)`. One word was wrong, and both words have the same kind, which is why no checker could see it.

Now the case that surprises. Someone hands you a function with the remark that it was "a bit high, so I adjusted it". Write `patched.py`:

```python
def average(speeds):
    total = speeds[0]
    for s in speeds:
        total = total + s
    return total / (len(speeds) + 1)


print(average([60, 72, 63]))
```

```output
63.75
```

Expected 65.0. The gap, 1.25, says little, so make a smaller case that speaks. `average([10])` should give 10.0, and it does. That is a wrong program with a right answer, so try another: `average([1, 10, 100])` should give 37.0 and gives 28.0. Halve with `print(f"{total=}")` before the `return`: `total=112`, where 111 is expected. One too many, and 1 is the first item: it is counted twice, once as the start and once by the loop. Change that one thing, `total = 0`, and run:

```output
total=111
27.75
```

The final answer has moved away from 37.0. This is the moment when people undo a correct change. Look at the point the change touched: the total is 111, which is right. So the first half of the function is now right, and the rest of the gap is below it. One line is left, and its `+ 1` has no reason to be there. Without it the function gives 37.0, and 65.0 for the real speeds.

There were two bugs. The second was the "adjustment": a change that made the first bug's answer look better without removing its cause. Together they gave 10.0 for one item and nearly 65 for three. Each look at the middle was a clear answer all the same.

## deeper
All the levels in one table, from the cheapest find to the dearest:

```picture
 when it shows     who tells you              what to do
 ---------------   ------------------------   -------------------------
 before the run    Python: SyntaxError        read the line it names
 before the run    pyright: kinds differ      read the two kinds
 during the run    a traceback                last line, then climb
 at the end        only your expected value   repeat, halve, one change
 weeks later       only an old result         git bisect
 on other input    only that input            keep the case
```

Going down the table, the machine helps less and you bring more. It can check syntax and kinds, because both are written in the code. It cannot check what you meant, because that is nowhere in the code. An expected value is your meaning written down, and the lower rows work only if you have one.

That explains why the levels are worth taking from the top. A mistake caught by the checker costs a glance. The same mistake found from a wrong total costs a hunt. `practice.py` in the exercise fails with a `TypeError` at run time, and pyright reports the same line before the run.

It also explains the two-bug case. With one bug, the final answer moves toward the expected value when you repair it. With two, a correct repair can move it away. The final answer measures the whole program. A value in the middle measures only what is above it, and that is the measurement halving uses: after the first repair, everything above the print was right, whatever the last line still did.

Choosing the tool follows from what you need to see. For the history of a value over many turns, use a debug print in the loop. For one moment in full, with the waiting calls, use the debugger. For "which commit", `git bisect`. For "which line of a long input", halve the input.

The last row of the table has no tool yet. The case that showed a bug, `[1, 10, 100]` should give 37.0, is worth more than the hunt it served. Kept in a file and run again after every change, it would notice the bug's return at once. That is a test, and the next lesson starts there.

## exercise
Work in `~/code/python`.

1. Predict first: what do `len("60 72 63")` and `len("60 72 63".split())` give? Check with `python3 -c`.
2. Your practice minutes of three days, added up. Write `practice.py` from the block below. Before you run anything, say what you expect it to print. Then take the levels from the top: predict what `pyright practice.py` reports, run it, and only then run the program. Repair the one thing.

```python
line = "30 45 20"
total = 0
for m in line.split():
    total = total + m
print(f"{total} minutes")
```

3. Find a bug in your head. Someone "repairs" the original by starting with `total = ""` and changes nothing else. Does pyright report it? Does Python stop? What is printed?
4. Type `patched.py` from the example and repeat the hunt yourself with `[1, 10, 100]`, one change at a time, writing down the total and the result after each change.
5. For each case, name the first move: (a) a program prints the right report on your PC on some runs and a wrong one on others; (b) a script worked in spring, and after many commits it prints a wrong sum; (c) a program reads a file of 5000 lines and its total is 40 too large.

```hint
In practice.py, total is a number and m is a piece of text. For
step 3, ask what + does with two strings, and whether any kind
fails to fit. For step 5, go back to the method: which of its moves
is not possible yet in case (a), and what can be halved in (b) and
in (c)?
```

```answer
1. 8 and 3: eight characters, three words.

2. Expected: 95 minutes. pyright reports line 4:
   Operator "+" not supported for types "Literal[0]" and
   "LiteralString"
   Python stops at the same line on the first turn:
   TypeError: unsupported operand type(s) for +: 'int' and 'str'
   The repair is int(m):

       total = total + int(m)

   It prints 95 minutes. The checker had the answer before the
   run.

3. pyright reports nothing: a string plus a string is allowed.
   Python does not stop. It glues the pieces together and prints
   304520 minutes. The kinds fit and the answer is wrong, so only
   the expected 95 catches it.

4. As it stands: total=112, result 28.0.
   With total = 0: total=111, result 27.75. The total is right;
   the result is further off.
   Without the + 1: total=111, result 37.0.

5. (a) Make it repeat: find what differs between a good run and a
   bad one, such as the order of a set or the time. Nothing else
   can be done before that.
   (b) git bisect, with the spring commit as good and today's as
   bad.
   (c) Halve the input: run the first 2500 lines, for which you
   can work out or already know the total, and see which half
   holds the 40 too many.
```

## quiz
```quiz
q: A Python program computes an average as `total / len(line)`, where `line` is the text "60 72 63" and the three numbers were split into a list `speeds`. It prints 24.375 and no error. Why did neither Python nor a type checker complain?
a: `len` works on a string as well as on a list, and both give a whole number, so every kind fits. `len(line)` is 8, the number of characters. The mistake is in the meaning, and only the expected value, 65.0, shows it.
```

```quiz
q: You repair one line of a program and the final answer moves further from the expected value. Does that mean the change was wrong? How do you decide?
a: No. A program can hold two bugs that partly hide each other, and removing one shows more of the other. Look at the value at the point the change touched: if it is now what you expected there, the change is right, and the rest of the gap is further down.
```

```quiz
q: Put these in the order in which they can catch a mistake in a Python program, earliest first: a traceback, your expected value, the type checker.
a: The type checker, then a traceback, then your expected value. The checker reads the code before it runs. A traceback comes during the run, when a line fails. A wrong answer that raises no error is caught only at the end, by comparing with what you expected.
```

```quiz
q: A function that should average a list returns the right value for a list of one item and wrong values for longer lists. What does that tell you about testing with a single small case?
a: One case can be right by accident, even in a function with two bugs. A smallest case is good for finding a bug that it shows, and a second, different input is needed before you trust that a function is right.
```

```quiz
q: A Python script gave correct sums in spring and gives wrong ones now, after forty commits. Which tool fits, and what does it need from you?
a: `git bisect`. It needs one commit that was good, one that is bad, and a way to tell good from bad at each commit it offers: a command to run and the result you expect. About six tests find the commit among forty.
```

## mistakes
- Starting a hunt before asking the checker. A mistake that `pyright` reports in a second can take an hour to find from a wrong total. Take the cheap levels first.
- Undoing a correct change because the final answer got worse. With two bugs that happens. Check the value at the point of the change.
- Adjusting a result until it looks right, as with the `+ 1`. The cause stays, and the adjustment is a second bug. Find where the value first goes wrong.
- Trusting one passing case. `average([10])` was right with two bugs in the function. Try an input in which each item leaves its own mark.
- Reading a traceback from the top. The last line names the error and the block above it the place. Read upwards from there.

## recap
- Ask who can notice the bug: Python before the run, the checker before the run, a traceback during it, or only your expected value.
- Take the cheap levels first, then the method: repeat, halve, change one thing.
- Judge every change at the point it touches; two bugs can hide each other in the final answer.
- A debug print shows history, a debugger one moment, `git bisect` the commit, a halved input the line.
- A case that once showed a bug is worth keeping.

## next
Next: tests. The expected value moves out of your head and into a file, written before the code it checks, so that the machine can compare every time.
