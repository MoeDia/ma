---
id: debugging-tools
title: The debugger is a door into the program
part: programming
order: 460
minutes: 28
needs: [debugging-bisect]
---
## idea
A debug print answers one question, and you must think of the question before the run. Each new question costs an edit and another run. Halving tells you where to look, and when you get there you often want to ask five things in a row: what is in this list, how long is it, what did the caller pass, what would this expression give?

A debugger turns the order round. First you stop the program at a place, alive, with every value still in it. Then you ask.

```term debugger
a program that runs another program, stops it where you say, shows its values, and runs it on one line at a time.
```

```term breakpoint
a place where the debugger stops the program. In Python, the line `breakpoint()` makes one.
```

```term pdb
Python's own debugger, which comes with Python. Its prompt is `(Pdb)`.
```

At a stop, pdb shows the file, the line number and the function, and under them, after `->`, the line where the program stands. That line has not finished: the lines above it have run, and the lines below have not. Then pdb waits for a command:

```keys
p total   print a value; any expression works, such as `p m, total`
n         next: run this line and stop at the following one
s         step: like `n`, but go into a function that the line calls
c         continue: run on to the next breakpoint, or to the end
l         list the lines around the place where you are
u         up: look at the call that is waiting for this one
d         down: go back from there
b 7       put a breakpoint at line 7, without changing the file
q         quit; after a `breakpoint()`, pdb first asks whether to end the program, and you answer `y`
```

There are two ways in. A `breakpoint()` written into the file stops the program at that line. Or `python3 -m pdb file.py` starts the whole program inside pdb, stopped before its first line. Started that way, a program that fails does not end. Pdb stops it at the failing line, with everything as it was.

## example
In `~/code/python`, the minutes you read on three days are added up. You expect 80, and the program prints 15. Write `week.py` with a breakpoint at the end of the loop:

```python
minutes = [25, 40, 15]
for m in minutes:
    total = 0
    total = total + m
    breakpoint()
print(total)
```

Run `python3 week.py`. At each `(Pdb)` prompt, type what stands after it here:

```output
> /home/you/code/python/week.py(5)<module>()
-> breakpoint()
(Pdb) p m, total
(25, 25)
(Pdb) c
> /home/you/code/python/week.py(5)<module>()
-> breakpoint()
(Pdb) p m, total
(40, 40)
(Pdb) q
Quitting pdb will kill the process. Quit anyway? [y/n] y
```

The program stopped at line 5 on the first turn. `p m, total` printed both values as a pair: 25 and 25. `c` ran on, round the loop, to the same breakpoint on the second turn: 40 and 40. A running total would be 65 by now. `total` never grows, because line 3 sets it back to 0 on every turn. That line belongs above the loop.

Now a program that fails, and the second way in. Write `crash.py`:

```python
def average(numbers):
    return sum(numbers) / len(numbers)


def report(days):
    for name, minutes in days.items():
        print(name, average(minutes))


report({"Mon": [25, 40], "Tue": [], "Wed": [15]})
```

Run it with `python3 -m pdb crash.py`. Pdb stops before line 1. Type `c`. The program prints `Mon 32.5`, then a long traceback that ends in `ZeroDivisionError: division by zero`, and then:

```output
Uncaught exception. Entering post mortem debugging
Running 'cont' or 'step' will restart the program
> /home/you/code/python/crash.py(2)average()
-> return sum(numbers) / len(numbers)
(Pdb) p numbers
[]
(Pdb) u
> /home/you/code/python/crash.py(7)report()
-> print(name, average(minutes))
(Pdb) p name, minutes
('Tue', [])
(Pdb) q
```

The traceback had said where: line 2, inside `average`. It could not say with which values. The stopped program can: `numbers` is an empty list, so `len` is 0. And `u` moved up to the call that was waiting, in `report`, where `name` says which day it was. Nothing was edited, and nothing was run twice.

## deeper
The lesson on tracebacks drew the calls that were waiting as a pile. A traceback is a list of that pile, printed as the program dies. Pdb shows the same pile while it still exists, and `u` and `d` walk it:

```picture
 the calls when crash.py stopped          in pdb

 +--------------------------------+
 | average    numbers = []        |      you start here
 +--------------------------------+
 | report     name = 'Tue'        |      u  goes up to here
 |            minutes = []        |      d  comes back down
 +--------------------------------+
 | <module>   line 10             |      u  once more
 +--------------------------------+
```

Each call has its own table of local names, as the lesson on scope said, and `p` reads the table of the call you are looking at. That is why `p name` fails with a `NameError` inside `average` and works one call up. `u` and `d` only move your view. The program stays where it stopped.

`n` and `s` differ only on a line that calls a function. `n` runs the whole call and stops at the next line of the function you are in. `s` goes into the call and stops at its first line, after a line that says `--Call--`. When you have seen enough in there, `r` runs on until the function returns.

A name can collide with a command. If your program has a variable `n` or `c`, typing it runs the command. `p n` prints the variable. A line that starts with `!` is run as Python inside the stopped program, so `!total = 0` changes a value. That makes an experiment possible with no edit at all: stop, change one value, type `c`, and see whether the rest of the run comes out right.

`breakpoint()` is an ordinary function. It hands the keyboard to pdb, and `c` hands it back. Run a program with `PYTHONBREAKPOINT=0` in front, as in `PYTHONBREAKPOINT=0 python3 week.py`, and every `breakpoint()` does nothing for that one run.

Each tool has its strength. A debug print in a loop gives the history, row after row, on one screen. The debugger gives one moment in full, with every value open to questions. Halving says which moment is worth stopping at. C programs have a debugger of the same shape, `gdb`, which the C lessons use.

## exercise
Work in `~/code/python`.

1. Predict first: you run `python3 -c 'x = 5; breakpoint(); print(x)'` and type `p x * 2`, then `c`. What appears after each?
2. Type the first example into `week.py` and walk it with `p m, total` and `c`, as above. Quit. Repair the program: move `total = 0` above the loop and take `breakpoint()` out. Run it.
3. Predict, then try: put `breakpoint()` back at the end of the loop of the repaired `week.py`, and type `p total`, then `c`, at every stop. How many stops are there, and what is `total` at each?
4. Write `crash.py` from the example and start it with `python3 -m pdb crash.py`. Do not let it crash this time: type `b 7`, then `c`. Where does it stop? Type `s`, then `n`, then `p numbers`. Predict each answer before you press Enter.
5. Type `c` again. The program stops at line 7 for the next day. Predict `p name, minutes`. Then change one thing without touching the file: type `!minutes = [30]`, and `c` twice. What does the program print for Tuesday and Wednesday? Leave with `q`.

```hint
p works on any expression, not only on a name. A breakpoint inside
a loop stops once on every turn. In step 4, b 7 stops before line 7
has run, so nothing has been printed yet; s goes into the call of
average, and n runs its def line.
```

```answer
1. After p x * 2: 10. After c: the program's own 5.

2. week.py, repaired:

   minutes = [25, 40, 15]
   total = 0
   for m in minutes:
       total = total + m
   print(total)

   80

3. Three stops, one for each turn, with total 25, then 65, then
   80. After the third c the program prints 80 and ends.

4. b 7 answers: Breakpoint 1 at /home/you/code/python/crash.py:7
   c stops at line 7, in report, on the first turn. Nothing has
   been printed. s shows --Call-- and line 1, the def of average.
   n moves to line 2, the return line. p numbers shows [25, 40],
   Monday's minutes, handed in as the argument.

5. c prints Mon 32.5 and stops at line 7 again.
   p name, minutes shows ('Tue', []).
   After !minutes = [30] and c, the program prints Tue 30.0 and
   stops for Wednesday. After the second c it prints Wed 15.0, and
   pdb says the program finished and will be restarted. No crash:
   the empty list was the only cause. The file is unchanged, so
   the real repair is still to do.
```

## quiz
```quiz
q: A Python program stops with a traceback that names a line inside a function. What can you learn by running it with `python3 -m pdb` that the traceback does not show?
a: The values. Pdb stops the program at the failing line with everything as it was, so `p` shows what each name held at that moment, and `u` moves to the calling function to show what it was working on. The traceback shows only where the calls were.
```

```quiz
q: In Python's debugger pdb, what is the difference between the commands `n` and `s` on a line that calls a function?
a: `n` runs the whole call and stops at the next line of the function you are in. `s` goes into the called function and stops at its first line, so you can follow what happens inside.
```

```quiz
q: A Python file has `breakpoint()` as the last line inside a `for` loop over a list of three items. You type `c` at every stop. How many times does the program stop, and why?
a: Three times. The breakpoint is an ordinary line of the loop's block, so it is reached once on every turn. `c` runs on only as far as the next time a breakpoint is reached.
```

```quiz
q: In pdb, stopped inside a function, `p name` answers with a NameError, and after the command `u` the same `p name` prints a value. Why?
a: Each call has its own table of local names, and `p` reads the table of the call you are looking at. `name` is a local of the calling function. `u` moves the view up to that call, where the name exists.
```

```quiz
q: When is a debug print in a loop the better tool, and when is a debugger?
a: A print in a loop shows the history: one row for each turn, all on one screen, so you can see where a value first goes wrong. A debugger shows one moment in full: you stop there and ask about any value without knowing the questions in advance.
```

```quiz
q: A Python program has a variable called `n`. Stopped in pdb, you type `n` to see it and the program moves on a line. What happened, and how do you see the variable?
a: `n` is pdb's command for running the next line, and commands win over names. `p n` prints the variable.
```

## mistakes
- Leaving `breakpoint()` in the file. The program then stops on every run, for everyone who runs it. Take it out when the bug is found.
- Asking `p` for a name whose line has not run yet. Pdb answers `*** NameError`. The line after `->` has not run: type `n` first.
- Typing `n` again and again through a long loop. Put the breakpoint where it matters and use `c` to jump from stop to stop.
- Stopping somewhere and then wondering what to ask. A debugger does not replace the method. Know the expected value first, then stop where right turns into wrong.
- Taking a value changed with `!` for a repair. It lasts for that one run. Write the change into the file.

## recap
- A debugger stops a running program with all its values, and you ask after it has stopped.
- `breakpoint()` in the file stops there; `python3 -m pdb file.py` runs the whole program inside pdb and stops at a crash.
- `p` prints, `n` runs a line, `s` goes into a call, `c` runs on, `u` and `d` move between the waiting calls, `q` quits.
- The stopped program is the pile of calls of a traceback, still alive: each call has its own names.
- A print shows history, a debugger shows one moment, and halving says which moment.

## next
Next: all the debugging tools on new bugs, with a way to choose between them.
