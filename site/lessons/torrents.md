---
id: torrents
title: Downloads, torrents and magnet links
part: system
order: 380
minutes: 40
needs: [opening-files]
---
## idea
A download is one question and a long answer. Your PC asks another computer, a server, for a file by its address. The server answers with the size and then sends the bytes in order. Two things go wrong with large files: the line breaks near the end, or the server sends slowly.

Most servers can also send a part: "only bytes 4,000 to 7,999". That mends both. A broken download goes on where it stopped, and several parts can come at once.

Firefox downloads in one part. For large files this PC has aria2, which asks for up to eight. Copy a link, press `Super+Shift+D`, and a pop-up starts it and shows it live:

```keys
Enter       pause; go on; open a finished file; try a failed one again
F           open the folder: files go to ~/Downloads
D           remove from the list, and a half file from the disk too
A           add the link you copied meanwhile
Esc         close the pop-up; the download goes on
```

One server is still a weak point: if it goes away, so does the file. And was every byte right? A torrent answers both. The file is cut into pieces, and a fingerprint is worked out for each.

```term hash
a short, fixed-size number worked out from some bytes. The same bytes always give the same hash; change one bit and the hash is quite different. It serves as a fingerprint of the bytes.
```

```term torrent
a small file that describes a download: the names and sizes of the files, the size of a piece, and the hash of every piece.
```

Each piece that arrives is hashed again on your PC. If the result is not the one on the list, the piece is thrown away and asked for elsewhere. So pieces can come from many computers at once, strangers included.

```term peer
another computer that is fetching or offering the same torrent at this moment.
```

```term seeding
sending pieces you already have to other peers, for as long as the torrent is in your list.
```

```term magnet link
a link that starts with magnet: and holds only the hash of a torrent's description. The description is then fetched from peers and checked against it.
```

Transmission does this. `Super+T` opens it, with a row for each torrent.

```keys
Ctrl+U          Open URL: paste a magnet link (a copied one is filled in)
Ctrl+E          Open Folder: Thunar opens where the files are
Alt+Enter       Properties of the chosen torrent: its files, peers, speed
Ctrl+P, Ctrl+S  pause and start the chosen torrent
Ctrl+V          Verify Local Data: hash every piece on the disk again
Delete          remove the torrent from the list; the files stay
Shift+Delete    remove it and delete its files
```

Adding a torrent shows its files, each with a tick; they go to `~/Downloads`. A magnet link clicked in Firefox leads to the same window. Closing Transmission stops everything until the next `Super+T`.

Download only what you have the right to, such as Void's install images.

## example
**A download by hand.** The pop-up's program can be used in a terminal too, where you see more of it. The file is one of Void's own, 49 MB. Two names keep the lines short, and `curl -sI` asks only for the head of the answer, without the file:

```bash
mkdir -p ~/try/dl
cd ~/try/dl
site=https://repo-default.voidlinux.org/live/20250202
file=void-x86_64-ROOTFS-20250202.tar.xz
curl -sI $site/$file | rg 'HTTP|length|ranges'
```

```output
HTTP/2 200 
content-length: 48895416
accept-ranges: bytes
```

`200` means yes, I have it. Then comes the size in bytes, and the promise that parts may be asked for. Fetch the file in up to eight parts (`-x 8 -s 8`), none smaller than 4 MB (`-k 4M`), slowed down so that you have time to look. Press `Ctrl+C` after about ten seconds:

```bash
aria2c -x 8 -s 8 -k 4M --max-download-limit=2M $site/$file
```

```output
[#03ad5a 11MiB/46MiB(25%) CN:8 DL:1.7MiB ETA:20s]^C
```

`CN:8` counts the connections: eight parts are on the way at once. (46 MiB and 49 MB are the same size, counted in 1,048,576 bytes and in 1,000,000.) Your numbers will differ. Among the closing lines, `INPR` says the download is not finished. What is on the disk? Guess the size of the half file first.

```bash
ls
wc -c $file
```

```output
void-x86_64-ROOTFS-20250202.tar.xz
void-x86_64-ROOTFS-20250202.tar.xz.aria2
48895416 void-x86_64-ROOTFS-20250202.tar.xz
```

The half file already has its full size. aria2 took the whole place on the disk at the start, and eight parts are filling it, with holes between them. So the size tells you nothing. The sign of a half file is the small note beside it, `.aria2`, in which aria2 writes down which parts it has.

Void publishes a hash for each file, in one list. `sha256sum -c` hashes your copy and compares; `--ignore-missing` skips the files you do not have:

```bash
curl -sO $site/sha256sum.txt
sha256sum --ignore-missing -c sha256sum.txt
```

```output
void-x86_64-ROOTFS-20250202.tar.xz: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
sha256sum: sha256sum.txt: no file was verified
```

Right size, wrong bytes. Now run the same aria2c command again, without the limit. It reads the note, asks only for what is missing, and removes the note at the end:

```bash
aria2c -x 8 -s 8 -k 4M $site/$file
ls
sha256sum --ignore-missing -c sha256sum.txt
```

```output
sha256sum.txt
void-x86_64-ROOTFS-20250202.tar.xz
void-x86_64-ROOTFS-20250202.tar.xz: OK
```

(aria2c's own lines are left out.) `OK` means every byte is the one Void listed.

**The same in the pop-up.** Copy the link, here with a command, and press the keys:

```bash
echo $site/$file | wl-copy
```

```keys
Super+Shift+D    the pop-up opens; the download has already started
Enter            paused   6.4 MB of 49 MB
Enter            it goes on
Esc              the pop-up closes, the download does not stop
```

Be quick: on a fast line the file is complete within seconds, and then `Enter` opens it instead of pausing. A notice, "downloaded", tells you when it is done. If you close the pop-up when nothing is running any more, aria2 ends too. What you paused is in the list at the next opening, even after a restart.

**When Firefox is the better choice.** A link that works only because you are logged in to a site is such a case. Firefox shows the site who you are with every request. aria2 knows only the address, so the site refuses it or sends a login page instead of the file. Small files gain nothing either: with parts of at least 4 MB, a file under 8 MB comes in one.

**A torrent, from inside.** Make a torrent yourself to see what is in one. `transmission-create` and `transmission-show` come with Transmission. `seq` writes the numbers from 1 to 20000, one a line: a quick way to get a file of some size.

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

You can check one piece by hand. The first piece is the first 16,384 bytes of `numbers.txt`. `sha1sum` works out the kind of hash that torrents use. `od`, which you met with bits and bytes, dumps the torrent file; here eight bytes a line, in hexadecimal, with the letters beside them:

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

## deeper
Are parts at once faster? Yes, when each connection is held back: some servers limit every connection, and on a long way a single one is slow to gain speed. No, when your own line is already full: eight parts then share the same road. And the server must allow parts. If it does not, aria2 takes the file in one connection, and a half file cannot be continued: remove it with `D` and start again.

The pop-up is only a face. aria2 runs behind it and takes orders at the address 127.0.0.1, which means "this same PC", so no other computer reaches it. A page in Firefox runs on this PC too, though. So each order must carry a random key, new each time aria2 starts, in a file that only you can read.

In a torrent the checks form a chain, from forty characters down to every byte:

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

With a magnet link, Transmission first asks peers for the description and believes only one with the right hash. Then it asks for pieces, in any order, and believes only those that match. If a magnet link shows no files for a long time, no peer that has the description is online.

Three limits. A hash proves that a piece is the one the maker described, not that the content is safe. Every peer sees the internet address of every other: a torrent is not private. And you send while you receive; removing the torrent from the list ends that. An unfinished file has `.part` at the end of its name, as aria2's has its note.

## exercise
Steps 1 to 4 are in `~/try/torrent`, where `trip` and `trip.torrent` are from the example.

1. Put the plan back as it was: `echo "Kyoto, Osaka, Kobe" > trip/plan.txt`. Predict first: you run `transmission-create -o again.torrent trip` with every file as it was for `trip.torrent`. Is the magnet link of `again.torrent` the same as that of `trip.torrent`? The two files were made at different times. Try it.
2. Now change one thing: add a third file, `echo "bring a map" > trip/map.txt`, make `third.torrent` and compare. Predict before you look.
3. A film torrent is 1.21 GB in pieces of 1 MiB. Without a computer: about how many pieces, and how many bytes of hashes?
4. In Transmission: a download has finished. You want to watch the film, give a friend its magnet link, then stop sending but keep the file. Which actions, in which order?
5. Copy the link of the example again and start it with `Super+Shift+D`. Pause it at once with `Enter`, before it is complete. Predict what `ls ~/Downloads` shows, then look. Now press `D` in the pop-up. Predict again. Would `D` also delete a file that is finished?

```hint
The hash covers names, sizes and piece hashes. Ask of each change whether it touches one of those. For step 3: 1 MiB is a little over a million bytes, and each hash is 20 bytes. For step 5, think of what `ls` showed after `Ctrl+C`. If the pop-up opens and nothing starts, the link was started before: press `A`.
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

5. Paused, the folder holds the file and, beside it, the same name
   with .aria2. D removes the row and both of them: half a file is of
   no use. A finished file stays on the disk; D takes only its row
   away. aria2 tells the two apart by the note.
   (If the file came down before, the new one has .1 in its name.)

Afterwards, rm -r ~/try/torrent ~/try/dl clears both folders.
```

## quiz
```quiz
q: A torrent program accepts pieces of a file from computers it knows nothing about. Why is that safe against a peer that sends wrong bytes?
a: The torrent lists a hash for every piece. Each piece that arrives is hashed again locally and kept only if the result matches the list. A wrong piece gives a different hash, is thrown away, and is asked for from another peer.
```

```quiz
q: A download of 5 GB breaks off after 4 GB. What must the server be able to do so that only the last part has to come again, and what must your PC have kept?
a: The server must answer a request for a range of bytes instead of the whole file. Your PC must have kept the half file and a record of which parts are in it; aria2 writes that into a small file ending in .aria2 beside it.
```

```quiz
q: Fetching a file in eight parts at once is sometimes much faster and sometimes not at all. What decides?
a: Where the narrow place is. If the server or the long way holds back each single connection, eight connections carry more than one. If your own line is already full with one, eight only share it.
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
q: Every piece of a torrent passed its hash check. Does that show the file is safe to open? Say what the check does prove.
a: It proves only that you hold exactly the bytes that the torrent's maker described. Whether those bytes are a harmless film or something else is not checked by anyone. Never run a program that came from a torrent of unknown origin.
```

## mistakes
- Pressing `Delete` to free disk space. The files stay, because removing a torrent and deleting files are two actions. Use `Shift+Delete`, or delete the files in Thunar.
- Closing Transmission and expecting the download to go on. That window is the program; fetching and sending stop until the next `Super+T`. The downloads pop-up is different: it may be closed.
- Giving the pop-up a link that needs a login. It fails, or a small web page arrives under the file's name. Let Firefox download it.
- Deleting the `.aria2` file as rubbish, or opening the file beside it. The file is not finished, even if its size looks right, and without the note nobody knows which parts are missing.
- Trusting a file because its hash was right. The hashes compare bytes with a description; they do not judge the content.

## recap
- A server that allows ranges lets a download go on where it stopped, and lets several parts come at once.
- Copy a link, then `Super+Shift+D`: aria2 fetches it into `~/Downloads`. A `.aria2` note beside a file means it is not finished. For links behind a login, use Firefox.
- `sha256sum -c` compares a download with the hash its maker published; the size alone proves nothing.
- A torrent is a description with one hash for each piece, so pieces can come from any peer. A magnet link is the hash of that description: it names one exact content.
- While a torrent is in your list you also send pieces to others; `Delete` ends that and keeps the files.

## next
Next: sound. Every program that makes a noise hands it to one program, PipeWire, and you learn the road from there to the speakers.
