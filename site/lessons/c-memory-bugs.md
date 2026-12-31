---
id: c-memory-bugs
title: Memory bugs: ASan and valgrind catch them
part: programming
order: 1250
minutes: 30
needs: [c-malloc-free]
---
## idea
Each of the last lessons ended at a way to touch memory that is not yours. C stops none of them, and a plain build often shows nothing at all. There are five such bugs, and each is one broken rule:

- Overflow: reading or writing before the start or past the end of an array or a block.
- Use after free: following an address whose block has been freed, or whose frame has returned.
- Double free: freeing one block twice.
- Leak: losing the last pointer to a block that was never freed.
- Uninitialised read: using bytes you never wrote.

What makes them hard is distance. The wrong line runs without a sign. The symptom, a strange number or a crash, appears later and somewhere else, and it may come and go from run to run. So you need a tool that stops at the cause. This PC has two, and they work in opposite ways.

```term AddressSanitizer
the checker that `-fsanitize=address` builds into your program, ASan for short. It keeps a map of which bytes the program may touch, puts forbidden bytes around every array and block, keeps freed blocks forbidden for a while, and stops at the first access to a forbidden byte.
```

```term valgrind
a program that runs your plain build on a processor simulated in software and watches every read and write. It knows of each byte whether it belongs to you and whether it was ever written. It does not stop at a mistake: it reports it and goes on.
```

ASan needs a build of its own and makes the program about twice as slow. valgrind needs no special build, only `-g` for the line numbers, and makes it twenty to fifty times slower. Each sees things the other cannot, so both are worth knowing.

Both reports are read the same way. First comes the kind of mistake. Then come the calls that led to it; the first line that names your file is where it happened. For a heap block there follows where the block was made, and where it was freed.

## example
One bug, run three ways. In `~/code/c`, make `after.c`:

```c
#include <stdio.h>
#include <stdlib.h>

void done(int *score)
{
    free(score);
}

int main(void)
{
    int *best = malloc(sizeof *best);
    if (best == nullptr) {
        return 1;
    }
    *best = 1230;
    done(best);
    int *other = malloc(sizeof *other);
    if (other == nullptr) {
        return 1;
    }
    *other = 7;
    printf("best %d\n", *best);
    free(other);
    return 0;
}
```

Line 22 reads `*best` after line 16 gave the block away. Predict what a plain build prints, then build with the plain flags, ending in `-o after after.c`, and run `./after`:

```output
best 7
```

Neither 1230 nor a crash. `free` put the block on the free list, the next `malloc` handed the same block to `other`, and `*other = 7;` wrote into it. `best` still holds the old address, which is now someone else's int. This is a use after free: the read works, and gives another variable's data.

Now run that same plain build under valgrind. `-q` leaves out its opening and closing lines:

```bash
valgrind -q ./after
```

```output
==21964== Invalid read of size 4
==21964==    at 0x40011D8: main (after.c:22)
==21964==  Address 0x4a5c040 is 0 bytes inside a block of size 4 free'd
==21964==    at 0x484B78B: free (vg_replace_malloc.c:989)
==21964==    by 0x4001170: done (after.c:6)
==21964==    by 0x40011AD: main (after.c:16)
==21964==  Block was alloc'd at
==21964==    at 0x48487C4: malloc (vg_replace_malloc.c:446)
==21964==    by 0x4001185: main (after.c:11)
==21964== 
best 1230
```

The whole story is there: an invalid read at line 22, of a block freed by `done` at line 6, called from line 16, and made at line 11. The number at the left is the process ID and differs. Then the program went on, and it printed 1230, not 7: valgrind brings its own `malloc`, which does not hand a freed block out again so soon. Same program, another answer.

Third, build with your gcc line and run `./after`. The lines that matter:

```output
==24746==ERROR: AddressSanitizer: heap-use-after-free on address ...
READ of size 4 at 0x502000000010 thread T0
    #0 0x559fc219c366 in main /home/you/code/c/after.c:22
  ...
freed by thread T0 here:
    #1 0x559fc219c1e0 in done /home/you/code/c/after.c:6
    #2 0x559fc219c27f in main /home/you/code/c/after.c:16
  ...
previously allocated by thread T0 here:
    #1 0x559fc219c1f5 in main /home/you/code/c/after.c:11
```

The same three places, and this time the program stopped at the read and printed no `best` line at all.

Now the case that surprises. Make `uninit.c`:

```c
#include <stdio.h>

int pick(int day)
{
    int minutes;
    if (day < 5) {
        minutes = 25;
    }
    return minutes;
}

int main(void)
{
    printf("day 2: %d minutes\n", pick(2));
    printf("day 6: %d minutes\n", pick(6));
    return 0;
}
```

For day 6 nothing is ever written into `minutes`. Build it with your gcc line, with every warning and both checkers, and run it:

```output
day 2: 25 minutes
day 6: 32722 minutes
```

gcc said nothing and the checkers said nothing. The second number is whatever lay in that part of the stack, and it changes from run to run. ASan guards the edges of boxes; reading inside your own box is allowed, written or not. Build with the plain flags and ask valgrind, with `--track-origins=yes` to learn where the bytes came from. It reports several findings for line 15, each with this ending:

```output
==21808==    by 0x4001195: main (uninit.c:15)
==21808==  Uninitialised value was created by a stack allocation
==21808==    at 0x4001139: pick (uninit.c:4)
```

valgrind does not complain when unwritten bytes are copied, only when they are used to decide something, here inside `printf` at line 15. The origin line points at `pick`, whose frame held the variable.

## deeper
The two tools see the same block in different ways:

```picture
 int *days = malloc(5 * sizeof *days);

 plain build
 +------+--------------------+------+--------------
 | note |  days: 20 bytes    | note | next block ...
 +------+--------------------+------+--------------

 your gcc line: ASan's map
 +----------+--------------------+----------+
 | red zone |  days: 20 bytes    | red zone |      any touch of a
 +----------+--------------------+----------+      red byte stops
                                                   the program
 after free(days): all red, and kept out of use for a while
 +----------+--------------------+----------+
 | red zone |  red: freed block  | red zone |
 +----------+--------------------+----------+
```

ASan adds a check in front of every read and write the compiler produces: is this byte red on the map? That is cheap, and it explains what ASan cannot see. An index that jumps over the red zone into another block looks fine. So does a read of your own unwritten bytes.

valgrind takes the other road. It does for machine code what `python3` does for Python: it reads each instruction of your program and carries it out itself. That is why it is slow, and why it can keep two facts for every byte: does it belong to the program, and has it been written? The second fact is what found `uninit.c`. Its weak spot is the stack: it does not know where one local array ends and the next begins, so the `mon[4]` of the lesson on arrays passes unseen.

Both tools report only what a run really does. A bug on a path that today's input never takes stays hidden, so run the checked build with unusual input too: nothing, too much, the wrong kind.

A plain build sometimes notices a bug by itself. Free a block twice, and the C library may stop with `free(): double free detected` when it finds its own notes damaged. It sees only a few cases, and only after the damage is done.

Why bother with a leak, when the kernel takes everything back at the end? Because servers, editors and games run for days. A block lost on each request adds up until the PC has no memory left, and then the OOM killer from the lesson on memory ends a process.

## exercise
This program has three memory bugs. Type it into `tally.c` in `~/code/c`, and keep a copy for later with `cp tally.c broken.c`.

```c
#include <stdio.h>
#include <stdlib.h>

int *week(void)
{
    int *days = malloc(5 * sizeof *days);
    if (days == nullptr) {
        return nullptr;
    }
    for (int i = 0; i <= 5; i++) {
        days[i] = 20 + i * 5;
    }
    return days;
}

int total(int *days)
{
    int sum = 0;
    for (int i = 0; i < 5; i++) {
        sum += days[i];
    }
    free(days);
    return sum;
}

int main(void)
{
    int *days = week();
    int *goal = malloc(sizeof *goal);
    if (days == nullptr || goal == nullptr) {
        return 1;
    }
    *goal = 150;
    printf("total %d minutes\n", total(days));
    printf("first day %d minutes\n", days[0]);
    printf("goal %d met\n", *goal);
    return 0;
}
```

1. Predict first: read the program and name the three bugs, each with its line. Who owns the block that `week` makes?
2. Build `tally.c` with your gcc line and run it. Fix the one bug that is reported, build and run again, and repeat until nothing is reported. It must then print `total 150 minutes`, `first day 20 minutes` and `goal 150 met`.
3. Change the tool and predict again: build `broken.c` with the plain flags, ending in `-o broken broken.c`. Run `./broken` twice. Then run `valgrind -q --leak-check=full ./broken`. How many of the three bugs does one run of valgrind show?

```hint
ASan stops at the first bug it meets, so you see one for each run:
look at the loop in week, then ask which function freed days before
main read it, then count which blocks are never freed. A function
that only reads a block should take a const pointer and must not
free it.
```

```answer
1. Line 10: i <= 5 writes days[5], one past the block (overflow).
   Line 22: total frees a block it was only lent, and line 35 in
   main reads it (use after free). And goal is never freed (leak).
   week hands its block to main, so main owns it and must free it.

2. The three runs report, in turn:

   ERROR: AddressSanitizer: heap-buffer-overflow ...
   WRITE of size 4 ...
       #0 ... in week /home/you/code/c/tally.c:11

   ERROR: AddressSanitizer: heap-use-after-free ...
   READ of size 4 ...
       #0 ... in main /home/you/code/c/tally.c:35
   freed by thread T0 here:
       #1 ... in total /home/you/code/c/tally.c:22

   ERROR: LeakSanitizer: detected memory leaks
   Direct leak of 20 byte(s) in 1 object(s) allocated from:
       #1 ... in week /home/you/code/c/tally.c:6
   Direct leak of 4 byte(s) in 1 object(s) allocated from:
       #1 ... in main /home/you/code/c/tally.c:28

   Taking the free out of total cures the second bug and leaves
   days without any free: now two blocks leak. The fixed program:

   #include <stdio.h>
   #include <stdlib.h>

   int *week(void)
   {
       int *days = malloc(5 * sizeof *days);
       if (days == nullptr) {
           return nullptr;
       }
       for (int i = 0; i < 5; i++) {
           days[i] = 20 + i * 5;
       }
       return days;
   }

   int total(const int *days)
   {
       int sum = 0;
       for (int i = 0; i < 5; i++) {
           sum += days[i];
       }
       return sum;
   }

   int main(void)
   {
       int *days = week();
       int *goal = malloc(sizeof *goal);
       if (days == nullptr || goal == nullptr) {
           free(days);
           free(goal);
           return 1;
       }
       *goal = 150;
       printf("total %d minutes\n", total(days));
       printf("first day %d minutes\n", days[0]);
       printf("goal %d met\n", *goal);
       free(days);
       free(goal);
       return 0;
   }

   The loop stops at 4, total only reads, and main, the owner,
   frees each block once after its last use, on the early way out
   too. free(nullptr) does nothing, so that path is safe whichever
   of the two failed.

3. ./broken runs to the end with exit code 0 and prints a first day
   that is nonsense and changes, such as 1556286330: the freed
   block was reused. valgrind shows all three in one run, because
   it does not stop:

   Invalid write of size 4
      at ...: week (broken.c:11)
   Invalid read of size 4
      at ...: main (broken.c:35)
   4 bytes in 1 blocks are definitely lost in loss record 1 of 1
      by ...: main (broken.c:29)
```

## quiz
```quiz
q: A C program frees a heap block, asks `malloc` for a new block of the same size, writes 7 into the new one, and then reads through the old pointer. A plain build prints 7. Explain where the 7 comes from.
a: The freed block went onto the free list and the next `malloc` handed out the same block again. The old pointer still holds that address, so reading through it reads the new variable's data. It is a use after free that happens to give a value and no crash.
```

```quiz
q: A C program reads a local `int` that was never given a value. Built with AddressSanitizer it runs without any report. Why does ASan miss this, and which tool finds it?
a: ASan checks whether a byte may be touched at all: it guards the edges of arrays and blocks and freed memory. A variable's own bytes may be touched, written or not. valgrind also records for every byte whether it was ever written, so it reports the use of an uninitialised value.
```

```quiz
q: A memory checker reports a use after free in a C program and names three places in the code. What are the three, and which one usually holds the mistake?
a: The line that used the block, the line that freed it, and the line that made it. The mistake is usually at the free: a function freed a block that another part of the program still owned and went on using.
```

```quiz
q: valgrind runs an unchanged program and still sees every memory access. How, and what does that cost?
a: It does not let the processor run the program directly. It reads each machine instruction and carries it out itself on a simulated processor, checking every read and write on the way. The program runs twenty to fifty times slower.
```

```quiz
q: A C program with a memory bug passes all its runs under AddressSanitizer without a report. Why does that not prove the bug is gone?
a: A checker sees only what a run really does. If the faulty line is on a path that the inputs of those runs never take, it is never executed and nothing is reported. Runs with unusual input, such as none or far too much, are needed as well.
```

```quiz
q: In C, why can writing one value past the end of a heap block go unnoticed for a long time in a plain build and then crash the program in a different function?
a: The write lands on memory behind the block, often on notes that `malloc` keeps for the next block. Nothing checks it at that moment. The damage shows only when a later `malloc` or `free` reads the broken note, far from the line that wrote it.
```

## mistakes
- Reading a report from the bottom. The first line gives the kind of mistake, and the first line that names your file gives the place. The rest is detail.
- Freeing inside a function that was only lent the pointer. The caller still uses the block. Free where the owner is, after the last use.
- Running valgrind on a build made with your gcc line. The two checkers get in each other's way, and the program refuses to start. Build with the plain flags for valgrind.
- Calling a program correct because the plain build printed the right numbers. Three of the five bugs usually show nothing in a plain run.
- Leaving a pointer as it is after `free(p)`. It still holds the old address. Set it to `nullptr`: a later use then fails at once, and a second `free` does nothing.

## recap
- Five memory bugs: overflow, use after free, double free, leak, uninitialised read. Each is one broken rule about which bytes are yours, and for how long.
- The line that is wrong and the place where it shows are far apart, and a plain run may show nothing. A checker stops at the cause.
- ASan is built in with your gcc line, is fast, and stops at the first bad access. valgrind runs a plain build slowly, goes on after each report, and also finds bytes that were never written.
- A report names the kind of mistake, the line of your file where it happened, and for a heap block where it was made and freed.
- Both see only the paths a run takes.

## next
Next, what C does not promise: these bugs are cases of undefined behaviour, and the compiler is allowed to rely on your never causing it.
