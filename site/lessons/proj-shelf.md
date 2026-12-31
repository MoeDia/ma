---
id: proj-shelf
title: Project: the bookshelf by decade
part: programming
order: 370
minutes: 35
needs: [cli-arguments]
---
## idea
This project joins the lessons since files: a CSV table, a dictionary, a path, functions that return, command-line arguments, and a failure that climbs the stack. The program reads a table of books, groups the titles by decade, prints one line for each decade, and can save the groups as JSON:

```output
1900s Botchan
1910s Kokoro, Rashomon
1940s Snow Country, No Longer Human
```

The hard part of such a program is not any one line. It is knowing what shape the data has at each moment. Plan the shapes first, and the functions follow from them:

- The file is text: a header line, then one line for each book.
- `read_books(path)` turns it into a list of dictionaries, one for each row.
- `group(books)` turns that into a dictionary of lists: each decade, with its titles.
- `main()` reads the command line, calls the two, and prints.

A small helper, `decade(year)`, turns `"1914"` into 1910. The lesson on numbers gave you the tool: `//` divides and drops what is after the point, so `1914 // 10` is 191, and `191 * 10` is 1910.

Two pieces are new.

```term setdefault
`d.setdefault(key, start)` looks the key up in the dictionary d. If it is there, you get its value. If it is not, start is stored under the key first, and then you get it. Either way you hold the value that is in the dictionary.
```

Grouping needs that. The first time a decade is seen there is no list for it yet, and every time after there is. `shelves.setdefault(d, []).append(title)` covers both in one line.

```term join
`", ".join(words)` builds one string from a list of strings, with the text in front of the dot put between them. It is a method of the text that goes between, not of the list.
```

As in the lesson on the weather table, each function takes values in and returns one value, and only `main` prints. So each can be tried alone before the next exists. The last two lines of the file call `main()` only when the file is run as a program, with the `if __name__ == "__main__":` test from the lesson on modules.

## example
Grouping first, apart from files. In `~/code/python`, write `groups.py`, with the same job done three ways. Guess the three lines it prints:

```python
books = [("Kokoro", 1910), ("Botchan", 1900), ("Rashomon", 1910)]

shelves = {}
for title, decade in books:
    if decade not in shelves:
        shelves[decade] = []
    shelves[decade].append(title)
print(shelves)

shelves = {}
for title, decade in books:
    shelves.setdefault(decade, []).append(title)
print(shelves)

shelves = {}
for title, decade in books:
    shelves.get(decade, []).append(title)
print(shelves)
```

```bash
python3 groups.py
```

```output
{1910: ['Kokoro', 'Rashomon'], 1900: ['Botchan']}
{1910: ['Kokoro', 'Rashomon'], 1900: ['Botchan']}
{}
```

The first loop says it in full: make the empty list when the decade is new, then append. The second is the same work in one line. The third looks almost the same and loses every book. `get` hands back the empty list you offered when the key is missing, but it does not store it. The title went into a list that no name and no dictionary points at, and the list was dropped at the end of the line. `setdefault` stores the list first, so what you append to is the list inside the dictionary.

Now the helper, and the way a list becomes a line:

```bash
python3 -c 'print(1914 // 10, 1914 // 10 * 10)'
python3 -c 'print(", ".join(["Kokoro", "Rashomon"]))'
python3 -c 'print("1914" // 10)' 2>&1 | tail -n 1
```

```output
191 1910
Kokoro, Rashomon
TypeError: unsupported operand type(s) for //: 'str' and 'int'
```

The last line is why `decade` calls `int` first: every cell of a CSV file arrives as text.

## deeper
The whole program is a row of shapes, with one function for each arrow:

```picture
 books.csv            title,year
 (text)               Kokoro,1914
    |                 Botchan,1906
    | read_books
    v
 list of dicts        [{'title': 'Kokoro', 'year': '1914'},
    |                  {'title': 'Botchan', 'year': '1906'}]
    | group                  (uses decade: '1914' -> 1910)
    v
 dict of lists        {1910: ['Kokoro'], 1900: ['Botchan']}
    |
    | main
    v
 lines, and JSON      1900s Botchan
                      1910s Kokoro
```

When a program of this kind goes wrong, print the shape between two arrows. The bug is in the function that received a good shape and returned a bad one.

Why does `setdefault(d, []).append(title)` change the dictionary, when nothing is assigned? The lesson on two names for one list has the answer. `setdefault` returns the list object that the dictionary points at, not a copy. `append` changes that object, and the dictionary sees it, because there is only one list. The `defaultdict(list)` of the lesson on the standard library makes the same move on every read of a missing key. `setdefault` makes it only on the line where you ask, so a later look at a decade that is not there adds nothing.

The keys are numbers on purpose. `sorted(shelves)` then puts 860 before 1900. Had the keys been the texts `"860s"` and `"1900s"`, the order would be by characters, and `"1"` comes before `"8"`. Keep a value in the type that sorts and counts correctly, and add the `s` only where the line is printed.

JSON has a say in this. In JSON, the names in braces are always strings, so `json.dumps` writes the key 1910 as `"1910"`. A program that reads the file back gets strings and must call `int` again. Data that leaves a program takes the types of the format, not of Python.

A failure deep inside shows the stack you built. A row with the year `19xx` stops the program with a traceback of four blocks: `<module>`, `main`, `group` and `decade`, ending in `ValueError: invalid literal for int() with base 10: '19xx'`. Three functions were ended by one bad cell, as the lesson on exceptions described. The report names the cell. It cannot say which row it was in, because `decade` was never told.

The guard on the last two lines lets the file be used in two ways. `python3 decades.py books.csv` runs `main`. `python3 -c 'import decades; print(decades.decade("868"))'` prints 860 and runs no `main`, so each function can be tried from outside.

## exercise
In `~/code/python`, save this table as `books.csv`. If an earlier lesson left a file of that name, replace its content:

```text
title,year
Kokoro,1914
Snow Country,1948
Botchan,1906
Rashomon,1915
No Longer Human,1948
```

Build `decades.py` in four pieces. After each piece, put a trial `print` at the bottom, run `python3 decades.py`, and take the trial line out again.

1. Piece 1. Write `decade(year)`: it takes the year as text and returns the decade as a number. Predict the answers for `"1914"`, `"1906"`, `"2000"` and `"868"`, then print all four.
2. Piece 2. At the top, import `csv`. Write `read_books(path)`: it opens the path with `newline=""` and returns `list(csv.DictReader(f))`. Try it with `print(read_books("books.csv"))`. What type is each year?
3. Piece 3. Write `group(books)`: it starts with an empty dictionary, files each book's title under its decade with `setdefault`, and returns the dictionary. Try it with `print(group(read_books("books.csv")))`.
4. Piece 4. Import `argparse`, `json`, and `Path` from `pathlib`. Write `main()`: a parser with a positional argument `path` and an option `--out`; then the groups, printed in sorted order, one decade a line with the titles joined by `", "`; then, if `--out` was given, the groups written to that path as JSON, and a line that says `wrote` and the path. End the file with the two guard lines. Run `python3 decades.py books.csv --out decades.json`, then `cat decades.json`.
5. Predict the last line of each: `python3 decades.py nope.csv`, and `python3 decades.py` with nothing after it. Which one is a traceback, and why not both?
6. Predict, then change one thing: run `printf 'Old Scroll,868\n' >> books.csv` and run the program. On which line does the new book print? Where would it print if the keys were texts such as `"860s"`?

```hint
decade is one line: int first, then // 10 * 10. In group, work out
d = decade(book["year"]) and then use the setdefault line from the
example with book["title"]. In main, loop over sorted(shelves) and
print f"{d}s" and the joined list. args.out is None when the option
was not given, and None counts as false in an if.
```

```answer
1. 1910 1900 2000 860

2. Each row is a dictionary, and each year is a string: '1914'.

3. {1910: ['Kokoro', 'Rashomon'], 1940: ['Snow Country',
   'No Longer Human'], 1900: ['Botchan']}   (one line on the screen)

   The decades stand in the order they were first seen.

4. decades.py:

   import argparse
   import csv
   import json
   from pathlib import Path


   def decade(year):
       return int(year) // 10 * 10


   def read_books(path):
       with open(path, newline="") as f:
           return list(csv.DictReader(f))


   def group(books):
       shelves = {}
       for book in books:
           d = decade(book["year"])
           shelves.setdefault(d, []).append(book["title"])
       return shelves


   def main():
       parser = argparse.ArgumentParser(description="Books by decade.")
       parser.add_argument("path", help="a CSV file: title,year")
       parser.add_argument("--out", help="also save as JSON")
       args = parser.parse_args()

       shelves = group(read_books(args.path))
       for d in sorted(shelves):
           print(f"{d}s", ", ".join(shelves[d]))
       if args.out:
           Path(args.out).write_text(json.dumps(shelves) + "\n")
           print("wrote", args.out)


   if __name__ == "__main__":
       main()

   1900s Botchan
   1910s Kokoro, Rashomon
   1940s Snow Country, No Longer Human
   wrote decades.json

   decades.json is one line. The keys have become strings, and the
   order is the order of first sight, because only the printing
   loop sorted:

   {"1910": ["Kokoro", "Rashomon"], "1940": ["Snow Country",
   "No Longer Human"], "1900": ["Botchan"]}

5. FileNotFoundError: [Errno 2] No such file or directory: 'nope.csv'

   decades.py: error: the following arguments are required: path

   The first is a traceback: the line was well formed, and the
   failure came later, from open, inside read_books. The second is
   a usage message from argparse, which refuses the line before
   any of your functions run. A later lesson shows how to turn the
   first into a short message too.

6. On the first line: 860s Old Scroll. The keys are numbers, and
   860 is less than 1900. As texts, "860s" would sort last, after
   "1940s", because "8" comes after "1".
```

## quiz
```quiz
q: In Python, `shelves = {}` and then `shelves.get("a", []).append("x")`. What does `shelves` hold afterwards, and which method would have kept the "x"?
a: It is still empty. `get` hands back the empty list that was offered but does not store it, so the "x" goes into a list nothing points at. `shelves.setdefault("a", [])` stores the list under the key first and returns that same list.
```

```quiz
q: A Python program reads years from a CSV file and computes `year // 10 * 10`. It stops with a TypeError. Why, and what is the repair?
a: Every cell of a CSV file arrives as a string, and `//` cannot divide text. Convert first: `int(year) // 10 * 10`.
```

```quiz
q: A Python dictionary has the keys 860, 1900 and 1910 as numbers. In which order does `sorted` give them, and what changes if the keys are the strings "860", "1900" and "1910"?
a: As numbers: 860, 1900, 1910. As strings they are compared character by character, so "1900" and "1910" come first and "860" last, because "1" comes before "8".
```

```quiz
q: In Python, `json.dumps({1910: ["Kokoro"]})` gives `{"1910": ["Kokoro"]}`. What happened to the key, and what does a program that reads the text back have to do?
a: JSON allows only strings as the names in braces, so the number was written as the text "1910". After `json.loads` the key is a string, and the program must call `int` on it to get the number back.
```

```quiz
q: A program is built from three functions that each take a value and return one: text to a list of rows, rows to groups, groups to printed lines. The output is wrong. How do the functions help you find the bug?
a: Print the value between two steps and compare it with the shape you planned. The bug is in the function that was given a good value and returned a bad one. Each function can also be called alone with a small input.
```

```quiz
q: What does Python's `" - ".join(["a", "b", "c"])` give, and why is `join` called on the string and not on the list?
a: `a - b - c`. `join` is a method of the text that goes between the parts; the list is its argument. The parts must all be strings.
```

## mistakes
- Grouping with `shelves.get(d, []).append(title)`. Nothing fails, and the dictionary stays empty, because `get` does not store the list. Use `setdefault`.
- Opening the CSV file without `newline=""`. The `csv` module then cannot handle a line break inside a cell. Always pass it for CSV.
- Putting the printing loop inside the reading loop. Every decade is printed again for every row. Finish the grouping, then print.
- Handing the dictionary straight to `write_text`. It stops with a TypeError, because a file holds text. Turn the data into text with `json.dumps` first.
- Making the decade a string too early. Text sorts by characters and cannot be counted with. Keep the number, and add the `s` in the `print`.

## recap
- Plan a program as the shapes its data passes through, and write one function for each step from shape to shape.
- A dictionary of lists groups things; `setdefault(key, [])` returns the list that is in the dictionary, making it on first use.
- Cells of a CSV file are text, and JSON names are text: convert at the edges, and keep real types in between.
- Functions that return and a `main` under the `__name__` guard let each piece be tried alone.

## next
Next: how the work of a program grows when its input grows, which decides whether a program that is quick on five books is still quick on five million.
