---
id: return-values
title: A function can answer
part: programming
order: 260
minutes: 24
needs: [reading-tracebacks]
---
## idea
The functions you have written so far end in `print`. Their result goes to the screen, and the program itself never holds it. A function that prints an area cannot be asked for two areas to add, cannot fill a variable, and cannot serve as a `key=` for a sort. Compare `len`. `len(word)` prints nothing. It hands a number back to the line that called it, and that line decides what to do with it: print it, compare it, add 1 to it. That is what makes `len` useful everywhere.

```term return
`return value` inside a function ends the call at once and hands the value back to the line that made the call.
```

Think of a call as a blank in a line. In `x = double(4)`, Python runs the body with `n` holding 4, reaches `return n * 2`, and puts 8 into the blank. The line then goes on as if you had typed `x = 8`. A call that returns can therefore stand anywhere a value can: inside `print`, inside a sum, as an argument of another call.

`return` does two jobs in one word. It hands the value back, and it ends the call. Lines below it in the body do not run. A function may have several `return` lines, under different `if` lines; the first one that is reached ends the call.

Every call hands something back, without exception. When the body ends and no `return` was reached, Python hands back a special value.

```term None
Python's value for "nothing here". A function that reaches no return, or a bare `return`, hands back None.
```

So `print` and `return` are not two ways to do the same thing. `print` shows a value to a person, on the screen, and the program keeps nothing. `return` gives a value to the program, and the screen shows nothing. A function that works something out should return it and leave the printing to the caller. Then the same function serves a caller that wants to print, one that wants to add, and one that wants to sort.

## example
In `~/code/python`, write `double.py`. Guess the three lines:

```python
def double(n):
    return n * 2

x = double(4)
print(x)
print(double(x) + 1)
print(double(double(3)))
```

```bash
python3 double.py
```

```output
8
17
12
```

`double` printed nothing itself. On line 4 the call became 8, and `x` kept it. On line 6, `double(x)` became 16, then 1 was added, then `print` got 17. On line 7 the inner call ran first and became 6; the outer call was then `double(6)`.

Now the case that surprises. Write `half.py`, where the function prints where it should return. Guess the output before you run it:

```python
def half(n):
    print(n / 2)

x = half(10)
print(x)
print(x + 1)
```

```output
5.0
None
Traceback (most recent call last):
  File "/home/you/code/python/half.py", line 6, in <module>
    print(x + 1)
          ~~^~~
TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
```

The 5.0 came from inside `half`, during the call on line 4. The body then ended without a `return`, so the call became `None`, and that is what `x` holds. Line 5 shows it. Line 6 tried to add 1 to `None`. The traceback points at line 6, but the cause is in the function, two lines up: the value was shown and never handed back. A `NoneType` in an error message nearly always means a function that did not return what you thought.

## deeper
Python works out a line from the inside outwards, and every call in it is replaced by what it returned. Here is line 6 of `double.py`, step by step:

```picture
 print(double(x) + 1)
              |
 print(double(8) + 1)      x is looked up
       |
       |   n = 8           the call: parameters are assigned,
       |   return 16       the body runs, return ends it
       v
 print(   16     + 1)      the call is replaced by its value
 print(      17     )      the sum is worked out
                           print shows 17, and hands back None
```

The last line of the picture is true of `print` itself: it is a function that shows its arguments and returns `None`. So `print(print("a"))` writes `a` and then `None`.

This gives a rule for the methods you know. A method that builds something new returns it: `sorted(names)`, `word.upper()`. A method that changes its object in place returns `None`, because the object you already hold is the result: `names.sort()`, `names.append("x")`. That is the whole story behind the lost list in the lesson on sorting.

Because `return` ends the call, it also ends any loop it stands in. A search can stop at the first hit: loop over the values, and `return` the first one that fits. If the loop finishes without a hit, the body ends, and the caller gets `None`. The caller can ask `if result is None:`. There is only one `None` object, so `is` from the lesson on names is the exact question.

A `lambda` is a function whose body is one `return`. `lambda pair: pair[1]` and a `def second(pair):` with the body `return pair[1]` do the same work, and `key=second` sorts as the lambda did.

To hand back two values, return a tuple: `return low, high`. The caller takes it apart the way a loop over `.items()` does: `low, high = span(nums)`.

A function that only takes arguments and returns a value, and changes nothing else, can be understood, reused and checked alone: call it and look at the answer. That is the reason to prefer returning.

## exercise
Work in `~/code/python`.

1. Predict first: a function `show(n)` has the body `print(n + 1)`. What are the two lines printed by `y = show(1)` followed by `print(y)`?
2. Write `area.py`. Define `area(width, height)` that returns the width times the height. Below it, keep `area(3, 4)` in `x` and print `x`. Then print `area(5, 5) + 1`. Predict both lines, then run it.
3. Predict, then change one thing: write `print(width * height)` in the body in place of the `return` line. What does the run show now, line by line? Put `return` back.
4. Add a function `first_long(titles)` that returns the first title longer than 5 letters. Print what it gives for `["Emma", "Kokoro", "Ulysses"]`, then for `["Emma", "Ran"]`. Predict both.
5. Three rooms are tuples of width and height: `[(3, 4), (5, 1), (2, 2)]`. Write `room_area(room)`, which returns the area of one such tuple, and use it as the `key=` to print the rooms sorted by area, then the largest room.

```hint
A return inside a loop ends the loop and the call together. When no
title fits, the loop ends, the body ends, and nothing was returned.
For step 5 the parts of a tuple are room[0] and room[1], and key=
takes the function's name without brackets.
```

```answer
1. 2, then None. show prints 2 during the call and returns nothing,
   so y holds None.

2. area.py:

   def area(width, height):
       return width * height


   x = area(3, 4)
   print(x)
   print(area(5, 5) + 1)

   12
   26

3. 12, None, 25, and then a traceback that ends in
   TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
   The 12 is printed inside the first call, and x holds None. The
   25 is printed inside the second call, which then becomes None,
   and None + 1 fails.

4. def first_long(titles):
       for title in titles:
           if len(title) > 5:
               return title


   print(first_long(["Emma", "Kokoro", "Ulysses"]))
   print(first_long(["Emma", "Ran"]))

   Kokoro
   None

   The return on Kokoro ended the loop, so Ulysses was never
   looked at. In the second list nothing fits, the loop ends, and
   the function reaches its end without a return.

5. def room_area(room):
       return room[0] * room[1]


   rooms = [(3, 4), (5, 1), (2, 2)]
   print(sorted(rooms, key=room_area))
   print(max(rooms, key=room_area))

   [(2, 2), (5, 1), (3, 4)]
   (3, 4)

   sorted called room_area once on each room and compared the
   answers 12, 5 and 4. It could not do that with a function that
   prints.
```

## quiz
```quiz
q: A Python function `half(n)` has the body `print(n / 2)` and no return. After `x = half(10)`, what is on the screen and what does `x` hold?
a: The screen shows 5.0, printed during the call. `x` holds None: the body ended without reaching a `return`, and a call that returns nothing becomes None.
```

```quiz
q: In Python, what is the difference between `print(value)` and `return value` at the end of a function?
a: `print` shows the value on the screen, and the calling line gets None. `return` ends the call and hands the value to the calling line, which can store it or use it; the screen shows nothing.
```

```quiz
q: A Python traceback ends with `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'` on the line `total = price(3) + 1`. What is the likely mistake, and where?
a: The function `price` did not return a value, so the call became None. The mistake is inside `price`: it prints its result, or one of its paths ends without a `return`. The line in the traceback only met the None.
```

```quiz
q: A Python function loops over a list and has `return item` under an `if` inside the loop. The list has ten items and the third one fits. How many items are looked at, and what if none fits?
a: Three. `return` ends the call at once, and the loop with it. If none fits, the loop ends, the body ends without a return, and the caller gets None.
```

```quiz
q: In Python, why does `names = names.sort()` leave `names` as None, while `names = sorted(names)` works?
a: `.sort()` changes the list in place and returns None, since the list you hold is already the result. `sorted` builds a new list and returns it. Methods that change in place return None; functions that build something new return it.
```

```quiz
q: In Python, `def double(n):` returns `n * 2`. In which order are the calls in `print(double(double(3)) + 1)` worked out, and what is printed?
a: From the inside out. The inner `double(3)` becomes 6, then `double(6)` becomes 12, then 1 is added, and `print` shows 13.
```

## mistakes
- Printing where a value should be returned. The screen looks right, and the caller gets `None`. Return the value, and print at the place of the call.
- Writing lines under a `return` in the same block. They never run, because `return` ends the call. Put them before it.
- Calling a function and not using its answer. `area(3, 4)` alone works out 12 and drops it. Keep it in a name, or use it in the same line.
- Forgetting that a path through the body has no `return`. An `if` that returns in one case and nothing in the other hands back `None` in the other. Make every path return what the caller expects.
- Returning from inside a loop when the loop should finish. The first turn that reaches `return` ends everything. Collect the values in the loop and return after it.

## recap
- `return value` ends the call and puts the value where the call stood; the rest of the line goes on with it.
- A call that reaches no `return` becomes `None`, and a `NoneType` error usually points back to such a function.
- `print` is for a person at the screen; `return` is for the program.
- Calls are worked out from the inside outwards, each replaced by its value.
- A function that returns can be stored, added, compared and used as a `key=`; a function that prints cannot.

## next
Next: scope, which explains where the names inside a function live, and why `return` is the way out for a value.
