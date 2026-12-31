---
id: harmony-same-program
title: Harmony, one program in five languages
part: projects
order: 20
minutes: 28
needs: [harmony-stack-map]
---
## idea
The map says that every language ends in the same system calls. If that were the whole story, the choice of language would not matter. It does matter, and the problem of this lesson is to see where: what does each language do between your text and the door?

You can measure that with tools you already have. `strace` counts the trips through the door. `time` gives the seconds, split into `user`, the program's own work, and `sys`, the kernel's work for it. `ls -l` gives the size of a file. So write one program five times and measure each.

The five differ in who does the work, and when.

- **C and Rust** are translated once, before the run, by `gcc` and `rustc`. What starts is machine code that does only what you wrote.
- **Python, Lua and Bash** are text. What starts is `python3`, `lua` or `bash`, and that program reads your file and acts it out. Each of the three does this differently, and it shows.

```term start-up cost
the work a program does before the first line of your code runs: the loader maps its libraries, and an interpreter also prepares itself and reads your file. It is paid again on every run.
```

```term cost per step
the work one small step of your code takes while it runs, such as one addition or one round of a loop. It is paid once for every round.
```

These two costs are separate, and a language can be good at one and poor at the other. A program that prints one line and ends is all start-up. A loop of three million rounds is all steps. So the lesson measures two programs: `hi`, which prints two letters, and `sum`, which adds three million small numbers.

One rule to predict with: work that is decided before the run costs nothing during the run. The compiler knows that `total` is a 64-bit number and puts it in a register. An interpreter finds out what `total` is each time it meets the name.

## example
In `~/code/harmony`, make the five spellings of `hi`. `hi.c`:

```c
#include <stdio.h>

int main(void)
{
    puts("hi");
    return 0;
}
```

`hi.rs`:

```rust
fn main() {
    println!("hi");
}
```

`hi.py` and `hi.lua` both hold the one line `print("hi")`, and `hi.sh` holds `echo hi`. Build the two that need it, optimised, without the checkers:

```bash
cd ~/code/harmony
gcc -std=c23 -Wall -Wextra -Werror -O2 -o hi_c hi.c
rustc -O -o hi_rs hi.rs
```

Now trace all five with one script, `calls.sh`. `$cmd` stands without quotes on purpose, so that bash splits `lua hi.lua` into a command and its argument:

```bash
#!/usr/bin/env bash
for cmd in ./hi_c ./hi_rs "lua hi.lua" "bash hi.sh" "python3 hi.py"; do
    strace -o trace.txt $cmd > /dev/null
    echo "$(wc -l < trace.txt) lines: $cmd"
    grep 'write(1' trace.txt
done
```

```output
37 lines: ./hi_c
write(1, "hi\n", 3)                     = 3
63 lines: ./hi_rs
write(1, "hi\n", 3)                     = 3
72 lines: lua hi.lua
write(1, "hi\n", 3)                     = 3
161 lines: bash hi.sh
write(1, "hi\n", 3)                     = 3
349 lines: python3 hi.py
write(1, "hi\n", 3)                     = 3
```

The line that does the job is the same five times, letter for letter. The kernel cannot tell the five apart by it. Everything else is start-up: 36 lines for C and 348 for Python. The counts differ a little from PC to PC.

Time the start-up. One run is too short to measure, so `start.sh` runs each a hundred times. The round brackets make the whole loop one command for `time` to measure:

```bash
#!/usr/bin/env bash
for cmd in ./hi_c ./hi_rs "lua hi.lua" "bash hi.sh" "python3 hi.py"; do
    echo "100 times: $cmd"
    time (for n in {1..100}; do $cmd; done > /dev/null)
done
```

Here each label is put beside its `real` line, from the PC this was written on. Your times will differ; the order should not:

```output
100 times: ./hi_c          real    0m0.015s
100 times: ./hi_rs         real    0m0.020s
100 times: lua hi.lua      real    0m0.035s
100 times: bash hi.sh      real    0m0.089s
100 times: python3 hi.py   real    0m0.608s
```

One start of `python3` costs about 6 thousandths of a second here, forty times a start of the C program. You would never notice it once. A script that starts `python3` a thousand times in a loop spends six seconds on start-up alone.

Now the case that surprises. The second program adds up `i % 7` for `i` from 1 to 3 000 000. In Bash, as `sum.sh`:

```bash
total=0
i=1
while [ "$i" -le 3000000 ]; do
    total=$((total + i % 7))
    i=$((i + 1))
done
echo "$total"
```

```bash
time bash sum.sh
strace -c -o count.txt bash sum.sh
tail -n 1 count.txt
```

```output
8999997

real    0m6.132s
user    0m6.122s
sys     0m0.001s
8999997
100.00    0.000000           0       158        18 total
```

Six seconds, and 158 system calls: about as many as `hi.sh` made. Three million rounds did not go through the door once. All the time is `user`. A slow program is not always one that asks the kernel a lot; this one is slow entirely inside bash.

## deeper
The exercise builds `sum` in the other four languages. These are all the numbers from the PC this was written on:

```picture
           hi: lines   100 starts   sum: 3 million   file you run
           of strace                rounds
 C             37       0.015 s        0.002 s       20 352 bytes
 Rust          63       0.020 s        0.002 s      445 512 bytes
 Lua           72       0.035 s        0.011 s       12 bytes of text
 Bash         161       0.089 s        6.1 s          8 bytes of text
 Python       349       0.608 s        0.15 s        12 bytes of text
```

Each column has its own reason.

**Lines of strace.** C's 37 are the loader mapping libc. Rust adds its own preparation: places to handle signals and a guard for the stack, so that an overflow ends in a clear message. `lua` opens six files, one of them yours. `bash` reads tables for the character set and looks for its messages in your language. `python3` makes 27 `openat` calls: its own large library, the same tables, the folders of its modules, and the first modules written in Python, which it loads before your first line.

**Round of the loop.** In C and Rust one round is a few instructions on registers, as the lesson on assembly showed. Python runs bytecode: for each small step it looks at what kind of value `total` is, finds the addition for that kind, and makes a new object for the answer. Lua also runs bytecode, but its numbers are plain values, not objects on the heap, so a round is short. Bash has no bytecode and no numbers. Its variables are text: each round turns `"8999990"` into a number, adds, and turns the answer back into text.

**Size.** The Rust file is twenty times the C file because Rust's standard library is copied into every executable, while C's stays in the shared `libc.so.6`. The three texts are tiny, but they cannot run without their program: `lua` is 285 thousand bytes, `bash` 1.5 million, and `python3` loads a library of 5.8 million.

This is the buffer of the lesson on system calls seen from further away. There a million trips through the door were the cost. Here it is a million trips through an interpreter.

Where the simple story ends: the order in the table belongs to this loop, not to the languages for ever. A Python program that spends its time inside `sorted` or `json.load` is running C, because those are built into `python3` as machine code. And a Bash script that spends its time inside `sort` and `grep` is running C too. A language is slow only for the work done in it.

## exercise
Work in `~/code/harmony`. Each step asks for a guess before the run.

1. Write `sum.c`, `sum.rs`, `sum.py` and `sum.lua`: the same sum as `sum.sh`, printing 8999997. Use `long` in C and `i64` in Rust for the total. In Lua a counting loop is `for i = 1, 3000000 do ... end`. Build the C and Rust ones as you built `hi_c` and `hi_rs`.
2. Predict the order of the four from fastest to slowest, then `time` each one.
3. Predict the number in the last line of `strace -c -o count.txt python3 sum.py`, knowing that tracing `hi.py` gave 349 lines. Look with `tail -n 1 count.txt`.
4. Change one thing and predict again: in `sum.rs` make the limit `300_000_000`, build it once with `rustc -O -o big sum.rs` and once with `rustc -o big_plain sum.rs`. How do the two times compare, and which earlier lesson named the reason?
5. From your numbers, work out how long `sum.py` would take for 300 million rounds, without running it.

```hint
For step 1, C's loop is for (long i = 1; i <= 3000000; i++), and
Rust's is for i in 1..=3_000_000. For step 3, ask whether adding
numbers needs the kernel. For step 4, rustc without -O leaves a
test in after every addition.
```

```answer
1. sum.c:

   #include <stdio.h>

   int main(void)
   {
       long total = 0;
       for (long i = 1; i <= 3000000; i++) {
           total += i % 7;
       }
       printf("%ld\n", total);
       return 0;
   }

   sum.rs:

   fn main() {
       let mut total: i64 = 0;
       for i in 1..=3_000_000 {
           total += i % 7;
       }
       println!("{total}");
   }

   sum.py:

   total = 0
   for i in range(1, 3_000_001):
       total += i % 7
   print(total)

   sum.lua:

   local total = 0
   for i = 1, 3000000 do
       total = total + i % 7
   end
   print(total)

   gcc -std=c23 -Wall -Wextra -Werror -O2 -o sum_c sum.c
   rustc -O -o sum_rs sum.rs

2. On the PC this was written on, the real lines were:

   ./sum_c          0m0.002s
   ./sum_rs         0m0.002s
   lua sum.lua      0m0.011s
   python3 sum.py   0m0.152s

   C and Rust cannot be told apart: both are too short for time
   to measure well. Lua is a few times slower, Python about a
   hundred times, and Bash, at 6 seconds, some thousands of times.

3. About 348, the same as for hi.py. The loop works on Python's
   own memory and never asks the kernel for anything. All the
   calls are start-up and the one write.

4. big:        real 0m0.154s
   big_plain:  real 0m0.584s

   About four times slower. Without -O, rustc keeps every value
   in memory and tests each addition for overflow, as the lesson
   on the first Rust program said. It is the difference between
   cargo build and cargo build --release.

5. A hundred times the rounds takes a hundred times as long:
   about 15 seconds for Python on this PC, against 0.15 seconds
   for the optimised Rust. Start-up no longer counts at that
   size; the cost per step is everything.
```

## quiz
```quiz
q: A C program, a Python script and a Bash script each print the two letters hi. Under strace the C program shows about 37 lines and the Python script about 350, yet one line is the same in all three. Which line, and what are the others?
a: `write(1, "hi\n", 3) = 3` is the same: the one request that does the job. The others are start-up. For C that is the loader mapping libc. `python3` also opens and reads dozens of its own library files and then the script before the first line of it runs.
```

```quiz
q: A Bash loop that adds numbers three million times runs for six seconds, yet `strace -c` counts no more system calls than for a script that prints one word. Where does the time go?
a: Into bash itself, in user space. Each round bash reads the text of its variables, turns it into numbers, adds, and turns the result back into text. None of that needs the kernel, so `time` shows it all as `user` and almost nothing as `sys`.
```

```quiz
q: Why does one round of a loop that adds two numbers take about a hundred times longer in Python than in C built with `-O2`?
a: The C compiler decided before the run that the values are 64-bit numbers and keeps them in registers, so a round is a few instructions. Python decides during the run: each step of bytecode checks what kind of value it has, finds the right addition, and makes a new object for the result.
```

```quiz
q: A Rust program that prints one line is about 445 000 bytes on the disk, and the same program in C is about 20 000. Both use libc. Why the difference?
a: Rust's standard library is copied into every executable it builds, while a C program only records the names it needs from the shared file `libc.so.6`, which is mapped at start. The C file is small because most of its code is in a file that every program shares.
```

```quiz
q: A script calls `python3 tool.py` once for each of 2000 files, and each call does very little work. It takes 12 seconds. What is the time spent on, and how would you cut it?
a: On start-up: each start of `python3` costs several thousandths of a second for loading its libraries and reading the script, paid 2000 times. Start `python3` once and loop over the files inside the script, so the start-up is paid once.
```

```quiz
q: A Python program spends nearly all its time in one call, `sorted(lines)`, on a million lines. Would rewriting the program in C make it a hundred times faster, as it would for a loop written in Python?
a: No. `sorted` is built into `python3` as machine code written in C, so the sorting already runs at C's speed. Python is slow only for the steps Python itself acts out. A rewrite gains little where the time is spent inside such built-in functions.
```

## mistakes
- Timing a program under strace. The tracing takes most of the time. Count with `strace -c`, time with `time`, in separate runs.
- Measuring the plain build. `gcc` without `-O2` and `rustc` without `-O` make slow code with tests left in, and the comparison says nothing about the language.
- Reading one short `time` as a fact. Under a hundredth of a second the number is mostly noise. Run the thing a hundred times, or make the job bigger.
- Concluding that Bash is slow at everything. Its loop is slow; starting `sort` on a million lines is not, because the work is then done in `sort`.
- Quoting `"$cmd"` in the measuring loop. bash then looks for one program whose name is `lua hi.lua`, with the space in it, and finds none. Here the splitting is wanted.

## recap
- All five languages end in the same `write` call; they differ in the work done before it and around it.
- Start-up cost is paid once a run: a few dozen system calls for C, a few hundred for Python.
- Cost per step is paid every round: a few instructions in C and Rust, an interpreter's work in Lua and Python, text handling in Bash.
- Slow does not have to mean system calls: a loop can spend all its time in user space, and `time` shows which.
- A language is slow only for the work done in it; built-in functions and the programs a script starts run as machine code.

## next
Next, data between programs: the same list handed over through a pipe, a file, JSON, a socket and a database, and what each way keeps and costs.
