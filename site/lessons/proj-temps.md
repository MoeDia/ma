---
id: proj-temps
title: Project: the weather table
part: programming
order: 280
minutes: 30
needs: [scope]
---
## idea
This project uses what the last five lessons gave you: functions with parameters, `return`, and names that stay inside. The program prints a table of a week's temperatures, each in Celsius and in Fahrenheit with a word for how it feels, and a short summary under it.

You could write it as one loop with everything inside. The lesson of the project is why you should not, and how to cut a program into functions instead.

Give each function one job that can be said in one sentence, and have it return its answer.

- `to_f(c)` takes a temperature in Celsius and returns it in Fahrenheit.
- `feel(c)` takes a temperature in Celsius and returns `"cold"`, `"mild"` or `"hot"`.
- `average(temps)` takes some numbers and returns their average.

None of the three prints. None of them knows about the week, the table or each other. They take values in and hand one value back. That is what lets you check each one alone, with one call and one look at the answer, before the others exist.

The printing happens in one place, at the bottom of the file: a loop over the data that calls the functions and builds each row. The data is a dictionary from the day to its temperature, because each number belongs to a name.

A table needs columns that line up, and averages have long tails of digits. One new piece of f-string writing handles both.

```term format spec
a note after a colon inside the braces of an f-string that says how to write the value. `{c:>4}` writes c right-aligned in a space 4 characters wide. `{x:.1f}` writes the number x with one digit after the point. `{x:>6.1f}` does both.
```

Build the program in pieces, and run after each piece. With functions this is easier than before: a piece is one function and one line that tries it.

## example
The first function, tried alone. In `~/code/python`, start `temps.py` with these lines and run it:

```python
def to_f(c):
    return c * 9 / 5 + 32


print(to_f(100))
print(to_f(0))
```

```output
212.0
32.0
```

Water boils at 212 and freezes at 32, so the function is right at two known points. The answers have a point because `/` always gives a float.

Now the average, and the case that surprises. Add `average` under `to_f`, replace the two prints, and guess the first line:

```python
def average(temps):
    return sum(temps) / len(temps)


temps = [18, 21, 9, 25, 30, 14, 11]
print(average(temps))
print(f"{average(temps):.1f}")
print(f"[{7:>4}] [{to_f(7):>6.1f}]")
```

```output
18.285714285714285
18.3
[   7] [  44.6]
```

128 divided by 7 has no end, and Python shows as many digits as its floats hold. The format spec `.1f` writes it rounded to one digit. It changes only what is written: the value that `average` returned is as long as before. The last line shows the alignment: 7 at the right edge of 4 characters, and 44.6 at the right edge of 6. The square brackets are there only to make the edges visible.

## deeper
The finished program has two layers. The functions at the top know nothing and can be used anywhere. The lines at the bottom know the data and the layout, and call the functions:

```picture
 week (dictionary)    "Mon": 18, "Tue": 21, ...
        |
        v
 for day, c in week.items():        one row for each pair
        |
        |-- to_f(c)  -----> 64.4    c goes in, a float comes back
        |-- feel(c)  -----> "mild"  c goes in, a string comes back
        v
 print(f"{day} {c:>4} {...:>6.1f}  {...}")    the only print in a row

 average(week.values()) --> 18.28...          used once, after the loop
```

Three ideas from the earlier lessons carry it.

Scope keeps the names apart. The loop has a global name `c`, and `to_f` and `feel` each have a parameter `c`. During `to_f(c)` the local `c` and the global `c` point at the same number, and they are still two names in two tables. You could rename the parameter to `celsius` in `to_f` alone and nothing else would change.

`return` ends the call, which shapes `feel`. Its first `if` returns for the cold case, so the lines below it run only when the temperature is 10 or more. The second returns for the hot case. The last line needs no `if` and no `else`: it is reached only when both tests were false. The order of the tests is part of the logic.

Because the functions return and do not print, their answers can be used in more than one way. `feel(c)` fills a column of the table, and the same call sits in the `if` part of a comprehension that lists the hot days. A lambda that answers `week[day]` serves as the `key=` that finds the warmest day. A function that printed its answer could do none of that.

Edges are where functions go wrong, so try them on purpose. `feel(10)` is `"mild"`, because 10 is not less than 10. `feel(24)` is `"mild"` and `feel(25)` is `"hot"`. `average([])` divides by `len` of nothing and stops with a ZeroDivisionError: a function is correct only for the arguments it was written for, and it is worth knowing where that ends.

## exercise
Work in `~/code/python`, in `temps.py`. Run `python3 temps.py` after every piece. Piece 3 needs this dictionary of a week; inside brackets, a line may go on to the next line:

```python
week = {"Mon": 18, "Tue": 21, "Wed": 9, "Thu": 25,
        "Fri": 30, "Sat": 14, "Sun": 11}
```

1. Piece 1. Write `to_f` as in the example and try it with 100 and 0.
2. Piece 2. Under it, write `feel(c)`: under 10 is cold, over 24 is hot, anything else is mild. Predict `feel(9)`, `feel(10)`, `feel(24)` and `feel(25)`, then print all four on one line.
3. Piece 3. Add `average` as in the example. Remove the trial prints. Make the dictionary `week` as above. Then loop over its pairs and print one row for each day: the day, the Celsius in 4 characters, the Fahrenheit in 6 with one digit after the point, two spaces, and the feel.
4. Piece 4, the summary. Print the average of the week with one digit, the warmest day, and the list of hot days.
5. Predict, then change one thing: in `to_f`, write `print` in place of `return`. What is printed before Python stops, and what does the last line of the traceback say? Put `return` back.
6. Predict: Monday was a frosty -3. Change the value and say what the first row looks like. Does the column still line up?

```hint
The row is one f-string:
f"{day} {c:>4} {to_f(c):>6.1f}  {feel(c)}"
The warmest day is max with key=lambda day: week[day], as in the
lesson on sorting. The hot days are a comprehension over week.items() with
feel(c) == "hot" as its if part.
```

```answer
2. cold mild mild hot. 10 is not under 10, and 24 is not over 24,
   so both fall through to the last return.

3 and 4. temps.py:

   def to_f(c):
       return c * 9 / 5 + 32


   def feel(c):
       if c < 10:
           return "cold"
       if c > 24:
           return "hot"
       return "mild"


   def average(temps):
       return sum(temps) / len(temps)


   week = {"Mon": 18, "Tue": 21, "Wed": 9, "Thu": 25,
           "Fri": 30, "Sat": 14, "Sun": 11}

   for day, c in week.items():
       print(f"{day} {c:>4} {to_f(c):>6.1f}  {feel(c)}")

   print(f"average {average(week.values()):.1f}")
   print("warmest", max(week, key=lambda day: week[day]))
   hot = [day for day, c in week.items() if feel(c) == "hot"]
   print("hot days", hot)

   Mon   18   64.4  mild
   Tue   21   69.8  mild
   Wed    9   48.2  cold
   Thu   25   77.0  hot
   Fri   30   86.0  hot
   Sat   14   57.2  mild
   Sun   11   51.8  mild
   average 18.3
   warmest Fri
   hot days ['Thu', 'Fri']

5. It prints 64.4 alone on a line, from inside to_f, and stops:
   TypeError: unsupported format string passed to
   NoneType.__format__
   (one line on the screen). The call became None, and None cannot
   be written with .1f. The traceback points at the print of the
   row, but the cause is the missing return in to_f.

6. Mon   -3   26.6  cold
   The minus sign takes one of the 4 characters, so the column
   still ends at the same place.
```

## quiz
```quiz
q: A Python program has a function `to_f(c)` and, at the top level, a loop `for c in temps:` that calls `to_f(c)`. Are the two names `c` the same name, and what would renaming the parameter change?
a: They are two names in two tables: the loop's `c` is global, and the parameter `c` is local to each call. During a call they point at the same number. Renaming the parameter inside the function changes nothing for the rest of the file.
```

```quiz
q: A Python function has the body: `if c < 10: return "cold"`, then `if c > 24: return "hot"`, then `return "mild"`. Why does the last line need no `else`, and what does the function give for 10?
a: `return` ends the call, so the last line is reached only when neither `if` returned, which is exactly the case in between. For 10 it gives "mild": 10 is not less than 10 and not more than 24.
```

```quiz
q: In a Python f-string, what do `{n:>5}` and `{x:.1f}` write for `n = 42` and `x = 3.14159`, and do they change the values?
a: `{n:>5}` writes 42 at the right edge of five characters, with three spaces in front. `{x:.1f}` writes 3.1. Both change only the text that is written; `n` and `x` hold what they held before.
```

```quiz
q: Why is a Python function that returns its answer easier to check than one that prints inside a larger program?
a: It can be called alone with a known argument, and the answer compared with what you expect, before the rest of the program exists. Its result can also be reused: stored, formatted, compared, or used as a `key=`.
```

```quiz
q: A Python function `average(temps)` returns `sum(temps) / len(temps)`. What happens for an empty list, and what does that say about testing a function?
a: `len` is 0, so the division stops with a ZeroDivisionError. A function is correct for the arguments it was written for; trying the edge cases, such as nothing, one value, or the border of a condition, shows where that ends.
```

## mistakes
- Writing `print` in a function whose answer the table needs. The number appears on a line of its own, and the row gets `None`. Return the value, and print only where the row is built.
- Putting the whole program in one loop. It works once and cannot be checked in parts. Cut out each job that has a name into a function that returns.
- Testing `feel` only with values from the middle. The mistakes sit at the borders. Try 9, 10, 24 and 25.
- Rounding a value in order to print it. That changes the number for every later sum. Keep the full value, and use a format spec where it is written.
- Expecting a function to see the loop's variables because they have the same name. It sees its own parameters. Hand in what it needs.

## recap
- Cut a program into functions with one job each that take arguments and return a value; print in one place.
- Try each function alone, at its edges, as soon as it is written.
- Parameters are local names: a `c` in a function and a `c` in the loop are apart.
- `{value:>6.1f}` in an f-string sets the width and the digits of what is written, not of the value.

## next
Next: sets and tuples, the two containers you have met in passing, each chosen for what it refuses to do.
