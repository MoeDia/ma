---
id: classes-methods
title: Objects that behave: special methods and dataclasses
part: programming
order: 404
minutes: 28
needs: [classes-objects]
---
## idea
A list is pleasant to work with. `print` shows what is in it, `==` compares two lists value by value, and `len` counts. Your `Book` from the last lesson gets none of that. `print(a)` writes `<__main__.Book object at 0x7f...>`. Two books with the same title and pages are not `==`. And `len` of a shelf of your own stops with a `TypeError`.

The reason is in how those signs work. `print`, `==` and `len` know nothing about lists, or about any kind. They ask the object, by calling a method with a fixed name. `len(x)` calls `x.__len__()`. `a == b` calls `a.__eq__(b)`. `print(x)` writes what `x.__repr__()` returns. A list has those methods. Your class starts with the plainest ones: a `__repr__` that gives the kind and an address, and an `__eq__` that is true only for the very same object, as `is` is. Write the methods, and the signs work on your objects too.

```term special method
a method whose name starts and ends with two underscores, such as `__len__`. You do not call it by name. Python calls it when a sign or a built-in function is used on the object.
```

```term __repr__
the special method that returns the text that shows an object. `print` uses it, and so does a list when it shows its items.
```

```term __eq__
the special method behind `==`. `a == b` calls `a.__eq__(b)`, which returns `True` or `False`.
```

Most small classes need the same three: `__init__`, `__repr__` and `__eq__`, each a plain walk over the attributes. Python can write them for you.

```term dataclass
a class with `@dataclass` on the line above it, whose body lists its attributes as `name: kind`. From that list Python writes `__init__`, `__repr__` and `__eq__`.
```

```term decorator
a line that starts with `@` above a `class` or a `def`. The finished class or function is handed to the function named there, and what comes back keeps the name.
```

The `kind` after each colon says what the attribute is meant to hold. Python does not check it. The lesson after next is about those notes.

## example
In `~/code/python`, write `special.py`. In an f-string, `!r` after a value writes it the way `repr` does, with its quotes:

```python
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

    def __repr__(self):
        return f"Book({self.title!r}, {self.pages})"

    def __eq__(self, other):
        return self.title == other.title and self.pages == other.pages


class Shelf:
    def __init__(self):
        self.books = []

    def add(self, book):
        self.books.append(book)

    def __len__(self):
        return len(self.books)


a = Book("Kokoro", 248)
b = Book("Kokoro", 248)
print(a)
print(a == b, a is b)

shelf = Shelf()
shelf.add(a)
shelf.add(Book("Emma", 474))
print(len(shelf))
print(shelf.books)
```

```bash
python3 special.py
```

```output
Book('Kokoro', 248)
True False
2
[Book('Kokoro', 248), Book('Emma', 474)]
```

`print(a)` called `a.__repr__()` and wrote the string it returned. `a == b` called `a.__eq__(b)`: inside, `self` is `a` and `other` is `b`, and the attributes are equal. They are still two objects, so `is` says `False`. `len(shelf)` called `shelf.__len__()`, which asked the list inside. The last line shows the list using each book's `__repr__` for its items.

Now the short form. Write `data.py`, and guess the fourth line before you run it:

```python
from dataclasses import dataclass


@dataclass
class Book:
    title: str
    pages: int
    done: int = 0

    def left(self):
        return self.pages - self.done


a = Book("Kokoro", 248)
b = Book("Kokoro", 248)
print(a)
print(a == b, a is b)
a.done = 30
print(a.left(), a == b)
print({a})
```

```output
Book(title='Kokoro', pages=248, done=0)
True False
218 False
Traceback (most recent call last):
  File "/home/you/code/python/data.py", line 20, in <module>
    print({a})
          ^^^
TypeError: cannot use 'Book' as a set element (unhashable type: 'Book')
```

Three lines of attributes replaced three methods. `done: int = 0` gave the third parameter of `__init__` a default value. A dataclass is still a class: `left` is a method of your own, and `a.done = 30` changed the object, after which the two books were no longer equal.

The last line is the surprise: a book cannot go into a set. The lesson on hash tables gave the rule that explains it. Equal values must have equal hashes, or the table looks in the wrong place. An object's first hash comes from where it sits in memory, so `a` and `b` would be equal with different hashes. Python does not let that happen: a class that defines `__eq__` loses its hash. A dataclass gets one back by promising not to change. Write `@dataclass(frozen=True)` and the attributes cannot be assigned after the object is made, the hash is worked out from them, and `{a, b}` holds one book.

## deeper
Every sign and built-in function you have used on a value is a call to a special method of that value:

```picture
 you write          Python calls             a plain class answers
 ---------------    ---------------------    -----------------------
 print(a)           a.__str__(), or else     <__main__.Book object
                    a.__repr__()             at 0x7f...>
 a == b             a.__eq__(b)              the same as  a is b
 len(a)             a.__len__()              TypeError
 a < b              a.__lt__(b)              TypeError
 a + b              a.__add__(b)             TypeError
 for x in a:        a.__iter__()             TypeError
```

The built-in kinds have no back door: `(3).__add__(4)` is 7, and `"moon".__len__()` is 4. This is the dot rule of the last lesson once more, since `a.__len__()` is `Book.__len__(a)`.

`print` tries `__str__` first, a text meant for the people who use a program, and falls back to `__repr__`, a text meant for the person who writes it. With only `__repr__`, both are served. An `if` asks too: with no other answer it calls `__len__`, so an empty `Shelf` counts as false, as an empty list does.

`sorted(shelf.books)` stops with a `TypeError`, because a book has no `__lt__`. The `key=` of the lesson on sorting is usually the better answer: `sorted(shelf.books, key=lambda b: b.pages)` says which order you mean.

```term inheritance
`class Child(Parent):` makes a class that starts with everything the parent has. The search behind a dot goes from the object to its class, and then on to the parent.
```

You have used inheritance without writing any. `FileNotFoundError` is a child of `OSError`, and the error names you have caught so far are all descendants of `Exception`. `class TooLong(ValueError): pass` makes an error of your own, and `except ValueError` catches it, because the question "is this a ValueError?" climbs the same chain. Past that, be slow to inherit. `class Shelf(list)` would get `len` for nothing, and with it `sort`, `reverse`, `clear` and every other method of a list, to be called by anyone. The `Shelf` of the example holds a list as an attribute and offers only what it defines. Inherit when the new thing truly is a kind of the old one. Otherwise put objects together.

## exercise
A log of hikes. Work in `~/code/python`.

1. Predict first: a class `Walk` has only `__init__(self, place, km)`, which stores both. What do `Walk("lake", 5) == Walk("lake", 5)` and `print([Walk("lake", 5)])` give?
2. Write `hikes.py`. `Hike` is a dataclass with `place: str` and `km: int`. `Log` is a plain class: `__init__` makes an empty list `self.hikes`, `add(hike)` appends, `__len__` gives the number of hikes, and `total()` returns the sum of the kilometres. Add a hike to the lake of 5 km, one to the hill of 8 km, and the lake again. Print `len(log)` and `log.total()` on one line, then `log.hikes`.
3. Predict, then add: `print(log.hikes[0] == log.hikes[2], log.hikes[0] is log.hikes[2])`.
4. Change one thing: give `Log` a `__repr__` that returns text such as `Log(3 hikes, 18 km)`. Predict what `print(log)` and `print([log])` write.
5. Predict the error of `sorted(log.hikes)`. Then print the hikes sorted by kilometres.
6. Print `len(set(log.hikes))`, the number of different hikes. It fails. Change one line so that it prints 2.

```hint
total() can be sum(h.km for h in self.hikes). In __repr__, len(self)
works inside the class too: it calls your own __len__. For step 5,
ask which special method < needs, then use key= as in the lesson on
sorting. For step 6, a set needs a hash, and a dataclass has one
only when it is frozen.
```

```answer
1. False, and something like [<__main__.Walk object at 0x7f...>].
   With no __eq__ of its own, == is true only for the same object,
   and these are two. With no __repr__, the list can show only the
   kind and the address.

2 and 3. hikes.py:

   from dataclasses import dataclass


   @dataclass
   class Hike:
       place: str
       km: int


   class Log:
       def __init__(self):
           self.hikes = []

       def add(self, hike):
           self.hikes.append(hike)

       def __len__(self):
           return len(self.hikes)

       def total(self):
           return sum(h.km for h in self.hikes)


   log = Log()
   log.add(Hike("lake", 5))
   log.add(Hike("hill", 8))
   log.add(Hike("lake", 5))
   print(len(log), log.total())
   print(log.hikes)
   print(log.hikes[0] == log.hikes[2], log.hikes[0] is log.hikes[2])

   3 18
   [Hike(place='lake', km=5), Hike(place='hill', km=8),
   Hike(place='lake', km=5)]
   True False

   (The list is one line on the screen.) The two lake hikes are
   equal, by the __eq__ the dataclass wrote, and are two objects.

4. In Log:

       def __repr__(self):
           return f"Log({len(self)} hikes, {self.total()} km)"

   print(log) writes Log(3 hikes, 18 km), and print([log]) writes
   [Log(3 hikes, 18 km)]: print and the list both ask __repr__.

5. TypeError: '<' not supported between instances of 'Hike' and
   'Hike'. sorted compares with <, and Hike has no __lt__.

   print(sorted(log.hikes, key=lambda h: h.km))

   The two lake hikes come first, then the hill.

6. TypeError: cannot use 'Hike' as a set element (unhashable type:
   'Hike'). Change the decorator to @dataclass(frozen=True). A
   frozen dataclass has a hash made from its attributes, so the
   two equal lake hikes land in one place and the set holds 2.
```

## quiz
```quiz
q: In Python, a class of your own has no `__eq__`. Two instances hold exactly the same attributes. What does `a == b` give, and why?
a: `False`. `==` calls `a.__eq__(b)`, and the `__eq__` every class starts with is true only when both sides are the very same object, as `is` is. To compare by content, write `__eq__`, or make the class a dataclass.
```

```quiz
q: How does Python's `len(x)` work for a list, and what must a class of your own have so that `len` works on its instances?
a: `len(x)` calls the method `x.__len__()` and returns its answer. A list has that method. A class of your own needs a `__len__` method that returns a whole number; without one, `len` stops with a `TypeError`.
```

```quiz
q: A Python class is written with `@dataclass` and the lines `title: str` and `pages: int`. Which methods did you not have to write, and what does `print` show for an instance?
a: `__init__`, `__repr__` and `__eq__` are written from the list of attributes. `print` shows the class name with each attribute and its value, such as `Book(title='Kokoro', pages=248)`.
```

```quiz
q: A Python dataclass instance cannot be put into a set: "unhashable type". Why does Python refuse, and what makes it possible?
a: A set finds values by their hash, and equal values must have equal hashes. A class that defines `__eq__` by content loses the hash that came from its place in memory. `@dataclass(frozen=True)` forbids changing the attributes and builds the hash from them.
```

```quiz
q: In Python, `class TooLong(ValueError): pass` defines an error of your own. A `try` block raises `TooLong` and has `except ValueError:` below it. Is it caught, and why?
a: Yes. `TooLong` inherits from `ValueError`, so an instance of it is also a `ValueError`. `except` asks whether the raised error is of the named kind or of a class built on it.
```

```quiz
q: Someone writes `class Shelf(list)` in Python to get `len` and `append` without writing them. What comes along that they did not ask for, and what is the other design?
a: Every method of a list: `sort`, `reverse`, `clear`, `pop` and the rest can now be called on a shelf by any code. The other design gives `Shelf` a list as an attribute and writes only the methods it means to offer, such as `add` and `__len__`.
```

## mistakes
- Printing inside `__repr__`. It must return a string. With a `print` and no `return` it returns `None`, and `print(a)` stops with `TypeError: __str__ returned non-string (type NoneType)`.
- Writing `@dataclass` and then attributes without a kind, as in `title = ""`. Only lines of the form `name: kind` become parameters of `__init__`. A bare assignment stays one value in the class, shared by all instances.
- Giving a dataclass attribute a list as its default, `items: list = []`. Python refuses with a `ValueError`, because that one list would be shared by every instance. Write `items: list = field(default_factory=list)`, with `field` imported from `dataclasses`.
- Expecting the kinds in a dataclass to be checked. `Book("Kokoro", "many")` is accepted, and the mistake shows later, in the first sum.
- Inheriting from a class to reuse one or two of its methods. The child gets all of them, and changes with the parent. Hold the other object as an attribute.

## recap
- Signs and built-in functions ask the object: `print` calls `__repr__`, `==` calls `__eq__`, `len` calls `__len__`.
- A plain class shows as a kind and an address, and is equal only to itself, until you write those methods.
- `@dataclass` writes `__init__`, `__repr__` and `__eq__` from a list of `name: kind` lines.
- Equal by content means no hash, unless the object is frozen.
- Inherit when one thing is a kind of another; otherwise let one object hold the other.

## next
Next: the two special methods behind every `for` loop, and functions that hand out their values one at a time.
