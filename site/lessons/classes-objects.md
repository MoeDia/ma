---
id: classes-objects
title: Your own kind of value: classes
part: programming
order: 402
minutes: 28
needs: [small-project]
---
## idea
You already keep a thing with several parts in a dictionary: a book is `{"title": "Kokoro", "pages": 248, "done": 0}`. You already write functions that work on it: `read(book, n)` adds to the pages done, and `left(book)` gives the pages still to read. That design works, and it has three weak points. Nothing says that those functions and that dictionary belong together. Every place that makes a book must spell the same three keys. And `left` takes any dictionary at all, so a wrong one fails deep inside with a `KeyError`.

A class joins the two halves under one name: the data of a thing, and the functions that work on it.

```term class
a description, written by you, of one kind of value: its name, and the functions that belong to it. `int`, `str` and `list` are classes that come with Python.
```

```term instance
one value made from a class. `Book("Kokoro", 248)` makes a new instance of the class `Book`. It is an object like any other, and names point at it.
```

```term attribute
a name that lives inside an object and is reached with a dot: `a.title`. Each instance has its own attributes.
```

```term method
a function that lives in a class. It is called through an instance, `a.left()`, and receives that instance as its first argument.
```

```term __init__
the method that Python calls by itself on every new instance, with the arguments from the brackets, so that the instance starts with its attributes.
```

```term self
the usual name of a method's first parameter: the instance the method was called on. It is an ordinary parameter. Only the name is a habit.
```

Two rules carry everything in this lesson.

The first is about making. `Book("Kokoro", 248)` makes a new, empty object of the kind `Book`, calls `Book.__init__` with that object and the two values, and gives the object back.

The second is about the dot. `a.read(30)` means `Book.read(a, 30)`. The object before the dot is handed in as the first argument, and that is all `self` is.

## example
In `~/code/python`, write `book.py`. The lines inside `class` are indented, and the methods are ordinary `def` blocks inside it:

```python
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages
        self.done = 0

    def read(self, n):
        self.done = self.done + n

    def left(self):
        return self.pages - self.done


a = Book("Kokoro", 248)
b = Book("Emma", 474)
a.read(30)
print(a.title, a.left())
print(b.title, b.left())
print(vars(a))
print(type(a))
```

Guess the first two lines before you run it:

```bash
python3 book.py
```

```output
Kokoro 218
Emma 474
{'title': 'Kokoro', 'pages': 248, 'done': 30}
<class '__main__.Book'>
```

`Book("Kokoro", 248)` ran `__init__` with `self` pointing at the new object, and the three assignments gave that object three attributes. `a.read(30)` changed `a` alone: `b` is a second object with its own `done`, still 0. `vars(a)` shows an object's own attributes, and they are a dictionary, the same one you used to write by hand. `type(a)` names the kind. `__main__` is what Python calls the file it was asked to run.

Now check the second rule. Add these lines:

```python
Book.read(b, 74)
print(b.left())
print(str.upper("moon"))
```

```output
400
MOON
```

`Book.read(b, 74)` did what `b.read(74)` does: the function is in the class, and the object goes in first. The last line shows that the methods you have used since the lesson on text follow the same rule. `"moon".upper()` is `str.upper("moon")`.

Now the case that surprises. In `left`, remove the word `self` from the brackets, so the line reads `def left():`, and run the file again. The last line of the traceback says:

```output
TypeError: Book.left() takes 0 positional arguments but 1 was given
```

You wrote `a.left()` with nothing in the brackets, and Python says one argument was given. The rule explains it: `a.left()` is `Book.left(a)`. The one argument is `a`, and the function no longer has a parameter to receive it. Put `self` back.

## deeper
Where does Python find `read` when you write `a.read`? `vars(a)` showed three attributes, and `read` was not among them. A dot follows a search with two steps: first the object's own attributes, then its class.

```picture
 names     objects                            the class Book

 a ----> +---------------------------+
         | kind: Book  --------------|--.     __init__(self, title, pages)
         | title 'Kokoro'            |   \    read(self, n)
         | pages 248     done 30     |    >-> left(self)
         +---------------------------+   /
 b ----> +---------------------------+  /
         | kind: Book  --------------|-'
         | title 'Emma'              |
         | pages 474     done 0      |
         +---------------------------+
```

Each object holds its own data and one arrow to its class. The functions exist once, in the class, however many books there are. `a.title` is found in the first step. `a.read` is found in the second, and Python hands `a` in as `self`.

Three things follow from that search.

A name assigned in the class body, outside every method, lives in the class, so there is one of it for all instances. `books = []` written there is one list that every instance reaches, and an `append` through one shows through all. It is the two names for one list from the lesson on mutable values. Data that each object should own is assigned through `self` in `__init__`.

An assignment through an instance always writes to that object's own attributes. So `a.pagse = 300` raises no error: it gives `a` a fourth attribute, as an assignment to a new key does in a dictionary. Reading is stricter. `a.page` stops with `AttributeError: 'Book' object has no attribute 'page'`.

An instance can be changed in place, so everything about names and objects holds. `c = a` makes a second name for one book, and `c.read(10)` shows through `a`.

When is a dictionary enough? When the keys are data that is only known as the program runs, such as the words of a text and their counts. And when the data only passes through: read from a file, looked at, written out. A class earns its place when the same named parts come back again and again, and several functions all take that same thing as their first parameter.

## exercise
A savings jar has a goal, and an amount saved so far. Work in `~/code/python`.

1. Write `jar.py` with a class `Jar`. `__init__` takes the goal and starts `saved` at 0. `add(amount)` adds to what is saved. `left()` returns what is still missing.
2. Under the class, make `a = Jar(50)` and `b = Jar(80)`. Add 20 to `a`. Then write `c = a` and add 5 through `c`. Predict the three numbers of `print(a.saved, b.saved, c.saved)`, then run it.
3. Predict, then try: after `a.svaed = 100`, a spelling mistake, what does `a.left()` give, and what does `vars(a)` show? Remove the line afterwards.
4. Change one thing: `add` should refuse an amount of 0 or less with `raise ValueError("amount must be more than 0")`. Call `a.add(-5)` as the last line. Predict which two blocks the traceback shows.
5. Without running anything: write the call `a.add(20)` in its long form, with the class in front.

```hint
Every method has self as its first parameter, and reaches the
object's data as self.goal and self.saved. For step 2, count the
objects, not the names: how many times was Jar(...) called? For
step 3, ask where an assignment through a dot writes, and which
name left() reads.
```

```answer
1 and 2. jar.py:

   class Jar:
       def __init__(self, goal):
           self.goal = goal
           self.saved = 0

       def add(self, amount):
           self.saved = self.saved + amount

       def left(self):
           return self.goal - self.saved


   a = Jar(50)
   b = Jar(80)
   a.add(20)
   c = a
   c.add(5)
   print(a.saved, b.saved, c.saved)

   25 0 25

   Jar(...) was called twice, so there are two jars. c = a made a
   second name for the first jar, and the 5 went into that one.

3. a.left() still gives 25, and vars(a) shows
   {'goal': 50, 'saved': 25, 'svaed': 100}
   The assignment made a new attribute. left() reads self.saved,
   which nobody changed. Python cannot know it was a typo.

4. add becomes:

       def add(self, amount):
           if amount <= 0:
               raise ValueError("amount must be more than 0")
           self.saved = self.saved + amount

   The traceback shows the line a.add(-5) at the top level, then the
   raise line inside add, then
   ValueError: amount must be more than 0
   Now every change to saved goes through one function that checks
   it. With a bare dictionary, any line anywhere could write a bad
   value.

5. Jar.add(a, 20)
```

## quiz
```quiz
q: In Python, a class `Book` has the method `def left(self):`. What does the call `a.left()` hand to `self`, and how would you write the same call with the class in front?
a: It hands in `a`, the object before the dot. The same call is `Book.left(a)`. A method is a function kept in the class, and the dot passes the instance as its first argument.
```

```quiz
q: A Python method is written `def left():` with empty brackets, and the call `a.left()` stops with "takes 0 positional arguments but 1 was given". Where does the one argument come from?
a: From the dot. `a.left()` means `Book.left(a)`, so the instance `a` is always passed. The method needs a first parameter, by habit called `self`, to receive it.
```

```quiz
q: In Python, `a = Book("Kokoro", 248)` and `b = Book("Emma", 474)`. After `a.read(30)`, why is `b.done` unchanged, although both objects use the same `read` function?
a: The function is shared, because it lives once in the class. The data is not: each instance has its own attributes. `read` changed `self.done`, and in that call `self` was `a`.
```

```quiz
q: In a Python class, what is the difference between `books = []` written in the class body and `self.books = []` written inside `__init__`?
a: The first makes one list that belongs to the class, and every instance reaches that same list. The second runs once for each new instance and gives each its own list. Data that each object should own is assigned through `self`.
```

```quiz
q: A Python object `a` has an attribute `saved`. A line says `a.svaed = 100`, with a spelling mistake. Why is there no error, and what has changed?
a: An assignment through a dot writes to the object's own attributes and makes the name if it is not there, as an assignment to a new dictionary key does. `a` now has an extra attribute `svaed`, and `saved` is as it was.
```

```quiz
q: A Python program counts how often each word appears in a text. Is a dictionary or a class of your own the better fit, and why?
a: A dictionary. The keys are the words, which are only known when the program runs. A class suits a thing with a fixed set of named parts and functions that belong to it, such as a book with a title, pages and a `left` method.
```

## mistakes
- Leaving `self` out of a method's parameters. The call then fails with "takes 0 positional arguments but 1 was given", because the instance is always passed. Every method starts with `self`.
- Writing `done = 0` inside `__init__` without `self.` in front. That makes a local name, which is gone when `__init__` returns, and a later `self.done` stops with an `AttributeError`. Write `self.done = 0`.
- Putting a list in the class body to give each object a list. There is one list, in the class, and all instances share it. Make it in `__init__` with `self.items = []`.
- Calling the class without the arguments `__init__` asks for. `Book("Kokoro")` stops with `TypeError: Book.__init__() missing 1 required positional argument: 'pages'`. The brackets after the class name are the arguments of `__init__`, without `self`.
- Writing a class for data that only passes through. A dictionary or a tuple says the same with less. Write a class when functions belong to the data.

## recap
- A class is a kind of value you describe: an instance holds the data, and the class holds the functions.
- `Book(...)` makes a new object and runs `__init__` on it; `self.name = value` there gives the object its attributes.
- `a.read(30)` is `Book.read(a, 30)`: `self` is the object before the dot.
- A dot looks in the object first and in its class second, which is why methods are shared and data is not.
- Instances are mutable objects: two names can point at one, as with a list.

## next
Next: special methods, which let your objects answer `print`, `==` and `len` in their own way, and a short form that writes them for you.
