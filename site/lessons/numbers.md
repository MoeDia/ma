---
id: numbers
title: Numbers share work by a rule
part: programming
order: 110
minutes: 22
needs: [variables]
---
## idea
A program that keeps a shelf, a bill or a score has to calculate. Text cannot do that: `"7"` is a character, and Python will not add to it. Numbers are a second kind of value, written without quotes, and Python does arithmetic with them.

```term type
the kind of a value. The type decides what can be done with the value. `type(7)` tells you a value's type.
```

There are two types of number.

```term integer
a whole number, written with digits only: `7`, `0`, `-3`. Its type is called `int`. It is always exact.
```

```term float
a number with a decimal point: `3.5`, `7.0`. Its type is called `float`.
```

```term operator
a sign that makes a new value from the values beside it, such as `+` or `//`.
```

`+` adds, `-` takes away, `*` multiplies, and `**` raises to a power: `2 ** 3` is 8. Division comes in three forms, because sharing has more than one answer. `/` divides exactly and always gives a float, even when nothing is left over: `6 / 2` is `3.0`. `//` gives only the whole part, and `%` gives what is left over.

```term remainder
what is left after the whole parts have been shared out. Seven shared between two is 3 each with 1 left: `7 // 2` is 3 and `7 % 2` is 1.
```

Those two belong together: the whole part times the divider, plus the remainder, always gives the first number back. 3 times 2, plus 1, is 7.

The order is the one from school. `**` comes first, then `*`, `/`, `//` and `%`, then `+` and `-`. Brackets come before everything, and signs of the same rank go from left to right. So `2 + 3 * 4` is 14, and `(2 + 3) * 4` is 20.

A name in a sum is looked up first, then the arithmetic is done. The result is a new value. No name is changed by taking part in a sum: only an assignment moves a name.

## example
Seven sweets, shared between two. In `~/code/python`, write `sweets.py` and guess the last two lines before you run it:

```python
sweets = 7
print(sweets // 2)
print(sweets % 2)
print(sweets / 2)
print(6 / 2)
print(sweets)
```

```bash
python3 sweets.py
```

```output
3
1
3.5
3.0
7
```

Each gets 3 whole sweets, 1 is left, and an exact half is 3.5. `6 / 2` prints `3.0`, with a point: one slash always gives a float, and a float shows its point. The last line prints 7. Four lines used `sweets` in a sum and none of them changed it, because none was an assignment.

To change a name by its own value, assign. Write `grow_pages.py` and trace it on paper first: one row a line, with the value of `pages` after it.

```python
pages = 10
pages = pages + 5
pages = pages * 2
print(pages)
```

```output
30
```

Line 2 works out its right side with the old value: 10 + 5 is 15. Then the name moves to 15. Line 3 starts from 15, not from 10: 15 times 2 is 30. The same two steps as in the last lesson, twice.

## deeper
The rule that ties `//` and `%` together also decides a case that surprises. What is `-7 // 2`? Exact division gives -3.5, and many expect -3. Python gives -4.

```picture
        -4      -3.5      -3              3      3.5       4
 --------+--------+--------+--- ... ------+--------+--------+---
         ^        |                       ^        |
     -7 // 2    -7 / 2                 7 // 2    7 / 2

 // steps to the next whole number on the left, never to the right
```

`//` does not cut the digits after the point. It rounds down, towards the smaller number, on both sides of zero. The remainder follows from the rule: `-7 % 2` is 1, because -4 times 2, plus 1, is -7 again. With positive numbers you never notice the difference.

`%` is more useful than it looks, because a remainder goes round in a circle. `n % 2` is 0 for every even number and 1 for every odd one. 135 minutes are `135 // 60` hours and `135 % 60` minutes: 2 and 15. Five hours after 22 o'clock it is `(22 + 5) % 24`, which is 3.

The two types of number are different things inside the machine. An `int` is kept exactly, digit for digit. A `float` is kept in a fixed number of bits, which is not always exact; the next lesson shows where that bites. When a sum mixes them, the result is a float: `3 + 2.0` is `5.0`. Ask with `type`:

```bash
python3 -c 'print(type(7), type(7.0), type(6 / 2))'
```

```output
<class 'int'> <class 'float'> <class 'float'>
```

One division has no answer at all. `7 / 0`, `7 // 0` and `7 % 0` all stop the program with `ZeroDivisionError: division by zero`. Python does not invent a result. Like a NameError, it is found only when the line runs, so the lines above it have run.

## exercise
Work in `~/code/python`.

1. Predict first: what do `10 // 3` and `10 % 3` give? Check both at once: `python3 -c 'print(10 // 3, 10 % 3)'`.
2. Write `sharing.py`. Put 17 in a name `sweets` and 5 in a name `friends`. Print how many sweets each friend gets, and on the next line how many are left. Use the names in the sums, not the numbers.
3. Predict the two lines for 20 sweets. Change the first line only, and run it again.
4. Predict each of these, then check with `python3 -c`: `2 + 3 * 4`, `(2 + 3) * 4`, `10 - 4 - 3`, `17 / 5 * 5` and `17 // 5 * 5`.
5. Write `clock.py`: put 135 in `minutes`, and print the whole hours and the minutes left over.

```hint
The share is the whole part, the leftover is the remainder. In step
4, signs of the same rank go from left to right, and one slash always
gives a float.
```

```answer
1. 3 1. Three threes are 9, and 1 is left to make 10.

2. sharing.py:

   sweets = 17
   friends = 5
   print(sweets // friends)
   print(sweets % friends)

   3
   2

   3 times 5, plus 2, gives 17 back.

3. 4, then 0. Twenty shares out evenly, so nothing is left. Only
   the first line changed: the two sums look the names up again.

4. 14: the multiplying comes first.
   20: the brackets come first.
   3: left to right, 10 - 4 is 6, then 6 - 3.
   17.0: 17 / 5 is 3.4, times 5 is 17.0, a float.
   15: 17 // 5 is 3, times 5 is 15. The remainder 2 is missing.

5. clock.py:

   minutes = 135
   print(minutes // 60)
   print(minutes % 60)

   2
   15
```

## quiz
```quiz
q: In Python, what do `17 // 5` and `17 % 5` give, and which rule ties the two answers together?
a: 3 and 2. The whole part times the divider, plus the remainder, gives the first number back: 3 times 5, plus 2, is 17.
```

```quiz
q: In Python: `x = 4`, then `x = x * x`, then `x = x + 1`. What does `x` hold at the end, and how do you find it?
a: 17. Each assignment works out its right side with the value x has at that moment, then moves the name: 4 times 4 is 16, then 16 plus 1 is 17.
```

```quiz
q: Why does Python print `6 / 2` as 3.0 and not as 3?
a: One slash always gives a float, the type that can hold a fraction, even when the division leaves none. A float is shown with its point. `6 // 2` gives the integer 3.
```

```quiz
q: How can a Python program tell with `%` whether the number in `n` is even?
a: `n % 2` is the remainder after sharing n in twos. It is 0 for an even number and 1 for an odd one.
```

```quiz
q: In Python, after `price = 8` and `print(price * 2)`, what does `price` hold, and why?
a: Still 8. `price * 2` made a new value, 16, which was printed. A name moves only when it stands on the left of an assignment.
```

```quiz
q: Python gives -4 for `-7 // 2`. Why not -3?
a: `//` rounds down to the next whole number on the left of the exact answer, and -3.5 lies between -4 and -3. The remainder is then 1, so that -4 times 2, plus 1, gives -7 back.
```

## mistakes
- One slash where two were meant: `17 / 5` is 3.4, not 3. Use `//` for the whole part.
- A comma inside a number: `print(1,000)` prints `1 0`, because the comma separates two values. Write `1000`, or `1_000` if you want the digits grouped.
- Leaving out the times sign, as in `2(3 + 4)`, or writing `x` for it. Python needs `*` for every multiplication.
- Writing a sum on a line of its own and expecting the name to change. `pages + 5` works out 15 and throws it away. Write `pages = pages + 5`.
- Quotes around a number. `"7"` is text, not a number; the lesson after next shows what `+` does with it.

## recap
- Numbers are values without quotes, of two types: `int` for whole numbers, `float` for numbers with a point.
- `/` always gives a float; `//` gives the whole part and `%` the remainder, and together they give the first number back.
- The order is powers, then multiplying and dividing, then adding and taking away; brackets first.
- A sum makes a new value. A name changes only through an assignment, which works out its right side with the old value first.

## next
Next: why `0.1 + 0.2` does not give 0.3, and what that means for every number with a point.
