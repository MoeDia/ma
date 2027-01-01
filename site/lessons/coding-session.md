---
id: coding-session
title: A coding session, start to finish
part: programming
order: 785
minutes: 30
needs: [nvim-daily-keys, tests-first, git-commit, fzf-fd-ripgrep, zoxide-eza-bat]
---
## idea
You now have a finder, an editor with a grammar, a language server, tests, diffs and commits. Each was learnt alone. Used alone, in no fixed order, they do not protect you from the usual way a session goes wrong: an hour of changes in five files, then a first run, then an error, and no way to tell which of the hour's changes caused it. The lessons on debugging showed how to find such a mistake afterwards. This lesson is about never being far from one.

The answer is an order. The same few steps, again and again, with one small change in each round.

```term loop
one round of work on code: say what you want as a test, see it fail, change the code, see every test pass, read what you changed, commit. Then the next round.
```

1. Go to the project. `cd` and a piece of the folder's name is enough, because `cd` is zoxide here.
2. Write a test that says what the code should do next. Run the tests and watch the new one fail.
3. Change the code: the least that makes the test pass. The language server marks slips while you type.
4. Run the tests. All of them must pass, the old ones too.
5. Read `git diff`. It shows every line you changed, including the ones you did not mean to change.
6. Commit, with one sentence that says what the code now does.

Each step is a check of a different kind, and each catches what the one before it cannot. The server catches a misspelt name in a second. The tests catch code that is well formed and wrong. The diff catches the stray edit in a file you only meant to read. The commit turns "it works now" into a state you can return to.

Two terminals side by side are enough: Neovim in the left one, and a prompt in the right one for running the tests and for git. Start with the first terminal alone on a desk. `Super+Enter` then opens the second beside it, because a window that fills the screen is wider than tall.

A repository should hold what you wrote, and nothing that programs made while running.

```term .gitignore
a file in a repository that lists names git should leave alone, one pattern to a line. Files that match are not shown by `git status` and not added.
```

## example
The folder `~/code/test` holds `total.py`, `test.py` and `test_total.py` from the lessons on tests. Begin from a state you know: go there and run the tests.

```bash
cd test
uvx pytest -q
```

The last line must read `4 passed`. If `test_refuses_text` fails, it still says `ValueError` from the last exercise: put `TypeError` back. The folder is not a repository yet. Set that up once:

```bash
git init
git status --short
```

```output
Initialized empty Git repository in /home/you/code/test/.git/
?? __pycache__/
?? test.py
?? test_total.py
?? total.py
```

`cd test` found the folder from anywhere, because you have been there. `__pycache__` was made by Python and is not yours to commit. The folder `.pytest_cache` is there too, as `ls -a` shows, but git does not list it: pytest puts a `.gitignore` of its own inside it. Write one line for the other, then commit the four files by name:

```bash
echo "__pycache__/" > .gitignore
git add .gitignore total.py test.py test_total.py
git commit -q -m "start with total and its tests"
git status --short
```

The last command prints nothing: all is committed. Now one round of the loop. The aim: a function `best(numbers)` that returns the largest number. Start Neovim in the left terminal with `nvim`, open `test_total.py` with `Space f`, and write the test first. Change the import line, and add a test at the end:

```python
from total import best, total
```

```python
def test_best():
    assert best([25, 40, 15]) == 40
```

Before you save, the first check has spoken. On the import line the server says `"best" is unknown import symbol`. That is the failing test, seen a step early. Save with `:w` and run the tests in the right terminal:

```bash
uvx pytest -q
```

```output
E   ImportError: cannot import name 'best' from 'total' (/home/you/code/te
ERROR test_total.py
1 error in 0.04s
```

These are three of the lines, cut to fit. It fails for the right reason: the function does not exist. In Neovim, `Space f` opens `total.py`. Add at its end:

```python
def best(numbers):
    result = numbers[0]
    for n in numbers:
        if n > result:
            result = n
    return result
```

Save, and press `Ctrl+6`: the mark on the import line is gone. Run again, and read what changed:

```bash
uvx pytest -q
git diff --stat
```

```output
.....                                                               [100%]
5 passed in 0.00s
 test_total.py | 6 +++++-
 total.py      | 8 ++++++++
 2 files changed, 13 insertions(+), 1 deletion(-)
```

Two files, as intended. `git diff` alone shows the lines themselves, through delta. Now keep it. `lg` opens lazygit, a full-screen front for git:

```keys
lg         the changed files at the left, the diff of one at the right
Space      on the top line: both files are staged, their M moves left
c          a box asks for the commit's sentence
Enter      after typing "total.py finds the best day": committed
q          leave lazygit
```

One line stays marked in `test_total.py` all the while: `Import "pytest" could not be resolved`. The server does not know the tool that `uvx` fetches. It is the one mark in this folder that you may pass by.

## deeper
What each check sees, and how soon:

```picture
 check     answers after   sees                      cannot see
 --------  --------------  ------------------------  ------------------
 server    each key        names, calls, kinds of    values; what the
                           value                     code should do
 tests     a second        the behaviour a test      whatever no test
                           claims                    claims
 diff      when asked      every changed line        whether a line is
                                                     right
 commit    kept for good   a state to return to      -

      test fails -> change -> tests pass -> diff -> commit
          ^                                            |
          +------------- next small aim ---------------+
```

The loop works because of one number: how far you are from the last state in which every test passed. After a commit that distance is nothing. After ten lines it is ten lines, and when a test turns red, the cause is among those ten. `git diff` prints exactly them: the list of suspects. That is the search of the lesson on bisecting, done before there is anything to search. After an hour without a commit, the list is the hour.

It also gives a cheap way out. When an attempt goes wrong and you cannot see why, `git restore` on the files puts back the last commit, as in the lesson on undoing, and you begin the round again with a smaller step. Losing five minutes of typing is a good trade for not losing an afternoon.

Watching the test fail is part of the loop for the reason the lesson on tests gave: a test that cannot fail checks nothing. Here the first run failed with an ImportError, which proves the test reaches for `best`. Had it passed, the test would be the mistake.

The steps can be chained with what you know from bash. pytest's exit code is 0 only when every test passed, so `uvx pytest -q && git commit -am "..."` commits only then. `-a` takes every changed file that git already tracks. A new file still needs `git add`.

lazygit shows the same things as the commands: the two columns of `git status --short` as two sides, and `git diff` at the right. Its use is seeing them together, and staging part of your changes when two aims got mixed into one round.

The limit: every check here is about the code as written. None of them knows whether `best` was the right thing to build.

## exercise
One more round, on your own. The aim: `best([])`, the best of nothing, should be `None`.

1. Predict first: what does `best([])` do now? Read the function before you answer.
2. Write the test `test_best_of_nothing` at the end of `test_total.py`: it claims that `best([])` is `None`. Save, and run `uvx pytest -q`. Was your prediction right?
3. Change `best` so that the test passes, with the least code. Run the tests: how many pass?
4. Run `git diff --stat`. Which files does it name, and how many lines? Commit with `uvx pytest -q && git commit -am "best gives None for an empty list"`.
5. Change one thing, to watch the checks work. In `best`, change `>` to `<`. Save. Predict: does the server mark it? Do the tests notice? Run them, then throw the change away with `git restore total.py` and run them once more.
6. Run `git log --oneline`. What does each line of the history say?

```hint
For step 1, the function's first line reads numbers[0]. For step 3,
an empty list is false in an if. For step 5, ask what kind of
mistake it is: one of form, or one of meaning?
```

```answer
1. It stops with IndexError: list index out of range, at
   result = numbers[0]: an empty list has no item 0.

2. The test:

   def test_best_of_nothing():
       assert best([]) is None

   pytest reports the IndexError at total.py, in best, and ends
   with: 1 failed, 5 passed

3. Two lines at the top of best:

   def best(numbers):
       if not numbers:
           return None
       result = numbers[0]

   6 passed.

4. test_total.py | 4 ++++ and total.py | 2 ++ : two files
   changed, 6 insertions. The commit is made, because pytest
   ended with exit code 0.

5. The server marks nothing: n < result is well formed, and the
   names exist. The tests notice at once: test_best fails with
   assert 15 == 40, since the function now finds the smallest.
   After git restore total.py the file is the committed one, and
   6 pass again.

6. Three lines, newest first, with other codes on your PC:

   0806147 best gives None for an empty list
   7e6bb5a total.py finds the best day
   f7b5667 start with total and its tests

   Each says what the code can do from that commit on. Read from
   the bottom, it is the story of the program.
```

## quiz
```quiz
q: Two programmers make the same ten small changes to a program. One runs the tests and commits after each; the other runs nothing until all ten are made. A test fails at the end for both. Why is the first one's search so much shorter?
a: For the first, the failure appeared right after one change, so the cause is among the few lines changed since the last passing state, and `git diff` lists exactly those. The second knows only that the cause is somewhere in ten changes, which may also act on each other.
```

```quiz
q: In a coding session with a language server, tests and `git diff`, a comparison is typed as `<` where `>` was meant. Which of the three notices, and why not the others?
a: The tests, if one of them claims a result that depends on the comparison. The server reads form, and `<` is as well formed as `>`. The diff shows the line as changed but cannot know which sign is right. Only running the code against an expected value shows that the behaviour is wrong.
```

```quiz
q: Why should a new test be run, and seen to fail, before the code it tests is written?
a: A passing run proves something only if the test is able to fail. Seeing it fail, for the expected reason, shows that the test reaches the code and checks it. A test that passes before the code exists is itself wrong.
```

```quiz
q: After running a Python program with pytest in a new git repository, `git status` lists a folder `__pycache__`. Should it be committed? What is the usual way to deal with it?
a: No. It holds files Python made while running, which can be made again at any time and differ from PC to PC. A line `__pycache__/` in the repository's `.gitignore` file tells git to leave the folder alone; the `.gitignore` itself is committed.
```

```quiz
q: What does the command line `uvx pytest -q && git commit -am "message"` do when one test fails, and which rule of bash decides it?
a: Nothing is committed. `&&` runs the command on its right only when the one on its left ended with exit code 0, and pytest ends with 1 when a test fails. So a commit made this way always holds code whose tests passed.
```

```quiz
q: Halfway through a change, the tests fail and you cannot see why. Your last commit was five minutes ago and all tests passed then. What does that commit let you do?
a: Go back. `git diff` shows every line changed since it, which is where the cause must be. If that does not help, `git restore` on the changed files puts the committed versions back, and you make the change again in smaller steps, running the tests after each.
```

## mistakes
- Changing many things before running anything. When it breaks, every change is a suspect. One aim a round, and run the tests after each.
- Writing the code first and the test after. The test is then shaped by what the code does, not by what it should do, and it was never seen to fail.
- Committing with `git add .` in a folder with no `.gitignore`. Folders that programs made, such as `__pycache__`, go into the history. Write the `.gitignore` first, and read `git status` before the commit.
- Skipping the diff because the tests passed. Tests check what they claim. The diff is where you see the leftover print and the line changed by accident.
- Running the tests on a buffer you have not saved. pytest reads files. `:w` first, or `:wa` when several buffers changed.

## recap
- Work in rounds: a failing test, the least code that passes it, all tests, the diff, a commit.
- The server, the tests and the diff are three different checks; each sees what the others cannot.
- Small rounds keep you close to a state where everything passed, so a failure has few possible causes and a retreat costs little.
- A `.gitignore` keeps what programs made out of the repository; a commit holds only what you wrote.
- `uvx pytest -q && git commit` ties the commit to passing tests.

## next
Next: Lua inside Neovim, starting with the two things your config does most: setting options and making keys.
