---
id: c-undefined-behaviour
title: What C does not promise
part: programming
order: 1252
minutes: 28
needs: [c-memory-bugs]
---
## idea
You have met the words undefined behaviour five times: adding 1 to the largest `int`, an index past an array, following `nullptr`, reading a freed block, using a variable never written. Each time a checker stopped the run, and it was easy to think of these as "the program reads some junk". The last lesson already showed more than that: one use after free printed 7 in a plain run and 1230 under valgrind. This lesson explains how one program can give two answers, and why it is worse than junk.

C's rules say, for every operation, what it does. For a list of cases they say nothing at all. Those cases are undefined behaviour, and the important part is what that means for the two sides.

You, the programmer, promise that it never happens. The compiler is allowed to rely on that promise. It does not have to check it, and it may build the program as if the case were impossible. If you break the promise, whatever the program does is correct as far as C is concerned: a wrong number, a crash, an endless loop, or the answer you hoped for.

Why would a language leave holes like this? For speed. A check before every sum and every index costs instructions, and C was made to produce the instructions you asked for and no others. And a compiler that may assume "this sum never overflows" can make the code shorter.

```term optimisation
work the compiler does to make a program faster or smaller without changing what a correct program does. `-O2` asks gcc for a great deal of it. `-O0`, the default and what your builds used so far, asks for none: each statement is translated by itself, as written.
```

The words "a correct program" carry the weight. With `-O2`, gcc reasons about the whole function and uses your promises in that reasoning. A program that keeps them behaves the same at every level. A program that breaks one can change its answer with a flag, a compiler update or another PC.

```term UBSan
the second checker in your gcc line, built in by `-fsanitize=undefined`. Before each operation that could be undefined it tests the real values, and stops the run with `runtime error:` and the line.
```

## example
In `~/code/c`, make `more.c`. `can_grow` should say whether a counter has room for one more:

```c
#include <limits.h>
#include <stdio.h>

bool can_grow(int n)
{
    int next = n + 1;
    return next > n;
}

int main(void)
{
    printf("can 5 grow? %d\n", can_grow(5));
    printf("can the top grow? %d\n", can_grow(INT_MAX));
    return 0;
}
```

`INT_MAX` from `<limits.h>` is the largest `int`. Build with the plain flags and run. Then build once more with ` -O2` added, and run again:

```bash
gcc -std=c23 -Wall -Wextra -Werror -g -o more more.c
./more
gcc -std=c23 -Wall -Wextra -Werror -g -O2 -o more more.c
./more
```

```output
can 5 grow? 1
can the top grow? 0
can 5 grow? 1
can the top grow? 1
```

One file, two answers, and gcc was silent both times. Without optimisation the processor did the sum, the bits wrapped round to a negative number, and the comparison said no. That looked like a working test. With `-O2`, gcc reasoned: `n + 1` on an `int` never overflows, the programmer promised. Then `n + 1` is always greater than `n`, the function always returns `true`, and no sum is needed. Both programs are correct translations, because the second call broke the promise.

Now build with your gcc line and run:

```output
can 5 grow? 1
more.c:6:9: runtime error: signed integer overflow: 2147483647 + 1 cannot
be represented in type 'int'
```

The message is one line on the screen. UBSan tested the two real numbers before the sum and stopped. The honest test asks before the step, not after it: `return n < INT_MAX;` is defined for every `n`, and gives the same answer at every level.

Now the case that surprises. Make `find.c`. `table` is written outside every function, so it lives for the whole run. `has` should say whether a value is in it, and its loop goes one round too far:

```c
#include <stdio.h>

int table[4] = {3, 1, 4, 1};

bool has(int value)
{
    for (int i = 0; i <= 4; i++) {
        if (table[i] == value) {
            return true;
        }
    }
    return false;
}

int main(void)
{
    printf("has 4: %d\n", has(4));
    printf("has 9: %d\n", has(9));
    return 0;
}
```

Build and run it both ways, as you did with `more.c`. Predict the second pair of lines:

```output
has 4: 1
has 9: 0
has 4: 1
has 9: 1
```

With `-O2` the program says that 9 is in a table of 3, 1, 4 and 1. Follow the compiler's reasoning. The loop can only end in two ways: a match returns `true`, or `i` reaches 4 and `table[4]` is read. Reading `table[4]` is undefined, so it never happens, so a match is always found first. The function therefore always returns `true`, and that is all the machine code of `has` now does. The plain build read the four bytes behind the table, found something that was not 9, and gave the answer you expected, by luck. With your gcc line the run stops:

```output
has 4: 1
find.c:8:18: runtime error: index 4 out of bounds for type 'int [4]'
```

## deeper
C sorts every operation into one of three kinds, and you have seen all three:

```picture
 kind              example                      the compiler

 defined           255 + 1 in a uint8_t is 0    must do exactly this,
                   7 / 2 is 3                   at every -O level

 the system's      an int has 4 bytes here      picks one answer and
 choice            the low byte comes first     keeps to it

 undefined         INT_MAX + 1                  may assume it never
                   table[4] of four boxes       happens, and build
                   *p after free(p)             on that
                   a variable never written
```

The third row is not "gives a random value". The compiler reasons from it, and the reasoning spreads: in `find.c` one bad read in the last round removed the whole loop, including rounds that were fine. A deleted test or a loop that never ends can sit far from the line that broke the promise. This is why such a bug must be fixed even when the program seems to work: it works with this compiler, at this level, today.

The three guards differ in what they can see. Warnings read the text and catch what is visible there. They see further with `-O2`, because gcc then studies the program more closely: the `after.c` of the last lesson, which built with the plain flags, stops at `-O2` with `pointer 'best' may be used after 'free'`. UBSan and ASan check real values while the program runs, so they catch what no reading of the text can know, and miss every path a run does not take. valgrind covers what neither marks, such as a variable never written.

The same trade stands behind Python, turned round. Python defines everything: a sum that grows too large gets more bytes, an index too far raises IndexError. The checks that make this true run at every step, which is a large part of why Python is slower. C leaves the checks out and hands the duty to you.

Where the simple story ends: the checkers cost speed, so a program that is finished is often built with `-O2` and without them. All the testing has to come first. Build with your gcc line while you work, run everything you can think of, and only then build the fast version.

## exercise
Work in `~/code/c`.

1. Type this into `dbl.c`. It doubles a number until it stops being positive. Predict what it prints with the plain flags, then build and run.

```c
#include <stdio.h>

int main(void)
{
    int steps = 0;
    for (int n = 1; n > 0; n *= 2) {
        steps++;
    }
    printf("%d steps\n", steps);
    return 0;
}
```

2. Change one thing and predict again: build with ` -O2` added to the plain flags, and run. If nothing appears, `Ctrl+C` ends the program. Explain what gcc concluded about the test `n > 0`.
3. Build with your gcc line and run. Which operation is reported, and with which two numbers?
4. Repair it with a type whose wrap is defined: make `n` an `unsigned int` and the test `n != 0`. Build with the plain flags, with `-O2`, and with your gcc line. Do the three agree?
5. Predict, then try: build `uninit.c` from the last lesson with `-O2` added to the plain flags. What does it print for day 6, and why that number?

```hint
At -O0 the sum is really done: after 1073741824 the next doubling
does not fit and the bits come out negative. At -O2, ask what the
compiler may assume about a positive int that is only ever doubled.
For step 5: when is minutes allowed to be read?
```

```answer
1. 31 steps. n runs through 1, 2, 4 and so on up to 1073741824.
   The next doubling does not fit in an int; the bits that result
   are a negative number on this PC, and the loop ends.

2. Nothing is printed and the program never ends. gcc reasoned: n
   starts positive, and doubling an int never overflows, because
   that was promised. So n stays positive, n > 0 is always true,
   and the test can go. What is left is a loop with no way out.

3. dbl.c:6:30: runtime error: signed integer overflow:
   1073741824 * 2 cannot be represented in type 'int'

   The multiplication in the loop's third part, in round 31.

4. All three print 32 steps. An unsigned int wraps round by rule:
   after 2147483648 the next doubling is 0, and the loop ends.
   Nothing is undefined, so the compiler has nothing to assume and
   every build must do the same.

5. day 2: 25 minutes
   day 6: 25 minutes

   Reading minutes is only allowed after it was written, and it is
   written only in the branch that sets 25. So gcc may assume that
   branch always ran, and it built a function that returns 25. The
   plain build printed a leftover number; this one prints a number
   that looks right. Neither is correct, and no warning appeared.
```

## quiz
```quiz
q: In C, what does "undefined behaviour" mean for the programmer, and what does it mean for the compiler?
a: The programmer promises that the operation never happens. The compiler may rely on that: it need not check, and it may build the program as if the case were impossible. If it happens anyway, any result is allowed.
```

```quiz
q: A C function tests for overflow with `int next = n + 1; return next > n;`. Built with `-O2` it returns true even for the largest int. Why, and how is the test written correctly?
a: Signed overflow is undefined, so the compiler assumes `n + 1` never overflows. Then `n + 1 > n` is always true and the comparison is removed. Ask before the step: `return n < INT_MAX;` uses no operation that can be undefined.
```

```quiz
q: The same C file prints one answer when built with `-O0` and another with `-O2`, and gcc gives no warning either time. What does that tell you about the program?
a: That it contains undefined behaviour. Optimisation must not change what a correct program does. A difference means the program breaks a promise, and each build is one of the many results C allows for it.
```

```quiz
q: A C loop searches an array of four ints with `for (int i = 0; i <= 4; i++)` and returns true on a match, false after the loop. Built with `-O2`, the function returns true for every value. Follow the compiler's reasoning.
a: The loop ends either by a match or by reaching i = 4, where it reads one past the array. That read is undefined, so the compiler assumes it never happens. Then a match must always come first, and the function can return true without looking.
```

```quiz
q: In C, adding 1 to the largest `unsigned int` gives 0 at every optimisation level, while adding 1 to the largest `int` may give different results. What is the difference?
a: Unsigned arithmetic is defined to wrap round, so every build must produce 0. Signed overflow is undefined, so the compiler may assume it never happens and build on that, and the result depends on what it made of the rest of the code.
```

```quiz
q: A C program passes all its tests when built with `-fsanitize=undefined`. Why is that still no proof that it is free of undefined behaviour?
a: The checker tests the real values of the operations a run carries out. A path that no test takes, or values that no test supplies, are never examined. It finds what happens, not what could happen.
```

## mistakes
- Saying "it works, so it is fine" of a program with undefined behaviour. It works with this compiler and these flags. `-O2`, an update or another PC may give a different program.
- Testing for overflow after the sum, as in `if (n + 1 < n)`. The sum is the undefined step, and the compiler may delete the test. Compare before: `if (n == INT_MAX)`.
- Expecting undefined behaviour to give a random value in one place. The compiler reasons from it, and a test or a loop far from the faulty line can change.
- Trying a program only with the plain flags at `-O0`. Build with your gcc line, and build once with `-O2` as well: the warnings see more there.
- Turning `-Werror` off because a new warning is in the way. The warning is gcc telling you what it noticed. Read it and fix the line.

## recap
- Undefined behaviour is a promise: the programmer says it never happens, and the compiler builds the program on that.
- A correct program behaves the same at `-O0` and `-O2`. One that breaks a promise can change its answer, lose a test, or never end.
- C defines some things exactly, such as unsigned wrap, leaves some to the system, such as the size of an `int`, and leaves some undefined, such as signed overflow and every use of memory that is not yours.
- Warnings read the text, UBSan and ASan check the values of a real run, and valgrind watches every byte. Each sees what the others miss, and none sees a path that never ran.
- Ask before the step: compare with the limit before adding, and with the count before indexing.

## next
Next, preprocess, compile, link: what gcc really does in its steps, and how several files become one program.
