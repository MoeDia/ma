---
id: small-project
title: A small tool, one piece at a time
part: programming
order: 400
minutes: 35
needs: [try-except]
---
## idea
You now know enough Python to write a tool you would use: one that takes a file on the command line, does a job, prints a result, and says something sensible when the file is missing. The tool of this lesson counts the words in a text file and lists the most frequent first. What the lesson teaches is the way to build it.

Do not type a whole program and then run it. When forty new lines fail, the mistake can be in any of them. When five new lines fail, it is in those five. So cut the job into pieces small enough to check, and run after every piece.

The pieces come from the shapes of the data, as in the bookshelf project:

- `read_words(path)`: a path goes in, a list of words comes out.
- `count_words(words)`: a list of words goes in, a dictionary of counts comes out.
- `ranked(counts)`: that dictionary goes in, a list of pairs comes out, the largest count first.
- `main()`: reads the command line, calls the three, and prints.

The first three take values and return values. They print nothing and know nothing about the command line, so each can be tried alone with a small input. Only `main` touches the outside world: the arguments, the screen, and the one failure worth catching.

That failure is a missing file, and the place to catch it is a design choice. `read_words` could catch it and return an empty list. Then a missing file and an empty file would look the same to the rest of the program, which is the "special value" mistake from the lesson on exceptions. So `read_words` lets the exception climb, and `main`, which can talk to the person, catches it.

Two tools are new.

```term split
`text.split()` cuts a string at every run of spaces and newlines and returns the list of the pieces. The pieces never hold a space, and an empty string gives an empty list.
```

```term sys.exit
`sys.exit("why")` ends the program at once: it prints the text on stderr and sets the exit code to 1. With no argument it ends quietly with code 0.
```

## example
The middle of the tool, tried on a string before any file exists. In `~/code/python`, write `colours.py`:

```python
line = "red blue red\nGreen  blue, red"
words = line.split()
print(words)

counts = {}
for word in words:
    counts[word] = counts.get(word, 0) + 1
print(counts)
```

The string holds a newline, two spaces in a row, a capital and a comma. Guess the list, and how many keys the dictionary gets.

```bash
python3 colours.py
```

```output
['red', 'blue', 'red', 'Green', 'blue,', 'red']
{'red': 3, 'blue': 1, 'Green': 1, 'blue,': 1}
```

`split` cut at the single spaces, at the newline and at the double space alike, and left no empty piece. The counting line is the running total of the lesson on dictionaries: `counts.get(word, 0)` is the count so far, or 0 for a new word, and the assignment stores one more.

The surprise is the dictionary. There are four keys, and `blue` is counted once. `split` knows about spaces and nothing else, so the comma stayed on `blue,`. A dictionary key must match character for character, as the lesson on hash tables showed: `blue,` hashes to another place than `blue`, and `Green` is not `green`. What a tool counts is decided by how it cuts and cleans its words, before any counting starts.

Now ending a program on purpose:

```bash
python3 -c 'import sys; sys.exit("no such file: none.txt")'
echo $?
```

```output
no such file: none.txt
1
```

One line for the person, on stderr, and exit code 1 for the shell. No traceback, because the program ended itself.

## deeper
The finished tool has a middle and an edge:

```picture
 the edge: main()                   the middle: values in, values out

 command line --> parse_args
                      |
                      |  path
                      v
                 try: read_words(path) -------> list of words
                 except FileNotFoundError:           |
                      sys.exit(...)                  v
                                    count_words(words) --> dictionary
                                                             |
                                                             v
                                    ranked(counts) ------> list of pairs
                      .----------------------------------------'
                      v
 screen <-------- print each pair
```

Everything that can go wrong because of the world enters at the edge: a wrong command line, which `argparse` refuses with code 2, and a path that cannot be read, which `main` turns into one line and code 1. A failure in the middle is something else. If `count_words` raises, the code is wrong, and the traceback it prints is what you need. That is why the `try` holds one call and names one kind.

The exit code is part of what a tool says. The shell reads it, as the lesson on tracebacks showed with `echo $?`, and other programs decide by it whether to go on. The message goes to stderr for the same reason tracebacks do: the normal output may be sent into a file or a pipe, and a complaint should still reach the screen.

The functions in the middle can be used without the tool. The guard `if __name__ == "__main__":` keeps `main` from running on import, so `python3 -c 'import count; print(count.count_words(["a", "b", "a"]))'` prints `{'a': 2, 'b': 1}`. A small input and one look at the answer is a test.

How does the work grow? Reading and cutting walk the text once. Counting is one look in a hash table for each word, however many keys there are, so it is O(n) for n words. Sorting k different words costs O(k log k). A text of a million words is counted in a fraction of a second.

`ranked` sorts with `key=` and `reverse=True`, and the sort is stable, so words with equal counts stay in the order they were first seen.

The lesson on the standard library showed `Counter`. `Counter(words).most_common(3)` does the work of `count_words` and `ranked` in one call. You built the two by hand to know what that call does. In your next tool, use it.

## exercise
Make a file of words:

```bash
cd ~/code/python
printf 'red blue red green blue red\n' > words.txt
```

Build `count.py` in four pieces. After each of the first three, put a trial `print` at the bottom, run `python3 count.py`, and take the trial line out.

1. Piece 1. Write `read_words(path)`: it opens the file, and returns its text in small letters, cut into words. Try it with `print(read_words("words.txt"))`.
2. Piece 2. Write `count_words(words)`, with the counting loop of the example. It returns the dictionary. Try it on the result of piece 1.
3. Piece 3. Write `ranked(counts)`: it returns the pairs of the dictionary, sorted by count, the largest first. Predict `ranked({"a": 1, "b": 3, "c": 1})`, then try it.
4. Piece 4. Import `argparse` and `sys`. Write `main()`: a positional argument `path`, and an option `--top` with `type=int`. Call `read_words` inside a `try`; if the file is not found, end with `sys.exit` and the message `count.py: no such file:` and the path. Print each pair as `f"{n:>4} {word}"`. If `--top` was given, print only that many: the slice `pairs[:args.top]` holds the first ones. End the file with the guard. Run `python3 count.py words.txt`, then add `--top 2`.
5. Predict the output and the exit code of each: `python3 count.py none.txt`, then `python3 count.py` with nothing after it.
6. Predict, then change the data: run `printf 'Red blue.\n' >> words.txt` and run the tool. How many lines print? Which function do you change so that `blue.` counts as `blue`? `word.strip(".,;:!?")` gives a word without those characters at its ends.
7. Predict: what does `python3 count.py .` do, and why does your `except` not catch it?

```hint
Piece 1 is f.read().lower().split() inside a with block. Piece 3
is the sorted call from the lesson on sorting with keys: over
counts.items(), with a lambda that gives pair[1], and reverse=True.
In piece 4, args.top is None when the option was not given. For
step 7, look at the family picture in the lesson on exceptions.
```

```answer
3. [('b', 3), ('a', 1), ('c', 1)]. The sort is stable, so a stays
   before c.

4. count.py:

   import argparse
   import sys


   def read_words(path):
       with open(path) as f:
           return f.read().lower().split()


   def count_words(words):
       counts = {}
       for word in words:
           counts[word] = counts.get(word, 0) + 1
       return counts


   def ranked(counts):
       pairs = counts.items()
       return sorted(pairs, key=lambda pair: pair[1], reverse=True)


   def main():
       parser = argparse.ArgumentParser(description="Count the words.")
       parser.add_argument("path", help="a text file")
       parser.add_argument("--top", type=int, help="show this many")
       args = parser.parse_args()

       try:
           words = read_words(args.path)
       except FileNotFoundError:
           sys.exit(f"count.py: no such file: {args.path}")

       pairs = ranked(count_words(words))
       if args.top is not None:
           pairs = pairs[:args.top]
       for word, n in pairs:
           print(f"{n:>4} {word}")


   if __name__ == "__main__":
       main()

   python3 count.py words.txt

      3 red
      2 blue
      1 green

   With --top 2, only the first two lines.

5. python3 count.py none.txt prints
   count.py: no such file: none.txt
   and the exit code is 1: your own message, from sys.exit.

   python3 count.py prints a usage line and
   count.py: error: the following arguments are required: path
   and the exit code is 2: argparse refused the line before main
   called anything.

6. Four lines:

      4 red
      2 blue
      1 green
      1 blue.

   Red joined red, because read_words makes every letter small.
   The full stop stayed on "blue.", which is another key. Change
   read_words, the piece that decides what a word is:

       with open(path) as f:
           words = f.read().lower().split()
       return [word.strip(".,;:!?") for word in words]

   Now blue has 3. Put the file back with the first printf.

7. It stops with a traceback that ends:

   IsADirectoryError: [Errno 21] Is a directory: '.'

   That is a kind of OSError, but not a FileNotFoundError, so the
   except line does not fit and the exception climbs out. To cover
   every refusal by the kernel, catch the family and show its
   message:

       except OSError as e:
           sys.exit(f"count.py: {e}")
```

## quiz
```quiz
q: In Python, what does `"a  b\nc".split()` give, and what does `"blue, red".split()` give?
a: `['a', 'b', 'c']` and `['blue,', 'red']`. `split()` cuts at every run of spaces and newlines and leaves no empty pieces. It knows nothing about commas, so the comma stays on the word.
```

```quiz
q: A Python function `read_words(path)` could catch FileNotFoundError and return an empty list. Why is it better to let the exception climb to `main` and catch it there?
a: An empty list would make a missing file look the same as an empty file, and the rest of the program could not tell them apart. `main` is the place that can talk to the person: it can print one clear line and end with exit code 1.
```

```quiz
q: Why build a program in small pieces and run it after each one, when the whole plan is already clear?
a: A failure is then in the few lines added last, not somewhere in the whole file. Each piece can be tried with a small input whose answer is known before the next piece depends on it.
```

```quiz
q: A word-counting dictionary in Python shows `red` and `Red` as two keys with their own counts. Why, and where in a program should it be repaired?
a: A dictionary key must match character for character, and a capital is another character. Repair it where the words are made, by turning the text to small letters before it is cut, so that every later step sees one spelling.
```

```quiz
q: In Python, what does `sys.exit("no such file")` do, and how does the result differ from an exception that nothing catches?
a: It ends the program, prints the text on stderr, and sets the exit code to 1. There is no traceback: the program ended on purpose with a message for the person, where an uncaught exception prints the chain of calls for the programmer.
```

```quiz
q: A command-line tool has three functions that take and return values, and a `main` that reads arguments and prints. Why should only `main` contain the `try` for a missing file?
a: A missing file is a failure of the outside world, and `main` is the edge where the program meets the world and can report to the person. A failure inside the other functions is a mistake in the code, and it should keep its traceback.
```

## mistakes
- Typing the whole program before the first run. When it fails, the mistake could be anywhere. Run after every piece.
- Writing `counts[word] = counts[word] + 1` for a word not yet seen. Python stops with a KeyError. `counts.get(word, 0) + 1` gives 0 for a new word.
- Printing inside `count_words`. The function can then be used for nothing else, and its caller gets `None`. Return the value, and print in `main`.
- Catching the missing file deep inside and returning an empty result. The program then answers "no words" for a file that is not there. Let it climb, and report it at the edge.
- Printing an error with plain `print` and carrying on. The message goes into the normal output, and the exit code says all went well. Use `sys.exit` with the message.

## recap
- Cut a tool into functions that turn one shape of data into the next, and one `main` at the edge.
- Run after every piece, with a small input whose answer you know.
- Functions in the middle return values and let failures climb; `main` catches the failures of the outside world and reports them.
- A tool speaks through its output, a message on stderr, and its exit code: 0 for done, 1 for failed, 2 for called wrongly.
- What a counter counts is decided where the words are cut and cleaned.

## next
Next: classes, which join the data of a thing and the functions that work on it under one name, your own kind of value.
