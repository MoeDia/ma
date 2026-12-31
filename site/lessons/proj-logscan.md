---
id: proj-logscan
title: Project: the log scanner
part: programming
order: 420
minutes: 35
needs: [debugging-method]
---
## idea
This project joins the last five lessons in one small program: a dataclass, a generator, type hints, an exception that is raised in one place and caught in another, and the method for the moment a number looks wrong.

A backup program writes one line to a log for each run, such as `ok 120 MB`. Some lines are broken. The scanner reads the log, adds up the megabytes, and reports every line it could not read. That last part is the heart of it. A scanner that skips bad lines quietly gives a total that looks right and is not. So the rule of the project is: every line ends up either in the total or in a list of bad lines that is shown.

The program has three parts, and each has one job.

- `size(line)` knows the shape of one line. It returns the megabytes as an `int`, or raises `ValueError` when the line does not fit. It knows nothing about files.
- `entries(path)` is a generator. It walks the file one line at a time, asks `size`, catches the error, and yields one `Entry` for every line, good or bad.
- The loop at the bottom knows the report. It adds, collects the bad entries, and prints.

An `Entry` holds the line's number, its text, and `mb`, which is hinted `int | None`: the size, or `None` for a line that had none. The checker will then insist that the loop asks before it adds.

One piece of writing is new. A generator is hinted by what it yields:

```term Iterator
the hint for something that hands out values one at a time. A generator that yields entries is hinted `-> Iterator[Entry]`. The name is imported with `from collections.abc import Iterator`.
```

Build it in pieces, as before. Run after each piece, and run `pyright scan.py` as well: it is a second pair of eyes that costs one command.

## example
The first piece, tried alone at its edges. In `~/code/python`, start `scan.py`:

```python
def size(line: str) -> int:
    words = line.split()
    if len(words) != 3 or words[2] != "MB":
        raise ValueError(line)
    return int(words[1])


tries = ["ok 120 MB", "failed", "failed 7 times", "ok 80 mb", "ok -5 MB"]
for line in tries:
    try:
        print(size(line))
    except ValueError as e:
        print("bad:", e)
```

Guess the five lines of output, the last one above all. Then:

```bash
python3 scan.py
```

```output
120
bad: failed
bad: failed 7 times
bad: ok 80 mb
-5
```

A good line has exactly three words, and the third is `MB`. `failed` has one word. `failed 7 times` has three, and a number in the middle, but its last word is wrong: a number alone does not make a size. `ok 80 mb` fails for the same reason, since `"mb"` and `"MB"` are different strings.

The last line is the surprise. `ok -5 MB` passes, and a backup of minus five megabytes goes into the total. Nothing in `size` forbids it: `int("-5")` is a number. A function accepts everything that its rules do not refuse, so a rule you did not write is not there. One more `if` would close this gap. First you have to see it, and you see it by trying the edges on purpose.

## deeper
Follow the lines of the log through the finished program:

```picture
 backup.log      entries(path)                       the loop

 ok 120 MB  -->  size gives 120     --> Entry(1, .., 120)   --> total
 ok 80 MB   -->  size gives 80      --> Entry(2, .., 80)    --> total
 failed     -->  size raises,       --> Entry(3, .., None)  --> bad
                 caught: mb = None
 ok 50 MB   -->  size gives 50      --> Entry(4, .., 50)    --> total
 ok 250 MB  -->  size gives 250     --> Entry(5, .., 250)   --> total
```

Each idea of the last lessons has a place in it.

The generator makes it a stream. Only one line of the file is in memory at a time, so the log may be a few lines or a few million. The reading and the adding take turns, as the lesson on generators showed.

The exception travels from the place that knows what is wrong to the place that knows what to do. `size` can tell that a line is broken, and cannot know whether that should end the run. `entries` knows that a broken line is normal in a log, so it catches the `ValueError`, and only that one. A typo in your own code still stops the program with its traceback.

Why does `size` raise while `Entry` uses `None`? Both say "no value". A raised error cannot be ignored by accident, which suits a function that may be called from anywhere. `None` in a field is quiet, which suits a stream that must go on, and it is safe here because of the hint. With `mb: int | None`, pyright refuses `total += entry.mb` until the loop has tested for `None`.

The dataclass gives each line a shape with names. `entry.number` reads better than `entry[0]`, and `print(entry)` shows all three fields while you build.

Last, the rule from the idea can be checked by counting: the lines in the total, plus the lines in `bad`, make the number of lines in the file. A report that shows both leaves nothing out.

## exercise
Work in `~/code/python`. Make the log first:

```bash
printf 'ok 120 MB\nok 80 MB\nfailed\nok 50 MB\nok 250 MB\n' > backup.log
```

1. Piece 1. Write `size` in `scan.py` and try it as in the example. Then remove the trial lines under it.
2. Piece 2. At the top, import `Iterator` from `collections.abc` and `dataclass` from `dataclasses`. Above `size`, write the dataclass `Entry` with `number: int`, `text: str` and `mb: int | None`. Under `size`, write the generator `entries(path: str) -> Iterator[Entry]`. It opens the file and loops with `enumerate(f, 1)`. For each line it tries `size(line)`; on `ValueError` the size is `None`. It yields an `Entry` with the number, the stripped line and the size. Try it: loop over `entries("backup.log")` and print each entry.
3. Piece 3. Replace the trial loop. Start `total = 0` and `bad = []`. Loop over the entries with the one line `total += entry.mb` as the block. Before you run anything, predict what `pyright scan.py` says. Then run it.
4. Piece 4. Repair the loop: an entry without a size goes into `bad`, any other is added. After the loop print `total 500 MB`, then `bad 1`, then one line for each bad entry with its number and its text. Run pyright and the program.
5. Predict: in `backup.log`, change `failed` to `failed 7 times`. What does the report say now?
6. Now use the method. Put the log back with the `printf` line, then add a line with `printf 'ok 1,200 MB\n' >> backup.log`. Work out the total you expect. Run the scanner. Measure the gap, find the smallest case, make one change, and run again.

```hint
In entries, the try and the except are inside the for, around the
one call of size. The yield comes after them, at the indent of the
try. In the loop at the bottom, test with: if entry.mb is None. For
step 6, the smallest case is one call: size("ok 1,200 MB"). Put it
in a print at the end of the file and read the last line of the
traceback.
```

```answer
2. Each entry prints like Entry(number=3, text='failed', mb=None).

3. pyright reports the line:
   Operator "+=" not supported for types "int" and "int | None"
   The program would stop at line 3 of the log with a TypeError.
   The checker said so before any line of the log was read.

4. scan.py:

   from collections.abc import Iterator
   from dataclasses import dataclass


   @dataclass
   class Entry:
       number: int
       text: str
       mb: int | None


   def size(line: str) -> int:
       words = line.split()
       if len(words) != 3 or words[2] != "MB":
           raise ValueError(line)
       return int(words[1])


   def entries(path: str) -> Iterator[Entry]:
       with open(path) as f:
           for number, line in enumerate(f, 1):
               try:
                   mb = size(line)
               except ValueError:
                   mb = None
               yield Entry(number, line.strip(), mb)


   total = 0
   bad = []
   for entry in entries("backup.log"):
       if entry.mb is None:
           bad.append(entry)
       else:
           total += entry.mb

   print("total", total, "MB")
   print("bad", len(bad))
   for entry in bad:
       print(f"  line {entry.number}: {entry.text!r}")

   total 500 MB
   bad 1
     line 3: 'failed'

   pyright: 0 errors.

5. The same total and count, with line 3: 'failed 7 times'. The 7
   is not taken for a size, because the third word is not MB.

6. Expected: 500 + 1200 = 1700. The scanner prints

   total 500 MB
   bad 2
     line 3: 'failed'
     line 6: 'ok 1,200 MB'

   The gap is 1200, exactly the new line, and the report shows that
   line under bad. Nothing was lost quietly. The smallest case,
   print(size("ok 1,200 MB")) at the end of the file, ends in
   ValueError: invalid literal for int() with base 10: '1,200'
   The guess: int cannot read the comma. The one change, in size:

       return int(words[1].replace(",", ""))

   Now: total 1700 MB, bad 1. Remove the trial print, and put the
   log back with the first printf.
```

## quiz
```quiz
q: A Python function `size(line)` raises `ValueError` for a broken line, and the loop that calls it catches the error and counts the line as bad. Why not let `size` return 0 for a broken line?
a: A 0 would be added to the total like any size, and the broken line would vanish without a trace. An exception cannot be mistaken for a value: the caller must decide what a broken line means, and here it records the line so the report can show it.
```

```quiz
q: A Python generator reads a log file and has a `try` around the one call that may fail, inside its `for` loop. What would change if the `try` were around the whole `for` loop?
a: The first broken line would raise out of the loop, the `except` would run once, and the lines after it would never be read. With the `try` inside the loop, only that one line's step is skipped and the loop goes on to the next line.
```

```quiz
q: In Python, a dataclass field is hinted `mb: int | None`, and a loop says `total += entry.mb`. What does a type checker report, and what makes it accept the line?
a: It reports that `+=` is not supported for `int` and `None`, because `mb` may be `None` on some entry. Testing first, with `if entry.mb is None:` and the adding in the `else` block, satisfies it: there the checker knows `mb` is an `int`.
```

```quiz
q: A function that reads the megabytes from a log line accepts the line `ok -5 MB` and returns -5. The code has no mistake in it. What is wrong, and how is such a gap found?
a: No rule in the function refuses a negative size, and a function accepts whatever its rules do not refuse. The gap is found by trying edge cases on purpose, such as a negative number, an empty line and a wrong unit, before trusting the function with real data.
```

```quiz
q: A report of a log scanner shows a total and also lists every line it could not read. Why is the list worth printing when the total is what was asked for?
a: Without it a wrong total cannot be told from a right one. A line that was skipped leaves a gap in the total exactly as large as its value, and the list shows at once which line that was. Every line should end up in the total or in the list.
```

## mistakes
- Catching every error with a bare `except:`. A typo in your own code is then counted as a bad line, and the report is quietly wrong. Name `ValueError`.
- Skipping bad lines without recording them. The total is too small and nothing says so. Count them and show them.
- Printing inside `size` or `entries`. The functions can then be used for nothing else, and the output cannot be arranged. Let them return and yield; print in one place.
- Putting the `try` around the whole `for` loop. The first bad line ends the loop, and the lines after it are never read. Put it inside the loop, around the one call of `size`.
- Walking `entries(...)` twice to get the total and then the bad lines. The second walk needs a new call, and the file is read again. One loop can collect both.

## recap
- Give each part one job: a function that knows one line, a generator that knows the file, a loop that knows the report.
- Raise where the problem is known; catch where there is something sensible to do about it.
- A value that may be missing is hinted `X | None`, and the checker then makes every user ask first.
- A scanner accounts for every line: in the total, or in a list that is shown.
- Try each piece at its edges before the next piece is built on it.

## next
Next: regular expressions. `size` found the number by cutting the line at spaces, which works while every line has the same three words; a pattern describes the shape of a line directly.
