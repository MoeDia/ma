---
id: proj-growlog
title: Project: a log that grows
part: programming
order: 1290
minutes: 40
needs: [c-gdb, c-files-io]
---
## idea
Nothing new here: you build one program from what the C lessons taught, and each part has a reason.

The task: a file holds the minutes you practised, one number on a line. The program reads it and prints how many days there are and the total. The problem is that the program cannot know how long the file is. `int days[14]` is a guess that is wrong the day the file has a fifteenth line. So the numbers live on the heap, in a block that grows while the program reads.

The log is a struct with three fields: `days`, the address of the block; `count`, how many numbers are in it; and `room`, how many fit before it must grow. `count` and `room` are different on purpose. Growing by one for each new line would copy the block again and again, so the room doubles, and most additions find space already there.

Build it in four pieces, and build after each one:

1. `minutes.h`: the struct and three declarations. It is the promise that the other two files share.
2. `minutes.c`: `log_add` makes room with `realloc` when the log is full, then stores the number. `log_total` adds up. `log_free` gives the block back.
3. `days.c`: `main` reads lines from standard input with `fgets`, turns each into a number with `sscanf`, adds it, prints the result and frees the log.
4. The `Makefile`: `days` from two objects, each object from its `.c` file and the header.

Three decisions are worth noticing before you type. The struct starts as `{0}`: no block, no room. `realloc` given `nullptr` behaves like `malloc`, so the first `log_add` needs no special case. `log_add` returns a `bool`, because memory can run out and only `main` can decide what to do then. And `main` reads `stdin`, not a named file: the shell joins a file to it with `<`, so the same program also works at the end of a pipe.

This project's Makefile uses the plain flags, without the checkers, because you will look at the program with valgrind and gdb, and both want a plain build.

## example
First the growing step alone, in one file. In `~/code/c`, make `room.c`:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *days = nullptr;
    int count = 0;
    int room = 0;
    char line[32];
    while (fgets(line, sizeof line, stdin) != nullptr) {
        int minutes;
        if (sscanf(line, "%d", &minutes) == 1) {
            if (count == room) {
                room = room == 0 ? 4 : room * 2;
                int *bigger = realloc(days, room * sizeof *bigger);
                if (bigger == nullptr) {
                    free(days);
                    return 1;
                }
                days = bigger;
                printf("room for %d\n", room);
            }
            days[count] = minutes;
            count++;
        }
    }
    printf("%d days in room for %d\n", count, room);
    free(days);
    return 0;
}
```

Build it with `make room` and feed it five lines through a pipe:

```bash
printf '25\n30\n0\n25\n28\n' | ./room
```

```output
room for 4
room for 8
5 days in room for 8
```

The first number found `count == room`, both 0, so the room became 4. Numbers two to four went straight in. The fifth found the block full again, and the room doubled to 8. `fgets` gave `nullptr` when the pipe had no more lines, and the loop ended.

The answer of `realloc` goes into `bigger` first. If `realloc` fails, it gives `nullptr` and leaves the old block alone; writing that `nullptr` straight into `days` would lose the only address of a block that still needs its `free`.

Everything in the project is this loop, cut into three files so that each has one job.

## deeper
The log lives in two places at once, and they have different lifetimes:

```picture
 the stack: main's frame            the heap

 after four days
 +-------------------+
 | l.days  ----------|--------->  [25][30][ 0][25]
 | l.count   4       |
 | l.room    4       |
 +-------------------+

 the fifth day arrives: realloc, then store
 +-------------------+
 | l.days  ----------|--------->  [25][30][ 0][25][28][  ][  ][  ]
 | l.count   5       |
 | l.room    8       |
 +-------------------+
```

The struct is 16 bytes in `main`'s frame and is gone when `main` returns. The block is on the heap and stays until `free`. The struct holds the only address of the block, which is why the functions take a pointer to the struct and never a copy: a copy would be a second owner with its own idea of `count` and `room`.

`realloc` may move the block to a place with more space and copy the numbers over. After a move the old address is dead, so nothing else may keep it. It may also grow the block where it stands, when the bytes after it are free. You cannot know which, so the code must be right for both.

Doubling is what makes growing cheap. A thousand lines end in room for 1024 after nine calls of `realloc`, and even if every growth has to move the block, all copying together moves about a thousand numbers. Growing by one would call `realloc` a thousand times and could copy about half a million numbers. In the words of the lesson on how work grows: the cost of adding n numbers stays in step with n, where the naive way grows with n squared.

valgrind's summary will say `5 allocs` for 14 lines, though you count three. The other two are the buffers of `stdin` and `stdout`, 4096 bytes each: the streams of the last lesson ask the heap for their memory like any other code.

## exercise
First predict: the file has 14 lines, and room comes as 4 and then doubles. How much room is there at the end, and how many times was `realloc` called?

Make the folder and the data. `printf` repeats its pattern for each word, so the second line writes 14 lines:

```bash
mkdir -p ~/code/projects/growlog && cd ~/code/projects/growlog
printf '%s\n' 25 30 0 25 28 30 25 30 30 0 25 28 30 30 > fortnight.txt
```

Piece 4 first, because it is given. Save this as `Makefile`, each recipe line starting with a Tab:

```text
CC = gcc
CFLAGS = -std=c23 -Wall -Wextra -Werror -g

days: days.o minutes.o
	$(CC) $(CFLAGS) -o days days.o minutes.o

days.o: days.c minutes.h
	$(CC) $(CFLAGS) -c days.c

minutes.o: minutes.c minutes.h
	$(CC) $(CFLAGS) -c minutes.c

clean:
	rm -f days *.o

.PHONY: clean
```

Then the steps:

1. Pieces 1 and 2. Write `minutes.h` with its include guard, `struct log` (an `int *days`, an `int count`, an `int room`), and three declarations: `bool log_add(struct log *l, int minutes);`, `int log_total(const struct log *l);` and `void log_free(struct log *l);`. Write the three bodies in `minutes.c`. `log_add` grows as `room.c` does and returns `false` when `realloc` fails. `log_free` frees the block and sets all three fields back to nothing.
2. Piece 3. In `days.c`, start with `struct log l = {0};`. Read lines from `stdin`. A line that is not a number gets a complaint on `stderr` and is skipped. If `log_add` fails, say so with `perror`, free the log and return 1. At the end print the count and the room, then the total, then free.
3. Run `make`, then `./days < fortnight.txt`. It must print two lines: `14 days, room for 16`, then `total 336 minutes`.
4. Predict, then try two more inputs: `./days < /dev/null`, a file with nothing in it, and `printf '25\nrest\n30\n' | ./days`.
5. Look inside. Run `gdb -q ./days`, then `break log_add` and `run < fortnight.txt`. Type `print *l`, then `continue` four times, then `print *l` and `print *l->days@l->count`. Which of the two addresses you see is on the stack, and which on the heap?
6. Break it on purpose. Predict how many bytes will be lost, then delete the `log_free` line before `return 0`, run `make` and `valgrind --leak-check=full ./days < fortnight.txt`. Put the line back afterwards.

```hint
Room goes 4, 8, 16. One int is 4 bytes. In days.c the reading loop is the one from room.c, with log_add in place of the growing code. In gdb, `*l` follows the pointer and shows the struct, and `*l->days@l->count` shows count values starting at days.
```

```answer
Room for 16 after three calls of realloc: for 4, for 8, for 16.

minutes.h:

#ifndef MINUTES_H
#define MINUTES_H

struct log {
    int *days;
    int count;
    int room;
};

bool log_add(struct log *l, int minutes);
int log_total(const struct log *l);
void log_free(struct log *l);

#endif

minutes.c:

#include <stdlib.h>
#include "minutes.h"

bool log_add(struct log *l, int minutes)
{
    if (l->count == l->room) {
        int room = l->room == 0 ? 4 : l->room * 2;
        int *bigger = realloc(l->days, room * sizeof *bigger);
        if (bigger == nullptr) {
            return false;
        }
        l->days = bigger;
        l->room = room;
    }
    l->days[l->count] = minutes;
    l->count++;
    return true;
}

int log_total(const struct log *l)
{
    int sum = 0;
    for (int i = 0; i < l->count; i++) {
        sum += l->days[i];
    }
    return sum;
}

void log_free(struct log *l)
{
    free(l->days);
    l->days = nullptr;
    l->count = 0;
    l->room = 0;
}

days.c:

#include <stdio.h>
#include "minutes.h"

int main(void)
{
    struct log l = {0};
    char line[32];
    while (fgets(line, sizeof line, stdin) != nullptr) {
        int minutes;
        if (sscanf(line, "%d", &minutes) != 1) {
            fprintf(stderr, "not a number: %s", line);
        } else if (!log_add(&l, minutes)) {
            perror("log_add");
            log_free(&l);
            return 1;
        }
    }
    printf("%d days, room for %d\n", l.count, l.room);
    printf("total %d minutes\n", log_total(&l));
    log_free(&l);
    return 0;
}

4. From /dev/null: "0 days, room for 0" and "total 0 minutes". No
   line was read, log_add never ran, and log_free freed nullptr,
   which is allowed. With the word in the middle: "not a number:
   rest" on stderr, then "2 days, room for 4" and "total 55
   minutes".

5. The first print shows {days = 0x0, count = 0, room = 0}. After
   four more stops: {days = 0x55555555a2b0, count = 4, room = 4}
   and {25, 30, 0, 25}. The breakpoint line shows l=0x7fffffffdd80:
   that is the struct, in main's frame on the stack, high in
   memory. The value of days is the block on the heap, low in
   memory. The exact numbers may differ on your PC.

6. 64 bytes: room for 16 ints of 4 bytes. valgrind says

   64 bytes in 1 blocks are definitely lost in loss record 1 of 1
      at 0x484FC7C: realloc (vg_replace_malloc.c:1801)
      by 0x400132E: log_add (minutes.c:8)
      by 0x400122D: main (days.c:12)

   and "total heap usage: 5 allocs, 4 frees". The addresses may
   differ; the lines of your files should not. The trace reads like
   a backtrace: the block was made by realloc, called from log_add,
   called from main. With log_free back it ends "All heap blocks
   were freed".
```

## quiz
```quiz
q: A C program keeps a growing list as a struct holding a pointer, a count and a room, with the struct a local variable of main and the numbers in a malloc'd block. Which part is on the stack, which on the heap, and what ends the life of each?
a: The struct, with its pointer and two ints, is in main's stack frame and is gone when main returns. The block of numbers is on the heap and lives until it is passed to `free`. Nothing frees it by itself.
```

```quiz
q: In C, why is `p = realloc(p, size);` a bug, and what is written in its place?
a: When realloc fails it returns nullptr and leaves the old block untouched. Assigning that to `p` loses the only address of the old block, which can then never be used or freed. Store the result in a second pointer, check it, and only then copy it into `p`.
```

```quiz
q: A growing array in C doubles its room each time it is full, starting at 4. Why double, when growing by exactly one element each time would waste no memory?
a: Each growth may copy every element to a new block. Growing by one does that for every element added, so the copying grows with the square of the count. Doubling makes growths rare: all copies together stay below the final room.
```

```quiz
q: A C program reads numbers with `fgets(line, sizeof line, stdin)` and never opens a file itself. How can it still process a file, and what does it gain from not opening one?
a: The shell joins the file to the program's standard input with `<`, or joins another program's output with a pipe. The program reads place 0 either way, so the same code works on a file, on a pipe or on the keyboard, and needs no code for file names.
```

```quiz
q: After `realloc` succeeds on a block in C, why must no other pointer to the old block be used again?
a: realloc may have moved the block to a new place and freed the old one. Any pointer still holding the old address then points at freed memory, and reading or writing through it is a use after free.
```

## mistakes
- Writing `l->days = realloc(l->days, ...)`. On failure the old address is overwritten with `nullptr` and its block leaks. Keep the answer in `bigger` until it has been checked.
- Updating `room` before `realloc` has succeeded. If it then fails, the struct claims space it does not have, and a later `log_add` writes past the block.
- Passing the struct itself, not its address, to `log_add`. The function grows and fills a copy; `main`'s struct still says count 0, and the new block is lost.
- Leaving `minutes.h` out of an object's prerequisites. Change the struct, and one object is not rebuilt: two files then disagree about where the fields are.
- Printing the complaint about a bad line with `printf`. In `./days < file > result.txt` it would land in the result. Complaints go to `stderr`.

## recap
- When the amount of input is unknown, the data goes on the heap, and a struct of pointer, count and room keeps track of it.
- Doubling the room keeps growth cheap; `realloc`'s answer is checked in a second pointer before it replaces the first.
- Whoever holds the only address of a block owns it: pass the struct by address, and give every path out of the program its `free`.
- A program that reads `stdin` leaves the choice of file to the shell.
- valgrind tells you which line made a block that was never freed; gdb shows the struct and the block while they grow.

## next
Next, system calls: what `fgets`, `printf` and `realloc` ask the kernel to do, and how to watch them ask.
