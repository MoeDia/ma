---
id: sql-order-limit
title: ORDER BY sorts, LIMIT keeps the first few
part: programming
order: 840
minutes: 26
needs: [sql-where]
---
## idea
A Python list has an order: the order in which the values went in. A table has none. It is a set of rows, and with no instruction the server hands them back in the order it comes upon them. That often looks like the order of the INSERT, which is the trap: the example shows it change. When the order matters, the query must say so.

```term ORDER BY
`ORDER BY column`: sort the answer by that column, smallest first. `DESC` after the column turns it round, largest first. `ORDER BY author, year` sorts by author, and by year among rows with the same author.
```

```term LIMIT
`LIMIT n`: keep only the first n rows of the answer. `OFFSET m` before the count skips m rows: `LIMIT 3 OFFSET 3` is the second page of three.
```

The parts are written in one order and worked out in another:

```text
written:      SELECT list  FROM  WHERE  ORDER BY  LIMIT
worked out:   FROM  WHERE  list  ORDER BY  LIMIT
```

Three things follow from the second line. ORDER BY comes after the list, so it may use a name that `AS` made there, which WHERE may not. LIMIT comes last, so it cuts the sorted answer and never the table: "the three newest" means sort all, then keep three. And a LIMIT with no ORDER BY cuts an answer whose order nobody promised: you get some three rows.

Two rules of sorting differ from Python's. A NULL has no place among the values, so PostgreSQL puts it as if it were larger than all of them: last when the smallest comes first, and first with DESC. `NULLS LAST` or `NULLS FIRST` after a column says otherwise. And text is sorted by the rules of a language, not by the numbers of its characters. On this PC that is en_US.UTF-8, where capitals and small letters sort together: `apple` comes before `Zebra`. Python's `sorted` puts `Zebra` first.

## example
The six books again, and a question: the three newest. In `~/code/sql`, copy `before.sql` to `newest.sql` with `cp before.sql newest.sql`, and change its last line:

```sql
DROP TABLE IF EXISTS books;
CREATE TABLE books (title text, author text, year int);
INSERT INTO books VALUES
  ('No Longer Human', 'Osamu Dazai', 1948),
  ('The Book of Five Rings', 'Miyamoto Musashi', 1645),
  ('Kokoro', 'Natsume Soseki', 1914),
  ('Botchan', 'Natsume Soseki', 1906),
  ('Rashomon', 'Ryunosuke Akutagawa', 1915),
  ('The Tale of the Bamboo Cutter', NULL, NULL);
SELECT title, year FROM books ORDER BY year DESC LIMIT 3;
```

Guess the three titles before you run it:

```bash
psql -q -f newest.sql
```

```output
             title             | year
-------------------------------+------
 The Tale of the Bamboo Cutter |
 No Longer Human               | 1948
 Rashomon                      | 1915
(3 rows)
```

The tale is no newer than the others: its year is NULL, and with DESC the NULLs come first. LIMIT then cut after three rows and pushed Kokoro out. Type `psql`, and say in the query where the missing values belong:

```sql
SELECT title, year FROM books
ORDER BY year DESC NULLS LAST LIMIT 3;
```

```output
      title      | year
-----------------+------
 No Longer Human | 1948
 Rashomon        | 1915
 Kokoro          | 1914
(3 rows)
```

Now the second surprise: the table itself has no order. Stay in psql and type three statements. The first is a LIMIT with no ORDER BY. The second is an `UPDATE`, the next lesson's subject; this one sets the year of one book to the value it already has. The third asks the first question again:

```sql
SELECT title FROM books LIMIT 2;
UPDATE books SET year = 1948 WHERE title = 'No Longer Human';
SELECT title FROM books LIMIT 2;
```

```output
         title
------------------------
 No Longer Human
 The Book of Five Rings
(2 rows)

UPDATE 1
         title
------------------------
 The Book of Five Rings
 Kokoro
(2 rows)
```

No value changed, and the same query gives another answer. `SELECT title FROM books;` now shows No Longer Human last.

## deeper
Why did the row move? The server never changes a row where it lies. An UPDATE writes a new copy of the row into the next free place of the table's file, and marks the old copy as dead. A query with no ORDER BY reads the file from the top, so it now meets that book last. Other things move rows too, and with a big table the server may read in another way altogether. The order of an unsorted answer is an accident of the moment.

Here is a query with all five parts, and the number of rows after each:

```picture
 SELECT title, year FROM books
 WHERE year > 1900 ORDER BY year DESC LIMIT 2;

 FROM books           6 rows, in no promised order
   |
 WHERE year > 1900    4 rows: each row tested, the tale is unknown
   |
 SELECT title, year   4 rows: the list worked out for each
   |
 ORDER BY year DESC   4 rows, now in order
   |
 LIMIT 2              2 rows: No Longer Human, Rashomon
```

Each part receives rows from the part above and passes rows on, as the stages of a pipe do. That is why the same LIMIT can mean different things: after a WHERE it cuts what the WHERE kept.

One place bends the picture. ORDER BY may name a column that the list does not show, as in `SELECT title FROM books ORDER BY year`. The server carries the year along for the sort and drops it afterwards.

Python's sort is stable: values with equal keys keep the order they had. The server promises nothing of the kind, because the rows had no order to keep. Sorted by author, Soseki's two books may come either way round. For an order that is the same every time, name columns until no two rows are equal: `ORDER BY author, title`. Pages made with OFFSET need this. Without it, a row can show on two pages, or on none.

The picture says what the answer must be, not what the server does. For `ORDER BY year LIMIT 2` it does not sort six rows and throw four away. It reads the table once and keeps only the best two rows seen so far. For n rows that is about n steps, where a full sort takes n log n. You asked for the first two in order, and the server found the cheaper way to the same answer.

## exercise
Work in `~/code/sql`. Start by running `psql -q -f newest.sql`, so that the table is fresh.

1. Copy the file with `cp newest.sql oldest.sql`. Change the last line so that it shows the titles of the two oldest books, the oldest first. Predict: do you need `NULLS LAST` this time? Run it.
2. Predict, then change one thing: take LIMIT out, show title, author and year, and sort by author, then by year. Where do Soseki's two books land, and where is the tale?
3. Predict whether this works, when the same name failed in a WHERE: `SELECT title, 2026 - year AS age FROM books ORDER BY age LIMIT 2;`
4. Predict the two titles: `SELECT title FROM books ORDER BY year LIMIT 2 OFFSET 2;`
5. Predict the one row, and whether the tale can be it: `SELECT title, year FROM books WHERE year < 1920 ORDER BY year DESC LIMIT 1;`

```hint
Smallest first is what ORDER BY does when you say nothing, and
then the NULLs are last. Work each query out in the order FROM,
WHERE, list, ORDER BY, LIMIT, and write down the rows that are
left after each part.
```

```answer
1. SELECT title FROM books ORDER BY year LIMIT 2;

   The Book of Five Rings, then Botchan. No NULLS LAST is
   needed: with the smallest first, NULL is already last.

2. SELECT title, author, year FROM books ORDER BY author, year;

   The Book of Five Rings (Miyamoto), Botchan 1906, Kokoro 1914,
   No Longer Human, Rashomon, The Tale of the Bamboo Cutter.
   Soseki's books are together, the older first, because year
   decides among rows with the same author. The tale is last:
   its author is NULL.

3. It works:

         title      | age
   -----------------+-----
    No Longer Human |  78
    Rashomon        | 111
   (2 rows)

   ORDER BY is worked out after the list, so the name age
   exists by then. WHERE comes before the list.

4. Kokoro and Rashomon. Sorted by year the order is 1645, 1906,
   1914, 1915, 1948, NULL. OFFSET 2 skips two rows, and LIMIT 2
   keeps the next two.

5. Rashomon, 1915. WHERE runs first and drops the tale, whose
   test is unknown, and No Longer Human. Of the four rows left,
   the largest year is 1915. The NULL never reached the sort.
```

## quiz
```quiz
q: A PostgreSQL query has no ORDER BY, and its rows have so far come back in the order they were inserted. Why must a program not count on that?
a: A table is a set of rows with no order of its own. The server returns them as it comes upon them in its files, and that changes: an UPDATE writes a new copy of a row in another place. Only ORDER BY fixes the order of an answer.
```

```quiz
q: A SELECT has the parts FROM, WHERE, the list after SELECT, ORDER BY and LIMIT. In which order are they worked out, and what does that say about LIMIT?
a: FROM, WHERE, the list, ORDER BY, LIMIT. LIMIT is last, so it cuts the answer after it was filtered and sorted, never the table. With no ORDER BY it cuts an answer in no promised order.
```

```quiz
q: In PostgreSQL, `SELECT title FROM books ORDER BY year DESC LIMIT 1;` should show the newest book, but shows one whose year is NULL. Why, and how do you repair it?
a: PostgreSQL sorts NULL as if it were larger than every value, so with DESC it comes first. Write `ORDER BY year DESC NULLS LAST`, or drop those rows with `WHERE year IS NOT NULL`.
```

```quiz
q: In SQL, `ORDER BY age` may use a name made by `2026 - year AS age` in the list, but `WHERE age < 100` fails. What explains the difference?
a: The order of working out. WHERE comes before the list, when the name does not exist yet. ORDER BY comes after the list, when it does.
```

```quiz
q: A page of results is made with `ORDER BY author LIMIT 3 OFFSET 3`. Now and then a book of page one shows again on page two. What is missing?
a: Rows with the same author are equal for the sort, and the server may put equal rows in any order, differently each time. Add columns until no two rows are equal, such as `ORDER BY author, title`.
```

```quiz
q: For `ORDER BY year LIMIT 2` on a table of a million rows, must the server sort the whole million? Why does the query not care?
a: No. It can read the table once and keep only the best two rows seen so far. A query describes the answer, the first two rows in order of year, and the server is free to choose any way that gives it.
```

## mistakes
- LIMIT with no ORDER BY. Some rows come back, and which ones can change from one day to the next. Sort before you cut.
- LIMIT written before ORDER BY. The server answers with a syntax error at ORDER. The written order is fixed: WHERE, ORDER BY, LIMIT.
- One DESC for two columns. `ORDER BY author, year DESC` turns round only the year. Put DESC after each column that needs it.
- Forgetting the NULLs with DESC. They come first and fill the top of the list. Add `NULLS LAST`, or leave them out with WHERE.
- Expecting capitals before small letters, as Python's `sorted` gives. The server sorts text by language rules; in psql, `\l` shows them for each database in the column Collate.

## recap
- A table has no order. Only ORDER BY gives the answer one; without it the order is an accident.
- The parts are worked out as FROM, WHERE, the list, ORDER BY, LIMIT, each passing its rows to the next.
- LIMIT cuts the finished, sorted answer; with no ORDER BY it cuts at random.
- NULL sorts as the largest value: last by default, first with DESC, unless `NULLS LAST` or `NULLS FIRST` says otherwise.
- Rows that are equal for the sort come in any order: name enough columns to tell every row apart.

## next
Next: making tables with types of your own, and the three statements that change rows: INSERT, UPDATE and DELETE.
