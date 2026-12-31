---
id: sql-psycopg
title: "psycopg 3: PostgreSQL from Python, safely"
part: programming
order: 930
minutes: 28
needs: [sql-backups]
---
## idea
psql is a tool for a person: you type, it draws a table. A program needs the same conversation without the drawing. It wants to send a statement and get the rows back as Python values. Starting psql from Python and picking its text apart would be slow and fragile. A library can do what psql does, and speak to the server directly.

```term socket
a two-way channel between two running programs. The PostgreSQL server waits at one whose name is the file `/tmp/.s.PGSQL.5432`. psql connects to it, and so does psycopg.
```

```term psycopg
the Python library that talks to PostgreSQL. Version 3 is imported as `psycopg`. It is a client, as psql is: it holds no data, and every answer comes from the server.
```

psycopg is not part of Python, so uv fetches it.

```term uv run --with
`uv run --with package file.py` runs a Python file with that package at hand. The first run downloads the package, which needs the internet once. Later runs use the copy that uv keeps, apart from the PC's own Python.
```

`psycopg.connect("host=/tmp")` opens a connection to your own database, as plain `psql` does. `host=/tmp` names the folder of the socket file. `conn.execute(...)` sends one statement. For a SELECT it gives back something to loop over, and each row is a tuple: its values in the order of the list.

Sooner or later a statement needs a value that comes from outside: a title someone typed. Building the statement with an f-string is the mistake this lesson is about, because the typed text becomes part of the SQL.

```term placeholder
`%s` in the text of a statement: a mark for "a value belongs here". The values follow as a tuple, one for each mark: `conn.execute("... WHERE pages > %s", (200,))`.
```

```term SQL injection
text from outside that is pasted into a statement and changes what the statement means. The server cannot tell which part of the text the programmer wrote.
```

With placeholders, psycopg sends the statement and the values apart. The server fixes what the statement means before it looks at any value, so a value can never become SQL.

The `with` block is one transaction: left without an error it ends in COMMIT, and left by an exception it ends in ROLLBACK.

## example
A table of books you want, filled and asked from Python. In `~/code/sql`, save this as `long.py`:

```python
import psycopg

books = [("Kokoro", 248), ("Snow Country", 175)]

with psycopg.connect("host=/tmp") as conn:
    conn.execute("DROP TABLE IF EXISTS wishlist")
    conn.execute(
        "CREATE TABLE wishlist (title text PRIMARY KEY, pages int)"
    )
    for title, pages in books:
        conn.execute(
            "INSERT INTO wishlist VALUES (%s, %s)", (title, pages)
        )
    rows = conn.execute(
        "SELECT title, pages FROM wishlist WHERE pages > %s", (200,)
    )
    for title, pages in rows:
        print(title, pages)
```

If psql cannot connect, start the server first with `sudo sv up postgresql18`. Then:

```bash
cd ~/code/sql
uv run --with "psycopg[binary]" long.py
```

```output
Kokoro 248
```

`[binary]` asks for psycopg together with its ready-made helper library, so nothing has to be compiled. The statements are the SQL you know, without the semicolon. Each INSERT has two marks and gets a tuple of two values. `(200,)` is a tuple of one value; the comma makes it one. The loop unpacks each row into `title` and `pages`, and `pages` arrives as a Python int. When the block ended without an error, psycopg sent COMMIT, so `psql -c "SELECT * FROM wishlist"` shows both books.

Now the case that surprises. A search by title, where the title stands for text that someone typed into a form. Nobody has a book with this strange title, so guess what each of the two searches finds. Save it as `search.py`:

```python
import psycopg

wanted = "x' OR 'x' = 'x"

with psycopg.connect("host=/tmp") as conn:
    glued = f"SELECT title FROM wishlist WHERE title = '{wanted}'"
    print(glued)
    print(conn.execute(glued).fetchall())
    safe = "SELECT title FROM wishlist WHERE title = %s"
    print(conn.execute(safe, (wanted,)).fetchall())
```

```bash
uv run --with "psycopg[binary]" search.py
```

```output
SELECT title FROM wishlist WHERE title = 'x' OR 'x' = 'x'
[('Kokoro',), ('Snow Country',)]
[]
```

`fetchall()` gives all rows at once, as a list of tuples. The first line shows what the f-string made. The quote inside the value closed the text early, and the rest was read as SQL: `OR 'x' = 'x'` is true for every row, so the search found every book. Had the statement been a DELETE, every row would be gone. The second search sent the same value through a placeholder. There it is one title, quotes and all, compared with each row's title. No book is called that, and the list is empty.

## deeper
What travels through the socket in the two cases:

```picture
 f-string: one message, glued in Python before it is sent

   SELECT title FROM wishlist WHERE title = 'x' OR 'x' = 'x'
   the server reads all of it as SQL

 placeholder: two parts, kept apart all the way

   1  SELECT title FROM wishlist WHERE title = $1
      the server checks the words and names, and fixes
      what the statement means
   2  $1 = x' OR 'x' = 'x
      a value for the hole; it is never read as SQL
```

psycopg turns each `%s` into a numbered hole, `$1`, `$2`, and sends the values in a separate part of the message. You can see the statement as the server received it by asking for something a value cannot be. Replace the lines inside the `with` block of `search.py` by one, `conn.execute("SELECT count(*) FROM %s", ("wishlist",))`, and run it. The traceback ends:

```output
psycopg.errors.SyntaxError: syntax error at or near "$1"
LINE 1: SELECT count(*) FROM $1
                             ^
```

The server quotes its own copy of the statement, and the hole is still a hole. This is also the limit of placeholders. The server checks the names and decides its plan before any value arrives, so a table or column name cannot be a value. Names are written into the text, and never taken from what a user typed.

Values are converted both ways by their type. Asked for `count(*), current_date, 0.1 + 0.2, NULL` from the table of two books, psycopg handed back `(2, datetime.date(2026, 12, 31), Decimal('0.3'), None)`: an int, the day's date as a date object, an exact decimal, and `None` for NULL. On the way in, a Python `None` becomes NULL and a `date` becomes a date. You never write quotes around a placeholder; the type says what the value is.

A connection is not in the mode psql is in. psycopg sends BEGIN by itself before the first statement, and nothing is kept until COMMIT. The `with` block commits at its end, or rolls back when an exception leaves it, the way `with open(...)` closes a file either way. So a block is all or nothing. An error in its fifth statement undoes the first four, a `DROP TABLE` included.

Why `host=/tmp`? The package brings its own copy of the client library, built to look for the socket in another folder, `/var/run/postgresql`. Void's server puts it in `/tmp`, and psql knows that. psycopg has to be told.

## exercise
Work in `~/code/sql`. Neovim may mark the first line with `Import "psycopg" could not be resolved`: uv brings the package only when the file runs.

1. Write `wishlist.py`. It makes the table `wishlist` anew, as `long.py` does, and puts in three books with placeholders: Kokoro, 248 pages; Musashi, 970; Hokusai's Fuji, 102. It prints the number of books, then every book over 200 pages, the longest first, as `title: pages`. Predict the output, then run it with `uv run --with "psycopg[binary]" wishlist.py`.
2. Run `long.py` again, so that the table holds its two books. Predict, then change one thing in `wishlist.py`: build the INSERT with an f-string, `f"INSERT INTO wishlist VALUES ('{title}', {pages})"`. Run it. Which book stops it, and which books does `psql -c "SELECT title FROM wishlist"` show afterwards?
3. Put the placeholders back. Predict, then change the list so that Kokoro is in it twice. Which exception ends the program, and how many books are in the table?
4. Predict the type and value of `row` for `row = conn.execute("SELECT max(pages), min(title) FROM wishlist WHERE pages > %s", (5000,)).fetchone()`.

```hint
The count is one row with one value:
conn.execute("SELECT count(*) FROM wishlist").fetchone()[0].
An exception that leaves the with block rolls back everything
the block did, from its first statement on.
```

```answer
1. wishlist.py:

   import psycopg

   books = [("Kokoro", 248), ("Musashi", 970),
            ("Hokusai's Fuji", 102)]

   with psycopg.connect("host=/tmp") as conn:
       conn.execute("DROP TABLE IF EXISTS wishlist")
       conn.execute(
           "CREATE TABLE wishlist (title text PRIMARY KEY, pages int)"
       )
       for title, pages in books:
           conn.execute(
               "INSERT INTO wishlist VALUES (%s, %s)", (title, pages)
           )
       count = conn.execute(
           "SELECT count(*) FROM wishlist"
       ).fetchone()[0]
       print(count, "books")
       rows = conn.execute(
           "SELECT title, pages FROM wishlist"
           " WHERE pages > %s ORDER BY pages DESC",
           (200,),
       )
       for title, pages in rows:
           print(f"{title}: {pages}")

   3 books
   Musashi: 970
   Kokoro: 248

   The quote in Hokusai's Fuji is no trouble: the title travels
   as a value.

2. Hokusai's Fuji stops it:

   psycopg.errors.SyntaxError: syntax error at or near "s"
   LINE 1: INSERT INTO wishlist VALUES ('Hokusai's Fuji', 102)
                                                 ^

   The quote in the title ended the text after Hokusai. The
   table then shows Kokoro and Snow Country, the two books of
   long.py. The exception left the with block, and the
   ROLLBACK undid all of it: the two INSERTs that had worked,
   the CREATE TABLE and the DROP TABLE.

3. psycopg.errors.UniqueViolation: duplicate key value
   violates unique constraint "wishlist_pkey". The table again
   holds the two books from before the run, for the same
   reason. The server's rules reach Python as exceptions, and
   try and except can catch them.

4. A tuple, (None, None). No book has over 5000 pages, and an
   aggregate with no GROUP BY still answers with one row. Both
   values are NULL, which Python receives as None. fetchone()
   gives None itself only when there is no row at all.
```

## quiz
```quiz
q: A Python program runs `conn.execute("SELECT title FROM books WHERE title = %s", (text,))` with psycopg, and `text` contains a single quote. Why can the quote not change the statement?
a: psycopg sends the statement with a numbered hole and the value in a separate part of the message. The server fixes what the statement means from the text alone, then uses the value only as a value. It is never read as SQL, so a quote in it ends nothing.
```

```quiz
q: A query is built with an f-string: `f"SELECT title FROM books WHERE title = '{wanted}'"`. Someone types `x' OR 'x' = 'x`. What does the server receive, and what comes back?
a: It receives `... WHERE title = 'x' OR 'x' = 'x'`. The typed quote closed the text, and the rest became part of the SQL. The OR is true for every row, so every title comes back. This is SQL injection; a placeholder prevents it.
```

```quiz
q: With psycopg, `conn.execute("SELECT * FROM %s", ("books",))` fails with: syntax error at or near "$1". Why can a placeholder not stand for a table name?
a: The server receives the text with a hole, `$1`, and must check the names and plan the statement before any value arrives. A table name is part of the statement's meaning, not a value. Names are written in the SQL text itself.
```

```quiz
q: Inside `with psycopg.connect(...) as conn:` a program inserts three rows, and the third INSERT raises an exception that is not caught. How many of the rows are in the table afterwards, and why?
a: None. The with block is one transaction: psycopg begins it before the first statement and commits only when the block ends without an error. An exception that leaves the block makes it roll back, so the two rows that worked are undone as well.
```

```quiz
q: A row from PostgreSQL holds a whole number, a text, a date and a NULL. What does psycopg hand to Python for it?
a: A tuple with an int, a str, a `datetime.date` and `None`, in the order of the query's list. psycopg converts each value by its column type, so no text has to be picked apart.
```

```quiz
q: A script calls `conn = psycopg.connect("host=/tmp")` without a with block, runs an INSERT, and ends. The row is not in the table. Why?
a: psycopg starts a transaction before the first statement, and nothing is kept until COMMIT. With no with block and no `conn.commit()`, the connection closes with the transaction open, and the server rolls it back.
```

## mistakes
- Building SQL with an f-string, `+` or `.format`. A quote in the value breaks the statement, and chosen text rewrites it. Every value goes through `%s` and the tuple.
- One value written as `(200)`. That is the number 200 in brackets, and psycopg stops with `TypeError: object of type 'int' has no len()`. A tuple of one needs the comma: `(200,)`.
- `%s` for a table or column name. The server answers `syntax error at or near "$1"`. A placeholder stands for a value only.
- No `with` block and no `conn.commit()`. The program prints the right rows while it runs, and the table is unchanged afterwards, because the open transaction was rolled back.
- Leaving out `host=/tmp`. The error names a socket in `/var/run/postgresql` and says `No such file or directory`: the library looked in the wrong folder.

## recap
- psycopg is a client like psql: it connects to the server's socket, sends statements, and hands rows back as tuples of Python values.
- A value never goes into the SQL text. It goes through `%s` and a tuple, and travels apart from the statement.
- The server fixes the meaning of the statement before it sees the values, which is why injection cannot happen and why a name cannot be a placeholder.
- A `with psycopg.connect(...)` block is one transaction: COMMIT at its end, ROLLBACK when an exception leaves it.
- NULL arrives as `None`, and numbers, text and dates as their Python types.

## next
Next: the bookshelf, a set of tables for your own books that the server numbers by itself, and that later lessons read from a web page.
