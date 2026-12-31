---
id: debugging-bisect
title: Cut the problem in halves
part: programming
order: 450
minutes: 30
needs: [debugging-prints]
---
## idea
A program of many steps answers wrong, and any step could be to blame. Reading the steps from the top is the walk from the front of a list: a thousand lines can cost a thousand looks. The lesson on binary search found a number among a thousand in ten guesses, because every answer of "higher" or "lower" threw half of the numbers away. A bug can be found the same way. The answers are "still right here" and "already wrong here".

```term halving
looking at the middle of the stretch where a bug can still be. If the value is wrong there, the bug is before that point. If it is right, the bug is after it. Each look throws away half of what is left.
```

Binary search kept a window and a promise: if the value is in the list, it is inside the window. Here the promise is: before the window everything is still right, and at its end the value is wrong. The bug is the place inside where right turns into wrong. A look in the middle moves one edge of the window, and the promise still holds.

Halving asks two things. The steps must come in an order, one after the other. And at the point you look at, you must be able to say "right" or "wrong", which means working out what the value should be there before you look.

Three things in programming have such an order, and each can be halved. The lines of a program run one after the other. The lines of an input file are read one after the other. And the commits of a project were made one after the other, which is the case for the question "it worked last month, so what broke it?".

```term git bisect
git's command for halving a history. You name one commit where the program worked and one where it is broken. Git puts the files of the commit in the middle into your folder, you test and answer `good` or `bad`, and git halves again.
```

## example
First the lines of a program. In `~/code/python`, a file name for your notes on a book is made in four steps. You expect `The-Hobbit.md`. Write `slug.py`:

```python
name = "  the hobbit  "
name = name.replace(" ", "-")
name = name.strip()
name = name.title()
name = name + ".md"
print(name)
```

```bash
python3 slug.py
```

```output
--The-Hobbit--.md
```

Line 1 is right and line 6 is wrong: that is the window. Cut it in the middle. After line 3, `name` should have no dashes at its ends. A `print(f"{name=}")` there shows `name='--the-hobbit--'`. Wrong already, so the bug is in lines 2 and 3. Move the print up, under line 2: the ends are dashes there too. Line 1 is plainly right, so line 2 is where right turns into wrong. `replace` turned the spaces at the ends into dashes before `strip` could take them away. Each step does its own job well, and their order is the bug. Swap lines 2 and 3, and take the print out.

Now a history. Make a small project, with a first commit that works and a tag on it:

```bash
mkdir -p ~/code/halve && cd ~/code/halve
git init -q -b main
```

Write `tax.py` there:

```python
def with_tax(price):
    return price + price * 20 / 100


print(with_tax(50))
```

`python3 tax.py` prints `60.0`. Commit it, tag it, and add ten small commits. A `for` block of bash runs the lines between `do` and `done` once for each number, with `$n` standing for the number. While you type it, the prompt shows `>` until you enter `done`:

```bash
git add tax.py && git commit -qm "add tax.py" && git tag works
for n in 2 3 4 5 6 7 8 9 10 11; do
    echo "note $n" >> notes.txt
    git add notes.txt
    git commit -qm "note $n"
done
```

Now plant a bug. In `tax.py`, change `/ 100` to `/ 10`, and commit it under a harmless name. Then four more commits:

```bash
git commit -qam "tidy tax.py"
for n in 13 14 15 16; do
    echo "note $n" >> notes.txt
    git add notes.txt
    git commit -qm "note $n"
done
python3 tax.py
```

```output
150.0
```

Sixteen commits, and the program is wrong. You know which commit did it, so you can watch the search find it. Start it: the commit you are on is bad, and the tag is good.

```bash
git bisect start
git bisect bad
git bisect good works
```

```output
status: waiting for both 'good' and 'bad' commits
status: waiting for 'good' commit(s), 'bad' commit known
Bisecting: 7 revisions left to test after this (roughly 3 steps)
[4f85910e752b334f349e66d0ed9be8dfe05ffe1a] note 8
```

The long number will differ on your PC. Git has put the files of the commit `note 8` in the folder. Test it with `python3 tax.py`: it prints `60.0`. Say so with `git bisect good`. Git jumps to `tidy tax.py`, where the test prints `150.0`: `git bisect bad`. Then `note 10` prints `60.0`: `git bisect good`. Then `note 11` prints `60.0`, and after the fourth answer git has it:

```output
9ee7bd1deb4b85b5e7fbdda93e60b24166fb90c3 is the first 'bad' commit
```

Under that line git prints the commit: its author, its date, the message `tidy tax.py`, and that it changed one line of `tax.py`. `git show` with that number shows the line. Then leave the search, which puts you back on `main`:

```bash
git bisect reset
```

## deeper
Here are the four looks. G and B are the answers so far, and the window is everything between the last G and the first B:

```picture
 commit   1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16

 start    G  .  .  .  .  .  .  .  .  .  .  .  .  .  .  B
 look 1   G  .  .  .  .  .  .  G  .  .  .  .  .  .  .  B
 look 2                        G  .  .  .  B
 look 3                        G  .  G  .  B
 look 4                              G  G  B
                                           ^
                                 the first bad commit: 12
```

Fifteen commits could have been the first bad one, and four looks were enough, since 2 doubled four times is 16. Ten looks are enough for a thousand commits and twenty for a million: the log n of the lesson on big-O.

Binary search was only right for a sorted list. Halving has the same kind of condition: along the order, the answer must turn from good to bad once and stay bad. Three things break it. A bug that comes and goes gives answers that mislead, which is why the method makes the bug repeat first. A good end that was never really good sends the search the wrong way, so test both ends before you start. And when there are two bugs, the search finds one place where right turns into wrong, and the other is still there.

During the search you were not on a branch. Git had put a commit's files in the folder directly, and `git bisect reset` took you back. Commits made during a search would belong to no branch, so only look and test.

The answers can come from a command. Git reads its exit code: 0 means good, and anything else means bad. A Python program that ends in a traceback exits with 1, so a small file that raises an error on a wrong value serves as the test. `git bisect run python3 check.py` then does the whole search alone.

Input is halved in the same way. When a program fails on a file of a thousand lines, `head -n 500 big.txt > half.txt` makes a file of the first half. If the program fails on that too, the bad line is in it. A pipe is halved by running only its first commands and reading what comes out.

## exercise
1. Predict first: at most how many looks does halving need for a program of 8 steps? For 1000 steps?
2. In `~/code/python`, write `chain.py` from the block below. It should start with 6, add 4, multiply by 3, take away 6, divide by 4, add 10, square the result, take away 56 and divide by 8, which makes 25. It prints -3. One step is wrong. Do not read for it. Work out by hand what `n` should be after each step, then find the wrong step with debug prints in at most three looks, the first one in the middle.

```python
n = 6
n = n + 4
n = n * 3
n = n - 6
n = n // 4
n = n + 10
n = n * 2
n = n - 56
n = n // 8
print(n)
```

3. Build the history of the example in `~/code/halve`, if you have not yet, and find the bad commit by hand. Count your answers.
4. Now let git ask the questions. In `~/code/halve`, write `check.py`, which imports `with_tax` from `tax` and raises `ValueError("wrong tax")` when `with_tax(50)` is not `60.0`. Do not commit it. Run `git bisect start`, `git bisect bad`, `git bisect good works`, and then `git bisect run python3 check.py`. Predict the last commit it names. Finish with `git bisect reset`.
5. Repair `tax.py` on `main`, run `python3 check.py`, and commit.

```hint
For step 2, the values after each step should be 10, 30, 24, 6, 16,
256, 200 and 25. Put the first print under the fourth step. If the
value is right there, the bug is below, so the next print goes
under the sixth step. For step 4, check.py needs three lines: an
import, an if with !=, and a raise.
```

```answer
1. Three looks for 8 steps, since 2 doubled three times is 8. Ten
   for 1000, since 2 doubled ten times is 1024.

2. Look 1, under n = n // 4: n=6, as expected. The bug is below.
   Look 2, under n = n + 10: n=16, as expected. Below again.
   Look 3, under n = n * 2: n=32, where 256 is expected.
   The seventh step is wrong: "square" is n * n. With that one
   change, chain.py prints 25.

3. Four answers: good (note 8), bad (tidy tax.py), good (note 10),
   good (note 11). Git names "tidy tax.py" as the first bad commit.

4. check.py:

   from tax import with_tax

   if with_tax(50) != 60.0:
       raise ValueError("wrong tax")

   git bisect run tests the same four commits by itself. Between
   them it shows what the program printed, and a traceback for the
   bad one. It ends with the same commit, "tidy tax.py", and the
   line: bisect found first 'bad' commit

   check.py belongs to no commit, so it stays in the folder while
   git changes the other files around it.

5. In tax.py, / 10 becomes / 100 again. python3 check.py prints
   60.0 and no traceback. Then:

   git commit -qam "tax is 20 in 100 again"
```

## quiz
```quiz
q: A program has 1000 lines and its last line prints a wrong value. Using halving, at most how many looks at a value does it take to find the line where it first goes wrong, and why?
a: Ten. Each look at the middle of what is left throws away half of it, and 1000 can be halved only ten times before one line is left, because 2 doubled ten times is 1024.
```

```quiz
q: When halving a program to find a bug, you print a value in the middle and it is right. Where is the bug, and what must you have done before printing?
a: After that point: everything up to there is still right. Before printing, you must have worked out what the value should be at that point. Without the expected value a print cannot say "right" or "wrong".
```

```quiz
q: What does `git bisect` need from you to find the commit that broke a program?
a: One commit where the program worked, marked with `git bisect good`, and one where it is broken, marked with `git bisect bad`. Git then puts the middle commit's files in the folder, and you test and answer good or bad each time, until one commit is left.
```

```quiz
q: Halving a history finds the first bad commit only under one condition about how good and bad are spread over the commits. What is it, and what is it like in binary search?
a: Going along the history, the answer must turn from good to bad once and stay bad. It is the same kind of condition as the sorted list in binary search: one look at the middle can only rule out a whole half when the order means something.
```

```quiz
q: In a Python program two steps each do their job correctly, and the result is still wrong because they run in the wrong order. What does halving show in that case?
a: It shows the first step after which the value is wrong. That step looks correct when read alone. Reading it together with the step before it shows that one of them undid or spoiled the other's work, and that swapping them is the repair.
```

```quiz
q: `git bisect run python3 check.py` searches a history without asking you anything. How does git learn from the command whether a commit is good or bad?
a: From the command's exit code: 0 means good, and anything else means bad. A Python program that stops with a traceback exits with 1, so a check that raises an error on a wrong value marks the commit bad.
```

## mistakes
- Reading every line from the top. It finds the bug in the end, after hundreds of looks where ten would do. Look at the middle.
- Printing in the middle without knowing what the value should be there. The print then tells you nothing. Work out the expected value first.
- Starting a search in history without testing both ends. If the "good" commit is broken too, every answer misleads. Run the test on both first.
- Editing and committing in the middle of `git bisect`. You are on no branch there, and the commits are easy to lose. Finish with `git bisect reset`, then repair on the branch.
- Repairing a step that works. In `slug.py`, `replace` and `strip` were each right, and their order was not. Read the step that halving points at together with the one before it.

## recap
- Halving looks at the middle of the stretch between "still right" and "already wrong", and every look halves that stretch.
- It needs an order of steps, and an expected value at the point you look at.
- Ten looks are enough for a thousand steps, and twenty for a million.
- Lines of a program, lines of input and commits of a history can all be halved; `git bisect` does the last, and `git bisect run` does it alone.
- It finds one turn from good to bad, so the bug must repeat, and both ends must be tested.

## next
Next: the debugger, which stops a running program at the point halving led you to and lets you ask about any value there.
