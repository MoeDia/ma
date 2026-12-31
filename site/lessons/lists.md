---
id: lists
title: One name for many things
part: programming
order: 170
minutes: 24
needs: [comparisons]
---
## idea
One name for one value stops working as soon as there are many values of the same sort. Four books would need `book1`, `book2`, `book3` and `book4`, and the program would have to know in advance that there are four. A shelf that grows, a week of readings, the lines of a file: each is many values that belong together, and their number is only known while the program runs.

```term list
one value that holds many values in order. It is written with square brackets and commas: `["code", "web", "games"]`.
```

A list is a single value, so a single name refers to it. The values inside are reached by their place.

```term index
the place number of a value in a list, counted from 0. `desks[0]` is the first value, `desks[1]` the second.
```

Counting starts at zero because an index says how far a value is from the start, and the first one is no steps away. A negative index counts back from the end: `desks[-1]` is the last value, however long the list is. `len(desks)` gives the number of values, as it gave the number of characters of a string. An index that points past the end stops the program with an IndexError.

One question is asked of the whole list. `"web" in desks` is `True` if some value in the list is equal to `"web"`, and `False` if none is. It is a condition like any other and fits in an `if`.

So far a list behaves like a string, which also has `len`, places and `in`. Here is the difference: a list can be changed after it is made. `desks[1] = "mail"` is an assignment to one place: the value there is replaced. `desks.append("music")` is a method that adds one value at the end, and the list is one longer.

Compare that with `word.upper()`. A string method gave back a new string and left the old one alone. `append` changes the list itself and gives nothing back. The name still refers to the same list; it is the list that is different now.

## example
In `~/code/python`, write `desks.py`. Predict all three lines of output:

```python
desks = ["code", "web", "games"]
desks.append("music")
desks[1] = "mail"
print(desks)
print(desks[0], desks[-1], len(desks))
print("web" in desks)
```

```bash
python3 desks.py
```

```output
['code', 'mail', 'games', 'music']
code music 4
False
```

`print` shows a whole list the way it is written in code, brackets and quotes included. The list grew to four values, so the last one is `music`. `web` is gone: place 1 was given another value, and the old one is no longer in the list.

Now the case that surprises. Write `none.py` and guess what it prints:

```python
books = ["Kokoro", "Emma"]
books = books.append("Walden")
print(books)
```

```output
None
```

Not three titles: `None`, which is Python's value for "nothing". Follow the assignment rule. The right side is worked out first: `append` runs, and the list really does get its third title. But `append` gives nothing back, so the value of the call is `None`. Then the name `books` is moved to that value. The list with three titles has no name left and is lost. Line 2 should have been `books.append("Walden")` alone: a method that changes a list does its work on the list, and there is no result to keep.

## deeper
A list is a row of places, and each place refers to a value, exactly as a name does. Before and after the `append`:

```picture
 books = ["Kokoro", "Emma"]         books.append("Walden")

 books ---> [  0  |  1  ]           books ---> [  0  |  1  |  2  ]
               |     |                            |     |     |
               v     v                            v     v     v
           "Kokoro" "Emma"                    "Kokoro" "Emma" "Walden"

 the name did not move: the same list has one more place
```

That picture explains most of what a list does. `books[1] = "Ulysses"` is the assignment you know, aimed at a place: the right side is worked out, and then the arrow of place 1 is moved. The strings themselves are never altered. Since a place can refer to any value, a list can hold numbers, strings and booleans side by side, though a list is most useful when all its values are of one sort.

The indexes of a list of three are 0, 1 and 2. The last one is always `len(books) - 1`, so `books[len(books)]` is always one step past the end. Reading a place that does not exist is an IndexError, and so is assigning to one: `books[5] = "Emma"` does not make the list grow. Only `append` adds a place.

`in` walks along the list from the front and compares each value with `==` until one matches. So the types must match too: `"3" in [1, 2, 3]` is `False`, as `"3" == 3` is. On a string, `in` asks about a run of characters: `"we" in "web"` is `True`. On a list it asks about whole values: `"we" in ["web"]` is `False`.

There are now two ways for `print(books)` to show something new. Either the name was moved to another list, by an assignment to `books`. Or the name stayed and the list it refers to was changed, by `append` or by an assignment to a place. With one name the two look the same from outside. A later lesson gives one list two names, and then the difference is everything.

## exercise
Work in `~/code/python`.

1. Predict: for `desks = ["code", "web", "games"]`, what are `desks[1]` and `desks[-1]`? Check with `python3 -c 'desks = ["code", "web", "games"]; print(desks[1], desks[-1])'`.
2. Write `titles.py`. Make a list `books` with the three titles `"Kokoro"`, `"Snow Country"` and `"Sanshiro"`. Add a fourth, `"Emma"`, with `append`. Print the last one, using a negative index. Print how many there are. Print whether `"Ulysses"` is in the list.
3. Change one thing: after the `append`, give place 1 the value `"Ulysses"`. Predict all three lines of output, then run it.
4. Find the mistake. A list holds three books, and `print(books[3])` stops with an IndexError. Why? Give two ways to print the last book that always work.
5. Predict, then try: what does `print(len([]))` show?

```hint
Count from zero: three values have the places 0, 1 and 2. The last
place is always one less than the length. Two square brackets with
nothing between them are a list with no values.
```

```answer
1. web games. Place 1 is the second value, and -1 is the last.

2. titles.py:

   books = ["Kokoro", "Snow Country", "Sanshiro"]
   books.append("Emma")
   print(books[-1])
   print(len(books))
   print("Ulysses" in books)

   Emma
   4
   False

3. With books[1] = "Ulysses" after the append:

   Emma
   4
   True

   The list still has four places, and the last is still Emma.
   Place 1 now refers to "Ulysses", so in finds it. "Snow Country"
   is no longer in the list.

4. Three values have the places 0, 1 and 2, so place 3 is one past
   the end. books[-1] is always the last, and so is
   books[len(books) - 1].

5. 0. An empty list is still a list. It has no values, so even
   place 0 does not exist: every index is an IndexError until
   something is appended.
```

## quiz
```quiz
q: A Python list holds three values, and `books[3]` stops with an IndexError. Why, and which indexes exist?
a: Indexes count from 0, so three values have the places 0, 1 and 2. Place 3 is one step past the end. The last value is `books[2]`, or `books[-1]`.
```

```quiz
q: In Python: `books = ["Kokoro"]`, then `books = books.append("Emma")`, then `print(books)`. What is printed, and why?
a: None. `append` changes the list itself and gives nothing back, so the call's value is None. The assignment then moves the name `books` to None, and the list is lost. Call `books.append("Emma")` alone, with no assignment.
```

```quiz
q: Why does Python's `books[-1]` still give the last value after an `append`, while `books[2]` may not?
a: A negative index counts back from the end, wherever the end is, so -1 is always the last place. A fixed index counts from the start; after an `append` the last value sits one place further on.
```

```quiz
q: In Python, why is `"3" in [1, 2, 3]` False?
a: `in` compares the value with each one in the list using `==`, and a string is never equal to a number. `3 in [1, 2, 3]` is True.
```

```quiz
q: How does what `append` does to a Python list differ from what `upper` does to a string?
a: `append` changes the list itself: the same list has one more place, and the call gives nothing back. A string cannot change, so `upper` gives back a new string and leaves the old one as it was.
```

```quiz
q: For a Python list called `books`, what is `len(books) - 1`, and what happens at `books[len(books)]`?
a: `len(books) - 1` is the index of the last value, because indexes start at 0. `books[len(books)]` is one past the end and stops with an IndexError.
```

## mistakes
- Counting from 1. The first value is at `[0]`, and `[1]` is the second.
- An index past the end. Three values end at `[2]`; the IndexError says `list index out of range`. Use `[-1]` for the last.
- Assigning the result of `append`. `books = books.append("Emma")` leaves `books` as `None`. Call the method on its own line.
- Round brackets for an index. `books(0)` is a call, and Python says `'list' object is not callable`. An index takes square brackets.
- Assigning to a place that does not exist, to make the list longer. `books[3] = "Emma"` on a list of three is an IndexError. Use `append`.

## recap
- A list is one value holding many values in order; one name refers to the whole list.
- Places count from 0, the last is `len - 1` or `-1`, and a place past the end is an IndexError.
- A list can change: an assignment to a place replaces a value, and `append` adds one at the end.
- Methods that change a list give back `None`; do not assign their result.

## next
Next: the `for` loop, which runs the same lines once for each value of a list.
