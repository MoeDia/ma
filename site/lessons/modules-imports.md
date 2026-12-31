---
id: modules-imports
title: Your code in more than one file
part: programming
order: 342
minutes: 26
needs: [paths-in-code]
---
## idea
Every program so far was one file. That stops working in two ways. A file of several hundred lines is hard to find anything in. And sooner or later a second program needs a function that lives in the first. Copying it gives two copies to repair, which is the trouble that functions were meant to end, one level up.

The cure is to let one file use the names of another. You have typed the line for it since the lesson on stacks: `from collections import deque`, then `import json`, then `from pathlib import Path`. Those files came with Python. The same line works on files of your own.

```term module
a Python file, seen from another file. A file measure.py is the module measure. Its functions and other top-level names can be used elsewhere.
```

```term import
`import measure` finds the file measure.py, runs it from top to bottom once, and gives your file a name, measure, for the result. The module's names are then reached with a dot: measure.words.
```

There are two other spellings. `from measure import words` runs the file the same way and gives you the one name `words`, to use without the dot. `import measure as m` gives the module a name of your choosing.

Python finds the file by walking a list of folders in order and taking the first match. The folder of the program you started comes first. After it come the folders of the modules that are installed with Python.

```term standard library
the modules that come with Python itself, such as json, csv, pathlib and collections. They are there on every PC that has Python, with nothing to install.
```

One fact has consequences: an import runs the whole file. Every `print` and every call at the top level of a module happens when it is imported. So a file that is meant to be imported should hold only `def` lines and plain values at its top level. Lines that should run only when the file itself is started go under a special `if`.

```term __name__
a name Python sets in every file it runs. In the file you started, it holds the string "__main__". In an imported file, it holds the module's own name. `if __name__ == "__main__":` is therefore true only in the file that was started.
```

## example
A module with two functions, and two lines at the bottom to try them out. `text.split()` cuts a string at its spaces and gives the list of words. In `~/code/python`, write `measure.py`:

```python
def words(text):
    return len(text.split())


def longest(text):
    return max(text.split(), key=len)


print("measure.py is running")
print(words("the old pond"))
```

Now a program that uses it. Write `report.py`, and guess how many lines it prints:

```python
import measure

line = "a frog jumps into the water"
print(measure.words(line))
print(measure.longest(line))
```

```bash
python3 report.py
```

```output
measure.py is running
3
6
jumps
```

Four lines, not two. `import measure` ran the whole of `measure.py`, the two try-out lines included, before `report.py` reached its own first print. The last two lines are the calls through the dot.

Repair the module. Replace its last two lines with:

```python
if __name__ == "__main__":
    print("measure.py is running")
    print(words("the old pond"))
```

```bash
python3 report.py
python3 measure.py
```

```output
6
jumps
measure.py is running
3
```

Imported, the module is quiet: its `__name__` is `"measure"`, so the `if` is false. Started by itself, its `__name__` is `"__main__"`, and the try-out lines run. One file now serves as a module and as a program.

Last, where the files come from. Write `where.py`:

```python
import sys
import json
import measure

for folder in sys.path:
    print(folder)
print(json.__file__)
print(measure.__file__)
```

```output
/home/you/code/python
/usr/lib/python314.zip
/usr/lib/python3.14
/usr/lib/python3.14/lib-dynload
/usr/lib/python3.14/site-packages
/usr/lib/python3.14/json/__init__.py
/home/you/code/python/measure.py
```

`sys.path` is the list of folders, and the first is the folder of the program. `json` was found in the third folder, where the standard library lives. `measure` was found in the first.

## deeper
What `import measure` does, step by step:

```picture
 import measure

 1. Was measure imported before in this run?
        yes: use the module that is already loaded, run nothing
        no:  go on
 2. Look in each folder of sys.path, in order, for measure.py
 3. Make an empty module and note it as loaded
 4. Run measure.py from top to bottom; every name it makes
    goes into the module
 5. Point the name measure, in the importing file, at the module
```

Step 1 means a module runs once in a run, however many files import it. All of them get the same module, the way two names can point at one list. Step 4 means the names of a module are simply its global names: the lesson on scope called a name made at the top level of a file global, and "global" really means "of this module". A function in `measure.py` that reads a global name finds it in `measure.py`, never in the file that imported it.

`from measure import words` does the same five steps and then points a name `words` in your file at the function. The name `measure` is not made, so `measure.longest` would be a NameError.

Step 2 explains a famous trap. Your own folder comes first. A file of yours called `random.py` or `json.py` is found before the standard library's module of that name, and hides it. Then `random.randint` stops with an AttributeError, because your file has no such name. Never give a file the name of a module you use.

Steps 3 and 4 explain what happens when two modules import each other. Say `left.py` begins with `from right import r`, and `right.py` begins with `from left import l`. A program imports `left`. It is noted as loaded, starts to run, and at once goes off to run `right`. That asks for `left`. Step 1 says it is loaded, but it has not yet reached the line that makes `l`, and Python stops with `ImportError: cannot import name 'l' from 'left'`. The cure is to make the imports point one way: move what both need into a third module.

Unlike `open`, an import does not start from the working folder. The first folder of `sys.path` is where the program's file is, so a program finds the modules beside it from anywhere. Python also keeps a translated copy of each imported module in a folder `__pycache__` beside it, as the lesson on how Python runs said. It is safe to delete.

## exercise
Work in `~/code/python`, with `measure.py` and `report.py` from the example.

1. Predict first: you add `print("name:", __name__)` as the first line of `measure.py`. What does that line print when you run `python3 measure.py`, and what when you run `python3 report.py`? Try both, then remove the line.
2. Write a module `units.py` with two functions. `to_minutes(hours, minutes)` returns the whole time in minutes. `to_hours(minutes)` returns two values, the full hours and the minutes left over. Under an `if __name__ == "__main__":` line, print `to_minutes(1, 30)` and `to_hours(135)`. Run it by itself.
3. Write `walk.py`. Import only `to_hours`, with the `from` spelling. For each of 45, 135 and 200 minutes, unpack the answer and print a line such as `135 minutes is 2 h 15 min`. Predict the three lines.
4. Predict, then change one thing: add the line `print(units.to_minutes(2, 5))` at the end of `walk.py`. What happens, and which import line would make it work? Remove the line.
5. Predict: you type `cd /` and run `python3 ~/code/python/report.py`. Does `import measure` still work? Compare it with `open("books.txt")` in the same position. Go back with `cd ~/code/python`.
6. See the trap. Run `mkdir shadow`, and in it write `random.py`, with the one line `print("this is my random.py")`, and `dice.py`, with `import random` and `print(random.randint(1, 6))`. Predict what `python3 dice.py` shows, run it there, and read the brackets in the last line. Then go back up and remove the folder with `rm -r shadow`.

```hint
// gives the whole part of a division and % what is left over.
A function returns two values with return a, b. The from spelling
makes only the name you asked for. For step 5, ask which folder is
first in sys.path, and which folder a relative path starts from.
```

```answer
1. python3 measure.py prints "name: __main__", then the two try-out
   lines. python3 report.py prints "name: measure", then 6 and
   jumps. The file you start is always called __main__.

2. units.py:

   def to_minutes(hours, minutes):
       return hours * 60 + minutes


   def to_hours(minutes):
       return minutes // 60, minutes % 60


   if __name__ == "__main__":
       print(to_minutes(1, 30))
       print(to_hours(135))

   90
   (2, 15)

3. walk.py:

   from units import to_hours

   for minutes in [45, 135, 200]:
       hours, rest = to_hours(minutes)
       print(minutes, "minutes is", hours, "h", rest, "min")

   45 minutes is 0 h 45 min
   135 minutes is 2 h 15 min
   200 minutes is 3 h 20 min

   The try-out lines of units.py did not run: it was imported.

4. NameError: name 'units' is not defined. The from spelling made
   the name to_hours and nothing else. import units at the top
   would make units.to_minutes work.

5. It works and prints 6 and jumps. The first folder Python looks
   in is the folder of report.py, wherever you are. open("books.txt")
   would fail from /, because a relative path starts from the
   working folder.

6. It prints "this is my random.py" and then stops with
   AttributeError: module 'random' has no attribute 'randint'
   followed, in brackets, by the advice to rename your random.py,
   since it has the name of a standard library module. Your file
   was found first, in the program's own folder.
```

## quiz
```quiz
q: A Python file `tools.py` has a `print("ready")` line at its top level. Another file says `import tools`. When is "ready" printed, and why?
a: At the import, before the importing file goes on. `import` runs the whole module from top to bottom, and every top-level line in it is carried out, not only the `def` lines.
```

```quiz
q: What does `if __name__ == "__main__":` do at the bottom of a Python file?
a: Its block runs only when that file is the one started with `python3`. Python sets `__name__` to "__main__" in the started file and to the module's own name in an imported one, so the block is skipped on import.
```

```quiz
q: Three files of one Python program each say `import settings`. How many times does `settings.py` run, and what do the three files share?
a: Once. Python notes each module as loaded the first time, and later imports get the module that is already there. All three names point at the same module, so a change made through one is seen through the others.
```

```quiz
q: In Python, after `from measure import words`, why does `measure.longest("a b")` stop with a NameError?
a: The `from` spelling runs the module and then makes only the name asked for, `words`. No name `measure` is made in the importing file. `import measure` makes that name.
```

```quiz
q: A Python program in a folder that also holds your own file `json.py` says `import json`, and then `json.dumps` fails. What happened?
a: Python searches a list of folders in order, and the program's own folder comes first. Your `json.py` was found before the standard library's module and hid it. Rename your file.
```

```quiz
q: Python module `a` imports `b` on its first line, and `b` imports a name from `a` on its first line. Why does that fail?
a: When `a` is imported it is noted as loaded and starts to run, but it stops at its first line to run `b`. `b` then asks `a` for a name that `a` has not made yet, because `a` is only half run. Move the shared code into a third module that both import.
```

## mistakes
- Leaving try-out lines at the top level of a module. They run in every program that imports it. Put them under `if __name__ == "__main__":`.
- Naming a file after a standard library module, such as `random.py` or `csv.py`. Your file hides the real one. Choose another name.
- Writing `import measure.py`. The line takes the module's name, without the ending: `import measure`.
- Using `from x import name` and then writing `x.other`. Only `name` was made. Import the module itself when you want the dot.
- Letting two modules import each other. One of them is only half run when the other asks for its names. Keep the imports pointing one way.

## recap
- A module is a Python file; `import` runs it once and gives a name through which its top-level names are reached.
- `import m` gives `m.name`; `from m import name` gives `name` alone; `import m as x` chooses the name.
- Python searches the folders of `sys.path` in order, the program's own folder first, then the standard library.
- An import runs every top-level line, so keep try-out code under `if __name__ == "__main__":`.
- A module runs once in a run and is shared by all that import it.

## next
Next: a tour of the standard library, the modules that are already on this PC and save you from writing common things yourself.
