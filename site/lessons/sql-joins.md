---
id: sql-joins
title: JOIN puts two tables side by side
part: programming
order: 880
minutes: 30
needs: [sql-keys]
---
## idea
Since each fact has one home, the facts of one question live in several tables. The lending project answered "who has Kokoro?" with a number, and the name took a second query. In Python you would write two loops: for each loan, go through the friends and take the one whose id fits. A JOIN is that pair of loops, run by the server inside one query.

```term JOIN
`FROM a JOIN b ON condition`: every pair of one row of a with one row of b for which the condition is true. Each pair is one wide row with the columns of both tables.
```

A JOIN is part of FROM, so it is worked out first. FROM always builds the rows that the rest of the query works on. With one table, those are its rows. With a JOIN, picture every row of the first table set beside every row of the second: four books and three authors make twelve pairs. ON is tested on each pair, and only the pairs where it is true go on. WHERE, the list, ORDER BY and LIMIT then work on those wide rows as on any others.

Both tables may have a column of the same name, such as `id`. A short name after each table tells them apart: with `FROM books b`, the column is `b.id`.

Two things follow from "pairs where ON is true":

- A row with no partner is in no pair, so it is gone from the answer. An author with no book has none. Neither has a book whose `author_id` is NULL, because NULL equals nothing.
- A row with several partners is in several pairs. An author with two books appears twice.

```term LEFT JOIN
a JOIN that keeps every row of the left table, the one written first. A left row with no partner appears once, with NULL in every column of the right table.
```

Join a foreign key to the key it points at. Any other ON is accepted too, and pairs rows that have nothing to do with each other.

## example
Four books and three authors. One author has no book here, and one book has no author. In `~/code/sql`, save this as `join.sql`:

```sql
DROP TABLE IF EXISTS books, authors;
CREATE TABLE authors (id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE books (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  author_id int REFERENCES authors (id)
);
INSERT INTO authors VALUES
  (1, 'Natsume Soseki'), (2, 'Osamu Dazai'), (3, 'Yukio Mishima');
INSERT INTO books VALUES
  (1, 'Kokoro', 1),
  (2, 'Botchan', 1),
  (3, 'No Longer Human', 2),
  (4, 'The Tale of the Bamboo Cutter', NULL);
SELECT b.title, a.name
FROM books b JOIN authors a ON a.id = b.author_id
ORDER BY b.title;
```

Guess the number of rows, then run it:

```bash
cd ~/code/sql
psql -q -f join.sql
```

```output
      title      |      name
-----------------+----------------
 Botchan         | Natsume Soseki
 Kokoro          | Natsume Soseki
 No Longer Human | Osamu Dazai
(3 rows)
```

Three rows from four books and three authors. Soseki appears twice, and Mishima and the tale are missing. To see why, look at all twelve pairs. `CROSS JOIN` gives every pair with no test, and the ON condition can stand in the list as a column. In psql:

```sql
SELECT b.title, b.author_id, a.id, a.name,
       a.id = b.author_id AS fits
FROM books b CROSS JOIN authors a
ORDER BY b.id, a.id;
```

```output
             title             | author_id | id |      name      | fits
-------------------------------+-----------+----+----------------+------
 Kokoro                        |         1 |  1 | Natsume Soseki | t
 Kokoro                        |         1 |  2 | Osamu Dazai    | f
 Kokoro                        |         1 |  3 | Yukio Mishima  | f
 Botchan                       |         1 |  1 | Natsume Soseki | t
 Botchan                       |         1 |  2 | Osamu Dazai    | f
 Botchan                       |         1 |  3 | Yukio Mishima  | f
 No Longer Human               |         2 |  1 | Natsume Soseki | f
 No Longer Human               |         2 |  2 | Osamu Dazai    | t
 No Longer Human               |         2 |  3 | Yukio Mishima  | f
 The Tale of the Bamboo Cutter |           |  1 | Natsume Soseki |
 The Tale of the Bamboo Cutter |           |  2 | Osamu Dazai    |
 The Tale of the Bamboo Cutter |           |  3 | Yukio Mishima  |
(12 rows)
```

The JOIN kept the three pairs marked `t`. Mishima is in four pairs and fits none. The tale's `author_id` is NULL, so the test is unknown for all three of its pairs, and ON keeps only true, as WHERE does. Soseki fits two books, so his name is in two of the kept pairs.

To keep every book, with or without an author, make it a LEFT JOIN with `books` on the left:

```sql
SELECT b.title, a.name
FROM books b LEFT JOIN authors a ON a.id = b.author_id
ORDER BY b.title;
```

```output
             title             |      name
-------------------------------+----------------
 Botchan                       | Natsume Soseki
 Kokoro                        | Natsume Soseki
 No Longer Human               | Osamu Dazai
 The Tale of the Bamboo Cutter |
(4 rows)
```

The tale is back, with NULL where the author's name would be. Mishima is still missing: `authors` is the right table here, and LEFT keeps only the left one.

## deeper
Twelve pairs are nothing. A million books and a hundred thousand authors make a hundred thousand million pairs, and no server tests them all. "Every pair, then ON" says what the answer must be. How to reach it is the server's choice. Put `EXPLAIN` before a query and the server prints its plan in place of the answer. A later lesson reads plans closely; here one line matters:

```sql
EXPLAIN (COSTS OFF)
SELECT b.title, a.name
FROM books b JOIN authors a ON a.id = b.author_id;
```

```output
            QUERY PLAN
-----------------------------------
 Hash Join
   Hash Cond: (b.author_id = a.id)
   ->  Seq Scan on books b
   ->  Hash
         ->  Seq Scan on authors a
(5 rows)
```

Read it from the bottom. The server reads `authors` once and puts every row into a hash table under its id, which is what you do in Python with `by_id = {a["id"]: a for a in authors}`. Then it reads `books` once and looks each `author_id` up in that table. Each lookup is one step, as in a dictionary. So the work is the size of one table plus the size of the other, not one times the other. The answer is the same as from the twelve pairs. It is the server's choice for these two tables; for other tables it has other ways.

The order of working out explains a trap with LEFT JOIN. WHERE runs after the join, on the wide rows. In a row that LEFT JOIN kept without a partner, every column of the right table is NULL. A WHERE that tests such a column gets unknown and throws the row out again, and the LEFT JOIN has silently become a plain JOIN. A test that belongs to the pairing goes into ON, joined with AND. The exercise shows both.

The same NULLs are useful once. `WHERE b.id IS NULL` after a LEFT JOIN keeps exactly the left rows that found no partner: the authors with no book.

A query may join more than two tables. Each JOIN sets one more table beside the wide rows built so far, with its own ON. That is how a joining table is read: from one side to the pairs, and from the pairs to the other side.

## exercise
Work in `~/code/sql`.

1. Copy the file with `cp join.sql pairs.sql`. Change the query so that it lists every author's name with the titles of their books, the authors with no book too, sorted by name, then title. Predict the number of rows, then run `psql -q -f pairs.sql`.
2. Predict, then change one thing: swap the two tables, `FROM books b LEFT JOIN authors a`. Is Mishima still there? Is the tale?
3. In psql, change the query of step 1 so that it shows only the authors with no book.
4. Predict the rows of the query of step 1 with `WHERE b.title <> 'Kokoro'` added before ORDER BY. Then take the WHERE out and write `AND b.title <> 'Kokoro'` at the end of the ON line instead. What is the difference?
5. Run `psql -q -f lending.sql` to make the project's tables fresh. Then write one query that shows, for every book that is still out, its title and the name of the friend who has it, the oldest loan first.
6. Run `psql -q -f music.sql`, the file with playlists from the lesson on designing tables. Predict the rows of this query:

```sql
SELECT p.name, s.title
FROM playlists p
JOIN playlist_songs ps ON ps.playlist_id = p.id
JOIN songs s ON s.id = ps.song_id
ORDER BY p.name, s.title;
```

```hint
The table whose rows must all stay is written first, and the
join is a LEFT JOIN. A left row without a partner has NULL in
every column of the right table. WHERE runs after the join; ON
is part of it. For step 5, join the foreign key friend_id to
the id it points at.
```

```answer
1. SELECT a.name, b.title
   FROM authors a LEFT JOIN books b ON b.author_id = a.id
   ORDER BY a.name, b.title;

         name      |      title
   ----------------+-----------------
    Natsume Soseki | Botchan
    Natsume Soseki | Kokoro
    Osamu Dazai    | No Longer Human
    Yukio Mishima  |
   (4 rows)

2. Mishima is gone and the tale is there. books is now the left
   table, so every book stays, and an author stays only as the
   partner of a book.

3. Add WHERE b.id IS NULL before ORDER BY. One row: Yukio
   Mishima. b.id is a primary key and never NULL in the table,
   so a NULL there can only come from the LEFT JOIN.

4. With the WHERE, two rows: Soseki with Botchan, Dazai with
   No Longer Human. Kokoro is out, as asked, but so is Mishima:
   his row has a NULL title, the test is unknown, and WHERE
   drops it. With the test in ON, three rows: the same two, and
   Mishima with an empty title. ON only decides which books
   count as partners; LEFT JOIN then still keeps every author.

5. SELECT l.title, f.name
   FROM loans l JOIN friends f ON f.id = l.friend_id
   WHERE l.returned IS NULL
   ORDER BY l.lent;

         title      | name
   -----------------+------
    Botchan         | Ren
    No Longer Human | Aiko
    Kokoro          | Ren
   (3 rows)

   A plain JOIN is enough: friend_id is NOT NULL and a foreign
   key, so every loan has exactly one partner.

6.  name |  title
   ------+----------
    Late | Lanterns
    Late | Tram
    Walk | Lanterns
    Walk | Rain
   (4 rows)

   The first JOIN gives one wide row for each pair in
   playlist_songs, with the playlist's name beside it. The
   second sets the song with that song_id beside each of them.
   Four pairs in the joining table, four rows in the answer.
```

## quiz
```quiz
q: A table books has four rows and a table authors has three. For `FROM books b JOIN authors a ON a.id = b.author_id`, how many pairs of rows are there to consider, and what decides how many are in the answer?
a: Twelve: each of the four books beside each of the three authors. ON is tested on every pair, and only the pairs where it is true are kept. A book with one existing author is in exactly one kept pair.
```

```quiz
q: A row of books has NULL in author_id. Why does a plain SQL JOIN to authors leave that book out, and which join keeps it?
a: For each of its pairs the test `a.id = b.author_id` compares with NULL and is unknown, and ON keeps only true. `FROM books b LEFT JOIN authors a ON ...` keeps every row of books and shows NULL for the author's columns.
```

```quiz
q: `FROM authors a JOIN books b ON b.author_id = a.id` is run where one author has three books. How often does that author's name appear in the answer, and why?
a: Three times. The answer has one row for each pair that fits, and this author's row fits three book rows. A join can give more rows than either table has, or fewer.
```

```quiz
q: A query uses `FROM authors a LEFT JOIN books b ON b.author_id = a.id WHERE b.year > 1910`, and the authors with no book are missing from the answer. Why, and where should the condition go to keep them?
a: WHERE runs after the join. For an author without a book, b.year is NULL, the test is unknown, and WHERE drops the row. Put the test into ON: `ON b.author_id = a.id AND b.year > 1910`. Then it only limits which books are partners, and every author is still kept.
```

```quiz
q: How can PostgreSQL join a million books to their authors without testing every pair of rows?
a: It can read the authors once into a hash table under their id, then read the books once and look each author_id up, one step each, as in a Python dictionary. The work grows with the sum of the two sizes, not with their product.
```

```quiz
q: In SQL, a join is written with `ON a.id = b.id` between authors and books, where the right test is `a.id = b.author_id`. Does the server report an error? What comes back?
a: No error: any condition is allowed in ON. It pairs author 1 with book 1, author 2 with book 2, and so on: rows that happen to share a number and have nothing to do with each other. Join the foreign key to the key it points at.
```

## mistakes
- A plain JOIN where some rows have no partner. Those rows vanish without a word. When they must stay, use LEFT JOIN and write their table first.
- A WHERE on a column of the right table after a LEFT JOIN. The rows without a partner have NULL there and are dropped. Put the test into ON, or add `OR b.id IS NULL`.
- `id` with no table in front when both tables have one. The server says `column reference "id" is ambiguous`. Write `a.id` or `b.id`.
- ON between the wrong columns, such as `a.id = b.id`. Nothing warns you, and the answer looks reasonable. Join the foreign key to the key it points at.
- Counting on a JOIN to keep the number of rows. One row beside three partners becomes three rows. Check the count when the answer feeds a sum.

## recap
- A JOIN is part of FROM: it builds wide rows from pairs of rows, and the rest of the query works on those.
- In principle every row meets every row, and ON keeps the pairs where it is true. The server finds the same pairs a faster way, here with a hash table.
- No partner, no row. Several partners, several rows.
- LEFT JOIN keeps every row of the first table and fills the other side with NULL.
- A test in ON decides who is a partner. A test in WHERE removes finished rows, also the ones LEFT JOIN had kept.

## next
Next: count, sum and avg, and GROUP BY, which folds the rows of a join into one answer for each author.
