---
id: input
title: Read the user's answer
part: programming
order: 130
minutes: 22
needs: [text]
---
## idea
Every program so far knew all its values before it started: they were written in the file. To share out a different number of sweets you had to edit the program. A useful program gets its values while it runs, from the person in front of it.

```term input
a function that shows a question, waits until a line is typed and Enter is pressed, and gives that line back as a string.
```

Three things happen at `input("cups? ")`. The text in the brackets is written on the screen, with no newline after it. Then the program stands still on that line: Python waits, for as long as it takes. When Enter is pressed, the call is finished, and its value is the line that was typed, without the Enter.

"Its value" is the point. A call is an expression: when the function has done its work, the call is worked out to the value the function gives back. `len("moon")` is worked out to 4. `input("cups? ")` is worked out to whatever was typed. So it can stand on the right side of an assignment, like any expression: `cups = input("cups? ")`.

What comes back is always a string, even when the keys pressed were digits. The keyboard sends characters, and `input` hands them on unchanged. A program that wants to calculate must convert, as the last lesson showed.

```term int
as a function, `int` makes a whole number from a string of digits: `int("11")` is 11. It refuses anything else with a ValueError.
```

`float` does the same for numbers with a point: `float("2.5")` is 2.5.

The usual form puts one call inside the other: `cups = int(input("cups? "))`. Python works from the inside out, as it always does. `input` runs first and gives a string. `int` takes that string and gives a number. The assignment names the number. Convert once, at the place where the answer arrives, and every later line can trust the type.

## example
In `~/code/python`, write `ask.py`:

```python
city = input("city? ")
nights = int(input("nights? "))
print(f"{city}: {nights + 1} days")
```

Run it with `python3 ask.py`. It stops after the first question. Type `Kyoto` and press Enter, then `3` and Enter:

```output
city? Kyoto
nights? 3
Kyoto: 4 days
```

The cursor waited right after `city? `, because the question ends with a space and `input` adds no newline. `city` needs no conversion: it is meant to be text. `nights` was converted, so `nights + 1` is a sum.

Now leave the conversion out and see what the type does. Predict what this prints when you answer `4`: is it 8 or 44?

```bash
python3 -c 'print(input("? ") * 2)'
```

```output
? 4
44
```

`input` gave the string `"4"`, and a string times 2 is the string twice. No error warned you: the program ran and gave a wrong answer. Had the line said `+ 1`, Python would have stopped with a TypeError. A missing conversion shows itself in one of those two ways.

## deeper
The line `nights = int(input("nights? "))`, taken apart in the order Python does it:

```picture
 nights = int(input("nights? "))        you type 3 and press Enter

 step 1    input("nights? ")    question shown; the program waits
 step 2    int("3")             input gave back the string "3"
 step 3    nights = 3           int gave back the number 3
```

Where does the line come from? Every program has one place it reads from, and at the prompt that place is the keyboard. The keys do not go to the program one by one. The terminal collects the line, so that Backspace can correct it, and hands it over whole at Enter. While it waits, the program is asleep and uses no processor time.

Since `input` only reads from that place, something else can stand in for the keyboard. A pipe, the `|` sign, joins the output of one command to the reading place of the next:

```bash
printf 'Kyoto\n3\n' | python3 ask.py
```

```output
city? nights? Kyoto: 4 days
```

`printf` wrote the two answers, each ended by a newline, and `input` read them as if typed. The two questions now stand on one line. In the first run it was your own Enter, shown by the terminal, that moved the cursor down. Answers from a pipe are not shown, so nothing ends the line.

Two keys end the waiting without an answer. `Ctrl+C` stops the program where it stands, and the report ends in `KeyboardInterrupt`. `Ctrl+D` tells the program that no more input will come; `input` then fails with `EOFError`.

`int` is strict, with small mercies. It accepts spaces around the digits and a minus sign: `int(" 11 ")` is 11 and `int("-4")` is -4. It refuses `"2.5"`, `"1,000"`, `"three"`, and the empty string that `input` gives when Enter is pressed alone. The ValueError always quotes the string it could not read, which is the fastest way to see what was really typed.

## exercise
Work in `~/code/python`.

1. Write `tea.py`. Ask `cups? `, convert the answer to a whole number, and keep it in `cups`. Print twice that number, then the word `spoons`, as in `6 spoons`. Run it and answer 3.
2. Predict what happens for each of these answers, then try them: `three`, then `2.5`, then Enter alone. Read the last line of each report.
3. Change one thing: use `float` in place of `int`. Predict exactly what is printed for the answers `3` and `2.5`.
4. Predict, then run: `printf '3\n' | python3 tea.py`. What is on the screen, and why does it look different from step 1?

```hint
The whole first line is cups = int(input("cups? ")). In step 3,
remember what a float looks like when it is printed. In step 4, ask
who showed the 3 on the screen in step 1.
```

```answer
1. tea.py:

   cups = int(input("cups? "))
   print(f"{cups * 2} spoons")

   cups? 3
   6 spoons

2. All three stop on line 1 with a ValueError, and each report
   quotes what int was given:

   ValueError: invalid literal for int() with base 10: 'three'
   ValueError: invalid literal for int() with base 10: '2.5'
   ValueError: invalid literal for int() with base 10: ''

   input worked every time. It was int that failed: none of the
   three strings is a whole number. The last one is empty.

3. With float:

   cups? 3
   6.0 spoons

   cups? 2.5
   5.0 spoons

   float("3") is 3.0, and a float is printed with its point.

4. cups? 6 spoons

   One line. In step 1 the terminal showed the 3 and the Enter
   that you typed. Here the answer came through the pipe and was
   never shown, so the output follows the question directly.
```

## quiz
```quiz
q: In Python, the user types 5 at `n = input("? ")`. What does `print(n * 2)` show, and why?
a: 55. `input` always gives back a string, here "5", and a string times 2 is the string twice. `int(input("? "))` would make it a number, and the line would print 10.
```

```quiz
q: In what order does Python carry out `age = int(input("age? "))`?
a: From the inside out. `input` shows the question, waits, and gives back the typed line as a string. `int` makes a whole number from that string. Then the assignment makes `age` refer to the number.
```

```quiz
q: A Python program runs `cups = int(input("cups? "))` and the user presses Enter without typing anything. What happens, and which function fails?
a: `input` gives back the empty string. `int` cannot make a number from it and stops the program with a ValueError that quotes the empty string. `input` itself did its work.
```

```quiz
q: Why does a Python program stand still at a line with `input`, and what is it doing meanwhile?
a: The call is not finished until a whole line has arrived, so Python cannot go on to the next statement. The program sleeps, using no processor time, until the terminal hands over the line at Enter.
```

```quiz
q: With `printf '3\n' | python3 tea.py`, where does Python's `input` get its line from, and why does the 3 not appear on the screen?
a: From the pipe: `input` reads from the program's one reading place, and the pipe joined `printf`'s output to it in place of the keyboard. A typed answer is shown by the terminal as you type; an answer from a pipe is not shown by anyone.
```

```quiz
q: Why convert the answer of Python's `input` to a number at once, on the line where it arrives?
a: Then the name refers to a number from the start, and every later line can calculate with it. An unconverted string either stops a sum with a TypeError or, worse, gives a wrong result with no error, as `"4" * 2` gives "44".
```

## mistakes
- Calculating with the answer of `input` without converting it. A string plus a number stops with a TypeError; a string times a number repeats the text. Wrap the `input` in `int` or `float`.
- Putting `int` around something that is not a whole number. `int("ten")` and `int("2.5")` are ValueErrors. Use `float` for numbers with a point.
- Forgetting the space at the end of the question. `input("cups?")` shows exactly what it is given, and the answer is typed hard against the question mark. Write `"cups? "`.
- Losing count of the brackets. `int(input("cups? ")` has two opened and one closed: a SyntaxError, so nothing runs. Each function needs its own pair.

## recap
- `input` shows a question, waits for a line, and the call is worked out to that line.
- The line is always a string; `int` and `float` convert it, and fail with a ValueError when they cannot.
- Calls inside calls run from the inside out: `int(input(...))` reads first, then converts.
- `input` reads from the program's one reading place: the keyboard by default, a pipe if you join one.

## next
Next: a program that does different things for different answers, with `if` and `else`.
