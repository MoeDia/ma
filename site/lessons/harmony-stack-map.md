---
id: harmony-stack-map
title: Harmony, one map of the whole stack
part: projects
order: 10
minutes: 24
needs: [rust-small-tool]
---
## idea
You learnt the tracks one at a time: the system, Bash, Python, Lua, SQL, the web, C and Rust. Taken that way they look like eight subjects. The problem is that nothing you do on this PC uses only one of them. One line typed in a terminal passes through code written in four languages before a letter shows. When something breaks, you first have to know where it sits.

```term stack
the software stack: the layers that stand on each other, from the hardware up to your data. It is not the call stack of a C program, which is a piece of one process's memory.
```

Read the layers from the bottom.

- **Hardware**: the processor, the memory, the disk, the keyboard, the graphics card.
- **The kernel**: the only code with full rights. It keeps the processes, the files, the pipes, the sockets and the memory, and its drivers speak to the hardware.
- **System calls**: the only door between a program and the kernel.
- **libc**: the C library, one file that nearly every program maps into its memory. It wraps the door in functions such as `printf`, `fopen` and `malloc`.
- **Programs in machine code**: built from C or Rust by a compiler. Sway, foot, bash, `python3`, `lua`, Neovim, the PostgreSQL server, Firefox and `rg` are all of this kind, and so is every program you built with `gcc` or `cargo`.
- **Text that a program reads**: a `.py` file is read by `python3`, a `.sh` file by bash, a `.lua` file by `lua` or by the Lua inside Neovim, an SQL statement by the PostgreSQL server, and HTML, CSS and JavaScript by Firefox.
- **Data**: files, JSON, tables. Programs hand it to each other.

Two rules hold the map together.

Going down, each layer asks only the one below it. Your Python line asks `python3`. `python3` calls libc. libc makes a system call. The kernel drives the hardware. No layer can skip the door.

Going across, two programs never touch each other. Each process has its own memory, so they pass bytes through something the kernel keeps: a file, a pipe or a socket. That is why a Bash script, a Python program and a C program can work together, and why a Python program can ask a database written in C for rows.

So the map has only two kinds of line: a call that goes down, and bytes that go across through the kernel. Every track of the course is a place on it.

## example
One Python line, and the layers it goes through. `python3 -c` runs the text you give it. strace writes the system calls into `map.txt`:

```bash
mkdir -p ~/code/harmony && cd ~/code/harmony
strace -o map.txt -e trace=execve,openat,read,write \
    python3 -c 'print(2 + 3)'
wc -l < map.txt
grep -n 'execve\|libc.so\|write' map.txt | cut -c 1-64
```

```output
5
65
1:execve("/usr/bin/python3", ["python3", "-c", "print(2 + 3)"], 0
5:openat(AT_FDCWD, "/usr/lib/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
64:write(1, "5\n", 2)                      = 2
```

Three lines, three layers. Line 1 is bash's child asking the kernel to become the program `/usr/bin/python3`: machine code, built from C. Line 5 is the loader opening libc for it. Line 64 is the end of your `print`: Python worked out 5 in its own memory, handed two bytes to libc, and libc went through the door. The other 62 lines are `python3` finding and reading its own files before your text runs. The count may differ a little on your PC.

Who started bash, and who started that? Climb from your shell to the first process. `$$` is the shell's own PID:

```bash
p=$$
while [ "$p" -ne 0 ]; do
    ps -o pid=,user=,comm= -p $p
    p=$(ps -o ppid= -p $p)
done
```

```output
 1482 you      bash
 1480 you      foot
 1479 you      sh
  854 you      sway
  737 root     login
  734 root     runsv
  717 root     runsvdir
    1 root     runit
```

This is the map in time: each line was started by the one under it, with fork and exec, when the PC started and you were logged in. Your PIDs differ. Every name on the list is a program in machine code.

Now the case that surprises. Ask where the terminal's two programs keep their ends. `$PPID` is the PID of the shell's parent, foot:

```bash
ls -l /proc/$$/fd | grep -o '[0-9]* -> .*'
ls -l /proc/$PPID/fd | grep -o '[0-9]* -> .*' | grep 'ptmx\|socket'
```

```output
0 -> /dev/pts/0
1 -> /dev/pts/0
2 -> /dev/pts/0
255 -> /dev/pts/0
4 -> socket:[17088]
6 -> /dev/ptmx
```

bash holds no keyboard and no screen. Its three places lead to `/dev/pts/0`, and so does 255, a spare copy bash keeps for itself. foot holds `/dev/ptmx` and a socket. The window you type into is two programs side by side, joined through the kernel like any other two.

## deeper
```term pseudo-terminal
a two-way channel kept by the kernel, with two ends. The terminal program holds one end, `/dev/ptmx`. The programs in its window hold the other, a file such as `/dev/pts/0`. What is written at one end is read at the other.
```

With that, the whole journey of `print(2 + 3)` can be drawn. The socket foot holds is the Wayland socket to Sway.

```picture
 you press 5
   keyboard -> kernel driver -> Sway -> Wayland socket -> foot
   foot writes "5" to /dev/ptmx -> kernel -> /dev/pts/0 -> bash
   bash read it from place 0, and writes it back to be shown

 you press Enter
   bash:     fork, then exec /usr/bin/python3   (system calls)
   python3:  reads your text, works out 5       (no system call)
             write(1, "5\n", 2) through libc    (system call)
   kernel:   /dev/pts/0 -> /dev/ptmx -> foot
   foot:     draws the letter into its buffer
             buffer -> Wayland socket -> Sway -> kernel -> screen
```

Every arrow that crosses between two programs goes through the kernel: a driver, a socket, a pseudo-terminal. Every step inside one program is a call going down. These are the two lines of the map, and nothing else is in the drawing.

The tracks sit on it like this. The system part was the kernel's side and the programs that runit starts. C taught the door, libc and how machine code is made. Rust makes the same kind of file with other rules for memory. Python, Lua and Bash are text for three programs written in C. SQL is text sent across a socket to a fourth. The web is text for a fifth, Firefox, which holds a small stack of its own: an engine that runs JavaScript, and under it Firefox's own code, which makes the system calls.

The simple story has limits. The layers are a habit, not a wall, except at the door. A C program can go round the streams of libc and call the thin `write` itself, as `direct.c` did, and with a few lines of assembly it can leave libc out altogether. A program in machine code may hold an interpreter inside it: Neovim holds Lua, Firefox holds JavaScript. And "one layer asks the one below" hides how deep a layer can be: `print` runs thousands of instructions of `python3` before the one `write`.

## exercise
Work in `~/code/harmony`. Each step asks for a guess before the run.

1. `ldd` lists the libraries a program maps at its start. Predict: which of `/usr/bin/bash`, `/usr/bin/lua`, `/usr/bin/nvim`, `/usr/bin/rg` and `/usr/bin/psql` name `libc.so.6`? `rg` is built from Rust. Check each with `ldd /usr/bin/bash | grep libc.so` and so on.
2. Predict what `ldd /usr/bin/ldd` says. Then run it, and `head -n 1 /usr/bin/ldd`.
3. Make `map.sh` with one line, `echo hello | wc -c`, and no shebang. Predict how many `execve` calls `strace -f -o sh.txt -e trace=execve bash map.sh` records, then count them with `grep -c execve sh.txt` and read them.
4. Change one thing and predict again: make the line `/usr/bin/echo hello | wc -c`. How many now?
5. Write `stack.txt` in Neovim: the seven layers, bottom first, one to a line, each with one thing of this PC that lives there. Print it on one line with `paste -sd ' ' stack.txt`.

```hint
For step 2, ldd reads machine code. What do the first two bytes of
a file tell the kernel? For step 3, count the programs that have
to be started, and remember which words bash runs by itself:
type echo tells you.
```

```answer
1. All five. Each prints a line like
       libc.so.6 => /usr/lib/libc.so.6 (0x00007fac2b1c5000)
   The language a program was written in does not show at this
   layer. A Rust program reaches the kernel through libc as a C
   program does. The long number changes from run to run.

2. ldd /usr/bin/ldd
       not a dynamic executable
   head -n 1 /usr/bin/ldd
   #!/bin/bash

   ldd is itself text for bash, one layer up. It has no libraries
   of its own; bash has.

3. Two:

   3185 execve("/usr/bin/bash", ["bash", "map.sh"], 0x7ffe... ) = 0
   3187 execve("/usr/bin/wc", ["wc", "-c"], 0x556f... ) = 0

   The first is strace starting bash, which reads the file. The
   second is wc. There is none for echo, because echo is a
   builtin: bash forks a copy of itself for the left side of the
   pipe, and that copy writes the bytes with its own write call.
   The screen shows 6.

4. Three. /usr/bin/echo is a program on the disk, so the left
   side of the pipe now needs an execve too.

5. One good stack.txt:

   hardware: the keyboard
   kernel: /boot/vmlinuz-6.18.68_1
   system calls: write
   libc: /usr/lib/libc.so.6
   machine code: /usr/bin/python3
   text for a program: map.sh
   data: map.txt

   paste joins the seven lines into one.
```

## quiz
```quiz
q: On Linux, a Python program, a Rust program and a Bash script each print a line. What do the three have in common at the moment the line leaves the process?
a: Each ends in the same system call, `write` to place 1, made through libc. `python3` and bash are programs in machine code that make the call for the text they read; the Rust program makes it itself. The kernel sees only a descriptor and bytes, never the language.
```

```quiz
q: Two programs run on one PC, a Bash script and a Python program. Why can neither read the other's variables, and how do they pass data all the same?
a: Each process has its own memory, and the processor refuses a program any memory that is not its own. They pass bytes through something the kernel keeps for both: a file, a pipe or a socket.
```

```quiz
q: In a terminal window on Sway, bash's places 0, 1 and 2 point at `/dev/pts/0`, not at a keyboard or a screen. What is at the other end, and how does a typed key get to bash?
a: The other end is held by the terminal program, foot, as `/dev/ptmx`: the two are the ends of a pseudo-terminal kept by the kernel. The key goes from the keyboard to the kernel, to Sway, over the Wayland socket to foot, and foot writes it into its end. bash reads it from place 0.
```

```quiz
q: `ldd /usr/bin/python3` lists libc, but `ldd` on a file `tally.py` says "not a dynamic executable". What does that say about where each sits in the software stack?
a: `python3` is machine code, loaded by the kernel, and it maps libc to reach the system calls. `tally.py` is text one layer higher: it is never loaded as a program. `python3` reads it, and every system call made for it is made by `python3`.
```

```quiz
q: A bash script holds the line `echo hello | wc -c`. Run under `strace -f`, it shows an `execve` for `wc` but none for `echo`. Why?
a: `echo` is a builtin of bash, so no program has to be started for it. bash forks a copy of itself for the left side of the pipe, and that copy writes the bytes. `wc` is a file on the disk, so its side of the pipe needs `execve`.
```

```quiz
q: A page in Firefox runs JavaScript that saves a note. Place the JavaScript, Firefox and the kernel on the software stack: who makes the system call?
a: The JavaScript is text that Firefox reads, so it sits above Firefox. Firefox is a program in machine code, and it makes the system calls through libc. The kernel does the writing. The page's code can only ask Firefox, as a Python line can only ask `python3`.
```

## mistakes
- Looking for a fault in the wrong layer. A script that prints nothing may be fine while its output went to a file: check where place 1 leads before reading the code.
- Thinking a pipe or a terminal is something bash does. bash only asks. The kernel makes and keeps the pipe and the pseudo-terminal, which is why they work the same for programs in any language.
- Calling `hello.py` a program in the sense that `wc` is one. The process is `python3`; the file is its input. That is why `ps` shows `python3` and why the script needs `python3` installed.
- Expecting a Rust or Python program to reach the kernel by a way of its own. Both end in libc and the same system calls; `ldd` and `strace` show it.
- Mixing up the software stack with the call stack. The first is this map. The second is the memory where one process keeps the frames of its running functions.

## recap
- The stack is hardware, kernel, system calls, libc, programs in machine code, text that those programs read, and data.
- A request goes down one layer at a time and always leaves the program through a system call.
- Programs stand side by side and never share memory: bytes cross between them through files, pipes, sockets and pseudo-terminals, all kept by the kernel.
- C and Rust make the machine code; Python, Bash, Lua, SQL and the web's three languages are text for a program that is machine code.
- A terminal window is foot and bash joined by a pseudo-terminal, and foot and Sway joined by a socket.

## next
Next, one small program written in five languages, measured: how many system calls each makes, how long each takes to start and to work, and how large each is.
