---
id: sql-first-select
title: A table, and the question you ask it
part: programming
order: 820
minutes: 28
needs: [reading-docs]
---
## idea
You already keep data: a list of dictionaries in Python, saved as JSON or CSV. That works while one small program owns the file. It stops working as the data grows and is shared. Every question is a loop you write yourself. The whole file is read to find one row. Nothing stops a row with a misspelt key, or a year written as a word. And two programs that write the file at the same moment spoil it.

A database server takes these problems off you. It is a service that keeps the data on disk, checks every row on its way in, and answers the questions of many programs at once.

```term database
a named set of tables that a database server keeps on disk. On this PC the server is PostgreSQL.
```

```term table
a set of rows that all have the same named columns, and each column holds one type of value. One row holds one thing, here one book. Think of a list of dictionaries in which every dictionary must have the same keys.
```

You do not tell the server how to find rows. You describe the rows you want, and the server decides how to get them.

```term SQL
the language in which you describe to a database what you want. `SELECT title FROM books;` is one statement of it. A semicolon ends a statement.
```

```term query
a statement that asks for rows. Its answer is a table too: rows with named columns.
```

```term SELECT
`SELECT list FROM table`: FROM names the table whose rows are read, and the list says what to show for each of those rows. `SELECT *` shows every column.
```

SELECT is written first, but FROM is worked out first. The server takes the rows of the table, and then works the list out once for every row. An item of the list may be a column, a calculation such as `year + 1`, or a plain value. `AS` gives a column of the answer a name.

```term psql
the terminal program that sends your SQL to the PostgreSQL server and draws the answer. It is a client: it holds no data itself.
```

SQL's own words may be typed in small letters. Capitals keep them apart from your names. Text goes in single quotes: `'Kokoro'`.

## example
First, the one-time setup. PostgreSQL is installed, and its service, `postgresql18`, is off until you link it. Press Super+Enter: a terminal opens. Type each line and press Enter.

```bash
sudo ln -s /etc/sv/postgresql18 /var/service/
sudo sv status postgresql18
sudo -u postgres createuser --superuser "$USER"
createdb "$USER"
```

- The first line links the service into `/var/service`. runit starts it within a few seconds, and again at every boot. The very first start also makes the server's files in `/var/lib/postgresql18`.
- The second shows its state. Wait until the answer starts with `run:`. If it says `down:`, wait a few seconds and ask again.
- The third makes you a user of the server, under your login name. The server keeps its own list of users, and at first only the system user `postgres` is on it, hence `sudo -u postgres`. A warning that it could not change directory is harmless.
- The fourth makes a database with your name. `psql` with no arguments opens the database named like you.

To undo it later: `sudo rm /var/service/postgresql18` removes the link and stops the server. The data stays in `/var/lib/postgresql18`, and the `ln -s` line brings the server back.

Now three books go into a table, and one query asks for two of its columns. Make a folder and open a file:

```bash
mkdir -p ~/code/sql && cd ~/code/sql
nvim first.sql
```

```sql
DROP TABLE IF EXISTS books;
CREATE TABLE books (title text, author text, year int);
INSERT INTO books VALUES
  ('No Longer Human', 'Osamu Dazai', 1948),
  ('The Book of Five Rings', 'Miyamoto Musashi', 1645),
  ('Kokoro', 'Natsume Soseki', 1914);
SELECT title, year FROM books;
```

Save it and run it. `-f` reads statements from a file, and `-q` keeps psql quiet about each step, so you see only the answer:

```bash
psql -q -f first.sql
```

```output
         title          | year
------------------------+------
 No Longer Human        | 1948
 The Book of Five Rings | 1645
 Kokoro                 | 1914
(3 rows)
```

`CREATE TABLE` named three columns and gave each a type: `text` holds words, `int` holds whole numbers. `INSERT` put in three rows, each with its values in the order of the columns. The `SELECT` read every row of `books` and showed two columns of each. `DROP TABLE IF EXISTS` removes the table of an earlier run, so the file can be run again and again. On the very first run there is nothing to remove, and psql prints a NOTICE that says so.

Now the case that surprises. Start psql with no file: type `psql`. The prompt becomes your name and `=#`. The table is still there, because the server keeps it, not the psql that made it. Guess how many rows this answers with, and what the first column is called:

```sql
SELECT 'mine', year + 1 AS next FROM books;
```

```output
 ?column? | next
----------+------
 mine     | 1949
 mine     | 1646
 mine     | 1915
(3 rows)
```

Three rows, though `'mine'` is in no row of the table. FROM gave three rows, and the list was worked out once for each. A value with no name of its own gets the name `?column?`. Type `\q` to leave psql.

## deeper
Two programs took part in every answer you saw:

```picture
 your terminal                        service postgresql18

 +--------+  SELECT title FROM books; +------------------------+
 |  psql  | ------------------------> | postgres, the server   |
 |        |                           |  1 checks the words    |
 |        |                           |    and the names       |
 |        |                           |  2 decides how to get  |
 |        |  the rows of the answer   |    the rows            |
 |        | <------------------------ |  3 reads the table     |
 +--------+                           +-----------+------------+
  draws the lines                                 |
  and "(3 rows)"                      /var/lib/postgresql18
```

psql sends the text of your statement and waits. The two talk through the file `/tmp/.s.PGSQL.5432`, a meeting point for programs on the same PC. The server also listens on port 5432 of localhost, the kind of door you met with ports. For each psql that connects, the server starts one process of its own to serve it.

Step 1 happens before any row is read. A wrong word or an unknown name is refused there, and the server points at the place:

```sql
SELECT titel FROM books;
```

```output
ERROR:  column "titel" does not exist
LINE 1: SELECT titel FROM books;
               ^
HINT:  Perhaps you meant to reference the column "books.title".
```

Step 2 is what "describe, do not tell how" means. With three rows there is one sensible way: read them all. With a million rows the server may choose another way, and your query stays the same. Later lessons show its choices.

The tables are files under `/var/lib/postgresql18`, and they belong to the user `postgres`. You cannot read them, and they are not text. The only way to the data is to ask the server. That is why psql fails when the service is down, and why the server needed to learn your name first.

Lines that start with a backslash are not SQL. They are orders to psql itself and take no semicolon: `\d books` describes a table, `\dt` lists your tables, `\q` leaves.

The order "FROM, then the list for every row" says what the answer must be. The server may take any shortcut that gives the same answer.

## exercise
Work in `~/code/sql`.

1. Predict first: in psql, what does `SELECT 6 * 7;` answer, how many rows, and what is the column called? Try it. Then make the column's name `answer`.
2. Still in psql, type `\d books`. Which type does it show for `year`? Leave with `\q`.
3. Copy the file with `cp first.sql shelf.sql`. In `shelf.sql`, change the last line so that it shows title and author. Run it with `psql -q -f shelf.sql`.
4. Predict, then change one thing: make the last line `SELECT title, 2026 - year AS age FROM books;`. What does the row of Kokoro show?
5. Predict: put the line `SELECT titel FROM books;` above the last line and run the file. Does the last query still answer?

```hint
A statement with no FROM is worked out once. A calculation has no
name until AS gives it one. For step 5: psql sends the statements
of a file one after another, and each gets its own answer.
```

```answer
1. One row, 42, in a column called ?column?. There is no table,
   so the list is worked out once.

   SELECT 6 * 7 AS answer;

    answer
   --------
        42
   (1 row)

2. integer, which is the full name of int. title and author
   show text.

3. The last line of shelf.sql:

   SELECT title, author FROM books;

   Three rows, each title next to its author.

4.          title          | age
   ------------------------+-----
    No Longer Human        |  78
    The Book of Five Rings | 381
    Kokoro                 | 112
   (3 rows)

   The sum is worked out once for each row, with that row's year.

5. Yes. psql prints

   psql:shelf.sql:7: ERROR:  column "titel" does not exist

   with the name of the file and the number of the line, and then
   goes on: the table of ages follows. A statement that fails does
   nothing, and the next one is sent as usual. So read every line
   that says ERROR, even when an answer comes after it.
```

## quiz
```quiz
q: A PostgreSQL table `books` holds three rows. How many rows does `SELECT 'hello' FROM books;` answer with, and why?
a: Three, each holding hello. FROM is worked out first and gives the three rows of the table; the list after SELECT is then worked out once for every row, whether or not it uses a column.
```

```quiz
q: In SQL you write no loop to find rows. Who decides how the rows are found, and what does that give you?
a: The server. A query only describes the rows wanted. The server checks it, chooses a way to get the rows and runs it, so the same query stays right when the table grows or the server finds a faster way.
```

```quiz
q: On this PC psql says: connection to server on socket "/tmp/.s.PGSQL.5432" failed. What is wrong, and how do you repair it?
a: The PostgreSQL server is not running. psql is only a client and holds no data; it needs the service. `sudo sv status postgresql18` shows the state, and `sudo sv up postgresql18` starts it.
```

```quiz
q: In PostgreSQL, `SELECT "Kokoro";` fails with: column "Kokoro" does not exist. Why, and what should have been typed?
a: Double quotes mark a name, such as a column's, so the server looked for a column called Kokoro. Text goes in single quotes: `SELECT 'Kokoro';`.
```

```quiz
q: In psql, `\dt` works at once, but `SELECT * FROM books` does nothing until you type a semicolon. Why the difference?
a: A line that starts with a backslash is an order to psql itself and ends with the line. Anything else is SQL for the server, and psql sends it only when a semicolon ends the statement.
```

```quiz
q: A file of SQL holds five statements, and the third has a misspelt column name. What does `psql -f` do with the fourth and fifth?
a: It runs them. psql sends the statements one by one; the third is refused with an ERROR that names the file and the line, and it changes nothing. The others run as usual.
```

## mistakes
- Forgetting the semicolon. psql waits for more, and its prompt changes from `=#` to `-#`. Type `;` and press Enter.
- Double quotes around text. `"Kokoro"` means a column called Kokoro, and the server says it does not exist. Text takes single quotes.
- Running psql while the service is down. It says it cannot connect to the server on the socket. Ask `sudo sv status postgresql18`; if it says `down`, run `sudo sv up postgresql18`.
- Leaving out `DROP TABLE IF EXISTS` and running the file a second time. `CREATE TABLE` fails because the table exists, and the `INSERT` adds the rows once more, so every book is there twice.
- Looking for the table as a file in `~/code/sql`. The `.sql` file holds only the statements. The rows live in the server's own files, and only the server reads them.

## recap
- A table is a set of rows of one shape, kept by a server: PostgreSQL, the service `postgresql18`.
- A query describes the rows you want; the server checks it, decides how to get them, and sends back a table.
- FROM is worked out first, then the list after SELECT, once for every row.
- psql is the client: it sends SQL that ends with a semicolon, and obeys backslash orders such as `\d` and `\q` itself.
- Text takes single quotes; double quotes mean a name.

## next
Next: WHERE, which is worked out between FROM and the list, and keeps only the rows that pass a test.
