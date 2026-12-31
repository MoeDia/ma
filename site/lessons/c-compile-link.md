---
id: c-compile-link
title: Preprocess, compile, link: one program
part: programming
order: 1260
minutes: 26
needs: [c-memory-bugs]
---
## idea
So far every program was one `.c` file. A real program is many files, so that each part can be read, changed and built without the rest. That raises a question. `main.c` calls `average`, which lives in `score.c`. gcc builds each `.c` file alone and never looks into another. How does the call find the function?

The answer is that `gcc main.c score.c` is four steps, not one:

1. Preprocess: every `#include` line is replaced by the text of the file it names.
2. Compile: each `.c` file, with what was pasted in, becomes assembly: the processor's instructions as text.
3. Assemble: the assembly becomes an object file.
4. Link: the object files are joined, and every hole is filled.

```term object file
one `.c` file turned into machine code, a `.o`. A call to a function that lives in another file is left as a hole with the function's name on it.
```

```term linker
the program, `ld`, that joins object files into one executable and fills each hole with the address of the function it names. gcc runs it for you.
```

In step 2 the compiler meets `average(week, 5)` without ever seeing the function. It must still check the call and prepare the hole, so it needs to know what the function takes and what it gives back. A line that says only that is a declaration.

```term declaration
a function's return type, name and arguments, ended by `;` with no body. It is a promise that the function exists somewhere.
```

```term definition
the function itself, with its body. Each function has exactly one, in one `.c` file.
```

```term header
a `.h` file of declarations. Every `.c` file that includes it gets the same promises pasted in.
```

So `score.h` holds the promise, `score.c` keeps it, and both `main.c` and `score.c` include `score.h`. Because `score.c` includes it too, the compiler sees the promise beside the real function and stops the build if they disagree.

Each step has its own errors, so the message tells you which step failed. A misspelt function stops the compiler: `implicit declaration of function`. A `.c` file missing from the gcc line stops the linker: `undefined reference`.

## example
One program in three files, in `~/code/c`. `score.h` makes the promise:

```c
#ifndef SCORE_H
#define SCORE_H

int average(const int *scores, int count);

#endif
```

`score.c` keeps it:

```c
#include "score.h"

int average(const int *scores, int count)
{
    int sum = 0;
    for (int i = 0; i < count; i++) {
        sum += scores[i];
    }
    return sum / count;
}
```

`main.c` uses it:

```c
#include <stdio.h>
#include "score.h"

int main(void)
{
    int week[] = {1200, 1208, 1215, 1199, 1230};
    printf("average %d\n", average(week, 5));
    return 0;
}
```

Build both `.c` files with your gcc line, ending in `-o main main.c score.c`, and run `./main`:

```output
average 1210
```

Quotes in `#include "score.h"` mean "look in this folder first"; angle brackets mean "look where the system's headers are", such as `/usr/include`. The three lines `#ifndef`, `#define` and `#endif` are an include guard: the first time the file is pasted, `SCORE_H` is not yet defined, so the text is kept and the name is defined. Pasted a second time into the same file, the text is skipped. Every header gets one, named after its file.

Now watch the steps one at a time. `-E` stops gcc after step 1, and `-P` leaves out the line markers it adds:

```bash
gcc -std=c23 -E -P score.c
```

```output
int average(const int *scores, int count);
int average(const int *scores, int count)
{
    int sum = 0;
    for (int i = 0; i < count; i++) {
        sum += scores[i];
    }
    return sum / count;
}
```

The first line is `score.h`, pasted in. The guard lines are gone: they were orders to the preprocessor, not C.

`-c` stops after step 3, with an object file. The short flags below leave out the checkers, which would add many names of their own to the list. `nm` prints the names in an object file:

```bash
gcc -std=c23 -Wall -Wextra -Werror -c main.c
gcc -std=c23 -Wall -Wextra -Werror -c score.c
nm main.o
```

```output
                 U average
0000000000000000 T main
                 U printf
                 U __stack_chk_fail
```

`T` marks a function this file defines. `U` means undefined: a hole. `main.o` holds `main` and three holes. The last one is a guard gcc adds to a function that holds an array; like `printf`, it lives in the C library.

Now the case that surprises. Both files compiled without a word. Link `main.o` alone:

```bash
gcc -o main2 main.o
```

```output
/usr/bin/ld: main.o: in function `main':
main.c:(.text+0x47): undefined reference to `average'
collect2: error: ld returned 1 exit status
```

The complaint comes from `ld`, not from the compiler. The compiler was content with the promise. Only the linker goes looking for the function, and no object it was given defines that name. `gcc -o main2 main.o score.o` gives it both, and `./main2` prints the average.

## deeper
An object file is machine code plus a table of names: the ones it defines and the ones it needs. The linker lays the objects end to end, so every function gets its final address, then writes those addresses into the holes.

```picture
 main.o                          score.o
 +--------------------------+    +--------------------------+
 | main:                    |    | average:                 |
 |   call [average]   hole  |    |   ...                    |
 |   call [printf]    hole  |    +--------------------------+
 +--------------------------+     names: T average
  names: T main
         U average  U printf

                 ld joins them and fills the holes
                               |
                               v
 main   +-------------------------------------------------+
        | main: ... call average ...    average: ...      |
        +-------------------------------------------------+
        printf: still a name, filled when the program starts
```

Two facts follow from this picture.

The table holds names and nothing else: no argument types, no return type. The linker cannot check a promise. If `main.c` did not include the header and declared `double average(const int *scores, int count);` by hand, both files would compile and link, and the program would print a meaningless number: `main` would look for a `double` where `average` never put one. Including the one header in both files is what closes that gap.

`printf` is not copied into your program. It lives in the C library, the file `/usr/lib/libc.so.6`, which nearly every program on this PC shares. The executable records only the name and the library. When the program starts, a loader maps the library into memory and fills the last holes. `ldd ./main2` lists the libraries a program will load. This is why one updated package can fix a bug in every program at once: they all load the same file.

It also explains what `#include <stdio.h>` did in your first program. It pasted the declaration of `printf`, and several hundred other lines, into your file. `gcc -std=c23 -E main.c | wc -l` counts them.

## exercise
Work in `~/code/c` with the three files.

1. Predict first: if you delete the line `#include "score.h"` from `main.c`, which of the four steps complains, and with which message? Try it with the first `-c` line of the example, then put the line back.
2. Add `best`: it takes the same two arguments and gives the highest score. Declare it in `score.h`, define it in `score.c`, and print it from `main` under the average. Build with your gcc line and run. It must print two lines: `average 1210`, then `best 1230`.
3. Predict the letters, then check: build both objects with the `-c` lines of the example and run `nm main.o` and `nm score.o`. Which names are `U` and which are `T` in each?
4. Change one thing and predict again: move the whole definition of `best`, with its body, out of `score.c` and into `score.h` in place of its declaration. Build both objects, then link them with `gcc -o main2 main.o score.o`. Which step complains, and why? Move the function back afterwards and build once more with your gcc line.

```hint
In score.h, under average's line: `int best(const int *scores, int count);`. In score.c: `int top = scores[0];`, then a loop from 1 that keeps the bigger one, then `return top;`. For step 4, ask how many object files now hold a function named best.
```

```answer
1. The compiler, step 2. With no declaration pasted in it has never
   heard of the name:
   error: implicit declaration of function 'average'

2. score.h:

   #ifndef SCORE_H
   #define SCORE_H

   int average(const int *scores, int count);
   int best(const int *scores, int count);

   #endif

   Add to score.c:

   int best(const int *scores, int count)
   {
       int top = scores[0];
       for (int i = 1; i < count; i++) {
           if (scores[i] > top) {
               top = scores[i];
           }
       }
       return top;
   }

   Add to main.c, under the first printf:

       printf("best %d\n", best(week, 5));

3. nm main.o: U average, U best, T main, U printf, U __stack_chk_fail.
   nm score.o: T average, T best. main.o needs two names that
   score.o defines, so the linker can fill both holes.

4. Both objects compile. The linker stops:
   multiple definition of `best'
   The header is pasted into main.c and into score.c, so each object
   now holds its own copy of the function, and the linker cannot
   choose between two functions of one name. The include guard does
   not help: it only stops a second paste into the same file. Bodies
   belong in one .c file; headers hold promises.
```

## quiz
```quiz
q: A C program is built from main.c and score.c, and main.c calls a function defined in score.c. Both files compile, but the build ends with `undefined reference`. Which step failed, and what is the usual cause?
a: The link step. The compiler only needs a declaration, so each file compiled. The linker then looked for the function's code and found no object file that defines it, usually because a `.c` or `.o` file was left off the gcc line.
```

```quiz
q: In C, what is the difference between a function's declaration and its definition, and where does each belong?
a: The declaration is the return type, name and arguments with no body: a promise, kept in a header so every file sees the same one. The definition is the function with its body, and it lives in exactly one `.c` file.
```

```quiz
q: In a C program, score.h declares the functions that score.c defines. Why should score.c include score.h itself, although it already contains those functions?
a: So the compiler sees each declaration next to the real definition and stops the build if they disagree. The linker cannot catch that later: it matches names only and knows nothing of types.
```

```quiz
q: What does `#include "score.h"` do, and in which step of the build?
a: The preprocessor, in the first step, replaces the line with the whole text of score.h. The compiler never sees the `#include` line, only the pasted text.
```

```quiz
q: `nm main.o` shows `U printf`. The finished program still has no copy of printf inside it. How does the call work when the program runs?
a: printf lives in the shared C library, libc.so.6. The executable records the name and the library; when the program starts, a loader maps the library into memory and fills the hole with printf's address.
```

```quiz
q: A function's whole body is written in a header that two `.c` files include. What happens at the build, and why does the include guard not prevent it?
a: The linker stops with `multiple definition`, because each object file holds a copy of the function. The guard only stops the header being pasted twice into one `.c` file; here it is pasted once into each of two files.
```

## mistakes
- Putting a function's body in a header. Every `.c` file that includes it gets a copy, and the linker finds the name twice: `multiple definition`. Keep bodies in one `.c` file.
- Leaving a `.c` file off the gcc line. Each file still compiles, then the linker says `undefined reference`. Read who complains: `ld` means a name is missing or doubled, not that your C is wrong.
- Declaring another file's function by hand in place of including its header. When the function changes, your copy of the promise does not, and nothing warns you.
- Writing a header with no include guard. Pasted twice into one file by way of two other headers, a value it defines, such as a `static const` table, is defined twice and the compiler stops with `redefinition`.
- Looking for the fault in the wrong file. An error with a line number such as `main.c:7` comes from the compiler; one that names `ld` and a `.o` file comes from the linker.

## recap
- One gcc line is four steps: preprocess (paste the headers), compile (C to assembly), assemble (to an object file), link (join the objects).
- Each `.c` file is compiled alone. A header gives it the declarations of what lives elsewhere, and the linker later joins each call to its definition by name.
- The compiler checks types; the linker checks only that every name is defined exactly once. Include the same header in the file that calls and the file that defines.
- `-E` stops after the paste, `-c` after the object file, and `nm` shows which names an object defines (`T`) and which it still needs (`U`).

## next
Next, a look at assembly: what step 2 writes, and what the processor is really told to do.
