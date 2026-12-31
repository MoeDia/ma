---
id: c-syscalls
title: Asking the kernel: system calls
part: programming
order: 1292
minutes: 28
needs: [proj-growlog]
---
## idea
The last lessons kept saying that a buffer is "handed to the kernel". This lesson shows the handing over.

A program is machine instructions that work on registers and on its own memory: copy, add, compare, jump. None of them can put a letter on the screen, read the disk or start another program. That is on purpose. If any program could drive the disk itself, any program could read any file, and the permissions on your files would mean nothing. So the processor runs programs in a restricted mode, and only the kernel runs with full rights.

```term user space
where ordinary programs run. The processor refuses them direct use of the hardware and of any memory that is not theirs.
```

```term system call
a request from a program to the kernel, and the only door out of user space. The program puts the number of the call and its arguments in registers and runs one special instruction. The processor switches to the kernel, which checks that this process may do what it asks, does it, leaves an answer and switches back.
```

Linux has nearly four hundred system calls, and a handful do most of the work. `openat` opens a file and gives a descriptor. `read` and `write` move bytes through a descriptor. `close` gives it back. `execve` starts a program and `exit_group` ends one. Everything you have called so far ends in these: `printf` in `write`, `fopen` in `openat`, `fgets` in `read`, and `return 0` from `main` in `exit_group(0)`. The C library is a comfortable layer over the door, not another way out.

```term strace
a program that runs another program and prints every system call it makes, one on a line, on stderr.
```

A line of strace reads as name, arguments, answer:

```text
write(1, "hi\n", 3) = 3
```

Write to place 1 these bytes, 3 of them; the kernel took 3. An answer of `-1` means the kernel refused, and strace adds the reason, as in `-1 ENOENT (No such file or directory)`. That name stands for the number the C library then stores in `errno`.

## example
In `~/code/c`, make `three.c`:

```c
#include <stdio.h>

int main(void)
{
    printf("Kyoto\n");
    printf("Osaka\n");
    printf("Kobe\n");
    return 0;
}
```

Build it with the plain flags. The checkers make hundreds of system calls of their own, and their leak check cannot run under strace. Then let strace write what it sees into a file with `-o`, so it does not mix with the program's output:

```bash
gcc -std=c23 -Wall -Wextra -Werror -g -o three three.c
strace -o trace.txt ./three
wc -l trace.txt
head -n 1 trace.txt
tail -n 5 trace.txt
```

```output
Kyoto
Osaka
Kobe
38 trace.txt
execve("./three", ["./three"], 0x7ffe583b90a0 /* 58 vars */) = 0
write(1, "Kyoto\n", 6)                  = 6
write(1, "Osaka\n", 6)                  = 6
write(1, "Kobe\n", 5)                   = 5
exit_group(0)                           = ?
+++ exited with 0 +++
```

A program of three lines made 38 system calls; the count and the long numbers may differ a little on your PC. The first is `execve`: the request to run `./three`, which the next lesson explains. Most of the lines between are the loader at work. Look in `trace.txt` for `openat` with `libc.so.6`: that is the C library being found and mapped into memory, the filling of `printf`'s hole from the lesson on linking. Then come your three lines, one `write` each, to place 1. `return 0` became `exit_group(0)`. Its answer is `?` because the process no longer exists to receive one. The 0 is what `$?` shows.

Now the case that surprises. Run it again with its output sent to a file. `-e trace=write` shows only the calls named:

```bash
strace -e trace=write ./three > out.txt
```

```output
write(1, "Kyoto\nOsaka\nKobe\n", 17)    = 17
+++ exited with 0 +++
```

The same program made one call where it made three. Nothing in your code changed. It is the buffer of the lesson on files: to a terminal, `stdout` is emptied at every newline; to a file, only when it is full or the program ends. Here you see the handover itself.

Last, go round the C library. `write` from `<unistd.h>` is a thin function that makes the system call of the same name and does nothing more. Make `direct.c`:

```c
#include <unistd.h>

int main(void)
{
    write(1, "hi\n", 3);
    return 0;
}
```

Build it with the same plain flags, ending in `-o direct direct.c`, and run `strace -e trace=write ./direct`. There is one `write(1, "hi\n", 3) = 3`, and it stays one call a line wherever place 1 leads: no stream, no buffer.

## deeper
A system call is made like a function call, with one difference. The arguments go into the same registers, the number of the call goes into `rax`, and the instruction is `syscall` in place of `call`.

```picture
 user space: your program               |  kernel
                                        |
 printf("Kobe\n")                       |
   copies 5 bytes into stdout's buffer  |
 the buffer is emptied: write(1, buf, 5)|
   rax = 1    the number of write       |
   rdi = 1    place 1                   |
   rsi = address of the bytes           |
   rdx = 5    how many                  |
   syscall  ----------------------------|-->  is place 1 open for
                                        |     writing? then copy
                                        |     5 bytes to the terminal
   rax = 5  <---------------------------|---  the answer
```

`call` jumps to an address the program chooses. `syscall` does not: the processor switches to its full-rights mode and jumps to one address that the kernel set when the PC started. A program can therefore ask for anything and run nothing of its own with the kernel's rights. The kernel looks at the request beside what it knows about the process: its table of open descriptors, and the user it runs as. `Permission denied` is decided there, not in `ls` and not in the C library. A program cannot skip the check, because it has no other way to reach the disk.

The switch has a price: the processor must save where it was, change mode and come back. On this PC a million two-byte `write` calls took about ten times as long as the same million lines through `printf`, which needed 489 calls. That is the whole reason for the buffer in `FILE`.

Every language on this PC goes through the same door. Python's `print` and bash's `echo` end in the same `write(1, ...)`, which is why a pipe can join programs written in different languages: the kernel sees only descriptors and bytes.

The simple story has two limits. Most of what a program does never leaves user space: `strlen`, `sscanf` and arithmetic make no system call, and `malloc` asks the kernel only now and then, for a large piece that it cuts up itself. Those were the `brk` lines in `trace.txt`. And a few questions, such as the time, are answered by code the kernel places in every program's memory, with no switch, so strace does not show them.

## exercise
Work in `~/code/c`. Each step asks for a guess before the run.

1. `trip.c` from the lesson on files writes three lines with three `fprintf` calls, closes the file, and reads it back with `fgets` in a loop that runs three times. Predict: how many `write` calls go to the file, and how many `read` calls fetch its lines? Which descriptor number will the file get? Then build it with the plain flags, ending in `-o trip trip.c`, run `strace -o t.txt -e trace=openat,read,write,close ./trip`, and look at the lines of `t.txt` from the first one that names `trip.txt`.
2. Predict: asked for a file that is not there, `ls` prints a complaint. Which place does it write to, and what is the argument of `exit_group`? Run `strace -o ls.txt -e trace=write,exit_group ls nothing.txt`, then `echo $?`, then `cat ls.txt`. strace ends with the exit code of the program it ran.
3. Make `fast.c`: a `for` loop that runs a million times and calls `printf("x\n");`. Make `slow.c`: the same loop with `write(1, "x\n", 2);`, and `<unistd.h>` in place of `<stdio.h>`. Build both with the plain flags. Predict the number of `write` calls each makes when its output goes to `/dev/null`, a file that throws everything away. Check `fast` with `strace -c -e trace=write ./fast > /dev/null`; `-c` counts the calls and prints a table.
4. Change the tool and predict again: which is quicker, and by about how much? `time` in front of a command prints how long it ran: compare the `real` lines of `time ./fast > /dev/null` and `time ./slow > /dev/null`.

```hint
For step 1, remember that fprintf and fgets work on a buffer of 4096 bytes, and that 0, 1 and 2 are taken. For step 3, a million lines of 2 bytes are 2 000 000 bytes, and the buffer is emptied each time 4096 have collected.
```

```answer
1. One write and one read that fetches data. The file gets
   descriptor 3, both times it is opened:

   openat(AT_FDCWD, "trip.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3
   write(3, "Kyoto 3\nOsaka 2\nKobe 1\n", 23) = 23
   close(3)                                = 0
   openat(AT_FDCWD, "trip.txt", O_RDONLY)  = 3
   read(3, "Kyoto 3\nOsaka 2\nKobe 1\n", 4096) = 23
   write(1, "3 in Kyoto\n", 11)            = 11
   write(1, "2 in Osaka\n", 11)            = 11
   write(1, "1 in Kobe\n", 10)             = 10
   read(3, "", 4096)                       = 0
   close(3)                                = 0
   write(1, "total 6 nights\n", 15)        = 15

   The three fprintf lines left together, at fclose. The first fgets
   asked the kernel for 4096 bytes and got all 23; the next two were
   served from the buffer. A read that answers 0 is the end of the
   file, and fgets turns it into nullptr. O_TRUNC is the emptying
   that mode "w" does, and the reason > empties a file in bash. The
   3 was free again after close, so the second openat got it too.

2. Place 2, and exit_group(2):

   write(2, "ls: ", 4)                     = 4
   write(2, "cannot access 'nothing.txt'", 27) = 27
   write(2, ": No such file or directory", 27) = 27
   write(2, "\n", 1)                       = 1
   exit_group(2)                           = ?

   The complaint goes to stderr, in pieces, with no buffer.
   echo $? prints 2: the exit code is the argument of exit_group,
   passed on by strace.

3. fast: 489 calls. 2 000 000 bytes in pieces of 4096 make 488 full
   buffers and one last part. slow: 1 000 000 calls, one for each
   line. (strace -c on slow works too, but takes several seconds:
   strace stops the program at every call.)

4. fast is quicker, about ten times on the PC this was written on:
   0.005 s against 0.046 s. Both programs moved the same two
   million bytes. The difference is 999 511 trips through the door.
```

## quiz
```quiz
q: On Linux, why can a program not write to the disk or the screen with its own machine instructions, and what does it do in place of that?
a: The processor runs programs in a restricted mode in which they cannot touch hardware or memory that is not theirs. They make a system call: a request to the kernel, which checks the process's rights and does the work for it. That check is what makes file permissions hold.
```

```quiz
q: strace shows the line `openat(AT_FDCWD, "notes.txt", O_RDONLY) = -1 ENOENT (No such file or directory)`. Read it: what was asked, what was the answer, and what does the C program see?
a: The program asked the kernel to open notes.txt for reading. The kernel refused: -1, with the reason ENOENT, no such file. In C, `fopen` then returns nullptr and `errno` holds the number for ENOENT, which `perror` prints as the same words.
```

```quiz
q: A C program calls `printf` three times, each with a line ending in a newline. Under strace it shows three `write` calls when run on a terminal, and a single `write` when its output is redirected to a file. Why?
a: `printf` copies into the buffer of `stdout` and makes no system call by itself. The C library empties that buffer at every newline when place 1 is a terminal, but only when it is full or the program ends when place 1 is a file, so the three lines leave in one call.
```

```quiz
q: A C program ends with `return 3;` in `main`. Which system call does that become, and where does the 3 turn up afterwards?
a: `exit_group(3)`. The kernel ends the process and keeps the 3 as its exit code for the process that started it. In bash that is the number `$?` shows.
```

```quiz
q: Two C programs print the same million short lines. One calls `write` for each line, the other calls `printf`. Why is the `printf` one much faster, though `printf` does more work per call?
a: Each `write` is a system call: the processor switches into the kernel and back, which costs far more than copying a few bytes. `printf` collects lines in a 4096-byte buffer and makes one system call per full buffer, a few hundred in place of a million.
```

```quiz
q: Does every function a C program calls from the C library make a system call? Give one that does not, and say why not.
a: No. `strlen`, for example, only reads bytes of the program's own memory, which needs nothing from the kernel. Only work that reaches outside the process, such as files, the terminal, other processes or more memory, has to go through a system call.
```

## mistakes
- Tracing the checker build. AddressSanitizer adds hundreds of calls, and at exit its leak check stops with a fatal error under strace. Build with the plain flags first.
- Reading strace's lines as the program's output. strace writes to stderr, the program to stdout, and on a terminal the two mix. Use `-o file`, or send the program's output elsewhere with `> /dev/null`.
- Taking `-1` for a crash. It is the kernel saying no, with a reason. Programs ask for files that may not exist all the time; the loader's own `ENOENT` near the top of every trace is normal.
- Expecting an alias under strace. `strace ls` runs the program `/usr/bin/ls`, found through `PATH`. Aliases belong to bash, and strace never asks bash.
- Using `write` for ordinary output because it looks more direct. Without a buffer every small piece is a system call. Keep `printf`, and `fflush` when a line must leave now.

## recap
- A program can only work on registers and its own memory. Everything else, from the screen to the disk, is asked of the kernel through system calls.
- A system call is a number and arguments in registers, then the `syscall` instruction; the kernel checks the request, does it, and answers in `rax`.
- The C library's functions are a layer over a few calls: `openat`, `read`, `write`, `close`, `execve`, `exit_group`.
- `strace` shows each call as name, arguments and answer; `-o` writes to a file, `-e trace=` chooses calls, `-c` counts them.
- The switch into the kernel is costly, which is why streams collect bytes in a buffer before they call `write`.

## next
Next, fork and exec: the system calls with which one program starts another, and with which a shell builds a pipe.
