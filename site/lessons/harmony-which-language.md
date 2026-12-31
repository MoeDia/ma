---
id: harmony-which-language
title: Harmony, which language for which job
part: projects
order: 70
minutes: 24
needs: [harmony-services]
---
## idea
You can now write the same program in five languages, and you have measured what each does with it. That leaves the question a real job starts with: which one? The usual answers are tastes. This lesson makes it a reckoning, from numbers you took yourself on this PC.

No language won every column of your measurements. C started fastest and its rounds were the cheapest, but it let you leak and gave wrong answers without a word. Python caught mistakes with a traceback that names the line, and paid a hundred times more per round. Bash needed one line where C needed seven, and took six seconds for a loop. A choice is a trade, and a trade needs to know what the job spends.

```term trade-off
a choice where gaining one thing costs another. Naming both sides, what you get and what you give up, is what separates a reason from a taste.
```

Ask five questions of the job, in this order.

- **Does the place decide?** A page in Firefox runs JavaScript and nothing else. Neovim's settings are Lua. Data that several programs share is asked for in SQL. Where the host has chosen, there is no choice left.
- **Is the work already written?** If the job is "run these programs and pass their output on", the work is done in those programs. The language around them only starts them, and Bash is made for that.
- **Where will the time go?** A program that starts often pays start-up cost each time. A program that loops millions of times in its own code pays cost per step. A program that waits for the disk, the network or a person pays neither, and any language is fast enough.
- **What does a mistake cost?** In a script you run once and watch, little. In a service that runs for a month, or code that handles memory, a lot.
- **How long will it live?** Ten lines for today are not worth a build step. A tool used every day for years is.

```term hot path
the small part of a program where most of its time is spent, usually the inside of a loop. Only this part needs a fast language.
```

The last term holds the way out of most hard choices. A program does not have to be in one language. The C ABI and the pipe exist so that the hot path can be C or Rust and the rest can be something easier.

## example
One job, three ways. How many of the numbers from 1 to a million end in 7? `seq` writes the numbers, one to a line:

```bash
cd ~/code/harmony
seq 1000000 > nums.txt
time grep -c '7$' nums.txt
```

```output
100000

real    0m0.009s
user    0m0.009s
sys     0m0.000s
```

The same in Python, as `sevens.py`:

```python
count = 0
with open("nums.txt") as f:
    for line in f:
        if line.endswith("7\n"):
            count += 1
print(count)
```

And with a loop in Bash, as `sevens.sh`. `read -r line` reads one line of place 0 into a variable, and `[[ $line == *7 ]]` tests it against a pattern:

```bash
count=0
while read -r line; do
    if [[ $line == *7 ]]; then
        count=$((count + 1))
    fi
done < nums.txt
echo "$count"
```

```bash
time python3 sevens.py
time bash sevens.sh
```

The answers and the `real` lines, on the PC this was written on:

```output
100000
real    0m0.053s
100000
real    0m1.568s
```

Now the case that surprises: the fastest and the slowest of the three are both Bash. The first was one line of Bash that started `grep`, a C program, and the million rounds ran inside it. The third made Bash itself do the million rounds. Python sits between: its loop is Python, and `endswith` inside the loop is C.

So "Bash is slow" and "Bash is fast" are both wrong. The work was done in three different places, and the place decided the time. The first line was also the shortest to write. When the work is already written, the question of the fast language has been answered by someone else.

## deeper
Here is everything you measured in this series, in one table. The numbers are from the PC this was written on; yours differ, and the order should not.

```picture
                     C        Rust     Lua      Python   Bash
 lines to print hi   7        3        1        1        1
 build step          gcc      rustc    none     none     none
 100 starts          0.015 s  0.020 s  0.035 s  0.61 s   0.089 s
 3 million rounds    0.002 s  0.002 s  0.011 s  0.15 s   6.1 s
 a million numbers   9.1 MB   9.4 MB   18 MB    48 MB    -
 who frees           you      compiler collector counts  -
 a wrong type shows  at build at build at run   at run   seldom
 memory mistakes     silent   refused  none     none     none
```

Read it by columns and each language's place on the map follows.

**C** is cheapest in every measured row and worst in the last one. It suits small programs that sit close to the kernel and must start in no time: the tools of the shell, and on this PC the program that drives the lights. **Rust** buys back the last row at the price of the argument with the compiler; `rg`, `fd`, `eza` and `bat` are Rust. **Lua** starts fast and is small, which is why another program can carry it inside. **Python** is the dearest to start and to loop, and the quickest to write and to read a failure in: the right trade when a person's time is the cost. **Bash** has no numbers and no data structures worth the name, and nothing starts programs and joins them with less text.

```picture
 the job is mostly ...                     reach for
 starting programs, moving files           Bash
 text and data, a few thousand items       Python
 settings and small logic inside a host    Lua (or the host's own)
 questions about shared, lasting data      SQL
 something a browser shows                 HTML, CSS, JavaScript
 a long loop over much data, a service     Rust, or C
 one slow function in an easy program      C or Rust behind the ABI
```

This PC made the same choices. Of the small tools in `~/.local/bin`, most are shell scripts, because each mostly starts other programs. Two are Python: one draws pictures, and one sends JSON to a running program through a socket. Both need data and a library, which is where a shell script ends. The lights service is C: it runs from start-up to shutdown and talks to devices.

Where the simple story ends: the table measures small programs, and a large one adds costs it does not show. What you know well beats what is best on paper, because a program you can read is one you can repair. And measure before you move anything: the last three lessons each held a number that a guess would have got wrong.

## exercise
Work in `~/code/harmony`. Steps 1 and 2 ask for a guess before the run.

1. Predict where Lua lands among the three times of the example. Write `sevens.lua`: `for line in io.lines("nums.txt") do` loops over the lines, and `line:sub(-1)` is a line's last character. Time it.
2. See what this PC chose. `file -b` names a file's kind without its name. Predict which kind is most common, then run `file -b ~/.local/bin/* | cut -d, -f1 | sort | uniq -c`.
3. For each job, choose a language and write one line: what you gain and what you give up. Put the five lines in `choice.txt`.
   a. Rename 200 photos by the date in their names.
   b. A button on a page that shows a hidden paragraph.
   c. A program that reads a 2 GB log and counts lines per hour, every night.
   d. A report of which books were lent most often last year, from the lending tables.
   e. A Python tool that is fast enough except for one function, which is called ten million times.
4. Change one thing in job c and decide again: the log is 2 MB, and the program runs once.

```hint
For step 3, ask the five questions in order. Does the place
decide? Is the work already written? For job c, which measured
row matters when a loop runs tens of millions of times? For job
e, remember that a program need not be in one language.
```

```answer
1. sevens.lua:

   local count = 0
   for line in io.lines("nums.txt") do
       if line:sub(-1) == "7" then
           count = count + 1
       end
   end
   print(count)

   time lua sevens.lua
   100000
   real    0m0.077s

   Near Python, though Lua's plain loop was much faster than
   Python's in the earlier lesson. Here each round makes a new
   string for the line, and that work is the same in both.

2.  6 Bourne-Again shell script
   18 POSIX shell script
    2 Python script

   Your list may hold more kinds if you added programs of your
   own. Twenty-four shell scripts: tools that start other
   programs. "POSIX shell script" is one that begins with
   #!/bin/sh, "Bourne-Again" one that names bash.

3. One good set of answers; yours may differ if the reason holds.

   a. Python. Gain: dates and names are easy to take apart and to
      test on a copy first. Give up: nothing that matters, 200
      files take no time in any language.
   b. JavaScript. The place decides: it is the only language a
      page runs. Nothing to weigh.
   c. Rust. Gain: tens of millions of rounds at a few
      instructions each, and no memory mistakes in a program
      nobody watches. Give up: more time to write, and a build.
   d. SQL. The data is in the database and the question is a
      GROUP BY. Gain: the server does the work beside the data.
      Give up: nothing; fetching the rows to count them in a
      loop would be slower and longer.
   e. Keep the Python, and write the one function in C or Rust as
      a shared library, called through ctypes. Gain: the hot
      path at machine speed. Give up: a build step, and types
      that must match by hand on both sides.

4. Python, or one line of awk or grep. At 2 MB every language
   finishes at once, so run time has left the reckoning, and
   what remains is your time to write it. The same job got a
   different answer because the amount changed, not the task.
```

## quiz
```quiz
q: A Bash one-liner that calls `grep -c` on a million lines finishes in a hundredth of a second. A Bash `while read` loop that tests each of the same lines takes over a second. Both are Bash. What explains the difference?
a: Where the work is done. In the first, Bash only starts `grep`, and the million rounds run inside a C program. In the second, Bash itself acts out every round, handling its variables as text. A language is slow only for the work done in it.
```

```quiz
q: A Python tool is fast enough except for one function that is called ten million times. Name a way to make it fast without rewriting the tool, and say what the way costs.
a: Write that one function in C or Rust, build it as a shared library, and call it from Python through the C ABI with `ctypes`. Only the hot path changes language. The cost is a build step and a border where argument and return types must be matched by hand, with nothing checking them.
```

```quiz
q: Someone says a small script that runs once a day and takes two seconds should be rewritten in C "because C is faster". What is wrong with the reasoning?
a: It names a gain without the price or the need. Two seconds once a day costs nothing worth saving, while the C version costs more lines, a build step, and the risk of memory mistakes that the script's language cannot make. Speed is a reason only where the time is actually felt.
```

```quiz
q: Why is the choice of language for a button on a web page, or for a setting in Neovim, not really a choice?
a: The host program decides. Firefox runs only JavaScript in a page, and Neovim reads its settings as Lua. The code is text for that program, one layer above it on the stack, so it has to be in the language the program reads.
```

```quiz
q: Python takes about forty times longer to start than a C program and about a hundred times longer per round of a loop. Give a kind of job where neither cost matters.
a: A job that starts once and spends its time waiting: for the disk, the network, a database or a person. A script that asks a server for data and writes a file is limited by the answers arriving, not by its own steps, so the easier language is the better trade.
```

```quiz
q: For a program that will run unattended as a service for months, which of the measured differences between C and Rust matters most, and why?
a: The one about memory mistakes. Speed, start-up and size are nearly equal. But a leak or a use of freed memory in C is silent and, in a process that never ends, grows or corrupts over time. Rust refuses most such code at build time, at the price of satisfying the compiler first.
```

## mistakes
- Choosing by speed without asking whether the time is felt. Most scripts wait on the disk or on other programs. Time the thing first, and find where the time goes.
- Writing a long program with data in Bash. Its variables are text, and it carries on after errors unless told otherwise. Once a script needs lists of records, move it to Python.
- Looping in Bash over lines that `grep`, `sort` or `awk` could handle. The loop is thousands of times slower than the tool. Let the tool do the rounds.
- Rewriting the whole program when one function is slow. Measure, find the hot path, and move only that, behind the C ABI or into a separate program at the end of a pipe.
- Starting an interpreter inside a loop. A thousand starts of `python3` are six seconds of start-up. Start it once and loop inside.

## recap
- A choice of language is a trade: name what you gain and what you give up, from numbers and not from taste.
- First ask whether the place decides and whether the work is already written; often it is, and the rest is glue.
- Time goes to start-up, to steps in your own loops, or to waiting; only the second needs a fast language.
- C and Rust are cheapest to run, Python is cheapest to write and to find faults in, Bash is cheapest for joining programs, and SQL and the web's languages belong to their hosts.
- A program can be several languages: the hot path fast, the rest easy, joined by a pipe or the C ABI.

## next
This ends the Harmony series and the programming part. Next comes a different kind of skill, learnt by the hands: touch typing, which begins with how to sit and where the fingers rest.
