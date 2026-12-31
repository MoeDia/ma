---
id: c-files-io
title: Files from C: open, read, write, close
part: programming
order: 1282
minutes: 28
needs: [c-gdb]
---
## idea
Every C program so far forgot everything when it ended. Its values lived in memory, and the memory went back to the kernel at exit. To keep something, a program writes a file. To use what another program made, it reads one.

You have used three open files already. A program starts with places 0, 1 and 2 open: standard input, output and error. In C an open file is handled through a `FILE *`, and those three are ready-made under the names `stdin`, `stdout` and `stderr`. `printf(...)` is short for `fprintf(stdout, ...)`.

```term stream
an open file as C sees it: a `FILE *` that you pass to every reading and writing function. It remembers how far into the file you are.
```

Four functions from `<stdio.h>` do the work:

- `fopen(name, mode)` opens a file and gives its stream. Mode `"r"` reads. `"w"` writes, and empties the file first, as `>` does in bash. `"a"` adds to the end, as `>>` does.
- `fprintf(stream, ...)` is `printf` into a stream.
- `fgets(line, size, stream)` reads one line into your array: at most `size - 1` bytes, the `\n` included, then the zero byte. At the end of the file it gives `nullptr`.
- `fclose(stream)` finishes the file and gives the stream back.

Whatever lies outside the program can fail: the file is not there, you may not write here, the disk is full. So each function reports failure in its return value, and you check every one. `fopen` gives `nullptr`, and the reason is left in a number:

```term errno
a number the C library sets when a call fails, to say why: 2 is "no such file", 13 is "permission denied". `perror("trip.txt")` prints your text, a colon and the reason in words, on stderr.
```

One more thing hides inside a stream, and it explains most surprises with files:

```term buffer
a block of memory inside your program where a stream collects bytes. `fprintf` only copies into it. The bytes are handed to the kernel later, in one piece: when the buffer is full, at `fflush` or `fclose`, or when the program ends in the normal way.
```

## example
In `~/code/c`, make `trip.c`. It writes a small file, closes it, opens it again and reads it back:

```c
#include <stdio.h>

int main(void)
{
    FILE *out = fopen("trip.txt", "w");
    if (out == nullptr) {
        perror("trip.txt");
        return 1;
    }
    fprintf(out, "Kyoto 3\n");
    fprintf(out, "Osaka 2\n");
    fprintf(out, "Kobe 1\n");
    if (fclose(out) != 0) {
        perror("trip.txt");
        return 1;
    }

    FILE *in = fopen("trip.txt", "r");
    if (in == nullptr) {
        perror("trip.txt");
        return 1;
    }
    char line[64];
    int total = 0;
    while (fgets(line, sizeof line, in) != nullptr) {
        char city[32];
        int nights;
        if (sscanf(line, "%31s %d", city, &nights) == 2) {
            printf("%d in %s\n", nights, city);
            total += nights;
        }
    }
    fclose(in);
    printf("total %d nights\n", total);
    return 0;
}
```

Your Makefile is in this folder, so `make trip` builds it with your flags:

```bash
make trip
./trip
cat trip.txt
```

```output
3 in Kyoto
2 in Osaka
1 in Kobe
total 6 nights
Kyoto 3
Osaka 2
Kobe 1
```

`fopen` with `"w"` made the file. The three `fprintf` calls filled the stream's buffer, and `fclose` handed the 23 bytes over and reported whether that worked. The loop then ran once for each line: `fgets` filled `line`, and gave `nullptr` when nothing was left. `sscanf` is `printf` backwards: it reads a word and a number out of a string, into the addresses you pass, and returns how many it filled. `%31s` takes at most 31 bytes of a word, so `city` cannot overflow. A line that does not fit the pattern gives less than 2 and is skipped.

Now the case that surprises. Make `wait.c`, which writes one line and then sleeps; `sleep` comes from `<unistd.h>` and waits that many seconds:

```c
#include <stdio.h>
#include <unistd.h>

int main(void)
{
    FILE *log = fopen("log.txt", "w");
    if (log == nullptr) {
        perror("log.txt");
        return 1;
    }
    fprintf(log, "started\n");
    sleep(30);
    fclose(log);
    return 0;
}
```

Run `make wait` and `./wait`. After a few seconds press Ctrl+C, which ends the program. Predict what the file holds, then look:

```bash
wc -c log.txt
```

```output
0 log.txt
```

The file exists, because `fopen` made it. It is empty, although `fprintf` ran 30 seconds before the end. The line was sitting in the buffer, inside the program's memory, and Ctrl+C ended the process before anything handed it to the kernel. Add `fflush(log);` under the `fprintf`, build, run and press Ctrl+C again: `wc -c` now says `8 log.txt`.

## deeper
A `FILE` is a small struct in your program. It holds the buffer, 4096 bytes on this PC, and a file descriptor: the number the kernel knows the open file by. It is the same kind of number as places 0, 1 and 2, and the first file a program opens gets 3.

```picture
 your program                              the kernel
 +---------------------------------+
 | fprintf(log, "started\n")       |
 |        | copies 8 bytes         |
 |        v                        |
 | FILE: buffer [started\n.......] |
 |       descriptor 3              |
 +--------|------------------------+
          |  buffer full, fflush, fclose, normal exit
          v
     write to descriptor 3  -------------->  log.txt
```

You can see the number. Run `./wait &`, which starts it in the background, then `ls -l /proc/$!/fd`; `$!` is the process number of the program just started. Beside 0, 1 and 2, which lead to your terminal, there is a 3 that leads to `log.txt`. It is the folder you looked at in the lesson on pipes and redirects.

The buffer exists because handing bytes to the kernel costs far more than copying them inside the program. A thousand short `fprintf` calls become a few large handovers.

When the handover happens depends on where the stream leads, and the C library looks once to find out. A terminal gets each line as soon as its `\n` is written, so you are not kept waiting. A file or a pipe gets the bytes only when 4096 have collected. `stderr` has no buffer at all: a complaint must not be lost in a crash. This is why a program that prints to both can show its lines in one order on the screen and in another order in a file.

The simple story has one more step. After `fflush` or `fclose` the bytes are in the kernel, safe from anything that happens to your program. They are not yet on the disk: the kernel keeps them in memory and writes them out a little later. That is the reason a USB drive is removed with care, and not pulled out the moment a copy seems done.

## exercise
Work in `~/code/c`, after running `./trip` once so that `trip.txt` is there. Step 3 needs this program; type it into `full.c` now, and do not run it yet:

```c
#include <stdio.h>

int main(void)
{
    FILE *out = fopen("/dev/full", "w");
    if (out == nullptr) {
        perror("/dev/full");
        return 1;
    }
    int n = fprintf(out, "Kyoto 3\n");
    printf("fprintf gave %d\n", n);
    if (fclose(out) != 0) {
        perror("fclose");
        return 1;
    }
    return 0;
}
```

1. Write `nights.c`. It only reads: it opens `trip.txt`, prints each line with its number in front, as in `1: Kyoto 3`, and ends with `total 6 nights`. If the file cannot be opened, it says why with `perror` and returns 1. Build it with `make nights` and run it.
2. Predict first: after `mv trip.txt away.txt`, what do `./nights` and then `echo $?` print? Try it, then move the file back.
3. Now a file that cannot take anything. `/dev/full` is a device that refuses every write, as a full disk would. Read `full.c` and predict before you run it: which of its three calls, `fopen`, `fprintf` or `fclose`, reports the failure? Then run `make full` and `./full`.
4. Change the destination and predict again. Make `order.c`, whose `main` has three lines: `printf("step 1\n");`, then `fprintf(stderr, "warning: low on tea\n");`, then `printf("step 2\n");`. Run `./order`. Then run `./order > all.txt 2>&1`, which sends both places into one file, and `cat all.txt`. In which order do the lines stand, each time?

```hint
For the line numbers, count in an int and print it with the line: `printf("%d: %s", n, line);`. The line already ends in \n. For step 3, remember what fprintf does with the bytes. For step 4, ask which stream has a buffer, and when that buffer is emptied if the stream leads to a file.
```

```answer
1. nights.c:

   #include <stdio.h>

   int main(void)
   {
       FILE *in = fopen("trip.txt", "r");
       if (in == nullptr) {
           perror("trip.txt");
           return 1;
       }
       char line[64];
       int n = 0;
       int total = 0;
       while (fgets(line, sizeof line, in) != nullptr) {
           char city[32];
           int nights;
           n++;
           printf("%d: %s", n, line);
           if (sscanf(line, "%31s %d", city, &nights) == 2) {
               total += nights;
           }
       }
       fclose(in);
       printf("total %d nights\n", total);
       return 0;
   }

   1: Kyoto 3
   2: Osaka 2
   3: Kobe 1
   total 6 nights

2. trip.txt: No such file or directory
   1
   fopen gave nullptr and set errno to 2; perror turned the 2 into
   words, and return 1 became the exit code.

3. fprintf gave 8
   fclose: No space left on device
   fopen works: the device can be opened. fprintf reports success,
   because it only copied 8 bytes into the buffer. The real write
   happens in fclose, and only there does the kernel refuse. A
   program that does not check fclose would never know its file was
   not written.

4. On the terminal: step 1, warning, step 2, as written. In all.txt:

   warning: low on tea
   step 1
   step 2

   stderr has no buffer, so the warning reached the file at once.
   stdout led to a file, so both steps waited in its buffer until
   the program ended.
```

## quiz
```quiz
q: A C program calls `fprintf(f, "saved\n")` on a file it opened, then is ended by Ctrl+C before it reaches `fclose`. The file is empty. Where was the line?
a: In the stream's buffer, inside the program's own memory. `fprintf` only copies into the buffer; the bytes reach the kernel when the buffer fills, at `fflush` or `fclose`, or at a normal exit. Ctrl+C ended the process before any of those.
```

```quiz
q: In C, why must the return value of `fclose` be checked, even when every `fprintf` before it reported success?
a: `fprintf` succeeds as soon as the bytes are in the buffer. The last real write to the kernel happens inside `fclose`, so an error such as a full disk can show up only there.
```

```quiz
q: A C program prints progress with `printf` and warnings with `fprintf(stderr, ...)`. On the screen the lines appear in the order written, but in a file made with `> all.txt 2>&1` the warnings come first. Why?
a: stderr is not buffered, so each warning is written at once. stdout is buffered: to a terminal it is emptied at every newline, but to a file only when the buffer fills or the program ends, so its lines arrive after the warnings.
```

```quiz
q: In C, what do the modes "r", "w" and "a" of `fopen` do, and which of them can destroy data?
a: "r" opens for reading and fails if the file is missing. "w" opens for writing and empties the file first, creating it if needed, so it destroys what was there. "a" writes at the end and keeps the old content.
```

```quiz
q: In C, `fgets(line, 8, f)` is used on a file whose first line is 15 letters long. What does the first call put in `line`, and what does the next call do?
a: The first call stores the first 7 bytes and a zero byte: it never writes more than the size it was given. The next call carries on from byte 8 of the same line. A long line arrives in pieces, and only the last piece ends in `\n`.
```

```quiz
q: After `fopen` fails in a C program, how does the program find out why, and how does `perror("notes.txt")` use that?
a: The C library stores a number for the reason in `errno`, such as 2 for a missing file. `perror` prints the text it was given, a colon, and the reason for the current `errno` in words, on stderr.
```

## mistakes
- Using the stream without checking `fopen`. A missing file gives `nullptr`, and the first `fgets` on it is a crash. Check, say why with `perror`, and return 1.
- Opening with `"w"` a file you meant to add to. It is emptied the moment `fopen` runs, before you write anything. Use `"a"` to add.
- Counting on the data being in the file before `fclose` or `fflush`. Until then it may be only in the buffer, and a crash or Ctrl+C loses it.
- Giving `fgets` a smaller size than the longest line and treating each result as a whole line. A long line comes back in pieces. Make the array generous, and know that a piece without `\n` is not the end of its line.
- Writing error messages with `printf`. They land in stdout, mixed into the answers and into any pipe or file those go to. Complaints go to `stderr`, with `fprintf(stderr, ...)` or `perror`.

## recap
- A file is used through a stream: `fopen` gives it, `fgets` and `fprintf` use it, `fclose` ends it. `stdin`, `stdout` and `stderr` are streams that are open from the start.
- Every call can fail for reasons outside the program. Check each return value; `errno` holds the reason and `perror` prints it.
- A stream keeps a buffer in your program's memory. Bytes leave it when it is full, at `fflush` and `fclose`, and at a normal exit, and not before.
- A terminal gets output line by line, a file or pipe in blocks of 4096 bytes, and stderr at once.
- Under each stream is a file descriptor, a small number: 0, 1 and 2 for the three standard places, 3 for the first file you open.

## next
Next: a project that reads a file of unknown length into a log that grows on the heap.
