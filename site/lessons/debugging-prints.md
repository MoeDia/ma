---
id: debugging-prints
title: Make the program say what it does
part: programming
order: 440
minutes: 25
needs: [debugging-method]
---
## idea
The method says to halve: look at a value in the middle of the program and see whether it is still right. A program does not show its middle. It shows what its own prints say, which is the end. To look at the middle you add a print of your own for the length of the hunt.

```term debug print
a print added only to see a value at one moment of a run, while a bug is being hunted. It is taken out when the bug is found.
```

Such a print has three decisions in it: where it stands, what it shows, and how it shows it.

Where. Put it at the border between what you know to be right and what you saw to be wrong. Inside a loop it speaks once a turn, and its lines are the trace of the lesson on stepping through a loop. After the loop it speaks once, with the end result, and hides the turn where things turned. As the first line of a function it shows what the function received. Before the `return` it shows what goes back.

What. Name every value. A bare `220` on a line could be anything, and `total=220` can be one thing only. An f-string does the naming for you.

```term f"{total=}"
an f-string with `=` after a name writes the name, an `=`, and the value: `total=220`. It works on a whole expression too: `f"{n * 2 = }"` writes `n * 2 = 10` when `n` is 5.
```

How. The `=` form writes the value as `repr` does: a string with its quotes, a newline as `\n`. That is the larger half of its worth. A plain `print` writes what is meant for the people who use a program, and for them the number 10 and the string `"10"` look alike. A bug often sits exactly in that difference. `f"{x=}"` writes `x=10` for the one and `x='10'` for the other.

When the bug is found, the debug prints have done their work. Take them out, or the program's real output drowns in them.

## example
In `~/code/python`, three books are added up, and the program prints 310 where 626 is expected. Write `sumup.py` with one debug print inside the loop:

```python
total = 0
for n in [220, 96, 310]:
    total = n
    print(f"{n=} {total=}")
print(total)
```

```bash
python3 sumup.py
```

```output
n=220 total=220
n=96 total=96
n=310 total=310
310
```

Read it as a table, one row for each turn. The first row is right. In the second, `total` should hold 316 and holds 96: that is the first wrong row, and the place to look. `total` always equals `n`. The old total is thrown away on every turn. The line must be `total = total + n`.

Now the case that surprises. Make a file of page counts, and a program that should print the largest:

```bash
printf '220\n96\n310\n' > pages.txt
```

Write `most.py`. `f.readlines()` gives the lines of the file as a list:

```python
with open("pages.txt") as f:
    pages = f.readlines()
most = max(pages)
print("most pages:", most)
```

```output
most pages: 96
```

You expected 310. The output shows a 96 that looks like a number, and on your screen an empty line follows it. Add two debug prints, `print(f"{pages=}")` after line 2 and `print(f"{most=}")` after line 3, and run it again:

```output
pages=['220\n', '96\n', '310\n']
most='96\n'
most pages: 96
```

The quotes say it: these are strings, each with its newline, and no numbers were ever read. `max` compared strings, and strings are compared character by character, so `'96\n'` wins because `'9'` comes after `'3'` and `'2'`. The plain print had hidden both facts. It wrote the string without its quotes, and it wrote the newline as an empty line. The repair is to make numbers when reading: `pages = [int(line) for line in f]`.

## deeper
Where the two ways of writing come from: `print(x)` asks the object for its `__str__`, and the `=` form asks for its `__repr__`, the two special methods of the lesson on objects that behave. For numbers the two agree. For strings they do not. A dataclass shows all its fields in both. A plain class of your own shows only its kind and an address, which is one more reason to give your classes a `__repr__`.

A debug print is the safest experiment there is, because it changes nothing in the program. One kind of value is the exception. An iterator can be looked at only by using it:

```picture
 g = numbers()         g = numbers()
 for n in g:           print(list(g))      <- the look uses g up
     total += n        for n in g:
                           total += n      <- no turns: total stays 0
 total is 10
```

The print on the right makes a bug of its own. To look at the values of a generator, print each one inside the loop that uses them. The same holds for an open file: a `print(f.read())` leaves nothing for the code after it.

A program's output may be going into a file or into a pipe, and debug prints would go with it. Send them to the other channel, the one for errors, which the lesson on tracebacks showed:

```python
import sys

print(f"{total=}", file=sys.stderr)
```

Run with `python3 sumup.py > out.txt`, such a print still shows on the screen, and the file holds only the real output.

In a loop of a million turns, a print on every turn is a flood. Give it a condition that describes the wrong state, such as `if total < 0:` when a total should never be negative. Then the first line it writes is the turn where things went wrong.

The limit of a debug print is that you must know the question before the run. Every new question costs an edit and another run. The debugger, two lessons on, stops the program and lets you ask as you go.

## exercise
Work in `~/code/python`.

1. Predict first: what does `python3 -c 'pages = "96"; print(pages); print(f"{pages=}")'` write?
2. Type the first example into `sumup.py` and run it. Name the first wrong row. Repair the line, take the debug print out, and run again.
3. This program should count colours. It prints `{'red': 3, 'blue': 2, 'green': 2}` for two reds, one blue and one green. Add `print(f"{word=} {counts=}")` under the counting line, at the same indent. Predict its first line, then run it. At which word does the first count go wrong, and why?

```python
counts = {}
for word in ["red", "blue", "red", "green"]:
    counts[word] = counts.get(word, 1) + 1
print(counts)
```

4. Make a list of drinks with `printf 'tea\nmilk\njuice\n' > drinks.txt`. Write `has.py`: it opens the file, loops over the lines, and prints `milk is on the list` when a line `== "milk"`. Run it: it prints nothing. Add a debug print as the first line of the loop. Predict what `print(line)` would show there and what `print(f"{line=}")` shows. Use the second, and repair the program.

```hint
In sumup.py, does total ever hold two books at once? In the colour
program, read the very first line the debug print writes: a new
word should start at 1. In has.py, a line read from a file keeps
its newline, and a plain print cannot show you one.
```

```answer
1. 96, then pages='96'. The plain print hides the quotes.

2. The second row: total=96 where 316 is right. Fixed:

   total = 0
   for n in [220, 96, 310]:
       total = total + n
   print(total)

   626

3. The first line is word='red' counts={'red': 2}. It is wrong at
   once: one red was seen and the count says 2. A new word gets 1
   from get(word, 1), and then 1 more. The default must be 0:
   counts[word] = counts.get(word, 0) + 1

4. print(line) would show tea, milk and juice, each followed by an
   empty line, and milk would look right. The = form shows

   line='tea\n'
   line='milk\n'
   line='juice\n'

   'milk\n' is not equal to 'milk'. Repaired:

   with open("drinks.txt") as f:
       for line in f:
           if line.strip() == "milk":
               print("milk is on the list")
```

## quiz
```quiz
q: In Python, `x = "10"`. What do `print(x)` and `print(f"{x=}")` write, and why does the difference matter when hunting a bug?
a: `10` and `x='10'`. The plain print writes a string without its quotes, so it looks like the number 10. The `=` form writes the value as `repr` does, and the quotes show that it is a string, which is often the bug itself.
```

```quiz
q: A Python loop adds up a list and the final total is wrong. Why is a debug print inside the loop more use than one after it?
a: Inside the loop it writes one line for each turn, and the first wrong line names the turn where the value went wrong. A print after the loop shows only the end result, which you knew was wrong already.
```

```quiz
q: A Python program reads the lines `220`, `96` and `310` from a file with `readlines()` and prints `max` of them. It prints 96. Why?
a: The lines are strings, `'220\n'`, `'96\n'` and `'310\n'`, and strings are compared character by character. `'9'` comes after `'2'` and `'3'`, so `'96\n'` is the largest. Converting each line with `int` first gives 310.
```

```quiz
q: To see what a Python generator `g` produces, someone adds the line `print(list(g))` above the loop that uses `g`. The program now behaves differently. Why?
a: A generator can be walked once. `list(g)` asked for every value and used it up, so the loop after it gets no turns. To look at the values, print each one inside the loop that uses them.
```

```quiz
q: A Python program's output is sent into a file with `>`. How do you add debug prints that still show on the screen and stay out of the file?
a: Write them to the error channel: `print(f"{total=}", file=sys.stderr)`, with `import sys` at the top. `>` moves only the normal output into the file. The error channel still points at the terminal.
```

## mistakes
- A debug print after the loop. It shows the end, not the turn where things went wrong. Put it inside the loop.
- Printing a value with no name. Ten lines of bare numbers cannot be told apart, or from the real output. Use `f"{name=}"`.
- Trusting a plain `print` to show what a value is. It hides the quotes of a string and writes a newline as an empty line. Use the `=` form, or `repr`.
- Looking at an iterator by wrapping it in `list()`. The look uses it up, and the code below finds nothing. Print inside the loop.
- Leaving the debug prints in when the bug is fixed. The program's real output is lost among them. Take them out before you go on.

## recap
- A debug print shows a value in the middle of a run; place it where right turns into wrong.
- Inside a loop it writes a trace, and the first wrong row is the place to look.
- `f"{name=}"` names the value and writes it as `repr` does, with quotes and hidden characters shown.
- A print changes nothing in the program, except when looking uses the value up, as with a generator.
- Take every debug print out when the hunt is over.

## next
Next: cutting the problem in halves, which decides where the next debug print goes, and finds one bad line or one bad commit among a thousand in ten looks.
