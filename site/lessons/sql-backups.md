---
id: sql-backups
title: pg_dump keeps a copy, psql puts it back
part: programming
order: 920
minutes: 28
needs: [sql-transactions]
---
## idea
A transaction guards the data against a crash. It does not guard it against you. A `DELETE` with a wrong WHERE, committed, is as lasting as any other change, and a dead disk takes everything at once. The cure is the one for your own files: a second copy, made at a known moment, kept apart, and proven by bringing it back.

But the copy cannot be made with `cp`. The tables are files under `/var/lib/postgresql18` that belong to the user `postgres`. The server changes them while it runs, so files copied one after another would show different moments. And they fit only the same version of PostgreSQL. The way through is the one you always use: ask the server.

```term pg_dump
a client program, like psql. It connects, reads one database, and writes a file of SQL statements that build that database again: the tables, their rows, their keys. `-f` names the file and `-t` picks a single table.
```

```term restore
bringing data back from a backup. For a dump it means running the file with psql in an empty database.
```

```term COPY
the statement a dump uses to load rows: `COPY table (columns) FROM stdin;`, then one line for each row with tabs between the values, then a line `\.` to end. It loads many rows much faster than one INSERT for each.
```

A server holds many databases, each a world of its own. `createdb name` makes an empty one, `dropdb name` removes one with all it holds, and `psql -d name` connects to it. So a dump can be tried out beside the real data, without touching it.

A dump you have never restored is a hope. The proof is a second database, built from nothing but the file, that answers your queries as the first one does.

## example
Start with one table, to see what a dump is. `grep -v` shows the lines that do not match, and each `-e` gives one more pattern: here the comments, the empty lines, and the lines that only prepare the connection.

```bash
cd ~/code/sql
psql -q -f wallets.sql
pg_dump -t wallets -f wallets-backup.sql
grep -v -e '^--' -e '^$' -e '^SET' -e '^SELECT' wallets-backup.sql
```

```output
\restrict tpcSOBhPDpRfRGBiTBjfkctmYALycZx07MdatH9ZauyiQbeqQyUlSaFn7CKuc5y
CREATE TABLE public.wallets (
    name text NOT NULL,
    coins integer NOT NULL,
    CONSTRAINT wallets_coins_check CHECK ((coins >= 0))
);
ALTER TABLE public.wallets OWNER TO you;
COPY public.wallets (name, coins) FROM stdin;
Aiko	100
Ken	20
\.
ALTER TABLE ONLY public.wallets
    ADD CONSTRAINT wallets_pkey PRIMARY KEY (name);
\unrestrict tpcSOBhPDpRfRGBiTBjfkctmYALycZx07MdatH9ZauyiQbeqQyUlSaFn7CKuc5y
```

It is the table, written as the statements that make it: the columns and the CHECK, the two rows, and last the primary key. `public.wallets` is the table's full name; a later lesson says what `public` is. The first and last lines are for psql: between them it obeys none of its own backslash orders, so a dump cannot make psql run a program or read another file. The long word is random and differs in every dump.

Now lose the table, and bring it back from the file:

```bash
psql -c "DROP TABLE wallets"
psql -q -f wallets-backup.sql
psql -c "SELECT * FROM wallets ORDER BY name"
```

```output
DROP TABLE
 set_config
------------

(1 row)

 name | coins
------+-------
 Aiko |   100
 Ken  |    20
(2 rows)
```

The small table headed `set_config` is the answer to one of the preparing lines, not an error. Next, the whole database, restored into a new one. `> /dev/null` throws the answers away; errors travel on stderr and would still show.

```bash
pg_dump -f backup.sql
createdb restored
psql -q -d restored -f backup.sql > /dev/null
psql -d restored -c "SELECT count(*) FROM readings"
```

```output
 count
--------
 100000
(1 row)
```

No error, and the largest table is complete in a database that did not exist a minute ago. `psql -d restored` and `\dt` show every table.

Now the case that surprises. Run the same restore a second time, and count the lines that say ERROR. Then count the rows of two tables. Guess both counts first.

```bash
psql -q -d restored -f backup.sql 2>&1 | grep -c ERROR
psql -d restored -c "SELECT count(*) FROM wallets"
psql -d restored -c "SELECT count(*) FROM readings"
```

The first number depends on your tables; here it was 39. The counts:

```output
 count
-------
     2
(1 row)

 count
--------
 200000
(1 row)
```

psql goes on after an error, as it always has. Every CREATE TABLE was refused, because the table exists. For `wallets` the COPY was refused too: its primary key found the names already there. `readings` has no key, so nothing stopped 100000 rows from going in a second time. A restore into a database that is not empty is not refused, and it is not right.

## deeper
A dump of a whole database is written in an order, and each part of the order has a reason:

```picture
 backup.sql

 1  CREATE TABLE ...       every table, bare: columns, types, CHECK
 2  COPY ... FROM stdin    the rows of every table
 3  ADD CONSTRAINT ...     primary keys and UNIQUE
    CREATE INDEX ...       your own indexes
 4  ADD CONSTRAINT ...     foreign keys, last of all
```

The keys come after the rows because of what an index costs. Putting each row into the tree as it arrives is the slow way. Building the whole tree once, from all the rows, is far cheaper. The foreign keys come last so that the order of the tables does not matter: you had to make `authors` before `books`, and the dump would have to sort every table that way. With the rule added at the end, all rows are there when it is first checked.

pg_dump does its reading inside one transaction, and asks the server to keep showing it the database as it was at the moment it began. Other connections go on working meanwhile, and nothing they commit reaches the file. So the file shows one moment, and a book in it never points at an author who came later. pg_dump only reads, and a reader neither waits for writers nor makes them wait.

The second restore went wrong halfway. A transaction prevents that: `psql -1 -d restored -f backup.sql` runs the whole file as one transaction. The first error then undoes everything, and the database is left as it was.

What the file does not hold: the server's other databases, and its list of users. `pg_dumpall` writes everything the server has. And because the file is plain SQL, a newer PostgreSQL can read it, which the files in `/var/lib/postgresql18` do not allow. The usual way to a new major version is a dump and a restore.

`backup.sql` lies on the same disk as the database. It guards against a wrong DELETE and not against the death of the disk. Copy it where your other backups go.

## exercise
Work in `~/code/sql`. Start with a clean copy: `dropdb restored`, `createdb restored`, then `psql -q -d restored -f backup.sql > /dev/null`.

1. Predict the number, then check it against `\dt` in psql: `grep -c '^COPY' backup.sql`
2. Prove the restore with a query that needs keys and rows to fit: `psql -q -d restored -f longest.sql`. Predict the answer.
3. The accident: `psql -c "UPDATE wallets SET coins = 0"`. Predict what `psql -d restored -c "SELECT * FROM wallets"` shows now.
4. Predict, then try to repair your own database with `psql -q -f wallets-backup.sql`. How many coins has Aiko afterwards? Then repair it properly.
5. Predict the count, then change one thing: restore `backup.sql` into `restored` once more, this time with `-1` after `psql`. Then run `psql -d restored -c "SELECT count(*) FROM flat"`. The table `flat` has no key and holds three songs.
6. Remove the proof with `dropdb restored`.

```hint
A database is a world of its own: a change in one never shows
in another. A dump only adds: it makes tables and loads rows,
and it removes nothing that is already there. With -1 the file
is one transaction.
```

```answer
1. One COPY for each table, also for an empty one: the same
   number as the rows of \dt. Here it was 12.

2. The three rows you know: Natsume Soseki with I Am a Cat,
   470; Osamu Dazai with No Longer Human, 177; Ryunosuke
   Akutagawa with Rashomon, 32. The join works in restored, so
   the rows and the ids they point at came through together.

3. Aiko 100 and Ken 20. restored is another database, built
   from the file. Nothing done in your own database reaches it.

4. Three errors, and Aiko still has 0:

   ERROR:  relation "wallets" already exists
   ERROR:  duplicate key value violates unique constraint
           "wallets_pkey"
   ERROR:  multiple primary keys for table "wallets" are not
           allowed

   The table was there, so its rows with coins 0 were in the
   way of the rows from the file. Remove it first:

   psql -c "DROP TABLE wallets"
   psql -q -f wallets-backup.sql

   Now Aiko has 100 and Ken 20.

5. Still 3. The first statement that fails is the CREATE TABLE
   of the first table. Every later statement answers "current
   transaction is aborted", and at the end everything is
   rolled back. Without -1 the count would be 6.
```

## quiz
```quiz
q: Why is a PostgreSQL database not backed up by copying the server's files with cp while the server runs?
a: The server changes those files all the time, so files copied one after another show different moments and do not fit together. They also belong to another user and suit only the same version. pg_dump asks the server instead and gets the state of one moment as SQL.
```

```quiz
q: What does the file written by pg_dump contain, and how is it turned back into a database?
a: SQL statements that build the database again: CREATE TABLE for each table, COPY with the rows, then the keys, indexes and foreign keys. Running the file with psql in an empty database, `psql -d name -f file.sql`, makes it all anew.
```

```quiz
q: A pg_dump file is restored with psql into a database that already holds the same tables. Why is the result worse than a plain failure?
a: psql goes on after each error. CREATE TABLE is refused, and COPY is refused where a key catches the repeated rows, but a table with no key takes all its rows a second time. The database ends up half changed. Restore into a new, empty database, or with `psql -1`.
```

```quiz
q: In a pg_dump file the rows of each table are loaded first, and the primary keys and foreign keys are added only afterwards. Give the reason for each.
a: A key's index is built once from all the rows, which is much cheaper than changing it for every row loaded. Foreign keys come last so that the tables can be loaded in any order: when the rule is added, every row it points at is already there.
```

```quiz
q: Other programs write to a database while pg_dump is reading it. Can the file hold a book whose author was not yet dumped, and does pg_dump block those programs?
a: No to both. pg_dump reads inside one transaction that keeps seeing the database as it was when the dump began, so the file shows a single moment. It only reads, and readers neither wait nor make writers wait.
```

```quiz
q: You have a dump file in the same folder tree as your work, on the PC's only disk. Which accidents does it cover, and which not?
a: It covers a wrong DELETE or DROP TABLE: the data can be rebuilt from the file. It does not cover the loss of the disk or the PC, which takes the file as well. A backup must also be kept apart from the original.
```

## mistakes
- Never restoring. A dump that was cut short, or made from the wrong database, looks like any other file. Restore it into a new database and run a query there.
- Restoring into a database that still has the tables. Errors scroll past, and tables without a key take their rows twice. Use a new database, or drop the table first.
- Reading the small `set_config` table during a restore as an error. It is the answer to one of the dump's own preparing lines. Errors start with `ERROR:`.
- A wrong name after `-t`. pg_dump says `no matching tables were found` and writes no file. `psql -c '\dt'` lists the names.
- Thinking one dump holds everything. It holds one database, and none of the server's users. `pg_dumpall` writes them all.

## recap
- pg_dump asks the server for one database as it is at one moment and writes it as a file of SQL: tables, rows, then keys.
- `psql -d name -f file.sql` in a new, empty database builds it again; that restore is the proof of the backup.
- A dump only adds. In a database that is not empty it half fails and may load rows twice; `psql -1` makes the restore all or nothing.
- The file is plain SQL, readable by you and by a newer PostgreSQL.
- Keep a copy of the file away from the disk the database is on.

## next
Next: psycopg, with which a Python program sends its own SQL to the server and keeps the values apart from the statement.
