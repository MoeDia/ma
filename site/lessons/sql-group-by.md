---
id: sql-group-by
title: "GROUP BY: one row for each group"
part: programming
order: 890
minutes: 28
needs: [sql-joins]
---
## idea
Every query so far answered with one row for each row it kept. Many questions want one row for many: how many books has each author, and how many pages in all? In Python you answered such a question with a dictionary. One loop went through the votes, and `counts[vote] = counts.get(vote, 0) + 1` kept one number for each different choice. SQL has the same idea in two parts.

```term aggregate
a function that takes one value from each of many rows and gives a single value back: `count(*)` counts the rows, `sum(pages)` adds, `avg(pages)` is the mean, `min` and `max` find the two ends.
```

```term GROUP BY
`GROUP BY column`: the rows are sorted into groups, one group for each different value of the column, and each group becomes exactly one row of the answer.
```

"Each group becomes one row" is the whole rule, and it explains what the list may hold. Every item of the list needs one value for the whole group. Two kinds of item have that. A column you grouped by has it, because every row of the group holds the same value there. An aggregate has it, because it folds the group's many values into one. A bare `title` has neither: a group of three books has three titles, and the answer row has one cell. The server does not pick one for you. It refuses the query.

With no GROUP BY, an aggregate treats all the rows as a single group, so the answer is one row.

```term HAVING
`HAVING condition`: tests each group after it is formed and keeps the groups for which the condition is true. It may use aggregates, such as `HAVING count(*) > 1`.
```

Two new parts join the order of working out:

```text
written:      SELECT list  FROM  WHERE  GROUP BY  HAVING  ORDER BY  LIMIT
worked out:   FROM  WHERE  GROUP BY  HAVING  list  ORDER BY  LIMIT
```

WHERE tests single rows, before any group exists, so it cannot use `count(*)`: nothing is counted yet. HAVING tests whole groups, after.

Aggregates skip NULL. `count(year)` counts the rows that have a year, while `count(*)` counts rows. `avg` is the mean of the values that are there. GROUP BY itself treats NULL as a value: all rows with NULL in the grouping column form one group.

## example
Authors and their books again, now with a year and a number of pages for each book. One author has no book here, and the tale has no author and no year. In `~/code/sql`, save this as `group.sql`:

```sql
DROP TABLE IF EXISTS books, authors;
CREATE TABLE authors (id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE books (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  year      int,
  pages     int NOT NULL,
  author_id int REFERENCES authors (id)
);
INSERT INTO authors VALUES
  (1, 'Natsume Soseki'), (2, 'Osamu Dazai'),
  (3, 'Ryunosuke Akutagawa'), (4, 'Yukio Mishima');
INSERT INTO books VALUES
  (1, 'Kokoro', 1914, 248, 1),
  (2, 'Botchan', 1906, 176, 1),
  (3, 'I Am a Cat', 1905, 470, 1),
  (4, 'No Longer Human', 1948, 177, 2),
  (5, 'Rashomon', 1915, 32, 3),
  (6, 'The Tale of the Bamboo Cutter', NULL, 96, NULL);
SELECT author_id, count(*) AS n, sum(pages) AS pages
FROM books
GROUP BY author_id
ORDER BY author_id;
```

Six books go in. Guess the number of rows that come out, then run it. If psql cannot connect, start the server first with `sudo sv up postgresql18`.

```bash
cd ~/code/sql
psql -q -f group.sql
```

```output
 author_id | n | pages
-----------+---+-------
         1 | 3 |   894
         2 | 1 |   177
         3 | 1 |    32
           | 1 |    96
(4 rows)
```

Four rows, because `author_id` holds four different values: 1, 2, 3 and NULL. The three books of author 1 were folded into one row: `count(*)` counted them and `sum(pages)` added 248, 176 and 470. The tale's NULL made a group of its own, shown as an empty cell.

Now the case that surprises. Type `psql` and ask for the titles as well:

```sql
SELECT author_id, title FROM books GROUP BY author_id;
```

The long line is folded here:

```output
ERROR:  column "books.title" must appear in the GROUP BY clause
        or be used in an aggregate function
LINE 1: SELECT author_id, title FROM books GROUP BY author_id;
                          ^
```

The row for author 1 would need Kokoro, Botchan and I Am a Cat in one cell. The message names the two ways out, and they are the two kinds of item the rule allows.

A number says little; a name is better. FROM may be a join, and the groups are then made from its wide rows. HAVING keeps the groups you want:

```sql
SELECT a.name, count(*) AS n, min(b.year) AS first
FROM authors a JOIN books b ON b.author_id = a.id
GROUP BY a.name
HAVING count(*) > 1;
```

```output
      name      | n | first
----------------+---+-------
 Natsume Soseki | 3 |  1905
(1 row)
```

The join gave five wide rows, since the tale has no partner. GROUP BY made three groups of them, and HAVING kept the one group with more than one row.

## deeper
The last query, part by part:

```picture
 FROM authors a JOIN books b ...    5 wide rows
   |
 GROUP BY a.name                    3 groups
   |    Natsume Soseki       Kokoro 1914, Botchan 1906,
   |                         I Am a Cat 1905
   |    Osamu Dazai          No Longer Human 1948
   |    Ryunosuke Akutagawa  Rashomon 1915
   |
 HAVING count(*) > 1                1 group: Natsume Soseki
   |
 SELECT a.name, count(*),           1 row:
        min(b.year)                 Natsume Soseki | 3 | 1905
```

The list is worked out once for each group, where it used to be worked out once for each row. That is why HAVING cannot use the name `n`: the list has not been worked out when HAVING runs. ORDER BY comes after the list and can.

The picture says what the answer must be. The server does not build the groups as lists of rows. Ask it:

```sql
EXPLAIN (COSTS OFF)
SELECT author_id, count(*) FROM books GROUP BY author_id;
```

```output
       QUERY PLAN
-------------------------
 HashAggregate
   Group Key: author_id
   ->  Seq Scan on books
(3 rows)
```

It reads `books` once. For each row it looks the `author_id` up in a hash table and adds to the running count kept there. That is the dictionary of counts from Python, line for line, and it is why a million rows take one pass and only as much memory as there are groups.

One exception to the rule is safe. When you group by a table's primary key, the list may use any column of that table: `GROUP BY a.id` allows `a.name`, because one id means one row and so one name. It is also the better grouping. Two authors who share a name are one group under `GROUP BY a.name`, and two under `GROUP BY a.id`.

The empty case follows from the rule too. An aggregate with no GROUP BY always answers with one row, even when WHERE kept nothing: the single group is empty, its count is 0 and its sum is NULL. With GROUP BY and no rows there are no groups, so there are no answer rows.

## exercise
Work in `~/code/sql`.

1. Copy the file with `cp group.sql prolific.sql`. Change the query so that it lists each author who has more than one book: the name and the number of books. Run `psql -q -f prolific.sql`.
2. Predict, then change one thing: add `WHERE b.year > 1910` before GROUP BY. Is Soseki still in the answer?
3. In psql, predict the three numbers: `SELECT count(*), count(year), max(year) FROM books;`
4. Predict the number of rows of each: `SELECT count(*), sum(pages) FROM books WHERE year > 2000;` and the same query with `GROUP BY author_id` at the end.
5. List every author with the number of their books, the authors with none too. Predict what this shows for Mishima in each of the two counts:

```sql
SELECT a.name, count(*) AS n, count(b.id) AS books
FROM authors a LEFT JOIN books b ON b.author_id = a.id
GROUP BY a.id
ORDER BY a.name;
```

6. Write a query that shows each author's name and pages in all, the most pages first, only for authors with 100 pages or more.

```hint
A test on a count or a sum goes in HAVING; a test on one book
goes in WHERE and runs first. count(*) counts rows, also a row
that LEFT JOIN filled with NULLs. count(column) skips NULL.
```

```answer
1. The query of prolific.sql:

   SELECT a.name, count(*) AS n
   FROM authors a JOIN books b ON b.author_id = a.id
   GROUP BY a.name
   HAVING count(*) > 1;

   One row: Natsume Soseki | 3.

2. No rows. WHERE runs before the groups are made and removes
   Botchan (1906) and I Am a Cat (1905). Soseki's group then
   holds only Kokoro, and HAVING drops a group of one.

3. 6, 5 and 1948. count(*) counts the six rows. count(year)
   skips the tale, whose year is NULL. max skips it too.

4. One row, holding 0 and an empty cell: with no GROUP BY the
   rows are one group, here an empty one. Its count is 0 and
   its sum is NULL. With GROUP BY author_id: no rows at all,
   because no row is left to start a group.

5.         name         | n | books
   ---------------------+---+-------
    Natsume Soseki      | 3 |     3
    Osamu Dazai         | 1 |     1
    Ryunosuke Akutagawa | 1 |     1
    Yukio Mishima       | 1 |     0
   (4 rows)

   LEFT JOIN keeps Mishima as one wide row with NULL in every
   column of books. count(*) counts that row. count(b.id)
   counts the rows where b.id is not NULL: none. GROUP BY a.id
   may show a.name, because id is the primary key.

6. SELECT a.name, sum(b.pages) AS pages
   FROM authors a JOIN books b ON b.author_id = a.id
   GROUP BY a.name
   HAVING sum(b.pages) >= 100
   ORDER BY pages DESC;

         name      | pages
   ----------------+-------
    Natsume Soseki |   894
    Osamu Dazai    |   177
   (2 rows)

   Akutagawa's 32 pages fail the HAVING. ORDER BY may use the
   name pages; HAVING may not, so the sum is written again.
```

## quiz
```quiz
q: A SQL table books has the columns title and author. Why is `SELECT author, title FROM books GROUP BY author;` refused?
a: GROUP BY makes one answer row for each author. An author with several books has several titles, and one row has one cell for them. Every item of the list must be a grouped column or an aggregate such as count(*), so that it has a single value for the group.
```

```quiz
q: In SQL, why can HAVING use `count(*)` while WHERE cannot?
a: The parts are worked out as FROM, WHERE, GROUP BY, HAVING. WHERE tests single rows before any group exists, so there is nothing to count. HAVING tests each finished group and can use its count or sum.
```

```quiz
q: A SQL column holds the values 2, 4 and NULL in three rows. What are `count(*)`, `count(column)` and `avg(column)`, and why?
a: 3, 2 and 3. count(*) counts rows. count(column) and avg skip NULL, so the mean is of 2 and 4 only: the missing value is left out, not counted as zero.
```

```quiz
q: `FROM authors a LEFT JOIN books b ON b.author_id = a.id GROUP BY a.id` with `count(*)` shows 1 for an author who has no book. Why, and what gives 0?
a: LEFT JOIN keeps that author as one wide row with NULL in the columns of books, and count(*) counts rows. `count(b.id)` counts only the rows where b.id is not NULL, so it gives 0.
```

```quiz
q: A WHERE keeps no row at all. How many rows does `SELECT count(*) FROM books WHERE ...` answer with, and how many when `GROUP BY author_id` is added?
a: One row, holding 0: with no GROUP BY all rows are one group, even an empty one. With GROUP BY the answer has no rows, because a group exists only where a row has that value.
```

```quiz
q: How can PostgreSQL count the books of each author in a table of a million rows by reading the table only once?
a: It keeps a hash table with one entry for each author_id and adds to that entry's running count as each row passes, as a Python dictionary of counts does. It never stores the groups as lists of rows.
```

## mistakes
- `WHERE count(*) > 1`. The server answers `aggregate functions are not allowed in WHERE`, because WHERE runs before the groups exist. A test on a group goes in HAVING.
- A column in the list that is neither grouped nor inside an aggregate. The error says it must appear in the GROUP BY clause or be used in an aggregate function. Decide which you mean: one row for each value of it, or one value folded from the group.
- `count(*)` after a LEFT JOIN to count partners. A row without a partner still counts as one. Count a column of the right table: `count(b.id)`.
- `HAVING n > 1` with a name from the list. HAVING is worked out before the list, so the name does not exist yet. Write `HAVING count(*) > 1`.
- A test in HAVING that needs no aggregate, such as `HAVING author_id = 1`. It works, but every group is built first and most are thrown away. Put it in WHERE, and the rows never reach a group.

## recap
- An aggregate folds the values of many rows into one value; with no GROUP BY, all the rows are one group and the answer is one row.
- GROUP BY makes one answer row for each different value, so every item of the list must be a grouped column or an aggregate.
- The order is FROM, WHERE, GROUP BY, HAVING, the list, ORDER BY, LIMIT: WHERE removes rows before the groups, HAVING removes groups after.
- Aggregates skip NULL: `count(*)` counts rows, `count(column)` counts values.
- The server groups in one pass with a hash table of running totals, as a dictionary of counts does.

## next
Next: a query inside a query, so that the answer to one question, such as the average number of pages, can be used in the next.
