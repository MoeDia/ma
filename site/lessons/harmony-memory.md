---
id: harmony-memory
title: Harmony, memory side by side
part: projects
order: 50
minutes: 30
needs: [harmony-c-abi]
---
## idea
Every program takes memory from the heap while it runs: for a list that grows, a line it read, a struct it builds. The heap is finite, so each block must be given back when nothing needs it any more. Give it back too late and the program grows. Give it back too early and some name still points at memory that now holds something else. The problem is the same in every language: who decides that a block is no longer needed, and when?

You have met four answers without setting them side by side.

- **C: you decide.** `malloc` takes a block and `free` gives it back. Nothing connects the two. A pointer is only an address, and copying it or setting it to `nullptr` frees nothing.
- **Rust: the compiler decides, during the build.** Every value has one owner. Where the owner's scope ends, rustc has already placed the call that frees. Giving the value to another name moves it, and the old name is dead.
- **Python: the program decides while it runs, by counting.**

```term reference count
a number kept inside every Python object: how many names, list slots and other objects point at it right now. Python adds one when a new name is bound to the object and takes one off when a name goes. At zero the object is freed at once.
```

- **Lua: the program decides while it runs, by searching.**

```term garbage collector
a part of a language's runtime that looks for memory the program can no longer reach and frees it. Lua's starts from the names still in use, follows every table they lead to, and frees whatever it did not find. It runs from time to time, not at the moment a name goes.
```

So "freed" has a different meaning of "when" in each. In C it is the line where you wrote `free`. In Rust it is a closing brace known before the run. In Python it is the instant the last name lets go. In Lua it is some later moment.

Each answer has a price. C costs nothing while running and catches no mistake. Rust costs nothing while running and makes you prove ownership to the compiler. Python and Lua never ask you anything, and pay with time and memory for the bookkeeping. This lesson measures that price.

## example
The same four steps in each language: make a value, give it a second name, drop the first name, drop the second. Each program prints `freed` at the moment the value is given back.

In `~/code/harmony`, save `gone.py`. Python calls `__del__` just before it frees an object:

```python
class Stop:
    def __del__(self):
        print("freed")


a = Stop()
b = a
del a
print("one name left")
del b
print("no name left")
```

`gone.lua`. Lua calls the `__gc` function of a table's metatable just before it frees the table, and `collectgarbage()` asks the collector to run now:

```lua
local a = setmetatable({}, { __gc = function() print("freed") end })
local b = a
a = nil
print("one name left")
b = nil
print("no name left")
collectgarbage()
print("collector ran")
```

`gone.rs`. `struct Stop;` is a struct with no fields. `drop(b)` is a function of the standard library that takes `b` by value and does nothing with it, so the value's scope ends there:

```rust
struct Stop;

impl Drop for Stop {
    fn drop(&mut self) {
        println!("freed");
    }
}

fn main() {
    let a = Stop;
    let b = a;
    println!("one name left");
    drop(b);
    println!("no name left");
}
```

```bash
cd ~/code/harmony
python3 gone.py
lua gone.lua
rustc -O -o gone_rs gone.rs && ./gone_rs
```

```output
one name left
freed
no name left
one name left
no name left
freed
collector ran
one name left
freed
no name left
```

Python freed the object on the line `del b`, when its count fell from 1 to 0; `del a` only took the count from 2 to 1. Rust freed it at `drop(b)`: after `let b = a` there was only ever one owner, and `a` could not be used again. Lua is the one that differs. After `b = nil` nothing could reach the table, yet it stayed in memory until the collector ran.

Now C, the case that surprises by doing nothing. Save `gone.c`:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *a = malloc(sizeof(int));
    int *b = a;
    *b = 3;
    a = nullptr;
    printf("one name left\n");
    b = nullptr;
    printf("no name left\n");
    return 0;
}
```

```bash
gcc -std=c23 -Wall -Wextra -Werror -g -o gone_c gone.c
valgrind -q --leak-check=full ./gone_c
```

```output
one name left
no name left
==8514== 4 bytes in 1 blocks are definitely lost in loss record 1 of 1
==8514==    at 0x48487C4: malloc (vg_replace_malloc.c:446)
==8514==    by 0x400115A: main (gone.c:6)
```

Dropping the last name freed nothing. In C a name going away means nothing to the heap: the block is lost. The exact step that frees in Python and in Rust is a leak here. The number between the `==` signs is the PID and differs on every run.

## deeper
```picture
 step              C            Rust          Python       Lua
 make the value    malloc       owner a       count 1      reachable
 second name       two          moved to b,   count 2      reachable
                   addresses    a is dead
 first name goes   nothing      (already      count 1      reachable
                                dead)
 last name goes    nothing:     freed here    count 0:     unreachable,
                   a leak                     freed here   still there
 later             freed only   -             -            collector
                   by free()                               runs: freed

 decided by        you          the compiler  a counter    a search
 decided when      as written   at build      while        from time
                                time          running      to time
```

The bookkeeping costs memory. The exercise builds a list of a million whole numbers in each language and measures the most memory each process held. On the PC this was written on:

```picture
               prints hi     a million numbers    each number costs
 C               1.2 MB           9.1 MB           8 bytes
 Rust            1.9 MB           9.4 MB           8 bytes
 Lua             2.4 MB          18.3 MB          16 bytes
 Python          9.6 MB          48.0 MB          about 38 bytes
```

In C and Rust a number is 8 bytes in a row of 8-byte places. A Lua value is 16 bytes: the number and a mark that says what kind of value it is. A Python list holds 8-byte pointers to objects, and each number is an object of about 30 bytes with its own count and kind.

Counting has a hole. Two objects that point at each other each keep the other's count at 1, even when no name reaches either. Python therefore also has a collector that searches, as Lua's does, only for such circles. Lua's search needs no counts and has no such hole.

Rust's limit is on the other side: one owner fits a tree of values, and a shape where two things must own a third needs extra types that count at run time, as Python does.

At the border of the C ABI all four rules stop. A C function that returns a `malloc`ed block hands over an address, and no counter, collector or owner on the caller's side knows about it. One rule serves in every language: whoever made the block frees it, with a function from the same library.

## exercise
Work in `~/code/harmony`. Each step asks for a guess before the run.

1. Make a circle. Write `cycle.py`: the class `Stop` from `gone.py`, then `a = Stop()`, `b = Stop()`, `a.next = b`, `b.next = a`, `del a`, `del b`, `print("no name left")`, then `gc.collect()` and `print("collector ran")`, with `import gc` at the top. Predict where the two `freed` lines appear.
2. Build a measuring tool in C. `peak.c` forks, runs the program named by its arguments, waits, and asks the kernel for the most memory its child held. The code is in the answer; type it and build it with `gcc -std=c23 -Wall -Wextra -Werror -O2 -o peak peak.c`.
3. Write `million.py` and `million.c`. Each makes a list or block of a million numbers, sets number `i` to `i * 1000`, and prints the count. Use `long` in C, and free the block. Predict the two results of `./peak python3 million.py` and `./peak ./million_c`.
4. The border. The answer holds `shout.c`, a library whose `shout` returns a `malloc`ed copy of a text in capitals, and `shout.py`, which calls it a million times. Build the library with the `gcc -shared -fPIC` line of the last lesson, as `libshout.so`. Predict what `./peak python3 shout.py` shows.
5. Change one thing and predict again: add `lib.shout_free(p)` as the last line inside the loop.

```hint
For step 1, what is each object's count after both del lines?
For step 3, count bytes: a long is 8, and a Python list holds a
pointer of 8 for each number, which is an object of its own.
For step 4, Python frees its own bytes object each round. Who
frees the block that C made?
```

```answer
1. no name left
   freed
   freed
   collector ran

   After both del lines each object still has count 1, held by
   the other's next. Counting alone would keep them for ever.
   gc.collect() runs the collector that searches for circles.

2. peak.c:

   #include <stdio.h>
   #include <sys/resource.h>
   #include <sys/wait.h>
   #include <unistd.h>

   int main(int argc, char *argv[])
   {
       if (argc < 2) {
           fprintf(stderr, "usage: peak program [arguments]\n");
           return 2;
       }
       pid_t child = fork();
       if (child == 0) {
           execvp(argv[1], &argv[1]);
           perror(argv[1]);
           _exit(127);
       }
       waitpid(child, nullptr, 0);
       struct rusage used;
       getrusage(RUSAGE_CHILDREN, &used);
       fprintf(stderr, "%5.1f MB at most: %s\n",
               used.ru_maxrss / 1024.0, argv[argc - 1]);
       return 0;
   }

   It is the fork, exec and wait of the lesson on processes in C.
   getrusage fills a struct with what the kernel counted for the
   children that ended; ru_maxrss is the most memory, in KB.

3. million.py:

   nums = []
   for i in range(1_000_000):
       nums.append(i * 1000)
   print(len(nums))

   million.c:

   #include <stdio.h>
   #include <stdlib.h>

   int main(void)
   {
       long count = 1000000;
       long *nums = malloc(count * sizeof(long));
       if (nums == nullptr) {
           return 1;
       }
       for (long i = 0; i < count; i++) {
           nums[i] = i * 1000;
       }
       printf("%ld\n", count);
       free(nums);
       return 0;
   }

   Built like peak, as million_c. On the PC this was written on:

   1000000
    48.0 MB at most: million.py
   1000000
     9.1 MB at most: ./million_c

   C: 8 MB of numbers on top of the 1.2 MB any small C program
   holds. Python: about 38 MB on top of its 9.6 MB.

4. shout.c:

   #include <ctype.h>
   #include <stdlib.h>
   #include <string.h>

   char *shout(const char *text)
   {
       char *copy = malloc(strlen(text) + 1);
       if (copy == nullptr) {
           return nullptr;
       }
       size_t i = 0;
       for (; text[i] != '\0'; i++) {
           copy[i] = (char)toupper((unsigned char)text[i]);
       }
       copy[i] = '\0';
       return copy;
   }

   void shout_free(char *copy)
   {
       free(copy);
   }

   shout.py:

   import ctypes

   lib = ctypes.CDLL("./libshout.so")
   lib.shout.argtypes = [ctypes.c_char_p]
   lib.shout.restype = ctypes.c_void_p
   lib.shout_free.argtypes = [ctypes.c_void_p]

   for n in range(1_000_000):
       p = lib.shout(b"a stop on the way to the old capital")
       word = ctypes.string_at(p)
   print(word)

   b'A STOP ON THE WAY TO THE OLD CAPITAL'
    56.0 MB at most: shout.py

   A leak of about 46 MB in a Python program. string_at copies
   the bytes at address p into a Python object, and Python frees
   each old copy by its count. The million blocks that C made
   have no count: to Python, p is only a number.

5.  10.4 MB at most: shout.py

   The memory stays flat. The library made each block, and the
   library's own function gave it back.
```

## quiz
```quiz
q: In Python, `a = Stop()` then `b = a` then `del a`. Is the object freed at `del a`? Explain with the mechanism Python uses.
a: No. Every object carries a reference count. `b = a` raised it to 2, and `del a` removes a name and lowers it to 1. The object is freed at the instant the count reaches 0, which happens when `b` goes too.
```

```quiz
q: A Lua program sets the last variable that held a large table to `nil`. Is the table's memory given back at that line, as it would be in Python?
a: Not at that line. Lua keeps no count. Its garbage collector runs from time to time, starts from the names still in use, and frees every table it cannot reach. The table is unreachable at once but is freed only when the collector next runs.
```

```quiz
q: Two Python objects each hold the other in an attribute, and every name for both is deleted. Reference counting alone never frees them. Why, and what does?
a: Each object is still pointed at by the other, so both counts stay at 1 though the program can reach neither. Python has a second mechanism for this, a collector that searches for such circles from time to time, or when `gc.collect()` is called.
```

```quiz
q: In C, `int *a = malloc(sizeof(int));` is followed later by `a = nullptr;` with no `free`. In Rust, a `String` goes out of scope with no call that frees it. One of these leaks. Which, and why not the other?
a: The C one leaks: a pointer is only an address, and changing it tells the heap nothing, so the block is lost. In Rust the compiler knows the value's one owner and has placed the freeing at the end of that owner's scope during the build.
```

```quiz
q: A list of a million whole numbers takes about 8 MB in C and about 38 MB in Python. Where do the extra 30 MB go?
a: In C the numbers lie side by side, 8 bytes each. A Python list holds 8-byte pointers, and each number is a separate object of about 30 bytes, because every object carries its reference count and its kind beside the value.
```

```quiz
q: Python calls a C function through `ctypes` that returns a pointer to a block the C code made with `malloc`. Python frees its own objects without being asked. Why does this block leak unless the program does something, and what should it do?
a: Python's counting covers only Python objects. The pointer arrives as a plain number, and nothing on Python's side knows a block is behind it. The program must hand the pointer back to a freeing function of the same library, because whoever made a block is the one who knows how to free it.
```

## mistakes
- Expecting Lua to free at the line where a name goes, as Python does. A file or a large table stays until the collector runs. Close files yourself with `f:close()`.
- Relying on `__del__` to run at a known time. It does for a simple object, but an object in a circle is freed only when the collector finds it, and that may be much later.
- Thinking a language with a collector cannot leak. A list that only grows, or a table used as a cache with no limit, keeps everything reachable, and reachable memory is never freed.
- Freeing memory from a C library with a different `free` than the library's own, or not at all. Call the freeing function the library offers.
- Measuring memory with `sys.getsizeof` on a list alone. It counts the list's pointers, not the objects behind them. Measure the process.

## recap
- Every language must answer who frees a block and when: C leaves it to you, Rust settles it during the build, Python counts names, Lua searches for what is still reachable.
- Python frees at the instant a count reaches zero; Lua frees later, when its collector runs; in C a name going away frees nothing.
- Counting cannot free a circle of objects, so Python also has a collector that searches.
- The bookkeeping costs memory: a number is 8 bytes in C and Rust, 16 in Lua and about 38 in a Python list.
- Across the C ABI no rule of either language holds: whoever made the memory frees it.

## next
Next, programs as services: a program that does not end, kept running by runit, and what it must do differently from a tool that prints and stops.
