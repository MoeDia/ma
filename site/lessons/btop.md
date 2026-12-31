---
id: btop
title: btop, what the PC is doing
part: system
order: 420
minutes: 20
needs: [terminal-first-steps]
---
## idea
A fan gets loud, or the PC feels slow, and you want to know who is busy. The kernel knows: it counts every hundredth of a second each core works, every byte of memory each process holds, every byte that crosses the network. It offers those counts as numbers under `/proc`. But they are thousands of numbers that change all the time, and a person needs a picture.

btop is that picture. Once a second it reads the kernel's counts, subtracts the last reading from the new one, and draws the difference. On this PC `top` is a short name for `btop`, so either word starts it. It fills the terminal with four boxes:

- cpu, across the top: one meter for each of the twelve CPUs, a graph of all of them together, and the time since the PC started.
- mem, on the left: memory in use and available, and under it how full the disk is.
- net, below mem: bytes coming in and going out each second.
- proc, on the right: the processes, the one using most processor time first.

```term CPU share
the part of a stretch of time in which a process was running on a core. A process that waits for a key has a share of nearly zero, however large the program is.
```

The keys act on the process list. This PC turns on btop's vim keys, so `j` and `k` move.

```keys
j, k          down and up the list (the arrow keys work too)
Enter         a box of details on the chosen process; Enter again closes it
f             filter: type part of a name, Enter keeps it, Delete clears it
Left, Right   sort by the column before or after: memory, CPU, PID
e             tree: each process under its parent
c             count a process's share against one CPU, or against all
t             send TERM to the chosen process: "please end"
K             send KILL; a capital, because k moves up
1 2 3 4       hide or show the cpu, mem, net and proc box
?             help, with every key
Esc           the menu, with the options
q             quit
```

`t` and `K` ask before they send. They are the signals you know from `kill`, sent by key in place of a typed PID. Stopping your own program this way is like closing its window. Leave alone what you do not recognise: some of those processes are the desktop.

## example
Give btop something to find. In a terminal, start a process that does pointless work at full speed: `yes` writes the letter y for ever, and `/dev/null` swallows it.

```bash
yes > /dev/null &
```

```output
[1] 20138
```

Your PID differs. Open a second terminal with `Super+Enter` and look:

```keys
top           btop fills the terminal
              in the cpu box, one meter is full; the others barely move
f             a filter field opens in the proc box
yes Enter     the list shrinks to your loop: the PID above, and its Cpu%
Delete        the filter is cleared
```

Before you read the number, guess it. The loop never rests, and one meter in the cpu box is at 100 %.

The proc box says about 8.3. Both numbers are right. The meter belongs to one CPU, and that CPU is fully busy. The list counts a process against all the processor time the PC has, and this PC has twelve CPUs: one of twelve is 8.3 %. Press `c` and the list counts against one CPU: the same loop now reads close to 100. Press `c` again to go back.

Watch the cpu box for a few seconds. The full meter may jump from one CPU to another: the scheduler moves the loop, and the work stays the same.

End the loop from btop: filter for it again if you cleared the filter, then

```keys
t             btop asks: send signal 15 to this PID?
Enter         yes. The line vanishes and the full meter drops
q             btop closes
```

Back in the first terminal, press `Enter` once. The shell reports what happened to its job:

```output
[1]+  Terminated                 yes > /dev/null
```

## deeper
btop's screen, and what each box reads:

```picture
 +--------------------------------------------------------------+
 | cpu    one meter for each CPU, a graph, uptime, load         |
 |        from /proc/stat                                       |
 +---------------------------+----------------------------------+
 | mem    used, available,   | proc   Pid  Program  User        |
 |        cached, free       |        MemB  Cpu%                |
 |        from /proc/meminfo |                                  |
 |        and the disk       |        one line for each process |
 +---------------------------+        from /proc/PID/stat       |
 | net    download, upload   |        busiest first             |
 +---------------------------+----------------------------------+
```

You can read one of its sources yourself. The first line of `/proc/stat` holds counters for all CPUs together, in hundredths of a second since the PC started. Read it twice, a second apart:

```bash
rg '^cpu ' /proc/stat; sleep 1; rg '^cpu ' /proc/stat
```

```output
cpu  988848 266 275831 322343409 37518 15020 10123 0 0 0
cpu  988850 266 275831 322344608 37518 15020 10123 0 0 0
```

The first number is time spent running programs; the fourth is time spent idle. In one second the first grew by 2 and the fourth by 1199. Twelve CPUs have 1200 hundredths to spend in a second, and 1199 of them went on doing nothing. A percentage in btop is this subtraction, done for every CPU and every process, every second. In the example, `yes` gained about 100 hundredths a second out of 1200, and 100 divided by 1200 is the 8.3 %.

Because each number is a difference over one second, it is an average over that second. A process that works flat out for a tenth of a second and then sleeps shows as 10 %, and a short burst between two readings is smoothed away. The order of the list also lags on purpose: it follows the busy process over a few seconds, so that lines do not jump about while you read them.

The view has limits. btop is a process too, in its own list, with a small share of its own: looking costs something. Memory is harder to read than processor time, because the kernel lends unused memory out as a cache; the next lesson is about that. And the signals keep their rules: you may signal your own processes only. Try `t` on a process that belongs to root and btop answers that you lack the permission.

One more view is worth a key: `e` draws the tree you know from parents and children. Your `yes` sits under the `bash` that started it, which sits under its terminal, `foot`.

## exercise
Use two terminals: one for commands, one for btop.

1. Predict first: you start the `yes > /dev/null &` line twice. What does the cpu box show, what Cpu% does each line in the proc box show, and what do they show after `c`?
2. Do it, and check with the filter `yes`.
3. End one loop from btop with `t`, and the other from the first terminal without looking up its PID.
4. Change one thing: start `sleep 600 &`. Predict its Cpu% and where it stands in the list. Find it.
5. With the filter still on `sleep`, press `e`. What stands above your process? Then end it.

```hint
Each loop is one process that can fill one CPU. A sleeping process waits for a clock and does no work. For the second loop in step 3, the shell numbers its jobs: jobs lists them, and kill takes %1 or %2.
```

```answer
1. Two meters in the cpu box are full, since each loop takes a CPU
   of its own. Each line shows about 8.3 in Cpu%, one twelfth each.
   After c each shows close to 100.

2. yes > /dev/null &
   yes > /dev/null &
   In the other terminal: top, then f, yes, Enter. Two lines.

3. In btop: j or k to one line, t, Enter. One full meter drops.
   In the first terminal:
   jobs              the remaining loop is job 1 or 2, "Running"
   kill %2           with the number that jobs shows
   The second meter drops and the list under the filter is empty.

4. sleep 600 &
   Cpu% is 0.0: the process waits for a clock and never runs. It is
   far down the list, among hundreds of others at zero, so use
   f, sleep, Enter to find it.

5. With e the list is a tree. sleep stands under bash, your shell,
   and bash stands under foot, the terminal. Each process is drawn
   under its parent. End it with t and Enter, or kill %1 in the
   first terminal. e again goes back to the plain list, and Delete
   clears the filter.
```

## quiz
```quiz
q: On a PC with twelve CPUs, btop's process list shows a program at 8.3 % while one CPU's meter stands at 100 %. How can both be true?
a: The meter shows how busy one CPU is. The list, by default, counts a process against the time of all CPUs together. One CPU fully used is one twelfth of twelve, which is 8.3 %. The key c switches the list to count against a single CPU.
```

```quiz
q: Where do the numbers in a monitor such as btop come from, and how does it turn them into a percentage?
a: From counters the kernel keeps and shows under /proc, such as hundredths of a second each CPU and each process has worked. The monitor reads them once a second and subtracts the previous reading: the growth in that second, set against the time available, is the percentage.
```

```quiz
q: A process is in btop's list with 0.0 % in the CPU column for minutes. Is something wrong with it? Explain what the number measures.
a: Nothing is wrong. The column is the share of time the process spent running. A process that waits, for a key, a clock or the network, is asleep and uses no processor time. Most processes on a PC are in that state most of the time.
```

```quiz
q: In btop on this PC you want to end a process and press k. Nothing is ended. Why, and which keys do end a process?
a: This PC turns on btop's vim keys, so k moves up the list. t sends TERM, the polite request to end. Shift+K sends KILL, which removes the process at once. Both ask before they send.
```

```quiz
q: A program does heavy work for one tenth of every second and sleeps for the rest. What does a monitor that reads once a second show for it, and what does that tell you about such numbers?
a: About 10 %. Each reading is an average over the whole second, so short bursts are smoothed out. A low percentage does not mean the work was gentle while it lasted, only that it was short.
```

```quiz
q: In btop, which key filters the process list by a name, and which key clears the filter?
a: f opens the filter; type part of the name and press Enter to keep it. Delete clears it.
```

## mistakes
- Pressing `k` to kill. With vim keys, `k` moves up. Use `t`, or `K` with Shift.
- Ending a process you do not recognise because it looks busy. It may be the desktop, the sound or the music server. End only what you started.
- Reading 8 % as "almost idle". On twelve CPUs that is one CPU working without rest. Look at the meters, or press `c`.
- Taking one full CPU for a fault. A film being converted or a game uses CPUs fully on purpose. Ask first whether you started something.
- Leaving a filter on and thinking the PC runs one process. The word stays in the proc box's title until `Delete` clears it.

## recap
- btop reads the kernel's counters once a second and draws the differences: cpu, mem, net and the process list.
- A CPU meter shows one CPU; the list's Cpu% counts against all twelve unless you press `c`.
- 0 % means asleep, not broken: most processes wait most of the time.
- `f` filters, `Enter` shows details, `e` draws the tree, `t` sends TERM and `K` sends KILL, to your own processes only.

## next
Next: memory. btop's mem box shows used, cached, available and free, and you learn why a healthy PC has little memory that is free.
