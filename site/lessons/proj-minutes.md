---
id: proj-minutes
title: "Project: minutes by author"
part: programming
order: 950
minutes: 35
needs: [sql-bookshelf]
---
## idea
You keep a reading log: each time you sit down with a book, you note the book and the minutes. At the end of the month you want to know which author had most of your time. Nothing in this project is new. What it practises is the choice of tool: which of the things you learned guards which part of the data.

```term sitting
one time you sat down with one book: which book, on which day, and for how many minutes.
```

Design first, with the usual question: what is each fact about?

- A name is a fact about an author. Authors get a table, so that a name is written once.
- A title is a fact about a book, and a book has one author. Books get a table that points at authors.
- The day and the minutes are facts about one sitting. Sittings get a table that points at books.

A sitting needs a key. The pair of book and day will not do, because you may pick the same book up twice in one day. Nothing about a sitting is a name, so the server numbers them with an identity column.

Then the guards, each for a different thing:

- One row is guarded by constraints. A sitting with no book, no day or no minutes: NOT NULL. A book that does not exist: REFERENCES. Zero or fewer minutes: CHECK.
- One day is guarded by a transaction. You enter a day in the evening, one INSERT for each sitting. A day that went in half gives a total that is wrong and looks right. No constraint can say "the day is complete", because each of its rows is fine alone. BEGIN and COMMIT around the day can.
- The question is answered by a join and a fold. The minutes are in `sittings` and the names in `authors`, with `books` between them. Two JOINs build one wide row for each sitting, GROUP BY makes one group for each author, `sum` adds, HAVING drops the small groups, and ORDER BY sorts what is left.

Build the file in pieces and run it after each. It begins by dropping its tables, so it can be run again and again.

## example
The start of it: three tables, one day entered as a transaction, and the first total. In `~/code/sql`, save this as `minutes-start.sql`:

```sql
DROP TABLE IF EXISTS sittings, books, authors;
CREATE TABLE authors (id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE books (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  author_id int NOT NULL REFERENCES authors (id)
);
CREATE TABLE sittings (
  id      int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  book_id int NOT NULL REFERENCES books (id),
  minutes int
);
INSERT INTO authors VALUES
  (1, 'Natsume Soseki'), (2, 'Murasaki Shikibu');
INSERT INTO books VALUES
  (1, 'Kokoro', 1), (2, 'Botchan', 1), (3, 'The Tale of Genji', 2);
BEGIN;
INSERT INTO sittings (book_id, minutes) VALUES (1, 40);
INSERT INTO sittings (book_id, minutes) VALUES (2, 35);
INSERT INTO sittings (book_id, minutes) VALUES (3, 25);
COMMIT;
SELECT a.name, sum(s.minutes) AS minutes
FROM authors a
JOIN books b ON b.author_id = a.id
JOIN sittings s ON s.book_id = b.id
GROUP BY a.id
ORDER BY minutes DESC;
```

```bash
cd ~/code/sql
psql -q -f minutes-start.sql
```

```output
       name       | minutes
------------------+---------
 Natsume Soseki   |      75
 Murasaki Shikibu |      25
(2 rows)
```

The file drops `books` and `authors` of the practice lessons and makes its own. To get the old ones back later, first run `psql -c "DROP TABLE sittings, books, authors"` and then `psql -q -f group.sql`. While `sittings` points at `books`, the practice file's own DROP is refused. The tables are named in the DROP from the one that points to the one pointed at.

A grouped answer hides its rows. When a total looks wrong, look at the rows before they are folded: the same FROM, with no GROUP BY. In psql:

```sql
SELECT a.name, b.title, s.minutes
FROM authors a
JOIN books b ON b.author_id = a.id
JOIN sittings s ON s.book_id = b.id
ORDER BY a.name, b.title;
```

```output
       name       |       title       | minutes
------------------+-------------------+---------
 Murasaki Shikibu | The Tale of Genji |      25
 Natsume Soseki   | Botchan           |      35
 Natsume Soseki   | Kokoro            |      40
(3 rows)
```

One wide row for each sitting. Soseki's 75 is the 35 and the 40 of his two rows. Now a small trap. Guess what this shows for his 75 minutes:

```sql
SELECT a.name, sum(s.minutes) / 60 AS hours,
       sum(s.minutes) % 60 AS rest
FROM authors a
JOIN books b ON b.author_id = a.id
JOIN sittings s ON s.book_id = b.id
GROUP BY a.id
ORDER BY a.name;
```

```output
       name       | hours | rest
------------------+-------+------
 Murasaki Shikibu |     0 |   25
 Natsume Soseki   |     1 |   15
(2 rows)
```

One hour, not 1.25: two whole numbers divide to a whole number. Here that is what you want, since `%` gives the minutes left over, and 75 minutes are 1 hour and 15.

## deeper
The finished tables, after the three days of the exercise, and the way the question passes through them:

```picture
 authors              books                     sittings
 id  name             id  title      author_id  id  book_id  minutes
 1   Soseki    <----  1   Kokoro         1 <--  1   1        40
               <----  2   Botchan        1 <--  5   2        35
 2   Shikibu   <----  3   Genji          2 <--  2   3        25
                                           <--  6   3        20
 3   Akutagawa <----  4   Rashomon       3 <--  7   4        15
 4   Dazai     <----  5   No Longer      4      (no sitting)
                          Human

 FROM authors JOIN books JOIN sittings   5 wide rows
 GROUP BY a.id                           3 groups: 75, 45, 15
 HAVING sum(s.minutes) >= 30             2 groups
 ORDER BY minutes DESC                   Soseki 75, Shikibu 45
```

Two authors are missing from the answer, for two different reasons. Akutagawa had a group, and HAVING removed it. Dazai never had one: his book found no partner in `sittings`, and a plain JOIN drops a row without a partner before any group is made. If the answer should also list who was not read at all, the last JOIN becomes a LEFT JOIN and the HAVING goes. Dazai then shows with an empty sum.

The ids of the sittings are 1, 2, 5, 6 and 7. Numbers 3 and 4 were drawn by the second day, whose transaction failed. The rows were rolled back and the counter was not, as the last lesson said. A gap in the ids is the mark a lost day leaves behind.

Why one INSERT for each sitting? One INSERT with three rows would already be all or nothing, because every statement is. The transaction earns its place when a day arrives as several statements, which is how a program sends it: one sitting at a time, as you type them in.

The server built an index for each primary key and one for the UNIQUE name, and the foreign key columns have none. With a handful of rows that is right: every table fits on one page, and the plan is three Seq Scans joined by hash tables. With a year of sittings, the question "all sittings of this book" would read the whole table each time, and `CREATE INDEX` on `sittings (book_id)` would be worth its cost.

## exercise
Work in `~/code/sql`. Predict first: on the second day you read Botchan for 30 minutes, and then typed 0 minutes for The Tale of Genji. Do the 30 minutes count?

1. Piece 1, the tables. Copy the start with `cp minutes-start.sql minutes.sql`. Make the author's name UNIQUE. Give `sittings` a column `day`, a date that must be there, after `book_id`. Make `minutes` NOT NULL with a CHECK that it is over 0. Insert four authors: 1 Natsume Soseki, 2 Murasaki Shikibu, 3 Ryunosuke Akutagawa, 4 Osamu Dazai. Insert five books: 1 Kokoro and 2 Botchan by author 1, 3 The Tale of Genji by 2, 4 Rashomon by 3, 5 No Longer Human by 4. Take out the old day and the old query, end with `SELECT count(*) FROM books;`, and run `psql -q -f minutes.sql`.
2. Piece 2, the days. Each day goes between BEGIN and COMMIT, with one INSERT for each sitting. Day one, 2026-12-01: Kokoro 40, The Tale of Genji 25. Day two, 2026-12-02: Botchan 30, then The Tale of Genji 0. Day three, 2026-12-03: Botchan 35, The Tale of Genji 20, Rashomon 15. Change the last line to `SELECT id, book_id, day, minutes FROM sittings ORDER BY id;`. Run `psql -f minutes.sql`, without `-q`, and read every line. Which ids are missing?
3. Piece 3, the question. Replace the last line with the query: each author's name and minutes, the most first, only authors with 30 minutes or more. Predict the rows, then run the file.
4. Piece 4, the repair. The 0 should have been 10. Correct it, predict the new totals, and run the file.
5. In psql, predict what `SELECT avg(minutes) FROM sittings;` answers. Is that your average day? Write a query with WITH that shows the days on which you read more than on your average day.
6. From Python. Write `day.py`: it holds a day, `"2026-12-04"`, and a list of sittings, `[("Kokoro", 20), ("Rashomon", 10)]`. Inside one `with` block it inserts each sitting, finding the book's id from its title with a subquery, then prints the day's total. Run it with `uv run --with "psycopg[binary]" day.py`. Then predict, and change two things: the day becomes `"2026-12-05"` and Rashomon is misspelt as Rashoman. How many sittings of 5 December are stored?

```hint
After an error inside a transaction, the rest of it is refused
and its COMMIT is answered with ROLLBACK. A test on a sum goes
in HAVING. An average of days needs the sum of each day first:
that is a step to name with WITH. A subquery that finds no row
gives NULL.
```

```answer
The 30 minutes do not count. The 0 breaks the CHECK, and the
whole of day two is rolled back, Botchan's sitting with it.

minutes.sql after piece 3:

DROP TABLE IF EXISTS sittings, books, authors;
CREATE TABLE authors (
  id   int PRIMARY KEY,
  name text NOT NULL UNIQUE
);
CREATE TABLE books (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  author_id int NOT NULL REFERENCES authors (id)
);
CREATE TABLE sittings (
  id      int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  book_id int NOT NULL REFERENCES books (id),
  day     date NOT NULL,
  minutes int NOT NULL CHECK (minutes > 0)
);
INSERT INTO authors VALUES
  (1, 'Natsume Soseki'), (2, 'Murasaki Shikibu'),
  (3, 'Ryunosuke Akutagawa'), (4, 'Osamu Dazai');
INSERT INTO books VALUES
  (1, 'Kokoro', 1), (2, 'Botchan', 1),
  (3, 'The Tale of Genji', 2), (4, 'Rashomon', 3),
  (5, 'No Longer Human', 4);
BEGIN;
INSERT INTO sittings (book_id, day, minutes)
  VALUES (1, '2026-12-01', 40);
INSERT INTO sittings (book_id, day, minutes)
  VALUES (3, '2026-12-01', 25);
COMMIT;
BEGIN;
INSERT INTO sittings (book_id, day, minutes)
  VALUES (2, '2026-12-02', 30);
INSERT INTO sittings (book_id, day, minutes)
  VALUES (3, '2026-12-02', 0);
COMMIT;
BEGIN;
INSERT INTO sittings (book_id, day, minutes)
  VALUES (2, '2026-12-03', 35);
INSERT INTO sittings (book_id, day, minutes)
  VALUES (3, '2026-12-03', 20);
INSERT INTO sittings (book_id, day, minutes)
  VALUES (4, '2026-12-03', 15);
COMMIT;
SELECT a.name, sum(s.minutes) AS minutes
FROM authors a
JOIN books b ON b.author_id = a.id
JOIN sittings s ON s.book_id = b.id
GROUP BY a.id
HAVING sum(s.minutes) >= 30
ORDER BY minutes DESC;

2. For day two the screen shows BEGIN, INSERT 0 1, then

   ERROR:  new row for relation "sittings" violates check
           constraint "sittings_minutes_check"
   DETAIL:  Failing row contains (4, 3, 2026-12-02, 0).
   ROLLBACK

   Five sittings are stored, with the ids 1, 2, 5, 6 and 7.
   Day two drew 3 and 4 and was rolled back.

3.        name       | minutes
   ------------------+---------
    Natsume Soseki   |      75
    Murasaki Shikibu |      45
   (2 rows)

   Soseki: Kokoro 40 and Botchan 35. Akutagawa has 15 minutes
   and fails the HAVING. Dazai has no sitting, so the JOIN
   gave him no row.

4. Soseki 105 and Shikibu 55: day two is now kept whole, with
   Botchan's 30 and the 10. The ids run from 1 to 7.

5. 25. It is the average sitting: 175 minutes in 7 sittings.
   The average day needs each day's sum first:

   WITH per_day AS (
     SELECT day, sum(minutes) AS minutes
     FROM sittings GROUP BY day
   )
   SELECT day, minutes FROM per_day
   WHERE minutes > (SELECT avg(minutes) FROM per_day)
   ORDER BY day;

       day     | minutes
   ------------+---------
    2026-12-01 |      65
    2026-12-03 |      70
   (2 rows)

   The days hold 65, 40 and 70 minutes, and their mean is
   58.3.

6. day.py:

   import psycopg

   day = "2026-12-04"
   sittings = [("Kokoro", 20), ("Rashomon", 10)]

   add = """
   INSERT INTO sittings (book_id, day, minutes)
   VALUES ((SELECT id FROM books WHERE title = %s), %s, %s)
   """

   with psycopg.connect("host=/tmp") as conn:
       for title, minutes in sittings:
           conn.execute(add, (title, day, minutes))
       total = conn.execute(
           "SELECT sum(minutes) FROM sittings WHERE day = %s",
           (day,),
       ).fetchone()[0]
       print(day, total, "minutes")

   It prints: 2026-12-04 30 minutes

   With Rashoman, the program ends in
   psycopg.errors.NotNullViolation: null value in column
   "book_id" of relation "sittings" violates not-null
   constraint. No book has that title, so the subquery gave no
   row, which is NULL, and NOT NULL refused it. No sitting of
   5 December is stored: the exception left the with block,
   and Kokoro's 20 minutes were rolled back with the rest.
```

## quiz
```quiz
q: A SQL table of reading sittings holds a book, a day and a number of minutes. Why does it get an id of its own as primary key, and not the pair of book and day?
a: A primary key may never repeat, and the same book can be read twice on one day. That would be the same pair twice. A number the server hands out names the sitting itself and never repeats.
```

```quiz
q: A day's reading is entered as three INSERT statements, and the third breaks a CHECK. How do you make sure that nothing of the day is kept, and why can a constraint not do it?
a: Put the three between BEGIN and COMMIT. After the error the transaction is lost, and COMMIT is answered with ROLLBACK, so the two rows that worked are undone. A constraint judges one row, and those two rows are fine alone; only a transaction makes several statements one change.
```

```quiz
q: Minutes are in a table sittings, names in a table authors, and a table books links the two. Describe how one SQL query gives the minutes of each author.
a: FROM joins the three tables, the foreign keys to the keys they point at, which gives one wide row for each sitting with its author's name. GROUP BY the author makes one group for each author, and `sum(minutes)` adds up each group. HAVING can then drop groups with a small sum.
```

```quiz
q: A query joins authors, books and sittings, groups by author, and keeps groups with `HAVING sum(minutes) >= 30`. An author with 15 minutes is missing from the answer, and so is an author who was never read. Is the cause the same?
a: No. The author with 15 minutes had a group, and HAVING removed it. The author who was never read had no row to group: a plain JOIN drops a row with no partner. A LEFT JOIN to sittings would keep that author, with a NULL sum.
```

```quiz
q: A table holds one row for each reading sitting, with its day and minutes. Why is `avg(minutes)` not the average number of minutes read in a day, and how is that found?
a: avg takes the mean over the rows, and a row is one sitting; a day with three sittings counts three times. First sum the minutes of each day in a subquery or WITH, which gives one row for each day, then take the avg of those sums.
```

```quiz
q: A file of SQL enters three days, each between BEGIN and COMMIT. Afterwards the identity ids in the table are 1, 2, 5, 6 and 7. What happened?
a: The second day's transaction failed and was rolled back. Its statements had drawn the numbers 3 and 4 from the counter, and a drawn number is never given back, so the rows are gone and the gap stays.
```

## mistakes
- A day spread over several transactions, or entered with none. The sittings before the mistake are then kept, and the day is half there. One BEGIN and one COMMIT around each whole day.
- `WHERE sum(s.minutes) >= 30`. WHERE tests single rows, before anything is added up, and the server refuses it. A test on a group's sum goes in HAVING, after GROUP BY.
- Reading the last answer and missing the ERROR above it. The totals look reasonable with a day lacking. Run the file without `-q` and check that every COMMIT was answered with COMMIT.
- Taking `avg(minutes)` for the average day. It is the average sitting. Fold to days first, then take the average.
- Running an older practice file, such as `group.sql`, while this project's tables exist. Its `DROP TABLE books` is refused, because `sittings` points at `books`, and the rest of the file then fails on tables that are still there. Drop `sittings` first.

## recap
- Ask what each fact is about: that gives the tables, and each table gets a key, here a number from the server for the sittings.
- Constraints guard a row; a transaction guards a set of rows that belong together, such as a day.
- A question over several tables is a join that builds wide rows and a GROUP BY that folds them; look at the wide rows when a total looks wrong.
- HAVING removes groups after the sums are made; a plain JOIN removes rows that have no partner before any group exists.
- An aggregate of an aggregate takes two steps: name the first with WITH.

## next
Next: sockets, the two-way channel that psql and psycopg have been using to reach the server, built by hand between two small Python programs.
