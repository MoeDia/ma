---
id: c-malloc-free
title: malloc and free: ask, use, give back
part: programming
order: 1240
minutes: 28
needs: [c-stack-heap]
---
## idea
Every size so far was typed into the text: five scores, sixteen bytes of title. A real program learns its sizes while it runs: the lines of a file, the games played this week. An array cannot grow, and a frame is gone at the return. The heap is the answer to both: a block there has a size worked out during the run, and it lives until you say otherwise.

```term malloc
`malloc(n)` asks for `n` bytes of heap and gives their address, or `nullptr` when it cannot. The bytes hold leftovers until you write them. For several values, ask for `count * sizeof *p`.
```

`calloc(count, size)` does the same for `count` things of `size` bytes each, and sets every byte to 0.

```term realloc
`realloc(p, n)` changes the size of the block at `p` to `n` bytes and gives the block's address, which may be a new one: if the block cannot grow where it is, a new block is made, the old bytes are copied, and the old block is freed. On failure it gives `nullptr` and the old block stays as it was.
```

```term free
`free(p)` gives the block at `p` back to the heap. From then on that address must not be used. `free(nullptr)` does nothing.
```

Because `realloc` may move the block, its result goes into a second pointer first. Only when that is not `nullptr` does it replace the old one. And `realloc(nullptr, n)` behaves like `malloc(n)`.

Python frees an object by itself when no name points at it any more. C frees nothing by itself. Each block needs exactly one `free`, after its last use, and something has to be responsible for it.

```term owner
the part of a program whose job it is to free a block. Every block has exactly one owner at any moment. C knows nothing of owners: it is a rule people keep, written into names and comments.
```

A function that returns a fresh block hands the ownership to its caller. A function that is only lent a pointer must not free it. Most memory bugs are a broken version of this rule: no owner, two owners, or a pointer used after the owner has freed the block.

## example
In `~/code/c`, make `grow.c`: a list of scores that starts with room for two and doubles its room when it is full.

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    size_t count = 0, room = 2;
    int *scores = malloc(room * sizeof *scores);
    if (scores == nullptr) {
        return 1;
    }
    printf("room for %zu at %p\n", room, (void *)scores);
    int games[] = {1200, 1208, 1215, 1199, 1230};
    for (size_t i = 0; i < 5; i++) {
        if (count == room) {
            room *= 2;
            int *bigger = realloc(scores, room * sizeof *scores);
            if (bigger == nullptr) {
                free(scores);
                return 1;
            }
            scores = bigger;
            printf("room for %zu at %p\n", room, (void *)scores);
        }
        scores[count] = games[i];
        count++;
    }
    printf("%zu scores, last %d\n", count, scores[count - 1]);
    free(scores);
    return 0;
}
```

Build it with the plain flags, ending in `-o grow grow.c`, so that you see the real heap, and run `./grow`. Predict how many times the address changes:

```output
room for 2 at 0x5633de8902a0
room for 4 at 0x5633de8902a0
room for 8 at 0x5633de8912d0
5 scores, last 1230
```

`count` is how many scores are stored and `room` is how many fit; they differ on purpose. The first growth kept the address: there was unused space behind the block, and `realloc` only made the block longer. The second growth moved it. By then something else lay behind the block, so `realloc` made a new one, copied the four scores and freed the old one. After the line `scores = bigger;` the old address is dead, and any copy of it you had kept elsewhere would be too. Your addresses differ, and so may the round in which the block moves.

`main` owns the block from the `malloc` to the `free` at the end, and on the one path that leaves early it frees first.

Now the case that surprises. Make `left.c`: a block is filled and freed, and then two new ones are asked for.

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *old = malloc(8 * sizeof *old);
    if (old == nullptr) {
        return 1;
    }
    for (int i = 0; i < 8; i++) {
        old[i] = 1230;
    }
    printf("old at %p\n", (void *)old);
    free(old);

    int *fresh = malloc(8 * sizeof *fresh);
    int *clean = calloc(8, sizeof *clean);
    if (fresh == nullptr || clean == nullptr) {
        return 1;
    }
    printf("fresh at %p holds %d\n", (void *)fresh, fresh[7]);
    printf("clean at %p holds %d\n", (void *)clean, clean[7]);
    free(fresh);
    free(clean);
    return 0;
}
```

Build it with the plain flags and predict what `fresh[7]` holds, a value the program never wrote there:

```output
old at 0x55a51ed9e2a0
fresh at 0x55a51ed9e2a0 holds 1230
clean at 0x55a51ed9f2e0 holds 0
```

`fresh` got the very block that `old` had given back, with the old numbers still in it. `free` wipes nothing, and `malloc` hands out a block that was freed a moment ago before it takes untouched memory. That is what "leftovers" means, and why a value read from a new block before you wrote it is not a value at all. Build the same file with your gcc line and `fresh[7]` is -1094795586: the checker fills every new block with a byte pattern of its own, so that such a read stands out.

## deeper
`malloc` is not part of the kernel. It is ordinary code in the C library that every program shares. It asks the kernel for memory in large pieces, by system call, and cuts them into the blocks you ask for. To do that it keeps notes inside the heap itself, between your blocks:

```picture
 the heap after   a = malloc(1);  b = malloc(1);  c = malloc(100);

       a                    b                    c
       |                    |                    |
       v                    v                    v
 +----+---------------+----+---------------+----+---------- - -
 |size| your bytes    |size| your bytes    |size| your bytes
 +----+---------------+----+---------------+----+---------- - -
       <---- 32 bytes ----->
```

The size written in front of each block is how `free(p)` knows how much to take back, though you pass it only an address. On this PC two blocks of 1 byte lie 32 bytes apart: every block is rounded up, and the note takes room. So a thousand blocks of one byte cost 32,000 bytes. Many small blocks are wasteful; one array is not.

A freed block goes onto a list of free blocks of its size, and the next `malloc` of that size takes it from there. This is what `left.c` showed.

The picture also explains the worst heap bug. Bytes written far enough past the end of your block land on the size note of the next one. Nothing happens at that moment. The damage shows later, inside some unrelated `malloc` or `free` that reads the broken note.

Doubling the room is what makes growing cheap. Growing by one would copy the block at almost every step. With doubling, most additions find room, and all the copies together stay in proportion to the number of values. A Python list grows in a similar way when you `append`.

When a process ends, the kernel takes all its memory back, freed or not. A missing `free` therefore harms a program that keeps running: a block is lost on every round, and its memory use climbs until the PC has none left.

## exercise
Work in `~/code/c`.

1. Predict first: in `grow.c`, what does the program print if `room` starts at 1? Try it, then set it back to 2.
2. Write `join.c` with `char *join(const char *first, const char *last)`. It returns a new string on the heap: `first`, a space, `last`. Work out the size with `strlen`, ask for exactly that many bytes, and fill them with `snprintf(both, size, "%s %s", first, last)`. In `main`, join `"green"` and `"tea"`, print the result and its length, and free it. Build with your gcc line. Who owns the block, and from which line on?
3. Change one thing and predict again: delete the `free` line in `main`. Build with your gcc line and run. What is reported, and when? Put the line back.
4. Predict, then measure. Write `blocks.c`: ask for three blocks with `malloc(1)`, `malloc(1)` and `malloc(100)`, and print the three addresses. Free the second, ask for one more byte, and print that address too. Free everything. Build with the plain flags. How far apart are the first two? Where does the last block lie?

```hint
The new string needs strlen(first) + 1 + strlen(last) + 1 bytes: a
space between, and the zero byte at the end. join returns the
address; the caller keeps it in a char * and frees it. For step 4,
look at the picture: what does malloc do with a block that was
freed a moment ago?
```

```answer
1. room for 1, room for 2, room for 4, room for 8, then
   5 scores, last 1230. Three growths in place of two, and still
   far fewer than five.

2. join.c:

   #include <stdio.h>
   #include <stdlib.h>
   #include <string.h>

   char *join(const char *first, const char *last)
   {
       size_t size = strlen(first) + 1 + strlen(last) + 1;
       char *both = malloc(size);
       if (both == nullptr) {
           return nullptr;
       }
       snprintf(both, size, "%s %s", first, last);
       return both;
   }

   int main(void)
   {
       char *name = join("green", "tea");
       if (name == nullptr) {
           return 1;
       }
       printf("%s\n", name);
       printf("length %zu\n", strlen(name));
       free(name);
       return 0;
   }

   green tea
   length 9

   The block is 10 bytes: 5 + 1 + 3 and the zero. join makes it and
   returns it, so from the return on main owns it and must free it.
   join itself must not: the caller still needs the text.

3. The program prints both lines, and at the very end the checker
   adds a report and makes the exit code 1:

   ERROR: LeakSanitizer: detected memory leaks
   Direct leak of 10 byte(s) in 1 object(s) allocated from:
       #1 0x55dd74ac8251 in join /home/you/code/c/join.c:8
       #2 0x55dd74ac82b8 in main /home/you/code/c/join.c:18

   A block with no free is found only when the program ends, and
   the report names the line that made it, not a line that is wrong.

4. a 0x55b7cae3c2a0
   b 0x55b7cae3c2c0
   c 0x55b7cae3c2e0
   e 0x55b7cae3c2c0

   The first two are 0x20 apart: 32 bytes for a block of one byte.
   The last block has the address of the freed second one: malloc
   gave the same block out again.
```

## quiz
```quiz
q: In C, why is `p = realloc(p, size);` a mistake, and what is written in its place?
a: When `realloc` fails it gives `nullptr` and leaves the old block alone. The assignment then overwrites the only copy of the old address, so the block can never be used or freed again. Keep the result in a second pointer, and replace `p` only when it is not `nullptr`.
```

```quiz
q: A C program frees a block of 32 bytes and at once asks `malloc` for 32 bytes. It reads the new block before writing to it and finds the values of the old one. Why?
a: `free` only marks the block as free; it wipes nothing. The next `malloc` of that size takes the block that was freed a moment ago, so the old bytes are still in it. A new block holds leftovers until it is written, which is why `calloc` exists.
```

```quiz
q: In C, a function `char *join(...)` returns the address of a string it made with `malloc`. Who must call `free` for it, and why not the function itself?
a: The caller. The function hands the block, and the duty to free it, to whoever receives the address. If the function freed it before returning, the caller would get the address of a block that no longer exists.
```

```quiz
q: `free(p)` in C is given only an address. How does it know how many bytes to take back?
a: `malloc` keeps a note with the block's size in the heap, directly in front of the block. `free` reads that note. This is also why writing past the end of a block is so harmful: it overwrites the note of the next block.
```

```quiz
q: A C program stores values in a heap block and doubles the block's room each time it is full. Why double it, when growing by one would waste no memory?
a: Each growth may have to copy every value into a new block. Growing by one copies at almost every addition. Doubling makes growths rare, so the total copying stays in proportion to the number of values.
```

```quiz
q: After `scores = realloc(...)` moved a heap block in a C program, another pointer that was set earlier to `&scores[0]` is used. What is wrong?
a: That pointer still holds the old address. The old block was freed when the data moved, so the pointer leads to memory that no longer belongs to the program's list. Every copy of an address dies when the block moves.
```

## mistakes
- Asking for `malloc(n)` when you mean room for `n` ints. That is `n` bytes. Write `n * sizeof *p`.
- Writing `p = realloc(p, size);`. If it fails, the old block is lost. Use a second pointer.
- Forgetting the byte for the zero when a string goes on the heap. `strlen` does not count it; add 1.
- Reading a block from `malloc` before writing it. It holds leftovers. Write first, or use `calloc`.
- Leaving it unclear who frees a block. Decide the owner when you write the `malloc`, and say in the function's name or a comment when a function hands a block to its caller.

## recap
- A heap block has a size chosen while the program runs and lives from `malloc` to `free`.
- `malloc` gives leftovers, `calloc` gives zeros, and `realloc` may move the block: keep its result apart until you know it worked.
- Every block has one owner who frees it exactly once, after its last use. C does not check this.
- `free` wipes nothing and the block is soon handed out again, so an old address may lead into someone else's data.

## next
Next, memory bugs: what exactly goes wrong when these rules are broken, and how two checkers show it.
