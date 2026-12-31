---
id: backups
title: A copy somewhere else: backups
part: system
order: 512
minutes: 24
needs: [keeping-it-healthy]
---
## idea
The routine of the last lesson guards the system's files, and it ended on a gap: nothing on this PC checks or copies your own. The two kinds of file are not equally at risk. The system can be built again from the installer's stick, because every package is still in Void's repository. Your notes, pictures and code exist once, on one disk. A disk can fail without warning, `rm` asks no question, and a PC can be stolen. The problem is that one accident takes everything that exists only once.

```term backup
a second copy of your files, made at a known moment and kept apart from the first, from which they can be brought back.
```

```term restore
to bring files back from a backup. A backup is worth exactly as much as the restore it allows.
```

Each part of that definition answers one kind of loss.

- **Apart.** A copy on the same disk dies with the disk. A copy on a USB drive in the same room burns or is stolen with the PC. So the old rule asks for three copies: the one you work on, one on a drive at home, and one kept somewhere else.
- **At a known moment.** A mistake is often found days later. If the backup is one copy that is replaced each time, the mistake has replaced the good version by then. So keep several, with the date in the name.
- **Brought back.** A backup that was never restored is a hope. Restore one file now and then, and compare it with the original.

What is worth keeping is what you made and cannot download again: `~/Documents`, `~/Pictures`, `~/code`, `~/notes.md`, and your settings in `~/.config`. Leave out the system, `~/.cache`, and games, which Steam can fetch again.

The tools are ones you know. `bsdtar` packs a folder into one archive file and unpacks it again, as in the lesson on archives. `cp -a` copies a folder with its dates and permission bits. `sha256sum` tells whether two files hold the same bytes.

Two things look like backups and are not. A second copy on the same disk guards against a slip of the hand, not against the disk. And a copy that follows every change at once is a mirror: delete or spoil a file here, and it is deleted or spoiled there in the same moment.

## example
Practise with a small folder first. A folder named `drive` stands in for the USB drive.

```bash
mkdir -p ~/try/backup && cd ~/try/backup
mkdir notes drive
echo "Kyoto, 3 nights" > notes/trip.txt
echo "passport, charger" > notes/packing.txt
bsdtar -czf drive/notes-2026-12-30.tar.gz notes
bsdtar -tzf drive/notes-2026-12-30.tar.gz
```

```output
notes/
notes/packing.txt
notes/trip.txt
```

`-czf` creates an archive, compressed, in the named file. `-tzf` lists what an archive holds without unpacking it. The date in the name is typed by hand: it says which moment this copy shows.

Now the case that surprises. The next day you spoil a file without noticing, and make the day's backup in two ways: a plain copy, and a new dated archive. Predict what the plain copy on the drive holds afterwards.

```bash
echo "Osaka" > notes/trip.txt
cp -a notes drive/
bsdtar -czf drive/notes-2026-12-31.tar.gz notes
cat drive/notes/trip.txt
```

```output
Osaka
```

The plain copy holds the mistake. It did its job exactly: it made the drive look like the folder, and the folder was already wrong. Any backup that keeps only the newest state has this fault. The good line still exists in one place, the archive from the day before. Restore that one file into a separate folder; `-x` unpacks, `-C` says where, and the name at the end picks the file.

```bash
mkdir restore
bsdtar -xzf drive/notes-2026-12-30.tar.gz -C restore notes/trip.txt
cat restore/notes/trip.txt
```

```output
Kyoto, 3 nights
```

The older archive gave the file back. Restoring into `restore`, not over `notes`, lets you look before you replace anything.

Last, prove that a backup holds what you think. Restore the other file from the newest archive and compare hashes:

```bash
bsdtar -xzf drive/notes-2026-12-31.tar.gz -C restore notes/packing.txt
sha256sum notes/packing.txt restore/notes/packing.txt
```

```output
5ec465b0ce19f963...6fcc977c4d  notes/packing.txt
5ec465b0ce19f963...6fcc977c4d  restore/notes/packing.txt
```

The hashes are shortened here. They are equal, so the two files are the same, byte for byte.

## deeper
Ask of each copy what it survives:

```picture
                     the working    a drive      a drive kept
 what happens        copy           at home      somewhere else
 -----------------   -----------    ---------    --------------
 a wrong rm          lost           kept         kept
 the disk fails      lost           kept         kept
 fire or theft       lost           lost         kept
 a mistake found     spoiled        an older     an older
   a week later                     archive      archive
```

No single copy covers every row. That is the whole reason for three copies and for dates.

Why an archive, and not a plain `cp -a`, on a USB drive? The lesson on drives showed that most sticks carry FAT, which has no place for owners, permission bits or links. `cp -a` cannot keep on the stick what the stick cannot store. An archive is one ordinary file. The names, bits, dates and links of everything inside travel in the file itself, and come back when it is unpacked on a real filesystem.

The same lesson showed that the kernel writes to a drive late. An archive is on the stick only after the eject has returned. For a backup, go one step further. Record the hash when you make the archive, then eject, plug the stick in again, and check: now `sha256sum` reads what the stick really holds, not what memory remembers.

```bash
cd drive
sha256sum *.tar.gz > SHA256SUMS
sha256sum -c SHA256SUMS
```

```output
notes-2026-12-30.tar.gz: OK
notes-2026-12-31.tar.gz: OK
```

`-c` reads the list, hashes each named file again, and compares. A stick that has started to lose data answers `FAILED` for that file, months before you need it.

For your real home, the same lines with real paths, typed in the stick's folder under `/run/media`:

```bash
bsdtar -czf home-2026-12-31.tar.gz --exclude .cache --exclude Steam -C ~ .
```

`-C ~ .` means "go to the home folder and pack everything there", and each `--exclude` leaves out every folder of that name.

The copy that leaves your house can be lost or found by a stranger. `gpg -c FILE` asks for a passphrase and writes an encrypted `FILE.gpg`, with the symmetric encryption from the lesson on keys. Without the passphrase nobody reads it, and that includes you.

The limit of all this: a backup holds the files as they were when it was made. Work done since is not in it. How often you make one decides how much you can lose.

## exercise
Work in `~/try/backup`, after the example.

1. Predict first: after the example, which archive holds `Kyoto, 3 nights` and which holds `Osaka`? Check both without unpacking over anything: `bsdtar -xOzf ARCHIVE notes/trip.txt` prints one file from an archive to the screen (`O` is a capital letter).
2. Make the list of hashes and check it, as in the deeper part.
3. Change one thing. Add a line to the end of the older archive with `echo x >> notes-2026-12-30.tar.gz`. Predict what `sha256sum -c SHA256SUMS` prints now, then run it.
4. Predict: which of your three practice copies would survive `rm -r ~/try`? What does that say about a folder named `drive` on the same disk?
5. Clean up with `cd` and `rm -r ~/try/backup`.

```hint
An archive is a file like any other: one changed byte, a new hash. For step 4, ask where the folder drive is stored.
```

```answer
1. bsdtar -xOzf drive/notes-2026-12-30.tar.gz notes/trip.txt

   Kyoto, 3 nights

   bsdtar -xOzf drive/notes-2026-12-31.tar.gz notes/trip.txt

   Osaka

   Each archive shows the folder as it was on its day. The mistake
   is in the newer one only.

2. cd drive
   sha256sum *.tar.gz > SHA256SUMS
   sha256sum -c SHA256SUMS

   notes-2026-12-30.tar.gz: OK
   notes-2026-12-31.tar.gz: OK

3. echo x >> notes-2026-12-30.tar.gz
   sha256sum -c SHA256SUMS

   notes-2026-12-30.tar.gz: FAILED
   notes-2026-12-31.tar.gz: OK
   sha256sum: WARNING: 1 computed checksum did NOT match

   Two added bytes gave the file a different hash. The check does
   not know what changed, only that the file is no longer the one
   that was recorded.

4. None. notes, drive and restore are all folders on the PC's one
   disk, inside ~/try. A copy on the same disk shares every danger
   of the original except a slip that hits one of them alone. A real
   backup is on another device.

5. cd
   rm -r ~/try/backup
```

## quiz
```quiz
q: Every evening a script copies your documents folder over yesterday's copy on a USB drive. On Monday you spoil a file by accident and notice on Thursday. Can the drive give the good version back? Why?
a: No. Each evening's copy replaced the one before, so since Monday evening the drive holds the spoiled file too. Only a backup that keeps older, dated copies can return a version from before the mistake.
```

```quiz
q: Why is a second copy of your files in another folder on the same disk not a backup?
a: It shares the fate of the disk. If the disk fails or the PC is stolen, both copies are gone together. It protects only against a mistake that touches one copy and not the other.
```

```quiz
q: You made a backup archive on a USB stick months ago. How can you find out whether the stick still holds it undamaged, without unpacking it?
a: Compare hashes. Record the archive's SHA-256 hash when it is made, and later let `sha256sum -c` compute it again from the stick. One changed byte gives a different hash, and the check prints FAILED.
```

```quiz
q: The system files of this Void PC are not part of the backup of the home folder. Why is that a sound choice?
a: They can be built again: the installer fetches every package from Void's repository. Your own files exist nowhere else, so the room on the backup drive goes to them.
```

```quiz
q: A folder is copied with `cp -a` to a FAT-formatted USB stick and back. The files' permission bits have changed. Why, and what avoids it?
a: FAT has no place to store owners or permission bits, so they are lost on the stick and made up again when read. Packing the folder into a tar archive avoids it: the bits are written inside the archive file and return when it is unpacked.
```

```quiz
q: Someone says: "My files are synced to a second device the moment I change them, so I need no backup." What kind of loss does that leave open?
a: Their own mistakes, and any damage to a file. A sync repeats every change at once, a deletion or a spoiled file included, so both copies are wrong together. A backup is a copy from an earlier moment that later changes cannot touch.
```

## mistakes
- Keeping one backup and overwriting it each time. A mistake you have not noticed is copied over the last good version. Give every archive a date and keep several.
- Never restoring anything. An archive that cannot be unpacked, or that leaves out the one folder you needed, is found on the worst day. Restore one file into a spare folder after each backup.
- Pulling the stick out when the command returns. The kernel may still hold part of the archive in memory. Eject first, as the lesson on drives showed.
- Leaving the only backup beside the PC. Fire and theft take both. One copy belongs in another place.
- Packing a large home into one archive on a FAT stick and getting "File too large". One file there must stay under 4 GiB. Leave large folders such as `~/Videos` out with `--exclude` and copy them on their own.

## recap
- The system can be installed again; your own files exist once. A backup is a dated second copy, kept apart, that you can restore from.
- Three copies cover what one cannot: the working copy, a drive at home, a drive somewhere else.
- Keep several dated archives, because a mistake found late has already reached the newest copy.
- An archive carries names, bits and dates inside one file, so it survives a stick that cannot store them.
- A backup is proven only by a restore and a matching hash.

## next
Next: the doors this PC has open to the network, and who may knock on them.
