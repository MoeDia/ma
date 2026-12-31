---
id: sql-transactions
title: "BEGIN, COMMIT, ROLLBACK: all or nothing"
part: programming
order: 910
minutes: 30
needs: [sql-indexes-explain]
---
## idea
One statement is all or nothing: you saw an INSERT of several rows refused whole because of one bad row. But some changes take several statements. Moving 30 coins from Aiko to Ken is two UPDATEs, one that takes and one that gives. If the program, the connection or the power fails between the two, 30 coins have left one wallet and reached no other. No constraint can catch that, because each row on its own looks fine.

```term transaction
a run of statements that the server treats as one change: all of them happen, or none does. `BEGIN;` starts one.
```

```term COMMIT
ends a transaction and makes all its changes real at one moment: lasting, and visible to everybody.
```

```term ROLLBACK
ends a transaction and throws all its changes away, as if none of its statements had run.
```

A transaction makes three promises.

All or nothing. If a statement inside fails, the server refuses every later statement of the transaction, and a COMMIT at its end is answered with ROLLBACK. If the connection dies before COMMIT, the server rolls back by itself.

Nobody sees the half. Until COMMIT, the changes show only in the connection that made them. Every other connection sees the rows as the last commit left them, never the state between the two UPDATEs.

What is committed stays. Once the server has answered COMMIT, the change survives a crash or a power cut one second later.

With no BEGIN, each statement is a transaction of its own, committed the moment it ends. That is the "all or nothing" of a single statement, and it is why everything you did so far was kept at once.

The prompt of psql shows where you stand: `=#` outside a transaction, `*#` inside one, and `!#` inside one that has failed.

## example
Two wallets, and a rule that no wallet goes below zero. In `~/code/sql`, save this as `wallets.sql`:

```sql
DROP TABLE IF EXISTS wallets;
CREATE TABLE wallets (
  name  text PRIMARY KEY,
  coins int NOT NULL CHECK (coins >= 0)
);
INSERT INTO wallets VALUES ('Aiko', 100), ('Ken', 20);
```

```bash
cd ~/code/sql
psql -q -f wallets.sql
psql
```

Try to move 500 coins from Aiko, who has 100, and give to Ken first. Guess what Ken has at the end:

```sql
BEGIN;
UPDATE wallets SET coins = coins + 500 WHERE name = 'Ken';
UPDATE wallets SET coins = coins - 500 WHERE name = 'Aiko';
SELECT * FROM wallets;
COMMIT;
SELECT * FROM wallets ORDER BY name;
```

The long lines are folded here:

```output
BEGIN
UPDATE 1
ERROR:  new row for relation "wallets" violates check constraint
        "wallets_coins_check"
DETAIL:  Failing row contains (Aiko, -400).
ERROR:  current transaction is aborted, commands ignored until end
        of transaction block
ROLLBACK
 name | coins
------+-------
 Aiko |   100
 Ken  |    20
(2 rows)
```

Ken's 500 were given: the server said `UPDATE 1`. Then Aiko's UPDATE broke the CHECK. From there the transaction was lost, the SELECT inside it was refused, and COMMIT was answered with ROLLBACK. Ken has 20 again. Without BEGIN he would have kept 520, coins made from nothing.

Now the case that surprises: two connections. Stay in this psql and start a transfer, but do not finish it:

```sql
BEGIN;
UPDATE wallets SET coins = coins - 30 WHERE name = 'Aiko';
SELECT * FROM wallets ORDER BY name;
```

```output
BEGIN
UPDATE 1
 name | coins
------+-------
 Aiko |    70
 Ken  |    20
(2 rows)
```

Press Super+Enter for a second terminal, type `psql` there, and ask the same question. Guess first:

```sql
SELECT * FROM wallets ORDER BY name;
```

```output
 name | coins
------+-------
 Aiko |   100
 Ken  |    20
(2 rows)
```

The second connection sees 100. The 70 exists, but it is not committed. Still in the second terminal, take 50 from Aiko:

```sql
UPDATE wallets SET coins = coins - 50 WHERE name = 'Aiko';
```

Nothing comes back, not even a prompt: the statement waits. Go to the first terminal and finish the transfer:

```sql
UPDATE wallets SET coins = coins + 30 WHERE name = 'Ken';
COMMIT;
```

At that moment the second terminal answers `UPDATE 1`. Ask it for the wallets again:

```output
 name | coins
------+-------
 Aiko |    20
 Ken  |    50
(2 rows)
```

Aiko has 100 - 30 - 50. The second UPDATE waited for the first transaction to end and then took its 50 from the committed 70. Neither change was lost.

## deeper
How can one row show 70 to one connection and 100 to another? You met the mechanism with ORDER BY: an UPDATE never changes a row where it lies. It writes a new copy and leaves the old one in place. Each copy carries the number of the transaction that wrote it, and a reader accepts only copies whose transaction has committed.

```picture
 first connection       copies of Aiko's row      second connection

 BEGIN;                 100   committed
 UPDATE ... - 30        100   committed      -->  SELECT sees 100
                         70   by 1298, open
 SELECT sees 70                                   UPDATE ... - 50
                                                  waits for 1298
 COMMIT;                100   dead
                         70   by 1298, committed  wakes: 70 - 50
                         20   by 1299, committed  SELECT sees 20
```

COMMIT copies nothing. It records one fact, "transaction 1298 committed", and from then on every statement accepts that transaction's copies. That is why all its changes appear at one moment. ROLLBACK is as cheap: the copies stay unaccepted for ever. The number is a hidden column of every row:

```sql
SELECT xmin, name, coins FROM wallets ORDER BY name;
```

```output
 xmin | name | coins
------+------+-------
 1299 | Aiko |    20
 1298 | Ken  |    50
(2 rows)
```

This was asked after the example. Ken's copy was written by the transfer of the first terminal. Aiko's last copy was written by the UPDATE of the second, a transaction of its own. Your numbers differ.

A reader never waits, since an accepted copy is always there. A writer waits only for a row that an open transaction has changed, until that transaction ends. So an open transaction should be short: a `BEGIN` left open in a forgotten terminal holds up every program that wants to change those rows.

Lasting is the promise that costs most. You know that written text first waits in a buffer in memory, and that the kernel keeps written pages in memory for a while. A power cut loses both. So the server keeps a second file, the write-ahead log, to which it only adds at the end. At COMMIT it adds a record of the transaction's changes there, asks the kernel to put it on the disk itself, and answers only when that is done. The table's own files are brought up to date later. After a power cut the server reads the log at its next start and repeats whatever the table files lack. Changes with no commit record in the log stay unaccepted.

A test server that was stopped dead, with one transfer committed and another still open, wrote `database system was not properly shut down; automatic recovery in progress` into its log at the next start. The committed transfer was there, and nothing of the open one.

## exercise
Work in `~/code/sql`.

1. Copy the file with `cp wallets.sql transfer.sql` and add two transfers, each between BEGIN and COMMIT. The first moves 30 coins from Aiko to Ken. The second moves 500 and gives to Ken first. End with `SELECT * FROM wallets ORDER BY name;`. Predict the coins of both, then run `psql -f transfer.sql`, without `-q`, and read every line.
2. Predict, then change one thing: take the BEGIN and the COMMIT away from the second transfer and run the file again. How many coins has Ken?
3. Put them back and run the file. In psql, predict whether the table is there at the end: `BEGIN;` then `DROP TABLE wallets;` then `ROLLBACK;`
4. Predict the count at the end. In psql: `BEGIN;` then `DELETE FROM wallets;` then `SELECT count(*) FROM wallets;`. Leave with `\q`, with no COMMIT. Start psql again and count.
5. With two terminals: in the first, `BEGIN;` and `DELETE FROM wallets;`. Predict what `SELECT count(*) FROM wallets;` answers in the second. Then end the first with `ROLLBACK;`.

```hint
A transfer is BEGIN; one UPDATE that takes; one UPDATE that
gives; COMMIT. After an error inside a transaction, nothing of
it is kept, also what worked before the error. Outside a
transaction, each statement is kept or refused alone.
```

```answer
1. The lines added to transfer.sql:

   BEGIN;
   UPDATE wallets SET coins = coins - 30 WHERE name = 'Aiko';
   UPDATE wallets SET coins = coins + 30 WHERE name = 'Ken';
   COMMIT;
   BEGIN;
   UPDATE wallets SET coins = coins + 500 WHERE name = 'Ken';
   UPDATE wallets SET coins = coins - 500 WHERE name = 'Aiko';
   COMMIT;
   SELECT * FROM wallets ORDER BY name;

   The screen shows BEGIN, UPDATE 1, UPDATE 1, COMMIT for the
   first transfer. For the second: BEGIN, UPDATE 1, the ERROR
   of wallets_coins_check with the failing row (Aiko, -430),
   and ROLLBACK as the answer to COMMIT. Then:

    name | coins
   ------+-------
    Aiko |    70
    Ken  |    50
   (2 rows)

   The first transfer is kept, the second is undone whole.

2. Ken has 550 and Aiko 70. Each UPDATE is now a transaction
   of its own. Ken's was committed as it ended, and only
   Aiko's was refused: 500 coins from nothing.

3. The table is there, with its rows. In PostgreSQL even
   DROP TABLE and CREATE TABLE are part of the transaction and
   are undone by ROLLBACK.

4. Inside the transaction the count is 0. After psql is
   started again it is 2. The connection ended with the
   transaction still open, so the server rolled it back.

5. 2. The DELETE is not committed, so the second connection
   still accepts the old copies of both rows. After the
   ROLLBACK nothing has changed for anybody.
```

## quiz
```quiz
q: A program moves money with two SQL UPDATEs, one that takes from an account and one that gives to another. What can go wrong without a transaction, and what does BEGIN ... COMMIT change?
a: If the program or the PC stops between the two, or the second UPDATE is refused, the first has already been kept: money is gone or made from nothing. Inside one transaction both are kept together at COMMIT, or neither is.
```

```quiz
q: In PostgreSQL, the second of three statements inside a transaction fails. What happens to the third, and what does the server answer to COMMIT?
a: The third is refused with "current transaction is aborted", and COMMIT is answered with ROLLBACK. Nothing of the transaction is kept, also not the first statement, which had worked.
```

```quiz
q: Connection A has changed a row inside a transaction and has not committed. What does connection B get when it reads that row, and what when it tries to UPDATE it?
a: Reading, B sees the row as it was at the last commit, at once: the new copy is not accepted until A commits. Its UPDATE waits until A's transaction ends, then works from whatever was committed.
```

```quiz
q: PostgreSQL has answered COMMIT, and one second later the power fails. Is the change kept, and what did the server do to be sure?
a: It is kept. Before answering, the server added a record of the transaction to its write-ahead log and had it put on the disk itself, not left in memory. At the next start it reads the log and repeats what the table files lack.
```

```quiz
q: You never typed BEGIN, and an UPDATE that should change a thousand rows fails at row 900. Are the first 899 rows changed?
a: No. Without BEGIN each statement is a transaction of its own: it is committed whole when it ends, or rolled back whole when it fails.
```

```quiz
q: A psql window is left open overnight with a transaction that has updated some rows and was never committed. What do other programs notice, and why?
a: Reads work and show the old values. But any program that tries to change one of those rows waits, for hours: a writer must wait until the transaction that changed the row ends. Keep transactions short and end each one.
```

## mistakes
- Typing on after an error inside a transaction. Every statement is refused with `current transaction is aborted`. Type `ROLLBACK;` and start again from BEGIN.
- Leaving a transaction open. The prompt `*#` says so. Nobody else sees the changes, the rows are held against other writers, and when psql ends without COMMIT everything is rolled back.
- A file with BEGIN and no COMMIT. psql reaches the end of the file and leaves, the server rolls back, and no error is shown. Count: one COMMIT for each BEGIN.
- Expecting ROLLBACK to undo a COMMIT. After COMMIT the change is real for everybody, and ROLLBACK only says there is no transaction in progress. Try a risky change inside BEGIN, look with SELECT, and decide then.
- Putting two statements that belong together outside a transaction because each "works". Each is then kept alone, and a failure between them leaves half a change.

## recap
- A transaction is a run of statements between BEGIN and COMMIT that happens completely or not at all; ROLLBACK, an error or a lost connection undoes all of it.
- Until COMMIT, only the connection that made the changes sees them; all others see the last committed state.
- A reader never waits. A writer waits for a row that an open transaction has changed.
- COMMIT answers only after a record of the changes is on the disk in the write-ahead log, so a committed change survives a power cut.
- Without BEGIN, every statement is its own transaction.

## next
Next: pg_dump, which writes a whole database into one file of SQL, and the proof that the file can build it again.
