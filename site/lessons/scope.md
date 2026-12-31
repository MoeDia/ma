---
id: scope
title: A name lives in a place
part: programming
order: 270
minutes: 24
needs: [return-values]
---
## idea
The lesson on arguments said that parameters are made when a call starts and are gone when it ends. This lesson says where they live in between, and why.

Start with the problem. The lesson on variables described a table of names. If a whole program had only one such table, every function would share it. A function that used a name `total` or `i` for its own work would overwrite any `total` or `i` elsewhere. Before calling any function, yours or somebody else's, you would have to read its body to learn which names it touches. Functions exist so that you do not have to read the body.

So Python gives every call a table of its own.

```term scope
the part of a program in which a name can be used. Each name belongs to one table, and the table decides the scope.
```

```term local name
a name in the table of one call: its parameters, and every name assigned in the body. It exists only while that call runs.
```

```term global name
a name in the table of the file: everything assigned at the left edge, outside all functions, including the functions themselves.
```

Two rules decide everything.

Reading a name: Python looks in the local table of the running call first. If the name is not there, it looks in the global table of the file. If it is not there either, it looks among the names that Python itself brings, such as `print` and `len`. The first table that has the name answers.

Assigning to a name: inside a function, an assignment always makes or moves a local name. It never touches a global one, even one with the same spelling.

Together they mean that a function can see out, and nothing can see in. The body may read a global name. No line outside can read a local one, and when the call returns, its whole table is thrown away. Values cross the wall in two official places only: arguments on the way in, and `return` on the way out.

## example
In `~/code/python`, write `totals.py`, with two names called `total`. Guess both lines:

```python
total = 100

def count_books(books):
    total = 0
    for book in books:
        total = total + 1
    return total

print(count_books(["Ulysses", "Kokoro", "Emma"]))
print(total)
```

```bash
python3 totals.py
```

```output
3
100
```

The function counted to 3, and the `total` at the top still holds 100. Line 4 is an assignment inside a function, so it made a local `total`. Lines 4 and 6 worked on that one. The global `total` was never read and never moved. The only thing that came out of the call was the 3, through `return`.

Now the case that surprises. Write `counter.py`. One function only reads the global `count`; the other tries to raise it. Guess what happens:

```python
count = 0

def show():
    print("count is", count)

def add_one():
    count = count + 1

show()
add_one()
```

```output
count is 0
Traceback (most recent call last):
  File "/home/you/code/python/counter.py", line 10, in <module>
    add_one()
    ~~~~~~~^^
  File "/home/you/code/python/counter.py", line 7, in add_one
    count = count + 1
            ^^^^^
UnboundLocalError: cannot access local variable 'count' where it is not
associated with a value
```

(The last line is one long line on your screen.) `show` works: `count` is not in its local table, so the global one answers. `add_one` assigns to `count`, and that makes `count` a local name for the whole body. The right side is worked out first, as always, and reads the local `count`, which has no value yet. The marks sit under exactly that word. Python did not fall back to the global 0, because inside this function `count` means the local name.

## deeper
During the call on line 9 of `totals.py`, three tables exist, and a name is looked up through them from the inside outwards:

```picture
 +-- names Python brings ---------------------------------------+
 |   print   len   sorted   sum   ...                           |
 |  +-- global: the file totals.py --------------------------+  |
 |  |   total -> 100     count_books -> a function           |  |
 |  |  +-- local: this call of count_books ---------------+  |  |
 |  |  |   books -> the list    total -> 3    book -> ... |  |  |
 |  |  +--------------------------------------------------+  |  |
 |  +--------------------------------------------------------+  |
 +--------------------------------------------------------------+

   reading a name:  local first, then global, then Python's own
```

Python decides which names are local when it reads the `def`, before any call: every name that is assigned anywhere in the body is local in all of the body. That is the rule behind the UnboundLocalError.

The lookup order has a second consequence. If you write `sum = 10` at the top of a file, the name `sum` now exists in the global table, and the lookup stops there. A later `sum([1, 2])` stops with `TypeError: 'int' object is not callable`. Python's own `sum` is still in the outer table, hidden behind yours. Do not reuse the names `list`, `sum`, `max`, `len`, `input` or `id` for your own values.

The wall is around names, not around objects. The rule about assignment says nothing about `append`. A function whose body says `log.append(text)` assigns to no name. It reads `log`, finds the global list, and changes that object, and the whole file sees the change. This is the lesson on names once more: moving a name is local, changing an object is seen by all who point at it.

Only a function body has a table of its own. The blocks of `if`, `for` and `while` do not: a name assigned inside them belongs to whatever surrounds them, which is why a loop name is still there after the loop. A comprehension is the one other place with its own small table, which is why its loop name is gone.

Python has a word, `global count`, that makes an assignment in a body mean the global name. It works, and it brings back the problem this lesson started with: a call that changes names the caller cannot see in the call. Take the value in as an argument and hand the new one back: `count = add_one(count)`.

## exercise
Work in `~/code/python`. Step 1 uses the first of these files, and step 5 the second:

```python
name = "Aiko"

def greet():
    name = "Ren"
    print(name)

greet()
print(name)
```

```python
log = []

def note(text):
    log.append(text)

note("a")
note("b")
print(log)
```

1. Predict first: which two lines does the first file print? Then save it as `greet.py` and run it.
2. Predict, then change one thing: delete the line `name = "Ren"`. What are the two lines now, and which table answers inside `greet`?
3. Predict: add `print(book)` as the last line of `totals.py`. The loop in the function made `book`. What does Python say, and why?
4. Repair `counter.py` without the word `global`: `add_one` takes the old count as an argument and returns the new one. Call it twice and print `count`.
5. Predict what the second file prints, and explain why it needs neither `return` nor `global`.

```hint
For each name in a body, ask two things. Is it assigned anywhere in
this body? Then it is local. If not, the read goes outwards to the
file. And: does the line move a name, or change an object?
```

```answer
1. Ren, then Aiko. The assignment inside greet made a local name;
   print(name) in the body found that one first. The last line is
   outside, where only the global name exists.

2. Aiko, then Aiko. With no assignment in the body, name is not
   local. The read goes outwards and the global table answers.

3. NameError: name 'book' is not defined. Did you mean: 'bool'?
   book was a local name of the call. The table of that call was
   thrown away when it returned. (Python's guess, bool, is one of
   its own names and has nothing to do with the bug.)

4. counter.py:

   count = 0

   def add_one(n):
       return n + 1

   count = add_one(count)
   count = add_one(count)
   print(count)

   2

   The function touches only its own name n. The assignments to
   count are at the left edge, where count is the global name.

5. ['a', 'b']. The body assigns to no name, so log is not local:
   the read finds the global list. append then changes that
   object. No name was moved, so no rule about assignment applies.
```

## quiz
```quiz
q: A Python file has `total = 100` at the top. A function's body says `total = 0` and then adds to it. After the function is called, what does the top-level `total` hold, and why?
a: 100. An assignment inside a function makes a local name in that call's own table. It has the same spelling as the global name and is a different name. The local one is thrown away when the call ends.
```

```quiz
q: In Python, a global `count = 0` exists, and a function's body is the single line `count = count + 1`. Calling it stops with UnboundLocalError. Why does Python not use the global 0 on the right side?
a: Because the body assigns to `count`, that name is local in the whole body. The right side is worked out first and reads the local `count`, which has no value yet. Python never mixes the two tables for one name in one function.
```

```quiz
q: In which order does Python look for a name that is read inside a function?
a: First among the local names of the running call, then among the global names of the file, then among the names Python itself brings, such as `print` and `len`. The first place that has the name answers.
```

```quiz
q: A Python file says `sum = 10` near the top and later `sum([1, 2])`, which stops with "'int' object is not callable". What happened to the real `sum`?
a: Nothing; it is hidden. The lookup finds the global name `sum`, which points at 10, before it reaches Python's own names. Choosing another name for the variable brings the real `sum` back.
```

```quiz
q: A Python function's body is `log.append(text)`, where `log` is a list made at the top of the file. The function has no `return`. Why does the top-level list still grow with every call?
a: The body does not assign to `log`, so the name is not local; the read finds the global list. `append` changes that object in place. Scope limits where names can be moved, not which objects can be changed.
```

```quiz
q: In Python, a `for` loop at the top level of a file and a function body both assign to a name `item`. After both have run, which `item` can a later top-level line read, and why?
a: Only the loop's. A `for` block has no table of its own, so its name belongs to the file and keeps its last value. The function's `item` was local to the call and went with it.
```

## mistakes
- Expecting a name made in a function to exist after the call. Its table is gone, and you get a NameError. Return the value and keep it in a name.
- Assigning to a global name inside a function to change it. That makes a local name, or an UnboundLocalError when the right side reads it first. Hand the value in, return the new one, and assign at the place of the call.
- Reading a local name of one function from another. Each call has its own table. Pass the value as an argument.
- Naming a variable `list`, `sum`, `max` or `input`. Your name hides Python's own, and a later call of it fails as "not callable". Pick a name that says what the value is.
- Reading many global names inside functions. It works, and the function can then not be understood or reused alone. Hand in what it needs as arguments.

## recap
- Every call has its own table of local names, made at the start of the call and thrown away at its end.
- A read looks local first, then global, then among Python's own names.
- An assignment in a function is always local, and it makes the name local in the whole body.
- Values go in as arguments and come out by `return`; objects that both sides point at can still be changed in place.
- Only functions and comprehensions have their own table; `if` and loop blocks do not.

## next
Next: a project that builds a weather table from small functions, each with its own names and each handing back one value.
