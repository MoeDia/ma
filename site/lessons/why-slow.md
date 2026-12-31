---
id: why-slow
title: Why a PC feels slow: four things to look at
part: system
order: 424
minutes: 26
needs: [memory-and-swap]
---
## idea
A PC feels slow when the program you are looking at is waiting. It can wait for only four things: a CPU to run on, memory to hold its data, the disk to deliver or accept bytes, or the network to bring something from another computer. One of the four is the limit at any moment, and the other three have room.

```term bottleneck
the one limit that is full while the others have room. Relieving it makes things faster; adding to any other changes nothing.
```

So the first question about a slow PC is never "how do I speed it up" but "which of the four is full". Each has a sign.

The CPU's sign is a count of how many processes want one.

```term load average
the average number of processes that are running or waiting to run, taken over the last 1, 5 and 15 minutes. On Linux, processes waiting for the disk are counted too.
```

A load of 1 means one process busy all the time. What that means depends on the number of CPUs: on this PC with twelve, a load of 1 leaves eleven idle, a load of 12 fills them all, and above 12 processes queue. `uptime` prints the three averages, and `nproc` the number to compare them with.

Memory's sign you know: `available` in `free -m` close to zero. The disk's sign is processes in state D, waiting for bytes, while the CPUs are idle. The network's sign is that nothing on the PC is busy at all, and the page still takes its time: the wait is somewhere else.

btop shows all four on one screen: the meters and the load in the cpu box, available memory and disk activity in the mem box, bytes per second in the net box, and in the proc box who is doing it.

When the CPU is the limit, you can say which process should give way.

```term nice value
a number from -20 to 19 attached to every process, 0 unless set. The higher it is, the more readily the process gives up a CPU that another process wants.
```

`nice -n 19 COMMAND` starts a command at the most yielding value, and `renice -n 19 -p PID` changes a process that already runs.

## example
First the calm state.

```bash
nproc
uptime
```

```output
12
 11:25:14 up 8 days, 23:29,  2 users,  load average: 0.27, 0.40, 0.68
```

Your numbers differ. Twelve CPUs, and on average about a quarter of one process wanted a CPU in the last minute. Now make work on purpose, wait half a minute, and look again.

```bash
yes > /dev/null &
sleep 30; uptime
```

```output
[1] 4258
 11:25:44 up 8 days, 23:30,  2 users,  load average: 0.56, 0.46, 0.70
```

The loop has run flat out for thirty seconds, and the first number is not 1 yet. It is an average over about a minute, so it climbs slowly, and it will stay raised for a while after the loop is gone. The 15-minute number has hardly noticed. Now find the culprit, as you would if you had not started it:

```bash
ps -eo pcpu,pid,ni,stat,comm --sort=-pcpu | head -4
```

```output
%CPU   PID  NI STAT COMMAND
99.8  4258   0 R    yes
 0.4  8008   0 Sl   Isolated Web Co
 0.1 19602   0 I    kworker/u48:1-kvfree_rcu_reclaim
```

`--sort=-pcpu` puts the largest CPU share first. State R, a share near 100, nice value 0. Does the PC feel slow? No: one CPU of twelve is busy.

Now the case that surprises. Start a second loop, as nice as a process can be, and compare the two after a few seconds.

```bash
nice -n 19 yes > /dev/null &
sleep 5; ps -C yes -o pid,ni,pcpu,comm
```

```output
[2] 4926
  PID  NI %CPU COMMAND
 4258   0 99.8 yes
 4926  19 99.8 yes
```

The nice one gets exactly as much. Being nice means giving way when someone else wants your CPU, and here nobody does: each loop has a CPU of its own. End both, and press `Enter` once more so that the shell reports them as ended and forgets their job numbers.

```bash
kill %1 %2
```

```output
[1]-  Terminated                 yes > /dev/null
[2]+  Terminated                 nice -n 19 yes > /dev/null
```

Now make two loops share. `taskset -c 5` ties a command to CPU number 5.

```bash
taskset -c 5 yes > /dev/null &
taskset -c 5 nice -n 19 yes > /dev/null &
sleep 8; ps -C yes -o pid,ni,pcpu,comm
```

```output
[1] 4960
[2] 4961
  PID  NI %CPU COMMAND
 4960   0 98.3 yes
 4961  19  1.3 yes
```

On one shared CPU, nice decides: 98 to 1. End these two as well, with `kill %1 %2`. If the shell says there is no such job, `jobs` shows the right numbers.

## deeper
Four things to wait for, and the sign of each:

```picture
 a process waits for   the sign                    where to look

 a CPU                 load above the number of    uptime and nproc;
                       CPUs; all meters full       cpu box in btop

 memory                available near zero; a      free -m;
                       program vanishes            mem box in btop

 the disk              processes in state D;       ps, column STAT;
                       load up, CPUs idle          disk lines in btop

 the network           all of the above calm,      net box in btop
                       and it is still slow
```

The kernel also answers the question "is anything waiting" directly. While the two loops shared a CPU, this was the first line of `/proc/pressure/cpu`:

```bash
rg some /proc/pressure/cpu
```

```output
some avg10=49.95 avg60=12.27 avg300=3.82 total=39488340
```

In the last ten seconds there was, for half of the time, a process that was ready to run and had no CPU. With the two loops on CPUs of their own the number stayed at 0.00, although both CPUs were full: busy is not the same as waiting. The files `io` and `memory` beside it have the same shape and tell the same thing about the disk and about memory. A number that stays near zero rules that limit out.

Three traps in the numbers. First, the `%CPU` of `ps` is an average over the whole life of the process, not over the last second. A program that slept for a week and went wild a minute ago still shows almost nothing there. btop measures the last second; use it for "who is busy now".

Second, the limits disguise each other. When memory runs short, the kernel drops its cache, so every file must be read from the disk again: a memory problem that looks like a slow disk. And a full `/tmp` is a memory problem that looks like a disk problem by name only.

Third, load counts processes, not work. One program split into twelve busy threads fills twelve CPUs and gives a load near 12 with nothing queueing. Above the number of CPUs, waiting begins.

Nice has a fixed arithmetic behind it. Each step changes a process's weight by about a quarter. At 19 against 0 the weights are 15 against 1024, which is the 1.3 and 98 of the example. Nice values share out only CPU time: a nice process still takes the memory it asks for.

When a job of yours will take an hour of every CPU, such as packing a large archive, start it with `nice -n 19`. It runs at full speed while you are away and steps aside the moment you type.

## exercise
1. Predict first: you start three `yes > /dev/null &` loops and leave them for five minutes. What is the 1-minute load average, roughly? Does the PC feel slow? What does `rg some /proc/pressure/cpu` show for avg10?
2. Start the three loops and check after one minute, without waiting five: which way are the three numbers of `uptime` moving?
3. Without ending them, make all three as nice as possible. Check with `ps`.
4. Change one thing: you end the three loops. Predict what `uptime` shows ten seconds later, and what `ps -C yes` shows.
5. Four reports, one limit each. Name it. (a) Load 14 on this PC, all meters full. (b) All meters idle, memory available, a page loads for half a minute. (c) Load 3, the CPUs almost idle, several processes in state D. (d) `available` at 200 MiB, and a moment later the largest program is gone.

```hint
Load counts processes that want a CPU; pressure counts time in which one had to wait. Twelve CPUs, three loops. For step 3, renice takes several PIDs after -p, and ps -C yes -o pid lists them.
```

```answer
1. About 3: three processes always want a CPU. The PC does not feel
   slow, because nine CPUs are idle. avg10 stays at or near 0.00:
   nobody waits.

2. yes > /dev/null &      three times
   sleep 60; uptime
   The 1-minute number is on its way to 3, at about 2. The 5-minute
   number has risen less and the 15-minute number least.

3. ps -C yes -o pid,ni,pcpu,comm
   renice -n 19 -p PID PID PID      with the three PIDs
   ps -C yes -o pid,ni,pcpu,comm
   NI reads 19 for each, and each still has close to 100 %: there
   is nobody to give way to.

4. kill %1 %2 %3           or the numbers that jobs shows
   ps -C yes shows only its heading: the processes are gone at once.
   uptime still shows a raised load, a little lower than before. The
   average forgets slowly; after a few minutes it is back near zero.

5. (a) The CPU: more processes want one than there are CPUs.
   (b) The network: nothing on the PC is waiting for the PC.
   (c) The disk: processes in D wait for bytes, and they count in
       the load although no CPU is busy.
   (d) Memory: it ran out, and the kernel removed the largest
       process.
```

## quiz
```quiz
q: A Linux PC with 12 CPUs shows a load average of 6. A PC with 2 CPUs shows the same. Which one has processes waiting, and why does the same number mean different things?
a: The one with 2 CPUs. Load average counts processes that are running or want to run. Six of them fit on twelve CPUs with room to spare, but on two CPUs four are always waiting. The number only has meaning next to the number of CPUs.
```

```quiz
q: You start a heavy job with `nice -n 19` on a PC whose other CPUs are idle. It runs exactly as fast as without nice. Did nice fail? Explain what a nice value does.
a: It did not fail. A nice value does not slow a process down. It says how readily the process gives up a CPU when another process wants that CPU. If idle CPUs are there, nobody competes, so the nice process runs at full speed.
```

```quiz
q: A web page takes thirty seconds to load. On the PC, every CPU meter is idle, memory is available and no process waits for the disk. Where is the bottleneck, and would a faster processor help?
a: In the network, or at the computer that serves the page. Nothing on the PC is waiting for the PC. A faster processor, or more memory, changes nothing, because only relieving the limit that is full makes anything faster.
```

```quiz
q: A busy loop is started on an idle Linux PC, and thirty seconds later the 1-minute load average reads 0.56, not 1. Ten seconds after the loop is ended, the load is still raised. Why?
a: The load average is a running average over roughly the last minute, not the count at this instant. It moves toward the true value gradually, so it lags on the way up and on the way down.
```

```quiz
q: `ps` shows 0.3 in the %CPU column for a process that btop shows at 100 %. Both are right. How?
a: ps divides all the CPU time the process has ever used by the time since it started: an average over its whole life. btop measures the last second. A process that was idle for days and is busy now has a tiny lifetime average.
```

```quiz
q: On Linux, the load average is 4 while every CPU is nearly idle. What kind of waiting does that point to?
a: Waiting for the disk. Linux counts processes in state D, which wait for bytes from or to a disk, in the load average. They need no CPU while they wait, so the load is up and the CPUs are idle.
```

## mistakes
- Reading a load of 2 as trouble. On twelve CPUs it means ten are idle. Compare the load with `nproc` first.
- Looking at one moment of `uptime` right after starting or stopping something. The averages lag by minutes. For "now", use btop or the pressure files.
- Trusting `%CPU` in `ps` for a process that has run for days. It is a lifetime average. Sort btop by CPU to see the last second.
- Expecting `nice` to make a job gentle on memory or the disk. It shares out CPU time only.
- Forgetting loops you started as a test. They run until ended, and the fan tells you later. `jobs` lists them in the shell that started them; `ps -C yes` finds them from anywhere.

## recap
- A slow PC is a process waiting for one of four things: a CPU, memory, the disk or the network. Find which is full before changing anything.
- Load average counts processes that want a CPU, averaged over 1, 5 and 15 minutes; it means something only next to the number of CPUs.
- `/proc/pressure/cpu`, `io` and `memory` say how much of the time something had to wait; near zero rules that limit out.
- A nice value matters only when processes share a CPU; then a process at 19 gets about one part in seventy against one at 0.
- `ps` sorted by `pcpu` or btop names the busy process; `kill` by PID or job number ends your own.

## next
Next: pfetch, one command that prints the main facts about this system beside Void's logo, and where it finds each of them.
