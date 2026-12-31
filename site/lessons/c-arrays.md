---
id: c-arrays
title: Arrays: side by side, and one past the end
part: programming
order: 1180
minutes: 26
needs: [c-types]
---
## idea
One box holds one value. A week of practice is seven values, and seven separate names cannot be walked by a loop. In Python you would make a list. C has something much plainer.

```term array
boxes of one type in a row in memory, with no gaps between them and a count that never changes. `int scores[5]` is five ints side by side: 20 bytes.
```

```term index
the number in the square brackets. It says how many boxes from the start, so the first box is `scores[0]` and the last of five is `scores[4]`.
```

`scores[i]` is plain arithmetic: take the address of the first box, add `i` times the size of one box, and read or write there. That is the whole mechanism. It is why an index counts from 0: it is a distance from the start.

Two things are missing that a Python list has. The array does not store its own length, and nothing checks the index. `sizeof scores` still gives 20, because the compiler knows the type, and `sizeof scores / sizeof scores[0]` gives the count, 5. Both work only in the function where the array was made.

The name alone, `scores`, gives the address of the first box.

A `for` loop walks an array. It has three parts in its brackets: `for (int i = 0; i < 5; i++)` starts `i` at 0, goes round while `i < 5`, and adds 1 to `i` after each round. `i++` means "add 1 to `i`", and `total += x` means "add `x` to `total`", as in Python.

The values in braces fill the boxes: `{3, 1, 4, 1, 5}`. An array made with no braces at all holds whatever bytes were there before.

```term out of bounds
an index before the first box or past the last one. C does the arithmetic all the same and uses whatever lies at that address. It is undefined behaviour.
```

Python stops you with an IndexError. C does not stop you: `scores[5]` is the four bytes after the array, whoever they belong to. This one missing check is behind many of the security holes found in programs written in C. The checkers in your gcc line put it back while you learn.

## example
In `~/code/c`, make `arrays.c`. Before you run it, predict how far apart the addresses will be:

```c
#include <stdio.h>

int main(void)
{
    int scores[5] = {3, 1, 4, 1, 5};
    int total = 0;
    for (int i = 0; i < 5; i++) {
        printf("scores[%d] at %p: %d\n", i, (void *)&scores[i], scores[i]);
        total += scores[i];
    }
    printf("scores itself is %p\n", (void *)scores);
    printf("%zu boxes in %zu bytes, total %d\n",
           sizeof scores / sizeof scores[0], sizeof scores, total);
    return 0;
}
```

Build it with your gcc line, ending in `-o arrays arrays.c`, and run `./arrays`:

```output
scores[0] at 0x7f8df5c00020: 3
scores[1] at 0x7f8df5c00024: 1
scores[2] at 0x7f8df5c00028: 4
scores[3] at 0x7f8df5c0002c: 1
scores[4] at 0x7f8df5c00030: 5
scores itself is 0x7f8df5c00020
5 boxes in 20 bytes, total 14
```

Your addresses differ, and differ again on the next run. The steps do not: each box starts 4 bytes after the one before, because an `int` is 4 bytes. In hex, 8 plus 4 is c, and c plus 4 is 10. The name `scores` printed the address of `scores[0]`.

Now the case that surprises. Make `next.c`, with two arrays and an index one too far:

```c
#include <stdio.h>

int main(void)
{
    int mon[4] = {25, 30, 0, 25};
    int tue[4] = {10, 10, 10, 10};
    printf("mon at %p, tue at %p\n", (void *)mon, (void *)tue);
    printf("mon[4] is %d\n", mon[4]);
    mon[4] = 99;
    printf("tue[0] is %d\n", tue[0]);
    return 0;
}
```

Build it once without the two checkers. This shorter command is called the plain flags from here on:

```bash
gcc -std=c23 -Wall -Wextra -Werror -g -o next next.c
./next
```

```output
mon at 0x7ffed8b47f80, tue at 0x7ffed8b47f90
mon[4] is 10
tue[0] is 99
```

gcc said nothing, and the program ran to its end. `mon` has no box number 4. The arithmetic gave the address 16 bytes after the start of `mon`, and on this PC that is where gcc had put `tue`. So `mon[4]` read Tuesday's first value, and the line `mon[4] = 99;` changed an array it never names. No message, a wrong number, and the mistake is in another line than the one that shows it.

Now build the same file with your gcc line and run it:

```output
mon at 0x7f267bc00020, tue at 0x7f267bc00040
next.c:8:33: runtime error: index 4 out of bounds for type 'int [4]'
```

The checker stopped at line 8, column 33, before the read happened, and `echo $?` shows 1.

## deeper
Here is `scores` as the first run showed it. The index is a number of steps, and each step is the size of one box:

```picture
 address of scores[i]  =  address of scores[0]  +  i * 4

            +-----+-----+-----+-----+-----+ - - - +
            |  3  |  1  |  4  |  1  |  5  |   ?   |
            +-----+-----+-----+-----+-----+ - - - +
 index         0     1     2     3     4     5
 address     ..20  ..24  ..28  ..2c  ..30  ..34

 the array ends here ---------------------^
 scores[5] is 4 bytes that belong to something else
```

Compare a Python list. The lesson on names showed that a list holds arrows to objects, and Python also keeps the list's length beside them. Every `a[i]` first compares `i` with that length, which is where IndexError comes from. A C array holds the values themselves, and no length exists at run time to compare with. That is one comparison saved on every access, and it is one of the reasons C is fast. The price is that the check is now your job: every loop over an array needs the right count.

A negative index shows the difference. In Python `a[-1]` is the last value. In C `scores[-1]` is the four bytes before the array.

What lies past the end is the compiler's choice. In the plain build it was the next array; it could be another variable, or bytes gcc itself needs. Nothing in C promises any of it, so the result can change with the compiler, the flags, or one more variable.

The two builds of `next.c` also show how the checkers work. In the plain build the arrays were 16 bytes apart: they touch. In the checked build they were 32 apart. AddressSanitizer puts bytes that nobody may touch around every array, and stops the program when one is touched. The second checker, for undefined behaviour, compares an index with the array's size wherever it can see that size. Both only see what a run really does: a wrong index in a branch that never ran is not reported.

## exercise
Work in `~/code/c`.

1. Write `practice.c`. Start with `int minutes[7] = {25, 30, 0, 25, 28, 30, 25};`, a week of practice. Print the total, then the best day, numbered from 1. Two days have 30; keep the first. It must print `total 163 minutes` and `best day 2: 30 minutes`.
2. Predict first: if `minutes[0]` is at an address ending in `20`, where is `minutes[3]`? Add a line that prints both addresses, and check.
3. Change one thing and predict again: write `i <= 7` in the loop. Build with the plain flags, ending in `-o practice practice.c`, and run it twice. Then build with your gcc line and run. What does each build do? Put `i < 7` back.

```hint
Keep the index of the best day in `int best = 0;`. In the loop:
`if (minutes[i] > minutes[best]) { best = i; }`, and print
`best + 1`. For step 2, three boxes of 4 bytes are 12 bytes, and
12 is c in hex. For step 3, count the rounds: which index does the
last one use?
```

```answer
1 and 2. practice.c:

   #include <stdio.h>

   int main(void)
   {
       int minutes[7] = {25, 30, 0, 25, 28, 30, 25};
       int total = 0;
       int best = 0;
       for (int i = 0; i < 7; i++) {
           total += minutes[i];
           if (minutes[i] > minutes[best]) {
               best = i;
           }
       }
       printf("total %d minutes\n", total);
       printf("best day %d: %d minutes\n", best + 1, minutes[best]);
       printf("first box at %p, fourth at %p\n", (void *)&minutes[0],
              (void *)&minutes[3]);
       return 0;
   }

   total 163 minutes
   best day 2: 30 minutes
   first box at 0x7fb2a5e00020, fourth at 0x7fb2a5e0002c

   The > (not >=) keeps the first of two equal days. The fourth box
   is three steps of 4 bytes on: 20 plus c is 2c in hex.

3. With i <= 7 the loop makes an eighth round and reads minutes[7],
   which does not exist. The plain build runs to the end with a
   wrong answer that changes from run to run, such as

   total 32800 minutes
   best day 8: 32637 minutes

   It added four bytes that belong to something else, and they
   happened to be larger than every real day. The gcc line build
   stops at the read:

   practice.c:9:25: runtime error: index 7 out of bounds for type
   'int [7]'
```

## quiz
```quiz
q: In C, `int scores[5]` is an array whose first box is at address 1000, and an int takes 4 bytes. At which address is `scores[3]`, and how does the program find it?
a: At 1012. The program takes the address of the first box and adds the index times the size of one box: 1000 + 3 * 4. No searching and no checking is involved.
```

```quiz
q: A C program reads `scores[5]` from an array of five ints, built without any checker. What happens, and why is there no error?
a: It reads the four bytes that lie directly after the array, whatever they belong to, and goes on with that number. An array stores no length and the index is only arithmetic on an address, so nothing exists that could notice the index is too large.
```

```quiz
q: Python raises IndexError for `a[5]` on a list of five items, and C does not for an array of five. What does Python have that C lacks, and what does C gain by lacking it?
a: A Python list stores its length and compares every index with it before the access. A C array is only the values in a row. C saves that comparison on every access, which makes it faster, and leaves the checking to the programmer.
```

```quiz
q: In a C function, `int scores[5]` was made and `sizeof scores / sizeof scores[0]` is printed. What does it print, and why does this work although an array stores no length?
a: 5. `sizeof` is worked out by the compiler from the type `int [5]`: 20 bytes divided by 4. Nothing is looked up while the program runs, which is also why it only works where the compiler can see the array's type.
```

```quiz
q: A C loop over `int days[7]` is written `for (int i = 0; i <= 7; i++)`. How many rounds does it make, and what is wrong with the last one?
a: Eight rounds, with i from 0 to 7. The last one uses `days[7]`, one box past the end, which is undefined behaviour. The test must be `i < 7`.
```

```quiz
q: A C program writes to `mon[4]` in an array of four ints, and afterwards a different array holds a wrong value. How can a write to one array change another?
a: `mon[4]` is the address directly past the end of `mon`. If the compiler placed the other array directly after it in memory, that address is the other array's first box, so the write lands there.
```

## mistakes
- Using `scores[5]` as the last of five boxes. The last one is `scores[4]`; the index is the distance from the start.
- Writing `i <= 5` in the loop. That is one round too many. The usual form is `i < count`.
- Believing that a program which printed the right answer has no out of bounds access. The bytes past the end may hold a harmless value today. Only a checked build tells you.
- Taking `sizeof` of an array inside a function that was handed the array. There it measures an address, 8 bytes, as the lesson on pointers explains. Pass the count along with the array.
- Leaving an array without values and reading it. `int scores[5];` holds leftover bytes. Write `int scores[5] = {0};` to set every box to 0.

## recap
- An array is boxes of one type side by side. `a[i]` is the address of the first box plus `i` times the size of one box.
- The array stores no length, and C checks no index. An index out of bounds reads or writes memory that belongs to something else.
- The mistake may show no message at all, or show up in another line as a wrong value.
- The name of an array gives the address of its first box, and `sizeof a / sizeof a[0]` gives the count where the array was made.
- Your gcc line stops the program at an index out of bounds; the plain flags do not.

## next
Next, strings: text in C is an array of bytes, and only a zero byte says where it ends.
