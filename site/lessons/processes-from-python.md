---
id: processes-from-python
title: Running other programs from Python
part: programming
order: 542
minutes: 26
needs: [reading-docs]
---
## idea
This PC holds hundreds of finished programs: `wc` counts, `sort` sorts, `git` knows a project's history, `xbps-query` knows every package. A Python program that needs one of those jobs should not write it again. The problem is how a Python program gets another program to do the work and hands the result back.

You know how bash does it. For each command it asks the kernel for a child process, gives it the words of the line, waits until it ends, and reads its exit code. Your Python program can be the parent in the same way.

```term subprocess.run
a function from the module `subprocess`. It starts a program as a child process, waits until the child ends, and gives back a value that describes how it went.
```

```term CompletedProcess
the value `subprocess.run` gives back. `.returncode` is the child's exit code. `.stdout` and `.stderr` hold what the child wrote, if you asked for it to be collected.
```

The words go in as a list: `subprocess.run(["wc", "-l", "cities.txt"])`. The first item is the program, searched for along `PATH`, and each further item is one word for it. No shell stands in between. That is the point of the list: nothing is cut at spaces, and no star, `~` or `$` is replaced. Each item arrives as you wrote it.

A child writes to two places. Its answers go to standard output, stdout, and its complaints to standard error, stderr, the channel you met when reading error messages. A child gets both from its parent, so by default its lines appear in your terminal as if Python had printed them. With `capture_output=True` Python collects them instead, and `text=True` turns the bytes into strings.

Four more parameters cover most needs:

- `check=True` raises `CalledProcessError` when the exit code is not 0, so a failed child cannot go unnoticed.
- `input="..."` gives the child a text to read, in place of the keyboard.
- `timeout=5` ends a child that takes longer than five seconds and raises `TimeoutExpired`.
- `cwd="/some/folder"` starts the child with that working folder.

## example
Make a new folder with one small file in it, and save this there as `run.py`:

```bash
mkdir -p ~/code/run && cd ~/code/run
printf 'Kyoto\nOsaka\nKobe\n' > cities.txt
```

```python
import subprocess

done = subprocess.run(["wc", "-l", "cities.txt"])
print("code:", done.returncode)

done = subprocess.run(["wc", "-l", "nothing.txt"])
print("code:", done.returncode)
```

```bash
python3 run.py
```

```output
3 cities.txt
code: 0
wc: nothing.txt: No such file or directory
code: 1
```

Python printed only the two `code:` lines. The other two were written by `wc` itself, straight to the terminal it got from its parent. Python waited each time and received one thing, the exit code. A child that failed did not stop your program: 1 is only a number until you look at it.

Now collect the output. Save this as `capture.py` and predict the three lines before you run it:

```python
import subprocess

done = subprocess.run(
    ["wc", "-l", "cities.txt", "nothing.txt"],
    capture_output=True,
    text=True,
)
print("code:  ", done.returncode)
print("stdout:", repr(done.stdout))
print("stderr:", repr(done.stderr))
```

```output
code:   1
stdout: ' 3 cities.txt\n 3 total\n'
stderr: 'wc: nothing.txt: No such file or directory\n'
```

Nothing reached the screen by itself this time. The answer and the complaint came back as two separate strings, newlines included, and the program decides what to do with each.

Now the case that surprises. Save this as `star.py`:

```python
import subprocess
from pathlib import Path

Path("summer plan.txt").write_text("Nara\n")
subprocess.run(["wc", "-l", "summer plan.txt"])
subprocess.run(["wc", "-l", "*.txt"])

names = sorted(str(p) for p in Path(".").glob("*.txt"))
subprocess.run(["wc", "-l"] + names)
```

```output
1 summer plan.txt
wc: '*.txt': No such file or directory
 3 cities.txt
 1 summer plan.txt
 4 total
```

The name with a space needed no quotes: one item of the list is one word. The star was not replaced, and the error shows it arriving as five plain characters. At the prompt it is bash that writes the names in place of a glob, before the program starts. Here there is no bash, so the program does it: `Path(".").glob("*.txt")` asks the folder, and the names are added to the list.

## deeper
What `capture.py` set up, drawn as the parent sees it:

```picture
 python3 capture.py                         wc -l cities.txt nothing.txt

 subprocess.run(...)   --- new process --->   reads from: same as Python
   collects stdout     <====== pipe =======   stdout: answers
   collects stderr     <====== pipe =======   stderr: complaints
   waits               <--- exit code 1 ---   ends
        |
        v
 CompletedProcess(returncode=1, stdout='...', stderr='...')
```

A pipe is a channel the kernel keeps between two processes. Without `capture_output` there are no pipes: the child's two outputs are the parent's own, which is why its lines show in your terminal. With it, Python reads both pipes until the child closes them, and keeps everything in memory. A child that prints a gigabyte gives you a gigabyte string.

The child also gets what every child gets: a copy of the environment, here of `os.environ`, and a working folder. That is the rule from the lesson on the environment, with Python as the parent.

A string can be run too, with `shell=True`. Python then starts `/bin/sh` and hands it the string, and that shell cuts and expands it as a prompt would. It is convenient, and it is where the danger lies. Suppose the file's name comes from outside the program:

```python
import subprocess

name = "cities.txt; echo this ran too"
subprocess.run("wc -l " + name, shell=True)
subprocess.run(["wc", "-l", name])
```

```output
3 cities.txt
this ran too
wc: 'cities.txt; echo this ran too': No such file or directory
```

To a shell, `;` ends one command and starts the next, so the first call ran two commands, and the second was chosen by whoever supplied the name. With the list, the same text stayed one word, and `wc` looked for a file of that odd name. Data put into a shell string can become commands. Data in a list stays data.

Three limits of the simple story. A program that is not found never becomes a child, so there is no exit code: Python raises `FileNotFoundError`. A child ended by a signal has a negative return code, the signal's number: `-15` for TERM. And when your program's output goes into a file, Python saves its own prints in a buffer while the child writes at once, so the child's lines can come first; `print(..., flush=True)` empties the buffer before the child starts.

## exercise
Work in `~/code/run`, with `cities.txt` from the example.

1. Predict first: `grep -c LETTER FILE` prints how many lines hold the letter. For the letters `K` and `Z`, what are `.stdout` and `.returncode` of `subprocess.run(["grep", "-c", letter, "cities.txt"], capture_output=True, text=True)`? Write `count.py` with a loop over the two letters that prints both for each.
2. Add `check=True` to the call and run it again. Predict where the program stops, and say whether `check=True` is right for `grep`.
3. Let a child sort for you. Write `backwards.py`: run `sort -r` with `input="Kyoto\nOsaka\nKobe\n"`, collect the output, and print it as a list of lines.
4. Write `patient.py`: run `sleep 5` with `timeout=1` inside a `try`, catch `subprocess.TimeoutExpired`, and print how long the program waited. `time.perf_counter()` gives the seconds on a running clock; take it before and after. Predict the number.
5. Change one thing: in a new file, run `["ls", "~"]`. Predict the result, explain it, and repair the call so that it lists your home.

```hint
grep's exit code says whether it found a line, as its man page
told you: it is not only for errors. .stdout is a string and ends
with a newline; .splitlines() gives the lines. For step 5: who
turns ~ into a path at the prompt, and is that program here?
```

```answer
1. count.py:

   import subprocess

   for letter in ("K", "Z"):
       done = subprocess.run(
           ["grep", "-c", letter, "cities.txt"],
           capture_output=True,
           text=True,
       )
       print(letter, repr(done.stdout), done.returncode)

   K '2\n' 0
   Z '0\n' 1

   For Z, grep printed the answer 0 and gave exit code 1: "no line
   was selected". Nothing went wrong.

2. K '2\n' 0 is printed, then the program stops with a traceback
   that ends

   subprocess.CalledProcessError: Command '['grep', '-c', 'Z',
   'cities.txt']' returned non-zero exit status 1.

   For grep, check=True is wrong when "not found" is an answer you
   expect. It is right for a child whose code is 0 unless it failed,
   such as wc or sort.

3. backwards.py:

   import subprocess

   done = subprocess.run(
       ["sort", "-r"],
       input="Kyoto\nOsaka\nKobe\n",
       capture_output=True,
       text=True,
   )
   print(done.stdout.splitlines())

   ['Osaka', 'Kyoto', 'Kobe']

4. patient.py:

   import subprocess
   import time

   start = time.perf_counter()
   try:
       subprocess.run(["sleep", "5"], timeout=1)
   except subprocess.TimeoutExpired:
       waited = time.perf_counter() - start
       print("gave up after", round(waited, 1), "s")

   gave up after 1.0 s

   After one second Python ended the child with the signal KILL and
   raised the exception. No sleep is left running.

5. ls: cannot access '~': No such file or directory

   At the prompt bash replaces ~ with the path of your home before
   ls starts. No shell is involved here, so ls received the single
   character ~ and looked for a file of that name. The repair:

   from pathlib import Path
   subprocess.run(["ls", Path.home()])
```

## quiz
```quiz
q: A Python program runs `subprocess.run(["ls", "*.txt"])` in a folder full of text files, and `ls` answers that `*.txt` does not exist. Why?
a: At a prompt it is the shell that replaces a glob with the matching names before the program starts. `subprocess.run` with a list starts the program directly, with no shell, so `ls` received the literal word `*.txt`. The program must build the names itself, for example with `Path.glob`.
```

```quiz
q: In Python, `subprocess.run(["wc", "-l", "nothing.txt"])` is called for a file that does not exist. Does the Python program stop with an error? What does it get?
a: It does not stop. The child prints its complaint and ends with exit code 1, and Python receives a `CompletedProcess` whose `.returncode` is 1. Only with `check=True` does a code other than 0 raise an exception.
```

```quiz
q: A file name supplied by a user is `notes.txt; rm -r docs`. Why is `subprocess.run("wc -l " + name, shell=True)` dangerous, and why is `subprocess.run(["wc", "-l", name])` not?
a: With `shell=True` a shell reads the whole string, and to a shell `;` starts a new command, so the user's text is run as a command. In a list, each item is handed to the program as one word; `wc` only looks for a file with that odd name.
```

```quiz
q: Without `capture_output=True`, the output of a program started by `subprocess.run` appears on the screen although Python never printed it. How does it get there?
a: A child process receives its output places from its parent. Python's own output is the terminal, so the child writes straight to the terminal. Python only waits and receives the exit code.
```

```quiz
q: `subprocess.run(["sleep", "60"], timeout=2)` is called in Python. What happens after two seconds, to the child and in the Python program?
a: Python ends the child with a signal and raises `subprocess.TimeoutExpired`. Unless the program catches that exception, it stops with a traceback. The sleep does not go on running.
```

```quiz
q: What is the difference between a `FileNotFoundError` from `subprocess.run(["wcc", "-l", "a.txt"])` and a return code of 1 from `subprocess.run(["wc", "-l", "nothing.txt"])`?
a: In the first, the program `wcc` was not found along PATH, so no child ever ran and Python itself raised the exception. In the second, the child ran, failed at its job and reported that with its exit code.
```

## mistakes
- Passing one string, as in `subprocess.run("wc -l cities.txt")`. Python looks for a program whose whole name is that string and raises `FileNotFoundError`. Give a list, one word an item.
- Reaching for `shell=True` to make the string work. A shell then interprets every character of it, and a name with `;` or a space changes the command. Keep the list, and do the globbing in Python.
- Ignoring the return code. The child failed, the program goes on with an empty result, and the fault shows up far away. Test `.returncode`, or use `check=True`.
- Forgetting `text=True`. `.stdout` is then bytes, shown as `b'3\n'`, and comparing it with a string is always false.
- Writing `~`, `*` or `$HOME` in an item of the list. Nobody replaces them. Use `Path.home()`, `Path.glob` and `os.environ`.

## recap
- `subprocess.run([...])` makes your Python program the parent: it starts a child, waits, and gets its exit code.
- The words are a list and no shell reads them, so nothing is split or expanded, and data cannot turn into commands.
- A child writes where its parent writes, unless `capture_output=True` collects stdout and stderr into the result.
- A failed child is only a return code; `check=True` turns it into an exception, and a missing program is a `FileNotFoundError`.
- `input=` feeds the child, `timeout=` ends one that hangs, `cwd=` and the environment come from the parent.

## next
Next: starting work and not waiting for it, so that a program does two things at once, with threads and with processes.
