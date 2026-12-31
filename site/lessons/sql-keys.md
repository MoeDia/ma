---
id: sql-keys
title: Keys and the rules a table keeps
part: programming
order: 860
minutes: 28
needs: [sql-tables-types]
---
## idea
A type refuses `'many'` as a number of pages. It does not refuse a book from the year -5, a book with no title, or the same book entered twice. Those rows have the right types and still make no sense. And once a row is in a table twice, nothing can tell the two apart: an UPDATE meant for one changes both.

You could test for all that in the Python program that writes the rows. But then every program that ever writes to the table must repeat the tests, and psql skips them. The rule belongs where the data is.

```term constraint
a rule written in CREATE TABLE. The server checks it on every INSERT and UPDATE, for every program, and refuses the change that breaks it with an ERROR that names the rule.
```

Three simple ones stand after a column's type. `NOT NULL` refuses a missing value. `UNIQUE` refuses a value the column already holds. `CHECK (year > 0)` refuses a row for which the test is false.

```term primary key
the column that names each row of a table: `id int PRIMARY KEY`. It is NOT NULL and UNIQUE together, so every row has a name and no two rows share one. It does for a table what a key does for a dictionary.
```

A good key is a number that means nothing. A title or a name can change or repeat; a number that only names the row never needs to.

```term foreign key
a column whose value must be a key that is present in another table: `author_id int REFERENCES authors (id)`. The row points at a row of the other table.
```

A foreign key binds both tables. A book cannot point at an author who is not there, and an author cannot be removed while a book still points at them.

Three-valued logic decides the edge cases. A constraint refuses only what is known to be wrong. A NULL year makes `year > 0` unknown, not false, so CHECK lets it pass. A NULL foreign key points nowhere and breaks nothing. Where a missing value is not acceptable, say `NOT NULL` as well.

## example
Two tables: authors, and books that point at their author by number. In `~/code/sql`, save this as `authors.sql`:

```sql
DROP TABLE IF EXISTS books, authors;
CREATE TABLE authors (
  id   int PRIMARY KEY,
  name text NOT NULL UNIQUE
);
CREATE TABLE books (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  year      int CHECK (year > 0),
  author_id int REFERENCES authors (id)
);
INSERT INTO authors VALUES (1, 'Natsume Soseki'), (2, 'Osamu Dazai');
INSERT INTO books VALUES
  (1, 'Kokoro', 1914, 1),
  (2, 'Botchan', 1906, 1),
  (3, 'No Longer Human', 1948, 2);
SELECT * FROM books;
```

```bash
cd ~/code/sql
psql -q -f authors.sql
```

```output
 id |      title      | year | author_id
----+-----------------+------+-----------
  1 | Kokoro          | 1914 |         1
  2 | Botchan         | 1906 |         1
  3 | No Longer Human | 1948 |         2
(3 rows)
```

If no table `authors` existed yet, a NOTICE says so first. The author's name is not in `books`. Each book carries the number of its author, and the name is written once, in `authors`. `authors` is made first, because `books` refers to it, and dropped last: one `DROP TABLE` that names both takes care of the order.

Now try to break the rules. Type `psql`, and guess before each statement whether it is accepted:

```sql
INSERT INTO books VALUES (3, 'Rashomon', 1915, 2);
INSERT INTO books VALUES (4, 'Ghost', 1950, 9);
```

Both are refused. The long lines are folded here:

```output
ERROR:  duplicate key value violates unique constraint "books_pkey"
DETAIL:  Key (id)=(3) already exists.
ERROR:  insert or update on table "books" violates foreign key
        constraint "books_author_id_fkey"
DETAIL:  Key (author_id)=(9) is not present in table "authors".
```

Every ERROR names the constraint, and the DETAIL names the value. The server made those names itself, from the table, the column where there is one, and the kind of rule: `pkey`, `fkey`, `check`, or `key` for UNIQUE.

The case that surprises is one that goes in:

```sql
INSERT INTO books VALUES (4, 'Undated', NULL, NULL);
```

```output
INSERT 0 1
```

No year and no author, and both rules let it pass. `NULL > 0` is unknown, and CHECK refuses only false. A NULL `author_id` claims no author, so there is nothing to look up in `authors`.

## deeper
A UNIQUE rule sounds expensive. Before every INSERT the server must know whether the value is already there, and a table may hold a million rows. It does not read them. In psql, `\d books` shows what it built when the table was made:

```output
                 Table "public.books"
  Column   |  Type   | Collation | Nullable | Default
-----------+---------+-----------+----------+---------
 id        | integer |           | not null |
 title     | text    |           | not null |
 year      | integer |           |          |
 author_id | integer |           |          |
Indexes:
    "books_pkey" PRIMARY KEY, btree (id)
Check constraints:
    "books_year_check" CHECK (year > 0)
Foreign-key constraints:
    "books_author_id_fkey" FOREIGN KEY (author_id) REFERENCES authors(id)
```

An index is a second structure beside the table: the values of one column kept in order, each with the place of its row. `btree` says it is a tree. Looking a value up in it takes about log n steps, as binary search does in a sorted list, so the check costs almost nothing at any size. Every PRIMARY KEY and every UNIQUE column gets such an index.

The foreign key uses the same index from the other side:

```picture
 books                                   authors
 id  title            author_id          id  name
 1   Kokoro               1 ------+----> 1   Natsume Soseki
 2   Botchan              1 ------+
 3   No Longer Human      2 -----------> 2   Osamu Dazai
 4   Ghost                9 -----> ?     no row 9: INSERT refused

 DELETE FROM authors WHERE id = 1;       two arrows end here: refused
```

To accept a book, the server looks its `author_id` up in the index of `authors`. That is why REFERENCES must name a PRIMARY KEY or UNIQUE column: only there is a value certain to mean one row, with an index to find it. To remove an author, the server asks the opposite question: does any row of `books` still hold this number?

So the arrows can never dangle. Whatever a program does, and in whatever order, each `author_id` in `books` is NULL or leads to exactly one author. You can build on that without testing for it.

Typing the id numbers yourself is for learning. A later lesson lets the server hand out the next number.

## exercise
Work in `~/code/sql`.

1. Copy the file with `cp authors.sql keys.sql`. Above the SELECT, insert a book whose author does not exist: `(4, 'Ghost', 1950, 9)`. Change the last line to `SELECT count(*) FROM books;`, which counts the rows. Predict the count, then run `psql -q -f keys.sql`. Which rule refused Ghost?
2. Predict, then change one thing: add `DELETE FROM authors WHERE id = 1;` above the count and run it again. Is Soseki gone? Is the count different?
3. In psql, predict for each statement whether it is accepted, and which constraint speaks if not:

```sql
INSERT INTO books VALUES (5, 'Early', -5, 1);
INSERT INTO books VALUES (5, 'Early', NULL, 1);
INSERT INTO authors VALUES (3, 'Osamu Dazai');
UPDATE books SET id = 1 WHERE id = 2;
```

4. Which two words, added to one line of `authors.sql`, make a book without an author impossible?

```hint
The name of a constraint ends in the kind of rule: pkey, key,
check, fkey. A CHECK refuses only when its test is false. The
rules are checked on UPDATE as well as on INSERT.
```

```answer
1. The new lines of keys.sql:

   INSERT INTO books VALUES (4, 'Ghost', 1950, 9);
   SELECT count(*) FROM books;

   psql:keys.sql:17: ERROR:  insert or update on table "books"
       violates foreign key constraint "books_author_id_fkey"
   DETAIL:  Key (author_id)=(9) is not present in table "authors".
    count
   -------
        3
   (1 row)

   The foreign key refused it: there is no author 9. The count
   is 3, because a refused row never goes in.

2. Soseki stays, and the count is still 3:

   psql:keys.sql:18: ERROR:  update or delete on table "authors"
       violates foreign key constraint "books_author_id_fkey"
       on table "books"
   DETAIL:  Key (id)=(1) is still referenced from table "books".

   Two books point at author 1. Remove or change them first.

3. The first is refused by books_year_check: -5 > 0 is false.
   The second goes in: with a NULL year the test is unknown.
   The third is refused by authors_name_key, the UNIQUE rule on
   name; the new id 3 does not help. The fourth is refused by
   books_pkey: id 1 already exists, and an UPDATE is checked
   like an INSERT.

4. NOT NULL:

   author_id int NOT NULL REFERENCES authors (id)
```

## quiz
```quiz
q: A PostgreSQL column is declared `year int CHECK (year > 0)`. Is a row with a NULL year refused? Why?
a: No, it goes in. With a NULL year the test `year > 0` is unknown, and a CHECK refuses a row only when its test is false. To refuse a missing year as well, add NOT NULL.
```

```quiz
q: In SQL, which two rules does PRIMARY KEY combine, and what would go wrong in a table without one?
a: NOT NULL and UNIQUE: every row has a key, and no two rows share it. Without one, the same row can be stored twice, and then no WHERE can pick one of the two: an UPDATE or DELETE meant for one hits both.
```

```quiz
q: A table books has `author_id int REFERENCES authors (id)`. Name the two different changes that the server now refuses.
a: In books: an INSERT or UPDATE that sets author_id to a number that is no id in authors. In authors: a DELETE, or a change of id, for an author that a row of books still points at.
```

```quiz
q: A table holds a million rows and has a PRIMARY KEY. How does PostgreSQL check a new key against all of them without reading them?
a: For a primary key it keeps an index: the key values in a sorted tree, each with the place of its row. A lookup there takes about log n steps, like binary search, so the check is fast at any size.
```

```quiz
q: A Python program tests `if year > 0` before it inserts a row. Why is `CHECK (year > 0)` in the table the better place for the rule?
a: The table's rule is checked by the server for every INSERT and UPDATE, whoever sends it: any program, or a person in psql. A test in one program protects only what goes through that program, and can be forgotten in the next.
```

```quiz
q: Why is a number that means nothing a better primary key for a table of authors than the author's name?
a: A key must never change and never repeat, because other tables point at it. A name can be corrected, and two people can share one. A number that only names the row has no reason to change.
```

## mistakes
- `DROP TABLE authors` while `books` points at it. The server refuses, because a constraint depends on that table. Drop `books` first, or both in one statement: `DROP TABLE books, authors;`.
- Making the tables in the wrong order. `books` with REFERENCES before `authors` exists fails with `relation "authors" does not exist`. Make the table that is pointed at first.
- REFERENCES to a column that is no key. It is refused with `there is no unique constraint matching given keys`. Point at a PRIMARY KEY or UNIQUE column.
- No NOT NULL on a foreign key. A book with no author is allowed, because NULL points nowhere and breaks no rule. Add NOT NULL when every row must point at something.
- Reading only the last answer of a file. psql goes on after an ERROR, so the table may lack the rows that were refused. Read every ERROR line first.

## recap
- A constraint is a rule in the table, checked by the server on every INSERT and UPDATE from any program.
- A primary key names each row: never NULL, never twice. The server keeps a sorted index to check it fast.
- A foreign key must match a key in the other table, and that key cannot be removed while rows point at it.
- Constraints refuse what is false. NULL makes a test unknown and passes, unless NOT NULL forbids it.
- The ERROR names the constraint and the DETAIL names the value: read both.

## next
Next: how to decide which tables to make at all, so that each fact is written in one place.
