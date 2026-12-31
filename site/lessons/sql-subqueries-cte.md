---
id: sql-subqueries-cte
title: A question inside a question
part: programming
order: 892
minutes: 28
needs: [sql-group-by]
---
## idea
Which books are longer than the average book? That is two questions: what is the average, and which books lie above it. The direct way, `WHERE pages > avg(pages)`, is refused, as the last lesson said: WHERE runs before anything is added up. You could ask for the average, read 199.83 from the screen, and type it into a second query. But a number typed in is a copy, and it is wrong after the next INSERT.

The way out comes from the first SQL lesson: the answer to a query is a table. So a query can stand inside another one, and the outer query uses the answer of the inner.

```term subquery
a SELECT in round brackets inside another statement. The server uses its answer, a table, in the place where the brackets stand. That table exists only while the one statement runs.
```

The shape of the answer decides where a subquery may stand. One row with one column is a value, and may stand wherever a value may: `pages > (SELECT avg(pages) FROM books)`. One column of many rows is a list for IN: `id IN (SELECT author_id FROM books)`. Any shape at all may stand in FROM as a table, with a short name after it.

```term EXISTS
`EXISTS (subquery)` is true when the subquery answers with at least one row. What the rows hold does not matter, so the list is often written `SELECT 1`.
```

```term correlated subquery
a subquery that uses a column of the row the outer query is looking at. Its answer differs from row to row, so it is worked out again for each outer row, like a function called in a loop with the row as its argument.
```

```term WITH
`WITH name AS (subquery) SELECT ...`: gives a subquery a name before the main query, which then uses the name like a table. The name lasts for that one statement.
```

A query with brackets is read from the inside out: the innermost SELECT first, because the outer one reads its answer. WITH turns that round. The steps stand in the order you think them, top to bottom, each with a name.

## example
Start with the tables of the last lesson, fresh:

```bash
cd ~/code/sql
psql -q -f group.sql
psql
```

The books above the average. Guess how many of the six there are:

```sql
SELECT title, pages FROM books
WHERE pages > (SELECT avg(pages) FROM books)
ORDER BY pages DESC;
```

```output
   title    | pages
------------+-------
 I Am a Cat |   470
 Kokoro     |   248
(2 rows)
```

The brackets hold a whole query with one answer, 199.83. The outer WHERE then tests each book against it. Add a long book, and the same statement moves the line by itself.

Now the case that surprises. Which authors have no book? One list holds every `author_id` in use, and Mishima's id, 4, is not in it:

```sql
SELECT name FROM authors
WHERE id NOT IN (SELECT author_id FROM books);
```

```output
 name
------
(0 rows)
```

Nobody. The list is 1, 1, 1, 2, 3 and the tale's NULL. `4 NOT IN (...)` means: 4 differs from every value of the list. Whether 4 differs from a value that is not known is unknown, so the whole test is unknown, and WHERE keeps only true. One NULL in the list empties the answer of every NOT IN. EXISTS asks a question that has no such hole:

```sql
SELECT name FROM authors a
WHERE NOT EXISTS (SELECT 1 FROM books b WHERE b.author_id = a.id);
```

```output
     name
---------------
 Yukio Mishima
(1 row)
```

The subquery names `a.id`, a column of the outer row: it is correlated. For each author it asks "is there a book with this author's id?", and a row is there or it is not. The tale's NULL matches no author and does no harm.

A subquery in FROM is a table for the outer query to read. How many books has an author on average? `avg(count(*))` is refused, because one aggregate cannot stand inside another. Count first, in brackets, and take the mean of the counts:

```sql
SELECT avg(n) FROM
  (SELECT count(*) AS n FROM books GROUP BY author_id) AS per_author;
```

```output
        avg
--------------------
 1.5000000000000000
(1 row)
```

The inner query answers with four rows, the counts 3, 1, 1 and 1 of the four groups. The outer query reads them as a table called `per_author` with one column, `n`.

Last, a question GROUP BY alone cannot answer: the longest book of each author. `max(pages)` gives the number for each group, but the title beside it is refused, as you saw. Two steps do it: first the largest number for each author, then the books that have that number. Leave psql with `\q` and save this as `longest.sql`:

```sql
WITH longest AS (
  SELECT author_id, max(pages) AS pages
  FROM books
  GROUP BY author_id
)
SELECT a.name, b.title, b.pages
FROM longest l
JOIN books b ON b.author_id = l.author_id AND b.pages = l.pages
JOIN authors a ON a.id = b.author_id
ORDER BY b.pages DESC;
```

```bash
psql -q -f longest.sql
```

```output
        name         |      title      | pages
---------------------+-----------------+-------
 Natsume Soseki      | I Am a Cat      |   470
 Osamu Dazai         | No Longer Human |   177
 Ryunosuke Akutagawa | Rashomon        |    32
(3 rows)
```

`longest` is a table of four rows: an author's id and a number of pages. The main query joins `books` to it on both columns, which keeps the book that has its author's largest number. The fourth row is the tale's group, with a NULL id. It joins to nothing, so the tale is not in the answer.

## deeper
The shape of the inner answer, and the place it fits:

```picture
 the inner query answers with      it may stand

 one row, one column    199.83     where a value may stand:
                                   pages > ( ... )

 one column, many rows  1          after IN:
                        2          id IN ( ... )
                        3

 rows and columns       1 | 470    in FROM with a name, or
                        2 | 177    named ahead by WITH
                        3 |  32

 any rows, or none      yes / no   after EXISTS
```

The server checks the shape as it runs. A subquery used as a value must give one row:

```sql
SELECT title FROM books
WHERE year = (SELECT year FROM books WHERE author_id = 1);
```

```output
ERROR:  more than one row returned by a subquery used as an expression
```

Author 1 has three books, so three years came back where one value was wanted. When such a subquery gives no row at all, the value is NULL, the comparison is unknown, and the outer query quietly keeps nothing.

Names are looked up from the inside out, like the scopes of nested functions in Python. A subquery may use the tables of the query around it; that is what makes it correlated. The outer query sees nothing of the inner one except the columns of its answer. A name is tried in the inner tables first, so give every table a short name and write `b.author_id = a.id` in full. With a bare `author_id = id`, both names mean columns of `books`.

"Once for each outer row" says what the answer must be, as "every pair" did for a join. Put `EXPLAIN (COSTS OFF)` before the NOT EXISTS query:

```output
            QUERY PLAN
-----------------------------------
 Hash Right Anti Join
   Hash Cond: (b.author_id = a.id)
   ->  Seq Scan on books b
   ->  Hash
         ->  Seq Scan on authors a
(5 rows)
```

No query is run for each author. The server reads `authors` into a hash table, reads `books` once, and keeps the authors that no book matched: an anti join. It is the hash join you know, keeping the rows that found no partner. You described the rows, and the server chose the way.

A name made by WITH is gone when its statement ends. `SELECT * FROM longest;` as a statement of its own answers `relation "longest" does not exist`.

## exercise
Work in psql, with the tables of `group.sql`.

1. Predict the title: `SELECT title FROM books WHERE year = (SELECT min(year) FROM books);`
2. Predict, then change one thing: `min` becomes `max`. Does the tale, whose year is NULL, disturb either answer?
3. Write the query twice, once with IN and once with EXISTS: the names of the authors who have a book from before 1910.
4. Predict which books this keeps. Soseki's three have 248, 176 and 470 pages; every other author has one book.

```sql
SELECT b.title, b.pages FROM books b
WHERE b.pages > (SELECT avg(pages) FROM books
                 WHERE author_id = b.author_id);
```

5. Predict the answer of this statement, in which one name is used twice. The four sums are 894, 177, 32 and 96.

```sql
WITH totals AS (
  SELECT author_id, sum(pages) AS pages
  FROM books GROUP BY author_id
)
SELECT author_id, pages FROM totals
WHERE pages > (SELECT avg(pages) FROM totals);
```

```hint
Work out the innermost brackets first and write their answer
down: one value, a list, or a small table. Then read the outer
query with that answer in place of the brackets. In step 4 the
brackets have a different answer for each book.
```

```answer
1. I Am a Cat. The brackets answer 1905, and the outer query
   keeps the book of that year.

2. No Longer Human, from 1948. The tale disturbs neither: min
   and max skip NULL, and in the outer WHERE the tale's own
   test is unknown.

3. SELECT name FROM authors
   WHERE id IN (SELECT author_id FROM books WHERE year < 1910);

   SELECT name FROM authors a
   WHERE EXISTS (SELECT 1 FROM books b
                 WHERE b.author_id = a.id AND b.year < 1910);

   Both answer Natsume Soseki. IN without NOT is safe with a
   NULL in the list: a value that is in the list is found, and
   for any other the test is unknown, which WHERE drops, as it
   would drop false.

4. One row: I Am a Cat, 470. The subquery is correlated, so
   each book is tested against its own author's mean. For
   Soseki that is 298, and only 470 is above it. A book that
   is its author's only book equals the mean and is not above
   it. For the tale, author_id = NULL matches no row, the mean
   of no rows is NULL, and the test is unknown.

5.  author_id | pages
   -----------+-------
            1 |   894
   (1 row)

   totals has four rows. Their mean is 299.75, and only 894 is
   above it. The name totals is used in FROM and again inside
   the brackets: a WITH name can be read as often as needed,
   where a subquery in FROM would have to be written twice.
```

## quiz
```quiz
q: In SQL, `WHERE pages > avg(pages)` is refused. How does `WHERE pages > (SELECT avg(pages) FROM books)` get round that, and why is it better than typing the average in as a number?
a: The brackets hold a whole query of their own, which is worked out to one value before the outer WHERE tests any row. Because it is worked out at every run, it follows the table; a typed number is a copy that goes stale with the next change.
```

```quiz
q: `SELECT name FROM authors WHERE id NOT IN (SELECT author_id FROM books);` answers with no rows, though one author has no book. One book has NULL in author_id. Why is the answer empty, and what should be written?
a: NOT IN is true only if the id differs from every value of the list. Compared with the NULL the result is unknown, so the whole test is unknown for every author, and WHERE keeps only true. Write `WHERE NOT EXISTS (SELECT 1 FROM books b WHERE b.author_id = a.id)`.
```

```quiz
q: A SQL subquery is used as a value: `WHERE author_id = (SELECT id FROM authors WHERE ...)`. What happens when the subquery answers with two rows, and what when it answers with none?
a: With two rows the statement fails: more than one row returned by a subquery used as an expression. With no row the value is NULL, the comparison is unknown, and the outer query returns nothing without any error.
```

```quiz
q: What makes a SQL subquery correlated, and what does that change about how it is worked out?
a: It uses a column of the row the outer query is looking at, such as `b.author_id = a.id`. Its answer then depends on that row, so it is worked out again for each outer row, where a plain subquery is worked out once.
```

```quiz
q: A statement begins `WITH totals AS (SELECT ...)`. Where can the name totals be used, and what happens to it afterwards?
a: Anywhere in that one statement, like a table, and more than once. When the statement ends the name is gone: nothing was stored, and a later `SELECT * FROM totals;` fails with relation does not exist.
```

```quiz
q: `GROUP BY author_id` with `max(pages)` gives the size of each author's longest book, but not its title. How do you get the title?
a: In two steps. A subquery or WITH makes a table of author_id and the largest number of pages. Then books is joined to that table on both columns, which keeps the book that has its author's largest number, title and all.
```

## mistakes
- NOT IN with a subquery whose column can hold NULL. One NULL makes the test unknown for every row, and the answer is empty with no error. Use NOT EXISTS.
- A subquery as a value that can give several rows, such as an author found by a name that two people share. It works until the day a second row appears. Compare with a key, or use IN.
- Bare column names in a correlated subquery. `WHERE author_id = id` is read with both names from the inner table, and the test no longer looks at the outer row. Give each table a short name and use it.
- Using a WITH name in the next statement. It is gone, and the server says the relation does not exist. Put the WITH in front of every statement that needs it.
- Brackets nested four deep. Each level is correct, and nobody can read it. Name the steps with WITH, one under the other.

## recap
- A subquery is a SELECT in brackets whose answer, a table, is used by the statement around it and exists only for that statement.
- The shape decides the place: one value where a value may stand, one column after IN, any table in FROM, any rows after EXISTS.
- A correlated subquery uses the outer row and is worked out for each one; the server is free to do it as a join.
- NOT IN breaks on a NULL in the list; NOT EXISTS does not.
- WITH names a step before the main query, so a long query reads from top to bottom.

## next
Next: indexes, and EXPLAIN read closely: how the server finds one row among a hundred thousand without reading them all.
