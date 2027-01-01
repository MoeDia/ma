---
id: processes
title: Programs while they run: processes
part: system
order: 242
minutes: 25
needs: [how-a-command-runs]
---
## idea
When bash runs a program file, the kernel makes a process: a copy of the program in memory, at work. Right now this PC holds some three hundred of them, on twelve CPUs, and they must not disturb each other. The problem is bookkeeping. The kernel has to tell the processes apart, know which one to hand the next key press or the next piece of a file, share the cores among them, and clean up when one ends.

So the kernel keeps a small record for every process. Four entries of that record explain most of what you will see.

```term PID
the process number. The kernel gives each new process the next free number, and no two living processes share one. A PID is how you point at a process.
```

```term parent
the process that started another one. The one it started is its child. The parent's number is kept in the child's record as the PPID.
```

Every process has a parent, so all of them form one tree. At its root is PID 1, which the kernel starts itself at boot. On Void, PID 1 is the program runit.

```term state
what a process is doing now. R, running: it is using a core, or is ready to. S, sleeping: it waits for something, such as a key, the clock, or data from the disk or the network.
```

A sleeping process uses no processor time at all. It costs only the memory it holds.

```term scheduler
the part of the kernel that decides which ready process gets which core, and for how long. After a few thousandths of a second it can take the core back and give it to another.
```

That is how three hundred processes live on twelve CPUs: nearly all of them sleep, and the few that are ready take turns so quickly that everything seems to run at once.

`ps` lists processes. Alone, it shows only those of the terminal you are in. `ps -e` shows every process, and `-o` chooses the columns: `pid`, `ppid`, `stat` for the state, `comm` for the name, `args` for the whole command. bash keeps its own PID in `$$`.

## example
Look at the processes of your terminal.

```bash
ps
echo $$
ps -o pid,ppid,stat,args
```

```output
  PID TTY          TIME CMD
23885 pts/1    00:00:00 bash
23896 pts/1    00:00:00 ps
23885
  PID  PPID STAT COMMAND
23885 23883 Ss   /bin/bash
23924 23885 R+   ps -o pid,ppid,stat,args
```

Your numbers differ. There are two processes: bash, and `ps` itself, which had to run to make the list. `$$` is the PID of bash. In the second list the PPID of `ps` is that same number: bash is its parent. The first letter under STAT is the state. `ps` is running. bash sleeps, because it waits for its child to end. Run `ps` again and it has a new PID: each run is a new process.

Now the whole tree. `--forest` draws children under their parents. The list is long, so `|` hands it to the pager `less`. In `less`, type `/foot` and `Enter` to jump to your terminal.

```bash
ps -e --forest -o pid,ppid,stat,comm | less
```

```output
  PID  PPID STAT COMMAND
    1     0 Ss   runit
  717     1 Ss    \_ runsvdir
  734   717 Ss    |   \_ runsv
  737   734 Ss    |       \_ login
  854   737 Ssl+  |           \_ sway
 1479   854 Ss    |               \_ sh
 1480  1479 Sl    |                   \_ foot
 1482  1480 Ss    |                       \_ bash
```

These are the lines that lead to a terminal, taken out of the full list. Read them from the bottom. bash was started by foot, the terminal. foot was started by a small shell that Sway uses to run what a key asks for. Sway was started when you were logged in at start-up. `runsv` and `runsvdir` are the parts of runit that keep services going. At the top is runit, PID 1. Its parent is shown as 0, which means the kernel.

Last, the case that surprises. Of all these processes, how many are running at this instant? `r` keeps only those in state R.

```bash
ps -e r
```

```output
  PID TTY      STAT   TIME COMMAND
23930 pts/1    R+     0:00 ps -e r
```

One: the `ps` that asked. Everything else, the desktop included, is asleep until something happens. Now and then one more line shows.

## deeper
The record the kernel keeps for a process, in a picture:

```picture
 process 1482 (bash)
 +-----------------------------------------------------+
 | PID 1482      PPID 1480 (foot)      state S         |
 | user          you                                   |
 | memory        its own; no other process can see it  |
 | working folder  /home/you                           |
 | open files    the terminal it reads and writes to   |
 +-----------------------------------------------------+
```

You can read these records. The kernel shows every process as a folder named after its PID under `/proc`. The folder is not on the disk: the kernel makes up its contents when you look. `head -n 7` prints the first seven lines of a file, and `head -n 7 /proc/$$/status` shows the name, state, PID and PPID of your shell. `ps` gets all it prints from these folders.

The record explains two things from the last lesson. A new process begins as a copy of its parent, so it starts with the parent's working folder and open files. And the working folder is one entry in one record, which is why only bash can change the folder of bash.

When a process ends, it leaves its exit code in the record. The kernel keeps that last piece until the parent has read it. bash reads it at once, which is where `$?` comes from. If a parent ends before its child, the child is not left without one: the kernel makes PID 1 its parent.

Three limits of the simple picture. Names in square brackets in `ps -e`, such as `[kthreadd]`, are parts of the kernel shown as processes; they have no program file. A process can hold several rows of instructions at once, called threads, and the scheduler really shares the cores among threads. And PIDs are not for ever: on this PC they count up to 32768 and then start again from the low numbers that are free, so a number seen yesterday may mean another process today.

## exercise
You need two terminals in view at once: press `Super+Enter` twice. Call them A and B.

1. Predict: does `echo $$` print the same number in A and in B? Try it.
2. In A, run `sleep 300`. Predict the state of `sleep` and its PPID. In B, run `ps -C sleep -o pid,ppid,stat,args`; `-C` keeps the processes with that name.
3. In B, climb from `sleep` to the root: run `ps -o pid,ppid,comm -p` with the PPID you just saw, then with the PPID of that, until you reach PID 1. Predict the names on the way.
4. Change one thing: press `Ctrl+C` in A, and run the command of step 2 again in B. What is left, and what changed about it?

```hint
The list in step 2 has a second sleep you did not start. Its args and its PPID tell you who did: use the command of step 3 on that PPID. The clock on the rail shows seconds.
```

```answer
1. No. Each terminal runs its own bash, a separate process with its
   own PID and its own working folder.

2. ps -C sleep -o pid,ppid,stat,args
     PID  PPID STAT COMMAND
   27416 27371 S+   sleep 300
   27433 24647 S    sleep 0.999120
   sleep 300 sleeps (S): it waits for the clock. Its PPID is the $$ of
   terminal A. The other sleep belongs to the script that feeds the
   clock on the rail: it sleeps until the next second begins.

3. ps -o pid,ppid,comm -p 27371     bash, the shell of A
   then its PPID: foot, then sh, sway, login, runsv, runsvdir, and
   at last   1     0 runit
   Eight steps. Every process on the PC leads to PID 1 this way.

4. Only the clock's sleep is left, and its PID is a new one on every
   look: the script starts a fresh sleep each second. Starting a
   process is cheap, which is why PIDs climb so fast.
```

## quiz
```quiz
q: On Linux, the command `ps` with no options shows two lines, yet hundreds of programs are running. What does plain `ps` list, and how do you see all of them?
a: Only the processes that belong to the terminal it is run in: usually the shell and `ps` itself. `ps -e` lists every process.
```

```quiz
q: A PC has 12 CPUs and 300 processes. How can all 300 seem to run at once?
a: Nearly all of them are sleeping: they wait for a key, the clock or data, and use no processor time. The scheduler in the kernel shares the cores among the few that are ready, switching every few thousandths of a second.
```

```quiz
q: In a process list, a shell has the state S while a command you started from it is running. Why is the shell asleep?
a: The shell started the command as its child and now waits for it to end. Waiting is the sleeping state; the kernel wakes the shell when the child has ended and left its exit code.
```

```quiz
q: Which process is the root of the process tree on Void Linux, and who starts it?
a: PID 1, the program runit. The kernel starts it at boot, and every other process descends from it.
```

```quiz
q: A script holds the PID 4120 of a program it saw running yesterday and sends a stop request to that PID today. Why is that unsafe?
a: PIDs are reused. The program from yesterday may have ended, and the kernel may have given 4120 to a different process since. Look the process up again before acting on a number.
```

```quiz
q: You run the same command twice in a row, and a process list taken during each run shows a different PID for it. Why?
a: Each run is a new process: the kernel makes a fresh copy of the program in memory and gives it the next free number. The program file is the same; the processes are two.
```

## mistakes
- Reading the plain `ps` list as "everything that runs". It is only your terminal. Use `ps -e`, or `ps -C name` for one program.
- Thinking a process in state S is stuck. Sleeping is the normal state: it means waiting for something, and nearly every process is doing so at any moment.
- Taking the program and the process for the same thing. One program file can run as many processes at once, each with its own PID, memory and working folder: two terminals are two bash processes.
- Keeping a PID for later. When the process ends, the number goes back to the kernel and will be given out again.

## recap
- A process is a running copy of a program, and the kernel keeps a record for it: PID, parent, state, memory, working folder, open files.
- Every process has a parent, and the tree ends at PID 1, runit, which the kernel starts.
- Most processes sleep; the scheduler shares the cores among the few that are ready.
- `ps` shows your terminal's processes, `ps -e` all of them, and `/proc` holds one folder for each.

## next
Next: signals, the messages that stop, pause and end a process, and the keys that send them.
