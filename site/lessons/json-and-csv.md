---
id: json-and-csv
title: JSON and CSV
part: programming
order: 330
minutes: 26
needs: [files-writing, dictionaries]
---
## idea
A file holds text. Your data is not text: it is lists inside dictionaries, numbers, `True` and `None`. The last lesson ended on that gap. You could invent a form of your own, a title and a year on each line with a space between, and write the code that takes it apart again. Then a title with a space in it breaks your code, and no other program can read your files.

The way out is a form that is agreed, with rules for every awkward case, and with a reader and a writer already in Python. Two such forms are everywhere.

```term JSON
a text form for data with structure: objects in curly braces, lists in square brackets, strings in double quotes, numbers, true, false and null. It looks much like the way Python writes a dictionary.
```

```term CSV
a text form for a table: one row on each line, the cells of a row with commas between them. The first row usually holds the names of the columns.
```

The tools sit in two parts of Python that are fetched by name. `import json` at the top of a file makes the JSON tools usable as `json.` and a name, and `import csv` does the same for CSV.

`json.dumps(value)` gives the JSON text for a value, as a string. `json.loads(text)` reads such a string and builds the value again. Their partners work straight on an open file: `json.dump(value, f)` writes, and `json.load(f)` reads.

`csv.reader(f)` gives each row of an open file as a list of cells. `csv.DictReader(f)` uses the first row as keys and gives each later row as a dictionary. `csv.writer(f).writerow(cells)` writes one row. Open a CSV file with `newline=""`, so that the `csv` tools deal with the ends of lines themselves.

The two forms differ in what they can say. JSON keeps the kinds of values and can nest them to any depth. CSV knows one shape, rows of cells, and one kind of value: every cell is text, even `1914`.

## example
In `~/code/python`, write `shapes.py`. One book goes to JSON text and comes back. Guess what changes on the way:

```python
import json

book = {"title": "Emma", "year": 1815, "read": True,
        "lent": None, "spot": (2, 5)}
text = json.dumps(book)
print(type(text))
print(text)
back = json.loads(text)
print(back)
print(back["year"] + 1)
```

```bash
python3 shapes.py
```

```output
<class 'str'>
{"title": "Emma", "year": 1815, "read": true, "lent": null, "spot": [2, 5]}
{'title': 'Emma', 'year': 1815, 'read': True, 'lent': None, 'spot': [2, 5]}
1816
```

`text` is one string: that is what can go into a file. In it, `True` became `true` and `None` became `null`, which are JSON's own words. `loads` turned them back. The year came back as a number, so 1 could be added. One thing did not come back as it left: the tuple `(2, 5)` is now the list `[2, 5]`. JSON has one kind of row, and Python reads it as a list.

Now CSV, and the reason not to take it apart by hand. Write `cells.py`. `split(",")` cuts a string at every comma:

```python
import csv

line = '"Snow Country, a novel",1948'
print(line.split(","))
for row in csv.reader([line]):
    print(row)
```

```output
['"Snow Country', ' a novel"', '1948']
['Snow Country, a novel', '1948']
```

The row has two cells, and the first holds a comma. CSV's rule for that is to put the cell in double quotes. `split` knows no rules and cut the title in two. `csv.reader` knows them and gave two cells, with the quotes taken off. In both lines 1948 is the string `'1948'`.

## deeper
What survives a trip through JSON, and what does not:

```picture
 Python               JSON text           back in Python
 ------------------   -----------------   ------------------
 dict                 {"a": 1}            dict
 list                 [1, 2]              list
 tuple                [1, 2]              list       (changed)
 str                  "tea"               str
 int, float           7      2.5          int, float
 True, False          true   false        True, False
 None                 null                None
 a key that is 1      "1"                 the key "1" (changed)
 set                  TypeError           -
```

JSON is smaller than Python on purpose, so that every language can read it. It has one kind of row, so tuples come back as lists. The keys of its objects are always strings, so `{1: "a"}` comes back as `{'1': 'a'}`. It has no set, and `json.dumps({1, 2})` stops with `TypeError: Object of type set is not JSON serializable`: turn the set into a sorted list first. What comes back from `loads` is always a new object, equal to the old one where nothing changed, never the same one.

JSON is also strict about spelling. Strings take double quotes only, and no comma may follow the last item. Python's own way of printing a dictionary, with single quotes, is not JSON. That is the reason to let `dumps` write it and never to build the text by hand.

CSV has no kinds at all. A cell that reads `1914` comes back as the string `'1914'`, as with `input`, and you call `int()` yourself. It cannot nest: a cell cannot hold a list. Its rules are about the awkward characters. A cell that holds a comma, a double quote or a newline is wrapped in double quotes, and a quote inside it is written twice. A quoted cell can run over two lines of the file, which is why the `csv` tools must see the ends of lines untouched, and why you pass `newline=""`.

So the choice follows the shape of the data. A table of rows that are all alike, which a spreadsheet program can open as well: CSV. Anything nested, or where numbers must stay numbers: JSON. Both are plain text, so `cat` shows them, and a file written with `json.dump(value, f, indent=2)` is laid out on many lines for a person to read.

## exercise
Work in `~/code/python`.

1. Predict first: what do `json.loads(json.dumps((1, 2)))` and `json.loads(json.dumps({1: "a"}))` give? Check both in one `python3 -c` line that starts with `import json;`.
2. Make a table with `printf 'title,year\nKokoro,1914\nSnow Country,1948\n' > books.csv`. Write `tojson.py`: import `csv` and `json`, open `books.csv` with `newline=""`, read it with `list(csv.DictReader(f))` into `books`, and print `json.dumps(books)`. Predict how the years will look in the output.
3. Predict, then change one thing. Copy the file with `cp tojson.py ints.py`. In `ints.py`, add a loop after the `with` block that turns each book's year into an `int`. What changes in the printed line?
4. Write `library.py`. Make a list `shelf` of two dictionaries, each with a title and a year. Write it to `library.json` with `json.dump` and `indent=2`. Read it back into `again` with `json.load`. Print `again == shelf` and `again is shelf`. Predict both answers, run it, and look at the file with `cat library.json`.
5. Predict what `python3 -c 'import json; print(json.dumps({"tea", "milk"}))'` does, and how to repair it.

```hint
DictReader gives each row as a dictionary whose values are all
strings. In ints.py: for book in books: and then an assignment to
book["year"]. For step 4, each open needs its own with block: "w"
for the dump, no mode for the load.
```

```answer
1. [1, 2] and {'1': 'a'}. JSON has only lists for rows and only
   strings for keys, so the tuple and the number key change kind.

2. tojson.py:

   import csv
   import json

   with open("books.csv", newline="") as f:
       books = list(csv.DictReader(f))
   print(json.dumps(books))

   It prints one line (shown here on two):

   [{"title": "Kokoro", "year": "1914"},
    {"title": "Snow Country", "year": "1948"}]

   The years are in quotes. CSV cells are text, and dumps writes
   a string as a JSON string.

3. ints.py, after the with block, at the left edge:

   for book in books:
       book["year"] = int(book["year"])

   The quotes round the years go: "year": 1914 and "year": 1948.
   They are numbers now, and JSON keeps that.

4. library.py:

   import json

   shelf = [
       {"title": "Kokoro", "year": 1914},
       {"title": "Emma", "year": 1815},
   ]
   with open("library.json", "w") as f:
       json.dump(shelf, f, indent=2)

   with open("library.json") as f:
       again = json.load(f)
   print(again == shelf, again is shelf)

   True False

   The content is equal, and it is a new object built from the
   text. cat shows the list on ten lines, indented by two spaces.

5. It stops with
   TypeError: Object of type set is not JSON serializable
   JSON has no set. Hand over a list: json.dumps(sorted(the_set)).
```

## quiz
```quiz
q: In Python, a dictionary with the pair `"spot": (2, 5)` is written with `json.dumps` and read back with `json.loads`. What is the value of "spot" afterwards, and why?
a: The list [2, 5]. JSON has only one kind of row, written in square brackets, and Python reads it back as a list. That the value was once a tuple is not recorded.
```

```quiz
q: A CSV file has the line `Kokoro,1914`. A Python program reads it with `csv.reader` and adds 1 to the second cell. What happens, and why?
a: It stops with a TypeError, because the cell is the string '1914'. CSV has no kinds of values: every cell is text. Call `int()` on the cell first.
```

```quiz
q: Why is `line.split(",")` the wrong way to take a CSV line apart in Python?
a: A cell may itself hold a comma, and CSV then wraps the cell in double quotes. `split` knows nothing of that rule and cuts inside the cell. `csv.reader` applies the rules and gives the cells as they were meant.
```

```quiz
q: You must save a Python dictionary whose values are lists of numbers, and read it back later with the numbers still numbers. JSON or CSV, and why?
a: JSON. It can nest lists inside a dictionary and it keeps numbers as numbers. CSV holds only flat rows of cells, and every cell comes back as text.
```

```quiz
q: In Python, what is the difference between `json.dumps(value)` and `json.dump(value, f)`?
a: `dumps` returns the JSON text as a string, to print or keep. `dump` writes the text into the open file `f` and returns nothing. In the same way `loads` reads from a string and `load` reads from an open file.
```

```quiz
q: A Python dictionary `{1: "a"}` is saved as JSON and loaded again. Why does `data[1]` then stop with a KeyError?
a: The keys of a JSON object are always strings, so the key 1 was written as "1" and comes back as the string "1". `data["1"]` finds it. Turn keys back with `int()` after loading when numbers are needed.
```

## mistakes
- Writing JSON by hand, or with `print(a_dictionary)`. Single quotes, `True` and `None` are Python's spelling, not JSON's, and `json.loads` refuses them. Let `json.dumps` write it.
- Expecting numbers from CSV. Every cell is a string until you call `int()` or `float()` on it.
- Cutting CSV lines with `split(",")`. It breaks on the first cell that holds a comma. Use `csv.reader` or `csv.DictReader`.
- Opening a CSV file without `newline=""`. Cells that hold a line break can come out wrong. Always pass it, for reading and for writing.
- Expecting tuples, sets and number keys to survive JSON. Tuples return as lists, keys return as strings, and a set is refused. Convert on the way in and on the way out.

## recap
- JSON and CSV are agreed text forms, so data in a file can be read back, by Python or by any other program.
- JSON keeps structure and kinds: `dumps` and `loads` for strings, `dump` and `load` for files.
- CSV is a table of text cells: `csv.reader`, `csv.DictReader` and `csv.writer`, with the file opened with `newline=""`.
- JSON has only lists, string keys and no sets; CSV has only strings.
- Never write or take apart either form by hand: the tools know the rules for quotes and commas.

## next
Next: paths inside a program, so that a script finds its files whichever folder it is run from.
