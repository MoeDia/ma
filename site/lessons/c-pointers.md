---
id: c-pointers
title: Pointers: a value that is an address
part: programming
order: 1200
minutes: 28
needs: [c-strings]
---
## idea
You have printed addresses with `&`. An address is a number, and a number can be kept in a variable. Two problems make that worth doing. C hands a function copies of its arguments, so a function cannot change a variable of its caller. And an array cannot be copied into a function at all. Handing over an address solves both: the function is told where the data is.

```term pointer
a variable that holds an address. It takes 8 bytes on this PC, whatever it points at. Its type says what kind of box lies at that address: `int *p` is a pointer to an int.
```

Two signs do all the work. `&total` gives the address of `total`. `*p` goes to the address held in `p` and uses the box there.

```term dereference
to follow a pointer: `*p` reads the box at the address in `p`, and `*p = 30;` writes into it.
```

The star has two jobs. In a declaration, `int *p`, it is part of the type. Everywhere else, `*p` means "go there".

Arithmetic on a pointer counts in boxes, not bytes. If `p` points at an int, `p + 1` is the address 4 bytes further on: the next int. So `p[i]` is the same as `*(p + i)`. This is the index arithmetic of the lesson on arrays, and it is why an array's name, which gives the address of the first box, can be handed to a function as a pointer. The function gets 8 bytes, not the array, so it needs the count as a second argument.

`const` in front of the type is a promise: `const int *p` may read the int it points at and may not change it. The compiler holds the function to it.

A text in quotes is an array of `char` that the compiler stores inside the program, in a part that may only be read. `const char *city = "Kyoto";` keeps its address.

`nullptr` is the pointer that points at nothing. A function that may have no address to give returns it, and the caller compares before going there. Following it is undefined behaviour.

`void` in front of a function means it gives nothing back.

## example
In `~/code/c`, make `pointers.c`. Two functions try to change `total`: predict which one succeeds.

```c
#include <stdio.h>

void reset(int n)
{
    n = 0;
    printf("inside reset: %d\n", n);
}

void add(int *total, int minutes)
{
    *total += minutes;
}

int main(void)
{
    int total = 25;
    int *p = &total;
    printf("total holds %d and lives at %p\n", total, (void *)&total);
    printf("p holds %p and lives at %p\n", (void *)p, (void *)&p);
    printf("*p is %d\n", *p);
    *p = 30;
    printf("total is now %d\n", total);
    reset(total);
    printf("after reset: %d\n", total);
    add(&total, 30);
    printf("after add: %d\n", total);
    printf("p takes %zu bytes, total %zu\n", sizeof p, sizeof total);
    return 0;
}
```

Build it with your gcc line, ending in `-o pointers pointers.c`, and run `./pointers`:

```output
total holds 25 and lives at 0x7ff296c00030
p holds 0x7ff296c00030 and lives at 0x7ff296c00040
*p is 25
total is now 30
inside reset: 0
after reset: 30
after add: 60
p takes 8 bytes, total 4
```

The first two lines are the whole idea. `p` is a box of its own, at its own address, and the number inside it is the address of `total`. `*p = 30;` never mentions `total`, and `total` changed, because the write went to the address in `p`.

`reset` changed nothing outside itself. It was handed a copy of the value 30 in a box of its own, set that box to 0, and the box was gone when it returned. `add` was handed a copy too, but a copy of an address, and an address leads to the original. Your addresses differ.

Now an array handed to a function. Make `walk.c`:

```c
#include <stdio.h>

int sum(const int *scores, size_t count)
{
    printf("in sum, scores takes %zu bytes\n", sizeof scores);
    int total = 0;
    for (size_t i = 0; i < count; i++) {
        total += scores[i];
    }
    return total;
}

int main(void)
{
    int scores[5] = {3, 1, 4, 1, 5};
    const int *p = scores;
    printf("p     is %p and points at %d\n", (void *)p, *p);
    printf("p + 1 is %p and points at %d\n", (void *)(p + 1), *(p + 1));
    printf("p + 4 is %p and points at %d\n", (void *)(p + 4), p[4]);
    printf("in main, scores takes %zu bytes\n", sizeof scores);
    printf("sum %d\n", sum(scores, 5));
    return 0;
}
```

```output
p     is 0x7f76a4e00020 and points at 3
p + 1 is 0x7f76a4e00024 and points at 1
p + 4 is 0x7f76a4e00030 and points at 5
in main, scores takes 20 bytes
in sum, scores takes 8 bytes
sum 14
```

`p + 1` moved 4 bytes, one int, and `p + 4` moved 16. The surprise is in the two `sizeof` lines. In `main` the compiler sees an array of five ints: 20 bytes. Inside `sum` there is only a pointer: 8 bytes. The array was never copied. `sum` works on the caller's own boxes, and it cannot find out how many there are: it has to be told.

## deeper
Here are the two boxes of the first run. A pointer is not a special thing: it is a number in a box, and the arrow is only a way to draw that number.

```picture
 address          box
                 +----------------+
 0x7ff296c00030  |       30       |  total   4 bytes
                 +----------------+
                         ^
                         |  *p goes here
                         |
                 +----------------+
 0x7ff296c00040  | 0x7ff296c00030 |  p       8 bytes
                 +----------------+
```

You have used pointers for a long time without seeing them. The lesson on two names for one list drew names with arrows to objects. Each of those arrows is an address. `b = a` in Python copies the arrow, never the object, and that is why a function could change the caller's list. On this PC `id(a)` prints that address as a number. Python gives you no choice. C does: `int b = a;` copies the value, `int *b = &a;` copies the address, and you decide each time.

The type of a pointer says how to read what it points at, and that can be changed with a cast. `(const unsigned char *)&n` points at the same address as `&n` but reads single bytes. This is how you look at the inside of any box, and the exercise uses it.

A pointer is only as good as the address in it, and C checks nothing here either. Three addresses are wrong. The first is one that was never set: the pointer holds leftover bytes. The second is `nullptr`. Address 0 belongs to no program, so in a plain build the kernel ends the process and bash prints `Segmentation fault`; with your gcc line the checker stops first and names the line. The third is the address of something that no longer exists, and the lessons on the stack and the heap are about that one.

Where the simple story ends: an array is not a pointer. `scores` in `main` is 20 bytes of ints, and `sizeof` shows it. It only turns into the address of its first box when it is used as a value, as in `p = scores` or `sum(scores, 5)`.

## exercise
Work in `~/code/c`.

1. Write `swap.c` with a function `void swap(int *a, int *b)` that trades two values. In `main`, start with `int white = 1200, black = 1350;`, print both, swap them, and print both again.
2. Predict first: if the function were `void swap(int a, int b)` and the call `swap(white, black)`, what would the second line print?
3. Look inside a box. Add `int n = 1000;` and a pointer that reads it byte by byte: `const unsigned char *b = (const unsigned char *)&n;`. Print `b[0]` to `b[3]` with `%02x`, which shows a byte as two hex digits. 1000 is `0x000003e8`. Predict the order of the four bytes before you run it.
4. Change one thing and predict again: add `int *lost = nullptr;` and then `printf("%d\n", *lost);`. Does it build with your gcc line? What happens when it runs? Take the two lines out again.

```hint
To trade two values, keep one aside first:
int kept = *a; *a = *b; *b = kept;
Call it with the addresses: swap(&white, &black). For step 3, loop
with size_t i from 0 while i < sizeof n. For step 4: the compiler
checks types, not what a pointer holds at run time.
```

```answer
1 and 3. swap.c:

   #include <stdio.h>

   void swap(int *a, int *b)
   {
       int kept = *a;
       *a = *b;
       *b = kept;
   }

   int main(void)
   {
       int white = 1200, black = 1350;
       printf("before: white %d, black %d\n", white, black);
       swap(&white, &black);
       printf("after: white %d, black %d\n", white, black);

       int n = 1000;
       const unsigned char *b = (const unsigned char *)&n;
       for (size_t i = 0; i < sizeof n; i++) {
           printf("%02x ", b[i]);
       }
       printf("\n");
       return 0;
   }

   before: white 1200, black 1350
   after: white 1350, black 1200
   e8 03 00 00

2. "after: white 1200, black 1350". The function would trade its
   own two copies, and they are gone when it returns.

3. The lowest byte comes first: e8, then 03, then two zeros. The
   processor in this PC stores a number with its smallest part at
   the lowest address. The int is still 1000; only a byte-by-byte
   look shows the order.

4. It builds: a pointer to int is the right type for *lost. The run
   stops:

   swap.c:24:5: runtime error: load of null pointer of type 'int'

   The line number depends on where you put the two lines. Nothing
   lives at address 0, so there is no box to read.
```

## quiz
```quiz
q: In C, `int total = 25;` and `int *p = &total;` are declared. After `*p = 30;`, what does `total` hold, and why, although the line never names it?
a: 30. `p` holds the address of `total`, and `*p = 30;` writes to the box at that address. The name is not needed: the address is enough to reach the box.
```

```quiz
q: A C function `void reset(int n) { n = 0; }` is called as `reset(total)`. Why is `total` unchanged afterwards, and how must the function be written to change it?
a: C hands a function a copy of each argument, so `n` is a separate box that held a copy of the value. To change the caller's variable the function must take its address, `void reset(int *n)`, write `*n = 0;`, and be called as `reset(&total)`.
```

```quiz
q: In C, an array of five ints is passed to a function, and inside the function `sizeof` of the parameter gives 8, not 20. Why?
a: The array is not copied. Its name gives the address of its first box, so the function receives a pointer, and a pointer is 8 bytes. The function cannot know the count from that, which is why the count is passed as a second argument.
```

```quiz
q: In C, `p` is an `int *` that holds the address 1000, and an int takes 4 bytes. What address is `p + 1`, and what is `p[2]` another way of writing?
a: `p + 1` is 1004: pointer arithmetic counts in boxes of the type pointed at. `p[2]` is the same as `*(p + 2)`, the int at address 1008.
```

```quiz
q: A Python function can add an item to a list of its caller, but cannot change a number of its caller. Explain both with what a C pointer is.
a: Python passes a copy of an arrow, which is an address. Through the address the function reaches the caller's list and can change it. A number cannot be changed in place, and pointing the function's own name at a new number changes only the function's copy of the arrow.
```

```quiz
q: A C function is declared `int sum(const int *scores, size_t count)`. What does `const` promise here, and who checks it?
a: That the function only reads the ints `scores` points at and never writes to them. The compiler checks it: a line such as `scores[0] = 1;` inside the function stops the build.
```

## mistakes
- Using a pointer that was never given an address, as in `int *p; *p = 25;`. It holds leftover bytes and the write goes anywhere. With your gcc line the build stops: `'p' is used uninitialized`. Point it at something first.
- Leaving out the `&` in a call, as in `swap(white, black)`. The function expects addresses and gets two ints, and gcc refuses.
- Taking `sizeof` of an array parameter to count its boxes. Inside the function it is a pointer of 8 bytes. Pass the count.
- Reading `int *a, b;` as two pointers. The star belongs to `a` only, and `b` is a plain int. Declare one pointer on a line.
- Writing through a pointer to a text in quotes, as in `char *s = "Kyoto"; s[0] = 'T';`. The text is stored in a part of the program that may only be read, and the kernel ends the process. Use `const char *` for such a pointer, or copy the text into an array with `char s[] = "Kyoto";`.

## recap
- A pointer is a box that holds an address. `&x` gives an address, and `*p` goes to the address in `p`.
- C copies every argument. To let a function change a variable, or to hand it an array, pass an address.
- `p + 1` is the address of the next box of the pointer's type, and `p[i]` means `*(p + i)`.
- An array handed to a function arrives as a pointer to its first box, with no length: pass the count.
- A pointer is only as good as the address in it. Nothing checks that the address is set, is not `nullptr`, or still leads to a living box.

## next
Next, structs: a few values of different types kept side by side under one name, as a type of your own.
