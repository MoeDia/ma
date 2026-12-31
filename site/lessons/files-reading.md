---
id: files-reading
title: Reading a file
part: programming
order: 310
minutes: 24
needs: [loops, scope]
---
## idea
Every list and dictionary you have made so far lived in the memory of one running program, and was gone when the program ended. Data that is there before a program starts, and still there after it ends, lives in a file. Almost every useful program begins by reading one.

To the system a file is a row of bytes with a name. In a text file the bytes stand for characters, and one special character ends each line.

```term newline
the character that ends a line in a text file. It shows as nothing on the screen, and is written \n inside a Python string.
```

A program does not get at a file by its name alone. It asks the system to open it, and gets back a connection to work through.

```term file object
what open("books.txt") gives back: not the text of the file, but a connection to it, which remembers how far it has read.
```

```term with
`with open(NAME) as f:` opens the file, calls the file object f for the lines of its block, and closes the file when the block ends, however it ends.
```

There are three ways to read through `f`. A `for` loop over it gives one line each turn. `f.read()` gives everything that is left, as one string. `f.readline()` gives the next line alone.

Each line comes with its newline still on the end. `print` adds a newline of its own, so printing a line as it is leaves an empty line after it. `line.strip()` gives the line without spaces and newlines at its two ends. To see what a string really holds, print `repr(line)`: it shows the quotes and writes the hidden characters out, as in `'Kokoro\n'`.

The name you give to `open` is a path. A relative one such as `books.txt` starts from the working folder: the folder you ran the program from, not the folder the program's file is in.

One more helper is useful with lines. `enumerate(f, 1)` gives each line together with a count that starts at 1, as a pair, and `for number, line in enumerate(f, 1):` unpacks the pair.

## example
In `~/code/python`, make a file of three books. `printf` writes the text, with a newline for each `\n`, and `>` sends it into the file:

```bash
cd ~/code/python
printf 'Kokoro\nSnow Country\nThe Hobbit\n' > books.txt
```

Write `show.py`:

```python
with open("books.txt") as f:
    for line in f:
        print(line.strip())
```

```bash
python3 show.py
```

```output
Kokoro
Snow Country
The Hobbit
```

The `with` line opened the file. The loop asked `f` for a line three times, and the fourth time there was none, so the loop ended. The block ended with it, and the file was closed.

Now the case that surprises. Write `twice.py`, which reads the whole file two times, and guess both lines of output:

```python
with open("books.txt") as f:
    first = f.read()
    second = f.read()
print(repr(first))
print(repr(second))
```

```output
'Kokoro\nSnow Country\nThe Hobbit\n'
''
```

The first `read` gave the whole file as one string, newlines and all. The second gave an empty string. The file did not change, and nothing went wrong. The file object remembers how far it has read, and after the first `read` it stood at the end. "Everything that is left" was nothing.

## deeper
A file object keeps a position: the number of bytes it has passed. Every read starts there and moves it forward.

```picture
 books.txt: 31 bytes

 K o k o r o \n S n o w _ C o u n t r y \n T h e _ H o b b i t \n
 ^             ^                         ^                       ^
 0             7                         20                      31
 after open    after one line            after two lines         the end
```

(The `_` marks stand for spaces.) A `for` loop is a row of `readline` calls: each takes the text from the position up to and with the next newline. At position 31 there is nothing left, so `read()` gives `''` and a loop makes no turns. That explains `twice.py`, and it predicts another case: a loop over `f` that comes after `f.read()` in the same block does nothing. To read a file a second time, open it a second time.

The two ways of reading differ in what they hold in memory. `f.read()` holds the whole file at once, which is fine for small files. The loop holds one line at a time, so it can work through a file larger than the PC's memory.

Why close a file at all? An open file is something the kernel keeps for your process, and a process may hold only a limited number. The `with` block gives it back at a known moment, even when a line inside the block fails. After the block the name `f` still exists, but `f.read()` stops with `ValueError: I/O operation on closed file.`

Between the bytes and your string there is one more step. `open` turns bytes into characters by a rule called an encoding. On this PC the rule is UTF-8, in which a plain letter is one byte and a letter such as `é` is two. So the length of the string can be smaller than the size `ls -l` shows for the file.

The working folder belongs to the process, as the lesson on how a command runs said: Python gets a copy of the shell's when it starts. `open("books.txt")` hands the name to the kernel, and the kernel starts from that folder. The same program run from another folder asks for another file. When the kernel cannot do it, the last line of the traceback says why: `FileNotFoundError`, `PermissionError`, or `IsADirectoryError` for a name that is a folder.

## exercise
Work in `~/code/python`.

1. Predict first: in `show.py`, `print(line.strip())` becomes `print(line)`. What do you see, line by line? Try it, then put `strip()` back.
2. Make a file with `printf 'one\ntwo\nthree\n' > notes.txt`. Write `read.py`: open `notes.txt`, loop over `enumerate(f, 1)`, and print the number and the stripped line. Predict the three lines, then run it.
3. Predict, then change one thing: add `print(repr(f.read()))` after the loop, inside the `with` block. What does it print, and why?
4. Write `longest.py`. Read `books.txt` line by line and keep two running values: how many titles there are, and the longest title so far. After the block, print both.
5. Predict: you type `cd ~` and run `python3 code/python/read.py`. The program has not changed. What is the last line on the screen, and why? Go back with `cd ~/code/python`.

```hint
For step 3, ask where the position stands when the loop has ended.
For step 4, start with count = 0 and longest = "" before the with
line, and compare len(title) with len(longest) inside the loop.
For step 5, ask which folder the name notes.txt starts from.
```

```answer
1. Each title is followed by an empty line. The line ends with its
   own newline, and print adds another.

2. read.py:

   with open("notes.txt") as f:
       for number, line in enumerate(f, 1):
           print(number, line.strip())

   1 one
   2 two
   3 three

3. It prints '' after the three lines. The loop read to the end of
   the file, so the position is at the end and nothing is left.

4. longest.py:

   count = 0
   longest = ""
   with open("books.txt") as f:
       for line in f:
           title = line.strip()
           count += 1
           if len(title) > len(longest):
               longest = title
   print(count, "titles")
   print("longest:", longest)

   3 titles
   longest: Snow Country

   Without strip() every length would count the newline too. The
   two names made before the block are still there after it: only
   the file is closed.

5. FileNotFoundError: [Errno 2] No such file or directory: 'notes.txt'
   The relative name starts from the working folder, which is now
   your home, and there is no notes.txt there. The folder that
   read.py is in plays no part.
```

## quiz
```quiz
q: A Python program opens a text file and calls `f.read()` twice in a row. What does the second call give, and why?
a: An empty string. A file object remembers its position in the file. The first `read` took everything and left the position at the end, so nothing is left for the second. Open the file again to read it again.
```

```quiz
q: A Python loop `for line in f:` prints each line of a file with `print(line)`, and an empty line appears after each one. Where does it come from?
a: Each line still ends with its newline character, and `print` adds one more. `print(line.strip())` removes the line's own newline first.
```

```quiz
q: A Python program says `open("notes.txt")`. It works when run inside its folder and stops with FileNotFoundError when run from another folder. Why?
a: A relative path starts from the working folder of the process, which is the folder the program was started from. The folder that holds the program's file plays no part. From elsewhere, the name points at a file that is not there.
```

```quiz
q: In Python, what does `with open("a.txt") as f:` do that a plain `f = open("a.txt")` does not?
a: It closes the file when its block ends, at a known moment, even when a line in the block fails with an error. With a plain `open` the file stays open until it is closed by hand or the program ends.
```

```quiz
q: A text file is too large to fit in the PC's memory. Which way of reading it in Python still works, a loop over the file object or `f.read()`, and why?
a: The loop. It takes one line at a time and holds only that line, so memory use stays small. `f.read()` builds one string from the whole file and needs room for all of it.
```

```quiz
q: In Python, what does `open("books.txt")` return: the text of the file?
a: No. It returns a file object, a connection to the file that keeps a position. The text comes only when you read through it, with a loop, `read()` or `readline()`.
```

## mistakes
- Printing a line without `strip()`. An empty line follows each one, because the line has its own newline. Strip it first.
- Reading the same file object twice. The second read finds the position at the end and gives nothing. Keep the first result in a name, or open the file again.
- Running the program from another folder. A relative name is looked for in the working folder, and the program stops with FileNotFoundError. `cd` to the file's folder first; a later lesson builds paths that work from anywhere.
- Using `f` after its `with` block. The file is closed, and Python stops with a ValueError. Do the reading inside the block, and keep what you need in other names.
- Calling `f.read()` on a huge file. The whole content must fit in memory. Loop over the lines instead.

## recap
- `open` gives a file object: a connection with a position, not the text.
- A loop over the file object gives one line a turn, each with its newline; `read()` gives all that is left.
- Every read moves the position forward, and at the end there is nothing more to read.
- `with` closes the file when its block ends, however it ends.
- A relative path starts from the working folder of the running program.

## next
Next: writing a file, so that what a program works out is still there after it ends.
