---
id: c-types
title: Types: how many bytes, and what they mean
part: programming
order: 1170
minutes: 26
needs: [c-first-program]
---
## idea
Memory is a long row of bytes, and a byte is a number from 0 to 255. Python never showed you where a value sits in that row or how much of it the value takes. C does, because the compiler must decide both before the run. That raises a problem: a byte holding 65 could be the number 65, the letter A, or one part of something larger. The bytes do not say. Something else must say how many bytes belong together and how to read them.

```term address
the number of one byte in memory, counted from 0. Every byte has one. Addresses are written in hex.
```

```term type
two facts about a value: how many bytes it takes, and how those bytes are read. `int`, `char` and `double` are types.
```

A variable in C is a box: a fixed number of bytes at a fixed address, for as long as the variable lives. `int day = 116;` takes 4 bytes and writes 116 into them. The name `day` exists only in the text. In the machine code there is an address.

```term sizeof
`sizeof day` or `sizeof(int)`: the number of bytes a variable or a type takes. `printf` shows it with `%zu`.
```

On this PC a `char` is 1 byte and holds one small number; `'A'` is a way of writing 65. An `int` is 4 bytes. A `double` is 8 bytes, the same float Python uses. A `bool` is 1 byte holding `true`, which is 1, or `false`, which is 0. In a test, 0 counts as false and every other number as true.

`&day` is the address of `day`, and `%p` prints an address. `(void *)` in front turns it into a plain address with no type attached, which is what `%p` expects.

A fixed size means a fixed range. Eight bits have 256 patterns, so one byte holds 0 to 255 when read as unsigned, or -128 to 127 when read as signed. `<stdint.h>` gives types with the width in the name: `uint8_t` is 8 bits unsigned, `int32_t` is 32 bits signed.

Past the top, the two kinds differ. An unsigned type wraps round to 0. For a signed type, C says nothing at all about what happens.

```term undefined behaviour
an operation for which C gives no rule about the result. A correct program never does it. The checker in your gcc line stops the run when one happens.
```

## example
In `~/code/c`, make `types.c`. Guess each size before you run it:

```c
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    char letter = 'A';
    int day = 116;
    double price = 2.5;
    bool done = false;
    printf("char   %zu byte:  %c is %d\n", sizeof letter, letter, letter);
    printf("int    %zu bytes: %d\n", sizeof day, day);
    printf("double %zu bytes: %f\n", sizeof price, price);
    printf("bool   %zu byte:  %d\n", sizeof done, done);
    printf("day lives at %p\n", (void *)&day);
    return 0;
}
```

Build it with your gcc line, ending in `-o types types.c`, and run `./types`:

```output
char   1 byte:  A is 65
int    4 bytes: 116
double 8 bytes: 2.500000
bool   1 byte:  0
day lives at 0x7f1025900020
```

The first line prints one byte twice. `%c` reads it as a letter and `%d` as a number: the byte is 65 both times, and the gap decides how it is shown. `%f` shows a `double` with six places. The address is 12 hex digits, and it differs on every run: the kernel gives the program a different stretch of memory each time.

Now the case that surprises. Add these lines above `return 0;` and predict the three lines they print:

```c
    uint8_t level = 255;
    level = level + 1;
    printf("255 + 1 in a uint8_t: %d\n", level);
    uint8_t byte = 255;
    int8_t same = (int8_t)byte;
    printf("one byte, two readings: %d and %d\n", byte, same);
    printf("7 / 2 is %d, 7 / 2.0 is %f\n", 7 / 2, 7 / 2.0);
```

```output
255 + 1 in a uint8_t: 0
one byte, two readings: 255 and -1
7 / 2 is 3, 7 / 2.0 is 3.500000
```

256 needs nine bits, and `level` has eight. The ninth has nowhere to go, so what stays is 0. In the second line `(int8_t)` is a cast: it asks for the value as another type. Both variables hold the same eight bits, all of them 1. Read as unsigned, that is 255; read as signed, it is -1. In the third line both sides of `7 / 2` are `int`, so the result is an `int` and the half is dropped. One `double` among them makes the division a `double` division. Python's `/` always gave 3.5; C's `/` on two ints is Python's `//`.

## deeper
Here is `day` in memory as a box of four bytes, and beside it the one byte that was read two ways:

```picture
 int day = 116                      one byte, all bits 1

 address          byte              1 1 1 1 1 1 1 1
 0x7f1025900020  +-----+
 0x7f1025900021  |     |            unsigned: each place counts up
 0x7f1025900022  | 116 |            128+64+32+16+8+4+2+1  =  255
 0x7f1025900023  +-----+
                                    signed: the top place counts down
 the address of day is the          -128+64+32+16+8+4+2+1 =   -1
 address of its first byte
```

The unsigned reading is the binary of the lesson on bits and bytes. The signed reading changes one thing: the highest place is worth -128 where it was worth +128. So a byte with only the top bit set is -128, the lowest value, and all bits set is -1. An `int` works the same way with 32 places, which gives its range: -2,147,483,648 to 2,147,483,647.

This explains the wrap. Adding 1 to eight 1 bits carries all the way through and out of the box. For unsigned types C promises exactly that, so 255 + 1 is 0 on every computer. For signed types it promises nothing, so the compiler is free to assume it never happens. A later lesson shows what a compiler does with that freedom.

Python's whole numbers never run out, and now you can see the price. `python3 -c 'import sys; print(sys.getsizeof(116))'` prints 28: Python keeps 116 as an object of 28 bytes that can grow, and checks at every sum whether it must. C keeps it in 4 bytes that cannot grow, and checks nothing.

Where the simple story ends: C fixes only minimum sizes. An `int` has at least 16 bits and a `long` at least 32; this PC chose 4 and 8 bytes. A program that needs an exact width says so with `int32_t` or `int64_t`.

## exercise
Work in `~/code/c`.

1. Predict first, from the sizes you have seen: how many bytes are a `short`, a `long`, a `float` and an `int64_t` on this PC? Write `sizes.c` to print the four with `sizeof` and check. A type goes in brackets: `sizeof(long)`.
2. Predict, then add to `sizes.c`: a `uint8_t` that starts at 200 has 100 added to it. What does it hold?
3. Add `printf("%.17g\n", 0.1 + 0.2);`, which shows a `double` with 17 digits. Predict the line from what you know about Python's floats.
4. Now a signed type. Type this into `big.c`, predict what it prints, then build it with your gcc line and run it:

```c
#include <limits.h>
#include <stdio.h>

int main(void)
{
    int big = INT_MAX;
    printf("the top of an int: %d\n", big);
    big = big + 1;
    printf("one more: %d\n", big);
    return 0;
}
```

5. Change one thing and predict again: make `big` an `unsigned int` that starts at `UINT_MAX`, and print it with `%u`. Does the checker still stop the run?

```hint
A short is half an int and a long is twice one. 300 does not fit in
8 bits: take away 256. A double in C is the float of Python, bit
for bit. For steps 4 and 5, ask whether C has a rule for going past
the top of that kind of type.
```

```answer
1 to 3. sizes.c:

   #include <stdint.h>
   #include <stdio.h>

   int main(void)
   {
       printf("short %zu, long %zu\n", sizeof(short), sizeof(long));
       printf("float %zu, int64_t %zu\n", sizeof(float), sizeof(int64_t));
       uint8_t level = 200;
       level = level + 100;
       printf("200 + 100 in a uint8_t: %d\n", level);
       printf("%.17g\n", 0.1 + 0.2);
       return 0;
   }

   short 2, long 8
   float 4, int64_t 8
   200 + 100 in a uint8_t: 44
   0.30000000000000004

   300 is 256 + 44. The bit worth 256 has no place in one byte, so
   44 stays. The last line is the one Python printed: both use the
   same 8 bytes for a float, so both store 0.1 a hair too big.

4. It builds: gcc does not work out what big holds at each line.
   The run prints the first line and then stops:

   the top of an int: 2147483647
   big.c:8:9: runtime error: signed integer overflow: 2147483647 + 1
   cannot be represented in type 'int'

   The message is one line on the screen. echo $? prints 1. Going
   past the top of a signed type is undefined behaviour, and the
   checker stops at it.

5. No. It prints 4294967295 and then 0. Unsigned types wrap round
   by rule, so there is nothing for the checker to object to. The
   program may still be wrong, if you did not mean the wrap.
```

## quiz
```quiz
q: In C, a `uint8_t` holds 255 and 1 is added to it. What does it hold afterwards, and why?
a: 0. 256 needs nine bits and the type has eight, so the ninth bit is lost. For unsigned types C defines this wrap, so the result is the same on every computer.
```

```quiz
q: A byte in memory has all eight bits set to 1. A C program prints it once as a `uint8_t` and once as an `int8_t`. What are the two numbers, and how can one byte give both?
a: 255 and -1. The bits are the same; the type decides how they are read. Unsigned, every place counts upwards and the sum is 255. Signed, the top place is worth -128, and -128 + 127 is -1.
```

```quiz
q: In C, what does `7 / 2` give, and what does `7 / 2.0` give? Why do they differ?
a: 3 and 3.5. When both sides are `int`, the division is done in whole numbers and the remainder is dropped. When one side is a `double`, the division is done as a `double`.
```

```quiz
q: A C variable is declared as `int day = 116;` on a PC where an int is 4 bytes. What exists in memory for it, and what does `&day` give?
a: A box of 4 bytes at a fixed address, holding the bits of 116. `&day` gives the address of the first of those bytes. The name itself is not stored anywhere; the machine code uses the address.
```

```quiz
q: A C program adds 1 to an `int` that holds the largest value an int can have. Why is this treated differently from the same step on an `unsigned int`?
a: Going past the top of an unsigned type is defined: it wraps round to 0. Going past the top of a signed type is undefined behaviour: C gives no rule for the result, so a correct program must never do it, and the checker stops the run.
```

```quiz
q: Python stores the whole number 116 in 28 bytes and C stores it in 4. What does each choice buy?
a: Python's number is an object that can grow, so whole numbers never overflow, at the cost of memory and of a check at every sum. C's int is exactly 4 bytes: small and fast, but it has a fixed range and nothing checks that a result still fits.
```

## mistakes
- Printing a `sizeof` with `%d`. It is a size, not an int, and the two differ in bytes. Use `%zu`; with your gcc line the wrong gap stops the build.
- Thinking a `char` holds a letter. It holds a small number, and `'A'` is 65. Whether it shows as a letter depends on the gap: `%c` or `%d`.
- Writing `total / count` with two ints and expecting a fraction. The division drops the remainder. Make one side a `double`: `(double)total / count`.
- Counting on `int` being 4 bytes everywhere. When the width matters, as in a file that another computer will read, use `int32_t`.
- Letting a signed number pass its top and hoping it wraps. That is undefined behaviour. Test before the step, or use an unsigned type where a wrap is what you want.

## recap
- A variable is a box: a fixed number of bytes at an address. Its type says how many bytes, and how to read them.
- The same bits give different values under different types: eight 1 bits are 255 unsigned and -1 signed, and the byte 65 is also `'A'`.
- A fixed size means a fixed range. Unsigned types wrap round by rule; signed overflow is undefined behaviour.
- `sizeof` gives a size in bytes, `&` gives an address, and `<stdint.h>` gives types whose width is in their name.

## next
Next, arrays: many boxes of one type in a row, and what lies one step past the last.
