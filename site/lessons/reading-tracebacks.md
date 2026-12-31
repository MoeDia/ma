---
id: reading-tracebacks
title: An error is read from its last line
part: programming
order: 250
minutes: 22
needs: [function-arguments]
---
## idea
When Python cannot do a line, it stops and prints a report. Until now you read only its last line. With functions that is no longer enough. The line that failed may sit inside a function, which was called from another function, which was called from the bottom of the file. "Where did it go wrong?" has become a chain of places, and the report prints the whole chain.

```term traceback
the report Python prints when a line fails: every call that was in progress, from the first to the last, and then the error itself.
```

A traceback has three kinds of line, and the order to read them in is not the order they are printed in.

Read the last line first. It has two halves: the kind of error, then a colon, then what went wrong in words. `NameError: name 'totl' is not defined` says a name does not exist. The kind tells you what sort of mistake to look for:

- `NameError`: a name that does not exist, from a typo or from using it before the line that makes it.
- `TypeError`: a value of the wrong kind for the work, such as `"a" + 1`, or a call with the wrong number of arguments.
- `ValueError`: the right kind of value with content that cannot be used, such as `int("three")`.
- `IndexError` and `KeyError`: a list place past the end, or a dictionary key that is not there.
- `AttributeError`: a method, after a dot, that the value does not have.
- `ZeroDivisionError`: a division by 0.

Next, read the block directly above the last line. `File "...", line 3, in ...` gives the file, the line number and the function the line is in. Under it is a copy of the line itself, with `^` marks under the exact part that failed. That is the place where Python had to stop. Where a function's name would stand, `<module>` means the top level of the file: the lines that are in no function.

Then read upwards. Each block above is a call that was waiting: the line that made the call which led to the block below it. The top block is where the run started.

One kind of error has no chain. A `SyntaxError` or `IndentationError` is found while Python reads the file, before it runs anything, so there are no calls to report.

## example
In `~/code/python`, write `broken.py`, typo included. The editor may mark the last line for you; the point here is to read Python's own report.

```python
total = 5
print("total is", total)
print(totl)
```

```bash
python3 broken.py
```

```output
total is 5
Traceback (most recent call last):
  File "/home/you/code/python/broken.py", line 3, in <module>
    print(totl)
          ^^^^
NameError: name 'totl' is not defined. Did you mean: 'total'?
```

The last line names the kind, says what is wrong, and guesses the name you meant. The block above it says line 3, at the top level of the file, and the marks sit under `totl`. Note the first line of output: line 2 ran and printed before line 3 failed. A traceback does not undo what already happened.

Now a chain. Write `deep.py` and run it. Before you read on, find the line to repair from the report alone:

```python
def label(book):
    print(book, "on page", pages)


def shelf(books):
    for book in books:
        label(book)


print("start")
shelf(["Kokoro", "Emma"])
```

```output
start
Traceback (most recent call last):
  File "/home/you/code/python/deep.py", line 11, in <module>
    shelf(["Kokoro", "Emma"])
    ~~~~~^^^^^^^^^^^^^^^^^^^^
  File "/home/you/code/python/deep.py", line 7, in shelf
    label(book)
    ~~~~~^^^^^^
  File "/home/you/code/python/deep.py", line 2, in label
    print(book, "on page", pages)
                           ^^^^^
NameError: name 'pages' is not defined
```

From the bottom: a NameError for `pages`, on line 2, inside `label`. That line was reached because line 7, inside `shelf`, called `label`. That line was reached because line 11, at the top level, called `shelf`. In the waiting blocks, `^` marks the brackets of the call that was in progress and `~` the name being called. The repair is on line 2: `pages` was never given a value.

## deeper
The blocks of a traceback are a picture of what Python was holding at the moment it stopped. A call does not finish until its body ends, so when one function calls another, the first one waits. The waiting calls lie on top of each other like a pile:

```picture
 the pile when deep.py stopped       printed in the traceback as

 +-----------------------------+
 | label, at line 2   FAILED   |     last block    (read this first)
 +-----------------------------+
 | shelf, waiting at line 7    |     middle block
 +-----------------------------+
 | <module>, waiting at 11     |     first block   (the start)
 +-----------------------------+
```

The first line of every traceback says so in its own words: `most recent call last`.

Why print the waiting calls at all, when the last block has the failing line? Because the line where Python stops is not always the line with the mistake. In the last lesson, `shout(3, "go")` failed inside the body, at `range(times)`, and that line was correct. The mistake was the call, one block up, which handed over the arguments in the wrong order. So the rule has two steps. Start at the bottom block. If that line is right and was only given a bad value, climb one block and ask where the value came from.

The report travels apart from the normal output. The lesson on reading errors said that errors go out on their own channel, called stderr, and Python writes tracebacks there. On the screen the two channels look alike. A pipe carries only the normal output, so `python3 broken.py | tail -n 1` still shows the whole traceback, and `tail` receives only `total is 5`. Add `2>&1` before the `|` and stderr goes where the normal output goes: `python3 broken.py 2>&1 | tail -n 1` leaves only the NameError line.

A program that ends in a traceback also reports failure to the shell. After `python3 broken.py`, `echo $?` prints 1, the exit code for "it failed", and the `$` of the next prompt is red, as after any failed command.

## exercise
Work in `~/code/python`. Step 2 uses this file, `split.py`, which shares a sum between people:

```python
def show_share(total, people):
    print(total / people)


def split(total, names):
    show_share(total, len(names))


split(90, ["Aiko", "Ren"])
split(90, [])
```

1. Predict first: `shelf = ["Ulysses", "Kokoro"]`, then `print(shelf(0))`. Which kind of error, and why? Check with `python3 -c`.
2. Write `split.py` and run it. Before you look at the file again, answer from the traceback alone: how many blocks are there, which line number does each give, and which kind of error is it?
3. Decide: line 2 is where Python stopped. Is line 2 wrong? Climb the blocks and say where the bad value came from.
4. Change one thing: delete the colon at the end of line 1 and run it. How does this report differ, and what was printed before it? Put the colon back.
5. Run `python3 split.py | tail -n 1`, then `python3 split.py 2>&1 | tail -n 1`. Predict what each shows.

```hint
Bottom line first: the kind and the words. Then the block above it:
the line Python stopped on. Then climb: each block higher is the
call that led there. For step 1, look at the brackets after shelf.
```

```answer
1. TypeError: 'list' object is not callable. Round brackets after a
   name are a call, and a list cannot be called. Square brackets
   pick a place: shelf[0].

2. It prints 45.0, then a traceback with three blocks:
   line 10, in <module>      split(90, [])
   line 6, in split          show_share(total, len(names))
   line 2, in show_share     print(total / people)
   ZeroDivisionError: division by zero

   The 45.0 is the first call, which worked.

3. Line 2 is a correct division. It was handed people = 0. One
   block up, line 6 worked that 0 out as len(names). One block
   higher, line 10 handed over an empty list. The cause is the
   call on line 10, or the function split, which should not ask
   for a share when there is nobody to share with.

4. File "/home/you/code/python/split.py", line 1
       def show_share(total, people)
                                    ^
   SyntaxError: expected ':'

   There is no "Traceback" line and no chain, and 45.0 is not
   printed. Python found the fault while reading the file, before
   it ran a single line.

5. The first shows the whole traceback on the screen, and tail
   prints 45.0: the pipe carried only the normal output. The second
   shows one line, ZeroDivisionError: division by zero, because
   2>&1 sent the report into the pipe too, behind the 45.0.
```

## quiz
```quiz
q: A Python traceback has three blocks that start with `File`. Which block shows the line where Python stopped, and what do the blocks above it show?
a: The last block, directly above the error line, shows the line that failed. Each block above it is a call that was waiting: the line that called the function in the block below. The top block is where the run started.
```

```quiz
q: A Python traceback ends with `IndexError: list index out of range`. The line it points at is `print(names[n])` inside a function, and that line is written correctly. Where do you look next, and why?
a: One block up, at the call. The failing line only used a value it was given, here an `n` that is too large. The waiting calls are printed so that you can follow a bad value back to where it came from.
```

```quiz
q: A Python program prints two lines of results and then a traceback. Did the lines above the traceback really run?
a: Yes. Python runs line by line and stops at the first line it cannot do. Everything before that line happened and stays printed; nothing after it ran.
```

```quiz
q: Why does a Python SyntaxError report show no chain of calls and none of the program's own output?
a: Python reads the whole file and checks its shape before it runs anything. A SyntaxError is found in that reading, so no line has run, nothing was printed, and no calls were in progress.
```

```quiz
q: In bash, `python3 app.py | tail -n 1` still shows a whole Python traceback on the screen. Why, and what changes that?
a: A traceback is written to stderr, the program's separate channel for errors, and a pipe carries only the normal output. `python3 app.py 2>&1 | tail -n 1` sends stderr into the pipe as well.
```

```quiz
q: In Python, what is the difference between a TypeError and a ValueError, shown with `"7" + 1` and `int("seven")`?
a: `"7" + 1` is a TypeError: a string and a number are the wrong kinds of value to add. `int("seven")` is a ValueError: a string is the right kind of thing to give `int`, but this one's content cannot be turned into a number.
```

## mistakes
- Reading from the top. The first line only says that a traceback follows, and the first block is the start of the run, far from the fault. Begin at the last line.
- Reading only the last line. It says what went wrong and not where. The line number is in the block above it.
- Repairing the bottom line when it is correct. If it only used a bad value, the mistake is in a caller. Climb the blocks.
- Thinking nothing ran because the program crashed. Every line before the failing one ran. Files written and lines printed stay as they are.
- Piping a failing program to `tail` without `2>&1`. The traceback goes around the pipe. Add `2>&1` before the `|`.

## recap
- Read a traceback from the bottom: the last line says what, the block above it says where.
- Each block higher up is a call that was waiting; the chain shows how the failing line was reached.
- The failing line is where Python noticed the problem. The cause may be a value handed in from a block above.
- A SyntaxError comes from reading the file, before anything runs, so it has no chain.
- Tracebacks are written to stderr, not to the normal output, and the program's exit code is 1.

## next
Next: `return`, which lets a function hand a value back to the line that called it, instead of printing it.
