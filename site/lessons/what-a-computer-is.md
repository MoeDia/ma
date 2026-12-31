---
id: what-a-computer-is
title: Inside the box: processor, memory, disk
part: system
order: 232
minutes: 20
needs: [help-man-tldr]
---
## idea
You have run `ls`, `cp` and `echo Kyoto > plan.txt`. Each time, three parts of this PC worked together, and one program stood between them and your command. Knowing the four explains why some things are fast and others slow, and why some things survive a restart and others do not.

```term processor
the part that does the work, also called the CPU. It follows instructions one after another: add two numbers, compare them, fetch a number from memory, jump to another instruction. It does thousands of millions of these each second, and nothing else.
```

```term core
one worker inside the processor. Each core follows its own row of instructions, so several programs can run at the same moment.
```

```term memory
the working space, also called RAM. A running program and everything it works on are held here, because the processor can reach any part of it almost at once. It holds its contents only while the power is on.
```

```term disk
the store. Your files and every installed program are kept here. It keeps its contents with no power, and it is much larger and much slower than memory.
```

A program on the disk is only a file. To run it, it is copied into memory, and the processor follows its instructions there. `echo Kyoto > plan.txt` ended with a file on the disk, so `plan.txt` is still there after a restart. A line you typed and never ran existed only in memory, and a restart loses it.

Now the problem. Many programs run at once, and all of them want the same processor, memory and disk. If each one drove those parts itself, a mistake in one could overwrite the memory or the files of another.

```term kernel
the one program that controls the hardware. It starts first, stays in memory until the PC is switched off, and shares out the processor, the memory and the disk. Every other program must ask it for anything outside its own memory.
```

On this PC the kernel is Linux. So `ls` never touches the disk itself. It asks the kernel for the names in a folder; the kernel knows how this disk works, reads them and hands them back. The same `ls` works on any kind of disk for that reason.

Three commands show the real parts and change nothing: `lscpu` for the processor, `free -h` for the memory, `lsblk` for the disks.

## example
Ask about the processor.

```bash
lscpu
```

It prints about fifty lines. These are the ones to read:

```output
CPU(s):                                  12
Model name:                              AMD Ryzen 5 9600X 6-Core Processor
Thread(s) per core:                      2
Core(s) per socket:                      6
CPU max MHz:                             5486.4409
```

This processor has 6 cores. Each core can keep two rows of instructions going, so the kernel sees 12 places to put work: that is the `CPU(s)` line. `CPU max MHz` is the top speed of its clock: about 5486 million ticks each second, and every tick moves the instructions one step on.

Now the memory. `-h` asks for sizes a person can read.

```bash
free -h
```

```output
           total        used        free      shared  buff/cache   available
Mem:        30Gi       2.3Gi        25Gi       116Mi       3.1Gi        27Gi
Swap:         0B          0B          0B
```

`total` is the memory the kernel has to share out. `used` is held by running programs. `free` is held by nothing. The numbers change from minute to minute, and from PC to PC.

Here is the part that surprises: `used` and `free` do not add up to `total`. Most of what is missing is under `buff/cache`. When a file is read from the disk, the kernel keeps a copy in memory that nothing else needs, so the next read of that file is fast. It gives the copy up the moment a program asks for space. That is why `available`, what programs could still get, is larger than `free`. The `Swap` line is all zeros because this PC has no swap; a later lesson explains it.

Last, the disks.

```bash
lsblk
```

```output
NAME        MAJ:MIN RM   SIZE RO TYPE MOUNTPOINTS
nvme0n1     259:0    0 931.5G  0 disk 
├─nvme0n1p1 259:1    0   512M  0 part /boot/efi
└─nvme0n1p2 259:2    0   931G  0 part /
```

One disk, `nvme0n1`, cut into two parts. The small part holds files for starting the PC. The large part is joined to the tree at `/`: everything you reach by a path lives on it. A USB stick would show as one more disk.

## deeper
Why does memory forget and the disk keep? Memory stores each piece of data as a small electric charge that leaks away in a fraction of a second, so it is written again and again while the power is on. The disk here is a solid-state drive: it has no moving parts and traps each charge behind an insulating layer, where it stays for years. Getting a charge into or out of that trap takes many more steps. That is the trade: memory is fast and forgets, the disk is slow and keeps.

How slow? These are rough sizes, not measurements of this PC:

```picture
 one tick of the processor's clock     about 0.2 ns
 fetch a number from memory            about 100 ns     500 ticks
 read a small piece from this disk     about 50,000 ns  250,000 ticks

 (1 ns is one thousand-millionth of a second)
```

If a tick took one second, a fetch from memory would take eight minutes and a read from the disk three days. This is the reason for `buff/cache`: a copy in memory saves the trip.

```term system call
a request from a program to the kernel, such as "open this file", "read from it" or "give me more memory". It is the only way out of a program's own memory.
```

```picture
   firefox       bash        ls        mpv     each program sees
      |            |          |         |      only its own memory
      +------------+----+-----+---------+
                        |  system calls
               +------------------+
               |      kernel      |   the only one that
               +------------------+   touches the hardware
                 |       |      |
            processor  memory  disk   (and screen, sound, network)
```

The simple story, "saved means on the disk", is not quite true. When a program writes a file, the kernel first keeps the new data in memory and tells the program it is done. It writes the data to the disk a little later, on this PC within about thirty seconds. A power cut in that gap loses the last changes. It is also why a USB stick must be ejected before you pull it out: ejecting makes the kernel finish its writing first.

## exercise
Use only the three commands of this lesson.

1. Predict first: of the number of CPUs, the total memory and the size of the disk, which will be different if you look again tomorrow? Which columns of `free -h` will be?
2. Run `free -h` and note `used`, `free` and `buff/cache`. Predict what each does when Firefox opens. Open Firefox from the launcher (`Super+D`, type `fire`, `Enter`), go back to the terminal and run `free -h` again.
3. Predict again: when you close Firefox, do all three numbers go back? Close it and look.

```hint
Firefox is a large program on the disk. To run, it must be read from the disk and held in memory. Think about what the kernel does with a file it has just read.
```

```answer
1. None of the three: they are the hardware. In free -h, used, free,
   buff/cache and available change all the time.

2. free -h, before and after. used goes up by some hundreds of Mi (the
   amount depends on the pages Firefox opens), because Firefox and its
   data now sit in memory. buff/cache goes up as well: the files of
   Firefox were read from the disk, and the kernel kept copies.
   free goes down by about the sum of the two.

3. used falls back to about what it was: the memory of a program that
   ended is handed back. buff/cache stays up: the kernel keeps the
   copies in case they are needed again, which is why Firefox opens
   faster the second time. available is nearly what it was at the
   start, because cache counts as memory programs can still get.
```

## quiz
```quiz
q: A PC is switched off and on again. A saved file is still there, but the text typed into a program and never saved is gone. Why?
a: The saved file was on the disk, which keeps its contents without power. The unsaved text was only in memory, which holds data only while the power is on.
```

```quiz
q: On Linux, `free -h` shows total 30Gi, used 2Gi and free 18Gi. Where is the other 10Gi, and can programs still get it?
a: In buff/cache: copies of files the kernel has read from the disk, kept in memory nothing else needs. Yes: the kernel gives that memory up as soon as a program asks, which is what the `available` column counts.
```

```quiz
q: Why are ordinary programs not allowed to read the disk directly, and what do they do instead?
a: Many programs share one disk, and a mistake in one could destroy the files of another. Each program asks the kernel with a system call, and the kernel, the only program that controls the hardware, does the reading.
```

```quiz
q: A processor has 6 cores and each core runs 2 threads. How many CPUs does the kernel count, and what does that number mean?
a: 12. The kernel has 12 places to put work at the same moment.
```

```quiz
q: Opening a large program takes four seconds the first time after a restart and one second the next time. What changed?
a: The first time, the program's files had to be read from the disk, which is slow. The kernel kept copies in memory (the cache), so the second start reads them from memory.
```

## mistakes
- Reading a small `free` number as "memory is full". Most of the rest is cache, which the kernel gives up when asked. Read `available`.
- Pulling out a USB stick as soon as a copy seems done. The kernel may still hold the last data in memory, and the file on the stick is cut short. Eject first.
- Calling the disk "memory". They are two parts with opposite strengths: memory is small, fast and forgets; the disk is large, slow and keeps. A full disk and full memory are different problems.
- Expecting 12 CPUs to make one program 12 times faster. A program runs on one core unless it was written to split its work.

## recap
- The processor follows instructions, memory holds what is running, the disk holds what is kept.
- Memory is fast and loses everything at power off; the disk is slow and keeps everything.
- The kernel is the only program that touches the hardware; all others ask it with system calls.
- Memory that nothing needs is used as a cache of files from the disk, so `available` matters more than `free`.
- `lscpu`, `free -h` and `lsblk` show the processor, the memory and the disks without changing anything.

## next
Next: bits and bytes, the single form in which the processor, the memory and the disk hold everything.
