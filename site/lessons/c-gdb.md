---
id: c-gdb
title: gdb: stop a program and look inside
part: programming
order: 1280
minutes: 28
needs: [c-make]
---
## idea
When a program gives a wrong answer, the first tool is a `printf` in the middle of it. That shows the one value you thought to print, and each new question costs an edit and a build. The real wish is different: stop the program at a chosen line, with everything still in place, and look at whatever turns out to matter.

```term debugger
a program that runs another program under its control: it stops it where you say, shows its variables and its stack, and lets it run on.
```

`gdb` is the debugger on this PC. It can do this because of two things you already have. The flag `-g` in your gcc line stores a map inside the program: which machine address belongs to which line of which file, and where in a frame each variable lives. And the kernel lets one of your processes stop another of yours and read its memory. gdb reads the memory, the map turns addresses back into your names, and you see `best = 2` where the processor sees four bytes on the stack.

```term breakpoint
a place where the debugger stops the program, just before that line runs.
```

```term backtrace
the list of calls waiting on the stack, newest first: the function you are in, then the one that called it, down to `main`.
```

The commands you need fit in one table:

```keys
break longest    stop when the function longest starts
break 17         stop before line 17 runs
run              start the program; typed again, it starts over
next             run one line; a call in it runs whole
step             run one line; a call in it is entered
continue         run on to the next stop or to the end
print now        show a variable, or any C expression
info locals      show all variables of this function
bt               the backtrace
up               look at the caller's frame; down goes back
finish           run until this function returns, show its result
watch best       stop whenever the variable best changes
quit             leave gdb
```

One rule saves much confusion: the line gdb shows is the line that has not run yet.

For the debugger, build without the checkers. AddressSanitizer keeps arrays in a place of its own, and gdb can then show wrong values for them.

## example
In `~/code/c`, make `streak.c`. It finds the longest run of days played in a week: 1 is a day you played, 0 a day you did not.

```c
#include <stdio.h>

int longest(const int *played, int days)
{
    int best = 0;
    int now = 0;
    for (int d = 0; d < days; d++) {
        if (played[d]) {
            now++;
            if (now > best) {
                best = now;
            }
        } else {
            now = 0;
        }
    }
    return best;
}

int main(void)
{
    int week[] = {1, 1, 0, 1, 1, 1, 0};
    printf("longest streak %d\n", longest(week, 7));
    return 0;
}
```

Build it with the plain flags and open it in gdb. `-q` leaves out gdb's opening text:

```bash
gcc -std=c23 -Wall -Wextra -Werror -g -o streak streak.c
gdb -q ./streak
```

Type each command after the `(gdb)` prompt. Predict before `info locals`: three lines will have run. Which values exist yet?

```output
(gdb) break longest
Breakpoint 1 at 0x1154: file streak.c, line 5.
(gdb) run
Starting program: /home/you/code/c/streak
[Thread debugging using libthread_db enabled]
Using host libthread_db library "/usr/lib64/libthread_db.so.1".

Breakpoint 1, longest (played=0x7fffffffdda0, days=7) at streak.c:5
5           int best = 0;
(gdb) next
6           int now = 0;
(gdb) next
7           for (int d = 0; d < days; d++) {
(gdb) next
8               if (played[d]) {
(gdb) info locals
d = 0
best = 0
now = 0
(gdb) bt
#0  longest (played=0x7fffffffdda0, days=7) at streak.c:8
#1  0x000055555555520a in main () at streak.c:23
```

The program ran at full speed until `longest` began, then froze. Each `next` ran the line shown and showed the following one. The backtrace has two entries: `#0` is where you are, `#1` is the call in `main`, line 23, that is waiting for `longest` to return. The long numbers are addresses, and they and the process number may differ on your PC.

`longest` cannot see `week`: it only has the address in `played`. gdb can look into any frame on the stack:

```output
(gdb) up
#1  0x000055555555520a in main () at streak.c:23
23          printf("longest streak %d\n", longest(week, 7));
(gdb) print week
$1 = {1, 1, 0, 1, 1, 1, 0}
(gdb) down
#0  longest (played=0x7fffffffdda0, days=7) at streak.c:8
8               if (played[d]) {
(gdb) finish
Run till exit from #0  longest (played=0x7fffffffdda0, days=7) at streak.c:8
0x000055555555520a in main () at streak.c:23
23          printf("longest streak %d\n", longest(week, 7));
Value returned is $2 = 3
(gdb) continue
Continuing.
longest streak 3
[Inferior 1 (process 8127) exited normally]
(gdb) quit
```

`up` moved gdb's view to `main`'s frame, where `week` is a whole array of 7. Nothing ran: the program was still stopped at line 8. `finish` let `longest` run to its `return` and showed the value on its way back, before `printf` had it.

Now the stop you did not ask for. Open `null` from the assembly lesson with `gdb -q ./null` (build it again with `gcc -std=c23 -g -o null null.c` if it is gone), and type `run`:

```output
(gdb) run
Starting program: /home/you/code/c/null
[Thread debugging using libthread_db enabled]
Using host libthread_db library "/usr/lib64/libthread_db.so.1".

Program received signal SIGSEGV, Segmentation fault.
0x000055555555514d in main () at null.c:6
6           printf("%d\n", *p);
(gdb) print p
$1 = (int *) 0x0
(gdb) x/i $pc
=> 0x55555555514d <main+20>:    mov    (%rax),%eax
(gdb) print $rax
$2 = 0
```

At the prompt the same crash was one line, `Segmentation fault`, and the process was gone. Under gdb the kernel hands the dying process to the debugger first, so it is still there: the line, the variable, and the very instruction, the one you found by hand with objdump. `x/i $pc` prints the instruction the instruction pointer is at. Type `quit`, then `y`.

## deeper
gdb is an ordinary program, and your program runs as a separate process, at full speed, on the real processor. gdb does not act the code out line by line.

A breakpoint is a small trick with machine code. gdb looks up the line in the `-g` map, finds the address of its first instruction, and writes one byte over it: an instruction whose only job is to stop and call the kernel. When the instruction pointer reaches it, the kernel freezes the process and wakes gdb. gdb puts the original byte back before you go on. `watch` uses the processor itself: it can be told to raise the alarm when a given address is written, which is why gdb answers `Hardware watchpoint`.

The backtrace is the stack of the earlier lessons, read from the bottom of the picture upwards:

```picture
 the stack                              what bt prints
 +--------------------------------+
 | main's frame:  week            |     #1  main () at streak.c:23
 +--------------------------------+
 | return address into main       |  <- tells gdb who called
 +--------------------------------+
 | longest's frame: best, now, d  |     #0  longest (...) at streak.c:8
 +--------------------------------+
```

The address in line `#1`, `0x000055555555520a`, is that saved return address: the instruction in `main` just after the `call`. gdb follows the saved addresses from frame to frame, and the map names each one. `played=0x7fffffffdda0` is an address inside `main`'s frame: the pointer leads up the stack to `week`.

The simple story ends where the map does. A program built without `-g` has no map: gdb can still stop it and show instructions and registers, but no lines and no names. A program built with `-O2` has a map that often answers `<optimized out>`, because, as the assembly lesson showed, a variable may live only in a register for a moment, or nowhere. Debug the plain build.

Only your own processes can be stopped this way. The kernel refuses a debugger that reaches for a process of another user: the same wall that stops you reading their files.

## exercise
Type this copy into `week.c`. Its week ends on a streak, and it prints `longest streak 2`, which is wrong.

```c
#include <stdio.h>

int longest(const int *played, int days)
{
    int best = 0;
    int now = 0;
    for (int d = 0; d < days; d++) {
        if (played[d]) {
            now++;
        } else {
            if (now > best) {
                best = now;
            }
            now = 0;
        }
    }
    return best;
}

int main(void)
{
    int week[] = {1, 1, 0, 1, 1, 1, 1};
    printf("longest streak %d\n", longest(week, 7));
    return 0;
}
```

1. Predict first, by reading the code: when the loop is over and line 17 is about to run, what do `now` and `best` hold?
2. Build it with the plain flags of the example, ending in `-o week week.c`, and open it with `gdb -q ./week`. Set `break 17`, then `run`, `print now` and `print best`. Compare with your guess. When you quit a program that is still stopped, gdb asks `Quit anyway?`: type `y`.
3. Fix the function so the program prints `longest streak 4`, and build again.
4. Change the question and predict again: in the fixed program, how many times does `best` change during the run? Check it: `break longest`, `run`, `watch best`, then `continue` until the watch ends.

```hint
At line 17, now holds the streak the week ended on. Which branch compares now with best, and does that branch run after the last played day? For step 4, each continue stops at the next change and prints the old and the new value.
```

```answer
1 and 2. At line 17: now = 4, best = 2. The last four days were
   played, so now counted to 4, but best is only updated in the
   else branch, on a day that was not played. The week ends on a
   played day, so the last streak is never compared.

3. Compare in the played branch, right after now++, as streak.c
   does:

        if (played[d]) {
            now++;
            if (now > best) {
                best = now;
            }
        } else {
            now = 0;
        }

   Build and run: longest streak 4

4. Four times: 0 to 1, 1 to 2, then, in the second streak, 2 to 3
   and 3 to 4. The first two days of the second streak change
   nothing, because now is not yet above best. After the fourth
   stop, continue prints that the watchpoint was deleted: best
   lived in longest's frame, and the function has returned.
```

## quiz
```quiz
q: In gdb, a program is stopped and the screen shows line 8 of the source. Has line 8 been carried out?
a: No. gdb shows the line that will run next. Its effects appear only after the next `next`, `step` or `continue`.
```

```quiz
q: A C program was built without the `-g` flag. What can gdb still do with it, and what is lost?
a: It can still start it, stop it, and show machine instructions and registers. It cannot show source lines or variable names, because `-g` is what stores the map from addresses to lines and from frame positions to names.
```

```quiz
q: In gdb's backtrace, line #0 names one function and line #1 another. What is the relation between them, and where does gdb get line #1 from?
a: #0 is the function the program is stopped in, and #1 is the function that called it and is waiting for it to return. gdb finds #1 from the return address saved on the stack when the call was made.
```

```quiz
q: In gdb, what is the difference between `next` and `step` when the current line calls a function?
a: `next` runs the whole call and stops at the following line of the current function. `step` goes into the called function and stops at its first line.
```

```quiz
q: A variable ends a run with a wrong value, and you do not know which of many lines changes it. Which gdb command finds the line, and how?
a: `watch` with the variable's name. The program then stops each time that memory is written, showing the old value, the new value and the line that did it.
```

```quiz
q: Run from the shell, a crashing C program prints only `Segmentation fault`. Why can gdb show the line and the variables of the same crash?
a: When a process under a debugger is about to be ended for a bad memory access, the kernel stops it and tells the debugger first. The process still exists, frozen at the failing instruction, so its stack and variables can be read.
```

## mistakes
- Debugging a program built without `-g`. `info locals` answers `No symbol table info available`, and `next` runs to the end of the function, because gdb has no lines to count. Build with `-g`.
- Debugging the checker build. AddressSanitizer keeps arrays in its own place, so `print week` may show wrong values, and at exit its leak check stops with a fatal error, because it cannot work under a debugger. Use the plain flags for gdb.
- Reading the shown line as done. It has not run yet; type `next` and look again.
- Typing `run` to go on. It starts the program from the beginning. `continue` goes on.
- Using `step` on a line that calls `printf`. gdb goes into the C library and complains that `printf.c` is not there: this PC has the library, not its source. `finish` comes back out; `next` would not have gone in.

## recap
- A debugger stops a running process where you say and reads its memory; `-g` is the map that turns addresses back into lines and names.
- The line shown is the next to run. `next` stays in the function, `step` enters a call, `finish` leaves it, `continue` runs on.
- `bt` reads the stack: `#0` is where you are, each higher number is a caller. `up` and `down` choose whose variables `print` shows.
- A crash under gdb is a stop, not an end: the failing line and its values are still there to read.
- Debug a plain build: no `-O2`, no checkers.

## next
Next, files from C: open, read, write and close, so that a program's work outlasts the program.
