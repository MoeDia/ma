---
id: memory-and-swap
title: Memory: used, cached, free
part: system
order: 422
minutes: 24
needs: [btop]
---
## idea
btop's mem box shows four numbers: used, available, cached and free. Free is often the smallest, and that worries people for no reason. This lesson is about what the kernel does with memory nobody asked for.

The problem is the gap between memory and the disk. Memory answers almost at once; even a fast disk is many times slower. Every file a program opens must come from the disk. So the kernel does something simple: when it has read a file, it keeps the bytes in memory that no program is using.

```term page cache
copies of file contents that the kernel keeps in otherwise unused memory. A second read of the same file is served from the copy, and the disk is not asked.
```

The cache costs nothing. Each page of it is a copy of something that is safe on the disk, so the moment a program needs memory, the kernel drops cache pages and hands the memory over. Memory that holds nothing does no work. A PC that has been on for a while has filled most of its spare memory with cache, and that is the healthy state.

So "free" is the wrong number to watch. The right one is this:

```term available
the memory that programs could still get: what is free, plus the cache that can be dropped at once.
```

`free -m` prints the kernel's count in MiB; `free -h` picks units for you.

- `total`: all the memory the kernel has.
- `used`: total minus available, so what could not be handed out now.
- `free`: memory that holds nothing at all.
- `shared`: files that live only in memory, such as everything in `/tmp`.
- `buff/cache`: the page cache, the shared files included.
- `available`: what programs can still get.

Two more words belong here, for the day memory does run out.

```term swap
space on a disk where a kernel can park memory pages that have not been used for a while. This PC has none: the installer sets up no swap.
```

```term OOM killer
the part of the kernel that ends a process when memory is exhausted and nothing more can be freed. OOM stands for out of memory.
```

## example
Look at the whole table once.

```bash
free -m
```

```output
           total        used        free      shared  buff/cache   available
Mem:       30997        3137       18023         444       10410       27859
Swap:          0           0           0
```

Your numbers differ. Of 30997 MiB, 27859 are available, though only 18023 are free: the difference is cache. `used` is 30997 minus 27859. The Swap line is all zeros because there is no swap.

Now make the cache grow. One of the font files on this PC is 474 MiB. Copy it to `/dev/null`, so that every byte must be read. `time` in front of a command reports how long it took; read the line `real`.

```bash
time cp /usr/share/fonts/TTF/IosevkaSlab.ttc /dev/null
free -m | rg Mem
```

```output

real    0m0.207s
user    0m0.000s
sys     0m0.028s
Mem:       30997        3138       17549         444       10883       27859
```

`free` fell by 474 and `buff/cache` rose by 473: the file is now in the cache. `available` did not move at all, and `used` moved by 1. Nothing was taken from any program. Run the `time` line again:

```output

real    0m0.013s
user    0m0.001s
sys     0m0.012s
```

Sixteen times faster, because the disk was not asked. If your first run was already this fast and your numbers did not move, the file was in your cache before you started.

Now the case that surprises. You know that `/tmp` is a filesystem in memory. Write 500 MiB of zero bytes there and guess which columns move.

```bash
head -c 500M /dev/zero > /tmp/big.bin
free -m | rg Mem
rm /tmp/big.bin
free -m | rg Mem
```

```output
Mem:       30997        3648       17039         944       11383       27348
Mem:       30997        3143       17544         444       10883       27853
```

This time `available` fell by about 500, and `used` rose. The file is counted under `buff/cache` like the font, but it cannot be dropped: there is no copy on a disk to fall back on. Only `rm` gave the memory back.

## deeper
The second `free` line of the example, drawn to show which numbers overlap:

```picture
 |<---------------------- total: 30997 MiB ---------------------->|
 +----------+------+------------------------+---------------------+
 | programs | /tmp | copies of disk files   | free                |
 | and the  |      |                        |                     |
 | kernel   | 444  | about 10440            | 17549               |
 +----------+------+------------------------+---------------------+
            |<---- buff/cache: 10883 ------>|
 |<-- used: 3138 ->|<----------- available: 27859 --------------->|
```

Used plus available is the total, always. Used plus free plus buff/cache is more than the total, because the files in `/tmp` are counted twice: they are cache by kind, and used because they cannot be given up. The kernel also holds back a small reserve, so available is a little less than free plus the copies.

`free` reads its numbers from `/proc/meminfo`, in kB. The same facts, from the source:

```bash
rg 'MemTotal|MemFree|MemAvailable|Shmem:|SwapTotal' /proc/meminfo
```

```output
MemTotal:       31741300 kB
MemFree:        17964848 kB
MemAvailable:   28521720 kB
SwapTotal:             0 kB
Shmem:            454908 kB
```

Now the day it runs out. Programs ask for more and more, the kernel drops cache until none is left to drop, and a request still cannot be met. A kernel with swap would move pages that have rested longest to the disk. That keeps everything alive, but each parked page must be fetched back when it is touched, and a PC that lives from its swap answers a key press after seconds.

This PC has no swap, so the kernel takes the other road at once: the OOM killer picks one process and removes it with KILL, the signal no program can catch. It picks by a score, kept for every process in `/proc/PID/oom_score`, and the score is mostly the share of memory the process holds. The largest goes first, since ending it frees the most.

```bash
ps -eo rss,comm --sort=-rss | head -4
```

```output
  RSS COMMAND
601796 firefox
564664 firefox
471764 Isolated Web Co
```

`rss` is the memory a process holds right now, in kB, and `--sort=-rss` puts the largest first. Firefox leads on most days. It also raises the score of the processes that hold its tabs, on purpose: if memory runs out, one tab is lost and shows a crash page, and the browser lives. What you would see is a program that vanishes without a word. The kernel writes the reason into its log.

With 30 GiB this is rare. The usual cause is a single program that grows without end, or a huge file written into `/tmp`. That is also why `/tmp` is limited to half the memory: `df -h /tmp` shows the size.

## exercise
Work in a terminal. Nothing here needs `sudo`.

1. Run `free -m` and check two sums with your own numbers: used plus available, and used plus free plus buff/cache. Predict first which one equals the total.
2. Predict what each of the six numbers on the Mem line does when you write a file of 1 GiB into `/tmp`. Then do it: `head -c 1G /dev/zero > /tmp/one.bin`, and `free -m`.
3. Remove the file and check that everything came back.
4. Change one thing: write the same file into `~/try` on the disk. Predict which numbers behave differently from step 2, and why. Remove it afterwards.
5. List the three processes that hold most memory. Add their sizes in MiB. Is that more or less than `used`?

```hint
Ask of each file: does a copy of it exist on a disk? If so, the kernel may drop its pages from memory whenever it likes. 1 GiB is 1024 MiB, and 1 MiB is 1024 kB.
```

```answer
1. used + available = total, to within one MiB of rounding.
   used + free + buff/cache is larger than the total, by about the
   shared column: memory-only files are counted in both used and
   buff/cache.

2. total stays. shared and buff/cache rise by 1024, free and
   available fall by about 1024, used rises by about 1024. The file
   exists only in memory, so it is cache that cannot be dropped.

3. rm /tmp/one.bin
   free -m
   shared, buff/cache, free and available are back, give or take a
   few MiB from other programs.

4. mkdir -p ~/try
   head -c 1G /dev/zero > ~/try/one.bin
   free -m
   buff/cache rises by about 1024 and free falls, as before, because
   written bytes pass through the page cache. But shared does not
   move, and available and used stay about where they were: the
   file is on the disk, so its pages can be dropped at any time.
   rm ~/try/one.bin

5. ps -eo rss,comm --sort=-rss | head -4
   Divide each rss by 1024 for MiB. The three together are usually
   well under used: hundreds of small processes, the kernel itself
   and the files in /tmp make up the rest.
```

## quiz
```quiz
q: A Linux PC with 32 GB of memory shows 1 GB free and 20 GB available. Is it about to run out of memory? Explain the two numbers.
a: No. Free is memory that holds nothing. Available adds the page cache that the kernel can drop the moment a program asks. Programs can still get about 20 GB; the small free number only shows that spare memory is being used as cache.
```

```quiz
q: Why does the Linux kernel fill unused memory with copies of files it has read, and why does that cost programs nothing?
a: Reading from memory is far faster than reading from the disk, so a second read of a cached file is served at once. The copies cost nothing because the originals are safe on the disk: when a program needs memory, the kernel drops cache pages immediately and hands them over.
```

```quiz
q: On this PC you write a 2 GiB file into /tmp and then read a 2 GiB file from your home folder. Both show up under buff/cache in free. After which of the two has "available" fallen by 2 GiB, and why?
a: After the file in /tmp. /tmp lives in memory only, so its pages have no copy on a disk and cannot be dropped: that memory is truly taken until the file is removed. The pages of the file from the home folder are copies of the disk and can be dropped at any time, so available stays.
```

```quiz
q: A PC has no swap and a program keeps asking for memory until none can be freed. What does the kernel do, and how does it choose?
a: The OOM killer ends one process with the KILL signal to free its memory. It chooses by a score kept for every process, which mostly reflects how much memory the process holds, so the largest is usually the one removed.
```

```quiz
q: What does swap change when memory fills up, and what is the price?
a: With swap the kernel can move memory pages that have not been used for a while to the disk, so no process has to die at first. The price is speed: each parked page must be read back from the disk when it is needed, and a PC that depends on swap becomes very slow.
```

```quiz
q: In the output of `free`, which two columns always add up to the total, and what does the column "shared" count?
a: used and available add up to the total. shared counts files that exist only in memory, such as those in /tmp.
```

## mistakes
- Reading a small `free` as a problem and closing programs. Look at `available`; the cache gives memory back by itself.
- Adding used, free and buff/cache and wondering why the sum is more than the total. Memory-only files are in two of the three. Use used plus available.
- Parking large downloads or film files in `/tmp` "because it is fast". Every byte there is memory that programs cannot have, until you delete the file or restart the PC.
- Looking for a way to "clean" the cache to speed the PC up. An empty cache makes the next read of every file slow again. There is nothing to clean.
- A program vanishes and you blame the program. If it was the largest one and memory was full, the kernel removed it. Find what grew, with `ps` sorted by `rss` or in btop sorted by memory.

## recap
- The kernel keeps copies of files it has read in unused memory, the page cache, and drops them the moment a program needs room.
- `available`, not `free`, says how much memory programs can still get; used plus available is the total.
- Files in `/tmp` live in memory with no copy on a disk: they show as shared, and take available memory until removed.
- This PC has no swap. If memory runs out, the OOM killer ends the process with the highest score, usually the largest.

## next
Next: why a PC feels slow. Memory is one of four limits; you learn to tell which of the four is the one that is full.
