---
id: floats
title: Why 0.1 + 0.2 is not 0.3
part: programming
order: 112
minutes: 24
needs: [numbers]
---
## idea
Numbers with a point looked harmless in the last lesson. Run this before you read on:

```bash
python3 -c 'print(0.1 + 0.2)'
```

```output
0.30000000000000004
```

Nothing is broken, in Python or in this PC. Every program that uses floats of this size gets this answer, on any computer. The reason lies in how a float is stored, and once you see it you know which numbers to trust.

Everything in memory is bits, so a number is kept in binary. For whole numbers that is exact: every whole number is a sum of ones, twos, fours, eights and so on. After the point, the binary places are halves, quarters, eighths, sixteenths. A fraction fits exactly only if it is a sum of those.

```term binary fraction
a number written with binary places after the point: halves, quarters, eighths and so on. 0.75 is one half plus one quarter.
```

One half fits. So does 0.75. One tenth does not: no sum of halves, quarters and eighths ever lands on it. In binary, 0.1 goes on for ever, as one third does in decimal: 0.3333 and so on. A float has a fixed size, 64 bits, so the endless digits are cut off. What is stored is the nearest number a float can hold, a hair more than 0.1.

```term rounding error
the small difference between the number you wrote and the nearest number a float can hold. Every calculation can add another.
```

0.2 is stored a hair too big as well, and 0.3 a hair too small. So the sum of the first two lands on a different float from the one stored for 0.3, and Python shows the difference.

Three habits follow from this.

- Never ask whether two floats are exactly equal. Ask whether they are close enough.
- Round for people, at the end. Do not round in the middle of a calculation.
- When a result must be exact, as with money, count in whole numbers: cents, not units. An integer is always exact.

```term tolerance
how far apart two numbers may be and still count as equal.
```

## example
In `~/code/python`, write `close.py`. Two things in it are new. `import math` at the top brings in a box of extra tools named `math`; a tool from it is written with the box's name and a dot. And `==` asks whether two values are equal: Python answers with `True` or `False`.

```python
import math

print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(0.5 + 0.25 == 0.75)
print(math.isclose(0.1 + 0.2, 0.3))
print(round(0.1 + 0.2, 2))
```

```bash
python3 close.py
```

```output
0.30000000000000004
False
True
True
0.3
```

The second line is the trap: the sum is not equal to 0.3. The third is `True`, because a half, a quarter and three quarters are all exact. `math.isclose` asks the useful question, and `round(x, 2)` gives the number to two places for showing.

To see what is really stored, ask for more digits than `print` shows. `format(x, ".20f")` gives a number as text with 20 digits after the point. Write `stored.py`:

```python
print(format(0.1, ".20f"))
print(format(0.2, ".20f"))
print(format(0.1 + 0.2, ".20f"))
print(format(0.3, ".20f"))
```

```output
0.10000000000000000555
0.20000000000000001110
0.30000000000000004441
0.29999999999999998890
```

The last two lines are two different floats. Why does `print(0.1)` show a clean `0.1` then? `print` shows the shortest number that leads back to the same float. For the stored 0.1 that is `0.1`. For the sum it takes 17 digits.

Now money. A price of 19.99, to be turned into cents. Write `money.py` and guess the third line:

```python
from decimal import Decimal

print(1.10 + 2.20)
print(19.99 * 100)
print(int(19.99 * 100))
print(110 + 220)
print(Decimal("1.10") + Decimal("2.20"))
```

```output
3.3000000000000003
1998.9999999999998
1998
330
3.30
```

A cent has vanished: the product is a hair under 1999, and `int` cuts off everything after the point. Counted in cents from the start, 110 and 220 are integers and the sum is exactly 330. The last line shows a tool for the cases where cents will not do. Its `import` line has a second form: it takes one tool, `Decimal`, out of the box `decimal`, so that the tool is written without the box's name. A `Decimal` keeps decimal digits, not binary ones, so tenths are exact. It is made from text, in quotes, so that no float is ever involved, and it is slower than a float.

## deeper
The binary places, and three numbers written in them:

```picture
 place    1/2   1/4   1/8   1/16  1/32  1/64  1/128  1/256  ...
 0.5       1
 0.75      1     1
 0.1       0     0     0     1     1     0     0      1     ...
                             \____ 0011 repeats for ever ____

 0.1 = 1/16 + 1/32 + 1/256 + 1/512 + ...    never ends, so it is cut
```

A byte holds only 0 to 255 because it has 8 bits. A float is the same bargain with 64 bits: one for the sign, 11 for where the point sits, and 52 for the digits. With a leading 1 that need not be stored, that makes 53 binary digits of precision, about 16 decimal ones, wherever the point is.

So floats also run out at the big end. Above 2 to the power 53, which is 9007199254740992, a float can no longer hold every whole number: `2.0 ** 53 + 1` gives the same float back. Integers have no such edge. Python gives an `int` as much memory as it needs: `2 ** 53 + 1` is exact, and `2 ** 200` prints all 61 digits. That is why the exact work belongs to integers.

Python prints very large and very small floats in a short form: `1e+16` means 1 followed by 16 zeros. The largest float has 309 digits before the point. A product beyond it becomes `inf`, a float that stands for "too big".

`round` has two surprises, and both follow from the rules above. `round(2.675, 2)` gives 2.67, not 2.68: the stored number is 2.67499999999999982236, which is below the half. And `round(2.5)` gives 2 while `round(3.5)` gives 4: both are stored exactly, and an exact half goes to the even neighbour, so that the errors of many roundings do not all push upwards.

`math.isclose(a, b)` allows a difference of one part in a thousand million of the larger number. That is a share of the numbers' own size, so it fails next to zero, where a share of nothing is nothing. To compare with zero, name a fixed tolerance: `math.isclose(x, 0, abs_tol=1e-9)`.

## exercise
Work in `~/code/python`.

1. Predict `True` or `False` for each, using the rule of halves and quarters, then check with `python3 -c 'print(...)'`: `0.5 + 0.25 == 0.75`, `0.25 + 0.125 == 0.375`, `0.1 + 0.7 == 0.8`, `0.1 * 3 == 0.3`.
2. Write `cents.py`. Two things cost 1.10 and 2.20. Print the sum as floats. Then put the prices in cents, add them into a name `total`, and print the whole units and the cents left over with `//` and `%`.
3. Predict, then try: what do `2 ** 53 + 1` and `2.0 ** 53 + 1` print?
4. Predict, then try: `round(2.5)`, `round(3.5)` and `round(2.675, 2)`.
5. Change one thing in `cents.py`: compare the float sum with 3.30, once with `==` and once with `math.isclose`. Predict both answers.

```hint
A sum is exact only if every number in it is made of halves, quarters
and eighths. In step 2, 330 cents are 330 // 100 units. For step 5,
import math goes on the first line of the file.
```

```answer
1. True, True, False, False. The first two use only halves,
   quarters and eighths. 0.1 and 0.7 are both cut off: the sum
   prints as 0.7999999999999999, and 0.1 * 3 as
   0.30000000000000004.

2. cents.py:

   print(1.10 + 2.20)
   total = 110 + 220
   print(total // 100, total % 100)

   3.3000000000000003
   3 30

   The integers are exact, so the cents come out right.

3. 9007199254740993 and 9007199254740992.0. The integer is exact.
   The float has no place left for the last 1 and falls back to
   its neighbour.

4. 2, 4 and 2.67. An exact half goes to the even neighbour. 2.675
   is stored a hair below the half, so it goes down.

5. import math

   print(1.10 + 2.20 == 3.30)
   print(math.isclose(1.10 + 2.20, 3.30))

   False
   True

   The sum and 3.30 are two neighbouring floats. They are not
   equal, and they are close.
```

## quiz
```quiz
q: In Python, `print(0.1 + 0.2 == 0.3)` writes False. Why?
a: A float is stored in binary with a fixed number of bits, and 0.1, 0.2 and 0.3 have no exact binary form. Each is stored as the nearest float, slightly off, and the sum of the first two lands on a different float from the one stored for 0.3.
```

```quiz
q: Which of 0.5, 0.1, 0.75 and 0.2 can a float hold exactly, and what is the rule?
a: 0.5 and 0.75. A fraction is exact only if it is a sum of halves, quarters, eighths and so on: 0.75 is a half plus a quarter. Tenths and fifths are not such sums, so they are cut off.
```

```quiz
q: A Python program turns a price into cents with `int(19.99 * 100)` and gets 1998. What went wrong, and how should prices be kept?
a: 19.99 is stored a hair too small, so the product is 1998.9999999999998, and `int` cuts off what follows the point. Keep prices as whole cents from the start: integers are exact.
```

```quiz
q: How should a Python program test whether two floats that were calculated in different ways are the same?
a: With `math.isclose(a, b)`, not with `==`. Each way of calculating leaves its own tiny rounding error, so two results that should be equal are often neighbours, not the same float.
```

```quiz
q: In Python, `10 ** 16 + 1` gives 10000000000000001, but `10.0 ** 16 + 1` gives 1e+16. Why does the float lose the 1?
a: A float has about 16 decimal digits of precision, so at that size it cannot hold every whole number and falls back to the nearest one it can. An integer gets as much memory as it needs and is always exact.
```

```quiz
q: Python's `round(2.675, 2)` gives 2.67, not 2.68. Why?
a: 2.675 has no exact binary form. The float that is stored is slightly below it, 2.67499999..., which is under the half, so it rounds down.
```

## mistakes
- Comparing floats with `==`. Two results that should match are often one step apart. Use `math.isclose`.
- Keeping money in floats. Errors of a fraction of a cent add up, and one `int` can lose a whole cent. Count in cents with integers.
- Rounding after every step. Each `round` moves the number a little, and the moves add up. Calculate with full precision and round once, for showing.
- Using `int` to round. `int` cuts off: `int(1998.9999999999998)` is 1998. `round` goes to the nearest whole number.
- Comparing with zero by `math.isclose(x, 0)` alone. Its tolerance is a share of the numbers' size, and next to zero that is nothing. Add `abs_tol=1e-9`.

## recap
- A float is stored in 64 bits of binary; only sums of halves, quarters, eighths and so on are exact, so most decimal fractions are slightly off.
- Compare floats with `math.isclose`, never with `==`, and round once, at the end.
- Integers are exact and have no upper limit; use them for money and for counting.
- `print` shows the shortest number that leads back to the stored float, which hides the error until a calculation moves it.

## next
Next: text as a value, and what the same signs do when the values are strings.
