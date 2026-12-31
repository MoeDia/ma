---
id: proj-share
title: Project: sharing a bill
part: programming
order: 150
minutes: 30
needs: [if-else, input]
---
## idea
This lesson adds no new instruction. It adds a way of working. You build one small program from what you know, `input`, `int`, `//` and `%`, an f-string and `if` with `else`, and you build it so that you know at every moment whether it is right.

The program shares a bill. It asks for the bill, in whole coins, and for the number of people. Each person pays the whole part. If coins are left over, it says how many, and that the first person adds them.

Most programs have this shape: values come in, work is done on them, results go out. Naming the three parts before you type gives you the plan. In: two numbers. Work: a whole part and a remainder. Out: one line, and a second one that depends on the remainder.

Then three habits, which matter more than this program.

Work one case by hand first. A bill of 10 and 3 people: each pays 3, and 1 is left. Now you know what the screen must say, and a wrong answer cannot pass as a right one.

Build in pieces, and run after each piece. Never type a whole program and then run it. When a run goes wrong after five new lines, the mistake is in those five lines. After fifty, it could be anywhere.

```term scaffolding
a line, usually a `print`, that you add only to see what your names hold while you build, and take out again when the piece is proven.
```

Choose cases that can break it. A program that works for the case you built it on has shown very little. Every block must be seen to run at least once, so an `if` with `else` needs two cases. And the edges need a look: what if nothing is left, if there are more people than coins, if someone answers 0?

## example
The first piece only brings the values in and proves that they arrived as numbers. In `~/code/python`, write `share.py`:

```python
bill = int(input("bill? "))
people = int(input("people? "))
print(bill + people)
```

Run `python3 share.py` and answer 10, then 3:

```output
bill? 10
people? 3
13
```

The last line is scaffolding, and it was chosen with care. `print(bill, people)` would show `10 3`, but it would show exactly the same if you had forgotten both `int` calls, because a string prints like a number. The sum cannot be fooled: for two numbers it is 13, and for two strings it would be `103`. A check is worth something only if it looks different when you are wrong.

The second piece does the work. Delete the scaffolding line (`dd` with the cursor on it) and put three lines in its place:

```python
each = bill // people
left = bill % people
print(each, left)
```

```output
bill? 10
people? 3
3 1
```

That matches the case worked by hand: 3 each, 1 left. The numbers are proven before a single word of the final wording is typed. The third piece, the wording and the choice, is the exercise.

## deeper
Write down what every name holds after every line, for the answers 10 and 3. This table is what Python does, and you can make it on paper for any program:

```picture
 line                                bill  people  each  left
 ----------------------------------  ----  ------  ----  ----
 bill = int(input("bill? "))          10
 people = int(input("people? "))      10      3
 each = bill // people                10      3      3
 left = bill % people                 10      3      3     1

 check:  each * people + left   is   3 * 3 + 1   is   10, the bill
```

The last row is the rule from the lesson on numbers: the whole part times the divider, plus the remainder, gives the first number back. Here it means that no coin is lost and none is invented. That is why the first person pays the share and the leftover: together, the people pay exactly the bill. A rule that must hold for every input is the best check a program can have, because it tests cases you never thought of.

The program works in whole numbers on purpose. `10 / 3` is 3.3333333333333335, a sum nobody can pay, and the lesson on floats showed what happens to money kept that way. If the bill has cents, enter it in cents.

Now look for the edges. With 9 and 3 nothing is left, so the `else` block runs: this is the second case every `if` needs. With 2 and 5, each pays 0 and 2 are left: true, and odd to read. With 10 and 0 the program stops on the line `each = bill // people` with a ZeroDivisionError. Both questions were asked first, because the lines above had already run.

A program should not die of an answer it could have checked. The cure is an `if` around the work. A block may hold any statements, and so it may hold another `if`: the inner block is then indented twice, by eight spaces.

## exercise
Work in `~/code/python`, on the `share.py` from the example.

1. Piece 3: swap the last `print` for the final wording. First `each pays 3`. Then, if something is left, `1 left over: the first one adds it`, and otherwise `nothing left over`. Run it with 10 and 3.
2. Predict the output for 9 and 3, then run it. Now both blocks have been seen to run.
3. Predict, then try: answer 10 and 0. Which line stops, and are both questions asked first?
4. Guard it. If `people` is 0 or less, print `nobody to share with`. Otherwise do everything else. The lines of the old program become the `else` block: in Neovim, `>>` indents the line under the cursor by one step, and `7>>` indents seven lines, from the cursor down.
5. Change one thing: make it fair. When coins are left, as many people as there are coins pay one coin more. For 11 and 3 the program prints `2 pay 4, 1 pay 3`. Predict its line for 10 and 3 before you run it.

```hint
The test in piece 3 is if left > 0: and the two answers are
f-strings. In step 5, left people pay each + 1, and the others,
people - left of them, pay each.
```

```answer
1. share.py after piece 3:

   bill = int(input("bill? "))
   people = int(input("people? "))
   each = bill // people
   left = bill % people
   print(f"each pays {each}")
   if left > 0:
       print(f"{left} left over: the first one adds it")
   else:
       print("nothing left over")

   bill? 10
   people? 3
   each pays 3
   1 left over: the first one adds it

2. each pays 3
   nothing left over

3. Both questions are asked. Then:

   ZeroDivisionError: division by zero

   The report names the line each = bill // people. The two input
   lines above it had already run.

4. bill = int(input("bill? "))
   people = int(input("people? "))
   if people <= 0:
       print("nobody to share with")
   else:
       each = bill // people
       left = bill % people
       print(f"each pays {each}")
       if left > 0:
           print(f"{left} left over: the first one adds it")
       else:
           print("nothing left over")

   With 10 and 0 it prints: nobody to share with
   The division is now inside the else block, so it runs only
   when people is at least 1.

5. Replace the print of each and the inner if with:

       if left > 0:
           print(f"{left} pay {each + 1}, {people - left} pay {each}")
       else:
           print(f"each pays {each}")

   10 and 3 gives: 1 pay 4, 2 pay 3
   Check with the rule: 1 * 4 + 2 * 3 is 10, the bill.
```

## quiz
```quiz
q: A Python program shares a bill with `each = bill // people` and `left = bill % people`. Which sum must give back the bill for every input, and what is it good for?
a: `each * people + left`. The whole part times the divider, plus the remainder, always gives the first number back. Printing or testing that sum checks the program for every case, also those you did not think of.
```

```quiz
q: Why is it better to run a program after every few new lines than to type it all and run it once?
a: When a run goes wrong, the mistake is almost always in the lines added since the last good run. With small pieces that is a handful of lines to read; after one big run it could be anywhere.
```

```quiz
q: In Python, `bill` and `people` were read with `input`. To check that they hold numbers and not strings, why is `print(bill + people)` a better test than `print(bill, people)`?
a: For the answers 10 and 3, `print(bill, people)` shows `10 3` whether they are numbers or strings. The sum shows 13 for numbers and 103 for strings. A check is only useful if it looks different when something is wrong.
```

```quiz
q: A Python program asks two questions and then runs `each = bill // people`. The user answers 0 for people. What happens, on which line, and how is it prevented?
a: Both questions are asked, then the division stops the program with a ZeroDivisionError. Put the work in the `else` block of an `if people <= 0:` test, so the division runs only for a number that can divide.
```

```quiz
q: A program has one `if` with an `else`. Why is one test run not enough to trust it?
a: One run goes through only one of the two blocks. The other block has never run, so a mistake in it has had no chance to show. Each block needs a case that reaches it.
```

```quiz
q: Why does a bill-sharing program use `//` and `%` on whole numbers and not `/`?
a: `/` gives a float such as 3.3333333333333335, which nobody can pay and which is not exact. Whole numbers are exact: the whole part and the remainder together account for every coin.
```

## mistakes
- Typing the whole program before the first run. A mistake could then be anywhere. Run after each piece.
- Forgetting `int`. `input` gives text, and `"10" // 3` stops with a TypeError. Wrap each `input` in `int`.
- Testing only the case you built on. 10 and 3 never reaches the `else` block and never divides by zero. Pick one case for each block and one for each edge.
- Leaving scaffolding in. A stray `print(each, left)` confuses the reader of the output. Take each one out when its piece is proven.
- Indenting the inner block by four spaces only. Inside an `else` block, the lines under an inner `if` need eight; with four, Python reports an IndentationError.

## recap
- Plan a program as what comes in, what work is done, and what goes out.
- Work one case by hand first, so you know the right answer before the program gives one.
- Build in pieces and run after each; a check must look different when you are wrong.
- Test every block and every edge, and guard the inputs that would stop the program.

## next
Next: comparisons in full, the questions an `if` can ask and how to join them.
