---
id: comparisons
title: True and False
part: programming
order: 160
minutes: 22
needs: [if-else]
---
## idea
An `if` needs a condition, and so far each condition asked one simple thing about one number. Real questions are wider: is the age between 16 and 18, was the answer `y` or `yes`, does this title come before that one? To ask them you need the whole set of comparing signs, a way to join questions, and the rule for how different types compare.

Begin with what a condition is. It is an expression, worked out like any other, and its value is one of only two.

```term boolean
one of the two values `True` and `False`. Their type is `bool`. Every comparison is worked out to one of them.
```

Because a boolean is a value, you can print it, give it a name, and build bigger expressions from it.

Six signs compare two values: `==` equal, `!=` not equal, `<` less than, `>` more than, `<=` at most, `>=` at least. Three words join or turn booleans. `a and b` is `True` only when both sides are. `a or b` is `True` when at least one side is. `not a` turns `True` into `False`, and `False` into `True`.

Each side of `and` and `or` is a whole expression of its own. `n > 5 and n < 10` is two complete questions. `n > 5 and < 10` is not Python, because `< 10` alone asks nothing.

When several are mixed, comparisons are worked out first, then `not`, then `and`, then `or`. Brackets override that, and make a long condition easier to read.

Types matter here as they did for `+`. Numbers compare by size. Strings compare character by character, by the number that stands behind each character. A string and a number are never equal: `"7" == 7` is `False`, with no error. Asked which of the two is smaller, Python refuses with a TypeError, because there is no order between text and numbers.

## example
In `~/code/python`, write `truth.py`: one number, asked four questions. Write down your four answers first.

```python
n = 7
print(n == 7)
print(n != 7)
print(n > 5 and n < 10)
print(n < 5 or n > 10)
```

```bash
python3 truth.py
```

```output
True
False
True
False
```

For 7, both sides of the `and` are true, so the whole is `True`. Neither side of the `or` is true, so the whole is `False`.

Now strings, and the case that surprises. Write `order_text.py` and predict all five lines:

```python
print("ant" < "bee")
print("Zebra" < "ant")
print("10" < "9")
print(10 < 9)
print("7" == 7)
```

```output
True
True
True
False
False
```

The first line looks like alphabet order, and for small letters it is. The second shows what it really is. Python compares the first characters by their numbers, and every capital has a smaller number than every small letter:

```bash
python3 -c 'print(ord("Z"), ord("a"), ord("1"), ord("9"))'
```

```output
90 97 49 57
```

The third line is the one that bites. As text, `"10"` is less than `"9"`, because the comparison is decided at the first character, and `1` comes before `9`. The rest of the string is never looked at. As numbers, in line four, 10 is of course not less than 9. Anything read with `input` is text, so two typed numbers compared without `int` are compared this way.

## deeper
The three joining words, for every pair of values:

```picture
 a        b        a and b     a or b       not a
 -----    -----    -------     ------       -----
 True     True     True        True         False
 True     False    False       True         False
 False    True     False       True         True
 False    False    False       False        True

 a and b:  if a is False, the answer is known. b is not worked out.
 a or b:   if a is True, the answer is known. b is not worked out.
```

The two notes under the table are a real rule of the language. Python works out the left side first and stops as soon as the answer is certain. So the left side can guard the right. For `age = 0`, `age > 0 and 100 / age > 2` gives `False` without dividing: the left side was false, and the division was never done. Swap the two sides and the program stops with a ZeroDivisionError.

Python has a short form for "between". `5 < n < 10` means `5 < n and n < 10`, with `n` looked up once.

An `if` accepts any value as its condition, not only a boolean. The rule is short: zero and the empty string count as false, and every other number and string counts as true. That rule explains a famous mistake:

```python
answer = "n"
if answer == "y" or "yes":
    print("going on")
```

This prints `going on` for every answer. `or` joins two whole expressions. The left one is `answer == "y"`, which is `False`. The right one is `"yes"` alone: a string that is not empty, so it counts as true. The condition can never fail. What was meant is `answer == "y" or answer == "yes"`.

Two earlier lessons return here. Strings compare by the numbers of their characters because that is all a character is inside the machine. And `==` between floats that were calculated is the trap from the lesson on floats: compare those with `math.isclose`.

## exercise
Work in `~/code/python`.

1. Predict `True` or `False`: `4 != 4`, `not 4 == 4`, `"b" > "a"` and `"B" > "a"`. Check each with `python3 -c 'print(4 != 4)'` and so on.
2. Change one thing in `truth.py` from the example: put 10 in `n`. Predict the four lines, then run it. Put the 7 back.
3. Find the mistake. This line should print `True` for 7: `print(n > 5 and < 10)`. What does Python do with it, and when? Repair it, then write it in the short form too.
4. Write `bigger.py`. Ask `a? ` and `b? ` and keep the answers as they come, with no conversion. Print `a < b`. Predict the output for the answers 10 and 9, then run it.
5. Change one thing: convert both answers with `int`. Predict again for 10 and 9.

```hint
In step 2, 10 is not less than 10 and not more than 10. In step 3,
each side of and must be a whole question. In step 4, which type
does input give back, and how is that type compared?
```

```answer
1. False, False, True, False. not 4 == 4 is not True, which is
   False. "B" has the number 66 and "a" has 97, so the capital is
   the smaller one.

2. False
   True
   False
   False

   10 is not equal to 7. It is more than 5 but not less than 10,
   so the and fails. It is not less than 5 and not more than 10,
   so the or fails too.

3. Python reports a SyntaxError before running anything: < 10 is
   not a whole expression. The repair:

   print(n > 5 and n < 10)
   print(5 < n < 10)

   Both print True for 7.

4. bigger.py:

   a = input("a? ")
   b = input("b? ")
   print(a < b)

   a? 10
   b? 9
   True

   Both answers are strings. "1" comes before "9", so "10" counts
   as less, though ten is more than nine.

5. a = int(input("a? "))
   b = int(input("b? "))
   print(a < b)

   False. Now two numbers are compared by size.
```

## quiz
```quiz
q: In Python, `"10" < "9"` is True while `10 < 9` is False. Why?
a: Strings are compared character by character, by each character's number, and the first difference decides: "1" comes before "9". Numbers are compared by size, and ten is more than nine.
```

```quiz
q: In Python with `age = 0`, the expression `age > 0 and 100 / age > 2` gives False with no error, but `100 / age > 2 and age > 0` stops with a ZeroDivisionError. Why?
a: `and` works out its left side first and stops if that is False, because the whole can then no longer be True. In the first form the division is never done. In the second it is done first.
```

```quiz
q: A Python program has `if answer == "y" or "yes":` and its block runs for every answer. Why, and what should the line be?
a: `or` joins two whole expressions: `answer == "y"`, and the string `"yes"` alone. A string that is not empty counts as true, so the condition is always true. Write `answer == "y" or answer == "yes"`.
```

```quiz
q: What does Python's `5 < n < 10` mean, and what does it give when n is 10?
a: It means `5 < n and n < 10`: n lies strictly between 5 and 10. For 10 the first part is True and the second is False, so the whole is False.
```

```quiz
q: In Python, `"7" == 7` gives False with no error, but `"7" < 7` stops with a TypeError. Why the difference?
a: Whether two values are equal can always be answered: values of different types are not equal, and that is the answer. Which one is smaller needs an order, and there is none between text and numbers.
```

```quiz
q: Which values count as false when Python's `if` is given something that is not a boolean?
a: Zero, as `0` or `0.0`, and the empty string. Every other number and every string with at least one character counts as true, even the string "0".
```

## mistakes
- One `=` where two are meant. `n = 7` assigns, `n == 7` asks. In a condition, one sign is a SyntaxError.
- Half a question after `and` or `or`. `n > 5 and < 10` is not Python, and `answer == "y" or "yes"` is always true. Write a whole comparison on each side.
- Comparing typed numbers as text. `input` gives strings, and `"10" < "9"` is `True`. Convert with `int` before comparing.
- Writing `true` or `false` with small letters. Python knows only `True` and `False`; the others are unknown names.
- The signs in the wrong order: `=>` and `=!` are SyntaxErrors. The equals sign comes second: `>=`, `<=`, `!=`.

## recap
- A comparison is an expression whose value is `True` or `False`, a value of type `bool`.
- `and` needs both sides true, `or` needs one, `not` turns the value round; each side is a whole expression.
- `and` and `or` work from the left and stop as soon as the answer is certain.
- Numbers compare by size and strings character by character; convert typed numbers before comparing them.

## next
Next: lists, one name for many values, and `in`, a question about a whole list that answers `True` or `False`.
