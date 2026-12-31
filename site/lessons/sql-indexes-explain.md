---
id: sql-indexes-explain
title: An index, and EXPLAIN showing the plan
part: programming
order: 900
minutes: 30
needs: [sql-group-by]
---
## idea
To find one row, the server has so far done what a Python loop does: read every row and test it. That is O(n). A hundred thousand rows are a hundred thousand tests for one answer. You know the cure from binary search: in a sorted list, each look at the middle throws half of the rest away. But the rows of a table lie in its file in no order. A table could be kept sorted by one column at most, and you search by several.

So the order is kept beside the table.

```term index
a second structure beside a table: the values of one column in sorted order, each with the place of its row. `CREATE INDEX name ON table (column);` builds one, and the server keeps it right at every INSERT, UPDATE and DELETE.
```

```term B-tree
the shape of an index in PostgreSQL, shown as `btree`: a tree whose nodes are pages of a file, each holding hundreds of values in order. A search starts at the root page, and every page names the one page below it that can hold the value.
```

You never name an index in a query. The query still only describes rows, and one part of the server decides how to fetch them.

```term planner
the part of the server that decides how a query is carried out. It works out several ways, estimates the cost of each from its notes about the tables, and takes the cheapest.
```

```term EXPLAIN
`EXPLAIN query` prints the plan the planner chose, and does not run the query. With `ANALYZE` in brackets the query is really run, and the plan also shows what happened: the rows, and the pages that were read.
```

Two ways of reading a table appear in plans.

```term Seq Scan
a sequential scan: read every page of the table from first to last and test every row.
```

```term Index Scan
walk down the index to the value, then fetch only the rows whose places it names.
```

The planner's notes come from `ANALYZE readings;`, a statement of its own: the server looks over a sample of the table and writes down how many rows it has and how the values are spread. It also does this by itself after many changes.

An index is not always the cheaper way, and the planner then leaves it alone.

## example
A table of 100000 readings: a number and a temperature. In `~/code/sql`, save this as `find.sql`:

```sql
DROP TABLE IF EXISTS readings;
CREATE TABLE readings (id int, temp int);
INSERT INTO readings
  SELECT n, n % 40 FROM generate_series(1, 100000) AS n;
ANALYZE readings;
```

An INSERT may take its rows from a query in place of VALUES. `generate_series(1, 100000)` answers with a table of the numbers 1 to 100000, one in each row, and `n % 40` is the remainder after dividing by 40, as in Python. Run the file, then start psql and ask for the plan of a search for one row:

```bash
cd ~/code/sql
psql -q -f find.sql
psql
```

```sql
EXPLAIN SELECT temp FROM readings WHERE id = 500;
```

```output
                        QUERY PLAN
-----------------------------------------------------------
 Seq Scan on readings  (cost=0.00..1693.00 rows=1 width=4)
   Filter: (id = 500)
(2 rows)
```

A Seq Scan, with the WHERE as its Filter. The brackets hold estimates. `cost` is the work until the first row and until the last, counted in page reads: 443 for the table's pages, and the rest for testing 100000 rows. `rows=1` is the guess of how many rows come out, and `width` is their size in bytes.

Now have it run. `COSTS OFF` hides the estimates and `TIMING OFF` hides the clock of each step. Type the statement twice and read the second answer; the first may have extra lines about loading.

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT temp FROM readings WHERE id = 500;
```

```output
                   QUERY PLAN
-------------------------------------------------
 Seq Scan on readings (actual rows=1.00 loops=1)
   Filter: (id = 500)
   Rows Removed by Filter: 99999
   Buffers: shared hit=443
 Planning Time: 0.005 ms
 Execution Time: 1.732 ms
(6 rows)
```

One row was found and 99999 were read and thrown away. `Buffers` counts pages of 8 kB: all 443 pages of the table. The times differ from PC to PC and from run to run. Build the index, and guess the number of pages before you ask again, twice:

```sql
CREATE INDEX readings_id ON readings (id);
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT temp FROM readings WHERE id = 500;
```

```output
                             QUERY PLAN
---------------------------------------------------------------------
 Index Scan using readings_id on readings (actual rows=1.00 loops=1)
   Index Cond: (id = 500)
   Index Searches: 1
   Buffers: shared hit=3
 Planning Time: 0.005 ms
 Execution Time: 0.002 ms
(6 rows)
```

Three pages in place of 443, and no row thrown away. The query is word for word the same.

Now the case that surprises. The index is there, and this search uses the indexed column:

```sql
EXPLAIN SELECT temp FROM readings WHERE id > 50;
```

```output
                          QUERY PLAN
---------------------------------------------------------------
 Seq Scan on readings  (cost=0.00..1693.00 rows=99948 width=4)
   Filter: (id > 50)
(2 rows)
```

A Seq Scan again. Look at `rows`: the planner expects nearly every row to pass, and your number is close to this one. An index saves work by skipping rows. Where nothing can be skipped, reading the table once is the least work.

## deeper
The three pages of the Index Scan:

```picture
 index readings_id: 276 pages           table readings: 443 pages

          root page
    +---------------------+             page 0   ids 1 to 226
    | 1 | 367 | 733 | ... |             page 1   ids 227 to 452
    +-|-----|-----|-------+             page 2   ids 453 to 678
      v     v     v                              row 48: id 500 <-+
 +-------+ +-----------+                page 3   ...              |
 | 1     | | 367       | ...                                      |
 | ...   | | ...       |                                          |
 | 366   | | 500 ------|------ "page 2, row 48" ------------------+
 +-------+ | ...       |
           | 732       |
           +-----------+
  274 leaf pages: every id in order, each with the place of its row
```

The root page holds the first value of each leaf page. The server finds the right entry there by binary search, reads that one leaf, finds 500 in it the same way, and reads the one table page it names. A page holds 366 of these values, so each step cuts the rest to a 366th, not to a half. Two levels are enough for 100000 rows, and three for tens of millions. That is the log n of binary search with a much larger base, chosen because the cost that counts is pages read.

The planner prices an Index Scan by the row: each row found may lie on another page of the table. For `id > 50` that would be all 443 pages of the table and the leaf pages as well, more than the Seq Scan reads.

The index is sorted by the column's own values. `WHERE id + 0 = 500` gets a Seq Scan: the server would have to work out `id + 0` for every row to compare it, and no list is sorted by that. Keep the column bare on one side of the comparison.

The order pays in ways a hash table cannot. All the ids from 500 to 520 lie side by side in one leaf, so a range is one walk down and a short read along. `ORDER BY id` needs no sorting: the leaves are read in order.

An index is paid for at every write, because each new row must also be put into its place in the tree. On this PC, filling the table took 24 ms without the index and 62 ms with it. It also takes room: `\di+ readings_id` shows 2208 kB, and `\dt+ readings` shows 3568 kB for the table.

PRIMARY KEY and UNIQUE build their index themselves, as `\d books` showed. A foreign key column gets none: `books.author_id` is searched by Seq Scan until you index it.

## exercise
Work in psql, with `readings` and its index. Use `EXPLAIN (COSTS OFF)` and predict the first line of each plan before you look.

1. `SELECT temp FROM readings WHERE id BETWEEN 500 AND 520;`
2. `SELECT id FROM readings WHERE temp = 7;`
3. `SELECT temp FROM readings WHERE id + 0 = 500;` and then the same with `WHERE id = 250 * 2`.
4. `SELECT id, temp FROM readings ORDER BY id DESC LIMIT 3;` and then the same with `ORDER BY temp DESC`. Which of the two plans has a Sort in it?
5. Leave psql, run `psql -q -f group.sql` so that `books` is fresh, and start psql again. Predict the plan of `SELECT title FROM books WHERE id = 3;`, a table of six rows with a primary key. Then run `ANALYZE books;` and ask again.
6. Change one thing: `DROP INDEX readings_id;` removes the index. Predict the plan and the Buffers line of the search for id 500, then check with the long form of EXPLAIN.

```hint
Ask of each query: is the tested column the indexed one, bare?
How many rows will pass? Would rows read in the order of the
index already be in the order wanted? For step 5: the planner
decides from its notes about a table, not from the table.
```

```answer
1. Index Scan using readings_id on readings, with
   Index Cond: ((id >= 500) AND (id <= 520)).
   The 21 ids are neighbours in one leaf of the tree.

2. Seq Scan on readings, Filter: (temp = 7). The index is
   sorted by id and says nothing about temp. An index helps
   only searches by its own column.

3. id + 0 = 500: Seq Scan, Filter: ((id + 0) = 500). The
   column is not bare.
   id = 250 * 2: Index Scan, Index Cond: (id = 500). The sum
   is on the other side. It is worked out once, before the
   search, and the bare column is compared with the result.

4. ORDER BY id DESC:
    Limit
      ->  Index Scan Backward using readings_id on readings
   The leaves are read from the far end and the server stops
   after three rows. Nothing is sorted.
   ORDER BY temp DESC:
    Limit
      ->  Sort
            Sort Key: temp DESC
            ->  Seq Scan on readings
   No index knows the order of temp, so every row is read and
   the three largest are kept.

5. First: Index Scan using books_pkey on books. A table that
   was never looked over has no notes, and the planner assumes
   it may be large. After ANALYZE books:
    Seq Scan on books
      Filter: (id = 3)
   Now the notes say six rows on one page. Reading that page
   is less work than going through an index to it.

6. Seq Scan on readings, Rows Removed by Filter: 99999,
   Buffers: shared hit=443. Without the index every page is
   read again. CREATE INDEX readings_id ON readings (id);
   brings it back.
```

## quiz
```quiz
q: A PostgreSQL table has a million rows and an index on its id column. Why does `WHERE id = 500` need only a handful of page reads?
a: The index holds the ids in sorted order as a tree of pages. The search starts at the root, and each page names the one page below that can hold the value, so three or four pages lead to the place of the row. It is binary search with hundreds of ways to go at each step.
```

```quiz
q: A table has an index on id, but EXPLAIN shows a Seq Scan for `WHERE id > 50`, which nearly every row passes. Is the planner wrong?
a: No. An index saves work by skipping rows, and here almost none can be skipped. Fetching nearly all rows through the index would read every page of the table and the index pages too. Reading the table once from start to end is cheaper.
```

```quiz
q: In PostgreSQL, what is the difference between `EXPLAIN query` and `EXPLAIN (ANALYZE) query`, and why does it matter for a DELETE?
a: Plain EXPLAIN shows the plan with estimates and runs nothing. With ANALYZE the statement is really run, and the plan shows the real rows and pages. An `EXPLAIN (ANALYZE) DELETE ...` deletes the rows.
```

```quiz
q: A table has an index on the column id. Why does `WHERE id + 0 = 500` not use it, while `WHERE id = 499 + 1` does?
a: The index is sorted by the values of id itself. `id + 0` would have to be worked out for every row before it could be compared, and nothing is sorted by that. `499 + 1` is worked out once to 500, and the bare column is then looked up.
```

```quiz
q: With an index on id, `ORDER BY id DESC LIMIT 3` on a large table is answered almost at once and its plan has no Sort. Why?
a: The index already holds the ids in order. The server reads the index backwards from its far end, fetches the first three rows it names, and stops. No other row is read and nothing needs sorting.
```

```quiz
q: An index makes searches faster. Why not put one on every column of every table?
a: Each index must be changed at every INSERT, DELETE and UPDATE of its table, which slows every write, and each takes room on disk. An index earns that only on a column that searches, joins or sorts really use.
```

## mistakes
- Wrapping the indexed column in a calculation, such as `WHERE id + 0 = 500`. The plan is a Seq Scan, because the index is sorted by the bare column. Move the calculation to the other side.
- Taking a Seq Scan for a fault. For a small table, or a condition most rows pass, it is the least work. Look at `rows` in the plan before you blame the planner.
- `EXPLAIN (ANALYZE)` on an UPDATE or DELETE to look at it. The statement really runs and the rows are changed. Use plain EXPLAIN there.
- Reading the times of one run. The first run loads pages from the disk and the next finds them in memory, shown as `read` and `hit`. Run it twice, and compare pages and rows before milliseconds.
- An index for every column in case it helps. Each one slows all writes to the table and is used by none of the queries you have. Add an index when a plan shows a slow Seq Scan on a big table.

## recap
- An index keeps one column's values sorted in a tree of pages, each value with the place of its row; a lookup reads a page for each level, about log n.
- The planner chooses between reading the whole table and going through an index, from its notes about the table. The query never changes.
- EXPLAIN shows the chosen plan and its estimates; with ANALYZE it runs the query and shows real rows and pages.
- An index is left unused when most rows pass, when the column is wrapped in a calculation, or when the table is small.
- Every index is paid for at each write and in disk room.

## next
Next: BEGIN, COMMIT and ROLLBACK, which make a change of several statements happen completely or not at all.
