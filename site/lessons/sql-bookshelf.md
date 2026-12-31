---
id: sql-bookshelf
title: "The bookshelf: your books, your schema"
part: programming
order: 940
minutes: 30
needs: [sql-psycopg]
---
## idea
Every table so far went into one heap. `\dt` lists a dozen of them, and `books` alone was dropped and made again by half the files in `~/code/sql`. That is right for practice. Now you build tables that stay: a shelf of your own books, which later lessons read from a web page. They need two things the practice tables did not have: a place where no practice file can reach them, and ids that nobody has to type.

```term schema
a named group of tables inside one database, as a folder is for files. `CREATE SCHEMA shelf;` makes one, and `shelf.books` is the table `books` inside it. Two schemas may each hold a table called `books`.
```

All your tables until now live in a schema called `public`. That is the `public.wallets` you saw in the dump.

```term search path
the list of schemas the server tries, in order, when a table is named without a schema. On this PC it is `"$user", public`: first a schema with your own name, which does not exist, then `public`.
```

So a bare `books` means `public.books`, and the shelf's table must be written `shelf.books`.

The ids are the second problem. A program could work out the next id as the largest one plus 1. Two programs doing that at the same moment both get the same number, because neither sees the row the other has not committed yet.

```term identity column
`id int GENERATED ALWAYS AS IDENTITY`: a column the server fills by itself from a counter it keeps for the table: 1, 2, 3. An INSERT leaves the column out.
```

```term RETURNING
`INSERT ... RETURNING id`: the statement answers as a SELECT would, with the named columns of the rows it made. It is how a program learns the id a new row was given. UPDATE and DELETE take it too.
```

The counter only moves forward, and no transaction can take it back. A number drawn by a statement that fails is not handed out again, so ids have gaps. That is harmless: a key only names its row.

## example
Type `psql`. A schema, one table in it, and two books. The INSERT names no id:

```sql
DROP SCHEMA IF EXISTS shelf CASCADE;
CREATE SCHEMA shelf;
CREATE TABLE shelf.books (
  id    int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  title text NOT NULL,
  pages int NOT NULL CHECK (pages > 0)
);
INSERT INTO shelf.books (title, pages)
VALUES ('Kokoro', 248), ('The Tale of Genji', 970)
RETURNING id, title;
```

```output
 id |       title
----+-------------------
  1 | Kokoro
  2 | The Tale of Genji
(2 rows)

INSERT 0 2
```

On the first run a NOTICE says that there is no schema to drop. The server numbered the rows, and RETURNING showed the numbers. Now a book with a mistake, 0 pages, and then the same book put right. Guess the id it gets:

```sql
INSERT INTO shelf.books (title, pages) VALUES ('Botchan', 0);
INSERT INTO shelf.books (title, pages) VALUES ('Botchan', 176)
RETURNING id;
```

The first ERROR line is folded here:

```output
ERROR:  new row for relation "books" violates check constraint
        "books_pages_check"
DETAIL:  Failing row contains (3, Botchan, 0).
 id
----
  4
(1 row)

INSERT 0 1
```

Not 3. The failing row had already drawn number 3, as the DETAIL shows, and a drawn number is never put back. Can you fill the gap by hand?

```sql
INSERT INTO shelf.books (id, title, pages) VALUES (3, 'Rashomon', 32);
```

```output
ERROR:  cannot insert a non-DEFAULT value into column "id"
DETAIL:  Column "id" is an identity column defined as GENERATED ALWAYS.
HINT:  Use OVERRIDING SYSTEM VALUE to override.
```

ALWAYS means what it says: the server alone hands out ids. Last, two tables with one name. Guess the two counts:

```sql
SELECT count(*) FROM books;
SELECT count(*) FROM shelf.books;
SHOW search_path;
```

```output
 count
-------
     6
(1 row)

 count
-------
     3
(1 row)

   search_path
-----------------
 "$user", public
(1 row)
```

The bare name found the six books of the practice file in `public`; your first count differs if `public.books` was left in another state. The full name found the three books of the shelf.

## deeper
Where a name leads:

```picture
 database you
 |
 +-- schema public     everything CREATE TABLE made so far:
 |                     books, authors, loans, wallets, readings ...
 |
 +-- schema shelf      books, and soon authors and reads

 search_path:  "$user", public

 books          no schema given: try "you" (no such schema),
                then public            -->  public.books
 shelf.books    the schema is given: no search  -->  shelf.books
```

A new table with no schema in its name is made in the first schema of the path that exists, which is why everything landed in `public`. In psql, `\dn` lists the schemas and `\dt shelf.*` the tables of one. `\dt` alone follows the path and does not show the shelf.

The counter behind an identity column is an object of its own, a sequence, named after the table and the column. You can look at it:

```sql
SELECT last_value FROM shelf.books_id_seq;
```

```output
 last_value
------------
          4
(1 row)
```

Why is a drawn number not given back after a failure or a ROLLBACK? Think of two connections that insert at the same time. The first draws 5, the second draws 6, then the first rolls back. To hand 5 out again, the server would have to make the second wait until it knew how the first ends. Every writer to the table would stand in a queue behind every other. So the counter stands outside transactions: drawing a number is never undone, writers never wait for each other, and the price is a gap.

RETURNING closes a similar hole. Asking `SELECT max(id)` after an INSERT can give the id of a row that another connection added in between. RETURNING answers from the very rows this statement made. With psycopg it is `conn.execute("INSERT ... RETURNING id", values).fetchone()[0]`.

Because a schema is a unit, it can be handled whole. `pg_dump -n shelf -f shelf-backup.sql` writes a backup of the shelf alone. `DROP SCHEMA shelf CASCADE;` removes the schema and every table in it; without CASCADE the server refuses while the schema holds anything. A file that starts with that line builds the shelf anew and is not one to run every day.

## exercise
Work in `~/code/sql`. The shelf gets its three tables. A row of `reads` says: on this day I had reached this page of this book.

1. Write `bookshelf.sql`. Start with `DROP SCHEMA IF EXISTS shelf CASCADE;` and `CREATE SCHEMA shelf;`. Make `shelf.authors`: an identity `id` as primary key, and a `name` that is NOT NULL and UNIQUE. Make `shelf.books`: an identity `id`, a `title`, an `author_id` that is NOT NULL and points at `shelf.authors`, and `pages` over 0. Make `shelf.reads`: a `book_id` that points at `shelf.books`, a `day` of type date with `DEFAULT current_date`, a `page` over 0, all three NOT NULL, and the pair of book and day as primary key.
2. The data, in this order. Authors: Natsume Soseki, Murasaki Shikibu, Yukio Mishima. Books: Kokoro, 248 pages; The Tale of Genji, 970; The Sound of Waves, 175, each by the author in the same place of the list. Reads: Kokoro at page 40 on 2026-11-01 and at 124 on 2026-11-02; The Tale of Genji at 97 on 2026-11-02. End with a query: each book's title and how far it is read in percent, sorted by title. Predict the three rows, then run `psql -q -f bookshelf.sql`.
3. Write `progress.py`. Put a query in a string in three quotes, which may span lines: title, author's name and percent of every book, by title. Print lines like `Kokoro, Natsume Soseki: 50 %`, or `not started` for a book with no reads. Run it with `uv run --with "psycopg[binary]" progress.py`.
4. Today you reach page 150 of Kokoro. In psql, insert the read without typing an id or a date. Predict what `progress.py` prints for Kokoro. Then you read on to page 160: predict what the same INSERT with 160 answers, and repair it.
5. Predict the id, then add Botchan, 176 pages, by Natsume Soseki, with the author's id found by a subquery and `RETURNING id`.
6. Predict the id at the end: `BEGIN;`, insert a book with `RETURNING id`, `ROLLBACK;`, then insert the same book again.
7. Run `psql -q -f bookshelf.sql` once more. The shelf is back to its three books, the state later lessons start from. Your own books can go in after that.

```hint
The ids are handed out in the order the rows go in, from 1. The
progress is max(r.page) * 100 / b.pages, and a book with no
reads needs a LEFT JOIN to stay in the answer. A subquery in
brackets may stand where a value is expected. One book has one
row of reads for each day.
```

```answer
1 and 2. bookshelf.sql:

DROP SCHEMA IF EXISTS shelf CASCADE;
CREATE SCHEMA shelf;
CREATE TABLE shelf.authors (
  id   int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL UNIQUE
);
CREATE TABLE shelf.books (
  id        int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  title     text NOT NULL,
  author_id int NOT NULL REFERENCES shelf.authors (id),
  pages     int NOT NULL CHECK (pages > 0)
);
CREATE TABLE shelf.reads (
  book_id int NOT NULL REFERENCES shelf.books (id),
  day     date NOT NULL DEFAULT current_date,
  page    int NOT NULL CHECK (page > 0),
  PRIMARY KEY (book_id, day)
);
INSERT INTO shelf.authors (name) VALUES
  ('Natsume Soseki'), ('Murasaki Shikibu'), ('Yukio Mishima');
INSERT INTO shelf.books (title, author_id, pages) VALUES
  ('Kokoro', 1, 248),
  ('The Tale of Genji', 2, 970),
  ('The Sound of Waves', 3, 175);
INSERT INTO shelf.reads VALUES
  (1, '2026-11-01', 40),
  (1, '2026-11-02', 124),
  (2, '2026-11-02', 97);
SELECT b.title, max(r.page) * 100 / b.pages AS percent
FROM shelf.books b
LEFT JOIN shelf.reads r ON r.book_id = b.id
GROUP BY b.id
ORDER BY b.title;

       title        | percent
--------------------+---------
 Kokoro             |      50
 The Sound of Waves |
 The Tale of Genji  |      10
(3 rows)

A NOTICE first lists what the DROP removed. The schema is new,
so the counters start at 1 and the ids 1, 2, 3 can be relied
on here. The highest page of Kokoro is 124, and 124 * 100 / 248
is 50. Two whole numbers divide to a whole number: 9700 / 970
is 10. The Sound of Waves has no read, so LEFT JOIN gives it
one row of NULLs, and max of nothing is NULL.

3. progress.py:

import psycopg

query = """
SELECT b.title, a.name, max(r.page) * 100 / b.pages
FROM shelf.books b
JOIN shelf.authors a ON a.id = b.author_id
LEFT JOIN shelf.reads r ON r.book_id = b.id
GROUP BY b.id, a.id
ORDER BY b.title
"""

with psycopg.connect("host=/tmp") as conn:
    for title, author, percent in conn.execute(query):
        if percent is None:
            print(f"{title}, {author}: not started")
        else:
            print(f"{title}, {author}: {percent} %")

Kokoro, Natsume Soseki: 50 %
The Sound of Waves, Yukio Mishima: not started
The Tale of Genji, Murasaki Shikibu: 10 %

Grouping by the two primary keys lets the list use the title,
the pages and the name. NULL arrives in Python as None.

4. INSERT INTO shelf.reads (book_id, page)
   VALUES ((SELECT id FROM shelf.books WHERE title = 'Kokoro'),
           150);

   day takes its default, today. progress.py now prints
   Kokoro, Natsume Soseki: 60 %, since 15000 / 248 is 60 and a
   bit. The second INSERT is refused: duplicate key value
   violates unique constraint "reads_pkey". One book has one
   row a day, so change today's row:

   UPDATE shelf.reads SET page = 160
   WHERE book_id = (SELECT id FROM shelf.books
                    WHERE title = 'Kokoro')
     AND day = current_date;

5. INSERT INTO shelf.books (title, author_id, pages)
   VALUES ('Botchan',
           (SELECT id FROM shelf.authors
            WHERE name = 'Natsume Soseki'),
           176)
   RETURNING id;

   It answers 4: three books were there.

6. 6. The insert inside the transaction drew 5 and showed it.
   ROLLBACK removed the row and not the draw, so the next
   insert drew 6. The shelf now has no book 5.
```

## quiz
```quiz
q: A PostgreSQL database holds a table `books` in the schema public and another `books` in a schema shelf. Which one does `SELECT * FROM books;` read, and how do you read the other?
a: public.books. A name with no schema is looked up along the search path, which on this PC is a schema with your own name, then public. The other table is read by its full name, `shelf.books`.
```

```quiz
q: Why let the server hand out ids with an identity column, when a program could use the largest id plus 1?
a: Two programs that insert at the same moment would both read the same largest id and choose the same next one, since neither sees the other's uncommitted row. The server's counter gives each caller a different number, whatever else is going on.
```

```quiz
q: An identity column has handed out 1 and 2. An INSERT fails a CHECK, and the next INSERT works. Which id does the new row get, and why does the gap do no harm?
a: 4. The failed INSERT had already drawn 3, and a drawn number is never given back, not after an error and not after a ROLLBACK. A key only has to name its row and be different from all others; nothing counts on the numbers being without gaps.
```

```quiz
q: In PostgreSQL, what does `INSERT INTO shelf.books (title, pages) VALUES ('Kokoro', 248) RETURNING id;` answer with, and why is that safer than `SELECT max(id)` afterwards?
a: It answers like a SELECT, with the id of the row this statement made. A `SELECT max(id)` afterwards is a second question, and another connection may have inserted a row in between, so it can name somebody else's row.
```

```quiz
q: A book has 9 pages and you reached page 7. What does `7 * 100 / 9` give in PostgreSQL, and how would you get one decimal place?
a: 77. Both numbers are whole, so the division gives a whole number and drops the rest. With a decimal number in the sum, `7 * 100.0 / 9`, the result is 77.77..., and `round(7 * 100.0 / 9, 1)` gives 77.8.
```

```quiz
q: A query joins books to their reads with LEFT JOIN, groups by the book and shows `max(r.page)`. What does a book with no reads show, and what does psycopg hand to Python for it?
a: An empty cell: NULL. LEFT JOIN keeps the book as one row with NULL in the columns of reads, and max over no values is NULL. psycopg hands it over as None, so the program must test `is None` before it prints a percent.
```

## mistakes
- Writing `books` for `shelf.books`. The query runs, on the practice table in `public`, and the answer is about other books. Write the schema every time.
- Giving an id in the INSERT. The server answers `cannot insert a non-DEFAULT value into column "id"`. Leave the column out and name the others.
- Counting on ids without gaps, or on a row having a certain id. A failed INSERT uses a number up. Look the row up by what you know, as in `(SELECT id FROM shelf.books WHERE title = 'Kokoro')`, or take the id from RETURNING.
- A plain JOIN to `shelf.reads`. A book with no reads has no partner and drops out of the list. LEFT JOIN keeps it.
- Running `bookshelf.sql` to add a book. It begins with DROP SCHEMA and builds the shelf from nothing, so every read you added since is gone. Add rows with INSERT, and keep a dump made with `pg_dump -n shelf`.

## recap
- A schema is a named group of tables in a database; `shelf.books` and `public.books` are different tables.
- A name without a schema is looked up along the search path, here `public`.
- An identity column takes its number from a counter the server keeps, so two writers never get the same id; an INSERT leaves the column out.
- The counter is never taken back, not even by ROLLBACK, so gaps are normal.
- RETURNING makes a change answer with the rows it touched, such as the new id.

## next
Next: a project that builds a small reading log and adds up the minutes by author, with keys, a CHECK, transactions and GROUP BY working together.
