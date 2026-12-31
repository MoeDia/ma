---
id: errors-exceptions
title: A failure has a name
part: programming
order: 350
minutes: 22
needs: [paths-in-code, function-arguments]
---
## idea
A function is handed a value it cannot work with: a book of 0 pages, a price below nothing. It has three choices. It can carry on, and hand back an answer that is wrong. It can hand back a special value such as -1 or `None` and hope every caller checks for it. Or it can refuse. The first two let the bad value travel further into the program, where it shows up later as a wrong total or as an error on a line that is correct. Python has a tool for the third choice, and you have watched it at work since your first traceback.

```term exception
a value that stands for one failure. It has a kind, such as ValueError, and it carries a message. Python makes one when a line cannot be done, and your code can make one too.
```

The lesson on tracebacks taught you to read the kinds on the last line of the report. That line is the exception itself, printed: its kind, a colon, its message. The kinds you have met so far:

- `NameError`: a name that does not exist.
- `TypeError`: a value of the wrong type, such as `"pages: " + 220`.
- `ValueError`: the right type with content that cannot be used, such as `int("12a")`.
- `IndexError` and `KeyError`: a list place or a dictionary key that is not there.
- `FileNotFoundError`: no file at that path.
- `ZeroDivisionError`: a division by 0.

```term raise
the statement that makes a failure happen: `raise ValueError("why")` stops the function at that line and sends the exception to whoever called it.
```

`raise` is not a kind of `return`. A `return` hands a value to the caller, and the caller's line goes on with it. A `raise` ends the function with no value at all, and the caller's line does not go on. That line now fails with the same exception, as if it had raised it, so its function ends too. The exception climbs the call stack this way, one frame at a time. If nothing on the way catches it, it leaves the bottom frame, and Python prints the traceback and ends the program. Catching is the subject of a later lesson. This one is about the climb.

Raise as early as you can see that a value makes no sense. Pick the kind that fits, and write a message that says what was wrong and shows the value.

## example
A reading log arrives as text, one page count for each day. In `~/code/python`, write `pagelog.py`:

```python
def read_pages(text):
    n = int(text)
    if n < 1:
        raise ValueError(f"pages must be 1 or more, not {n}")
    return n


def total(texts):
    t = 0
    for text in texts:
        t += read_pages(text)
        print("  added", text)
    return t


print("start")
print(total(["220", "96"]))
print(total(["220", "-500", "96"]))
print("end")
```

Before you run it, decide how many lines print before the traceback, and whether `end` is one of them.

```bash
python3 pagelog.py
```

```output
start
  added 220
  added 96
316
  added 220
Traceback (most recent call last):
  File "/home/you/code/python/pagelog.py", line 18, in <module>
    print(total(["220", "-500", "96"]))
          ~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/you/code/python/pagelog.py", line 11, in total
    t += read_pages(text)
         ~~~~~~~~~~^^^^^^
  File "/home/you/code/python/pagelog.py", line 4, in read_pages
    raise ValueError(f"pages must be 1 or more, not {n}")
ValueError: pages must be 1 or more, not -500
```

The first call of `total` ran to its end and returned 316. In the second, `read_pages("-500")` reached the `raise` on line 4 and stopped there. It returned nothing, so line 11 had nothing to add: `total` stopped in the middle of its loop, and the 96 was never read. Line 18 had nothing to print, and `end` was never reached. The last line of the report is your own message, with the value in it.

Now see what the check is worth. Put a `#` in front of the `if` line and the `raise` line, so that Python skips them, and run it again:

```output
start
  added 220
  added 96
316
  added 220
  added -500
  added 96
-184
end
```

No error, and the program ends as if all were well. The total is -184 pages, which is nonsense, and nothing says so. A program that stops with a clear message is better than one that goes on with a wrong answer. Take the two `#` marks out again.

Last, an exception is a value like any other. You can make one without raising it and look at it:

```bash
python3 -c 'e = ValueError("too few"); print(type(e).__name__, "|", e)'
```

```output
ValueError | too few
```

`ValueError("too few")` made the value, and `type(e).__name__` is the name of its kind. Printing an exception shows its message. Only `raise` sends it on its way.

## deeper
Here is the call stack of `pagelog.py` at the moment line 4 runs, and what Python does with it:

```picture
 the call stack                    what happens to each frame

 +----------------------------+
 | read_pages, line 4: raise  |    nothing here catches it: pop
 +----------------------------+
 | total, waiting at line 11  |    nothing here catches it: pop
 +----------------------------+
 | <module>, waiting at 18    |    nothing here catches it: pop
 +----------------------------+
                                   no frame is left: print the
                                   traceback, end with exit code 1
```

The lesson on stacks said a return pops one frame. An exception pops frame after frame until something catches it. Each popped frame takes its local names with it, which is why `t`, with 220 already in it, is gone. The traceback is the list of the frames that were popped, printed from the bottom one up.

What was done before the `raise` stays done. The lines already printed stay on the screen, and a file already written keeps what was written. A `with` block still closes its file: the lesson on reading files said it closes the file however the block ends, and an exception passing through is one of the ways.

The kinds are not a flat list. They form families:

```picture
 BaseException
  +-- KeyboardInterrupt        Ctrl+C was pressed
  +-- SystemExit               the program asked to end
  +-- Exception                every ordinary failure
       +-- ArithmeticError
       |    +-- ZeroDivisionError
       +-- LookupError
       |    +-- IndexError
       |    +-- KeyError
       +-- OSError             the kernel said no
       |    +-- FileNotFoundError
       |    +-- IsADirectoryError
       |    +-- PermissionError
       +-- NameError
       +-- TypeError
       +-- ValueError
```

A `FileNotFoundError` is also an `OSError`, and an `Exception`. `isinstance`, which you used to ask whether a thing was a list, answers this too: `isinstance(FileNotFoundError("x"), OSError)` is `True`. The families matter in the lesson on catching, where one line can catch a whole branch.

Two entries stand apart from `Exception`. `Ctrl+C` does not kill Python from outside: it makes Python raise `KeyboardInterrupt` at whatever line is running, and that exception climbs the stack like any other. That is why a stopped loop ends in a traceback. `SystemExit` is how a program ends itself on purpose: it climbs the stack too, but at the bottom Python prints no traceback for it.

Choose between the two common kinds by one question. Would another value of the same type have worked? Then it is a `ValueError`. Is the type itself wrong, text where a number was needed? Then it is a `TypeError`.

## exercise
Work in `~/code/python`.

1. Predict the kind that ends each of these, then run each one as `python3 -c 'LINE' 2>&1 | tail -n 1` to see only the last line of the report: `10 / 0`, then `int("12a")`, then `open("nothing.txt")`, then `"pages: " + 220`, then `[1, 2][5]`.
2. Write `setpages.py`. Define `set_pages(n)`: if `n` is less than 1 it raises a `ValueError` with the message `pages must be 1 or more, not` and the number, and otherwise it returns `n`. Under it, define `shelf(counts)`: a loop that prints `ok` and `set_pages(n)` for each count, and then, after the loop, prints `all good`. At the bottom, print `set_pages(220)`, call `shelf([120, 0, 300])`, and print `done`.
3. Before you run it, predict: which lines print before the traceback, how many `File` blocks the traceback has, and what `echo $?` says afterwards.
4. Predict, then change one thing: make the first call `set_pages("300")`, quotes included. Which kind ends the run, and why is it not a `ValueError`? Put it back.
5. Which two lines, added after the first `raise`, would refuse more than 5000 pages too?

```hint
For step 1, ask of each line: is the type wrong, or is the type
right and the content wrong, or is something missing? For step 3,
follow the loop: the first count is fine, and the second one ends
three things at once. For step 4, look at what < is asked to compare.
```

```answer
1. ZeroDivisionError: division by zero
   ValueError: invalid literal for int() with base 10: '12a'
   FileNotFoundError: [Errno 2] No such file or directory: 'nothing.txt'
   TypeError: can only concatenate str (not "int") to str
   IndexError: list index out of range

2. setpages.py:

   def set_pages(n):
       if n < 1:
           raise ValueError(f"pages must be 1 or more, not {n}")
       return n


   def shelf(counts):
       for n in counts:
           print("ok", set_pages(n))
       print("all good")


   print(set_pages(220))
   shelf([120, 0, 300])
   print("done")

3. Two lines print: 220, then ok 120. Then the traceback, with
   three File blocks: <module>, shelf and set_pages. Its last line:

   ValueError: pages must be 1 or more, not 0

   set_pages(0) raised. That ended set_pages, then the print in
   shelf that was waiting for its value, then the loop and shelf
   itself, so 300 was never tried and "all good" never printed.
   Then it ended the top level, so "done" never printed. echo $?
   says 1: a program that ends in a traceback reports failure.

4. TypeError: '<' not supported between instances of 'str' and 'int'

   The failure comes from the line `if n < 1`, before your raise is
   reached: Python cannot compare text with a number. The type is
   wrong, not the content, and Python raised it, not you.

5. At the same indent as the first if:

       if n > 5000:
           raise ValueError(f"pages must be 5000 or fewer, not {n}")
```

## quiz
```quiz
q: In Python, a function `f` runs the line `raise ValueError("no")`, and it was called by the line `x = f()`. What value does `x` get, and what happens to the line after it?
a: None at all: the assignment never happens. `raise` ends `f` without a value, and the calling line fails with the same exception, so the lines after it in that function do not run either. The exception goes on up the call stack.
```

```quiz
q: In Python, how do you choose between raising a `ValueError` and a `TypeError`, for example for a page count?
a: Ask whether another value of the same type would have worked. A count of 0 is a number, only a useless one: `ValueError`. Text where a number is needed is the wrong type altogether: `TypeError`.
```

```quiz
q: Why is it better for a Python function to raise an exception for a value that makes no sense than to return a special value such as -1 or None?
a: A returned value travels on: a caller that forgets to check it adds it to a total or passes it along, and the program gives a wrong answer or fails later on a line that is correct. An exception cannot be forgotten: it stops the work at the cause and names it.
```

```quiz
q: A Python program printed three lines and then stopped with a traceback. Are the three lines taken back, and what exit code does the shell see?
a: They stay: everything done before the exception was raised stays done. The exit code is 1, which says the program failed, so `echo $?` prints 1.
```

```quiz
q: In Python, `isinstance(FileNotFoundError("x"), OSError)` is `True`. What does that say about how the kinds of exception are arranged?
a: They form families. `FileNotFoundError` is one member of the `OSError` family, the failures reported by the kernel, and `OSError` in turn belongs to `Exception`, the family of all ordinary failures.
```

```quiz
q: A Python function calls `raise` inside a loop on the second of five values. How many of the five are processed, and why?
a: One. The `raise` ends the function at once, in the middle of the loop, so the second value fails and the last three are never looked at.
```

## mistakes
- Reading only the message. The kind in front of it says which sort of failure it is; read it first.
- Raising without a message, or with one that leaves out the value. Whoever reads `ValueError` alone learns nothing. Say what was wrong and show the value: `not -500`.
- Returning -1 or `None` to say "this failed". The caller may not check, and the bad value spreads. Raise instead.
- Checking late. The longer a bad value travels, the further the failure is from its cause. Check a value where it enters the function.
- Writing `ValueError("why")` without `raise`. That line makes an exception and drops it; nothing stops.

## recap
- An exception is a value with a kind and a message; the last line of a traceback is that value, printed.
- `raise` ends the function with no return value, and the exception climbs the call stack until something catches it or no frame is left.
- With no catcher, Python prints the traceback on stderr and ends with exit code 1; what was done before stays done.
- The kinds form families: every ordinary failure is an `Exception`, and a `FileNotFoundError` is also an `OSError`.
- A stop with a clear message is better than a wrong answer.

## next
Next: command-line arguments, the words typed after a script's name, and how a script reads them and refuses the wrong ones.
