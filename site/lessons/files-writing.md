---
id: files-writing
title: Writing something down
part: programming
order: 320
minutes: 24
needs: [files-reading]
---
## idea
A program that only reads leaves nothing behind. What it worked out is in its memory, and the memory is given back when it ends. To keep a result, the program writes it into a file. A file outlives the program: one program writes it today, and another, or the same one, reads it tomorrow.

Writing uses the same `open`, with a second argument that says what you mean to do.

```term mode
the second argument of open. "r" reads, and is what you get when you give none. "w" writes a new file, and empties the file first if it is there. "a" adds at the end and keeps what is there. "x" makes a new file and refuses if one is there.
```

`"w"` empties the file at the moment of opening, before you have written a letter, and asks nothing. So open with `"w"` only a file you mean to replace. `"w"`, `"a"` and `"x"` all make the file when it is not there.

```term write
f.write(TEXT) puts exactly the characters of TEXT into the file, after what was written before. It adds nothing, not even a newline, and it takes only a string.
```

So every line you write ends with your own `\n`, or the lines run together. A number must be turned into text first, with an f-string or `str(n)`.

`print` can do the same work with its own habits. `print("Emma", 1815, file=f)` writes into the file what it would have shown on the screen: the values as text, a space between them, a newline at the end.

The text you write does not go to the disk at once.

```term buffer
a piece of memory where written text waits, so that it can be handed on in a few large pieces instead of many small ones.
```

Closing the file empties the buffer. That is why the `with` block matters even more for writing than for reading: the end of the block is the moment your text is really in the file.

## example
A reading log: one book written, one added, and the file read back. In `~/code/python`, write `readlog.py`:

```python
with open("read.txt", "w") as f:
    f.write("Kokoro\n")

with open("read.txt", "a") as f:
    f.write("Snow Country\n")

with open("read.txt") as f:
    for line in f:
        print(line.strip())
```

```bash
python3 readlog.py
```

```output
Kokoro
Snow Country
```

The first block made `read.txt` and wrote one line. The second opened it to add, so Kokoro stayed. The third read it back. Run the program again and the output is the same two lines, not four: the `"w"` at the top empties the file on every run.

Now the case that surprises. Write `draft.py`. It writes a line and then reads the file back two times, once before the file is closed and once after. Guess the two lines of output:

```python
f = open("draft.txt", "w")
f.write("Kokoro\n")
with open("draft.txt") as g:
    print(repr(g.read()))
f.close()
with open("draft.txt") as g:
    print(repr(g.read()))
```

```output
''
'Kokoro\n'
```

After the `write` the file was still empty. The seven characters sat in the buffer, inside the program. `f.close()` emptied the buffer into the file, and the second read found them. This program opens without `with` only to make that moment visible.

## deeper
A written line passes through three places:

```picture
 f.write("Kokoro\n")
        |
        v
 Python's buffer        in your program's memory;
        |               emptied when full, on f.flush(), and on close
        v
 the kernel's cache     in the PC's memory; every program that
        |               reads the file sees the text from here on
        v
 the disk               written a little later; survives a power cut
```

Each trip from a program to the kernel has a cost, so Python saves text up and makes one trip for many writes. In this Python the buffer holds about 128 KB. A loop that writes a million short lines makes a trip only when the buffer is full: about a hundred trips, not a million.

The cost is the gap that `draft.py` showed. Text in the buffer is nowhere but in your program. If the program is killed there, that text is lost. A normal end is safe: Python closes open files as it leaves, and `with` closes them sooner, at a moment you can point to. `f.flush()` empties the buffer without closing, for a log that others should be able to read while the program still runs.

The second step is the one the lesson on USB drives described. The kernel writes its cache to the disk a little later, which is why a drive is ejected before it is pulled out.

`"w"` empties the file when it is opened, not when the first write comes. `open("squares.txt", "w")` followed by nothing leaves a file of 0 bytes. Two rules follow. Never open with `"w"` a file you still need to read: read it first, close it, then write. And a program that stops half way through a `"w"` block leaves half a file, with the old content already gone. Careful programs write a new file beside the old one and rename it over the old one when it is complete.

A text file holds characters and nothing else. The number 25 goes in as the two characters `2` and `5`, and comes back as the string `"25"`, as with `input`. Lists and dictionaries have no form in a file at all until you choose one. The next lesson is about two forms that everybody has agreed on.

## exercise
Work in `~/code/python`.

1. Predict first: after two runs of `readlog.py`, you change the `"w"` in its first line to `"a"` and run it once more. How many lines does it print? Try it, then put the `"w"` back.
2. Write `save.py`. Open `squares.txt` with `"w"` and, for `n` in `range(1, 6)`, write `n` and its square on one line, with an f-string. After that block, open the file again and print `f.read()`. Predict what you see, to the last line.
3. Predict, then change one thing: leave the `\n` out of the write. What does `cat squares.txt` show? Put it back.
4. Write `finished.py`: two lines that add `Walden 1854` to the end of `finished.txt`, using `print` with `file=f`. Run it three times and look with `cat finished.txt`. Then predict what the fourth run does when the mode is `"x"`.
5. Predict what happens with `f.write(25)`, and how to write the number.

```hint
In step 1, count what is in the file before the run: nothing is
emptied any more. In step 2, read() keeps the last newline and print
adds one. A mode that adds is "a". write takes only strings.
```

```answer
1. Four lines: Kokoro, Snow Country, Kokoro, Snow Country. The file
   held two lines, and with "a" in both blocks nothing empties it.

2. save.py:

   with open("squares.txt", "w") as f:
       for n in range(1, 6):
           f.write(f"{n} {n * n}\n")

   with open("squares.txt") as f:
       print(f.read())

   Five lines, 1 1 to 5 25, and then one empty line: read() gives
   the text with its last newline, and print adds another.

3. One line with no newline at its end: 1 12 43 94 165 25
   write adds nothing, so "1 1", "2 4", "3 9" and the rest run
   together.

4. finished.py:

   with open("finished.txt", "a") as f:
       print("Walden", 1854, file=f)

   After three runs the file holds the line Walden 1854 three times.
   With "x" the fourth run stops with
   FileExistsError: [Errno 17] File exists: 'finished.txt'
   and the file is not touched.

5. TypeError: write() argument must be str, not int
   Write f.write(str(25)) or f.write(f"{25}\n"), or use
   print(25, file=f), which turns values into text itself.
```

## quiz
```quiz
q: In Python, what does `open("log.txt", "w")` do to a `log.txt` that already holds text, and when?
a: It empties the file at once, at the moment of opening, before anything is written. To keep the old text and add to it, open with "a".
```

```quiz
q: A Python program writes a line with `f.write(...)` and, before closing `f`, another program reads the file and finds it empty. Why?
a: Written text first waits in a buffer in the writing program's memory. It reaches the file when the buffer is full, on `f.flush()`, or when the file is closed, for example at the end of a `with` block.
```

```quiz
q: A Python loop calls `f.write(word)` for the words "tea", "milk" and "juice". What does the file hold, and what was forgotten?
a: `teamilkjuice`, on one line. `write` puts exactly the given characters and adds nothing. Each write needs its own "\n" at the end to make separate lines.
```

```quiz
q: Why does Python keep written text in a buffer instead of sending each write straight to the file?
a: Every hand-over to the kernel has a cost. Saving text up and passing it on in a few large pieces makes many small writes far faster. The price is that text in the buffer is not yet in the file.
```

```quiz
q: In Python, how do the modes "w", "a" and "x" of `open` differ when the file is already there?
a: "w" empties it and writes from the start. "a" keeps it and adds at the end. "x" refuses to open it and stops with FileExistsError, so nothing can be overwritten by accident.
```

```quiz
q: A Python program must change one line of a file. It opens the file with "w" and then tries to read the old lines from it. What goes wrong, and what is the right order?
a: The "w" emptied the file at the open, so there is nothing left to read. Read the whole file first and close it, change the lines in memory, and only then open with "w" and write them all.
```

## mistakes
- Opening with `"w"` to add to a file. The old lines are gone at the open. Use `"a"`.
- Leaving out `\n`. `write` adds nothing, so the lines run together into one. End each line with `\n`, or use `print(..., file=f)`.
- Handing `write` a number. Python stops with a TypeError, because a file holds text. Use an f-string or `str()`.
- Looking at a file while its writing block is still open. Part of the text may still be in the buffer. Close the block first, or call `f.flush()`.
- Opening a file without `with` and forgetting to close it. The text reaches the file only when the buffer is emptied. Use `with`, so that the moment is known.

## recap
- `open(name, mode)`: `"w"` replaces, `"a"` adds, `"x"` only makes new; `"w"` empties the file at the open.
- `write` puts exactly your string, so you write the `\n`; `print(..., file=f)` adds it for you.
- Written text waits in a buffer and is in the file for certain only after the file is closed.
- A text file holds characters only: numbers go in as text and come back as text.

## next
Next: JSON and CSV, two agreed forms for writing lists, dictionaries and tables into a file so that any program can read them back.
