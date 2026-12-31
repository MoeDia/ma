---
id: c-assembly
title: What the processor is told: a look at assembly
part: programming
order: 1262
minutes: 28
needs: [c-compile-link]
---
## idea
Step 2 of the build turns your C into assembly. So far that step was a closed box. Opening it answers three questions the C text cannot: why C is fast, what a crash really is, and how a function knows where to go back to.

The processor knows nothing of variables, types, loops or functions. It has a few storage places of its own, and it runs one small instruction after another.

```term register
a storage place inside the processor itself, 8 bytes wide. x86-64 has sixteen general ones, with names such as `rax`, `rdi`, `rsi` and `rsp`. Using one needs no trip to memory. `eax` is the lower 4 bytes of `rax`: the size of an `int`.
```

```term instruction
one step the processor can do: copy a value, add, compare, jump. In memory it is a few bytes of machine code.
```

```term assembly
machine code written as text, one instruction on a line, so that people can read it.
```

Four rules are enough to read a line. The source is on the left and the destination on the right: `mov %edi,%eax` copies `edi` into `eax`. A `%` marks a register. A `$` marks a plain number: `$0x28` is 40, written in base 16. Brackets mean memory: `(%rax)` is the bytes at the address held in `rax`, and `-0x4(%rbp)` is the bytes 4 below the address in `rbp`.

Two registers have fixed jobs.

```term instruction pointer
the register `rip`. It holds the address of the next instruction. Every instruction moves it on, and a jump writes a new address into it.
```

```term stack pointer
the register `rsp`. It holds the address of the top of the stack. `push` puts a value there and `pop` takes one off.
```

A function call is built from these parts. By an agreement all programs on Linux keep, the caller puts the first arguments in `rdi`, `rsi`, `rdx`, `rcx`, `r8` and `r9` (for an `int`, their lower halves: `edi`, `esi`, `edx`), and the result comes back in `rax`. `call` pushes the address of the instruction after itself onto the stack and jumps to the function. `ret` pops that address back into `rip`.

You will read assembly here, not write it.

## example
In `~/code/c`, make `add.c`, a function small enough to read whole:

```c
int add(int a, int b)
{
    int sum = a + b;
    return sum;
}

int main(void)
{
    return add(40, 2);
}
```

Build an object file with no checkers, and ask `objdump` to turn its machine code back into text. `-d` means disassemble:

```bash
gcc -std=c23 -c add.c
objdump -d add.o
```

```output
0000000000000000 <add>:
   0:   55                      push   %rbp
   1:   48 89 e5                mov    %rsp,%rbp
   4:   89 7d ec                mov    %edi,-0x14(%rbp)
   7:   89 75 e8                mov    %esi,-0x18(%rbp)
   a:   8b 55 ec                mov    -0x14(%rbp),%edx
   d:   8b 45 e8                mov    -0x18(%rbp),%eax
  10:   01 d0                   add    %edx,%eax
  12:   89 45 fc                mov    %eax,-0x4(%rbp)
  15:   8b 45 fc                mov    -0x4(%rbp),%eax
  18:   5d                      pop    %rbp
  19:   c3                      ret

000000000000001a <main>:
  1a:   55                      push   %rbp
  1b:   48 89 e5                mov    %rsp,%rbp
  1e:   be 02 00 00 00          mov    $0x2,%esi
  23:   bf 28 00 00 00          mov    $0x28,%edi
  28:   e8 00 00 00 00          call   2d <main+0x13>
  2d:   5d                      pop    %rbp
  2e:   c3                      ret
```

objdump prints a few header lines first, left out here. Each line has three parts: the instruction's place in the file, its bytes, and the same bytes as text. Read `main` first. It puts 2 in `esi` and 40 in `edi`, the second and first argument, then calls. Its result is whatever `add` left in `eax`, so `main` adds nothing more before `ret`.

In `add`, the first two lines set up the frame: the old `rbp` is saved on the stack, and `rbp` now marks this call's place. The next two copy the arguments from their registers into memory below `rbp`: `a` at `-0x14`, `b` at `-0x18`. Then both are loaded back, added, and the sum is stored at `-0x4`: that is `sum`. It is loaded once more into `eax`, the old `rbp` is restored, and `ret` goes back.

Eleven instructions for one addition. Without optimisation gcc gives every variable a place in memory and moves values through it, step for step as you wrote them. Now ask for optimised code with `-O2`:

```bash
gcc -std=c23 -O2 -c add.c
objdump -d add.o
```

```output
0000000000000000 <add>:
   0:   8d 04 37                lea    (%rdi,%rsi,1),%eax
   3:   c3                      ret

0000000000000000 <main>:
   0:   b8 2a 00 00 00          mov    $0x2a,%eax
   5:   c3                      ret
```

gcc put `main` in a section of its own, so its count starts at 0 again. `add` is one instruction and a `ret`: `lea` works out `rdi + rsi` and puts it in `eax`. No memory is touched, and `sum` has no place at all. `main` is the surprise: there is no call. The compiler saw that `add(40, 2)` can only be 42, did the sum itself while building, and left `mov $0x2a,%eax`. `0x2a` is 42. Run `gcc -std=c23 -o add add.c`, then `./add` and `echo $?`: the exit code is 42 either way.

## deeper
Here is the stack while the unoptimised `add` runs, built by the instructions you read:

```picture
 higher addresses
 +------------------------------+
 | main's frame                 |
 +------------------------------+
 | return address               |  pushed by call
 +------------------------------+
 | main's rbp, saved            |  pushed by push %rbp
 +------------------------------+  <- rbp points here
 | sum   at -0x4(%rbp)          |
 | a     at -0x14(%rbp)         |
 | b     at -0x18(%rbp)         |
 +------------------------------+
 lower addresses: the stack grows downwards
```

This is the frame from the lesson on the stack and the heap, now with its two hidden entries. When `add` returns, nothing is erased: `rsp` moves back up, and the next call writes over the same bytes. That is why the address of a local variable is worthless after the return.

The return address lies a few bytes above the function's own variables. A write past the end of a local array runs upwards and reaches it, and `ret` then jumps wherever the overwritten bytes say. That is how an out-of-bounds write becomes a security hole. gcc on Void puts a guard value between a function's arrays and its return address and checks it before `ret`; that was the `__stack_chk_fail` hole in the last lesson.

A crash is one instruction that cannot be done. Reading through a null pointer becomes `mov (%rax),%eax` with 0 in `rax`. No memory belongs to the program at address 0, so the processor stops and hands control to the kernel, and the kernel ends the process. bash reports `Segmentation fault`.

Look again at `call` in `add.o`: its bytes are `e8 00 00 00 00`. The zeros are the hole the linker fills. In the linked program, `objdump -d add` shows the same line as `call 1129 <add>` with real bytes in place of the zeros.

Speed follows from all this. Registers cost nothing to reach and memory does, so `-O2` keeps values in registers, drops work whose result nobody reads, and does at build time what it can. Python must decide at every step what a value is before it can add; here that was settled before the program ran.

## exercise
Work in `~/code/c`.

1. Make `calc.c` with two functions and no `main`: `int twice(int n)` returns `n * 2`, and `int answer(void)` returns `6 * 7`. Predict before you look: in the unoptimised code, which register does `twice` take `n` from, and does `answer` contain a multiplication?
2. Run `gcc -std=c23 -c calc.c` and `objdump -d calc.o`, and check both guesses.
3. Change one thing and predict again: add `int add3(int a, int b, int c)` that returns `a + b + c`. Which register holds `c`? Build with `-O2` this time and read `add3`.
4. Make `null.c` and find the instruction that crashes:

```c
#include <stdio.h>

int main(void)
{
    int *p = nullptr;
    printf("%d\n", *p);
    return 0;
}
```

Build it with `gcc -std=c23 -g -o null null.c` and run `./null`, then `echo $?`. Then run `objdump -d null`, find `<main>:`, and name the one instruction that reads through the pointer.

```hint
Arguments come in the order rdi, rsi, rdx, and an int uses the lower half: edi, esi, edx. The compiler may replace your arithmetic by something cheaper that gives the same answer. In null.c, look for brackets around a register: that is a read from memory.
```

```answer
1 and 2. twice takes n from edi, the first argument. Its work is
   add %eax,%eax: the compiler turned n * 2 into n + n. answer holds
   no multiplication at all, only

   mov    $0x2a,%eax

   The compiler worked out 6 * 7 = 42 while building, even without
   -O2. What can be known before the run is not left for the run.

3. c is the third argument, so it arrives in edx. With -O2:

   add    %esi,%edi
   lea    (%rdi,%rdx,1),%eax
   ret

   b is added to a, then lea adds c and puts the result in eax. The
   lines of nop between the functions are padding: instructions that
   do nothing and never run.

4. ./null prints "Segmentation fault", and echo $? prints 139: 128
   plus 11, the number of the signal the kernel ended the process
   with. In main:

   mov    -0x8(%rbp),%rax     load p (it holds 0) into rax
   mov    (%rax),%eax         read 4 bytes at address 0

   The second line is the crash: the brackets mean "the memory at
   this address", and address 0 is not the program's to read. With
   your usual gcc line the checker stops one step earlier and names
   the line of C.
```

## quiz
```quiz
q: On an x86-64 Linux PC, a C function `int add(int a, int b)` is called. Where does the processor find `a` and `b`, and where does the caller find the result?
a: `a` is in the register `edi` and `b` in `esi`, the lower halves of the first two argument registers `rdi` and `rsi`. The result comes back in `eax`, the lower half of `rax`. This is an agreement every program keeps, so code from different files and compilers can call each other.
```

```quiz
q: What do the instructions `call` and `ret` do with the stack, and why does a function need it?
a: `call` pushes the address of the instruction after itself onto the stack and jumps to the function. `ret` pops that address into the instruction pointer. A function can be called from many places, so the saved address is the only record of where to go back.
```

```quiz
q: A C program reads through a null pointer and the shell prints `Segmentation fault`. What happened at the level of the processor and the kernel?
a: An instruction tried to read memory at address 0, which does not belong to the program. The processor could not carry it out and handed control to the kernel, and the kernel ended the process.
```

```quiz
q: A C function contains `return 6 * 7;`. Its machine code holds no multiply instruction. Why not?
a: The compiler knows both numbers while building, so it works out 42 itself and writes one instruction that puts 42 in the result register. Work that can be done before the run is not left for the run.
```

```quiz
q: The same C function is 11 instructions long when built plainly and 2 when built with `-O2`. Where did the other 9 go?
a: The plain build gives every variable a place in memory on the stack and moves each value in and out of it. `-O2` keeps the values in registers, which need no memory access, and drops the frame set-up and every store whose result is never read.
```

```quiz
q: Why is writing past the end of a local array in C more dangerous than getting a wrong value?
a: The function's return address is stored on the stack just above its local variables. A write that runs past the array can replace it, and `ret` then jumps to whatever address those bytes hold, so the program runs code it was never meant to.
```

## mistakes
- Reading `mov %edi,%eax` as "move eax into edi". In the form objdump and gcc print on this PC, the source is on the left and the destination on the right. Nothing is moved, either: it is a copy.
- Expecting the optimised code to follow your lines. With `-O2` a variable may have no place at all and a call may be gone. Read the unoptimised build when you want to find your own lines.
- Building with the checkers and then reading the assembly. AddressSanitizer adds its own instructions around every load and store, and the function you wrote is buried. Use a plain `-c` build for reading.
- Taking the numbers at the left of an object file's listing for real addresses. In a `.o` every function is still counted from 0; the linker gives the final places.
- Thinking a local variable is erased when its function returns. Only `rsp` moves. The bytes stay until the next call writes over them, which is why a kept address seems to work and then fails.

## recap
- The processor runs small instructions that copy, add, compare and jump, on a few registers and on memory. Variables, types and loops exist only in the C text.
- A call is: arguments into `rdi`, `rsi`, `rdx`, then `call` pushes the return address and jumps; the result comes back in `rax` and `ret` pops the address.
- A stack frame is real bytes: the return address, the saved `rbp`, then the function's variables below. Writing past an array can reach the return address.
- A crash is one instruction that touches memory the program does not own. Speed is fewer instructions and fewer trips to memory.
- `objdump -d file.o` shows the instructions of any object file or program; `gcc -S` writes them as a `.s` text file.

## next
Next, make: with several files to compile and link, a Makefile builds only the ones that changed.
