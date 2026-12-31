---
id: c-fork-exec
title: How one program starts another: fork and exec
part: programming
order: 1294
minutes: 32
needs: [c-syscalls]
---
## idea
Every trace in the last lesson began with `execve`: somebody asked the kernel to run your program. That somebody was bash. Long ago you read that bash loads a program as a process, waits until it ends and reads its exit code. Now you can see how, and it explains the pipe and the redirect as well.

Linux has no single call that means "start this program". It has three calls that each do one thing.

```term fork
a system call that copies the process that makes it. Afterwards two processes run the same code from the same line, each with its own copy of the memory and of the open descriptors. They differ in one value: in the new process, the child, `fork` returns 0; in the old one, the parent, it returns the child's process number.
```

```term exec
a family of calls that replace the program inside the current process. The old code and memory are thrown away, the new program is loaded and starts at its `main`. The process number and the open descriptors stay. `execlp` is one of the family; `execve` is the system call under all of them.
```

```term wait
a call, `waitpid` in C, with which a parent sleeps until a child has ended and then receives its exit code.
```

So bash runs a command in three moves: it forks, the child execs the program, and the parent waits. The split looks roundabout, and it is the whole trick. Between `fork` and `exec` the child is still bash's own code, but already a separate process. There it can rearrange its own descriptors, and the program it then becomes inherits them without knowing. That is where `>` and `|` are done.

Two more calls do the rearranging. `pipe(ends)` asks the kernel for a pipe and fills an array with two descriptors: `ends[0]` to read from it, `ends[1]` to write to it. `dup2(a, b)` makes descriptor `b` lead wherever `a` leads.

`execlp("ls", "ls", "-l", nullptr)` takes the program to look for in `PATH`, then the words of the command line, the name first, then `nullptr` to mark the end. If it works it never returns: the code that called it is gone.

## example
In `~/code/c`, make `twins.c`. It forks and does nothing else, so you can see the copy:

```c
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void)
{
    int tea = 5;
    printf("before the fork\n");
    pid_t child = fork();
    if (child < 0) {
        perror("fork");
        return 1;
    }
    if (child == 0) {
        tea = 99;
        printf("child:  fork gave %d, tea %d\n", child, tea);
        return 7;
    }
    int status;
    waitpid(child, &status, 0);
    printf("parent: fork gave %d, tea %d\n", child, tea);
    printf("parent: the child ended with %d\n", WEXITSTATUS(status));
    return 0;
}
```

`pid_t` is the type of a process number, and `WEXITSTATUS` takes the exit code out of what `waitpid` stored. Run `make twins` and `./twins`:

```output
before the fork
child:  fork gave 0, tea 99
parent: fork gave 22664, tea 5
parent: the child ended with 7
```

One process printed the first line. After `fork` there were two, and each went its own way at the `if`. The child set `tea` to 99, and the parent still printed 5: they have separate memory. The child's `return 7` reached the parent through `waitpid`, as `$?` reaches you. The process number differs on every run.

Now the case that surprises. Predict what a pipe changes, then run `./twins | cat`:

```output
before the fork
child:  fork gave 0, tea 99
before the fork
parent: fork gave 22672, tea 5
parent: the child ended with 7
```

`before the fork` was printed once and appears twice. Into a pipe, `stdout` is not emptied at each newline, so the line was still in the buffer when `fork` copied the process. The buffer is memory, so it was copied too, and each process later emptied its own copy. `fflush(stdout);` before the `fork` cures it.

The second program is a shell in about thirty lines. Make `tiny.c`:

```c
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void)
{
    char line[64];
    printf("tiny> ");
    fflush(stdout);
    while (fgets(line, sizeof line, stdin) != nullptr) {
        line[strcspn(line, "\n")] = '\0';
        pid_t child = fork();
        if (child < 0) {
            perror("fork");
            return 1;
        }
        if (child == 0) {
            execlp(line, line, nullptr);
            perror(line);
            _exit(127);
        }
        int status;
        waitpid(child, &status, 0);
        printf("exit code %d\ntiny> ", WEXITSTATUS(status));
        fflush(stdout);
    }
    printf("\n");
    return 0;
}
```

Run `make tiny` and `./tiny`, and type a command of one word at each prompt. Ctrl+D ends it:

```output
tiny> date
Thu Dec 31 08:03:36 AM +04 2026
exit code 0
tiny> false
exit code 1
tiny> nothing
nothing: No such file or directory
exit code 127
tiny>
```

`strcspn` finds the `\n` that `fgets` kept, and the line is cut there. The child becomes the program you typed. The two lines after `execlp` run only if it failed: then the child is still a copy of the shell, so it must say why and end at once. `_exit` ends a process without emptying the copied buffers a second time, and 127 is the code bash uses for a command it cannot find. Meanwhile the parent sleeps in `waitpid`, which is why the prompt comes back only when the command is done.

## deeper
A pipe is built from the same parts. Here is `sort trip.txt | head -n 1` by hand, as `pipe.c`:

```c
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void)
{
    int ends[2];
    if (pipe(ends) != 0) {
        perror("pipe");
        return 1;
    }
    pid_t writer = fork();
    if (writer == 0) {
        dup2(ends[1], 1);
        close(ends[0]);
        close(ends[1]);
        execlp("sort", "sort", "trip.txt", nullptr);
        perror("sort");
        _exit(127);
    }
    pid_t reader = fork();
    if (reader == 0) {
        dup2(ends[0], 0);
        close(ends[0]);
        close(ends[1]);
        execlp("head", "head", "-n", "1", nullptr);
        perror("head");
        _exit(127);
    }
    close(ends[0]);
    close(ends[1]);
    waitpid(writer, nullptr, 0);
    waitpid(reader, nullptr, 0);
    return 0;
}
```

With `trip.txt` from the lesson on files in the folder, `make pipe` and `./pipe` print `Kobe 1`, as the real pipe does.

```picture
 1. pipe(ends)      the parent holds 3 = read end, 4 = write end

 2. fork, twice     each child holds copies of 3 and 4

 3. dup2, close     first child              second child
                    1 --> pipe (as 4 did)    0 <-- pipe (as 3 did)
                    3 and 4 closed           3 and 4 closed

 4. exec            sort trip.txt  =======>  head -n 1

 5. the parent closes its own 3 and 4, and waits for both
```

This is the picture from the lesson on pipes and redirects, now with the steps that draw it. `sort` writes to place 1 and `head` reads place 0, and neither contains a line of code about pipes. The descriptors were set before `exec`, and `exec` keeps them.

The closing is not tidiness. A reader is told "end of input" only when no process holds a write end any more. After the two forks, three processes hold one. If the parent kept its copy, a reader that reads to the end would wait for ever.

A redirect is the same move with a file: the child opens the file, points place 1 at it with `dup2`, and execs. This also explains why `cd` cannot be a program. A child that changed its folder would change only itself and then end; the shell would stay where it was. So `cd` is a builtin: code that bash runs in its own process.

Every program running on this PC was started this way. The first process started the services with it, your terminal started bash with it, and bash does it for each command you type.

`fork` sounds costly and is not. The kernel copies no memory at the start: both processes share the same pages, and a page is copied only when one of them writes to it.

## exercise
Work in `~/code/c` with `tiny` and `pipe.c` from the lesson.

1. Predict first: in `./tiny`, what happens when you type `cd`, and why? Then, back in bash, run `type -a cd`, which lists everything bash knows under that name, and `type date`.
2. Write `into.c`, which does `ls trip.txt nothing.txt > out.txt` by hand. Fork. In the child, open the file with `int file = open("out.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);` (`open` comes from `<fcntl.h>`; it is the call under `fopen` and gives a descriptor, or -1). Point place 1 at it, close `file`, and exec `ls` with its two arguments. In the parent, wait and print the exit code. Before you run it, predict: what appears on the screen, and what is in `out.txt`?
3. Change one thing and predict again. Copy `pipe.c` to `hang.c`. Make the reader `wc -l` with `execlp("wc", "wc", "-l", nullptr);`, and delete the two `close` lines of the parent, the ones just before the first `waitpid`. Build and run. What happens, and which process is to blame? Ctrl+C ends it.
4. See bash do it. `strace -f` follows children too. Run this, then read `sh.txt`: find the calls of step 1 to 4 of the picture.

```bash
strace -f -o sh.txt -e trace=pipe2,clone,dup2,execve \
    bash -c 'sort trip.txt | head -n 1'
```

```hint
For step 2 the child's lines are: open, check for -1, dup2(file, 1), close(file), execlp("ls", "ls", "trip.txt", "nothing.txt", nullptr), then perror and _exit(127). For step 3, count who still holds a write end of the pipe when sort has finished.
```

```answer
1. tiny prints "cd: No such file or directory" and exit code 127.
   execlp looks for a program named cd in PATH, and there is none.
   type -a cd lists two things: a function, which zoxide adds on
   this PC, and under it "cd is a shell builtin", which the
   function ends up calling. Neither is a file. type date says
   "date is /usr/bin/date". A program could not do cd's job: it
   would change the folder of the child and end.

2. into.c:

   #include <fcntl.h>
   #include <stdio.h>
   #include <sys/wait.h>
   #include <unistd.h>

   int main(void)
   {
       pid_t child = fork();
       if (child < 0) {
           perror("fork");
           return 1;
       }
       if (child == 0) {
           int file = open("out.txt", O_WRONLY | O_CREAT | O_TRUNC,
                           0644);
           if (file < 0) {
               perror("out.txt");
               _exit(1);
           }
           dup2(file, 1);
           close(file);
           execlp("ls", "ls", "trip.txt", "nothing.txt", nullptr);
           perror("ls");
           _exit(127);
       }
       int status;
       waitpid(child, &status, 0);
       printf("exit code %d\n", WEXITSTATUS(status));
       return 0;
   }

   On the screen:
   ls: cannot access 'nothing.txt': No such file or directory
   exit code 2

   out.txt holds one line, trip.txt. Only place 1 was moved; place
   2 still leads to the terminal, so the complaint shows. The
   parent's own printf also reaches the screen: the dup2 happened
   in the child, after the fork, and changed nothing in the parent.

3. Nothing is printed and the program never ends. sort finishes
   and its write end closes, but the parent still holds its copy
   of the write end, so the kernel never tells wc that the input
   is over. wc waits for more, and the parent waits for wc. With
   head -n 1 this stayed hidden: head stops after one line without
   waiting for the end.

4. Each line of sh.txt starts with a process number. Among them:

   pipe2([3, 4], 0)                  = 0
   two lines with clone( ... : the forks
   dup2(4, 1)                        = 1
   dup2(3, 0)                        = 0
   execve("/usr/bin/sort", ["sort", "trip.txt"], ...
   execve("/usr/bin/head", ["head", "-n", "1"], ...

   The C library's fork asks the kernel with a call named clone,
   and pipe with pipe2. The numbers are the ones in the picture:
   3 is the read end, 4 the write end. Lines marked "unfinished"
   and "resumed" are one call that strace had to print in two
   parts, because another process ran in between.
```

## quiz
```quiz
q: On Linux, a C program calls `fork()`. How many processes run the line after it, and how does each one know which it is?
a: Two. `fork` copies the calling process, and both copies continue from the same line. In the child `fork` returned 0; in the parent it returned the child's process number. The code tests that value to send each on its own path.
```

```quiz
q: Why can `cd` not be an ordinary program in `/usr/bin`, the way `ls` is?
a: A shell runs a program in a child process made by fork. A child that changed its current folder would change only its own, and that would be gone when it ended; the shell's folder would be untouched. So `cd` is a builtin, run inside the shell's own process.
```

```quiz
q: A shell runs `ls > out.txt`. The program `ls` contains no code about files named out.txt. At which moment is the redirect done, and by whom?
a: By the shell's child, between fork and exec. It opens out.txt, makes descriptor 1 lead to it with `dup2`, and then execs `ls`. exec keeps the open descriptors, so `ls` writes to place 1 as always and the bytes land in the file.
```

```quiz
q: A C program prints a line with `printf` and then calls `fork()`. Run on a terminal the line shows once; run as `./prog | cat` it shows twice. Why?
a: Into a pipe, stdout is emptied only when full or at exit, so the line was still in the buffer at the fork. The buffer is part of the process's memory and was copied with it, and each process wrote out its own copy when it ended. Calling `fflush(stdout)` before `fork` prevents it.
```

```quiz
q: A C program builds a pipe between two children with `pipe`, `fork` and `dup2`, but the parent does not close its own two pipe descriptors. The reading child never finishes. Why?
a: A reader of a pipe sees the end of input only when every write end is closed. The writing child's end closes when it exits, but the parent still holds a copy, so the kernel keeps the pipe open and the reader waits for bytes that never come.
```

```quiz
q: In C, the line after a call to `execlp` prints an error and ends the process. When does that line run, and why is it needed?
a: Only when exec failed, for example because the program was not found. A successful exec replaces the code, so nothing after it exists any more. On failure the child is still a copy of the parent's program and would carry on running the parent's code, so it must stop.
```

## mistakes
- Forgetting that both processes run what follows `fork`. Code not guarded by `if (child == 0)` runs twice. Give the child its own block, and end that block with an exec or an exit.
- Letting the child run on after a failed `exec`. In `tiny`, a mistyped command would leave a second shell reading the same keyboard. Always follow `exec` with a complaint and `_exit`.
- Leaving pipe ends open. A write end kept by any process, the parent included, holds back "end of input" for the reader. After `dup2`, close every pipe descriptor you no longer need, in every process.
- Not waiting for the child. The parent runs on while the child still writes, and the prompt and the output mix. An ended child also stays in the process table until its parent has collected its exit code.

## recap
- Starting a program takes three calls: `fork` copies the process, `exec` replaces the program in the copy, and `wait` gives the parent the exit code.
- The child differs from the parent by `fork`'s return value, 0, and from then on has its own memory.
- Between `fork` and `exec` the child sets up its descriptors with `open`, `pipe`, `dup2` and `close`; `exec` keeps them. That is all a redirect or a pipe is.
- A pipe's reader gets "end of input" only when every copy of the write end is closed.
- What must change the shell itself, such as `cd`, cannot be a child process and is a builtin.

## next
Next, back to building: a small program whose settings are C code in a header, compiled into it.
