---
id: sql-design
title: One fact in one place: designing tables
part: programming
order: 862
minutes: 28
needs: [sql-keys]
---
## idea
The last lesson kept authors in a table of their own and gave each book only a number. Why not write the author's name into every book's row? This lesson gives the reason, and a way to decide which tables to make.

The natural first design is one wide table, like one sheet of a CSV file. Take songs: each row holds the song, its length, its album, and the year the album came out. The fact "Morning came out in 2019" is then written once for every song on Morning, and three bugs follow:

- Change. Correct the year in one row and forget another, and the table says two things about one album.
- Removal. Delete the last song of an album, and the album's year is gone with it.
- Adding. An album cannot be stored before one of its songs is.

None of the constraints you know can repair this, because the fault is the repetition itself.

```term normalisation
designing tables so that each fact is written once. Every column of a table says something about that table's key and about nothing else. Whoever needs the fact points at it by its key.
```

The method is one question for each column: what is this a fact about? The length is about the song. The year is about the album, not the song, so albums get a table of their own.

```term one-to-many
a relation in which one row on one side belongs with many rows on the other: an album has many songs, and a song is on one album. The foreign key goes into the table on the many side.
```

```term many-to-many
a relation with many on both sides: a playlist holds many songs, and a song can be on many playlists. No single cell on either side can hold it.
```

```term joining table
a third table that stores a many-to-many relation as pairs. Each row holds two foreign keys and says one thing: this song is on this playlist. The pair is its primary key.
```

After the split, the foreign keys are the only link between the pieces. That is safe because the server never lets one dangle.

## example
First the wide table. In `~/code/sql`, save this as `flat.sql` and run it with `psql -q -f flat.sql`:

```sql
DROP TABLE IF EXISTS flat;
CREATE TABLE flat (song text, seconds int, album text, released int);
INSERT INTO flat VALUES
  ('Rain', 215, 'Morning', 2019),
  ('Tram', 187, 'Morning', 2019),
  ('Lanterns', 242, 'Evening', 2021);
SELECT * FROM flat;
```

```output
   song   | seconds |  album  | released
----------+---------+---------+----------
 Rain     |     215 | Morning |     2019
 Tram     |     187 | Morning |     2019
 Lanterns |     242 | Evening |     2021
(3 rows)
```

Now two ordinary changes. You learn that Morning came out in 2020, and you correct it in the row you happen to look at. Then you remove the song Lanterns. Type `psql`, and guess both answers first:

```sql
UPDATE flat SET released = 2020 WHERE song = 'Tram';
SELECT album, released FROM flat WHERE album = 'Morning';
DELETE FROM flat WHERE song = 'Lanterns';
SELECT released FROM flat WHERE album = 'Evening';
```

```output
UPDATE 1
  album  | released
---------+----------
 Morning |     2019
 Morning |     2020
(2 rows)

DELETE 1
 released
----------
(0 rows)
```

Every statement was accepted, and the table is now wrong twice. It gives two years for one album, and it has forgotten when Evening came out, though nobody asked it to.

Now the same data with each fact in one place. Save this as `music.sql` and run it with `psql -q -f music.sql`. The first run prints a NOTICE for each table that is not there yet; the first two names are for tables the exercise adds.

```sql
DROP TABLE IF EXISTS playlist_songs, playlists, songs, albums;
CREATE TABLE albums (
  id       int PRIMARY KEY,
  name     text NOT NULL UNIQUE,
  released int
);
CREATE TABLE songs (
  id       int PRIMARY KEY,
  title    text NOT NULL,
  seconds  int,
  album_id int NOT NULL REFERENCES albums (id)
);
INSERT INTO albums VALUES (1, 'Morning', 2019), (2, 'Evening', 2021);
INSERT INTO songs VALUES
  (1, 'Rain', 215, 1),
  (2, 'Tram', 187, 1),
  (3, 'Lanterns', 242, 2);
SELECT * FROM songs;
```

```output
 id |  title   | seconds | album_id
----+----------+---------+----------
  1 | Rain     |     215 |        1
  2 | Tram     |     187 |        1
  3 | Lanterns |     242 |        2
(3 rows)
```

The same two changes, in psql, and a third that the wide table could not take: an album with no song yet.

```sql
UPDATE albums SET released = 2020 WHERE name = 'Morning';
DELETE FROM songs WHERE title = 'Lanterns';
INSERT INTO albums VALUES (3, 'Night', 2023);
SELECT * FROM albums ORDER BY id;
```

```output
UPDATE 1
DELETE 1
INSERT 0 1
 id |  name   | released
----+---------+----------
  1 | Morning |     2020
  2 | Evening |     2021
  3 | Night   |     2023
(3 rows)
```

The year of Morning is in one cell, so it cannot disagree with itself. Evening kept its year when its only song went. Night exists with no song at all. Each of the three bugs is gone because the fact it damaged now has a single home.

## deeper
Why does the foreign key sit in `songs` and not in `albums`? A cell holds one value. A song has one album, so one cell in the song's row is enough. An album has many songs, and no cell can hold them all.

```picture
 one-to-many: each row of the many side carries the key of its one

 albums                     songs
 id  name     released      id  title     seconds  album_id
 1   Morning  2019    <---  1   Rain      215      1
                      <---  2   Tram      187      1
 2   Evening  2021    <---  3   Lanterns  242      2

 many-to-many: a third table holds one row for each pair

 playlists       playlist_songs           songs
 id  name        playlist_id  song_id     id  title
 1   Walk        1            1           1   Rain
 2   Late        1            3           2   Tram
                 2            2           3   Lanterns
                 2            3
  ^                   |          |         ^
  +-------------------+          +---------+
  each playlist_id is            each song_id is
  an id in playlists             an id in songs
```

With playlists there are many on both sides, so neither table has a cell for it. The pairs get rows of their own:

```sql
CREATE TABLE playlists (
  id   int PRIMARY KEY,
  name text NOT NULL UNIQUE
);
CREATE TABLE playlist_songs (
  playlist_id int REFERENCES playlists (id),
  song_id     int REFERENCES songs (id),
  PRIMARY KEY (playlist_id, song_id)
);
```

A primary key may be made of two columns, written on a line of its own. Then neither column alone must be unique: song 3 may be on many playlists. Only the same pair twice is refused. Two foreign keys make sure both ends of every pair exist.

A joining table can hold more than the pair. The place of a song in a playlist is a fact about neither the song nor the playlist. It is about the pair, so it would be a third column there.

A foreign key works as a name does in Python. Two names for one list see every change to it, because there is one list. Copies do not: change one and the others stay as they were. The wide table held copies.

Two limits. A copy is right when it records what was true at a moment: the price paid in an old order must not follow today's price list. And the split has a cost. A question such as "which album is Tram on, and from which year?" now needs rows from two tables. Putting them side by side again is the work of JOIN, two lessons on.

## exercise
Work in `~/code/sql`.

1. Add the two tables from the lesson to `music.sql`, above the last line. Below them, insert the playlists `(1, 'Walk')` and `(2, 'Late')`, and the pairs `(1, 1)`, `(1, 3)`, `(2, 2)`, `(2, 3)`. Change the last line to `SELECT * FROM playlist_songs ORDER BY playlist_id, song_id;` and run the file.
2. In psql, predict which of these are accepted: `INSERT INTO playlist_songs VALUES (2, 3);` then the same with `(2, 7)`, then with `(2, 1)`.
3. Which songs are on playlist 2? Write the query. What does its answer lack?
4. Predict: is `DELETE FROM songs WHERE id = 3;` accepted? What has to happen first?
5. On paper: you want to store the place of each song in its playlist, the colour of each album's cover, and who plays on each song, where a player plays on many songs and a song has several players. Which table gets each column, and which tables are new?

```hint
For every new column ask: what is this a fact about? A song, an
album, a playlist, or a pair of two of them? Many on both sides
needs a table of pairs.
```

```answer
1. The end of music.sql:

   CREATE TABLE playlists (
     id   int PRIMARY KEY,
     name text NOT NULL UNIQUE
   );
   CREATE TABLE playlist_songs (
     playlist_id int REFERENCES playlists (id),
     song_id     int REFERENCES songs (id),
     PRIMARY KEY (playlist_id, song_id)
   );
   INSERT INTO playlists VALUES (1, 'Walk'), (2, 'Late');
   INSERT INTO playlist_songs VALUES (1, 1), (1, 3), (2, 2), (2, 3);
   SELECT * FROM playlist_songs ORDER BY playlist_id, song_id;

    playlist_id | song_id
   -------------+---------
              1 |       1
              1 |       3
              2 |       2
              2 |       3
   (4 rows)

2. (2, 3) is refused by playlist_songs_pkey: that pair exists.
   (2, 7) is refused by playlist_songs_song_id_fkey: there is no
   song 7. (2, 1) goes in: song 1 is on playlist 1 already, but
   only the pair must be unique.

3. SELECT song_id FROM playlist_songs
   WHERE playlist_id = 2 ORDER BY song_id;

   It answers 1, 2 and 3: numbers, not titles. The titles are
   in songs. Bringing them in takes a JOIN.

4. Refused: song 3 is still referenced from playlist_songs, on
   two playlists. First DELETE FROM playlist_songs WHERE
   song_id = 3; then the song can go.

5. The place is a fact about a pair: a column of playlist_songs.
   The colour is a fact about the album: a column of albums.
   Players and songs are many-to-many: a new table players
   (id, name) and a joining table song_players (song_id,
   player_id) with the pair as its primary key.
```

## quiz
```quiz
q: One SQL table holds, for each book, its title, its author's name and its author's year of birth. Name one bug this design invites, and the tables you would make instead.
a: The birth year is written once per book, so correcting it in one row leaves the table saying two things about one author; deleting an author's last book loses the year. Make authors (id, name, born) and books (id, title, author_id), where author_id is a foreign key to authors.
```

```quiz
q: An album has many songs, and each song is on one album. Which of the two SQL tables gets the foreign key column, and why can it not be the other one?
a: The songs table: each song row has one cell for its one album. An album row would need to hold many song keys, and a cell holds one value.
```

```quiz
q: Students take many courses and a course has many students. Why can neither SQL table hold this in a foreign key column, and what is made instead?
a: Each side would need many values in one cell. A third table, a joining table, holds one row for each pair: a foreign key to students and one to courses, with the pair as primary key.
```

```quiz
q: A joining table has `PRIMARY KEY (playlist_id, song_id)`. What does this key refuse, and what does it still allow?
a: It refuses the same pair twice: a song is on a playlist at most once. It allows the same song with other playlists and the same playlist with other songs, because only the two columns together must be unique.
```

```quiz
q: After a wide table is split into several, what has become harder, and why can the pieces still be trusted to fit together?
a: A question that needs facts from two of the tables can no longer be read from one row; the tables must be brought together again with a JOIN. They fit because the server refuses any foreign key that points at a row that is not there.
```

```quiz
q: A table of order lines stores the price that was paid, although the products table has a price column too. Is that a repeated fact that should be removed?
a: No. The price paid on that day and the price today are two different facts; the first must not change when the second does. A copy is right when it records what was true at a moment.
```

## mistakes
- Two values in one cell, such as `'Walk, Late'` in a column of a song. `= 'Late'` no longer finds it, and no constraint can check the parts. One value in a cell; pairs go in a joining table.
- Numbered columns: `playlist1`, `playlist2`, `playlist3`. Three is never the right number, and every query has to test all of them. Rows grow without a change to the table; columns do not.
- The foreign key on the wrong side: `song_id` in `albums`. Then an album has room for one song. The key goes where the many are.
- Linking by a name instead of a key: the album's name as text in every song. One correction then has to reach every such row, and a row that is missed points at nothing.
- Splitting off what is not repeated. The length of a song is a fact about the song and stays in its row. Split only where a fact is about something else than the row's key.

## recap
- A fact written in many rows will sooner or later disagree with itself. Write each fact once and point at it by its key.
- For every column ask what it is a fact about. If the answer is not the row's key, it belongs in another table.
- One-to-many: the foreign key goes into the table on the many side.
- Many-to-many: a joining table holds one row for each pair, with the pair as its primary key.
- The split is paid for when reading: facts from several tables are brought together with a JOIN.

## next
Next: a project that builds a small lending list with keys, constraints and a foreign key, and asks it who has your book.
