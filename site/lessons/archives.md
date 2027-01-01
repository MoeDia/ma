---
id: archives
title: Many files in one: tar and compression
part: system
order: 324
minutes: 30
needs: [disks-and-filesystems]
---
## idea
A folder of two thousand files is awkward to send or to keep. Each file must be copied on its own, with its name, its permission bits and its date. And text wastes room, because the same words come again and again. These are two different problems, and two different tools solve them. They are often used together and often mixed up.

```term archive
one file that holds many files and folders: for each one its path, its bits, its owner and its date, followed by its bytes. Nothing is made smaller.
```

```term compression
writing bytes in a shorter form from which the exact original can be built again. It works by finding what repeats.
```

`tar` is the format for archives. `gzip`, `zstd` and `xz` are three methods of compression. A `.tar.gz` is a tar archive that was then compressed as one piece: two layers, and an ending for each. A `.zip` does both jobs in one format, and compresses each file on its own.

The three methods trade time for size. zstd is the quick one, gzip the old one that every system reads, and xz the one that makes the smallest files and takes longest.

The tool on this PC is `bsdtar`. It writes and reads all of these. One letter says what to do, and `f` says that the archive's name follows:

- `bsdtar -cf trip.tar trip` creates an archive of the folder `trip`.
- `bsdtar -a -cf trip.tar.zst trip` does the same, and `-a` picks the format and the compression from the ending.
- `bsdtar -tf FILE` lists what an archive holds.
- `bsdtar -xf FILE -C FOLDER` extracts it into a folder that exists.

When it reads, bsdtar goes by the first bytes of the file, not by the ending, as the desktop did when it opened a file.

One habit follows from what an archive is: list before you extract. The paths come out exactly as they were stored, and a file of the same name that is in the way is replaced.

Two more formats come from elsewhere: `.7z` and `.rar`. Here `7z`, from the package 7zip, opens both. It can make a `.7z`, but nothing on this PC makes a `.rar`.

You rarely need to type any of this. In Thunar, right-click and **Unpack here** unpacks whatever the format, a double click opens **Xarchiver** to look inside, and **Pack as zip** packs.

## example
Make a folder with three kinds of content: a word, a long list of numbers, and a million random bytes.

```bash
mkdir -p ~/try/arch/trip && cd ~/try/arch
echo Kyoto > trip/plan.txt
seq 1 200000 > trip/numbers.txt
head -c 1000000 /dev/urandom > trip/noise.bin
bsdtar -cf trip.tar trip
bsdtar -tvf trip.tar
```

```output
drwxr-xr-x  0 you    you         0 Dec 31 10:52 trip/
-rw-r--r--  0 you    you   1000000 Dec 31 10:52 trip/noise.bin
-rw-r--r--  0 you    you   1288895 Dec 31 10:52 trip/numbers.txt
-rw-r--r--  0 you    you         6 Dec 31 10:52 trip/plan.txt
```

`seq` wrote the numbers 1 to 200000, one on each line, and `head -c` copied the first million bytes it was given. `-t` lists the archive and `-v` adds the facts stored with each path: the bits, the owner, the size and the date. The folder itself is an entry too.

Now the same folder in four more forms. Predict first which will be smallest, and by how much.

```bash
bsdtar -a -cf trip.tar.gz trip
bsdtar -a -cf trip.tar.zst trip
bsdtar -a -cf trip.tar.xz trip
bsdtar -a -cf trip.zip trip
ls -l
```

```output
drwxr-xr-x    - you 31 Dec 10:52 trip
.rw-r--r-- 2.3M you 31 Dec 10:52 trip.tar
.rw-r--r-- 1.4M you 31 Dec 10:52 trip.tar.gz
.rw-r--r-- 1.1M you 31 Dec 10:52 trip.tar.xz
.rw-r--r-- 1.1M you 31 Dec 10:52 trip.tar.zst
.rw-r--r-- 1.4M you 31 Dec 10:52 trip.zip
```

The plain archive is 2.3M: the three files and a little bookkeeping. The compressed ones are smaller, but none is below one megabyte. Something in there refuses to shrink. Compress the two large files one at a time to find it; `-k` keeps the original.

```bash
gzip -k trip/numbers.txt trip/noise.bin
ls -l trip
rm trip/*.gz
```

```output
.rw-r--r-- 1.0M you 31 Dec 10:52 noise.bin
.rw-r--r-- 1.0M you 31 Dec 10:52 noise.bin.gz
.rw-r--r-- 1.3M you 31 Dec 10:52 numbers.txt
.rw-r--r-- 428k you 31 Dec 10:52 numbers.txt.gz
.rw-r--r--    6 you 31 Dec 10:52 plan.txt
```

The numbers fell to a third. The random bytes did not lose one kilobyte. Compression needs repeats, and random bytes have none: each one is a surprise. `numbers.txt` is made of only eleven different bytes, the ten digits and the line end, in an order that is easy to describe.

**Without typing.** **Unpack here** runs a small script, `unpack`. Call it by hand to see its manners. The folder `trip` is still there, and `trip.zip` holds a folder of that name. Predict what happens to your files:

```bash
unpack trip.zip
ls "trip 2"
```

```output
unpacked: trip 2
noise.bin
numbers.txt
plan.txt
```

Nothing was replaced: the script took the next free name. An archive that holds one folder gives you that folder. Loose files get a new folder, named after the archive. So with `unpack` you need not list first. From Thunar the same words come as a notice, and you can select several archives at once.

Now an archive with a password. `-p` is followed by the password, and `-bso0` keeps 7z quiet:

```bash
7z a -bso0 -psecret locked.zip trip
bsdtar -tf locked.zip
```

```output
trip/
trip/noise.bin
trip/numbers.txt
trip/plan.txt
```

The names can be read without the password; only the contents are locked. Run `unpack locked.zip` and a small box asks for the password. A wrong one is asked for again, and `Esc` gives up and leaves nothing behind. (A password typed in a command stays in the shell's history, so use this way only for practice.)

For real use, pack with a password in Xarchiver. Start it from the launcher, choose **New**, and give a name that ends in `.zip` or `.7z`. Then add the files, and fill in the password under **Encryption** in the same window. For a `.7z` it can also encrypt the file names. To take one file out of an archive, double-click the archive in Thunar, select the file and choose **Extract**.

## deeper
A tar archive is a plain row. For each file there is a block of 512 bytes with its path, bits, owner, size and date, and then the file's bytes:

```picture
 trip.tar
 +--------+--------+---------+--------+---------+--------+-------+
 | header | header | bytes   | header | bytes   | header | bytes |
 | trip/  | noise  | 1000000 | numbers| 1288895 | plan   | 6     |
 +--------+--------+---------+--------+---------+--------+-------+

 trip.tar.gz   the whole row above, compressed as one piece
 trip.zip      each file compressed alone, and a list at the end
```

The facts in the headers are those of the inode. That is why an archive keeps the x bit of a script and the date of a photo. A plain copy onto a FAT stick loses the bits. When you extract as yourself, the files become yours, and the bits and dates come back.

A compressor reads along and remembers what it has seen. Where bytes repeat, it writes a short note in their place: "the same 12 bytes as 300 bytes back". Then it gives the commonest bytes the shortest codes. Decompression follows the notes and rebuilds every byte. Nothing is lost: `cmp` on the original and the extracted file finds no difference.

What comes out has no repeats left: it looks like random bytes. So a second pass finds nothing and only adds its own header. Pictures in JPEG or PNG, films, music and zip files are compressed already, and packing them saves almost nothing.

The trade between time and size, measured on this PC with the 2438 entries of `/usr/include`, which is program text:

```picture
 method     command                 time      size

 none       bsdtar -cf              0.02 s    24M
 zstd       bsdtar --zstd -cf       0.06 s    4.5M
 gzip       bsdtar --gzip -cf       0.33 s    4.5M
 xz         bsdtar --xz -cf         3.3 s     3.1M
```

xz looks further back for repeats and tries harder, which costs time when packing and little when unpacking. It suits a file that is made once and fetched many times. zstd suits what you pack often.

`.tar.gz` and `.zip` differ in a way the picture shows. Compressing the whole row finds repeats across files, so many small, similar files pack better: the same folder is 4.5M as `.tar.gz` and 6.1M as `.zip`. But to reach the last file, everything before it must be decompressed. A zip keeps a list at its end and can hand out one file directly.

Where the simple story ends: a weak method can leave a little for a stronger one, so now and then a second pass does win something. It is never worth it. Use the stronger method once.

## exercise
Go on in `~/try/arch`.

1. Predict what `bsdtar -xf trip.tar.zst -C out` does when there is no folder `out`. Try it. Then make the folder and extract.
2. Run `cmp trip/noise.bin out/trip/noise.bin`. Predict what it prints, and say what that proves.
3. Run `bsdtar -cf loose.tar -C trip .`, which packs the contents of `trip` without the folder. List it. Where would a plain `bsdtar -xf loose.tar` put the three files? Extract it safely instead.
4. Change one thing: pack program text with `bsdtar --xz -cf inc.tar.xz -C /usr include`, then compress the result again with `gzip -k inc.tar.xz`. Predict the second size, then compare with `stat -c '%s %n' inc.tar.xz inc.tar.xz.gz`.
5. Tidy up with `cd` and `rm -r ~/try/arch`.

```hint
-C names a folder to work in, and bsdtar does not make it. An archive's paths come out as they were stored, starting in the folder where you extract. For step 4: what is left to find in bytes that are compressed already?
```

```answer
1. bsdtar -xf trip.tar.zst -C out
   bsdtar: could not chdir to 'out'

   mkdir out
   bsdtar -xf trip.tar.zst -C out

   Now out/trip holds the three files. bsdtar saw from the first
   bytes that the archive was compressed with zstd.

2. It prints nothing. cmp compares two files byte by byte and
   speaks only when they differ. A million random bytes went
   through tar and zstd and came back the same.

3. bsdtar -tf loose.tar
   ./
   ./noise.bin
   ./numbers.txt
   ./plan.txt

   There is no folder in the paths, so the files would land
   loose in the folder you stand in, and replace files there
   with the same names. Give them a folder of their own:

   mkdir loose
   bsdtar -xf loose.tar -C loose

4. 3133632 inc.tar.xz
   3134141 inc.tar.xz.gz

   The second file is about 500 bytes larger. xz left no repeats
   for gzip to find, and gzip added its own header. Your sizes
   will differ a little.

5. cd
   rm -r ~/try/arch
```

## quiz
```quiz
q: What is the difference between an archive and compression, and which of the two does tar do?
a: An archive puts many files, with their paths, bits and dates, into one file and makes nothing smaller. Compression writes bytes in a shorter form that can be turned back exactly. tar only archives; gzip, zstd or xz compress the result.
```

```quiz
q: A megabyte of random bytes and a megabyte of numbers counted upwards are compressed with gzip. Only one of them shrinks. Which, and why?
a: The numbers. Compression replaces what repeats with short notes, and a list of numbers is full of repeats. Random bytes have none, so there is nothing to replace and the file stays the same size.
```

```quiz
q: Somebody gives you a file photos.tar. What should you do before extracting it, and why?
a: List it with `bsdtar -tf photos.tar`. The paths come out exactly as stored: if they have no folder of their own, the files land loose where you stand and replace files of the same name. Extract into a new folder with -C.
```

```quiz
q: You pack a folder of JPEG photos into a zip and it is as large as the folder. Why did it not get smaller?
a: JPEG pictures are compressed already, so their bytes look random and hold no repeats for a second compression to find. The zip only gathers them into one file.
```

```quiz
q: On one folder, xz makes an archive a third smaller than zstd but takes fifty times as long to pack. When is each the right choice?
a: xz for something packed once and then stored or fetched many times, where size matters most. zstd for things you pack often, where waiting costs more than a little room.
```

```quiz
q: A file is named data.bin, but it is really a tar archive compressed with gzip. Can `bsdtar -tf data.bin` list it?
a: Yes. When reading, bsdtar looks at the first bytes of the file to learn the format and the compression. The name's ending is only a label.
```

## mistakes
- Extracting with `bsdtar` without listing first. An archive with no top folder spills its files into the folder you stand in and replaces files of the same name. Run `bsdtar -tf FILE`, then extract with `-C` into a new folder, or use `unpack`.
- Writing `bsdtar -cf trip.tar.gz trip` and thinking it is compressed. Without `-a` the ending is only a name, and the file is a plain tar. Add `-a`, or name the method: `--gzip`, `--zstd`, `--xz`.
- Packing photos, films or other archives to save room. They are compressed already, and the time is spent for nothing.
- Asking `tar` for a `.tar.zst`. `tar` is installed too and takes the same letters, but it starts an outside program to compress, and this PC has none for zstd. `bsdtar` has the methods built in.
- Locking a `.zip` and thinking its file names are secret. Anybody can list them. Use a `.7z` with its names encrypted.

## recap
- An archive joins many files into one and keeps their paths, bits and dates; compression makes bytes shorter. `.tar.gz` is one after the other.
- `bsdtar -cf` creates, `-tf` lists, `-xf FILE -C FOLDER` extracts; `-a` picks the compression from the ending.
- List before you extract, and extract into a folder of its own. **Unpack here** does that for you, for zip, tar, 7z and rar, and never overwrites.
- Compression lives on repeats: text shrinks, random and already compressed bytes do not.
- zstd is quick, xz is small and slow, gzip is read everywhere.

## next
Next you leave the file tree for the browser, and learn to drive Firefox from the keyboard.
