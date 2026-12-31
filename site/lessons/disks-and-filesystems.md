---
id: disks-and-filesystems
title: From a disk to a folder: partitions and mounts
part: system
order: 322
minutes: 26
needs: [usb-drives]
---
## idea
You have met this subject from the top: one tree, mounts, a stick that became a folder. This lesson starts at the bottom, at the disk itself, and climbs up to the folder.

To the kernel a disk is only a long row of numbered blocks of bytes. It has no files, no names and no folders: only "read block 5" and "write block 9000". The problem is everything between that row and `~/Documents/trips/plan.txt`. Three layers fill the gap.

```term partition
a slice of a disk, from one block to another, written down in a small table at the start of the disk. Each partition gets a device file of its own and is used like a separate disk.
```

A disk is sliced because different jobs need different filesystems. This PC's disk has two partitions. A small one holds the files that start the PC: the firmware, the board's own start-up program, must read it, and firmware understands only FAT. The rest of the disk belongs to Void.

The second layer is the filesystem. On a partition it is bookkeeping written into the blocks: the inodes, the folders' lists of names, which blocks belong to which file, and which are free. `ext4` is the kind on this PC's large partition; `vfat` is the FAT on the small one. Making a new filesystem on a partition writes fresh, empty bookkeeping, and whatever was there before can no longer be found.

```term UUID
a long random number written into a filesystem when it is made. It stays with that filesystem wherever the disk is plugged in. Device names such as `/dev/sda1` do not: they are handed out in the order the kernel finds the disks.
```

The third layer is the mount, which attaches a filesystem at a folder. At start-up one text file says what to mount where.

```term fstab
the file `/etc/fstab`: one line for each filesystem that is mounted at start-up, with what it is (by UUID), where it goes, its kind and its options.
```

Four tools look at the layers without changing anything: `lsblk` lists disks and partitions, `findmnt` shows what is mounted where, `df -h` shows how full each filesystem is, and `du -sh FOLDER` adds up what one folder's files take.

## example
Look at the disk and its slices.

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINTS
```

```output
NAME          SIZE TYPE FSTYPE LABEL MOUNTPOINTS
nvme0n1     931.5G disk
├─nvme0n1p1   512M part vfat   EFI   /boot/efi
└─nvme0n1p2   931G part ext4   void  /
```

One disk, `nvme0n1`, with two partitions, `p1` and `p2`. The disk itself has no filesystem; each partition has one, and each is mounted at a folder. Names and sizes differ from PC to PC.

Now the file that makes this happen at every start:

```bash
cat /etc/fstab
```

```output
UUID=xxxxxxxx-xxxx-... / ext4 defaults,noatime 0 1
UUID=XXXX-XXXX /boot/efi vfat defaults,umask=0077 0 2
tmpfs /tmp tmpfs defaults,nosuid,nodev,mode=1777 0 0
```

The x's stand for your own UUIDs. Each line reads: which filesystem, at which folder, of which kind, with which options. The third line has no disk behind it: `tmpfs` is memory, which is why `/tmp` is empty after a restart. The last number is the order in which filesystems are checked for damage at start-up; 0 means never. The number before it is no longer used.

How full is each one? Before you run this, look at the 931G above and guess the size `df` will give for `/`.

```bash
df -h / /boot/efi /tmp
```

```output
Filesystem      Size  Used Avail Use% Mounted on
/dev/nvme0n1p2  916G   32G  838G   4% /
/dev/nvme0n1p1  511M  296K  511M   1% /boot/efi
tmpfs            16G  261M   15G   2% /tmp
```

Two things here surprise. The partition is 931G, but the filesystem on it offers 916G. And 916 minus the 32 in use is 884, yet only 838 are available. Nothing is broken; both gaps have a reason, and `deeper` gives it. Your numbers will differ, and the gaps will be there.

## deeper
The layers on this PC, drawn:

```picture
 the disk /dev/nvme0n1: blocks 0 to 1953525167, 512 bytes each

 +-------+-----------+--------------------------------------+
 | table | nvme0n1p1 |              nvme0n1p2               |
 |       | 512M vfat |              931G ext4               |
 +-------+-----------+--------------------------------------+
               |                        |
        mounted at /boot/efi      mounted at /
```

Now the sizes, step by step. The disk is sold as 1 TB, and it holds 1953525168 blocks of 512 bytes, a little over 1000 billion bytes. `lsblk` counts in units of 1024 times 1024 times 1024 bytes, though it writes G, and that gives 931.5. Nothing is missing.

ext4 takes its own share when it is made: tables for 61 million inodes, ready before any file exists, and a journal in which it notes each change before making it, so that a power cut leaves the bookkeeping whole. That is the step from 931G to 916G. Then ext4 keeps 5 percent, here 46G, for root alone. When your files fill the disk, root's services can still write their logs and you can still log in and clean up. That is the step from 884G to 838G.

`df` and `du` measure in different ways. `df` asks each filesystem for its own counters, so it answers at once. `du` walks a folder, looks at every file and adds up. It counts whole blocks: a file of 6 bytes takes 4.0K. It cannot count folders you may not enter. And a file that was removed while a program still has it open takes room in `df` and is found by no `du`, because it has no name left.

fstab names filesystems by UUID because names such as `nvme0n1p2` are only the order of discovery. The UUIDs are found through links: `/dev/disk/by-uuid/` holds one symbolic link for each filesystem, named by its UUID and leading to the device file.

Two options in fstab tie back to earlier lessons. `noatime` stops the kernel from writing a new "last read" date into the inode at every read. `umask=0077` is there because FAT stores no permission bits, so the mount must make them up: here nothing for anyone but root. A USB stick has no line in fstab at all. It comes and goes, so it is mounted when it appears, in a folder under `/run/media`.

One rule to remember: mounting on a folder hides whatever that folder held, until the unmount. The files are not gone. The path walk goes into the mounted filesystem and never sees them.

## exercise
Everything here only reads.

1. Predict, then check each with `df -h PATH`: which filesystem holds `~/Downloads`? `/tmp`? `/usr/bin`?
2. Run `lsblk -o NAME,START,SIZE,PARTTYPENAME`. `START` is the block where a partition begins. Predict the size of the first partition from the two `START` numbers, at 512 bytes a block.
3. Run `du -sh /usr/bin /usr/lib /usr/share`. Predict first which is largest. Then run `du -sh /usr` and compare it with `Used` from `df -h /`. Why is `df` larger?
4. Run `ls /boot/efi`. Find the cause of the answer in `/etc/fstab`.
5. Change one thing: run `df -h /tmp`, then `echo hello > /tmp/hello.txt`, then `df -h /tmp` again. Predict which memory the file uses, and whether it will be there tomorrow.

```hint
df with a path prints the one filesystem that path is on. For step 2, subtract and multiply. For step 4, read the options of the line for /boot/efi and remember what the bits on a folder mean.
```

```answer
1. df -h ~/Downloads
   /dev/nvme0n1p2  916G   32G  838G   4% /
   df -h /tmp
   tmpfs            16G  261M   15G   2% /tmp
   df -h /usr/bin
   /dev/nvme0n1p2  916G   32G  838G   4% /

   (Each answer has a line of column names above it.) Your home
   and /usr are folders of the one ext4 filesystem at /. /tmp is
   a filesystem of its own, in memory.

2. NAME          START   SIZE PARTTYPENAME
   nvme0n1             931.5G
   ├─nvme0n1p1    2048   512M EFI System
   └─nvme0n1p2 1050624   931G Linux filesystem

   1050624 - 2048 = 1048576 blocks. Times 512 bytes that is
   536870912 bytes, exactly 512 times 1024 times 1024: the 512M.
   The second partition starts on the block after the first ends.

3. 697M    /usr/bin
   4.6G    /usr/lib
   2.5G    /usr/share
   8.3G    /usr

   /usr/lib is the largest: the kernel's drivers and every
   program's libraries. df says 32G are in use, because /usr is
   only one folder of the filesystem: your home, /var, /etc and
   /boot are on it too. Your numbers will differ.

4. Permission denied: /boot/efi - code: 13

   The line for /boot/efi has umask=0077: every bit for the group
   and for others is removed, so the folder is drwx------ root.
   FAT has no bits of its own; the mount made these up.

5. The file is in memory: /tmp is tmpfs. It is far too small to
   change the numbers of df. It will be gone after the next
   restart, with everything else in /tmp.
```

## quiz
```quiz
q: A disk is only a row of numbered blocks. Which three layers lie between it and a path such as /home/you/plan.txt, and what does each add?
a: A partition marks a slice of the blocks. A filesystem on the partition adds the bookkeeping: inodes, folders and which blocks hold which file. A mount attaches that filesystem at a folder of the one tree.
```

```quiz
q: On Linux, /etc/fstab names a filesystem by its UUID and not by a device name like /dev/sda1. Why?
a: Device names are handed out in the order the kernel finds the disks, so adding or moving a disk can change them. The UUID is written inside the filesystem and stays the same wherever the disk appears.
```

```quiz
q: `df -h` shows a filesystem with Size 916G, Used 32G and Avail 838G. 916 minus 32 is 884. Where are the other 46G?
a: ext4 keeps about 5 percent of the filesystem for root. When ordinary users fill the disk, root's services can still write and the system can still be repaired.
```

```quiz
q: You remove a file of 10 GB, but `df` shows no more free room than before. From what you know about names and inodes, what can explain it?
a: A process still has the file open. rm removed the name, but the bytes are given back only when no name is left and no process has the file open. When that program ends, the room appears.
```

```quiz
q: A disk sold as 1 TB shows as 931.5G in lsblk. Is part of it missing?
a: No. 1 TB is 1000 billion bytes. lsblk counts in units of 1024 x 1024 x 1024 bytes, which are bigger, so the same number of bytes makes fewer units: 931.5.
```

```quiz
q: A folder holds three files. A filesystem is then mounted on that folder. What do you see in the folder, and what has happened to the three files?
a: You see the mounted filesystem's files. The three files are still on the disk underneath but hidden, because every path that passes through the folder goes into the mounted filesystem. They come back at the unmount.
```

## mistakes
- Writing to a disk's device file, such as `/dev/sda`, with the wrong name. It overwrites the partition table or the filesystem's bookkeeping, and every file on that disk is lost. Run `lsblk` first and read the name and size twice.
- Reading the `tmpfs` lines of `df` as room on the disk. They are memory, and their size is only an upper limit.
- Changing `/etc/fstab` without a copy. A wrong line can keep the PC from starting. Copy the file first and change it with `sudoedit`.
- Using `du` on a huge folder to learn whether the disk is full. It walks every file and takes long. `df -h` answers at once.
- Expecting `Avail` and `Used` to add up to `Size`. On ext4 the share kept for root stands between them.

## recap
- A disk is a row of blocks; a partition is a slice of it; a filesystem is the bookkeeping that turns a slice into files and folders; a mount puts it in the tree.
- `/etc/fstab` lists what is mounted at start-up, by UUID, because device names can change.
- `lsblk` shows disks and partitions, `findmnt` the mounts, `df -h` how full a filesystem is, `du -sh` what a folder takes.
- Sizes shrink at each layer for a reason: units of 1024, the filesystem's own tables, and the 5 percent kept for root.
- Mounting on a folder hides what the folder held.

## next
Next you pack many files into one and make it smaller: archives and compression.
