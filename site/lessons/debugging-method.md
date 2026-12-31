---
id: debugging-method
title: A bug is found by method
part: programming
order: 410
minutes: 25
needs: [small-project]
---
## idea
A traceback names a line. A type checker names a line. The bugs that cost the most time give you neither: the program runs to its end, every kind is right, and the answer is wrong.

```term bug
a gap between what you expected a program to do and what it really did. A crash is only one kind of gap.
```

The natural move is to read the code and change whatever looks wrong. It fails for two reasons. You read what you meant to write, so the mistake looks right to you. And every change that was not tested alone adds a new unknown to a program that already has one.

A method does better. It has one thing to prepare, and three moves.

Prepare: say what you expected. Work the answer out by hand and write it down before you run anything. Without that number there is no gap to measure, and a wrong answer looks fine.

Repeat. Find one command that shows the bug every time you run it. Then make the input smaller while the bug still shows.

```term smallest case
the smallest input that still shows a bug. Less data runs through less of the program, so there are fewer places left to look.
```

Halve. The values in a program start right and end wrong, so somewhere between they turn. Look at the middle, not from the top. Whatever you see there clears half of the program. The size of the gap, and the first item it touches, often point at the place directly.

Change one thing. Say a guess that explains the gap, and what the guess predicts for a run you have not made yet. Make the one change. Run the same command again. If the change did not help, put it back before you try the next.

The method treats the program as something to measure. Each run answers one question, and you decide the question before you run.

## example
In `~/code/python`, three books of a reading log. The total should be 220 + 96 + 310 = 626. Write `log.py`:

```python
pages = [220, 96, 310]
total = 0
for i in range(1, len(pages)):
    total = total + pages[i]
print(total)
```

```bash
python3 log.py
```

```output
406
```

Expected 626, got 406. The bug repeats on every run, so the first move is done. Now measure the gap: 626 - 406 = 220. That is exactly the first book.

A gap can also be made to speak. Choose an input in which every item leaves its own mark on the answer. Change the first line to `pages = [1, 10, 100]`. You expect 111. Guess what it prints:

```output
110
```

The missing 1 is the first item, and nothing else is wrong: the 10 and the 100 are there. This is the smallest case, and it has already halved the program. The adding works. What goes wrong is which items the loop visits. Look at that one thing:

```bash
python3 -c 'print(list(range(1, 3)))'
```

```output
[1, 2]
```

The loop visits places 1 and 2. Lists count from 0, so place 0 is never added. The guess explains the gap, and it predicts something: with `range(len(pages))` the small case prints 111. Make that one change and run. It prints 111. Put the three books back: 626.

Now the case that surprises. Someone else looks at the first run, sees that 220 is missing, and changes one other thing in the old program: `total = 0` becomes `total = 220`.

```output
626
```

The answer is right, and the bug is still there. The loop still skips the first item; the missing amount has been written in by hand. The small case shows it at once: with `[1, 10, 100]` this version prints 330. A fix counts only when you can say why the bug happened, and when a second input agrees.

## deeper
Written as a table, the hunt is four runs. Each has one change, an expected value fixed before the run, and something learned:

```picture
 run  what changed               expected   got   learned
 ---  -------------------------  --------   ---   -------------------
  1   nothing                       626     406   it repeats; gap 220
  2   input [1, 10, 100]            111     110   only item 0 is lost
  3   range(1, ...) to range(...)   111     111   the guess was right
  4   input back to the books       626     626   fixed, and shown
```

Why one change at a time? With two changes made together there are four programs: neither change, the first alone, the second alone, both. You ran one of the four. If the answer is right, you cannot tell which change did it, or whether one of them is a new bug that the other hides. One change gives one clear answer.

Why the smallest case? The table from the lesson on stepping through a loop had one row for each turn. Three items make three rows, which you can check by hand. Three thousand items make a table nobody reads.

The first move can be the hard one. Some bugs do not repeat: the same command is right on one run and wrong on the next. Then something differs between the runs that you have not seen yet. The input may differ. The time may. So may the order of a set: the lesson on hash tables said that the hash of a string changes every time Python starts, and so `print({"tea", "milk", "juice"})` writes its three words in a different order from run to run. A program that takes "the first" value of a set is right on some runs only. Until you can name what differs, you cannot make the bug repeat, and you cannot show that a fix worked.

Two more things are worth doubting. The expected value came from you, so check your sum before you accuse the program. And the method costs less the earlier it starts. The habit of running after every small piece is halving done ahead of time: when a run goes wrong, the bug is in the few lines since the last good run.

## exercise
A week of temperatures. The program should count the days with 20 degrees or more. Work in `~/code/python` and write `warm.py`:

```python
def warm_days(temps):
    count = 0
    for t in temps:
        if t > 20:
            count = count + 1
    return count


week = [18, 21, 20, 25, 30, 14, 20]
print(warm_days(week))
```

1. Before you run it: count by hand the days with 20 or more, and write the number down.
2. Run it. How large is the gap? Which value appears in the list exactly that many times?
3. Find the smallest case: the shortest list for which the function gives a wrong answer. Say what you expect for it and what you get.
4. Write down a guess that explains the gap, and what it predicts for `[19, 20, 21]`. Then run that list.
5. Change one thing, and run all three lists again: the week, your smallest case, and `[19, 20, 21]`.
6. A puzzle. Someone repaired the same program with two changes at once: `>` became `>=`, and `count = 0` became `count = 1`. Their program prints 6 for the week. Which change is the fix, and which is a new bug? Which input would show the new bug most plainly?

```hint
The gap is 2, and the list holds 20 twice. A list of one item is a
candidate for the smallest case. For the puzzle, undo one change at
a time, and ask what the function should give for no days at all.
```

```answer
1. Five: 21, 20, 25, 30 and 20.

2. It prints 3. The gap is 2, and 20 is in the list twice. The gap
   points at the days with exactly 20.

3. [20]. You expect 1 and get 0:

   print(warm_days([20]))

4. The guess: > leaves out a day of exactly 20; "20 or more" needs
   >=. The prediction: [19, 20, 21] gives 1 now, counting only 21,
   where 2 would be right. It does print 1.

5. The one change is on line 4:

       if t >= 20:

   Now the week gives 5, [20] gives 1 and [19, 20, 21] gives 2.

6. >= is the fix. count = 1 is a new bug: it adds 1 to every
   answer, so the 5 became 6. The empty list shows it most plainly:
   warm_days([]) should be 0 and gives 1. With both changes made at
   once, nothing told the writer which one moved the answer.
```

## quiz
```quiz
q: A program prints 406 where you worked out 626 by hand, and its input is a list of three numbers, one of them 220. What does the size of the gap tell you, and what would you look at next?
a: The gap is 220, exactly one of the inputs, so that one item is probably never added, and the rest of the sum works. Look at which items the loop visits, not at the adding.
```

```quiz
q: Why does the debugging method ask you to write down the expected answer before running the program?
a: A bug is a gap between expected and real. Without an expected value fixed in advance there is nothing to measure against, and a wrong answer that came without an error looks fine. It also stops you from adjusting what you "expected" to fit what you see.
```

```quiz
q: While hunting a bug you make two changes to a program and it then prints the right answer. Why is that worse than making one change, running, then the other?
a: With two changes there are four possible programs and you tested one. You cannot tell which change fixed the bug, or whether one of them is a new bug that happens to be hidden on this input. One change per run gives one clear answer.
```

```quiz
q: A change makes a program print the right answer for the one input you were testing. What two things should be true before you call the bug fixed?
a: You can say why the bug happened and why the change removes that cause. And a second, different input also gives the right answer. A change such as starting a total at the missing amount passes the first input and fails the second.
```

```quiz
q: When testing a function that adds up a list, why is `[1, 10, 100]` a more useful input than `[5, 5, 5]`?
a: Each item leaves its own mark on the answer. A result of 110 says the first item was lost, and 11 says the last was. With `[5, 5, 5]` a result of 10 says one item is missing and cannot say which.
```

```quiz
q: A Python program gives the right answer on some runs and a wrong one on others, with the same command and the same files. What does that tell you, and what is the first job?
a: Something differs between the runs that you have not found yet, such as the time, or the order in which a set of strings is walked. The first job is to name that difference and make the bug repeat every time. A bug that cannot be repeated cannot be shown to be fixed.
```

## mistakes
- Changing several lines at once. When it works, you do not know which change fixed it, and one of them may be a new bug. Change one thing, then run.
- Keeping a change that did not help. It stays in the program as a second unknown. Put it back before the next try.
- Running before you have said what you expect. Any answer then looks possible. Work it out by hand first.
- Hunting with the full data. A list of thousands hides which item went wrong. Cut the input down until a few items still show the bug.
- Stopping when the answer looks right. The cause may still be there, covered by the change. Explain the bug in a sentence, and try a second input.

## recap
- A bug is a gap between expected and real, so write the expected value down first.
- Repeat: one command that shows the bug every time, on the smallest input that still shows it.
- Halve: use the size of the gap, and a look at the middle, to rule out half of the program at a time.
- Change one thing, predict the result, run the same command, and undo what did not help.
- A fix counts when you can explain the cause and a second input agrees.

## next
Next: a project that scans a log file, built from the last four lessons, with this method ready for the moment a number looks wrong.
