---
id: c-stack-heap
title: Stack and heap: where values live, how long
part: programming
order: 1230
minutes: 28
needs: [c-structs]
---
## idea
Every variable so far was made inside a function, and you never asked how long it exists. Python never made you ask either: a value lives as long as some name points at it. In C a variable's life is fixed by where it lies in memory, and there are three places. A pointer can outlive the thing it points at, so the question now matters.

```term stack
the stretch of memory where every call that is running keeps its own variables. It is the call stack you know from Python, made of real bytes.
```

```term frame
the piece of the stack that belongs to one call: its arguments and the variables made inside the function. It is taken when the call starts and given back when the function returns.
```

So a variable made inside a function lives exactly as long as its call. The next call of the same function gets a new frame, and the variable starts again.

```term static
a variable that is made once, before `main` starts, and lives for the whole run at one fixed address. A variable becomes static by the word `static` in front of it, or by being written outside every function.
```

A `static` variable inside a function keeps its value from one call to the next, and only that function can use its name.

```term heap
memory the program asks for while it runs. `malloc(n)` gives the address of `n` fresh bytes, and they stay yours until you hand that address to `free`, whichever function is running by then.
```

`malloc` and `free` come from `<stdlib.h>`. `malloc` gives `nullptr` when it has no memory to give, so its result is compared before it is used. `malloc(sizeof *kept)` asks for exactly the size of the thing `kept` points at.

One rule follows, and it has no counterpart in Python: a pointer does not keep its target alive. The address of a local variable is worth nothing once the function has returned. The frame is given back, and the next call uses the same bytes for something else.

## example
In `~/code/c`, make `stack.c`: one variable of each kind, each printed with its address.

```c
#include <stdio.h>
#include <stdlib.h>

int visit(void)
{
    static int count = 0;
    int fresh = 0;
    count++;
    fresh++;
    printf("count %d at %p, fresh %d at %p\n", count, (void *)&count, fresh,
           (void *)&fresh);
    return count;
}

int main(void)
{
    visit();
    visit();
    int *kept = malloc(sizeof *kept);
    if (kept == nullptr) {
        return 1;
    }
    *kept = visit();
    printf("kept %d at %p\n", *kept, (void *)kept);
    free(kept);
    return 0;
}
```

Build it with the plain flags, ending in `-o stack stack.c`. The checkers keep variables in places of their own to guard them, and here you want to see where things really lie. Run `./stack`:

```output
count 1 at 0x5631ea74a034, fresh 1 at 0x7ffc72b03eb4
count 2 at 0x5631ea74a034, fresh 1 at 0x7ffc72b03eb4
count 3 at 0x5631ea74a034, fresh 1 at 0x7ffc72b03eb4
kept 3 at 0x563225ba82b0
```

`count` was made once and counts on. `fresh` is 1 every time, because each call writes 0 into it anew. Now read the addresses. `fresh` is at the same address in all three calls: each call got the bytes the last one had given back. `count` lies far away at a low address, and the heap block lies above it, still far below the stack. Your numbers differ on every run; the pattern does not.

Now the case that surprises: an address that outlives its variable. Make `gone.c`:

```c
#include <stdio.h>

int *make(void)
{
    int n = 5;
    int *p = &n;
    return p;
}

void other(void)
{
    int m = 77;
    printf("other ran, m is %d\n", m);
}

int main(void)
{
    int *kept = make();
    printf("kept points at %d\n", *kept);
    other();
    printf("kept points at %d\n", *kept);
    return 0;
}
```

Build it with the plain flags and predict the two `kept` lines before you run it:

```output
kept points at 5
other ran, m is 77
kept points at 22045
```

The first read looked fine, and that is the trap. `n` stopped existing when `make` returned, but nothing wiped its bytes, so the 5 was still lying there. Then `other` and `printf` were called, their frames took the same stretch of the stack, and they wrote their own data over it. The last number is whatever they left, and it changes from run to run. `main` did nothing wrong between the two lines except call a function.

Build `gone.c` with your gcc line and run it. The checker stops at the first read, line 19, where the plain build still looked right. These are the lines of its report that matter:

```output
==19491==ERROR: AddressSanitizer: stack-use-after-return on address ...
READ of size 4 at 0x7fe975500020 thread T0
    #0 0x560577114374 in main /home/you/code/c/gone.c:19
  ...
Address 0x7fe975500020 is located in stack of thread T0 at offset 32
in frame
    #0 0x5605771141d8 in make /home/you/code/c/gone.c:4
```

It names both ends: the read in `main`, and `make`, the function whose frame the address belonged to.

## deeper
Here is the memory of the first run, with its own addresses:

```picture
 high addresses
 +--------------------------+
 | stack                    |  0x7ffc72b03eb4   fresh
 |   main's frame           |
 |   visit's frame          |  taken at each call, given back at
 |           |              |  each return; grows downwards
 |           v              |
 |                          |
 |    (a very large gap)    |
 |                          |
 |           ^              |
 |           |              |  grows upwards with each malloc
 | heap                     |  0x563225ba82b0   the block kept has
 +--------------------------+
 | static variables         |  0x5631ea74a034   count
 +--------------------------+
 | the program's own code   |
 +--------------------------+
 low addresses
```

The stack needs almost no bookkeeping. The processor keeps one number, the address of the top of the stack. A call moves it down by the size of the new frame, and a return moves it back. Nothing is cleared and nothing is searched. That is why a frame costs next to nothing, why `fresh` got the same address three times, and why the 5 in `gone.c` survived until another call wrote over it.

The stack is small. `ulimit -s` prints 8192: 8 MB on this PC. Every call that has not returned holds a frame, so a function that calls itself too deeply runs off the end, and the kernel ends the process. Python's `RecursionError` after 1000 calls is a guard placed in front of this limit. A large array as a local variable hits it too: `int big[4000000];` asks for 16 MB of stack.

The heap can grow as far as the PC's memory allows, and a block lives across any number of calls. The price is the bookkeeping the stack did for you: every `malloc` needs exactly one `free`, and you place it.

The kernel puts the stack, the heap and the program at different addresses on every run, on purpose: an attacker who cannot guess an address has a harder time. `grep -E 'heap|stack' /proc/self/maps` shows the two stretches for `grep` itself.

Where the simple story ends: gcc catches the plainest form of the mistake. `return &n;` stops the build with `function returns address of local variable`. Through a second pointer, as in `gone.c`, the same mistake builds, and only the checker sees it.

## exercise
Work in `~/code/c`.

1. Write `ids.c`. `int next_id(void)` gives 1, then 2, then 3 on each call, with a `static`. `int *new_score(int value)` puts `value` into a heap block of one int and returns its address, or `nullptr` if `malloc` failed. In `main`, print three ids, then make a score of 42, print it and free it. Build with your gcc line.
2. Predict first, then type this into `deep.c`, build with the plain flags and run: do the addresses go up or down from level to level, by how much each time, and does the second `down(1, 3)` get the same addresses as the first?

```c
#include <stdio.h>

void down(int level, int last)
{
    int here = level;
    if (level <= 3 || level % 50000 == 0) {
        printf("level %d: here at %p\n", here, (void *)&here);
    }
    if (level < last) {
        down(level + 1, last);
    }
}

int main(void)
{
    down(1, 3);
    down(1, 3);
    return 0;
}
```

3. Change one thing and predict again: make the first call `down(1, 1000000)`. With the step you measured and a stack of 8 MB, about which level can it reach? Build with the plain flags and run.
4. In `gone.c`, change `make` so that it returns `&n` directly. Does it build?

```hint
In next_id: static int id = 0; id++; return id;
In new_score: int *score = malloc(sizeof *score); then the nullptr
check, then *score = value; and return score;
For step 3, divide 8,388,608 bytes by the bytes one level takes.
```

```answer
1. ids.c:

   #include <stdio.h>
   #include <stdlib.h>

   int next_id(void)
   {
       static int id = 0;
       id++;
       return id;
   }

   int *new_score(int value)
   {
       int *score = malloc(sizeof *score);
       if (score == nullptr) {
           return nullptr;
       }
       *score = value;
       return score;
   }

   int main(void)
   {
       for (int i = 0; i < 3; i++) {
           printf("id %d\n", next_id());
       }
       int *score = new_score(42);
       if (score == nullptr) {
           return 1;
       }
       printf("score %d on the heap\n", *score);
       free(score);
       return 0;
   }

   id 1
   id 2
   id 3
   score 42 on the heap

   new_score returns an address, as make did in gone.c, and this
   time it is right: a heap block lives until free, not until the
   function returns.

2. level 1: here at 0x7ffe0574a464
   level 2: here at 0x7ffe0574a434
   level 3: here at 0x7ffe0574a404
   level 1: here at 0x7ffe0574a464
   level 2: here at 0x7ffe0574a434
   level 3: here at 0x7ffe0574a404

   Down, by 0x30 each time: 48 bytes for one frame of down. The
   second call reuses the addresses of the first, because all three
   frames were given back in between.

3. 8,388,608 / 48 is about 174,000. The run prints levels 50000,
   100000 and 150000 and then bash reports

   Segmentation fault

   The stack was full, the next frame reached memory that does not
   belong to the program, and the kernel ended it.

4. No: error: function returns address of local variable. gcc sees
   this plain form. Put the pointer p back.
```

## quiz
```quiz
q: A C function contains `int fresh = 0;` and `static int count = 0;`, and adds 1 to both on each call. After three calls, what do the two hold, and why?
a: `fresh` holds 1 and `count` holds 3. `fresh` lives in the call's frame: each call gets a new one and sets it to 0 again. `count` is static: it is made once before the program starts and keeps its value between calls.
```

```quiz
q: A C function returns the address of one of its own local variables, and the caller reads through that pointer. The first read gives the right value, and a read after calling another function gives a different one. Explain both.
a: The variable's frame was given back when the function returned, but its bytes were not wiped, so the old value was still there at first. The next call took the same stretch of the stack for its own frame and wrote over it.
```

```quiz
q: In C, what decides how long a heap block from `malloc` exists, and how does that differ from a local variable?
a: A heap block exists from the `malloc` that made it until it is passed to `free`, no matter which functions start or return in between. A local variable exists only while its call runs, because it lies in that call's frame.
```

```quiz
q: A C program prints the address of a local variable in a function that calls itself. Each deeper level prints an address 48 bytes lower. What does that show about the stack?
a: Each call that has not returned holds its own frame, here 48 bytes, and a new frame is placed below the one before: the stack grows towards lower addresses. Enough levels will use up the whole stack.
```

```quiz
q: Why does a recursion that goes a million levels deep end a C program with `Segmentation fault`, while Python raises `RecursionError` after about 1000?
a: Every level needs a frame, and the stack is limited, 8 MB on this PC. When it is full the next frame lies in memory the program does not own, and the kernel ends the process. Python counts its calls and stops with an error long before the real stack runs out.
```

```quiz
q: Why is taking a frame on the stack much cheaper than getting a block from the heap?
a: The stack needs only one number, the address of its top: a call moves it down and a return moves it back. The heap has to find a free block of the right size, remember it, and take it back later in any order.
```

## mistakes
- Keeping the address of a local variable after its function has returned. The frame is reused by the next call. Return the value itself, put it on the heap, or let the caller pass in a pointer to a variable of its own.
- Trusting a wrong program because the first run printed the right number. Bytes that were given back hold their old value until something writes there.
- Using the result of `malloc` without comparing it with `nullptr`.
- Making a very large array as a local variable. The stack has 8 MB. Large or growing data belongs on the heap.
- Reaching for `static` to keep a value between calls when two callers must not share it. There is only one such variable, for the whole program.

## recap
- A variable lives in one of three places: a frame on the stack for the length of one call, static memory for the whole run, or the heap from `malloc` to `free`.
- A frame is taken at the call and given back at the return. Nothing is wiped, and the next call reuses the same bytes.
- A pointer does not keep its target alive: the address of a local is worth nothing after the return.
- The stack is fast and small, 8 MB here. The heap is large, lives across calls, and every block needs its `free`.

## next
Next, malloc and free in full: blocks whose size is decided while the program runs, how they grow, and who has to give each one back.
