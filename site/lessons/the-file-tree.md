---
id: the-file-tree
title: One tree, and folders that are not on the disk
part: system
order: 292
minutes: 24
needs: [what-void-is]
---
## idea
Every path on this PC starts at `/`, in one tree. Hundreds of packages put files into that tree, and each program must find the others' files without asking. The problem is agreement: where does each kind of file go? The answer is that every top folder has one job. Files are sorted by what kind they are and how often they change, never by which program they belong to.

- `/usr`: programs and their fixed data, from packages. It changes only at an update. `/bin`, `/lib` and `/sbin` are signposts that lead into `/usr`.
- `/etc`: settings for the whole PC, as text.
- `/var`: what the system writes while it runs, such as the logs in `/var/log` and the lists xbps keeps.
- `/home`: one folder for each person.
- `/boot`: the kernel and the files that start it.
- `/tmp`: scratch space for any program.
- `/run`: notes about the system since it started, such as which services are up.

```term filesystem
one tree of folders and files together with the thing that stores it: a part of a disk, a piece of memory, or the kernel itself.
```

```term mount
to attach a filesystem at a folder of the one tree, so that its files appear under that folder. The folder is then called a mount point.
```

The one tree is several filesystems joined together. Most of the folders above are on the disk. `/tmp` and `/run` are held in memory on this PC, so both are empty again after every restart.

A second problem: programs need to ask the kernel things. Which processes exist? How much memory is free? Which devices are plugged in? A new kind of question for each would need a new tool for each. Instead the kernel answers through the tree, with three folders that are stored nowhere.

```term virtual filesystem
a folder whose files are stored nowhere: the kernel writes the contents of each one at the moment a program reads it.
```

- `/proc`: one folder for each process, named by its PID, and the kernel's own facts.
- `/sys`: every device and driver the kernel knows.
- `/dev`: the devices themselves, as files.

```term device file
a file in /dev that stands for a device. What a program reads from it or writes to it goes to the device's driver, not to a disk.
```

This is the meaning of "everything is a file". A process's facts, a disk and a terminal window all answer to the same open, read and write as a text file. So the tools you know already, such as `cat` and `echo`, work on all of them.

## example
Ask which filesystems make up the tree.

```bash
findmnt -o TARGET,SOURCE,FSTYPE
```

```output
TARGET                        SOURCE         FSTYPE
/                             /dev/nvme0n1p2 ext4
├─/proc                       proc           proc
├─/sys                        sysfs          sysfs
│ ├─/sys/kernel/security      securityfs     securityfs
│ ├─/sys/firmware/efi/efivars efivarfs       efivarfs
│ └─/sys/fs/cgroup            cgroup2        cgroup2
├─/dev                        devtmpfs       devtmpfs
│ ├─/dev/pts                  devpts         devpts
│ └─/dev/shm                  tmpfs          tmpfs
├─/run                        tmpfs          tmpfs
│ ├─/run/user/1000/gvfs       gvfsd-fuse     fuse.gvfsd-fuse
│ └─/run/user/1000/doc        portal         fuse.portal
├─/boot/efi                   /dev/nvme0n1p1 vfat
└─/tmp                        tmpfs          tmpfs
```

Each line is one filesystem and the folder where it is mounted. `/` is of the type `ext4` and lives on a part of the disk, named `/dev/nvme0n1p2`; a second, small part is mounted at `/boot/efi`. Everything not listed, such as `/usr`, `/etc` and `/home`, belongs to `/` and is on the disk with it. `tmpfs` means memory. For `/proc`, `/sys` and `/dev` the source is only a label, because nothing stores them. The two lines under `/run/user` belong to helpers of the desktop. The disk's name differs from PC to PC.

Now read a file the kernel writes. Guess first: will the two answers be the same?

```bash
cat /proc/uptime
cat /proc/uptime
ls -l /proc/uptime
```

```output
763289.64 3091518.58
763291.64 3091542.13
.r--r--r-- 0 root 25 Dec 13:50 /proc/uptime
```

The first number is the seconds since the PC started; the second adds up the idle time of all the processor's cores. The answers differ because nothing is stored: each `cat` asked, and the kernel wrote a fresh line. That is also why the size is 0 for a file that clearly has contents. There is no stored text to measure.

Last, the case that surprises: a file that keeps nothing.

```bash
echo hello > /dev/null
cat /dev/null
ls -l /dev/null
```

```output
crw-rw-rw- 1,3 root 22 Dec 11:55 /dev/null
```

The first two commands print nothing. `/dev/null` is a device file whose driver throws away all that is written and has nothing to give when read. The `c` at the start of the line marks a device that takes bytes one after another. Where a size would stand there are two numbers, `1,3`: they tell the kernel which driver, and which of that driver's devices. Sending output to `/dev/null` is how a command is made silent.

## deeper
When a program opens `/proc/uptime`, the kernel walks the path one name at a time. It starts in `/`, which is ext4. At `proc` it finds that another filesystem is mounted on that folder, and goes on inside it. The rest of the path is handed to that filesystem.

```picture
 /                 ext4, on the disk
 ├── usr etc var home boot      the same ext4
 ├── boot/efi      vfat, a second part of the disk
 ├── tmp           tmpfs: memory, empty after a restart
 ├── run           tmpfs: memory, empty after a restart
 ├── proc          the kernel: processes and facts
 ├── sys           the kernel: devices and drivers
 └── dev           the kernel: devices as files
```

Every type of filesystem is a piece of the kernel that answers the same few requests: find this name, open, read, write. ext4 answers from blocks of the disk. tmpfs answers from memory. proc answers by running a small function that prints the fact as it is now. The program that asked cannot tell which kind answered, and does not need to. The `>` you used to fill `plan.txt` filled a device in the same way.

This explains what you saw in `/proc/PID` in the lesson on processes: those folders appear when a process starts and vanish when it ends, because they are the kernel's list shown as folders.

It also shows the difference between a setting and a state. `/etc/hostname` is a file on the disk that holds the PC's name. At start-up one line of a script copies it into `/proc/sys/kernel/hostname`, which is the name the kernel uses now. The file in `/etc` is what should be; the file in `/proc` is what is.

Where the simple story ends: you cannot make, rename or remove files in `/proc` and `/sys`, and most of them can be changed only by the administrator. Sizes there mean nothing: `/proc/kcore` claims 141T, far more than the disk holds, and takes no room. And a disk's own device file, such as `/dev/nvme0n1`, gives the raw bytes of the whole disk with no files or folders in them. Folders and names exist only once a filesystem on the disk is mounted.

## exercise
Nothing here changes a stored file.

1. Predict first: which of these four are on the disk? `/etc/hostname`, `/proc/sys/kernel/hostname`, `/tmp`, `/usr/bin/bash`. Check each with `findmnt -T PATH`, which prints the filesystem a path lives on.
2. Print `/etc/hostname` and `/proc/sys/kernel/hostname`. Both hold the same name. Which one does a restart build again, and from what?
3. Open a second terminal with `Super+Enter`. Run `tty` in each: it prints the device file of that window. In the first, run `echo hello > /dev/pts/N`, with the second window's number for `N`. Predict where `hello` shows.
4. Run `od -A n -t x1 -N 8 /dev/urandom` twice (`-N 8` stops after 8 bytes). Then predict what the same command prints for `/dev/zero`, and try it.

```hint
ext4 and vfat are on the disk; tmpfs, proc, sysfs and devtmpfs are not. For step 3, remember that echo does not know what kind of file it writes to.
```

```answer
1. findmnt -T /etc/hostname
   / /dev/nvme0n1p2 ext4 rw,noatime
   findmnt -T /proc/sys/kernel/hostname
   /proc proc proc rw,nosuid,nodev,noexec,relatime
   findmnt -T /tmp
   /tmp tmpfs tmpfs rw,nosuid,nodev,relatime,inode64
   findmnt -T /usr/bin/bash
   / /dev/nvme0n1p2 ext4 rw,noatime

   A line of column names stands above each answer, and the last
   column lists the mount's options. Two of the four are on the
   disk. /tmp is memory, and the file in /proc is stored nowhere.

2. cat /etc/hostname
   cat /proc/sys/kernel/hostname

   Both print the name you chose at install. The one in /proc is
   built again at every start, by copying the file in /etc.

3. tty prints /dev/pts/0 in one window and /dev/pts/1 in the other
   (your numbers may differ). After

   echo hello > /dev/pts/1

   the word shows in the second window. echo wrote to a file; the
   file is that window.

4. Two different rows of eight bytes, for example

    5a df 6e 95 4b e0 63 5d
    2f 4e 6b 78 b0 f4 36 ad

   /dev/urandom gives random bytes, new at every read. /dev/zero
   gives bytes that are all zero:

    00 00 00 00 00 00 00 00
```

## quiz
```quiz
q: On Linux, `ls -l /proc/uptime` shows a size of 0, yet `cat /proc/uptime` prints a line of numbers. How can both be true?
a: /proc is a virtual filesystem: nothing is stored, so there is nothing to measure. The kernel writes the line at the moment cat reads it, which is also why two reads give different numbers.
```

```quiz
q: On this PC /tmp is a filesystem kept in memory. You save a file in /tmp and restart the PC. What do you find, and why?
a: The file is gone. Memory is emptied when the power goes, and /tmp is made new and empty at every start. Files to keep belong in your home, which is on the disk.
```

```quiz
q: A command ends with `> /dev/null`. Where does its output go, and why would anyone write that?
a: Nowhere: /dev/null is a device file whose driver throws away everything written to it. It makes a command silent when only its effect matters, not its text.
```

```quiz
q: On Linux, why can `cat`, a program made to print text files, also show how long the PC has been on or the facts of a running process?
a: The kernel shows those facts as files under /proc. A file there answers the same open and read as a stored file, so cat needs to know nothing special.
```

```quiz
q: On Void, a program's settings, its log and the program itself are in three different top folders. Which three, and what is the reason for splitting them?
a: /etc holds the settings, /var/log the log, /usr/bin the program. Files are sorted by kind and by how they change: packages replace /usr, you edit /etc, and the running system writes /var.
```

```quiz
q: `echo hello > /dev/pts/1` makes the word appear in another terminal window. What does that show about terminal windows?
a: Each window is a device file under /dev/pts. Writing to that file hands the bytes to the terminal, which draws them, so echo needs no knowledge of windows.
```

## mistakes
- Looking for one folder that holds everything of a program. There is none: the program is in `/usr/bin`, its data in `/usr/share`, its settings in `/etc` and in your `~/.config`. `xbps-query -f NAME` lists where a package put its files.
- Keeping something you need in `/tmp`. It is memory on this PC and is empty after a restart. Use your home.
- Changing a value under `/proc` or `/sys` and expecting it to last. Those files are the kernel's state now, and they are built again at every start. A lasting setting is a file in `/etc` that is applied at start-up.
- Reading sizes in `/proc` as room used on the disk. Nothing there is stored, so the numbers say nothing about the disk.

## recap
- Each top folder has one job: `/usr` programs, `/etc` settings, `/var` what the system writes, `/home` people, `/boot` the kernel.
- The tree is several filesystems mounted together; `findmnt` shows which folder is which.
- `/tmp` and `/run` are memory: empty after every restart.
- `/proc`, `/sys` and `/dev` are the kernel shown as files, written at the moment you read them.
- Because everything answers to open, read and write, `cat` and `echo` work on facts and devices as on text files.

## next
Next you see who may read, write and run each file in the tree: users, groups and the nine permission bits.
