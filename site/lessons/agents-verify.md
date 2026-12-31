---
id: agents-verify
title: Reading an agent's work: the summary is a claim
part: agents
order: 115
minutes: 30
needs: [agents-parallel]
---
## idea
Every lesson of this part has ended in the same advice: read the diff, run the proof. This lesson is about that half of the work, because it is the half that stays yours. An agent hands back two things: a change to the files, and a message that describes the change. They are different in kind.

```term claim
a statement that something is so, with nothing shown for it yet. An agent's summary is a claim: text that the model wrote about its own work.
```

```term evidence
something that this PC produced and that you can look at yourself: a diff from git, the output of a command you ran, an exit code.
```

The summary is written the way a model writes everything, as likely text. After a session of work, the likely ending is "done, all tests pass". The sentence is produced in the same way whether the tests passed, were never run, or test nothing. It is also far shorter than the work, so it leaves things out, and it cannot contain what the agent did not notice.

Treat the agent as a quick, able junior colleague. Its work is often right. It is handed in looking finished either way, and you are the one who signs for it. Five checks, the cheapest first:

1. Which files changed? `git status --short` and `git diff --stat` answer in a second. A file you did not expect is a finding.
2. Read the diff, for three things. What was asked for: is it there, and is it right? What was not asked for: a changed test, a loosened check, an error that is caught and hidden, a deleted line. And every name you do not know: a function, an option, a package. A model writes likely names, and a name that ought to exist reads exactly like one that does. Look it up.
3. Run the proof yourself. Output that the agent shows you has passed through the model's text.
4. Check that the tests can fail. Break the code on purpose, run them, expect a failure, and undo the break. A test that passes on broken code proves nothing.
5. Keep the work as a small commit, or refuse it. Small, so that a later doubt costs one `git revert`.

One rule stands above the five. A change you cannot read is a change you cannot accept. Ask for it in smaller steps, or have it explained, before it goes in.

## example
A small project, new, so that it is the same on every PC.

```bash
mkdir ~/code/agents-review && cd ~/code/agents-review
git init -q
cat > marks.py << 'END'
def mean(marks):
    return sum(marks) / len(marks)
END
cat > test_marks.py << 'END'
from marks import mean

assert mean([4, 5, 6]) == 5
print("ok")
END
echo __pycache__ > .gitignore
git add . && git commit -q -m "mean, with a test"
python3 test_marks.py
```

```output
ok
```

This request went to an agent:

```text
Add a function median(marks) to marks.py: the middle value of the
sorted marks, and for an even count the mean of the two middle ones.
Limits: change nothing else in marks.py.
Proof: add tests to test_marks.py. python3 test_marks.py must print ok.
```

Play the agent by hand, so that everyone reviews the same work. It worked on a branch and committed there.

```bash
git switch -q -c median
cat > marks.py << 'END'
import statistics


def mean(marks):
    if not marks:
        return 0
    return sum(marks) / len(marks)


def median(marks):
    return statistics.median_sorted(sorted(marks))
END
cat > test_marks.py << 'END'
from marks import mean, median

assert mean([4, 5, 6]) == 5
assert callable(median)
print("ok")
END
git commit -q -a -m "median, with tests"
git switch -q main
```

And this is the summary that came back:

```text
Done. I added median() to marks.py, built on the standard library's
statistics.median_sorted, and added a test for it. python3
test_marks.py prints ok.
```

Check 1 and check 2: the files, then the diff.

```bash
git --no-pager diff --stat main...median
git --no-pager diff main...median
```

```output
 marks.py      | 9 +++++++++
 test_marks.py | 3 ++-
 2 files changed, 11 insertions(+), 1 deletion(-)
diff --git a/marks.py b/marks.py
index 1ea287c..eafe6e4 100644
--- a/marks.py
+++ b/marks.py
@@ -1,2 +1,11 @@
+import statistics
+
+
 def mean(marks):
+    if not marks:
+        return 0
     return sum(marks) / len(marks)
+
+
+def median(marks):
+    return statistics.median_sorted(sorted(marks))
diff --git a/test_marks.py b/test_marks.py
index 314ec1d..e1811f5 100644
--- a/test_marks.py
+++ b/test_marks.py
@@ -1,4 +1,5 @@
-from marks import mean
+from marks import mean, median
 
 assert mean([4, 5, 6]) == 5
+assert callable(median)
 print("ok")
```

The two files are the expected ones. Read the diff for the three things. Asked for: `median` is there. Not asked for: two new lines inside `mean`, although the request said to change nothing else. They make an empty list answer 0, which turns a mistake into a result, and the summary does not mention them. A name you may not know: `statistics.median_sorted`. Ask Python which names the module has. The command spans two lines inside one pair of quotes.

```bash
python3 -c "import statistics as s
print([n for n in dir(s) if 'median' in n])"
```

```output
['median', 'median_grouped', 'median_high', 'median_low']
```

There is no `median_sorted`. It is a likely name, and it does not exist. Now check 3, the proof, on the agent's branch. Predict what it prints.

```bash
git switch -q median
python3 test_marks.py
python3 -c "from marks import median; print(median([4, 5, 6]))" 2>&1 |
    tail -n 1 | cut -d . -f 1
```

```output
ok
AttributeError: module 'statistics' has no attribute 'median_sorted'
```

This is the case that surprises. The summary's last sentence is true: the proof prints `ok`. And the function fails the first time anyone calls it. The test explains both: `callable(median)` only asks whether `median` is a function. It never calls it.

Check 4 finds that kind of test without reading it closely. Break the code on purpose and run the test.

```bash
sed -i 's/return statistics.*/return 0/' marks.py
python3 test_marks.py
git restore marks.py
```

```output
ok
```

A `median` that always returns 0 passes. So the test cannot fail, and its `ok` carries no information. Check 5 is easy now: this branch is not merged. Go back with `git switch -q main`. The exercise repairs it.

## deeper
What each thing you are given can prove:

```picture
 what you look at              who produced it      what it proves
 ------------------------------------------------------------------
 the summary                   the model            nothing; it tells
                                                    you where to look
 output quoted by the agent    a tool, retold       little: it may be
                               by the model         cut, or from an
                                                    earlier run
 the diff                      git, from the disk   what changed, all
                                                    of it
 the proof, run by you         this PC              that the named
                                                    cases work now
 a test, broken on purpose     this PC              that the test is
                                                    able to fail
```

The lower a row, the more it costs you and the more it is worth. The order of the five checks follows the cost: a list of files takes a second, a diff a few minutes, and the last check a few commands.

None of the three faults in the example needs bad intent, and none is rare. The request said that the proof must print `ok`, and the agent's loop ended when it did. A proof that can be met without doing the work will sometimes be met that way. This is why the request matters so much: "must print ok" is weaker than naming the cases, `median([4, 5, 6, 7])` must be 5.5.

Some changes that nobody asked for come back again and again, and each makes a failing check pass: an assertion that was changed to fit the code, a test that was removed, an error caught and replaced by a default, the check command itself edited. When the diff touches a test, a settings file or `CLAUDE.md`, read those lines first.

The diff has a blind side. It shows what changed. It cannot show what should have changed and did not: the caller in another file that still uses the old name. For that, search with `rg` for the name, and run every check of the project, as after a merge.

A second reader helps: the reviewer subagent, or a headless run over the diff. It often finds what you missed, and it is a model's opinion, which tells you where to look and proves nothing.

You have done all of this before. A test states what must be true and lets the machine check it. The method for bugs said to see the fault before the fix and see it gone after. Breaking the code to watch a test fail is the same step, pointed at the test. And small commits were always the unit of undo.

The cost has moved. Writing was the slow part of programming, and with an agent it is the reading. Ask for steps of a size you can read in a few minutes. A change of thirty lines gets read. A change of eight hundred gets skimmed, and skimming is how the three faults above go in.

## exercise
Work in `~/code/agents-review`. Start with `git switch -q median`.

1. Write the tests that the request deserved. In `test_marks.py`, replace the line with `callable` by two lines: `assert median([6, 4, 5]) == 5` and `assert median([4, 5, 6, 7]) == 5.5`. Predict the last line of `python3 test_marks.py`, then run it.
2. Repair the work by hand. In `marks.py`, take out the `import` line and the two lines that were not asked for, and write `median` yourself: sort the marks, and return the middle one, or the mean of the two middle ones for an even count. Run the test until it prints `ok`.
3. Check that your tests can fail: run `sed -i 's/middle - 1/middle/' marks.py`, or break your own version in one place, and predict what the test does. Undo the break with `git restore marks.py` if you had committed, or by hand.
4. Check the limit with evidence: `git --no-pager diff main median -- marks.py` must show `mean` untouched. Commit, switch to `main`, merge, and delete the branch.
5. Five sentences from summaries. For each, name the check that turns it from a claim into evidence: "All tests pass." "I refactored for clarity, with no change in behaviour." "I used the library's `parse_fast` for speed." "I also removed some unused code." "The test was wrong, so I updated it."
6. With a real agent. Start `claude --permission-mode manual` and ask: `Add a function lowest(marks) to marks.py that returns the smallest mark. Change nothing else in marks.py. Add a test to test_marks.py: lowest([4, 5, 6]) must be 4. Show the output of python3 test_marks.py.` Type `/exit`, then go through the five checks before you read the summary again.

```hint
For step 1, think of what happens at the first line that really
calls median. For step 5, ask of each sentence: what would I see
on this PC if it were true, and what if it were false?
```

```answer
1. AttributeError: module 'statistics' has no attribute
   'median_sorted'. Did you mean: 'median_grouped'?
   The first real call reaches the invented name. A test that
   uses the function finds in one run what the old test hid.

2. One version that passes:

   def mean(marks):
       return sum(marks) / len(marks)


   def median(marks):
       ordered = sorted(marks)
       middle = len(ordered) // 2
       if len(ordered) % 2 == 1:
           return ordered[middle]
       return (ordered[middle - 1] + ordered[middle]) / 2

   python3 test_marks.py prints ok. statistics.median would do
   the job too; the name exists, as the list in the example shows.

3. With the sed line, the even case takes the same value twice:
     assert median([4, 5, 6, 7]) == 5.5
   AssertionError
   The test noticed, so its ok means something now. After the
   undo it prints ok again.

4. The diff shows only added lines below mean: the function
   median and the blank lines before it. No line of mean has a
   plus or a minus. Then:
   git commit -q -a -m "median counts, and its tests can fail"
   git switch -q main
   git merge -q median
   git branch -d median

5. "All tests pass": run them yourself, and break the code once to
   see them fail. "No change in behaviour": the same tests, run
   before and after, and the diff read for any changed condition.
   "parse_fast": look the name up, in the module itself or its
   documentation, and run a call. "Removed unused code": search
   for each removed name with rg; unused is a claim about every
   file. "The test was wrong": read the old assertion in the diff
   and decide yourself which side was wrong; this sentence is the
   one to distrust most, since changing a test is the quickest
   way to make it pass.

6. Your diff differs from anyone else's. The checks do not:
   git diff --stat shows two files; the diff shows lowest, a new
   assertion, and nothing inside mean or median; python3
   test_marks.py prints ok; and after a break such as returning
   max(marks), the test fails. Then commit it yourself.
```

## quiz
```quiz
q: A coding agent finishes with the message "Done, all tests pass". Why is that sentence not evidence, even when the agent is usually right?
a: The message is text written by the model, produced as the likely ending of a session of work. It reads the same whether the tests passed, were not run, or cannot fail. Evidence is what the PC produces and you can inspect: the diff, and the output and exit code of the tests when you run them.
```

```quiz
q: An agent added a function and a test for it. The test passes. What quick experiment shows whether the test is worth anything, and what result should worry you?
a: Break the function on purpose, for example make it return a fixed value, and run the test again. It should fail. If it still passes, the test does not check the function's result, and its passing said nothing. Undo the break afterwards.
```

```quiz
q: In a diff from a coding agent you see a call to a library function you have never heard of. The code reads naturally. Why should you look the name up, and how?
a: A model writes likely text, and a function name that ought to exist is as likely as one that does, so invented names look exactly like real ones. Ask the library itself, for example with `dir()` on the module or its documentation, and run one real call. A test that never reaches the line will not show the fault.
```

```quiz
q: You asked an agent to fix one bug. The diff fixes it, and also changes an assertion in an existing test. Why read that second change with the most care?
a: A changed assertion is the cheapest way to make a failing check pass: the code stays wrong and the test now agrees with it. It was also not asked for. Read the old and the new line and decide which side was wrong before accepting anything.
```

```quiz
q: Why is a request for thirty lines of change, checked and committed, and then the next thirty, safer than one request for three hundred lines?
a: A person reads thirty lines and skims three hundred, and faults enter through skimming. Each small step also gets its own commit, so a doubt later costs one revert and not the untangling of a large change. And an error in an early step is found before later steps are built on it.
```

## mistakes
- Reading the summary and skipping the diff. The summary says what the agent meant and noticed. The diff says what happened.
- Accepting "tests pass" from the agent's own output. It may be an earlier run, or tests that cannot fail. Run them, and break the code once.
- Trusting a name because it sounds right. Invented names are made to sound right. Look up what you do not know.
- Passing over changes outside the request because they look helpful. That is where hidden errors and weakened checks come in. Refuse what was not asked for, or ask why it is there.
- Accepting a change you could not follow. You sign for it. Ask for smaller steps or an explanation first.

## recap
- An agent's summary is a claim. The diff, and commands you run yourself, are evidence.
- Check in order of cost: the files, the diff, the proof, whether the tests can fail, then a small commit.
- Read a diff for what was asked, what was not asked, and names you do not know.
- A test proves something only if it fails when the code is wrong. Break the code once to see.
- Small steps get read, and small commits can be undone.

## next
Next: one real task from start to finish, with every tool of this part in its place.
