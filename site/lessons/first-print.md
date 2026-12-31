---
id: first-print
title: The first thing the machine says for you
part: programming
order: 90
minutes: 20
needs: [terminal-first-steps, nvim-never-stuck]
---
## idea
You have written a bash script: a text file of commands that bash runs from the top line down. A Python program is the same kind of thing with a different reader. The file holds lines in the Python language, and the program `python3` reads them and does what they say.

Why a second language? bash is made for starting other programs and joining them. It is clumsy at the work inside a program: arithmetic, taking text apart, keeping lists, deciding. Python is made for that work, and its rules are few and regular. The next lessons use it to show how programs are built.

```term program
instructions for the computer, written as text in a programming language. A Python program is carried out by another program that reads the text.
```

```term python3
the program that reads a Python file and carries out its lines, one after another, from the top.
```

The first instruction to learn writes a line on the screen, as `echo` does in bash. It is written `print("Konnichiwa")`, and it has three parts: a name, a pair of brackets, and something inside the brackets.

```term function
a named piece of work that Python knows how to do. `print` is one; Python brings many, and later you write your own.
```

```term call
a function's name followed by brackets, as in `print("Konnichiwa")`. It makes the function do its work on what the brackets hold.
```

Every function is used in this shape, so the shape is worth learning once: the name says which work, the brackets say on what.

```term string
text as a value in a program: the characters between a pair of quotes, kept exactly as written.
```

The quotes are not part of the text and are never printed. They mark where your text starts and ends, so that Python can tell it from its own words. Outside quotes, a word is a name that Python must know, such as `print`. Inside quotes, a word is only characters. Single quotes do the same job as double ones: `'Konnichiwa'`.

Two rules are stricter than you may expect. Capitals matter: `Print` is a different name from `print`, and Python does not know it. And nothing happens while you write. The file does its work only when `python3` runs it.

## example
Open a terminal with `Super+Enter`. Make a practice folder for Python and go into it:

```bash
mkdir -p ~/code/python && cd ~/code/python
nvim hello.py
```

Press `i` and type the two lines below. When you type `(` or `"`, Neovim adds the closing one after the cursor. Type the closing one anyway: the cursor steps over it.

```python
print("Konnichiwa")
print("I am learning Python")
```

Press Esc, type `:wq` and press Enter. The file is saved and Neovim closes. Run the program by giving its name to `python3`:

```bash
python3 hello.py
```

```output
Konnichiwa
I am learning Python
```

Two calls, two lines, in the order they were written. `print` ended each line for you: after the text it sends one more character, the newline, which moves the terminal to the start of the next line.

Now the case that shows what quotes do. Write `quotes.py` with three lines, and guess all three before you run it:

```python
print("2 + 3")
print(2 + 3)
print(Konnichiwa)
```

```output
2 + 3
5
Traceback (most recent call last):
  File "/home/you/code/python/quotes.py", line 3, in <module>
    print(Konnichiwa)
          ^^^^^^^^^^
NameError: name 'Konnichiwa' is not defined
```

Line 1 has quotes, so `2 + 3` is five characters of text and nothing is worked out. Line 2 has none, so Python does the sum first and prints its answer. Line 3 has none either, so Python takes `Konnichiwa` for a name, finds no such name, and stops.

What it prints then is a report, and you read it from the bottom, like the one-line errors of the shell. The last line names the kind of error and the reason. Above it is the line that failed, with marks under the exact word. Above that are the file and the line number: the place to go and fix.

While you typed line 3, Neovim may already have written a short note at the end of it, saying that `Konnichiwa` is not defined. A helper program reads your Python as you type; a later lesson covers it. Its notes are often right, but what counts is what `python3` does when the file runs.

## deeper
Follow what happens between Enter and the first letter on the screen.

```picture
 you type:   python3 hello.py

 bash        finds the program python3 in /usr/bin, starts it as
   |         a process, and hands it one word: hello.py
   v
 python3     opens hello.py and reads its text
   |           line 1   print("Konnichiwa")
   |           line 2   print("I am learning Python")
   v
 terminal    receives  K o n n i c h i w a  and a newline,
             and draws them
```

bash does what it does for every command: it looks the first word up in the folders of `PATH` and starts the program it finds. The program is `python3`. Your file is only an argument, a word passed along, as `japan` is in `mkdir japan`.

That explains a difference from your bash script. `morning.sh` needed `chmod +x`, because you started the file itself with `./morning.sh`. `hello.py` needs no such mark: the program that is started is `python3`, and it only reads your file. Nor does `python3` care about the ending `.py`. The ending is a habit that tells you, and Neovim, what the file holds.

`print` does not draw anything. It sends characters to the place where the program's output goes, and the terminal draws them. Give `print` two things with a comma between them and it sends both with one space between: `print("tea", "milk")` shows `tea milk`. Give it nothing, as `print()`, and it sends only the newline: an empty line.

For a single line you need no file. `python3 -c` runs the text that follows it as a program:

```bash
python3 -c 'print("tea", "milk")'
```

The single quotes belong to bash: they hand the whole line to `python3` untouched, double quotes and all. The lessons use this form for small trials. On this PC `python` is a second name for the same program; the lessons always write `python3`.

## exercise
Work in `~/code/python`.

1. Write `two.py` with two calls of `print`: `Ohayou` in the first, `Konnichiwa` in the second. Before you run it, say which word comes out on top. Run `python3 two.py`.
2. Swap the two lines in Neovim (`dd` cuts the line under the cursor, `p` puts it back below). Predict, then run.
3. Predict what each of these prints, then try them with `python3 -c`: `print("Ohayou", "Konnichiwa")`, and `print("print")`.
4. Take the quotes away from `Ohayou` in the file and run it. Before you look: will `Konnichiwa` still be printed? Read the report from the bottom up, then put the quotes back.

```hint
A call is the name print, an opening bracket, a quote, the word, a
quote, a closing bracket. For step 4, ask which line Python reaches
first, and what it does when a line fails.
```

```answer
1. two.py:

   print("Ohayou")
   print("Konnichiwa")

   Ohayou
   Konnichiwa

   The top line runs first, so its word is printed first.

2. Konnichiwa, then Ohayou. The order on the screen is the order of
   the lines in the file, nothing else.

3. python3 -c 'print("Ohayou", "Konnichiwa")' prints

   Ohayou Konnichiwa

   One call makes one line; the comma became one space.

   python3 -c 'print("print")' prints the word print. Inside quotes
   it is five characters of text, not the function.

4. With Ohayou first and without its quotes, nothing is printed but
   the report:

   Traceback (most recent call last):
     File "/home/you/code/python/two.py", line 1, in <module>
       print(Ohayou)
             ^^^^^^
   NameError: name 'Ohayou' is not defined

   Without quotes Python takes Ohayou for a name it should know.
   It stops at the first line that fails, so the line with
   Konnichiwa is never reached. (If Ohayou is your second line,
   Konnichiwa is printed first and the report follows.)
```

## quiz
```quiz
q: In Python, what does `print("3 + 4")` write, what does `print(3 + 4)` write, and why do they differ?
a: The first writes `3 + 4`, the second writes `7`. Inside quotes the characters are text and nothing is worked out. Without quotes Python does the sum first and prints its answer.
```

```quiz
q: A Python program stops with `NameError: name 'Hello' is not defined` on the line `print(Hello)`. What was most likely forgotten, and why does Python speak of a name?
a: The quotes. Without them a word is not text: Python takes it for a name it should already know, finds none called `Hello`, and stops. `print("Hello")` prints the text.
```

```quiz
q: A bash script started as `./morning.sh` needs `chmod +x` first. Why does `python3 hello.py` work without it?
a: The program that is started is `python3`. `hello.py` is only a word handed to it, a file it opens and reads. A file needs the execute mark only when the file itself is started as a program.
```

```quiz
q: What does Python's `print("tea", "milk")` show, and what does `print()` with empty brackets show?
a: `tea milk`: one line, with one space where the comma was. `print()` shows an empty line, because print always ends with a newline and here it has nothing else to send.
```

```quiz
q: A Python file holds the line `Print("hi")`. What happens when it runs, and why?
a: It stops with a NameError. Capitals matter in Python, so `Print` is a different name from `print`, and no function has that name.
```

```quiz
q: Python prints several lines when a program fails. Which line says what went wrong, and what do the lines above it tell you?
a: The last line: the kind of error and the reason. Above it is the line that failed, with marks under the exact place, and above that the file and line number where to fix it.
```

## mistakes
- Leaving out the quotes: `print(Konnichiwa)` stops with a NameError, because a bare word is a name, not text. Put text between quotes.
- Opening a quote or a bracket and not closing it: `print("hi)`. Python cannot tell where the text ends, reports a SyntaxError, and runs nothing at all. Count the pairs.
- A capital P: `Print` is not `print`. Python reports a NameError and suggests the right name.
- Running before saving. `python3` reads the file on the disk, not what is on the screen in Neovim, so the old version runs. Save with `:w` first.
- Running from another folder. `python3 hello.py` looks for the file where you are, and says `can't open file` if it is not there. `cd ~/code/python` first.

## recap
- A Python program is a text file; `python3` is the program that reads it and does what its lines say, from the top down.
- A call is a function's name with brackets: `print(...)` writes what the brackets hold, then a newline.
- Quotes make text. Without quotes a word is a name that Python must know, and a sum is worked out.
- When a line fails, Python stops and reports: read the last line first, then the line number above it.

## next
Next: what `python3` does with your file step by step, and why one kind of mistake stops a program halfway while another stops it before its first line.
