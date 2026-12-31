---
id: sql-where
title: WHERE keeps the rows that pass a test
part: programming
order: 830
minutes: 26
needs: [sql-first-select]
---
## idea
So far a query answered with every row of the table. In Python you keep some rows with an `if` in the loop: `[b for b in books if b["year"] < 1920]`. In SQL the `if` is called WHERE, and the server runs the loop.

```term WHERE
`SELECT list FROM table WHERE condition`: the server works the condition out for every row that FROM gives, and keeps the rows where it is true.
```

The order is FROM, then WHERE, then the list. Two things follow. The condition may use any column of the table, also one that the list does not show. And it cannot use a name that `AS` makes in the list, because the list is not worked out yet.

The comparisons are `=` (one sign, not two), `<>` for not equal (PostgreSQL also takes `!=`), and `<`, `>`, `<=`, `>=`. Text is compared exactly, capitals too. `AND`, `OR` and `NOT` join conditions as in Python, and AND is worked out before OR, so use brackets when you mix them. Three short forms: `year BETWEEN 1900 AND 1920` counts both ends, `year IN (1906, 1948)` is true for any value of the list, and `title LIKE 'The %'` is true for text that starts with `The `, because `%` stands for any run of characters.

One thing is new. Some values are missing: nobody knows the year of an old tale. In Python the missing year would be `None`, and `None < 1920` stops the program with a TypeError. SQL does not stop.

```term NULL
SQL's mark for a value that is not known. It is not zero and not empty text. psql shows it as an empty cell.
```

```term three-valued logic
the rule that a condition in SQL has three possible results: true, false and unknown. A comparison with NULL is unknown. WHERE keeps a row only when the result is true, so unknown is left out, as false is.
```

Even `NULL = NULL` is unknown: two values that nobody knows may well differ. To ask whether a value is missing, write `year IS NULL` or `year IS NOT NULL`. These two always answer true or false.

## example
Six books this time. Nobody knows who wrote the last one, or in which year, so both cells are NULL. In `~/code/sql`, save this as `before.sql`:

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
SELECT title, year FROM books WHERE year < 1920;
```

Run it. If psql cannot connect, start the server first with `sudo sv up postgresql18`.

```bash
cd ~/code/sql
psql -q -f before.sql
```

```output
         title          | year
------------------------+------
 The Book of Five Rings | 1645
 Kokoro                 | 1914
 Botchan                | 1906
 Rashomon               | 1915
(4 rows)
```

No Longer Human, from 1948, fails the test. Now the case that surprises. Type `psql` and ask the opposite question. The table has six rows and four passed, so guess how many pass this one:

```sql
SELECT title, year FROM books WHERE NOT year < 1920;
```

```output
      title      | year
-----------------+------
 No Longer Human | 1948
(1 row)
```

One, not two. The tale is in neither answer. To see why, put the condition into the list, where it becomes a column:

```sql
SELECT title, year < 1920 AS old FROM books;
```

```output
             title             | old
-------------------------------+-----
 No Longer Human               | f
 The Book of Five Rings        | t
 Kokoro                        | t
 Botchan                       | t
 Rashomon                      | t
 The Tale of the Bamboo Cutter |
(6 rows)
```

psql shows true as `t` and false as `f`. For the tale the result is neither: it is unknown, shown as an empty cell. `NOT` turns true into false and false into true, but the opposite of unknown is still unknown. WHERE kept the rows marked `t` in the first query and the row marked `f` in the second. Nothing ever kept the tale.

## deeper
With three results, AND and OR need a rule for unknown. Read unknown as "could be true, could be false". If the result is the same either way, that is the result. If it would differ, the result is unknown.

```picture
 AND     | true    false   unknown    OR      | true    false   unknown
 --------+------------------------    --------+------------------------
 true    | true    false   unknown    true    | true    true    true
 false   | false   false   false      false   | true    false   unknown
 unknown | unknown false   unknown    unknown | true    unknown unknown

 NOT true = false    NOT false = true    NOT unknown = unknown
```

`false AND unknown` is false: with one side false, the other side cannot save it. `true OR unknown` is true for the same reason. You can ask the server, because a query needs no table:

```sql
SELECT true AND NULL AS a, false AND NULL AS b,
       true OR NULL AS c, false OR NULL AS d;
```

```output
 a | b | c | d
---+---+---+---
   | f | t |
(1 row)
```

The order of the parts explains an error that looks unfair:

```sql
SELECT title, year + 100 AS later FROM books WHERE later > 2040;
```

```output
ERROR:  column "later" does not exist
LINE 1: ...ELECT title, year + 100 AS later FROM books WHERE later > 20...
                                                             ^
```

The name is in the statement, a few words earlier. But WHERE is worked out before the list, on the rows as FROM gives them, and those rows have no column `later`. Write the calculation again: `WHERE year + 100 > 2040`.

How does the server find the rows? Here it does what your Python loop did: it reads every row and tests it, which is O(n). The difference is that the choice is the server's. A later lesson gives it a sorted helper, an index, and it then jumps to the rows as binary search does, while your query stays word for word the same.

## exercise
Work in `~/code/sql`, with the six books of `before.sql`.

1. Copy the file with `cp before.sql soseki.sql`. Change the last line so that it shows the titles by Natsume Soseki written after 1910. Predict the number of rows, then run `psql -q -f soseki.sql`.
2. Predict, then change one thing: AND becomes OR. Which titles come back? Say why No Longer Human is one of them and the tale is not.
3. Predict the number of rows for `WHERE year = NULL`. Run it in psql, then write the condition that finds the book with no year.
4. Predict: how many rows does `SELECT title FROM books WHERE author <> 'Natsume Soseki';` give? Two books are by Soseki, and the table has six rows.
5. Predict the titles for this condition, then add brackets so that it means "by Dazai or Soseki, and before 1910":

```sql
SELECT title FROM books
WHERE author = 'Osamu Dazai' OR author = 'Natsume Soseki'
  AND year < 1910;
```

```hint
For each row, work out each comparison to true, false or unknown,
then join them with the tables in the lesson. A row with a NULL
gives unknown for every comparison that uses that cell. AND is
worked out before OR.
```

```answer
1. SELECT title FROM books
   WHERE author = 'Natsume Soseki' AND year > 1910;

   One row: Kokoro. Botchan is by Soseki but from 1906.

2. Four titles: No Longer Human, Kokoro, Botchan, Rashomon.
   No Longer Human: its author test is false, but 1948 > 1910 is
   true, and false OR true is true. The tale: both tests use a
   NULL, and unknown OR unknown is unknown, so it is left out.
   The Book of Five Rings fails both tests: false OR false.

3. No rows, and no error. year = NULL is unknown for every row,
   also for the row whose year is NULL. The right condition:

   SELECT title FROM books WHERE year IS NULL;

   One row: The Tale of the Bamboo Cutter.

4. Three: No Longer Human, The Book of Five Rings, Rashomon.
   The tale's author is NULL, so NULL <> 'Natsume Soseki' is
   unknown. To get the tale too, say so:

   WHERE author <> 'Natsume Soseki' OR author IS NULL

5. Two rows: No Longer Human and Botchan. AND is worked out
   first, so the condition means "by Dazai, or (by Soseki and
   before 1910)". With brackets:

   WHERE (author = 'Osamu Dazai' OR author = 'Natsume Soseki')
     AND year < 1910;

   One row: Botchan.
```

## quiz
```quiz
q: A SQL table of books has six rows. `WHERE year < 1920` keeps four of them and `WHERE NOT year < 1920` keeps one. What is true of the sixth row, and why is it in neither answer?
a: Its year is NULL. A comparison with NULL is unknown, and NOT unknown is still unknown. WHERE keeps a row only when the condition is true, so the row fails both.
```

```quiz
q: In SQL, why does `WHERE year = NULL` keep no row at all, and what do you write to find the rows with no year?
a: Any comparison with NULL is unknown, even NULL = NULL, because two values that are not known may differ. WHERE drops unknown. `WHERE year IS NULL` asks whether the value is missing, and answers true or false.
```

```quiz
q: `SELECT title, year + 100 AS later FROM books WHERE later > 2040;` fails with: column "later" does not exist. Why, when the name is made in the same statement?
a: The parts are worked out in the order FROM, WHERE, then the list after SELECT. When WHERE runs, the list has not been worked out, so the name does not exist yet. Repeat the calculation: `WHERE year + 100 > 2040`.
```

```quiz
q: In SQL, what are `false AND NULL` and `true AND NULL`, and which one rule gives both results?
a: false, and unknown. Read NULL as "could be true or false". If the result is the same either way, that is the result: false AND anything is false. If it would differ, as with true AND, the result is unknown.
```

```quiz
q: A query shows only titles: `SELECT title FROM books WHERE year > 1900;`. The answer has no year column. Why may WHERE use `year`?
a: WHERE is worked out before the list, on the rows of the table as FROM gives them, and those rows have every column. The list then decides what to show of the rows that were kept.
```

```quiz
q: In Python, `None < 1920` stops the program with a TypeError. What does SQL do with `NULL < 1920` in a WHERE, and what is the danger?
a: It gives unknown, and the row is left out with no error and no warning. The danger is an answer that is quietly short: rows with a missing value appear neither for a condition nor for its opposite.
```

## mistakes
- Two equal signs. `==` is not SQL, and the server answers `operator does not exist`. One `=` compares.
- Text without quotes. `WHERE author = Soseki` looks for a column called soseki and fails. Text takes single quotes.
- `year = NULL`. It keeps nothing and gives no error. Write `year IS NULL`.
- Expecting a condition and its NOT to share out the whole table. Rows where the condition is unknown are in neither part. Add `OR year IS NULL` when you want them.
- Mixing AND and OR without brackets. AND is worked out first, so `a OR b AND c` means `a OR (b AND c)`. Write the brackets you mean.

## recap
- WHERE is worked out after FROM and before the list: the server tests every row and keeps those where the condition is true.
- A condition has three results: true, false and unknown. Any comparison with NULL is unknown, and unknown is not kept.
- `IS NULL` and `IS NOT NULL` are the only tests that see a missing value.
- WHERE can use every column of the table, but no name made by `AS` in the list.

## next
Next: ORDER BY and LIMIT, the two parts that are worked out after the list: one sorts the answer, the other cuts it.
