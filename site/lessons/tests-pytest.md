---
id: tests-pytest
title: pytest runs your tests for you
part: programming
order: 490
minutes: 28
needs: [tests-first]
---
## idea
The test file of the last lesson was a plain program of asserts, and it had three limits. It stopped at the first false claim, so the claims after it were never tried. Its report named a line and not the two values that differed. And with several test files you would have to remember to run each one.

```term pytest
a Python tool that finds the tests in a folder, runs every one of them, and reports each result, with the values of both sides when a claim fails.
```

It works in three steps, and each step has a rule you can use.

It collects. Starting in the folder you are in, pytest reads every file whose name starts with `test_` or ends in `_test.py`. In those files it notes every function whose name starts with `test`.

```term test function
a function whose name starts with `test`, in a file that pytest reads. Its claims are plain asserts.
```

It runs. Each test function is called by itself, inside a `try` of pytest's own. If the function returns, the test has passed. If anything is raised, an `AssertionError` or any other exception, the test has failed, pytest notes it, and goes on to the next function. That is all that passing means: nothing was raised.

It reports: a dot for every pass and an `F` for every failure. For each failure it shows the function with a `>` at the failing line, and under it lines marked `E` with the values. The last line counts.

pytest is not part of Python. On this PC, Python tools come through `uv`.

```term uvx
runs a Python tool without installing it. The first run downloads the tool, which needs the internet once. Later runs reuse the copy that uv keeps.
```

So the command is `uvx pytest -q`, typed in the folder of the tests. `-q` keeps the report short.

## example
Work in `~/code/test`, where `total.py` from the last lesson holds:

```python
def total(numbers):
    result = 0
    for n in numbers:
        result = result + n
    return result
```

Next to it, write `test_total.py`. The second test is wrong on purpose:

```python
from total import total


def test_adds():
    assert total([25, 40, 15]) == 80


def test_empty():
    assert total([]) == 1
```

```bash
cd ~/code/test
uvx pytest -q
```

```output
.F                                                                 [100%]
=================================== FAILURES ===========================
__________________________________ test_empty __________________________

    def test_empty():
>       assert total([]) == 1
E       assert 0 == 1
E        +  where 0 = total([])

test_total.py:9: AssertionError
=========================== short test summary info ====================
FAILED test_total.py::test_empty - assert 0 == 1
1 failed, 1 passed in 0.01s
```

The rules of lines are shortened here to fit, and the time differs from run to run. Read it from the top. `.F` says the first test passed and the second failed. The block shows the failing line, and the `E` lines say what a plain assert never did: the left side was 0, and that 0 came from `total([])`. Then one `FAILED` line for each failure, and the count. Both tests ran: the failure of one did not stop the other.

Change the 1 to 0 in `test_empty`, and run again: `2 passed`.

Now the case that surprises. Add a third test, in which the expected value is wrong and one word is missing:

```python
def test_forgot():
    total([25, 40, 15]) == 81
```

```output
...                                                                [100%]
3 passed in 0.00s
```

It passes, though 80 is not 81. The rule says why: a test passes when nothing is raised. The line worked out a comparison, got `False`, and dropped it. Without `assert`, nothing claims anything. The type checker sees this one: in Neovim the line carries the note `Expression value is unused`. Put `assert` in front, watch the test fail with `assert 80 == 81`, and then correct the number.

## deeper
One run, drawn:

```picture
 uvx pytest -q
   |
   |  collect    test_total.py matches test_*.py
   |             test.py does not: no underscore after "test"
   |             in test_total.py: test_adds, test_empty
   |
   |  run        try:  test_adds()     nothing raised      .
   |             try:  test_empty()    AssertionError      F
   |
   v  report     the failing line, the E lines, the count
```

How can pytest show `0 == 1` when Python's own `AssertionError` carries no values? Before it runs a test file, pytest rewrites the `assert` lines in memory, so that the value of each part is kept when a claim fails. Your file on the disk is not touched. This is why a test needs nothing more than a plain `assert`.

Each test is a separate call, so it has its own local names, as the lesson on scope said. What tests do share is the top level of the file. A list made there and changed by one test is changed for the next one too, and then a test can pass or fail depending on which ran before it. Make the data inside each test function.

A claim can be that an error is raised. pytest has a block for it:

```python
import pytest


def test_refuses_text():
    with pytest.raises(TypeError):
        total(["25", "40"])
```

The test passes when the block raises a `TypeError`, and fails when it raises nothing or something else. Neovim marks the line `import pytest` as an import that cannot be resolved. The checker looks at the Python of this PC, where pytest is not installed. `uvx` supplies pytest for the run only, and the test works.

pytest ends with an exit code, which other programs read: 0 when every test passed, 1 when one failed, 5 when it found no test at all. So `uvx pytest -q && git commit -am "..."` commits only when the tests pass, and `git bisect run uvx pytest -q` lets a test find the commit that broke it.

Three options are worth knowing. `-k empty` runs only the tests with `empty` in their name. `-x` stops at the first failure. `--collect-only -q` lists the tests pytest found, and runs none.

pytest leaves a folder `.pytest_cache` behind, and Python leaves `__pycache__`. Both are safe to remove, and neither belongs in a commit.

## exercise
Work in `~/code/test`, with `total.py` and the `test_total.py` of the example, its three tests passing.

1. Predict first: `test.py` from the last lesson is in the same folder. Does pytest run it? Check with `uvx pytest --collect-only -q`.
2. Break the code on purpose. In `total.py`, change `result = 0` to `result = 1`. Predict which tests fail and what each `E` line says. Run `uvx pytest -q`. Then put the 0 back and run again.
3. Predict, then try: `uvx pytest -q -k empty`. How many tests run, and what does the last line say about the others?
4. Add the test `test_refuses_text` from the lesson, with `import pytest` as the first line of the file. Run it. Then change one thing: `TypeError` becomes `ValueError`. Predict whether the test passes, and what the report shows.
5. Without running: a file `checks.py` holds a function `test_one` with a false assert. A file `test_more.py` holds a function `check_two` with a false assert. What does `uvx pytest -q` report for these two files, and why?

```hint
For step 1, read pytest's rule for file names letter by letter.
For step 2, a result that starts at 1 is 1 too large for every
list. For step 5, apply both naming rules in turn: which files are
read, and which functions in them are called?
```

```answer
1. No. The list shows test_total.py::test_adds, ::test_empty and
   ::test_forgot. The name test.py does not start with test_ and
   does not end in _test.py, so pytest never reads it.

2. test_adds and test_empty fail, and with the corrected
   test_forgot all three do: FFF.
   E       assert 81 == 80
   E       assert 1 == 0
   E       assert 81 == 80
   Every result is 1 too large. With result = 0 again: 3 passed.

3. One test runs: test_empty. The last line reads
   1 passed, 2 deselected

4. With TypeError the test passes: adding 0 and "25" raises that
   error, as the block claims. With ValueError the test fails. The
   report shows the line total(["25", "40"]), then the lines of
   total itself with
   E           TypeError: unsupported operand type(s) for +: 'int'
   and 'str'
   The block waited for a ValueError. A TypeError is another
   error, so it passed through and failed the test.

5. Nothing fails. checks.py is never read, because of its name, so
   test_one is not found. test_more.py is read, but check_two does
   not start with test, so it is not called. Two false claims, and
   no report: a wrong name hides a test completely. Look at the
   count in the last line after adding tests.
```

## quiz
```quiz
q: Which files does pytest read in a folder, and which functions in them does it run?
a: Files whose names start with `test_` or end in `_test.py`, and in those files every function whose name starts with `test`. A file called `test.py` or `checks.py` is skipped, and so is a function called `check_total`.
```

```quiz
q: A pytest test function contains the single line `total([25, 40, 15]) == 81`, and the function `total` returns 80. Does the test pass or fail, and why?
a: It passes. A test fails only when something is raised. Without `assert`, the comparison is worked out to `False` and thrown away, so nothing is raised.
```

```quiz
q: A plain Python file of asserts stops at the first false one. What does pytest do differently when the second of five test functions fails, and why can it?
a: It records the failure and runs the other three. pytest calls each test function separately and catches whatever it raises, so one failure cannot stop the rest. The report then lists every failure.
```

```quiz
q: In a pytest report, a failing test shows the lines `E  assert 0 == 1` and `E  +  where 0 = total([])`. What do they tell you?
a: The claim compared 0 with 1. The 0 was the value that the call `total([])` returned, and 1 is what the test expected. So either the function is wrong for an empty list, or the expected value in the test is.
```

```quiz
q: Two pytest tests in one file use the same list, which is made at the top level of the file, and the first test appends to it. What can go wrong, and what is the repair?
a: The second test sees the list as the first one left it, so its result depends on which test ran before it, or on whether the first ran at all. Make the list inside each test function, so that every test starts from its own data.
```

```quiz
q: The command `uvx pytest -q && git commit -am "done"` is run and one test fails. Is a commit made, and how is that decided?
a: No. pytest ends with exit code 1 when a test fails and 0 when all pass. `&&` runs the command after it only when the one before ended with 0.
```

## mistakes
- Naming the file `tests.py` or `check.py`. pytest skips it and reports `no tests ran`. Name it `test_something.py`.
- A comparison without `assert` in a test function. The test passes whatever the code returns. Start the line with `assert`.
- Running pytest in another folder. It collects that folder's tests, not yours. `cd` into the project first.
- Sharing a list or dictionary between tests at the top of the file. One test's changes leak into the next. Build the data inside each test.
- Reading only whether the run was green. A test that was never collected cannot fail. After adding a test, check that the count in the last line went up.

## recap
- pytest collects files named `test_*.py` and functions named `test...`, calls each one separately, and reports them all.
- A test passes when nothing is raised, so a claim must be an `assert`.
- A failure shows the line and the values of both sides.
- `uvx pytest -q` runs it; the exit code says pass or fail to other programs.
- Tests share nothing but the top level of their file, so make the data inside each test.

## next
Next: a program that runs by its own name, from any folder, so that it can be used without `python3` in front.
