---
id: tests-first
title: A test before the code
part: programming
order: 480
minutes: 25
needs: [git-remote]
---
## idea
Every bug hunt of the last lessons began with an expected value: this input should give that answer. You worked it out by hand, used it once, and it was gone. Next month you change the function, and nobody compares again.

Written into a file as code, the same expected value can be compared by the machine, after every change, in a second. One line of Python makes such a claim.

```term assert
`assert CONDITION` does nothing when the condition is true. When it is false, it stops the program with an `AssertionError`, and the traceback shows the line.
```

```term test
a piece of code that runs your code on an input whose answer is known, and fails loudly when the answer comes out different.
```

A file of such lines beside your code is a test file. It imports the function, as the lesson on modules showed, makes its claims, and prints `ok` at the end. Reaching that line means every claim held.

The habit this lesson is named for is about order.

```term test first
writing the test before the code it checks, running it to see it fail, and then writing code until it passes.
```

Why watch it fail? A test that cannot fail checks nothing, and from a passing run alone you cannot tell such a test from a good one. The failing run is the proof that the test is able to notice. There is a second gain. To write the test you must decide what the function should do, for an ordinary input and for the awkward ones: nothing at all, a single item, a value on a border. You decide that while the function is still a name, before any code tempts you to call whatever it does "right".

Then the test stays. Change the function next month, run the test file, and you know in a second whether you broke it.

## example
First the claim itself. In `~/code/python`, write `claims.py`, and guess how far it gets:

```python
assert 2 + 2 == 4
print("the first claim holds")
assert 0.1 + 0.2 == 0.3
print("the second claim holds")
```

```bash
python3 claims.py
```

```output
the first claim holds
Traceback (most recent call last):
  File "/home/you/code/python/claims.py", line 3, in <module>
    assert 0.1 + 0.2 == 0.3
           ^^^^^^^^^^^^^^^^
AssertionError
```

A true claim passes without a sound. The false one stopped the program at its line. It is the float surprise from the lesson on floats, and the claim to make about floats is `assert math.isclose(0.1 + 0.2, 0.3)`. Note what the report leaves out: it names the line, and not the value that came out.

Now test first. You want a function `longest(words)` that returns the longest word of a list. Before writing it, write what it must do. This is `pick_check.py`:

```python
from pick import longest

assert longest(["tea", "juice", "milk"]) == "juice"
assert longest(["tea"]) == "tea"
assert longest([]) is None
print("ok")
```

The third line is a decision: for an empty list the function answers `None`. Run `python3 pick_check.py`. The last line it prints is:

```output
ModuleNotFoundError: No module named 'pick'
```

It fails, as it should: there is no code yet. Now write `pick.py` in the shortest way that comes to mind:

```python
def longest(words):
    return max(words, key=len)
```

```output
Traceback (most recent call last):
  File "/home/you/code/python/pick_check.py", line 5, in <module>
    assert longest([]) is None
           ~~~~~~~^^^^
  File "/home/you/code/python/pick.py", line 2, in longest
    return max(words, key=len)
ValueError: max() iterable argument is empty
```

Two claims passed, and the third found something. `max` cannot take an empty list. Without the test, the first empty list of some later day would have found it, in the middle of other work. Add two lines to the function:

```python
def longest(words):
    if not words:
        return None
    return max(words, key=len)
```

Now `python3 pick_check.py` prints `ok`.

## deeper
`assert` is a short way to write an `if` with a `raise`:

```picture
 assert total([]) == 0              assert total([]) == 0, "empty"

 is short for                       is short for

 if not (total([]) == 0):           if not (total([]) == 0):
     raise AssertionError               raise AssertionError("empty")
```

So a failed claim is an ordinary exception, with an ordinary traceback. What comes after a comma is the message. Putting the value there makes the report say more: with `assert total(days) == 80, total(days)`, a wrong function that returns 75 gives `AssertionError: 75`.

The loop of test first has three steps, and it turns for every new case:

```picture
 write one claim --> run: it fails --> write code --> run: ok
       ^             (the proof that                   |
       |              it can fail)                     |
       +------------- the next case <------------------+
```

Asserts are for checking your own code and for nothing else. Python can be started as `python3 -O file.py`, and then every `assert` line is skipped. A check on what a user typed must be an `if` with a `raise`, which stays.

What does a passing test file prove? That the code is right for the cases in it. It says nothing about the others. A function that returned `len(numbers) * 2` would pass `total([1, 2, 3]) == 6` and `total([]) == 0`. So choose cases the way you chose inputs when hunting bugs. Take the edges: nothing, one item, a border. And take inputs in which every item leaves its own mark on the answer.

A test file is also where a bug hunt should end. The case that showed the bug, such as `[1, 10, 100]` should average 37.0, goes into the test file as one more claim before you repair the function. It fails, you repair, it passes, and that bug can never come back unnoticed.

One thing about the import. `from total import total` runs `total.py` from top to bottom, as every import does. Lines at its top level that print or ask for input would run inside every test. Keep such lines under `if __name__ == "__main__":`, or out of the file.

A plain test file has two limits. It stops at the first false claim, so the claims after it are never tried. And its report does not show the two values that differed. The next lesson's tool removes both.

## exercise
Test first, for a function that adds up a list. The files live in a folder of their own.

1. Make the folder and go there: `mkdir -p ~/code/test && cd ~/code/test`. Write `test.py`:

```python
from total import total

assert total([1, 2, 3]) == 6
assert total([]) == 0
print("ok")
```

2. Predict the last line of output, then run `python3 test.py`.
3. Write `total.py`: a function `total(numbers)` that starts a result at 0, adds every number in a loop, and returns the result. Do not use `sum`. Run the test again.
4. Predict: someone replaces your function with `def total(numbers): return len(numbers) * 2`. Does `test.py` still print `ok`? Try it. Then add one claim to `test.py`, above the print, that catches this wrong function, and watch it fail. Put your own function back and watch it pass.
5. Predict, then try: with the wrong function in place once more, what does `python3 -O test.py` print? Put your function back afterwards.
6. Change one thing: in `test.py`, remove the word `assert` from the line with `[1, 2, 3]`, and make that claim false by writing 7. What does the test print now, and why? Put the line back.

```hint
For step 4, work out len([1, 2, 3]) * 2 and len([]) * 2 by hand,
then look for a list where the wrong function and the right one
must differ. For step 6, ask what Python does with a line that is
only a comparison.
```

```answer
2. ModuleNotFoundError: No module named 'total'. The test fails
   before the code exists, which is what a new test should do.

3. total.py:

   def total(numbers):
       result = 0
       for n in numbers:
           result = result + n
       return result

   python3 test.py prints ok.

4. It still prints ok: len([1, 2, 3]) * 2 is 6 and len([]) * 2 is
   0. The test passes a wrong function. One more claim:

   assert total([10]) == 10

   The wrong function gives 2 for it, and the run ends in
   AssertionError at that line. With your own function back, ok.

5. ok. With -O every assert is skipped, so nothing is checked and
   the print is reached.

6. ok. The line total([1, 2, 3]) == 7 is worked out to False, and
   the result is thrown away. Without assert a comparison claims
   nothing.

test.py at the end:

   from total import total

   assert total([1, 2, 3]) == 6
   assert total([]) == 0
   assert total([10]) == 10
   print("ok")
```

## quiz
```quiz
q: In Python, what does the line `assert total([]) == 0` do when the function returns 0, and what does it do when the function returns 5?
a: With 0 the condition is true and nothing happens: the program goes on. With 5 the condition is false, and the program stops with an `AssertionError` whose traceback shows that line.
```

```quiz
q: Why run a new test before the code it checks exists, when you know it will fail?
a: The failing run proves that the test is able to fail. A test that passes whatever the code does checks nothing, and a passing run alone cannot show the difference. Writing it first also makes you decide what the code should do before you write it.
```

```quiz
q: A Python test file checks `total([1, 2, 3]) == 6` and `total([]) == 0`, and both pass. Is the function correct? Give a reason.
a: Not for certain. A test proves only the cases in it. A function that returns `len(numbers) * 2` passes both. A case such as `total([10]) == 10`, where the wrong idea and the right one must differ, would catch it.
```

```quiz
q: A Python program checks a user's input with `assert age >= 0`. Why is that a mistake, and what should it use?
a: Started with `python3 -O`, Python skips every `assert`, and the check is gone. Asserts are for testing your own code. A check on outside data should be an `if` that raises an error such as `ValueError`.
```

```quiz
q: You have found and understood a bug with the input `[1, 10, 100]`. What do you do with that input before repairing the function, and why?
a: Write it into the test file as a claim with the answer you expect, and run it to see it fail. After the repair it passes, and from then on every run of the tests would notice if the same bug came back.
```

```quiz
q: A line in a Python test file reads `total([1, 2, 3]) == 7`, with no `assert` in front, and the function returns 6. What happens when the file runs?
a: Nothing. Python works out the comparison, gets `False`, and throws the result away. Only `assert` turns a false comparison into an error.
```

## mistakes
- Writing the code first and the test after. You never see the test fail, so you never learn whether it can. Run the test once before the code exists.
- A comparison without `assert`. The line is worked out and dropped, and the test passes whatever the code does. Start every claim with `assert`.
- Testing only the ordinary case. Bugs sit at the edges. Add the empty list, a single item and a border value.
- Writing `assert(x == 1, "message")` with brackets round both parts. That is a pair, and a pair that is not empty counts as true. Python warns that the assertion is always true. Leave the brackets out.
- Checking what a user typed with `assert`. `python3 -O` removes it. Use an `if` and raise an error.

## recap
- An `assert` is a claim in code: silent when true, an `AssertionError` when false.
- A test file runs your code on inputs whose answers you know, and it stays, so every later change is checked.
- Test first: write the claim, see it fail, write the code, see it pass.
- A passing test proves the cases in it, so choose edges and inputs that tell wrong ideas from right ones.
- Every bug you fix becomes one more claim.

## next
Next: pytest, a tool that finds every test in a folder, runs them all even when one fails, and shows both sides of a claim that did not hold.
