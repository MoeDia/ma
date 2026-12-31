---
id: reading-docs
title: Reading documentation without fear
part: programming
order: 540
minutes: 22
needs: [security-basics-2]
---
## idea
So far a lesson told you which option or which function to use. That ends with the course: no lesson lists everything a tool can do, and the tool on your PC may be newer than any text about it. The problem is to get the exact answer yourself, quickly, from the documentation.

Documentation feels hard when it is read like a story, from the top. It is not a story. It is a reference, built to be searched, and its first lines follow a small grammar. Three facts make it easy.

First, the text comes with the thing it describes. `--help` is printed by the program itself. A man page is a file from the same package. And the help of a Python function is written inside the function.

```term docstring
a string that stands as the first thing in a Python function or module. `help()` and `python3 -m pydoc` show it.
```

So what you read on this PC fits the version on this PC. A page on the web may describe another one.

Second, the first lines say every correct way to call the thing.

```term synopsis
the usage lines at the top of a help text or a man page. You know three of its signs: `[ ]` for what may be left out, `...` for "more than one", capitals for a value you supply. Two more: a bar, `a | b`, means one of them and never both, and `{a,b}` means choose one of these words.
```

```term signature
the first line of a Python function's help: its name and its parameters, as in `sorted(iterable, /, *, key=None, reverse=False)`. A parameter with `=` has a default and may be left out. Parameters before a `/` can be given only by position. Parameters after a lone `*` can be given only by name. `*args` takes any number of values.
```

Third, you search, you do not read. In the pager, `/word` jumps to a word. On a help text, `grep` picks the lines: `sort --help | grep human`.

One habit completes the method: a sentence in the documentation is a claim, and a ten-second try shows whether you read it right.

## example
A tool you have not used: Python's `json.tool` prints a JSON file tidily. Make a folder and a small file, and read only the first lines of the help:

```bash
mkdir -p ~/code/docs && cd ~/code/docs
printf '{"b": 1, "a": 2}\n' > a.json
python3 -m json.tool --help | head -n 4
```

```output
usage: python3 -m json.tool [-h] [--sort-keys] [--no-ensure-ascii]
                            [--json-lines] [--indent INDENT | --tab |
                            --no-indent | --compact]
                            [infile] [outfile]
```

Everything is in square brackets, so the tool runs with no words at all. `INDENT` is a value you supply. Four options stand in one bracket with bars between them. Predict from that what this command does, then run it:

```bash
python3 -m json.tool --indent 2 --compact a.json
```

It prints the usage again, and its last line ends with `error: argument --compact: not allowed with argument --indent`. The bar said it before you typed. Now the job: print the file with its keys in order and no spaces. Do not read the option list. Search it for a word the right line must hold:

```bash
python3 -m json.tool --help | grep -i key
python3 -m json.tool --help | grep space
python3 -m json.tool --sort-keys --compact a.json
```

```output
usage: python3 -m json.tool [-h] [--sort-keys] [--no-ensure-ascii]
  --sort-keys        sort the output of dictionaries alphabetically by key
                     spaces for indentation
  --no-indent        separate items with spaces rather than newlines
  --compact          suppress all whitespace separation (most compact)
{"a":2,"b":1}
```

Now a signature, and the case that surprises. Look at the help of a function you have used many times:

```bash
python3 -m pydoc sorted | head -n 3
```

```output
Help on built-in function sorted in module builtins:

sorted(iterable, /, *, key=None, reverse=False)
```

Predict which of these three calls work. Then try each with `python3 -c '...'`, the call between the single quotes, and read the last line it prints:

```python
print(sorted([3, 1, 2], reverse=True))
print(sorted([3, 1, 2], True))
print(sorted(iterable=[3, 1, 2]))
```

```output
[3, 2, 1]
TypeError: sorted expected 1 argument, got 2
TypeError: sorted expected 1 argument, got 0
```

Only the first works. `key` and `reverse` stand after the `*`, so they are accepted by name only, and the bare `True` was refused. `iterable` stands before the `/`, so it is accepted by position only, and naming it was refused. Both errors were in the signature for anyone who reads its two small signs.

## deeper
Each kind of question has its place in a page, so you rarely need more than a few lines:

```picture
 the question                      where the answer is

 how do I call it?                 the first lines: synopsis, signature
 what does option X do?            search the list: /X, or grep X
 what comes back? when does it     DESCRIPTION and EXIT STATUS in man,
 fail?                             the sentences under a signature
 which command does this job?      man -k WORD
 one ready example                 tldr NAME, or EXAMPLES in man
```

Why can the first lines be trusted more than the rest? Look at where they come from. `argparse` builds the usage text from the same `add_argument` calls that parse the line, as you saw with your own programs. `pydoc` reads a signature from the `def` line of the function. Neither can describe a call the code does not accept, because the code is their source. The sentences below are written by a person, and can lag behind the code.

`hmac.new`, from the last project, shows the difference. Its help begins `new(key, msg=None, digestmod='')`. By the signature, the last two may be left out. The text below says of `digestmod`: "Required as of 3.8, despite its position after the optional msg argument". The try settles it:

```bash
python3 -c 'import hmac; hmac.new(b"k", b"m")'
```

It ends with `TypeError: Missing required argument 'digestmod'.` The default exists in the `def` line, and the function refuses it in its body. So the simple story has a limit: a signature says what the call may look like, not everything the function then checks. Read the sentences as well, and try.

A man page is an ordinary file. `man -w grep` prints its path, `/usr/share/man/man1/grep.1`, and `xbps-query -o` on that path names the package it came with: the one that brought `grep`. When the package is updated, the page is updated with it.

`pydoc` shows only what is written in the code. The full reference of the language and its library, with longer explanations, is on the web at [docs.python.org](https://docs.python.org/3/). Choose your version there, and prefer what `pydoc` on this PC says when the two differ.

## exercise
Work in `~/code/docs`. Answer from the documentation, then test each answer.

1. Predict from the signature `print(*args, sep=' ', end='\n', file=None, flush=False)`: what do `print("a", "b", "-")` and `print("a", "b", sep="-", end="!\n")` print? Can `sep` be given by position? Try both with `python3 -c`.
2. A file holds sizes as `du` prints them. Make it with `printf '2K\n1G\n10K\n' > sizes.txt`. Predict what plain `sort sizes.txt` prints. Then find, with `sort --help` and `grep` alone, the option that orders such sizes correctly, and test it.
3. Open `python3 -m pydoc str.split`, read the signature and the lines about `maxsplit`, and leave with `q`. Predict what `"a b c".split(maxsplit=1)` gives, and whether `"a b c".split(None, 1)` is allowed. Try both.
4. Find the exit code `grep` gives when no line matches, in `man grep`, by searching for a heading. Test it with `grep zebra sizes.txt`, then `echo $?`.
5. Change one thing: make documentation yourself. Save this as `area.py`:

```python
def area(width, height=1):
    """Return the area of a rectangle, in the unit of its sides."""
    return width * height
```

   Run `python3 -m pydoc area.area`. Then change `height=1` to `height=2` in the `def` line only, and run it again. Which part of the help changed by itself, and which part would you have to keep true by hand?

```hint
In step 1, everything after *args can be given only by name: a
third plain value is one more thing to print. In step 2, such sizes
are called human-readable. In step 3, look for a / in the signature:
what stands before it, and what after? In step 4, type /EXIT in the
pager.
```

```answer
1. print("a", "b", "-")                  a b -
   print("a", "b", sep="-", end="!\n")   a-b!
   No. *args takes every positional value, so "-" was printed as a
   third value. sep, end, file and flush can be given only by name.

2. sort sizes.txt prints 10K, 1G, 2K: plain sort compares text, and
   the character 1 comes before 2.

   sort --help | grep human shows two lines. The first one:
     -h, --human-numeric-sort    compare human readable numbers
                                 (e.g., 2K 1G)

   sort -h sizes.txt prints 2K, 10K, 1G.

3. split(self, /, sep=None, maxsplit=-1)
   -1, the default, means no limit.
   "a b c".split(maxsplit=1) gives ['a', 'b c']: one split only.
   "a b c".split(None, 1) gives the same. Only self stands before
   the /, so sep and maxsplit may be given by position or by name.

4. Under EXIT STATUS: the exit status is 0 if a line is selected,
   1 if no lines were selected, and 2 if an error occurred.
   grep zebra sizes.txt prints nothing, and echo $? prints 1.

5. Help on function area in area:

   area.area = area(width, height=1)
       Return the area of a rectangle, in the unit of its sides.

   After the change the first line says height=2. pydoc read it
   from the def line, so it cannot be wrong. The sentence is your
   docstring: it stays as you wrote it, true or not, until you
   change it.
```

## quiz
```quiz
q: A help text begins `usage: tool [-h] [--fast | --slow] FILE`. Which of these are correct calls: `tool`, `tool --fast notes.txt`, `tool --fast --slow notes.txt`? Why?
a: Only `tool --fast notes.txt`. FILE has no brackets, so it is required, which rules out the first. The bar between `--fast` and `--slow` means one of them and never both, which rules out the third.
```

```quiz
q: A Python function has the signature `sorted(iterable, /, *, key=None, reverse=False)`. Why does `sorted(names, True)` fail?
a: `key` and `reverse` stand after the lone `*`, so they can be given only by name. A second positional value has no parameter to go to. Write `sorted(names, reverse=True)`.
```

```quiz
q: Why is the `--help` text of a program on your PC a better source for its options than a page found on the web?
a: The help is printed by the very program you will run, so it describes that version. A web page may describe an older or newer version in which options differ.
```

```quiz
q: The usage line that argparse prints and the signature that pydoc shows are rarely wrong, while the sentences under them sometimes are. What explains the difference?
a: The usage line is built from the same `add_argument` calls that parse the command, and the signature is read from the function's `def` line: the code is their source. The sentences are written by a person and are not checked against the code.
```

```quiz
q: You need the one option of a command with eighty options that deals with, say, case. How do you find it without reading the list?
a: Search for a word the line must contain: `command --help | grep -i case`, or `/case` inside `man command`, then `n` for the next match. Then test the option on a small example.
```

```quiz
q: A Python signature shows `msg=None, digestmod=''`, and the text below says digestmod is required. What should you conclude, and how do you make sure?
a: A default in the signature only means the call may be written without the value; the function can still refuse it in its body. The text is right here. A one-line try settles it: the call without the value raises a TypeError.
```

## mistakes
- Reading a page from the top to the end. The answer is on a few lines, and attention runs out before them. Read the first lines, then search for a word.
- Skipping the synopsis and guessing the order of the words. The synopsis lists every correct form. Read its brackets and bars first.
- Giving two options from one `[ a | b ]` group. The tool refuses the pair. Choose one.
- Passing a value by position to a parameter that stands after `*`. Python answers with a TypeError about the number of arguments. Name the parameter.
- Trusting a sentence without a try. Documentation can be older than the code. Test on a small case before you build on it.

## recap
- Documentation is a reference: read the first lines, then search for a word; do not read from the top.
- A synopsis lists every correct call: `[ ]` may be left out, `a | b` is one of them, capitals are your values.
- A signature does the same for a function: `=` marks a default, `/` ends the position-only part, `*` starts the name-only part.
- Help, man pages and docstrings come with the code on this PC, so they fit its version.
- A claim read in the documentation is tested in ten seconds before it is trusted.

## next
Next: Python starts other programs, and the function for it, `subprocess.run`, has a long signature that you can now read.
