---
id: type-hints
title: Saying what a value is: type hints
part: programming
order: 408
minutes: 25
needs: [iterators-generators]
---
## idea
Read the first line of a function: `def total(prices):`. Is `prices` a list of numbers, or a dictionary from a title to its price? Does the function return a number, or print one and return `None`? The line does not say. You find out by reading the body, or by running the program and waiting. A wrong argument then fails somewhere inside the function, on a line that is correct, or it does not fail at all: a function that doubles a number turns `"ab"` into `"abab"` without a word.

The kind of each value can be written into that first line.

```term type hint
a note in the code that names the kind of a value: `pages: int` for a parameter or a variable, `-> float` after a function's brackets for what it returns. Another word for it is annotation.
```

`def total(prices: list[float]) -> float:` says that a list of floats goes in and a float comes out. A few forms cover most code. `list[str]` is a list of strings. `dict[str, int]` is a dictionary from strings to whole numbers. `tuple[str, int]` is a pair of a string and a whole number. `-> None` marks a function that returns nothing.

```term X | None
a hint for a value that is either of kind X or `None`. `-> Book | None` is the honest hint of a search that may find nothing.
```

The fact to hold on to: Python stores the hints and never checks them. A call with the wrong kind runs as before. The hints have two readers. One is a person, you in a month. The other is a program.

```term type checker
a program that reads code without running it, works out the kind of every value from the hints and from the code itself, and reports each place where the kinds do not fit.
```

The checker on this PC is `pyright`. In a terminal, `pyright file.py` prints its report. Neovim also runs it by itself on every Python file you open, and writes each message at the end of the line it belongs to, as soon as you leave insert mode with `Esc`.

## example
In `~/code/python`, write `hints.py`. It holds two mistakes:

```python
def total(prices: list[float]) -> float:
    result = 0.0
    for p in prices:
        result = result + p
    return result


def label(title: str, pages: int) -> str:
    return title + ": " + pages


print(total([2.5, 4.0]))
print(total("abc"))
```

Run it with Python first:

```bash
python3 hints.py
```

```output
6.5
Traceback (most recent call last):
  File "/home/you/code/python/hints.py", line 13, in <module>
    print(total("abc"))
          ~~~~~^^^^^^^
  File "/home/you/code/python/hints.py", line 4, in total
    result = result + p
             ~~~~~~~^~~
TypeError: unsupported operand type(s) for +: 'float' and 'str'
```

The hint did not stop the call. Python took `"abc"` in, walked its letters, and failed at line 4, which is a correct line. Python said nothing of the second mistake. Now ask the checker:

```bash
pyright hints.py
```

```output
/home/you/code/python/hints.py
  /home/you/code/python/hints.py:9:12 - error: Operator "+" not supported
for types "str" and "int" (reportOperatorIssue)
  /home/you/code/python/hints.py:13:13 - error: Argument of type
"Literal['abc']" cannot be assigned to parameter "prices" of type
"list[float]" in function "total"
    "Literal['abc']" is not assignable to "list[float]"
(reportArgumentType)
2 errors, 0 warnings, 0 informations
```

The long lines are folded here. Each message starts with the file, the line and the column. The second one points at line 13, the call, where the mistake is: a string was handed to a parameter that asks for a list of floats. `Literal['abc']` is the checker's way of saying "exactly the string abc".

The first message is about line 9, in `label`. Nothing calls `label`, so Python never ran that line and never could complain. The checker does not run anything. It read that `title` is a string and `pages` a whole number, and it knows that `+` cannot join the two. The repair is `str(pages)`.

Now the case hints are best at. Write `find.py`:

```python
from dataclasses import dataclass


@dataclass
class Book:
    title: str
    pages: int


def find(books: list[Book], title: str) -> Book | None:
    for b in books:
        if b.title == title:
            return b
    return None


shelf = [Book("Kokoro", 248), Book("Emma", 474)]
print(find(shelf, "Emma").pages)
print(find(shelf, "Walden").pages)
```

`python3 find.py` prints 474 and then stops at the last line with `AttributeError: 'NoneType' object has no attribute 'pages'`. Before you run `pyright find.py`, guess how many lines it reports.

```output
/home/you/code/python/find.py
  /home/you/code/python/find.py:18:27 - error: "pages" is not a known
attribute of "None" (reportOptionalMemberAccess)
  /home/you/code/python/find.py:19:29 - error: "pages" is not a known
attribute of "None" (reportOptionalMemberAccess)
2 errors, 0 warnings, 0 informations
```

It reports both lines, the one that works as well. The checker knows kinds, not values. It cannot know that Emma is on the shelf. It knows that `find` may return `None`, and that `None` has no `pages`. The repair is the same for both: keep the result in a name, and ask before using it.

```python
book = find(shelf, "Walden")
if book is None:
    print("not on the shelf")
else:
    print(book.pages)
```

Now pyright is silent. It follows the `if`: in the `else` block, `book` can only be a `Book`.

## deeper
A hint is stored and nothing more:

```bash
python3 -c 'def double(n: int) -> int:
    return n * 2
print(double("ab"), double.__annotations__)'
```

```output
abab {'n': <class 'int'>, 'return': <class 'int'>}
```

The hints sit in a dictionary on the function, and the call went through. The two ways of looking at a program differ in what they can see:

```picture
                   python3 file.py             pyright file.py

 when              while the lines run         before, with no run
 looks at          the real values             the kinds, from hints
 finds mistakes    only on lines that run,     on every line, for
                   with the data of this run   every possible run
 cannot see        lines not reached           what the data will be
```

Without hints the checker still works out a great deal: after `n = "5"`, it reports `n + 1`. A parameter is where its knowledge ends, because any caller may pass anything. Take the hints off `label` and pyright says nothing about its body. So the first line of each function is the place where a hint pays.

The checker compares claims with claims, and never with the data. `int(input())` has the kind `int`, and still stops with a `ValueError` when a word is typed. `first(items: list[int])` that returns `items[0]` passes every check, and stops with an `IndexError` on an empty list.

It can also be too careful. `max(week, key=week.get)` is correct: `get` is a function that answers with a day's value, so it can serve as the key. pyright marks it all the same. `get` returns `None` for a missing key, and the checker cannot know that `max` only asks for keys that are there. That is why the course writes `key=lambda day: week[day]`, which says the same thing and passes. A hint can be narrower than the code too: `total((2.5, 4.0))` runs, since a `for` loop walks any iterable, and the checker refuses it, since a tuple is not the `list[float]` you promised.

A dataclass, from two lessons ago, lists its attributes as `name: kind`. Those are type hints, and the checker holds every `Book(...)` call to them.

## exercise
A week of temperatures. In `~/code/python`, write `weather.py` exactly as it is here:

```python
def average(temps: list[float]) -> float:
    return sum(temps) / len(temps)


def warmest(week: dict[str, float]) -> str | None:
    best = None
    for day in week:
        if best is None or week[day] > week[best]:
            best = day
    return best


week = {"Mon": 18.0, "Tue": 21.5}
print(average(week))
print(warmest(week).upper())
print(average([]))
```

1. Predict first, for each of the last three lines: does pyright report it, and does Python stop at it? Write six answers down.
2. Run `pyright weather.py`, then `python3 weather.py`. Compare with your answers.
3. Repair line 14 so that the values of the dictionary are handed over as a list, and repair line 15 so that pyright is satisfied. Run both commands again. Which line fails now, and did pyright warn you?
4. Change one thing: make `average` return `None` for an empty list, and change its hint to say so. Then add the line `print(average([1.0]) + 1)` at the end. Predict what pyright says about it, and what Python prints.

```hint
The checker reports where the kinds cannot fit for some run. Python
stops where the values of this run do not fit. list(week.values())
is a list of the temperatures. For line 15, keep the result in a
name and test it with: if day is not None.
```

```answer
1 and 2.
   line 14, average(week): pyright reports it (a dict is not a
   list[float]), and Python stops there with
   TypeError: unsupported operand type(s) for +: 'int' and 'str'
   because sum walked the keys of the dictionary.
   line 15, warmest(week).upper(): pyright reports it ("upper" is
   not a known attribute of "None"). Python would run it and print
   TUE: this week is not empty.
   line 16, average([]): pyright is silent. An empty list is a
   list[float]. Python stops with ZeroDivisionError.

3. print(average(list(week.values())))
   day = warmest(week)
   if day is not None:
       print(day.upper())

   pyright: 0 errors. Python prints 19.75 and TUE, and then stops
   at average([]) with ZeroDivisionError: division by zero. The
   checker knows the kind of the list, not how long it is.

4. def average(temps: list[float]) -> float | None:
       if not temps:
           return None
       return sum(temps) / len(temps)

   pyright reports the new last line:
   Operator "+" not supported for "None"
   Python prints 19.75, TUE, None and 2.0. The line works on this
   run, and the checker still wants the None case handled. Changing
   one hint made the checker point at every caller that must now
   deal with it. That is the use of hints in a large program.
```

## quiz
```quiz
q: A Python function is defined as `def double(n: int) -> int:` and returns `n * 2`. What does `double("ab")` do when the program runs, and why?
a: It returns "abab". Python stores type hints and never checks them, so the string is accepted, and `*` on a string repeats it. Only a type checker, which reads the code without running it, reports the call.
```

```quiz
q: A type checker reports a mistake inside a Python function that the program never calls, and Python itself never complained about it. How can both be right?
a: Python finds a mistake only when the line runs, and that line never ran. A type checker does not run anything: it reads every line and compares the kinds of the values, so it sees lines that no run has reached.
```

```quiz
q: A Python function has the hint `-> Book | None`. The line `find(shelf, "Emma").pages` works when run, and the type checker still reports it. Why, and how do you satisfy it?
a: The checker knows kinds, not values. The function may return `None`, and `None` has no `pages`, whatever happens on this run. Keep the result in a name and test it with `if book is None:` first; in the other branch the checker knows it is a `Book`.
```

```quiz
q: A Python function `first(items: list[int]) -> int` returns `items[0]`. The type checker reports nothing for the call `first([])`. What happens when it runs, and what does that show about hints?
a: It stops with an `IndexError`. An empty list is still a list of whole numbers, so the kinds fit. A checker compares kinds with kinds and knows nothing about the real data, such as how long a list is.
```

```quiz
q: Why do type hints on a Python function's parameters help a type checker more than hints on the variables inside the function?
a: Inside a function the checker works out most kinds by itself, from the values assigned. A parameter is different: any caller may pass anything, so without a hint its kind is unknown and nothing in the body can be checked against it.
```

## mistakes
- Believing that a hint protects the function. `pages: int` does not stop a string from coming in. Where data comes from outside, from `input` or a file, check it in code and raise an error.
- Writing `-> Book` for a function that sometimes returns `None`. The checker then lets every caller use the result unchecked, and the `AttributeError` comes at run time. Write `-> Book | None`.
- Silencing a report by removing the hint. The mistake is still there, and now nothing sees it. Read the message: it names the two kinds that do not fit.
- Writing `list` alone when you know what is in it. `list[str]` lets the checker follow each item; a bare `list` tells it nothing about them.
- Taking "0 errors" to mean the program is right. The kinds fit, and that is all. A wrong sum has the right kind.

## recap
- A type hint names the kind of a parameter, a return value or a variable: `pages: int`, `-> float`, `list[str]`, `Book | None`.
- Python stores hints and does not check them; a wrong call runs until something else fails.
- A type checker, here pyright, reads the code without running it and reports where kinds cannot fit, on every line, called or not.
- It knows kinds and never values: it wants every `None` handled, and it cannot see an empty list or a typed word.
- Hints pay most on the first line of a function, where the checker's own knowledge ends.

## next
Next: a method for finding a bug, for the mistakes that no checker reports because the kinds are right and the answer is wrong.
