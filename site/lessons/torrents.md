---
id: torrents
title: Torrents and magnet links
part: system
order: 380
minutes: 24
needs: [opening-files]
---
## idea
A large file fetched from one server has three weak points. The server pays for every byte it sends, so it may be slow. If it goes away, the file is gone. And you must trust that what arrived is what was meant: one wrong byte in a film of a billion is hard to see.

A torrent answers all three with one idea. The file is cut into pieces of equal size, and a short fingerprint is worked out for each piece.

```term hash
a short, fixed-size number worked out from some bytes. The same bytes always give the same hash; change one bit and the hash is quite different. It serves as a fingerprint of the bytes.
```

```term torrent
a small file that describes a download: the names and sizes of the files, the size of a piece, and the hash of every piece.
```

With the list of hashes in hand, you can take pieces from anyone. Each piece that arrives is hashed again on your PC; if the result is not the one on the list, the piece is thrown away and asked for elsewhere. So the pieces can come from many computers at once, strangers included.

```term peer
another computer that is fetching or offering the same torrent at this moment.
```

```term seeding
sending pieces you already have to other peers. It goes on while the torrent stays in your list, during the download and after it.
```

```term magnet link
a link that starts with magnet: and holds only the hash of a torrent's description. The description itself is then fetched from peers and checked against that hash.
```

Transmission is the program that does this. `Super+T` opens it: one window with a row for each torrent.

```keys
Ctrl+U          Open URL: paste a magnet link (a copied one is filled in)
Ctrl+E          Open Folder: Thunar opens where the files are
Alt+Enter       Properties of the chosen torrent: its files, peers, speed
Ctrl+P, Ctrl+S  pause and start the chosen torrent
Ctrl+V          Verify Local Data: hash every piece on the disk again
Delete          remove the torrent from the list; the files stay
Shift+Delete    remove it and delete its files
```

When you add a torrent, a window lists the files inside, each with a tick. Untick what you do not want, then press Open. Files go to `~/Downloads` unless you change the destination in that window. A click on a magnet link in Firefox, or opening a `.torrent` file in Thunar, leads to the same window. Closing Transmission stops everything; the next `Super+T` goes on where it stopped.

Download only what you have the right to download, such as Void's install images and freely licensed films.

## example
Make a torrent yourself to see what is in one. `transmission-create` and `transmission-show` come with Transmission. `seq` writes the numbers from 1 to 20000, one a line: a quick way to get a file of some size.

```bash
mkdir -p ~/try/torrent/trip
cd ~/try/torrent
seq 1 20000 > trip/numbers.txt
echo "Kyoto, Osaka, Kobe" > trip/plan.txt
transmission-create -o trip.torrent trip
```

```output
WARNING: no trackers specified
Creating torrent "trip.torrent"
2 files, 108.9 kB
7 pieces, 16 KiB each
 done!
```

The folder holds 108,913 bytes, and 16 KiB is 16,384 bytes, so there are six full pieces and a short seventh. The warning says that the torrent names no meeting point where peers could find each other; for a look inside, that does not matter. Now read the description:

```bash
transmission-show trip.torrent
```

```output
Name: trip
File: trip.torrent

GENERAL

  Name: trip
  Hash v1: 1409c3a6c6930839060c2d640bcc859ebc08a4d6
  Created by: Transmission/4.1.5 (004527f8d1)
  Created on: Thu Dec 31 11:08:37 2026

  Piece Count: 7
  Piece Size: 16 KiB
  Total Size: 108.9 kB
  Privacy: Public torrent

TRACKERS

FILES

  trip/numbers.txt (108.9 kB)
  trip/plan.txt (19 B)
```

The date is yours. The hash should be the same as here, on any PC, if you typed the same lines: it is worked out from the names, the sizes, the piece size and the piece hashes, and from nothing else. `wc -c trip.torrent` shows that the whole description is 369 bytes.

Now the case that surprises. Change one word in the small file, make the torrent again, and print both as magnet links. Guess first how much of the link changes.

```bash
transmission-show -m trip.torrent
echo "Kyoto, Osaka, Nara" > trip/plan.txt
transmission-create -o changed.torrent trip
transmission-show -m changed.torrent
```

```output
magnet:?xt=urn:btih:1409c3a6c6930839060c2d640bcc859ebc08a4d6&dn=trip
WARNING: no trackers specified
Creating torrent "changed.torrent"
2 files, 108.9 kB
7 pieces, 16 KiB each
 done!
magnet:?xt=urn:btih:88578bd6d3109a9f7a25fb8d14227a513863f4b1&dn=trip
```

Four letters changed in 108,913 bytes, and no part of the hash is alike. A magnet link is not an address where a file lives. It is the fingerprint of one exact content. The `dn=trip` at the end is only a name to show.

## deeper
The checks form a chain, from forty characters down to every byte:

```picture
 magnet link          the hash of the description
      |  checks
      v
 description          names, sizes, piece size,
 (the torrent)        hash 1, hash 2, ... hash 7
      |  each hash checks one piece
      v
 +-------+-------+-------+-------+-------+-------+----+
 |piece 1|piece 2|piece 3|piece 4|piece 5|piece 6| 7  |
 +-------+-------+-------+-------+-------+-------+----+
  \________________ numbers.txt ____________________/|
                             plan.txt, the last 19 bytes
```

With a magnet link, Transmission first asks peers for the description and hashes it. Only a description with the right hash is believed. Then it asks for pieces, from many peers at once and in any order, and believes only pieces that match the description. This is why a magnet link sometimes sits for a long time and shows no files: no peer that has the description is online.

You can do one link of the chain by hand. The first piece is the first 16,384 bytes of `numbers.txt`. `sha1sum` works out the kind of hash that torrents use. `od`, which you met with bits and bytes, dumps the torrent file; here eight bytes a line, in hexadecimal, with the letters beside them:

```bash
echo "Kyoto, Osaka, Kobe" > trip/plan.txt
head -c 16384 trip/numbers.txt | sha1sum
od -A x -t x1z -w8 trip.torrent | rg -A 3 pieces
```

```output
7795ef7550e551c3b44803c00b73cef0546c1dbd  -
0000d8 3a 70 69 65 63 65 73 31  >:pieces1<
0000e0 34 30 3a 77 95 ef 75 50  >40:w..uP<
0000e8 e5 51 c3 b4 48 03 c0 0b  >.Q..H...<
0000f0 73 ce f0 54 6c 1d bd 34  >s..Tl..4<
```

After `pieces140:` come 140 bytes: seven hashes of 20 bytes. The first begins `77 95 ef 75`, as your own sum does. Transmission does this for every piece that arrives, and again for all of them when you press `Ctrl+V`.

Three limits of the story. A hash proves that a piece is the one the torrent's maker described; it says nothing about whether the content is safe or is what its title claims. Second, peers find each other through a meeting point named in the torrent or by asking other peers, and either way every peer sees the internet address of every other: a torrent is not private. Third, while a file is unfinished Transmission keeps `.part` at the end of its name, so a name without it is a file whose every piece passed.

The trade is plain: you receive from others, and you send to others the pieces you hold. Removing the torrent from the list ends the sending.

## exercise
Work in `~/try/torrent`, where `trip` and `trip.torrent` are from the example.

1. Put the plan back as it was: `echo "Kyoto, Osaka, Kobe" > trip/plan.txt`. Predict first: you run `transmission-create -o again.torrent trip` with every file as it was for `trip.torrent`. Is the magnet link of `again.torrent` the same as that of `trip.torrent`? The two files were made at different times. Try it.
2. Now change one thing: add a third file, `echo "bring a map" > trip/map.txt`, make `third.torrent` and compare. Predict before you look.
3. A film torrent is 1.21 GB in pieces of 1 MiB. Without a computer: about how many pieces, and how many bytes of hashes?
4. In Transmission: a download has finished. You want to watch the film, give a friend its magnet link, then stop sending but keep the file. Which actions, in which order?

```hint
The hash covers names, sizes and piece hashes. Ask of each change whether it touches one of those. For step 3: 1 MiB is a little over a million bytes, and each hash is 20 bytes.
```

```answer
1. The same. transmission-show -m prints the same forty characters
   for both. The time of making is stored in the file but is not part
   of what is hashed: only the description of the content is.

2. Different. A new file adds a name and a size to the description
   and changes the last piece, so the hash of the description changes:

   transmission-create -o third.torrent trip
   transmission-show -m third.torrent

3. 1.21 GB is 1,210,000,000 bytes; divided by 1,048,576 that is about
   1154 pieces. At 20 bytes each the list of hashes is about 23,000
   bytes. A description of some 23 kB checks every byte of the film.

4. Ctrl+E on its row (or right-click, Open Folder): Thunar opens on
   the files; open the film from there.
   Right-click the row, Copy Magnet Link to Clipboard; paste it to
   your friend.
   Select the row and press Delete, then confirm: it leaves the list,
   the sending stops and the file stays. Pause (Ctrl+P) also stops the
   sending but keeps the row.

Afterwards, rm -r ~/try/torrent clears the folder.
```

## quiz
```quiz
q: A torrent program accepts pieces of a file from computers it knows nothing about. Why is that safe against a peer that sends wrong bytes?
a: The torrent lists a hash for every piece. Each piece that arrives is hashed again locally and kept only if the result matches the list. A wrong piece gives a different hash, is thrown away, and is asked for from another peer.
```

```quiz
q: A magnet link is about sixty characters, yet it lets you fetch a film of a gigabyte and be sure of every byte. What does the link hold, and how does so little check so much?
a: It holds the hash of the torrent's description. The description, fetched from peers, is believed only if it has that hash. The description holds a hash for each piece, and each piece is believed only if it matches its hash. Each step checks the next.
```

```quiz
q: You change one letter in one file of a folder and make a torrent of it again. Is the magnet link the same as before? Explain from what the link is.
a: No. The changed piece has a new hash, so the description changes, so the hash of the description, which is the link, changes completely. A magnet link names one exact content, not a place or a title.
```

```quiz
q: A magnet link added to a torrent program shows no file names for an hour. What is the program waiting for?
a: The description of the torrent. A magnet link carries only its hash; the names, sizes and piece hashes must come from a peer that has them. If no such peer is online, nothing can start.
```

```quiz
q: In Transmission on this PC, a finished torrent is selected and you press Delete. Are the downloaded files erased, and what else stops?
a: No. Delete takes the torrent off the list and keeps the files; sending pieces to others stops with it. Shift+Delete is the action that also deletes the files.
```

```quiz
q: Every piece of a torrent passed its hash check. Does that show the file is safe to open? Say what the check does prove.
a: It proves only that you hold exactly the bytes that the torrent's maker described. Whether those bytes are a harmless film or something else is not checked by anyone. Never run a program that came from a torrent of unknown origin.
```

## mistakes
- Pressing `Delete` to free disk space. The files stay, because removing a torrent and deleting files are two actions. Use `Shift+Delete`, or delete the files in Thunar.
- Closing Transmission and expecting the download to go on. The window is the program; when it closes, fetching and sending stop until the next `Super+T`.
- Waiting for hours on a magnet link that shows no files. No peer with the description is online. Remove it and look for another source.
- Thinking nobody sees you. Every peer of a torrent sees your address while the torrent is in your list, and you send pieces to them.
- Trusting a file because it "verified". The hashes compare bytes with a description; they do not judge the content.

## recap
- A torrent is a description: file names, sizes, and one hash for each fixed-size piece.
- Every piece is hashed on arrival and kept only if it matches, so pieces can come from any peer, in any order.
- A magnet link is the hash of the description: it names one exact content, and changes completely when one byte does.
- While a torrent is in your list you also send pieces to others; `Delete` ends that and keeps the files.
- In Transmission: `Ctrl+U` adds a link, `Ctrl+E` opens the folder, `Ctrl+V` checks every piece again.

## next
Next: sound. Every program that makes a noise hands it to one program, PipeWire, and you learn the road from there to the speakers.
