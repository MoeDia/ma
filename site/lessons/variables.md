---
id: variables
title: A name for a value
part: programming
order: 100
minutes: 22
needs: [first-print]
---
## idea
So far every value was written at the place where it was used, and used once: `print("Konnichiwa")`. A program that reads an answer, works something out, and shows the result three lines later needs a way to keep a value and refer to it again. A variable is that way.

```term value
one piece of data in a running program, such as the string `"Emma"` or a number.
```

```term variable
a name that refers to a value. The name can be moved to another value later; that is why it is called variable.
```

```term assignment
a statement with one equals sign, `book = "Emma"`: it makes the name on the left refer to the value of the right side.
```

Python carries out an assignment in two steps, always in this order. First it works out the right side to a value. Then it makes the name on the left refer to that value. If the name is new, it is made now. If it existed, it is taken off its old value and moved.

So the equals sign is not the one from school. It claims nothing. It is an instruction, read from right to left: take this value, give it this name.

After that, wherever the name stands in an expression, Python looks it up and uses the value it refers to at that moment. `print(book)` looks up `book` and prints the value. `print("book")` has quotes, so it is four letters of text and nothing is looked up.

Two things follow from running top to bottom. A name exists only once its assignment has run: use it on a line above, and Python stops with a NameError. And an assignment changes what later lines see, never the lines that already ran.

A name is made of letters, digits and underscores, with no space, and does not start with a digit: `book`, `book_2`, `pages_left`. Capitals matter, so `Book` and `book` are two names. A few words belong to the language, such as `if`, `for` and `in`, and cannot be names. Pick a name that says what the value is.

## example
In `~/code/python`, write `vars.py`: the book you are reading, then the next one.

```python
book = "Ulysses"
print(book)
book = "Emma"
print(book)
```

```bash
python3 vars.py
```

```output
Ulysses
Emma
```

Lines 2 and 4 are the same text and printed different words, because each looked the name up at the moment it ran. Line 3 moved the name. It did not reach back and change what line 2 had printed.

Now two names. Write `second.py`, and decide what the last two lines print before you run it:

```python
first = "Kokoro"
second = first
first = "Emma"
print(first)
print(second)
```

```output
Emma
Kokoro
```

Many people expect `Emma` twice, reading line 2 as "second is the same as first, from now on". The two steps say otherwise. Line 2 works out its right side: the name `first` is looked up, and the value is the string `"Kokoro"`. Then `second` is made to refer to that value. Nothing remembers that the value was found through `first`. When line 3 moves `first`, `second` is not touched.

## deeper
While a program runs, Python keeps a table of names. Each row is a name and an arrow to a value. The values live in memory apart from the names. This is `second.py`, after each of its first three lines:

```picture
 line 1                  line 2                  line 3
 first = "Kokoro"        second = first          first = "Emma"

 first ---> "Kokoro"     first ---> "Kokoro"     first ---> "Emma"
                         second ----^            second --> "Kokoro"
```

An arrow always goes from a name to a value, never from a name to a name. After line 2 there is one string with two names. After line 3 there are two strings with one name each. A value that no name refers to any more, such as `"Ulysses"` at the end of `vars.py`, can never be reached again, and Python frees its memory.

The two steps also explain a line that looks wrong in school arithmetic. A number is written without quotes:

```python
pages = 10
pages = pages + 5
print(pages)
```

This prints 15. The right side is worked out first, with the value `pages` has at that moment: 10 + 5 is 15. Then the name is moved to 15. The line never says that a number equals itself plus five.

`print` is a name in the same table. Python fills in some rows before your first line runs, and one of them points `print` at the function that writes to the screen. That is why a call looks a name up, and it means you can move that name too:

```python
print = "Emma"
print("Kokoro")
```

The second line stops with `TypeError: 'str' object is not callable`: `print` now refers to a string, and a string cannot be called. Leave Python's own names alone.

The shell has variables as well. There a dollar sign marks a name to be looked up, as in `echo $HOME`, and a bare word is text. Python turns it round: a bare word is a name, and text needs quotes.

## exercise
Work in `~/code/python`.

1. Predict what these three lines print, then run them in a file `city.py`: `city = "Kyoto"`, then `print("city")`, then `print(city)`.
2. A fork and a knife lie on the wrong sides. Write `swap.py` with `left = "fork"` and `right = "knife"`. Then try to swap them with the two lines `left = right` and `right = left`, and print both names. Predict the output first, with a table of names on paper.
3. Repair the swap so that it prints `knife fork`. You need a third name.
4. Change one thing: move the `print` line to the top of the file. Predict what happens, then run it.

```hint
In step 2, after left = right has run, which value has no name left?
A third name can hold on to it before the first move.
```

```answer
1. city
   Kyoto

   With quotes it is the word city. Without quotes the name is
   looked up.

2. swap.py, first try:

   left = "fork"
   right = "knife"
   left = right
   right = left
   print(left, right)

   knife knife

   left = right moves left to "knife". Now no name refers to
   "fork": it is lost. right = left then looks up left, finds
   "knife", and points right at the value it already had.

3. left = "fork"
   right = "knife"
   spare = left
   left = right
   right = spare
   print(left, right)

   knife fork

   spare keeps an arrow to "fork" while left is moved away.

4. Traceback (most recent call last):
     File "/home/you/code/python/swap.py", line 1, in <module>
       print(left, right)
             ^^^^
   NameError: name 'left' is not defined

   The program runs from the top. When line 1 runs, no assignment
   has run yet, so the table has no row for left.
```

## quiz
```quiz
q: In Python: `a = "tea"`, then `b = a`, then `a = "milk"`. What does `print(b)` write, and why?
a: tea. `b = a` works out the right side to the value "tea" and points `b` at that value, not at the name `a`. Moving `a` afterwards does not touch `b`.
```

```quiz
q: Which two steps does Python take for `total = total + 5`, in which order, and why is the line not nonsense?
a: First it works out the right side with the value `total` has now, then it moves the name `total` to the result. The equals sign is an instruction to name a value, not a claim that two sides are equal.
```

```quiz
q: A Python program's first line is `print(book)` and its second is `book = "Emma"`. What happens, and why?
a: It stops on line 1 with a NameError. Python runs from the top, and a name exists only after its assignment has run.
```

```quiz
q: In Python, what is the difference between `print(book)` and `print("book")`?
a: Without quotes `book` is a name: Python looks it up and prints the value it refers to. With quotes it is a string of four letters, and the word book is printed.
```

```quiz
q: In Python: `left = "fork"`, `right = "knife"`, then `left = right`, then `right = left`. What do the two names hold, and why did they not swap?
a: Both hold "knife". The first assignment moved `left` away from "fork", so that value was lost before the second line ran. A swap needs a third name to keep the first value.
```

```quiz
q: After the line `print = "hello"`, a Python program fails at its next `print("x")`. Why?
a: `print` is an ordinary name that normally refers to a function. The assignment moved it to a string, and a string cannot be called.
```

## mistakes
- Quotes around the name: `print("book")` writes the word book. Leave the quotes off to use the variable.
- The value on the left: `"Emma" = book`. Python reports a SyntaxError, because only a name can be given a value. The name goes on the left.
- Using a name above its assignment. The program runs from the top, so the name does not exist yet: NameError. Move the assignment up.
- A different spelling or capital the second time: `Book` after `book`. It is another name, and Python says it is not defined. Spell a name the same way every time.
- Reading `b = a` as a lasting tie between two names. It is done once: `b` gets the value `a` has at that moment.

## recap
- A variable is a name that refers to a value; the table of names is built while the program runs.
- An assignment first works out its right side, then moves the name on the left to that value.
- A name is looked up each time a line uses it, so the same line can give different results at different moments.
- An arrow goes from a name to a value, never to another name: `b = a` gives `b` the value, not a tie to `a`.

## next
Next: numbers, the second kind of value, and the arithmetic Python does with them.
