---
id: functions
title: A function names a piece of work
part: programming
order: 230
minutes: 22
needs: [loops]
---
## idea
Your programs so far ran from the top line to the bottom, and every piece of work stood where it was needed. That breaks down as soon as the same work is needed in three places. You copy the lines, and now a change must be made three times, and the one copy you forget is a bug. A long file has a second problem: ten lines in a row do not say what they are for.

You have been using the cure since the first lesson. `print`, `len`, `input` and `sorted` are pieces of work that somebody wrote once and gave a name. You run them by name and never see their lines. Python lets you add your own.

```term function
a block of work with a name. It is written once, and runs each time it is called.
```

```term def
the word that makes a function. `def tea():` is followed by an indented block, the body. Running the def line stores the body under the name tea. It does not run the body.
```

```term call
the name of a function with round brackets after it: tea(). Python runs the body from its first line to its last, then goes on with what follows the call.
```

The `def` line has the same shape as `if` and `for`: a colon at the end, and the block indented under it. But where `if` and `for` run their block at once, `def` only stores it. Nothing in the body happens until a call.

Two things follow. A function must be defined before it is called, in time: Python runs a file from the top, and a name exists only after the line that makes it has run. And the brackets matter. `tea()` is a call. `tea` alone is the function itself, the same kind of value you handed over as `key=len`.

Name a function after what it does, in small letters with underscores between the words: `make_tea`, `count_votes`. A good name lets the caller read the program without opening the body.

## example
In `~/code/python`, write `kettle.py`. Two lines of work get a name and are done twice. Guess the six lines of output, in order:

```python
def tea():
    print("boil the water")
    print("pour")

print("start")
tea()
tea()
print("end")
```

```bash
python3 kettle.py
```

```output
start
boil the water
pour
boil the water
pour
end
```

`start` comes first, though the two prints of the body stand above it in the file. Line 1 made the function and skipped its body. The first thing that printed was line 5. Each call then ran the whole body and came back.

Now the case that surprises. Change the file to this, with a body that cannot work, and guess what happens:

```python
def tea():
    print("boil the water")
    print(no_such_name)

print("start")
print(tea)
tea
print("end")
```

```output
start
<function tea at 0x7f52a1b2c3d0>
end
```

No error, though the body uses a name that does not exist. A body is not run until a call, so Python never reached the bad line. `print(tea)` shows what the name holds: a function, and where it sits in memory, a number that differs on every run. The line with `tea` alone is the classic slip: it looks up the function and does nothing with it. No brackets, no call. Add `tea()` as a last line and the error appears at last: `NameError: name 'no_such_name' is not defined`.

## deeper
A call is a jump with a way back. Python notes the line it is on, goes to the first line of the body, runs to the end of the body, and returns to the noted place. Here is `kettle.py` with the order in which its lines run:

```picture
 line                               order in which it runs
  1   def tea():                    1st  (stores the body, skips it)
  2       print("boil the water")   3rd, and again 5th
  3       print("pour")             4th, and again 6th
  4
  5   print("start")                2nd
  6   tea()     --> jumps to line 2, comes back      (first call)
  7   tea()     --> jumps to line 2, comes back      (second call)
  8   print("end")                  7th
```

`def` is an assignment in other clothes. It builds a function object and points the name `tea` at it, exactly as `tea = 5` would point the name at a number. Everything from the lesson on names holds. `other = tea` makes a second name for the same function, and `other()` calls it. A second `def tea():` lower in the file moves the name to a new function, and the old body is gone.

This also settles what "before" means. A body may call a function that is defined further down the file:

```picture
 def breakfast():
     tea()            <-- looked up only when breakfast() runs
     print("eat")

 def tea():
     print("pour")

 breakfast()          <-- by now both names exist
```

The name `tea` inside `breakfast` is looked up when that line runs, not when it is read. By the time of the call on the last line, both `def` lines have run. Move `breakfast()` up between the two `def` blocks and it stops with a NameError, because `tea` is not made yet at that moment.

Python does check one thing in advance: the shape. Before it runs any line, it reads the whole file, and a missing colon or a `def` with no indented body stops everything with a SyntaxError or an IndentationError. A wrong name is not a matter of shape, so it is found only when its line runs.

## exercise
Work in `~/code/python`. Step 1 is about a file with these four lines:

```text
def a():
    print("one")
print("two")
a()
```

1. Predict first: which two lines does that file print, top one first?
2. Write `welcome.py`. Define a function `greet` whose body prints `Welcome`, then `Have a good day`. Below it, at the left edge, call it on three lines. Predict the number of lines, then run it.
3. Change one thing: the second line should say `Enjoy your stay`. In how many places do you edit? Run it.
4. Predict, then try: move the first `greet()` line to the very top of the file, above the `def` (in nvim, `dd` cuts a line, `gg` goes to the top, `P` puts the line above the cursor). What is the last line of the error, and why? Move the line back.
5. Predict whether this works: at the top of the file, above `greet`, add a function `day` whose body calls `greet()`, prints `work`, and calls `greet()` again. Replace the three calls at the bottom with one `day()`.

```hint
A def line only stores the body. Ask of every line: has the line
that makes this name already run at this moment? For step 5, the
moment that counts is when day() is called, not where day is written.
```

```answer
1. two, then one. The def stores the body of a. The first line
   that prints is print("two"); then a() runs the body.

2. welcome.py:

   def greet():
       print("Welcome")
       print("Have a good day")

   greet()
   greet()
   greet()

   It prints six lines: the two lines, three times.

3. One place, the second print in the body. All three calls change,
   because all three run the same body.

4. NameError: name 'greet' is not defined
   Python runs the file from the top. On line 1 the def below has
   not run yet, so the name does not exist at that moment.

5. It works:

   def day():
       greet()
       print("work")
       greet()

   def greet():
       print("Welcome")
       print("Enjoy your stay")

   day()

   Welcome
   Enjoy your stay
   work
   Welcome
   Enjoy your stay

   greet is written below day, but the name is looked up when the
   line inside day runs. That happens during day(), on the last
   line, when both def lines have already run.
```

## quiz
```quiz
q: A Python file starts with `def tea():` and a body of two print lines, followed by `print("start")`. Nothing else. What does it print, and why?
a: Only start. A `def` line stores its body under the name and does not run it. The body runs only when the function is called with `tea()`, and this file never calls it.
```

```quiz
q: In Python, what is the difference between writing `tea` and `tea()` on a line, for a function named tea?
a: `tea()` calls the function: its body runs. `tea` alone only names the function object; nothing runs and nothing is shown. The brackets are what make a call.
```

```quiz
q: A Python function's body contains a misspelled variable name. The file runs without any error. How is that possible?
a: The function was never called. A wrong name is found only when its line runs, and a body runs only during a call. Python checks in advance only the shape of the code, such as colons and indents.
```

```quiz
q: In a Python file, function `a` is defined first and its body calls function `b`, which is defined below it. The call `a()` is the last line of the file. Does it work, and why?
a: Yes. The name `b` is looked up when the line inside `a` runs, which is during the call on the last line. By then both `def` lines have run, so both names exist. Only the call must come after both.
```

```quiz
q: Why is it better to put five lines that are needed in three places of a Python program into a function, instead of copying them?
a: The work then exists once. A change or a repair is made in one place and every call gets it, where three copies can drift apart. The name also tells the reader what the lines are for.
```

## mistakes
- Forgetting the brackets. `tea` alone looks up the function and runs nothing, with no error to tell you. Write `tea()`.
- Calling a function on a line that runs before its `def` line. The name does not exist yet, and Python stops with a NameError. Put the `def` blocks at the top and the calls below.
- Expecting a `def` to do the work. It only stores it. If a program prints nothing, check that something calls the function.
- Forgetting the colon after `def tea()`, or the indent under it. Python reads the whole file first and stops with a SyntaxError or an IndentationError before it runs a single line.
- Using one name for two functions. The second `def` moves the name, and the first body can no longer be reached.

## recap
- A function is a block of work stored under a name; `def` stores it, and a call with `()` runs it.
- A call jumps into the body, runs it to the end, and comes back to where the call was.
- `def` is an assignment: the name points at a function object, and a name must be made, in time, before it is used.
- A body is run, and its names are looked up, only during a call.

## next
Next: arguments, which let a call hand values into the body, so that one function can do its work on different things.
