---
id: if-else
title: A program that chooses
part: programming
order: 140
minutes: 22
needs: [input]
---
## idea
Every program so far ran every one of its lines, from the top down, the same way each time. Now that a program can read an answer, that is not enough: a door opens for one age and stays closed for another. The program must be able to skip lines, depending on a value.

```term condition
an expression that is worked out to `True` or `False`, such as `age >= 18`. It is a question about values with a yes or no answer.
```

A condition is built with a comparing sign. `>=` asks "at least" and `>` asks "more than". `<` asks "less than" and `<=` asks "at most". `==` asks "equal" and `!=` asks "not equal". Mind the two equals signs: one `=` is an assignment, two ask a question.

```term block
a run of lines indented by the same amount under a line that ends with a colon. The lines of a block are run together, or skipped together.
```

`if` is a statement that holds other statements. Python runs it in three steps. First it works out the condition. If the value is `True`, it runs the block under `if` and skips the block under `else`. If it is `False`, it skips the first block and runs the one under `else`. Either way it then goes on with the first line after the whole thing. Exactly one of the two blocks runs, never both and never neither.

The indent is how Python knows what belongs to the block: four spaces at the start of each of its lines. The first line that is back at the old indent ends the block. Nothing else marks the end. So the spaces at the start of a line carry meaning in Python: moving a line in or out changes what the program does.

For more than two ways, `elif` adds another condition between `if` and `else`. Python tests the conditions from the top and runs the block of the first one that is true. The rest are not even looked at. `else` needs no condition: it takes whatever is left, and it may be left out.

## example
In `~/code/python`, write `gate.py`, a door that opens from 18. After a line that ends with a colon, Neovim indents the next line by itself. When you type `else:`, it moves that line back under the `if`. To end a block yourself, press Backspace once at the start of the new line.

```python
age = 15
if age >= 18:
    print("open")
else:
    print("closed")
print("bye")
```

```bash
python3 gate.py
```

```output
closed
bye
```

Follow the lines that ran: 1, then 2, where `15 >= 18` was worked out to `False`, then 5, then 6. Line 3 was skipped. Line 6 has no indent, so it belongs to neither block and runs whatever the answer was. Change line 1 to `age = 20` and the lines are 1, 2, 3, 6: `open`, then `bye`.

Now the case that surprises. Write `chain.py` with three ways, and predict what it prints for 40:

```python
age = 40
if age >= 16:
    print("soon")
elif age >= 18:
    print("open")
else:
    print("closed")
```

```output
soon
```

A person of 40 is told `soon`. Both conditions are true for 40, but Python took the first true one and never looked at the second. No age can ever reach `open` here, because every number that is at least 18 is also at least 16. In a chain, the order of the tests is part of the logic: put the narrowest test first.

## deeper
The chain with its tests in the right order, a question in front and a goodbye after it, drawn as the paths a run can take:

```picture
              age = int(input("age? "))
                        |
                 age >= 18 ? --- True ---> print("open") ----+
                        | False                              |
                 age >= 16 ? --- True ---> print("soon") ----+
                        | False                              |
                        +----------------> print("closed") --+
                                                             |
                                          print("bye") <-----+
```

Every run goes down exactly one of the three paths, and all three meet again at the line after the chain. The program still only moves downwards through the file. `if` lets it skip lines; it never goes back.

A condition is an ordinary expression, and its value is of a type of its own, `bool`, which has only the two values `True` and `False`. You can print it or give it a name:

```bash
python3 -c 'age = 15; adult = age >= 18; print(adult, type(adult))'
```

```output
False <class 'bool'>
```

Indentation is part of the form of a program, so it is checked in the first pass, before anything runs. A block that is missing, or a line whose indent matches nothing above it, is an IndentationError, and not one line runs. But a line with the wrong indent can still make a well formed program. Then there is no error at all: the line belongs to another block, or to none, and runs at the wrong times. Only reading the indents shows it.

Two `if` statements in a row are not the same as `if` with `elif`. Each `if` starts a new decision, and each is tested. For 40, `if age >= 16:` and then a second `if age >= 18:` run both blocks. `elif` belongs to the `if` above it and is only tested when everything before it was false.

## exercise
Work in `~/code/python`.

1. Predict `True` or `False` for `3 > 3`, `3 >= 3` and `"a" == "a"`. Check each with `python3 -c 'print(3 > 3)'` and so on.
2. Write `door.py`. Ask `age? ` and convert the answer to a number. If it is 18 or more, print `open`. Otherwise print `closed`. After that, with no indent, print `bye`. Run it three times, with 5, 18 and 40, and say what you expect before each.
3. Add a third way: print `soon` for 16 and 17. Predict the output for 17 and for 18, then try both.
4. Change one thing: indent the line `print("bye")` by four spaces. Predict what the program prints for 40 and for 5, then try both.

```hint
The test for open is age >= 18. The new test goes between the if
block and else, as elif age >= 16: and it must come second. In step
4, ask which block the line belongs to now.
```

```answer
1. False, True, True. 3 is not more than 3, but it is at least 3.

2. door.py:

   age = int(input("age? "))
   if age >= 18:
       print("open")
   else:
       print("closed")
   print("bye")

   5 gives closed, 18 gives open, 40 gives open, and each run ends
   with bye. 18 itself counts, because the sign is >= and not >.

3. age = int(input("age? "))
   if age >= 18:
       print("open")
   elif age >= 16:
       print("soon")
   else:
       print("closed")
   print("bye")

   17 gives soon, 18 gives open. For 18 both tests would be true;
   the first one wins, which is why the test for 18 comes first.

4. For 40 it prints open and nothing more. For 5 it prints closed,
   then bye. The line now belongs to the else block, so it runs
   only when that block runs. Python reports no error: the program
   is well formed, it only says something different.
```

## quiz
```quiz
q: A Python program has `if age >= 18:` with `print("open")` under it, and `else:` with `print("closed")`. What is printed for an age of exactly 18, and what would `>` change?
a: open, because `>=` means "at least" and 18 is at least 18. With `>` the condition would be False for 18, and the else block would print closed.
```

```quiz
q: A Python chain tests `if age >= 16:` first and `elif age >= 18:` second. What runs for an age of 40, and why?
a: Only the first block. Python tests the conditions from the top and runs the block of the first true one; the others are never looked at. The block for 18 can never run, so the narrower test must come first.
```

```quiz
q: In a Python program, a line that should run only when a condition is true runs every time, and there is no error. What is the likely cause?
a: The line is not indented under the `if`, so it is not part of the block. It stands after the whole `if` statement and runs whatever the condition was.
```

```quiz
q: In Python, what is the difference between `age = 18` and `age == 18`?
a: One equals sign is an assignment: it makes the name `age` refer to 18. Two ask a question: is the value of `age` equal to 18? The answer is True or False, and nothing is changed.
```

```quiz
q: For a value that makes both conditions true, how many blocks run with two separate Python `if` statements, and how many with `if` followed by `elif`?
a: Two with separate `if` statements, because each is its own decision and each is tested. One with `if` and `elif`: an `elif` is tested only when everything above it in the chain was false.
```

```quiz
q: Python refuses a file with an IndentationError on line 8, and the `print` on line 1 did not run either. Why?
a: Indentation is part of the form of a program. Python checks the form of the whole file before it runs anything, so a mistake of form anywhere stops the run before the first line.
```

## mistakes
- One `=` in a condition: `if age = 18:` is a SyntaxError, and Python asks whether you meant `==`. One sign assigns, two compare.
- A missing colon at the end of an `if`, `elif` or `else` line. Python reports `SyntaxError: expected ':'`.
- Uneven indents. Every line of a block starts with the same four spaces; one with three or five is an IndentationError.
- Testing the wide case first in a chain. The narrow case below it can never run. Order the tests from narrow to wide.
- Writing a second `if` where `elif` was meant. Both blocks can then run for one value.

## recap
- A condition is an expression with the value `True` or `False`.
- `if` runs its block when the condition is true and `else` runs its block when it is not: exactly one of the two.
- A block is the lines indented under a colon; the indent alone decides what belongs to it.
- In a chain with `elif`, the first true condition wins and the rest are skipped.

## next
Next: a small project that puts `input`, numbers and `if` together to share a bill.
