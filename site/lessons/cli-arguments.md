---
id: cli-arguments
title: A script's keys: command-line arguments
part: programming
order: 360
minutes: 24
needs: [paths-in-code, function-arguments]
---
## idea
Your programs so far carry their data inside them. To greet another name or read another file, you open the editor and change a line. Real commands do not work that way: `mkdir trips` and `rg -c word` take what they need from the words typed after their name. One program then serves every folder and every word.

The lesson on how a command runs said that bash cuts the line into words, uses the first to decide what to run, and hands the rest to the program. A Python script receives them too.

```term command-line argument
one word handed to a program when it starts, from the line that started it. It is the same idea as a function's argument: a value handed over at the call.
```

```term sys.argv
the list of the words a Python program was started with. Place 0 is the script's name, and the arguments follow. Every value is a string.
```

You could read `sys.argv` by place: `sys.argv[1]` is the first argument. That soon hurts. A missing word is an `IndexError`. A number arrives as text. Arguments that may be left out move the places of the others. And nobody can ask the program what it expects.

Commands solve this with one shared convention, and Python ships a module that follows it: `argparse`. You describe the arguments once, and it reads the list for you.

```term positional argument
an argument known by its place in the line, such as the folder in `mkdir trips`. It is required unless you say otherwise.
```

```term option
an argument known by a name that starts with dashes, such as `--times 2`. It may stand anywhere in the line and may be left out; then it has its default.
```

`parser.add_argument("name")` describes a positional argument. `parser.add_argument("--times", type=int, default=1)` describes an option that takes a value, turned into a whole number. With `action="store_true"` an option takes no value: it is `True` when given and `False` when not. `parser.parse_args()` reads `sys.argv`, matches each word to a description, and returns one value with a name for each: `args.name`, `args.times`.

From the same descriptions, `argparse` writes a help page for `-h`, and refuses a wrong line with a short message instead of a traceback.

## example
First the raw list. In `~/code/python`, write `argv.py`:

```python
import sys

print(len(sys.argv), sys.argv)
```

```bash
python3 argv.py Ren --times 2
python3 argv.py "two words" two words ~
```

```output
4 ['argv.py', 'Ren', '--times', '2']
5 ['argv.py', 'two words', 'two', 'words', '/home/you']
```

The first line shows four strings. `--times` has no meaning yet, and `2` is the text `'2'`. The second line shows who did the cutting. bash kept the quoted part as one word and replaced `~` with your home folder before Python started. The program never sees the quotes or the `~`.

Now describe the arguments. Write `cheer.py`:

```python
import argparse

parser = argparse.ArgumentParser(description="Cheer for someone.")
parser.add_argument("name", help="who to cheer for")
parser.add_argument("--times", type=int, default=1, help="how often")
parser.add_argument("--loud", action="store_true", help="in capitals")
args = parser.parse_args()
print(args)

for i in range(args.times):
    line = f"go {args.name}"
    if args.loud:
        line = line.upper()
    print(line)
```

```bash
python3 cheer.py Ren --times 2 --loud
python3 cheer.py Ren
```

```output
Namespace(name='Ren', times=2, loud=True)
GO REN
GO REN
Namespace(name='Ren', times=1, loud=False)
go Ren
```

`print(args)` shows what `parse_args` built: one name for each description. `times` is the number 2, not the text, so `range` accepts it. In the second run the two options were left out and hold their defaults.

Now the wrong line. Guess what this prints, and whether a traceback is part of it:

```bash
python3 cheer.py Ren --times two
echo $?
```

```output
usage: cheer.py [-h] [--times TIMES] [--loud] name
cheer.py: error: argument --times: invalid int value: 'two'
2
```

No traceback. `argparse` called `int("two")`, which failed, and it turned the failure into two lines for the person at the keyboard: how the command is used, and what was wrong. Then it ended the program with exit code 2. The person who typed the line made the mistake, not the code, so a list of the code's frames would help nobody.

The help page costs nothing more:

```bash
python3 cheer.py -h
```

```output
usage: cheer.py [-h] [--times TIMES] [--loud] name

Cheer for someone.

positional arguments:
  name           who to cheer for

options:
  -h, --help     show this help message and exit
  --times TIMES  how often
  --loud         in capitals
```

In the usage line, square brackets mark what may be left out.

## deeper
Follow one line from the keyboard to `args`:

```picture
 you type     python3 cheer.py "Ren and Aiko" --times 2

 bash         cuts the line at spaces; a quoted part stays whole;
              ~ and * patterns are replaced by what they stand for

 the kernel   starts python3 and hands it the list of words

 sys.argv     ['cheer.py', 'Ren and Aiko', '--times', '2']
                                 |             |       |
 argparse                        |             +---+---+
                                 v                 v
 args         name='Ren and Aiko'       times=2    int("2")
                                        loud=False not given
```

`argparse` walks the list once. A word that starts with a dash is looked up among the options; if the option takes a value, the next word is that value. Every other word fills the next positional argument. That one rule explains the rest.

Options may stand before or after the name, because they are found by their dashes, not their place. `--times=2` and `--times 2` mean the same. A second plain word, as in `python3 cheer.py Ren Aiko`, has no description left to fill, and is refused as `unrecognized arguments: Aiko`.

A name that begins with a dash is taken for an option. The convention has an answer that works in `rm`, `rg` and your script alike: the word `--` alone means "no options after this". `python3 cheer.py -- -Ren` cheers for `-Ren`.

`type=int` is not a special word. It is the function `int`, handed over without brackets as `key=len` was in the lesson on sorting, and `argparse` calls it on the string. Any function that takes a string will do: `type=float`, or `type=Path` for a path.

The refusal is an exception at work. `argparse` prints its two lines on stderr and then raises `SystemExit` with the code 2. The last lesson said that this one climbs the stack and ends the program without a traceback. By a common convention, exit code 1 means the program failed at its work and 2 means it was called wrongly.

`argparse` checks types, not sense. `--times -1` is a whole number, so it passes, and the loop runs no turn. A check of your own goes after `parse_args`: `parser.error("--times must be 1 or more")` prints the usage line and your message, and ends with code 2.

Two more descriptions are worth knowing. `nargs="+"` on a positional argument collects one or more words into a list. And an option named `--dry-run` is read as `args.dry_run`, because a name cannot hold a dash.

## exercise
Work in `~/code/python`.

1. Predict first: what does this print, and why is it not 7?

```bash
python3 -c 'import sys; print(sys.argv[1] + sys.argv[2])' 3 4
```

2. Write `add.py`. Give the parser the description `Add whole numbers.` and two arguments: a positional one called `numbers` with `nargs="+"` and `type=int`, and an option `--scale` with `type=int` and the default 1. Print `args`, then the sum of the numbers times the scale.
3. Predict what each of these prints, then run it: `python3 add.py 3 4 5`, then `python3 add.py --scale 10 3 4 5`, then `python3 add.py "3 4"`, then `python3 add.py` with nothing after it.
4. Predict, then change one thing: take `type=int` and the comma before it out of the `numbers` line, and run `python3 add.py 3 4`. Does `argparse` refuse the line? What ends the run? Put it back.
5. Without running it: in `python3 add.py 3 -h 4`, what happens to the 4?

```hint
In step 1, look at the types in the list. In step 3, count the
words bash hands over for "3 4": the quotes decide. In step 4,
ask who would have turned the strings into numbers.
```

```answer
1. 34. Every value in sys.argv is a string, and + joins strings.

2. add.py:

   import argparse

   parser = argparse.ArgumentParser(description="Add whole numbers.")
   parser.add_argument("numbers", nargs="+", type=int)
   parser.add_argument("--scale", type=int, default=1)
   args = parser.parse_args()
   print(args)
   print(sum(args.numbers) * args.scale)

3. python3 add.py 3 4 5

   Namespace(numbers=[3, 4, 5], scale=1)
   12

   python3 add.py --scale 10 3 4 5

   Namespace(numbers=[3, 4, 5], scale=10)
   120

   The option is found by its dashes, so it may come first.

   python3 add.py "3 4"

   usage: add.py [-h] [--scale SCALE] numbers [numbers ...]
   add.py: error: argument numbers: invalid int value: '3 4'

   The quotes made one word, '3 4', and int cannot read it.

   python3 add.py

   usage: add.py [-h] [--scale SCALE] numbers [numbers ...]
   add.py: error: the following arguments are required: numbers

   nargs="+" means one or more, so none is refused.

4. argparse accepts the line: with no type, the words stay
   strings, and any string is fine. The first print shows
   Namespace(numbers=['3', '4'], scale=1). Then sum fails with a
   traceback that ends:

   TypeError: unsupported operand type(s) for +: 'int' and 'str'

   The mistake is now the code's, so it gets a traceback and exit
   code 1, not a usage message.

5. Nothing. When argparse meets -h it prints the help page and
   ends the program at once, so the rest of the line is never used.
```

## quiz
```quiz
q: A Python script is started as `python3 show.py "red blue" green`. How many values does `sys.argv` hold, and what are they?
a: Three: 'show.py', 'red blue' and 'green'. The shell cuts the line into words before Python starts, and a quoted part stays one word. Place 0 is always the script's name.
```

```quiz
q: A Python script reads two numbers as `sys.argv[1]` and `sys.argv[2]` and prints their sum with `+`. Started with `5 6`, it prints 56. Why?
a: Every value in `sys.argv` is a string, and `+` joins strings. The numbers must be converted first, with `int()`, or by `argparse` with `type=int`.
```

```quiz
q: With Python's argparse, what is the difference between a positional argument and an option such as `--times 2`?
a: A positional argument is known by its place in the line and is required. An option is known by its name with dashes, so it may stand anywhere and may be left out, and then it holds its default.
```

```quiz
q: A script that uses argparse with `type=int` is given the word `two` for that argument. What does the person see, and why is there no traceback?
a: A usage line and `error: argument ...: invalid int value: 'two'`, and the program ends with exit code 2. The mistake is in the line that was typed, not in the code, so argparse reports it in words for the person at the keyboard.
```

```quiz
q: On a command line, what does the word `--` alone mean, and when do you need it?
a: It says that no options follow. Every word after it is taken as plain data, even one that starts with a dash. You need it for a name or a file that begins with a dash.
```

```quiz
q: An argparse option is described with `type=int`, and someone gives it `-1` where only 1 or more makes sense. Does argparse refuse it, and what should the script do?
a: No. -1 is a whole number, and argparse checks only that the type fits. The script checks the sense after `parse_args()`, and can refuse with `parser.error("...")`, which prints the usage line and ends with code 2.
```

## mistakes
- Forgetting `type=int`. The value stays text: `range(args.times)` stops with a TypeError, and `"2" * 3` quietly gives `"222"`. Name the type for everything that is not text.
- Reading `sys.argv[1]` without checking the length. With no argument typed, the program stops with an IndexError. Let `argparse` require the argument.
- Typing a long option with one dash. `-times` is not `--times`. Long names take two dashes, and one-letter names take one.
- Expecting the program to see quotes, `~` or `*`. bash has replaced them before the program starts; the program sees only the finished words.
- Writing `args.dry-run`. Python reads that as a subtraction. The dash in an option's name becomes an underscore: `args.dry_run`.

## recap
- bash cuts the line into words and hands them over; Python keeps them in `sys.argv`, the script's name first, every value a string.
- `argparse` turns that list into named values from your descriptions: positional arguments by place, options by name.
- `type=` converts, `default=` fills what was left out, and `action="store_true"` makes an option without a value.
- A wrong line gets a usage message and exit code 2, not a traceback, and `-h` prints a help page written for you.

## next
Next: a project that uses all of this at once, a program that reads a table of books from a path given on the command line and groups them by decade.
