---
id: sql-tables-types
title: Tables with types; rows that change
part: programming
order: 850
minutes: 28
needs: [sql-order-limit]
---
## idea
A Python dictionary accepts anything. `{"year": "nineteen"}` goes in without complaint, and the program stops much later, on the line that tries to add 1 to it. A CSV file is worse: every cell is text. The mistake goes in quietly and shows itself far from where it was made.

A table turns that round. `CREATE TABLE` gives every column a type, and the server checks each value on its way in. A value that does not fit is refused at once, at the statement that brought it. So whoever reads the table later can rely on what is there. A type is a promise, and the server keeps it.

```term column type
the kind of value a column holds, fixed when the table is made: `text` for words, `int` for whole numbers up to about two thousand million, `numeric` for exact decimals, `boolean` for true or false, `date` for one day of the calendar.
```

The type decides three things: what is accepted, how two values compare and sort, and what can be worked out. As numbers, 9 comes before 10. As text, `'10'` comes before `'9'`. A date plus a whole number is the date that many days later.

```term DEFAULT
the value a column takes when an INSERT leaves that column out. A column with no default takes NULL.
```

Three statements change the rows of a table.

```term INSERT
`INSERT INTO table (columns) VALUES (...), (...);` adds rows. The values fill the named columns in that order. With no column names, they fill the table's columns in the order of CREATE TABLE.
```

```term UPDATE
`UPDATE table SET column = value WHERE condition;` changes that column in every row where the condition is true.
```

```term DELETE
`DELETE FROM table WHERE condition;` removes every row where the condition is true.
```

UPDATE and DELETE take the very WHERE you know from SELECT, and one danger with it. With no WHERE every row passes, so every row is changed or removed, and the server does not ask first. The habit that protects you: write the WHERE in a SELECT, look at the rows it finds, then use the same WHERE in the UPDATE or DELETE.

Each statement is all or nothing. If one row of an INSERT is refused, none of its rows go in.

## example
A reading list with four types. Two books go in, one is marked finished, one is given up. In `~/code/sql`, save this as `list.sql`:

```sql
DROP TABLE IF EXISTS reading;
CREATE TABLE reading (
  title    text,
  pages    int,
  started  date,
  finished boolean DEFAULT false
);
INSERT INTO reading (title, pages, started) VALUES
  ('Kokoro', 248, '2026-11-01'),
  ('Botchan', 176, '2026-11-05');
UPDATE reading SET finished = true WHERE title = 'Kokoro';
DELETE FROM reading WHERE title = 'Botchan';
SELECT * FROM reading;
```

Run it without `-q` this time, to hear the server after each statement:

```bash
cd ~/code/sql
psql -f list.sql
```

```output
DROP TABLE
CREATE TABLE
INSERT 0 2
UPDATE 1
DELETE 1
 title  | pages |  started   | finished
--------+-------+------------+----------
 Kokoro |   248 | 2026-11-01 | t
(1 row)
```

On the very first run a NOTICE comes before these lines, as there is no table to drop yet. After each change the server says how many rows it touched: two inserted (the 0 before it is a leftover that is always 0), one updated, one deleted. Read that number every time. It is the first sign of a WHERE that caught too much, or nothing. The INSERT named three columns, so `finished` took its default, false, until the UPDATE.

Now the case that surprises. Type `psql`, and put in two rows whose page counts are not whole numbers written plainly. Guess what is stored:

```sql
INSERT INTO reading (title, pages, started) VALUES
  ('Rashomon', 31.5, '2026-11-07'),
  ('I Am a Cat', '470', '2026-11-09');
SELECT title, pages FROM reading;
```

```output
INSERT 0 2
   title    | pages
------------+-------
 Kokoro     |   248
 Rashomon   |    32
 I Am a Cat |   470
(3 rows)
```

Both were accepted. 31.5 was rounded to a whole number without a word, and `'470'` in quotes became the number 470. A word in the same place is refused:

```sql
INSERT INTO reading (title, pages, started) VALUES
  ('Sanshiro', 'many', '2026-11-12');
```

```output
ERROR:  invalid input syntax for type integer: "many"
LINE 2:   ('Sanshiro', 'many', '2026-11-12');
                       ^
```

## deeper
Why was `'470'` accepted and `'many'` refused, when both stand in quotes? Quotes do not make text. They hand the server some characters and let it decide the type from the place where they are used. Going into an `int` column, the characters are read as a whole number: `470` can be, `many` cannot. Going into a `date` column, they are read as a day. That is how `'2026-11-01'` became a date, and why `'2026-02-30'` is refused: the type knows the calendar.

```picture
 INSERT INTO reading (title, pages, started) VALUES ...

  'Rashomon'     31.5         '2026-11-07'    (left out)
      |            |               |               |
   as text      as int          as date         DEFAULT
      |         rounded            |               |
      v            v               v               v
 +----------+-----------+---------------+------------+
 | title    | pages     | started       | finished   |
 | Rashomon | 32        | 2026-11-07    | false      |
 +----------+-----------+---------------+------------+

  'Sanshiro'    'many'  -->  as int: cannot be read
                             ERROR, the whole statement is undone
```

Where no column says the type, the server has to guess, and you can say it yourself with `::`, which turns a value into the type named after it:

```sql
SELECT '2026-11-01' + 30;
SELECT '2026-11-01'::date + 30 AS later;
```

```output
ERROR:  invalid input syntax for type integer: "2026-11-01"
LINE 1: SELECT '2026-11-01' + 30;
               ^
   later
------------
 2026-12-01
(1 row)
```

In the first line the server saw a whole number on the right and tried to read the characters as one too.

The types also work things out differently from Python, in three places:

```sql
SELECT 7 / 2 AS whole, 7 / 2.0 AS part, 0.1 + 0.2 AS exact;
```

```output
 whole |        part        | exact
-------+--------------------+-------
     3 | 3.5000000000000000 |   0.3
(1 row)
```

Two whole numbers divide to a whole number, as Python's `//` does. A number with a point is `numeric`, which is exact: 0.1 + 0.2 is 0.3, where Python's floats gave 0.30000000000000004. Money belongs in `numeric`. The types `real` and `double precision` are floats, with the errors you know.

An `int` is four bytes, so it ends at 2147483647. Python's whole numbers grow without end; here `3000000000` in an `int` column is refused with `integer out of range`. The type `bigint` takes eight bytes and goes far further.

## exercise
Work in `~/code/sql`.

1. Make `reading.sql`. Start with the example's DROP and CREATE TABLE. Insert three books: Kokoro, 248 pages, started 2026-11-01; Botchan, 176 pages, started 2026-11-05; Rashomon, 32 pages, started 2026-11-07. Mark Rashomon finished with an UPDATE. Last, `SELECT title, finished FROM reading ORDER BY title;`. Predict the column `finished`, then run `psql -q -f reading.sql`.
2. Predict, then change one thing: add `UPDATE reading SET pages = pages + 10;` before the SELECT and run the file without `-q`. What does the server say about that line? Take the line out again and run the file once more.
3. In psql: at twenty pages a day, on which day is each book done? Predict the three dates of `SELECT title, started + pages / 20 AS done FROM reading ORDER BY title;`
4. Predict which of these four statements are accepted, then try them in psql:

```sql
INSERT INTO reading (title, pages) VALUES ('A', '176');
INSERT INTO reading (title, pages) VALUES ('B', 176.4);
INSERT INTO reading (title, pages) VALUES ('C', 3000000000);
INSERT INTO reading (title, pages) VALUES ('D', 'x');
```

5. Predict how many rows this one statement adds: `INSERT INTO reading (title, pages) VALUES ('E', 10), ('F', 'x');`

```hint
A column the INSERT leaves out takes its DEFAULT, or NULL. An
UPDATE with no WHERE is like a SELECT with no WHERE: every row.
pages / 20 divides two whole numbers. For step 4, ask of each
value: can it be read as a whole number that fits in four bytes?
```

```answer
1. reading.sql:

   DROP TABLE IF EXISTS reading;
   CREATE TABLE reading (
     title    text,
     pages    int,
     started  date,
     finished boolean DEFAULT false
   );
   INSERT INTO reading (title, pages, started) VALUES
     ('Kokoro', 248, '2026-11-01'),
     ('Botchan', 176, '2026-11-05'),
     ('Rashomon', 32, '2026-11-07');
   UPDATE reading SET finished = true WHERE title = 'Rashomon';
   SELECT title, finished FROM reading ORDER BY title;

     title   | finished
   ----------+----------
    Botchan  | f
    Kokoro   | f
    Rashomon | t
   (3 rows)

   The two books the UPDATE did not name kept the default.

2. UPDATE 3: with no WHERE, every row passed and every book grew
   by ten pages. The right side, pages + 10, is worked out for
   each row from that row's old value.

3.   title   |    done
   ----------+------------
    Botchan  | 2026-11-13
    Kokoro   | 2026-11-13
    Rashomon | 2026-11-08
   (3 rows)

   248 / 20 is 12, not 12.4: two whole numbers. A date plus 12
   is the day twelve days later.

4. A goes in: '176' is read as 176. B goes in, rounded to 176.
   C is refused: integer out of range. D is refused: invalid
   input syntax for type integer. Books A and B have no start
   date: the column was left out and has no default, so it is
   NULL. Their finished is false, the default.

5. None. The second row is refused, and a statement is all or
   nothing, so book E does not go in either.
```

## quiz
```quiz
q: A PostgreSQL column `pages` has the type int. An INSERT brings 'many', another brings '248', a third brings 31.5. What happens to each?
a: 'many' is refused with an error, because the characters cannot be read as a whole number. '248' is read as the number 248. 31.5 is rounded to 32 and stored, with no warning.
```

```quiz
q: In SQL you run `DELETE FROM reading;` with no WHERE. What happens, and which habit protects you from doing it by mistake?
a: Every row is removed, and the server does not ask first: with no WHERE every row passes. Write the WHERE in a SELECT first, look at the rows it finds, and only then use that same WHERE in the DELETE.
```

```quiz
q: In PostgreSQL, `SELECT '10' < '9';` answers true and `SELECT 10 < 9;` answers false. Why?
a: The type decides how values compare. With nothing else to go by, the quoted values are compared as text, character by character, and 1 comes before 9. As whole numbers, 10 is larger than 9. This is why numbers and dates get their own column types.
```

```quiz
q: One INSERT statement carries three rows, and the third has a word where a whole number belongs. How many rows are stored, and why is that useful?
a: None. A statement is all or nothing: one refused row undoes the whole statement. So a table is never left holding half of a change, and you can repair the statement and run it again.
```

```quiz
q: Why does a sum of money belong in a `numeric` column and not in `real` or `double precision`?
a: numeric holds decimal numbers exactly: 0.1 + 0.2 is 0.3. real and double precision are floats, which hold most decimal fractions only nearly, so sums drift by tiny amounts.
```

```quiz
q: A SQL table was made with `finished boolean DEFAULT false, started date`. An INSERT names neither column. What does the new row hold in each?
a: finished holds false, its default. started holds NULL: a column that is left out and has no default gets NULL, the mark for a value that is not known.
```

## mistakes
- UPDATE or DELETE with no WHERE. Every row is changed, or every row is gone, and the server does not ask. Run the WHERE as a SELECT first, and read the count the server prints afterwards.
- Leaving the column names out of an INSERT. The values then fill the columns in the table's own order, and a value in the wrong place is either refused or, worse, fits and is stored. Name the columns.
- A date written `01/11/2026`. PostgreSQL on this PC reads it month first, as 11 January. Write `'2026-11-01'`, year first.
- Keeping numbers or dates in a `text` column. Anything is accepted, and they sort as text: `'10'` before `'9'`. Give the column the type of what it holds.
- Expecting `7 / 2` to be 3.5. Two whole numbers divide to a whole number. Write `7 / 2.0`.

## recap
- Every column has a type, and the server checks each value on its way in: it is made to fit, or the statement is refused.
- The type decides what is accepted, how values compare and sort, and what can be worked out with them.
- INSERT adds rows, UPDATE changes them, DELETE removes them. The last two act on every row their WHERE finds, and on all rows when there is none.
- A statement is all or nothing, and the server reports how many rows it touched.
- Quotes hand over characters; the place they go to, or `::type`, decides what they become.

## next
Next: keys and constraints, the rules you add to a table so that the server also refuses a row that is of the right type but makes no sense.
