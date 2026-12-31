---
id: proj-lending
title: Project: who has my book
part: programming
order: 870
minutes: 30
needs: [sql-keys]
---
## idea
You lend books, and after a few months you no longer know who has which. A note in a text file does not help much. It cannot answer "what is still out, the oldest loan first", and it accepts nonsense: a loan to nobody, or a book that came back before it left.

A small database can do both, and you have every part: tables with types, a primary key, a foreign key, CHECK, and a query with WHERE, ORDER BY and LIMIT. The project is to join them. One piece is new.

```term current_date
today's date, as the server's clock has it. A date minus a date gives a whole number of days, so `current_date - lent` says how many days a loan has lasted.
```

Design first, with the question of the last lesson: what is each fact about?

- A friend's name is a fact about the friend. Friends get a table, so that a name is written once.
- The title, the friend, the day it left and the day it came back are facts about one loan. Loans get a table, and each loan points at its friend.
- A loan needs a key of its own. The pair of friend and title will not do, because the same friend may borrow the same book again.

The day of return is the interesting column. For a book that is still out, that day is not known yet, and NULL means exactly that. So "who has my book" becomes a condition you know: `returned IS NULL`.

The rules follow from what makes no sense. A loan with no title, no friend or no start: NOT NULL. A friend who does not exist: REFERENCES. A return before the loan: `CHECK (returned >= lent)`, which passes while `returned` is still NULL, as every CHECK does when the result is unknown.

Build the file in pieces and run it after each one. An ERROR then points at the few lines you wrote last. Because the file begins by dropping its tables, you can run it as often as you like.

## example
The start of it: a loan points at a friend. In `~/code/sql`, save this as `start.sql`:

```sql
DROP TABLE IF EXISTS loans, friends;
CREATE TABLE friends (id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE loans (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  friend_id int NOT NULL REFERENCES friends (id)
);
INSERT INTO friends VALUES (1, 'Aiko');
INSERT INTO loans VALUES (1, 'Kokoro', 1);
SELECT title, friend_id FROM loans;
```

```bash
cd ~/code/sql
psql -q -f start.sql
```

```output
 title  | friend_id
--------+-----------
 Kokoro |         1
(1 row)
```

`loans` is named first in the DROP and made last, because it points at `friends`.

The project adds dates, and dates have a trap. Type `psql`, and guess what this answers:

```sql
SELECT 2026-12-01 AS lent;
```

```output
 lent
------
 2013
(1 row)
```

Without quotes it is a sum: 2026 minus 12 minus 1. A date column refuses that number, with an ERROR that says the column is of type date but the expression is of type integer. A date takes quotes. Where no column says what the characters are, `::date` does:

```sql
SELECT '2026-12-20'::date - '2026-11-20'::date AS days;
```

```output
 days
------
   30
(1 row)
```

## deeper
The finished tables, and the way one question passes through them:

```picture
 friends            loans
 id  name           id  title            friend_id  lent    returned
 1   Aiko  <------  1   Kokoro           1          Nov 02  Nov 16
           <------  3   No Longer Human  1          Dec 01  NULL
 2   Ren   <------  2   Botchan          2          Nov 20  NULL
           <------  4   Kokoro           2          Dec 05  NULL

 FROM loans                 4 rows
 WHERE returned IS NULL     3 rows: loans 2, 3 and 4 are still out
 SELECT title, friend_id, lent
 ORDER BY lent              Botchan, No Longer Human, Kokoro
```

Each rule guards one arrow or one cell. The foreign key guards the arrows: no loan can point at a friend who is not there, and no friend can be removed while a loan still points at them, even a loan that ended long ago. The CHECK guards a pair of cells in one row.

NULL earns its place here. An empty text or a made-up date such as `1900-01-01` in `returned` would be a value, and every comparison would treat it as one: that loan would have lasted a negative number of days. NULL takes part in no comparison. `returned - lent` is NULL for a book that is still out, which is the honest answer: its length is not known yet. The price is the one you know. `WHERE returned = NULL` finds nothing, and `WHERE returned <> '2026-11-16'` leaves out every book that is still out.

Kokoro appears twice in `loans`, and that is no repeated fact. The two rows are two loans, on different days, to different friends. But the title is typed twice, and a typing slip would make two books of one. If you kept a table of your books, a loan would carry a book's number, and `loans` would be a joining table between friends and books: one row for each time a friend had a book, with the two dates as facts about that pair.

One thing the answers lack. "Who has Kokoro?" is answered with `2`, a number. The name is in the other table, and you need a second query to fetch it. The next lesson asks both tables at once.

## exercise
Work in `~/code/sql`. Predict first: a loan names friend 9, and there is no friend 9. Is it stored?

1. Piece 1, the tables. Copy the start with `cp start.sql lending.sql`. Make the name in `friends` UNIQUE. Give `loans` two more columns after `friend_id`: `lent`, a date that must be there, and `returned`, a date with the CHECK from the lesson. Replace the two INSERTs with one that adds the friends 1 Aiko and 2 Ren. End with `SELECT * FROM friends;` and run `psql -q -f lending.sql`.
2. Piece 2, the rows. Above the last line, insert four loans in one statement: loan 1, Kokoro to friend 1, lent 2026-11-02, returned 2026-11-16; loan 2, Botchan to 2, lent 2026-11-20; loan 3, No Longer Human to 1, lent 2026-12-01; loan 4, Kokoro to 2, lent 2026-12-05. The last three are still out. Change the last line to `SELECT count(*) FROM loans;` and run the file.
3. Piece 3, the rules. In psql, predict what each statement does, then try it: `INSERT INTO loans VALUES (5, 'Ghost', 9, '2026-12-06', NULL);` and `UPDATE loans SET returned = '2026-11-01' WHERE id = 2;`
4. Piece 4, the questions. Replace the last line of the file with two queries. The first shows title, friend_id and lent of every book that is still out, the oldest loan first. The second shows title, lent and returned of the two newest loans of friend 1. Predict both answers, then run the file.
5. In psql, show for each book that is still out how many days it has been away, the longest first.
6. Botchan comes back on 2026-12-10. Write the WHERE as a SELECT first and check that it finds one row. Then write the UPDATE. Predict the answer of the first query of step 4 afterwards.

```hint
A book that is still out has NULL where its day of return goes:
write NULL in the INSERT, with no quotes, and test it with IS
NULL. The newest loan is the largest date. For step 5, a
calculation in the list can be given a name with AS, and ORDER
BY may use that name.
```

```answer
The loan to friend 9 is not stored: the foreign key refuses it.

lending.sql after piece 4:

DROP TABLE IF EXISTS loans, friends;
CREATE TABLE friends (
  id   int PRIMARY KEY,
  name text NOT NULL UNIQUE
);
CREATE TABLE loans (
  id        int PRIMARY KEY,
  title     text NOT NULL,
  friend_id int NOT NULL REFERENCES friends (id),
  lent      date NOT NULL,
  returned  date CHECK (returned >= lent)
);
INSERT INTO friends VALUES (1, 'Aiko'), (2, 'Ren');
INSERT INTO loans VALUES
  (1, 'Kokoro', 1, '2026-11-02', '2026-11-16'),
  (2, 'Botchan', 2, '2026-11-20', NULL),
  (3, 'No Longer Human', 1, '2026-12-01', NULL),
  (4, 'Kokoro', 2, '2026-12-05', NULL);
SELECT title, friend_id, lent FROM loans
WHERE returned IS NULL
ORDER BY lent;
SELECT title, lent, returned FROM loans
WHERE friend_id = 1
ORDER BY lent DESC
LIMIT 2;

2. The count is 4.

3. Both are refused, and each ERROR names its rule:
   loans_friend_id_fkey, because key (friend_id)=(9) is not
   present in table "friends"; and loans_check, because the row
   would hold a return on 2026-11-01 for a loan of 2026-11-20.

4.       title      | friend_id |    lent
   -----------------+-----------+------------
    Botchan         |         2 | 2026-11-20
    No Longer Human |         1 | 2026-12-01
    Kokoro          |         2 | 2026-12-05
   (3 rows)

         title      |    lent    |  returned
   -----------------+------------+------------
    No Longer Human | 2026-12-01 |
    Kokoro          | 2026-11-02 | 2026-11-16
   (2 rows)

5. SELECT title, friend_id, current_date - lent AS days
   FROM loans WHERE returned IS NULL ORDER BY days DESC;

   Run on 31 December 2026 it showed 41 days for Botchan, 30 for
   No Longer Human and 26 for Kokoro. Your numbers are larger.

6. SELECT * FROM loans
   WHERE title = 'Botchan' AND returned IS NULL;

   One row, loan 2. Then, with the same WHERE:

   UPDATE loans SET returned = '2026-12-10'
   WHERE title = 'Botchan' AND returned IS NULL;

   The server says UPDATE 1. The list of books that are out now
   has two rows: No Longer Human and Kokoro. Running the file
   again brings Botchan's loan back as it was, since the file
   builds everything anew.
```

## quiz
```quiz
q: A SQL table of loans has a column `returned`, a date. Why is NULL the right content while a book is still out, and which condition finds those books?
a: The day of return is not known yet, and NULL is the mark for a value that is not known. No made-up date has to stand in for it. `WHERE returned IS NULL` finds the books that are out; `= NULL` would find nothing.
```

```quiz
q: A table has `returned date CHECK (returned >= lent)`. A new loan goes in with returned NULL. Does the CHECK refuse it, and why is that what you want?
a: No. With a NULL the test is unknown, and a CHECK refuses only what is false. So a loan can be stored before the book is back, and the rule starts to bite at the moment a real date is put in.
```

```quiz
q: Why does a table of loans get an id of its own as primary key, and not the pair of friend and title?
a: A primary key may never repeat, and the same friend can borrow the same book a second time. That would be the same pair twice. A number that names the loan itself never repeats.
```

```quiz
q: In PostgreSQL an INSERT gives a date as 2026-12-01 with no quotes. What does the server make of it?
a: A subtraction: 2026 minus 12 minus 1, the whole number 2013. A date column refuses it, because a whole number is not a date. A date is written in single quotes: '2026-12-01'.
```

```quiz
q: Four loans are written in one SQL INSERT, and one of them names a friend who does not exist. How many loans are stored?
a: None. A statement is all or nothing, so the foreign key error for one row undoes the whole INSERT. Put a doubtful row in a statement of its own.
```

```quiz
q: Why build a file of SQL in pieces, running it after each piece, and why must it begin by dropping its tables?
a: After each run a new ERROR can only come from the lines added last, so it is found at once. The file can be run again and again only if it first removes what the last run made; otherwise CREATE TABLE fails and the rows pile up.
```

## mistakes
- Dropping `friends` before `loans`. It is refused, because a constraint of `loans` depends on it. Name `loans` first, or both in one DROP.
- A date without quotes. `2026-12-01` is a sum, 2013, and the INSERT fails because a whole number is not a date. Write `'2026-12-01'`.
- `WHERE returned = NULL` to find what is out. It finds nothing and reports no error. Write `returned IS NULL`.
- Marking a return with an UPDATE that has no WHERE. Every loan gets that day of return, also those that ended earlier. Write the WHERE as a SELECT first, and read the count after the UPDATE.
- Writing ORDER BY before WHERE. It is a syntax error. The written order is WHERE, ORDER BY, LIMIT.

## recap
- Ask of every fact what it is about: that decides the tables, and each table gets a key.
- NULL stands for "not known yet"; IS NULL finds it, and constraints let it pass until a real value comes.
- Each rule refuses one kind of nonsense: NOT NULL a hole, REFERENCES a loan to nobody, CHECK a return before the loan.
- WHERE, ORDER BY and LIMIT turn the table into an answer: keep the rows, sort them, cut the list.
- Build a file in pieces, run it after each, and let it begin by dropping what it makes.

## next
Next: JOIN, which puts a loan and the name of its friend side by side, so that one query can answer with names where this project gave numbers.
