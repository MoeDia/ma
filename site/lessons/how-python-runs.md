---
id: how-python-runs
title: What python does with your file
part: programming
order: 92
minutes: 22
needs: [first-print]
---
## idea
In the last exercise a missing pair of quotes stopped a program, and the line after it never ran. To predict what a program does, and to read its errors, you need to know the order in which `python3` works. That order is fixed, and it is short.

```term interpreter
a program that reads the text of another program and carries it out. `python3` is the interpreter for Python, as bash is for shell scripts.
```

`python3` handles your file in two passes.

In the first pass it reads the whole file and checks only the form of every line: is each bracket closed, each quote closed, each line built by the rules of the language? If one line is badly formed, Python reports a SyntaxError and stops. Not one line has run.

```term syntax
the rules for how a line of a language must be formed, as grammar is for a sentence. A line can follow them and still ask for something impossible.
```

In the second pass it runs the file. It starts at the top and takes one statement at a time, finishing each before it looks at the next. It goes on until the file ends or a statement fails. What ran before the failure has happened and stays on the screen.

```term statement
one complete instruction. In the programs so far, each line is one statement.
```

```term expression
a piece of code that Python works out to a value: `"Konnichiwa"`, `2 + 3`. An expression can sit inside a statement, as `2 + 3` does in `print(2 + 3)`.
```

Inside one statement the order is from the inside out. For `print(2 + 3)` Python first works out `2 + 3` to 5. Only then does `print` do its work, with 5.

One fact explains many errors: a name is looked up only at the moment its statement runs. The first pass does not check whether `pritn` exists. It cannot, because names are made while a program runs, as the next lesson shows.

Python can also run with no file at all. Type `python3` alone and it shows `>>>` and waits.

```term REPL
Python run with no file: it reads one statement from you, runs it, shows the value if it has one, and waits for the next. The name is short for read, evaluate, print, loop.
```

A line that starts with `#` is a comment, as in bash: Python skips it, and skips empty lines too.

## example
In `~/code/python`, write `steps.py`. The third line has a typing mistake on purpose. Predict what appears on the screen:

```python
print("one")
print("two")
pritn("three")
print("four")
```

```bash
python3 steps.py
```

```output
one
two
Traceback (most recent call last):
  File "/home/you/code/python/steps.py", line 3, in <module>
    pritn("three")
    ^^^^^
NameError: name 'pritn' is not defined. Did you mean: 'print'?
```

Lines 1 and 2 ran and their output stays. Line 3 is well formed: a name, brackets, a string. So the first pass let it through. In the second pass Python looked for the name `pritn`, found none, and stopped. Line 4 never ran.

Now change one thing. Correct `pritn` to `print`, but delete the closing bracket of that line, so it reads `print("three"`. Predict again: how many lines appear?

```output
  File "/home/you/code/python/steps.py", line 3
    print("three"
         ^
SyntaxError: '(' was never closed
```

None. This mistake is one of form, so the first pass found it, and the second pass never began. That is the difference to remember: a SyntaxError means nothing ran, and any other error means everything above it ran.

Put the bracket back. Then try the REPL: type `python3` and press Enter. The lines after `>>>` are the ones you type:

```output
>>> 2 + 3
5
>>> "Konnichiwa"
'Konnichiwa'
>>> print("Konnichiwa")
Konnichiwa
>>> Konnichiwa
Traceback (most recent call last):
  File "<python-input-3>", line 1, in <module>
    Konnichiwa
NameError: name 'Konnichiwa' is not defined
>>> 2 + 3
5
>>> exit
```

The REPL shows the value of every expression you type, with no `print`. It shows a string with its quotes, the way you would write it in code, so that you can see it is a string; `print` writes the text itself. After the error it did not close: it reported, and waited for the next line. `exit` or `Ctrl+D` leaves it.

A file behaves differently. Write `quiet.py`:

```python
2 + 3
"Konnichiwa"
print(2 + 3)
```

```output
5
```

In a file, an expression alone on a line is worked out and its value is thrown away. Only `print` puts anything on the screen.

## deeper
The two passes of `steps.py`, side by side:

```picture
 pass 1: read all, check form       pass 2: run, top to bottom

 1  print("one")       formed       1  print("one")      -> one
 2  print("two")       formed       2  print("two")      -> two
 3  pritn("three")     formed       3  pritn("three")    NameError
 4  print("four")      formed       4  print("four")     never runs

 pritn("three") is a name, brackets and a string: good form.
 Whether the name exists is a question for pass 2.
```

The first pass does more than check. It translates the whole file into bytecode: a list of much smaller steps, kept in memory, which is what Python really runs. You can look at it:

```bash
python3 -m dis hello.py
```

Each line of your file became about five steps. The first step of each is `LOAD_NAME`, with `(print)` beside it: find what the name `print` stands for, now. `CALL` is the function doing its work. The lookup is a step of its own, done while the program runs, and that is why a wrong name stops a program only when that step is reached.

When a program is made of several files, Python saves the bytecode of the files it brings in, in a folder named `__pycache__` beside them, so that it need not translate them again next time. The file you start is translated on every run. You will meet that folder later; it is safe to delete.

Compare this with bash. bash has no first pass over the whole file: it reads a command, runs it, and reads the next. A script with a broken last line still runs every line above it. Python checks the form of everything before it does anything.

When Python stops on an error, it ends as other failing commands do. Its report goes to the error channel, and it leaves an exit code that is not 0: `echo $?` after a failed run prints 1, and the `$` of your prompt turns red.

## exercise
Work in `~/code/python`. Each program below has three lines. For each one, write down exactly what you expect on the screen before you run it.

1. `a.py`: `print("a")`, then `print("b"))` with one bracket too many, then `print("c")`.
2. `b.py`: `print("a")`, then `print(b)` without quotes, then `print("c")`.
3. `c.py`: `print("a")`, then `"b"` alone on the line, then `print("c")`.
4. Change one thing in `b.py`: move the faulty line to the top. Predict, then run. The screen shows no letter, as with `a.py`. Is the reason the same?
5. Start the REPL and type `1 + 1`, then `"tea"`, then `tea`, then `1 + 1` again. Predict what each shows. Leave with `exit`.

```hint
Ask of each mistake: is the line badly formed, or is it well formed
but impossible to do? The first kind is found before anything runs.
A string alone on a line is an expression.
```

```answer
1. a.py prints no letter:

     File "/home/you/code/python/a.py", line 2
       print("b"))
                 ^
   SyntaxError: unmatched ')'

   A bracket with no partner is a mistake of form. The first pass
   found it, so not even line 1 ran.

2. b.py prints a, then stops:

   a
   Traceback (most recent call last):
     File "/home/you/code/python/b.py", line 2, in <module>
       print(b)
             ^
   NameError: name 'b' is not defined

   Line 2 is well formed, so the program started. The name b was
   looked up only when line 2 ran. Line 3 never ran.

3. c.py prints a, then c. The string "b" is an expression: Python
   works it out and throws the value away. No error, no output.

4. Only the report appears, a NameError on line 1. The reason is
   not the same as in a.py. There, the program never started.
   Here it started, and its first statement failed.

5. 2, then 'tea' with quotes, then a NameError for tea, then 2
   again. An error in the REPL ends only that one statement; the
   REPL goes on waiting.
```

## quiz
```quiz
q: A Python file of ten lines has a missing closing bracket on line 10. How many of the first nine lines run, and why?
a: None. Before running anything, Python reads the whole file and checks the form of every line. A missing bracket is a mistake of form, a SyntaxError, so the run never starts.
```

```quiz
q: The third line of a Python file calls `pritn("x")`, a misspelt name. Lines 1 and 2 print normally and then the error appears. Why was the mistake not found before the program started?
a: The line is well formed, so the check of form passes. A name is looked up only when its statement runs, and by then the lines above have already run. The error is a NameError, found at run time.
```

```quiz
q: A Python file holds the single line `2 + 3`. Running the file shows nothing, but typing `2 + 3` at the `>>>` prompt shows 5. Why?
a: In a file, an expression alone on a line is worked out and its value thrown away; only `print` writes to the screen. The REPL shows the value of every expression you type.
```

```quiz
q: In Python's `print(2 + 3)`, which happens first, the adding or the printing, and what is the rule?
a: The adding. Inside a statement Python works from the inside out: the expression in the brackets is worked out to a value, 5, and then the function is called with that value.
```

```quiz
q: At Python's `>>>` prompt, `"tea"` shows `'tea'` with quotes, but `print("tea")` shows tea without. Why?
a: The prompt shows a value the way it would be written in code, so a string keeps its quotes and you can see what kind of value it is. `print` writes the text itself for a reader.
```

```quiz
q: A bash script and a Python file each have a badly formed last line. Which of them still runs its first lines, and why?
a: The bash script. bash reads one command, runs it, then reads the next, so it meets the broken line last. Python checks the form of the whole file first and runs nothing if any line is badly formed.
```

## mistakes
- Typing a shell command at `>>>`, such as `python3 hello.py` or `ls`. The REPL understands only Python and answers with a SyntaxError or a NameError. `>>>` is Python and `$` is bash: leave with `exit` first.
- Expecting a bare expression in a file to show its value, because it did in the REPL. In a file, wrap it in `print`.
- Fixing one error and trusting the rest. Python stops at the first statement that fails, so the lines below it have not been tried yet. Run again after every fix.
- Hunting for the error in lines that printed. If output appeared above a NameError, those lines ran. The failing line is the one the report names.

## recap
- Python reads the whole file first and checks its form; a SyntaxError means nothing has run.
- Then it runs one statement at a time from the top, and stops at the first one that fails; everything above it has run.
- Inside a statement, expressions are worked out first, from the inside out.
- A name is looked up at the moment its statement runs, not before.
- The REPL runs one statement at a time and shows each value; a file shows only what `print` writes.

## next
Next: variables, the names a program makes while it runs, and the reason a name can only be checked at run time.
