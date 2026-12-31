---
id: try-except
title: Try one step, and catch its failure
part: programming
order: 390
minutes: 25
needs: [errors-exceptions]
---
## idea
The lesson on exceptions ended with a promise. An exception climbs the call stack, frame after frame, "until something catches it", and every program so far let it climb out at the bottom and die with a traceback. For a mistake in the code, that is right: you want the report. But some failures are part of normal life. A file is not there yet. One line of a long log is not a number. Someone types a word where a count was asked for. A program that dies of those is of little use. It should deal with the failure and go on.

```term try
the word that starts a guarded block. Python runs the block as usual, and watches for exceptions raised in it or in anything it calls.
```

```term except
`except ValueError:` follows a try block and names a kind of exception. Its own block runs only when an exception of that kind comes out of the try block. `except ValueError as e:` also gives the exception the name e.
```

What happens has three cases, and each one is exact.

If the `try` block runs to its end with no exception, the `except` blocks are skipped.

If a line in the `try` block raises, the rest of the block is skipped. Python reads the `except` lines from top to bottom and runs the block of the first one that fits. The exception is then finished, and the program goes on with the line after the whole `try` statement. It never goes back to the line that failed.

If no `except` line fits, the `try` might as well not be there. The exception goes on climbing.

"Fits" uses the families from the lesson on exceptions: `except OSError:` catches a `FileNotFoundError`, because that is a kind of `OSError`.

The skill is in catching little. Put only the step that may fail inside the `try`, and name only the kind of failure you expect and can do something about. Everything else is a mistake in the code, and it should keep its traceback.

## example
A reading log as a file, with one bad line. In `~/code/python`:

```bash
printf '220\ntwo hundred\n96\n' > pagelog.txt
```

Write `pages.py`, and guess its four lines of output:

```python
total = 0
with open("pagelog.txt") as f:
    for line in f:
        try:
            pages = int(line)
            print("read", pages)
            total += pages
        except ValueError as e:
            print("skipped:", e)
print("total", total)
```

```bash
python3 pages.py
```

```output
read 220
skipped: invalid literal for int() with base 10: 'two hundred\n'
read 96
total 316
```

On the second line of the file, `int` raised. The two lines after it in the `try` block were skipped, so nothing was printed or added. The `except` block ran with the exception as `e`, and printing `e` shows its message. Then the program went on after the `try` statement, which here means the next turn of the loop. The 96 was read. `int` accepts the newline at the end of `220`, and the message shows the one it could not swallow.

Now the case that surprises. Move the `try` outside the loop:

```python
total = 0
with open("pagelog.txt") as f:
    try:
        for line in f:
            pages = int(line)
            print("read", pages)
            total += pages
    except ValueError as e:
        print("skipped:", e)
print("total", total)
```

```output
read 220
skipped: invalid literal for int() with base 10: 'two hundred\n'
total 220
```

The 96 is gone. The whole loop is now inside the `try` block, and "the rest of the block is skipped" means the rest of the loop. After the `except` block the program goes on below the `try` statement, never back into it. Where the `try` stands decides how much work one failure throws away.

Last, a failure caught at a distance, and two `except` lines. Write `firstline.py`:

```python
def first_line(path):
    with open(path) as f:
        return f.readline().strip()


for path in ["pagelog.txt", "nothing.txt", "."]:
    try:
        print(path, "->", first_line(path))
    except FileNotFoundError:
        print(path, "-> no such file")
    except OSError as e:
        print(path, "-> cannot read:", e)
print("done")
```

```output
pagelog.txt -> 220
nothing.txt -> no such file
. -> cannot read: [Errno 21] Is a directory: '.'
done
```

`first_line` has no `try`. For `nothing.txt`, `open` raised inside it, the function was ended, and the exception arrived at line 8, which is inside a `try`. The first `except` line fitted. For `.`, the working folder, the kernel refused with an `IsADirectoryError`. That is not a `FileNotFoundError`, so Python read on, and it is a kind of `OSError`, so the second block ran.

## deeper
The lesson on exceptions drew frames being popped until none was left. A `try` is the thing that stops the popping:

```picture
 the call stack when open fails       what Python does

 +------------------------------+
 | first_line, line 2: open     |     line 2 is in no try: pop
 +------------------------------+
 | <module>, line 8: in a try   |     does an except line fit?
 +------------------------------+     yes: run its block, then
                                      go on after the try
```

At each frame Python asks one question: is the line this frame is waiting at inside a `try` block? If so, it tests the exception against each `except` line in turn, with the same test as `isinstance`. The first that fits wins, and the later ones are not looked at. So the order matters: put `except OSError` first in `firstline.py`, and the `FileNotFoundError` line can never run. Narrow kinds go first.

Two more parts may follow the `except` blocks:

```python
try:
    n = int(text)
except ValueError:
    print("not a number")
else:
    print("got", n)
finally:
    print("done with", text)
```

The `else` block runs only when the `try` block finished without an exception. It is the place for the work that depends on the step, without putting that work under guard. The `finally` block runs in every case, even while an exception that nothing here caught is passing through. `with` is a ready-made `finally` for closing a file.

An `except:` with no kind catches everything. The family picture shows what that includes: the `NameError` from a misspelt name, and `KeyboardInterrupt`, so that `Ctrl+C` no longer stops the loop it lands in. `except Exception:` spares `Ctrl+C` and still swallows every mistake in the code. A failure that is caught and not reported is the hardest kind of bug: the program is wrong and says nothing.

Why try at all, when you could ask first with `Path(name).exists()`? Because the answer can be out of date. Another process may remove the file between your question and your `open`. Trying and catching is one step, and it cannot be wrong about what happened.

Inside an `except` block, `raise` alone sends the same exception on its way again. Use it when you want to add a line of your own and still let the failure be seen.

## exercise
Work in `~/code/python`, with `pagelog.txt` from the example.

1. Predict the output, then run it as a file `abc.py`:

```python
try:
    print("a")
    n = int("x")
    print("b")
except ValueError:
    print("c")
print("d")
```

2. Write `safe.py` with a function `load(path)`. Inside a `try` it opens the file and returns its first line, stripped. If the file is not found, it returns `"missing"`. Under the function, print `load("pagelog.txt")` and `load("nothing.txt")`.
3. Find the bug before you run it. Someone changes `open(path)` to `open(pth)`, and `except FileNotFoundError:` to a bare `except:`. What do the two lines print now, and why? Then put the kind back, keep the typo, and predict again.
4. Predict, then change one thing in `firstline.py`: swap the two `except` blocks, so that `except OSError as e:` comes first. What does the line for `nothing.txt` say now? Put them back.
5. Predict what this loop prints: `for text in ["7", None, "x"]:` with a `try` that prints `int(text)` and an `except ValueError:` that prints `not a number`. Is `"x"` ever reached?

```hint
In step 3, ask which exception open(pth) raises before any file is
looked for. In step 4, the first line that fits wins. In step 5,
run python3 -c 'int(None)' and read the kind on the last line.
```

```answer
1. a, c, d, each on its own line. The line that prints b is
   skipped when int raises. d prints either way, because it comes
   after the whole try statement.

2. safe.py:

   def load(path):
       try:
           with open(path) as f:
               return f.readline().strip()
       except FileNotFoundError:
           return "missing"


   print(load("pagelog.txt"))
   print(load("nothing.txt"))

   220
   missing

3. Both lines print "missing", even for the file that exists. pth
   is a name that was never made, so open(pth) raises a NameError.
   The bare except catches it as if the file were missing, and the
   typo is hidden. With except FileNotFoundError back, the
   NameError fits no except line and goes through:

   NameError: name 'pth' is not defined. Did you mean: 'path'?

   The traceback points straight at the typo.

4. nothing.txt -> cannot read: [Errno 2] No such file or
   directory: 'nothing.txt'   (one line on the screen)

   A FileNotFoundError is a kind of OSError, so the first block
   fits and the second is never tried.

5. It prints 7, and then stops with a traceback that ends:

   TypeError: int() argument must be a string, a bytes-like object
   or a real number, not 'NoneType'   (one line on the screen)

   int(None) raises a TypeError, not a ValueError, so the except
   line does not fit and the exception climbs out of the loop. "x"
   is never reached. That is the right outcome: None in a list of
   texts is a mistake in the code, not bad data.
```

## quiz
```quiz
q: In Python, a `try` block has three lines and the second one raises a ValueError that an `except ValueError:` below catches. Which lines run, and where does the program go on afterwards?
a: The first line runs, the second raises, and the third is skipped. The `except` block runs, and then the program goes on after the whole `try` statement. It never returns to the line that failed or to the rest of the block.
```

```quiz
q: A Python loop reads a hundred lines and converts each with `int`. One `try` is put around the whole loop, with `except ValueError`. Line 10 is not a number. How many lines are converted, and what placement would convert 99?
a: Nine. The exception leaves the `try` block, and the block is the whole loop, so the remaining lines are never read. Put the `try` inside the loop, around the one conversion, and only the bad line is skipped.
```

```quiz
q: Why is a bare `except:` in Python dangerous, compared with `except FileNotFoundError:`?
a: It catches every exception, so a mistake in the code, such as the NameError from a misspelt name, is treated like the failure you expected and never shows its traceback. It even catches the KeyboardInterrupt from Ctrl+C. Name the kind you expect and let the rest through.
```

```quiz
q: A Python `try` has `except OSError:` first and `except FileNotFoundError:` second. A file is missing. Which block runs, and why?
a: The `OSError` block. The `except` lines are tested from top to bottom and the first that fits wins, and a `FileNotFoundError` is a kind of `OSError`. The narrower kind must stand first.
```

```quiz
q: A Python function three calls deep raises an exception, and only the top level has a `try` with a fitting `except`. What happens to the three functions?
a: All three are ended at once, each at the line where it was waiting, with no return value; their frames are popped from the call stack. The `except` block at the top runs, and the program goes on from there.
```

```quiz
q: In Python, why is it safer to open a file inside a `try` and catch `FileNotFoundError` than to ask first whether the file exists?
a: The answer to the question can be out of date by the time the file is opened: another process may remove the file in between. Opening and catching is a single step, so it reports what really happened.
```

## mistakes
- A bare `except:`. It hides every mistake, typos included, and the program quietly does the wrong thing. Name the kind: `except FileNotFoundError:`.
- One `try` around a whole program or a whole loop. The first failure throws away all the rest of the block, and you cannot tell which step broke. Guard the one step that can fail.
- Expecting the lines after the failing one in the `try` block to run. They are skipped. What must happen either way goes after the `try` statement or in `finally`.
- An `except` block that does nothing. The failure is gone and nobody knows it happened. At least print what was skipped and why.
- Putting a wide kind above a narrow one. `except OSError` before `except FileNotFoundError` makes the second one dead. Narrow kinds first.

## recap
- A `try` stops an exception on its way up the stack, if one of its `except` lines names the exception's kind or its family.
- When a line in the `try` block raises, the rest of the block is skipped, the first fitting `except` block runs, and the program goes on after the whole statement.
- An exception that fits no `except` line climbs on as if the `try` were not there.
- Catch little: one step inside, one named kind, and let mistakes in the code keep their traceback.
- `else` runs after a clean `try` block, and `finally` runs whatever happened.

## next
Next: a small tool built one piece at a time, where a missing file is caught at the edge of the program and turned into one clear line.
