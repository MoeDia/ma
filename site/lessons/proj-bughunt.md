---
id: proj-bughunt
title: Project: the trip that is too slow
part: programming
order: 40
minutes: 30
needs: [git-commit]
---
## idea
There is no new git command in this lesson. You use the three you have, `git init`, `git add` and `git commit`, on the thing they are made for: a program that gives a wrong answer, and the repair of it.

The program works out the average speed of a trip: the kilometres of every leg added up, divided by the hours added up. It prints a speed that is far too low. No error message appears. Wrong answers of this kind are the hard ones, because the machine cannot know what you meant.

```term bug
a mistake in a program that makes it do something other than what was meant. Finding and removing it is called debugging.
```

The program is in Python, the language this course teaches from the lesson after the editor. You do not need to know Python today. The six lines are explained below, and the method is the same in every language.

The method has four steps, and each one has a reason.

Say what you expect, as a number, before you run anything. Work it out by hand from the same data. Without that number, a wrong answer looks as good as a right one.

Run, and compare. If the two differ, there is a bug in the program or a slip in your sum, and now you know that one of them must be found.

Look inside. A program's answer is the end of a chain of small steps. Make the program print what it holds at a point in the middle, and compare that with what you expect there. If the middle is right, the mistake comes after it. If the middle is wrong, it comes before. One print rules out half the program.

Change one thing, and run again. One change, so that you know what made the difference.

Git keeps the story. The broken program goes into the first commit exactly as it is. That gives you a state you can name and return to. The repair then goes into a second commit that holds one idea, the fix, and nothing else.

## example
First, how to read a small Python program, and how a print shows its inside. Make a folder with `mkdir -p ~/code/python && cd ~/code/python`, and save this as `adds.py`. The third and fourth lines start with four spaces:

```python
total = 0
for n in [4, 6]:
    total = total + n
    print(n, total)
```

Line 1 makes a name, `total`, stand for the number 0. Line 2 says: do the lines under me that are moved to the right once for each number in the list, with `n` standing for that number. Line 3 works out its right side first, the old total plus `n`, and then makes `total` stand for the result. Line 4 prints both names. Guess the two lines of output, then run it:

```bash
python3 adds.py
```

```output
4 4
6 10
```

Each row is one turn: first `n`, then `total` after the adding. The total grows from row to row. That is what a sum looks like from the inside.

Now the case that surprises. Remove the four spaces before `print`, so that the line starts at the left edge. Guess the output, and run it again:

```output
6 10
```

One line, not two. The spaces decide what belongs to the turns. A line at the left edge is not part of them: it runs once, after the last turn, and shows only how things ended. A print that should show every turn must stand inside, moved right like the line above it.

## deeper
The trip has three legs: 120 km in 1.5 hours, 80 km in 1 hour, and 100 km in 2 hours. When your print is in place, the program's turns can be laid out as a table, next to what a correct sum would hold:

```picture
 turn     k     total in the program     total of a real sum
 ----    ---    --------------------     -------------------
   1     120            120                      120
   2      80             80                      200
   3     100            100                      300

 answer:              100 / 4.5 = 22.2         300 / 4.5 = 66.7
```

The first row agrees and the second does not. So the mistake is in what happens during a turn. That is a single line, and you have not had to read the rest.

Three things in this project come from earlier lessons, seen from a new side.

The exit code. Run `python3 trip.py; echo $?` on the broken program and the code is 0. From the lesson on reading errors, 0 means the program ended well, and it did: it ran every line it was given. An exit code reports whether a program finished, not whether its answer is right. Only your expected number can say that.

The index. While you hunt, the working tree holds the debugging print. It is not part of the fix. Take it out before `git add`, and the second commit holds one idea. A commit that mixes the fix with leftovers of the hunt has a message that is only half true.

The chain of commits. Afterwards the history has two commits, and the newer one names the older as its parent. Anyone can read from it what was wrong and what the repair was. Had you repaired the file before the first commit, the history would show a program that was never broken, and the bug would be recorded nowhere.

## exercise
This is the program, with the bug in it. Step 2 tells you where to save it:

```python
km = [120, 80, 100]
hours = [1.5, 1, 2]
total = 0
for k in km:
    total = k
print(round(total / sum(hours), 1), "km/h")
```

The first two lines hold the three legs. The last line divides `total` by the sum of the hours, rounds to one digit after the point, and prints.

1. Before anything else, work out by hand what the program should print: all the kilometres, divided by all the hours. Write the number down.
2. Run `mkdir -p ~/code/python/trip && cd ~/code/python/trip`, then `nvim trip.py`, and type the six lines. Neovim moves the line after the colon to the right by itself, and keeps the next line there too: press Backspace once before you type the last line, so that it starts at the left edge. Run `python3 trip.py` and compare with your number.
3. Make the folder a repository and commit the program as it is, with the message `add trip`.
4. Hunt. Add one line inside the loop, under `total = k`: `print(k, total)`. Predict the three rows a correct sum would give, then run and read.
5. Fix the one wrong line. Take the print out. Run it. Look at `git status --short`, then commit with the message `fix total` and list the history with `git log --oneline`.
6. Predict by hand, then change one thing: with the third leg at 90 km, what does the program print? Try it. Then put 100 back, and let `git status --short` tell you that the file is as committed.

```hint
Step 1: 120 + 80 + 100, and 1.5 + 1 + 2. Step 4: the new line needs
the same four spaces as the line above it. Step 5: compare with
line 3 of adds.py. What must the right side hold so that total
grows?
```

```answer
1. 300 km in 4.5 hours: 300 / 4.5 = 66.7 km/h.

2. python3 trip.py prints 22.2 km/h. Far too slow, and no error.

3. git init
   git add trip.py
   git commit -m "add trip"

4. A correct sum would print 120 120, then 80 200, then 100 300.
   The program prints:

   120 120
   80 80
   100 100
   22.2 km/h

   total always equals k. Each turn throws the old total away and
   keeps only the leg of that turn, so what is left at the end is
   the last leg: 100 / 4.5 = 22.2.

5. The line total = k becomes:

       total = total + k

   Without the print, python3 trip.py prints 66.7 km/h.

   git status --short        M trip.py  (changed, not yet added)
   git add trip.py
   git commit -m "fix total"
   git log --oneline

   2488caf (HEAD -> main) fix total
   9cad7ea add trip

   Your two codes differ. The newest commit is on top.

6. 290 / 4.5 = 64.4 km/h, and the program agrees. With 100 back in
   the file, git status --short prints nothing: the working tree
   equals the last commit again, character for character.
```

## quiz
```quiz
q: A program prints a wrong number, shows no error, and ends with exit code 0. Why is the exit code 0 when the answer is wrong?
a: The exit code says whether the program ran to its end without failing, and it did. The machine does not know what answer was meant. Only a value you worked out beforehand can show that the output is wrong.
```

```quiz
q: A long program gives a wrong final answer. You add one print in the middle, and the value it shows there is what you expected. What have you learned, and where do you look next?
a: Everything before that point did its work, so the mistake is after it. Put the next print in the middle of the second half. Each print rules out about half of what is left.
```

```quiz
q: In a Python loop that should add up the numbers 120, 80 and 100, the line inside reads `total = k`, where `k` is the number of the turn. What does `total` hold after the loop, and what should the line be?
a: 100, the last number: each turn replaces the total with that turn's number. The line should be `total = total + k`, so that the right side starts from the old total.
```

```quiz
q: Why commit a program to git while it still has a known bug, before repairing it?
a: The broken state gets a name you can return to, and the repair becomes a separate commit that holds only the fix. If you repair first, the history shows a program that was never wrong, and what the bug was is recorded nowhere.
```

```quiz
q: While looking for a bug you added three print lines to a file. You found the wrong line and fixed it. What should happen before `git add`, and why?
a: Take the prints out, and check that the program still gives the right answer. `git add` copies the file as it is, so prints left in would become part of the commit, and the commit would no longer hold one idea.
```

## mistakes
- Running the program before working out what it should print. A wrong 22.2 then looks like an answer. Write the expected number first, so that a difference is something you can see.
- Reading all the code again and again in search of the bug. That is guessing. Print what the program holds at one point and compare: the print says which half to look in.
- Changing several things at once. If the answer becomes right, you do not know which change did it, and one of the others may be a new bug. One change, one run.
- Fixing the file before the first commit. The history then holds only the good program. Commit the program as it is, then fix.
- Leaving the debugging print in. The real output drowns in notes, and the commit says "fix total" while it does two things. Take it out before `git add`.

## recap
- Say what you expect, as a number, before you run; a wrong answer with no error can be seen in no other way.
- A print in the middle of a program splits the search in two: right there means the mistake comes after, wrong there means before.
- Exit code 0 means the program finished, not that its answer is right.
- Commit the broken state first and the fix second, so that the history tells what was wrong and what repaired it.

## next
Next: `git log` and `git diff`, to read exactly which lines changed between the broken program and the fixed one.
