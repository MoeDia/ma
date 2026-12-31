---
id: harmony-data-between
title: Harmony, data between programs
part: projects
order: 30
minutes: 28
needs: [harmony-same-program]
---
## idea
The map has one kind of line that goes across: bytes from one program to another, through something the kernel keeps. You have used four such things in four different tracks: a pipe in Bash, a file in Python, a socket, and a database. The problem of this lesson is how to choose between them, and what the two programs must agree on before the bytes mean anything.

Two questions are hidden in "how do I pass the data", and they have separate answers.

```term channel
the thing the bytes travel through: a pipe, a file or a socket. It decides who can find the data, whether both programs must be running, and whether anything is kept afterwards.
```

```term shape
the agreement about what the bytes mean: where one value ends and the next begins, which value is which, and whether `3` is a number or a letter. The channel knows nothing about it.
```

The channels differ in three ways.

- **A pipe** has no name. The two programs get its ends from the shell that starts them both. Both must be running, the bytes flow one way, and nothing is kept.
- **A file** has a path. The writer can finish and end before the reader starts, even days before. The data is kept until someone removes it.
- **A socket** has an address and a port, or a path. The two programs start separately, both must be running, and bytes flow both ways.

A database is not a fourth channel. It is a program at the end of a socket that keeps data in files and answers questions about it.

The shapes you know are fewer. Lines of text with a separator are the shape of the shell's tools. JSON is text with marks for strings, numbers, lists and names, which is why it survives values that lines cannot hold. A table in a database has a type for every column, and the server checks it.

```term jq
a program that reads JSON and prints the part you ask for. `.[3]` is the fourth item of a list, `.name` is the value under that name, and `add` sums a list.
```

Any shape can travel through any channel. Choosing well means choosing each for its own reason.

## example
A trip has three stops. A Lua program knows them and a Python program adds the nights. In `~/code/harmony`, save `stops.lua`:

```lua
local stops = { { "Kyoto", 3 }, { "Osaka", 2 }, { "Kobe", 1 } }
for _, s in ipairs(stops) do
    print(s[1] .. " " .. s[2])
end
```

And `nights.py`. A loop over `sys.stdin` gives one line of standard input each round:

```python
import sys

total = 0
for line in sys.stdin:
    stop, nights = line.split()
    total += int(nights)
print(total, "nights")
```

```bash
cd ~/code/harmony
lua stops.lua | python3 nights.py
lua stops.lua > stops.txt
python3 nights.py < stops.txt
```

```output
6 nights
6 nights
```

The same two programs used two channels, and neither was changed: each only reads place 0 or writes place 1. With the pipe they ran together. With the file, `lua` had ended before `python3` began. The shape was the same both times: one stop to a line, a space, then the nights as text, which `int` turns into a number.

Now the case that surprises. Add a fourth stop to the list in `stops.lua`, `{ "Mount Koya", 1 }`, and run the pipe again:

```output
Traceback (most recent call last):
  File "/home/you/code/harmony/nights.py", line 5, in <module>
    stop, nights = line.split()
    ^^^^^^^^^^^^
ValueError: too many values to unpack (expected 2, got 3)
```

The error is in the reader, and the cause is in the writer. The shape said "a space ends the name", and this name holds a space. Nothing in the pipe could have warned you: a channel carries bytes and checks nothing.

JSON marks where a string ends, so a space inside it is harmless. Python has a writer for it. Save `stops.py`:

```python
import json

stops = [
    {"stop": "Kyoto", "nights": 3},
    {"stop": "Osaka", "nights": 2},
    {"stop": "Kobe", "nights": 1},
    {"stop": "Mount Koya", "nights": 1},
]
print(json.dumps(stops))
```

```bash
python3 stops.py | jq -c '.[3]'
python3 stops.py | jq '[.[].nights] | add'
```

```output
{"stop":"Mount Koya","nights":1}
7
```

`-c` prints the answer on one line. `jq` is written in C and never saw Python. It read the same marks: quotes around text, none around numbers. `[.[].nights]` collects the nights into a list and `add` sums them, with no `int`, because the shape says they are numbers.

## deeper
```picture
            found by         both running?   keeps data   direction
 pipe       the shell hands  yes             no           one way
            both an end
 file       a path           no              yes          write, then
                                                          read later
 socket     address + port,  yes             no           both ways
            or a path
 database   a socket         the server      yes, typed   questions
                             always          and checked  and answers

 shapes, for any of them:  lines + separator | JSON | rows of a table
```

Under all four is what the lesson on system calls showed: `write` on a descriptor in one process, `read` in another, and the kernel in between. The table above is what is built on top.

Each shape has a price. Lines are free to write and every tool reads them, but the shape lives only in the two programs' heads. JSON carries its own marks, but each language needs a parser: Python has one built in, `jq` is one, and Lua and C on this PC have none, so there you would write or fetch one. A table is checked by the server, and costs a server.

What does the passing cost in time? One million numbers, summed, on the PC this was written on:

```picture
 lines through a pipe, summed by a Python loop       0.095 s
 the same lines from a file                          0.096 s
 one JSON list in a file, json.load, then sum        0.062 s
 rows sent from the database to the Python loop      0.143 s
 the database sums them itself (SELECT sum(n))       0.016 s
```

Read it with the last lesson in mind. Pipe and file cost the same: the channel is not what takes the time. The loop in Python is. JSON wins because its parser is C inside `python3`. The last line is the fastest because the data never moved. Only the question and a one-line answer crossed the socket, and the adding was done in C beside the data. When the data is large, send the question to the data.

Where the simple story ends: a file is not safe to read while another program writes it, because the reader may see half. A writer that matters writes to a new name and then renames it, which the kernel does in one step. A pipe holds about 64 KB and makes the writer wait. A socket is a stream with no borders between messages, so the two ends must agree on a mark, such as one JSON document to a line. The database handles all three for you, which is most of what its server is for.

## exercise
Work in `~/code/harmony`, with the fourth stop in `stops.lua`. If `psql` cannot connect, start the server with `sudo sv up postgresql18`.

1. Repair the shape and keep lines. In `stops.lua` put a tab, `"\t"`, between name and nights. In `nights.py` split with `line.rstrip("\n").split("\t")`. Predict what `lua stops.lua | python3 nights.py` prints now.
2. Make a table: `psql -c "CREATE TABLE stops (stop text, nights int)"`. The psql order `\copy stops from stdin` reads lines with tabs between the values and adds them as rows. Predict what `lua stops.lua | psql -c "\copy stops from stdin"` answers, then run it.
3. Ask from Bash. `-A` and `-t` make psql print bare values with no frame. Run `n=$(psql -Atc "SELECT sum(nights) FROM stops")` and `echo "$((n + 1))"`.
4. Predict, then change one thing: add a row whose nights is a word, with `psql -c "INSERT INTO stops VALUES ('Nara', 'two')"`. What does the server do, and what did the pipe do with a wrong shape in the example?
5. See the channel under the database: run `strace -e trace=connect psql -Atc "SELECT 1"` and read the line that ends in `= 0`.
6. Clean up with `psql -c "DROP TABLE stops"`.

```hint
For step 1, ask whether a tab can be part of a stop's name here.
For step 2, the Lua program does not know a database exists: what
does psql read from its place 0? For step 4, compare who noticed
the wrong shape, and when.
```

```answer
1. 7 nights. A tab ends the name now, and no name here holds a
   tab. The shape is still an agreement in two heads: a name with
   a tab in it would break it again.

2. COPY 4

   Three tracks in one line. Lua printed four lines to place 1,
   the pipe carried them, and psql sent them through its socket
   to the server, which stored four rows. Lines with tabs are
   the shape \copy reads.

3. 8. psql printed 7 and nothing else, $( ) caught it, and bash
   did the arithmetic. The sum was worked out by the server.

4. ERROR:  invalid input syntax for type integer: "two"
   LINE 1: INSERT INTO stops VALUES ('Nara', 'two')
                                             ^

   The server refuses the row, and psql ends with code 1. The
   table is as it was. The pipe took any bytes, and the mistake
   showed later, in the reader. Here the writer is told at once,
   because the shape is kept by the server, not by two programs
   that trust each other.

5. connect(3, {sa_family=AF_UNIX,
       sun_path="/tmp/.s.PGSQL.5432"}, 110) = 0

   strace prints it on one line. psql connected a socket to the
   file the server listens at. Every statement and every row
   then travels as bytes through that socket. Lines above it
   that end in ENOENT are psql looking for a helper service this
   PC does not run.

6. DROP TABLE
```

## quiz
```quiz
q: A Lua program prints lines and a Python program reads them, once through a pipe and once from a file the Lua program wrote earlier. Neither program was changed between the two runs. Why does that work?
a: Each program only writes to place 1 or reads from place 0. The shell decided what those places lead to before the programs started. Pipe and file are two channels for the same bytes, and the shape of the bytes, one item to a line, was the same.
```

```quiz
q: A program prints `name nights` on each line, separated by a space, and a second program splits each line at spaces. It fails on the line `Mount Koya 1`. Which of the two programs is wrong, and what does a pipe do about it?
a: Neither alone: the shape they agreed on cannot hold a name with a space, so the fault is in the agreement. The pipe does nothing about it, because a channel carries bytes and checks no shape. Use a separator that cannot occur in the data, or a shape with marks, such as JSON.
```

```quiz
q: When would you pass data through a file and not through a pipe, though both carry the same bytes?
a: When the two programs do not run at the same time, or the data must be kept: a file has a path and stays until it is removed, so the reader can come later or come again. A pipe has no name, needs both programs running, and keeps nothing.
```

```quiz
q: A table of a million numbers sits in PostgreSQL. Summing them with `SELECT sum(n)` takes far less time than fetching all rows into a Python loop that adds them. Give two reasons.
a: With `sum` only the question and one number cross the socket, so a million rows are never turned into text, sent and parsed. And the adding runs in the server's machine code beside the data, not as a million rounds of a Python loop.
```

```quiz
q: A Python program sends data as JSON to a program written in C. What does JSON save the two from agreeing on, and what does it cost the C program?
a: It saves them a private agreement about separators and kinds: JSON itself marks where a string ends, which values are numbers, and how lists and names nest. The cost is a parser. Python has one built in; the C program must bring one or write one.
```

```quiz
q: Is a PostgreSQL database another kind of channel beside pipes, files and sockets?
a: No. A client reaches it through a socket, and the server keeps the data in files. What it adds is a program in the middle: it checks every value against the type of its column, lets many programs read and write at once, and answers questions so that only the answer has to travel.
```

## mistakes
- Choosing a space or a comma as separator for data that may hold one. The reader then splits a value in two. Pick a separator the data cannot hold, such as a tab, or use JSON.
- Treating a number from a pipe as a number. Everything in lines is text until the reader converts it; `"10" < "9"` as text. Convert on reading, and expect the conversion to fail on bad input.
- Fetching every row to count or sum them in a loop. The whole table crosses the socket for one number. Let the server do it with `count` or `sum`.
- Reading a file that another program is still writing. You may get half of it. The writer should write to a new name and rename it over the old one when it is complete.
- Looking for the fault only in the program that printed the traceback. With a wrong shape the reader fails and the writer caused it. Look at the bytes in between: `| head` or `| od -c`.

## recap
- Passing data is two choices: a channel that carries bytes, and a shape that says what they mean.
- A pipe joins two running programs one way, a file keeps data for later, a socket joins separately started programs both ways.
- A channel checks nothing. Lines keep the shape in the programs' heads, JSON carries marks, a database table is checked by the server.
- A database is a server behind a socket that keeps typed data; asking it a question moves far less than fetching the rows.
- The time goes into parsing and looping, not into the channel: measure before blaming the pipe.

## next
Next, the C ABI: the agreement that lets code in one language call a function written in another inside one process, with no channel between them.
