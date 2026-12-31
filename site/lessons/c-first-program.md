---
id: c-first-program
title: A first C program
part: programming
order: 1160
minutes: 25
needs: [bash-exit-codes]
---
## idea
`python3 hello.py` starts the interpreter, and the interpreter reads your text and carries it out, on every run. The processor never follows your Python. It follows the interpreter, which works out at each step what a name means and what kind of value it holds. That costs time on every run, and a mistake in line 40 shows only when line 40 runs.

C moves that work to before the run.

```term compiler
a program that reads a whole source file and translates it into machine code, once. `gcc` is the C compiler on this PC.
```

```term machine code
the processor's own instructions, stored as bytes. It is the only thing a processor can follow.
```

```term executable
a file of machine code that the kernel can load into memory and start, such as `./hello`.
```

So there are two files: `hello.c`, the text you write, and `hello`, the program gcc makes from it. You run the second. It no longer needs gcc or the text, and it does not change when the text does: after every edit you build again.

A translation done once must know everything in advance. Three rules of the text follow from that.

- Every variable has a type, written before its name: `int day = 115;` makes a whole number. The type never changes, because the compiler has to know how many bytes each value takes.
- A statement ends with `;`. A block stands between `{` and `}`, and a test stands in round brackets: `if (day > 100) { ... } else { ... }`. Indentation is for people; the compiler ignores it.
- The run starts in a function named `main`. `int main(void)` takes nothing and gives back an `int`, and that number is the exit code bash keeps in `$?`.

`printf` prints. A `%d` in its text is a gap for a whole number, filled by the next argument. `\n` ends the line, because `printf` adds no line end by itself. `#include <stdio.h>` at the top tells the compiler what `printf` is.

A compiler that reads the whole file first can find mistakes before anything runs. gcc does so when asked, and in this track you always ask.

## example
Make the folder for this track, and look at two small settings files that are already in your home folder:

```bash
mkdir -p ~/code/c && cd ~/code/c
cat ~/.config/clangd/config.yaml ~/.clang-format
```

```output
# C files are read as C23, the C the course writes (bool, nullptr).
If:
  PathMatch: .*\.[ch]
CompileFlags:
  Add: [-std=c23]
# How a C file is laid out when the editor formats it on save.
IndentWidth: 4
BreakBeforeBraces: Linux
AllowShortFunctionsOnASingleLine: None
SortIncludes: Never
```

Both files are for clangd, the language server Neovim uses for C. It marks mistakes while you type and formats a C file each time you save. The first file tells it which C to expect in files that end in `.c` or `.h`; without it, clangd marks words of the newest C as errors. The second sets the layout: four spaces a level, a function's `{` on a line of its own, a short function not folded into one line, `#include` lines left in your order. With it a saved file keeps the layout printed here, so the line numbers in error messages agree. `.clang-format` counts for the folder it is in and every folder inside it, so in your home folder it covers all your C.

Now `nvim hello.c`. Type the program by hand:

```c
#include <stdio.h>

int main(void)
{
    int day = 115;
    printf("Day %d: hello from C\n", day);
    return 0;
}
```

Build it and run it. A `\` at the end of a line means the command goes on in the next line:

```bash
gcc -std=c23 -Wall -Wextra -Werror -g \
    -fsanitize=address,undefined -fno-sanitize-recover=all \
    -o hello hello.c
./hello
echo $?
```

```output
Day 115: hello from C
0
```

gcc printed nothing: a clean build is silent. `./hello` ran the new file, and `echo $?` showed what `main` returned.

Every word of the build command has a job. From here on it is called your gcc line; `Ctrl+R` and the letters `gcc` bring it back.

- `-std=c23` asks for the C of 2023.
- `-Wall -Wextra` turn on warnings: places where the text is legal C but probably not what you meant.
- `-Werror` refuses to build while there is a warning.
- `-g` stores line numbers in the program, for error reports and for the debugger.
- `-fsanitize=address,undefined` builds two checkers into the program. They watch it while it runs and stop it, naming the line, at a memory mistake or at an operation C gives no meaning to.
- `-fno-sanitize-recover=all` makes them stop at the first one.
- `-o hello` names the executable.

Now the case that surprises. Open `hello.c`, change 115 to 116, save, and run `./hello` without building:

```output
Day 115: hello from C
```

The text says 116 and the program says 115. `./hello` is a separate file of machine code, made from the text as it was. Build again and it prints 116.

Last, see what the warnings are for. Delete `, day` so the line reads `printf("Day %d: hello from C\n");`, and build. gcc answers, shortened here:

```output
hello.c: In function 'main':
hello.c:6:18: error: format '%d' expects a matching 'int' argument
    6 |     printf("Day %d: hello from C\n");
      |                 ~^
      |                  |
      |                  int
hello.c:5:9: error: unused variable 'day' [-Werror=unused-variable]
```

`hello.c:6:18` is the file, the line and the column. This is legal C. Build it with no flags at all, `gcc -o hello2 hello.c`, and it builds in silence; `./hello2` then prints a different meaningless number on each run, such as `Day -248054536`. `printf` took four bytes from the place where the argument should have been. `-Wall` notices, and `-Werror` makes you fix it now. Put `, day` back, build with your gcc line, and remove the other one with `rm hello2`.

## deeper
Here are both ways of running a program, side by side:

```picture
 Python                           C

 hello.py   (text)                hello.c   (text)
     |                                |
     |  every run                     |  once: gcc
     v                                v
 python3 reads the text,          hello     (machine code)
 decides, then acts                   |
     |                                |  every run
     v                                v
 the processor follows            the processor follows
 python3's machine code           hello's own machine code
```

`python3` is itself an executable of machine code, and it was written in C. When you run a Python file, the processor follows the interpreter's instructions, and the interpreter follows yours. When you run `./hello`, nothing stands between: the kernel copies the file into memory, as it does for `ls`, and the processor starts at its first instruction.

You can look at the result. `file hello` reports an `ELF 64-bit` executable for `x86-64`, the kind of processor in this PC. `od -A d -t x1 hello | head -n 2` shows its first bytes, and it is not text: after the four bytes `7f 45 4c 46` that mark an executable come numbers meant for the kernel and the processor. `ls -l hello` shows about 30,000 bytes for a program of one line; most of that is the two checkers and the line numbers `-g` stored.

Two things follow from translating first. The machine code is made for one kind of processor and one kind of system; it would not start on a phone. And whole classes of mistakes are found before the run: a misspelt name, a missing argument, a text handed over where a number belongs. Python finds those only when the line runs.

One part of the story is left for later lessons. `hello` does not contain `printf`. That function lives in a library every program shares, and the kernel loads it with your program. The lesson on linking opens that up.

## exercise
Work in `~/code/c` with `hello.c`.

1. Predict first: you change `return 0;` to `return 3;` and build. What does `echo $?` print after `./hello`? And does `./hello && echo fine` print `fine`? Try both.
2. Under the `printf` line, add a test: if `day` is more than 100, print `past the hundredth day`, otherwise print `still early`. Build and run.
3. Change one thing and predict again: set `day` to 99, save, and run `./hello` before you build. Which of the two lines appears? Then build and run.
4. Delete the `;` after `int day = 99`. Build, and read the message. Which line does gcc name, and why that one? Put the `;` back and set the return value to 0 again.

```hint
The exit code is whatever main returns, and && runs its right side
only after a 0. The test is written
if (day > 100) { ... } else { ... } with one printf in each block.
For step 4, ask where gcc first notices that something is missing.
```

```answer
1. echo $? prints 3. ./hello && echo fine prints only the Day line:
   && runs its right side after an exit code of 0, and main gave 3.
   The $ of your prompt turns red for the same reason.

2. hello.c:

   #include <stdio.h>

   int main(void)
   {
       int day = 116;
       printf("Day %d: hello from C\n", day);
       if (day > 100) {
           printf("past the hundredth day\n");
       } else {
           printf("still early\n");
       }
       return 3;
   }

   Day 116: hello from C
   past the hundredth day

3. Before the build: "past the hundredth day". The executable was
   made when day was 116, and nothing has changed it. After the
   build: "Day 99: hello from C" and "still early".

4. hello.c:6:5: error: expected ',' or ';' before 'printf'

   gcc names line 6, the line after the mistake. Line ends mean
   nothing to it, so the statement might have gone on; only at the
   word printf was it sure that a ; is missing. Look at the end of
   the line above the one it names.
```

## quiz
```quiz
q: You change a number in hello.c, save it, and run `./hello`. The program still prints the old number. Why?
a: `./hello` is a separate file of machine code that gcc made from the text as it was. Saving the text does not change it. The program has to be built again with gcc.
```

```quiz
q: A C program's `main` ends with `return 3;`. What does bash see, and what does `./prog && echo ok` print?
a: The value main returns becomes the program's exit code, so `$?` is 3. `&&` runs its right side only after an exit code of 0, so `ok` is not printed.
```

```quiz
q: What is the difference between how the processor runs a Python file and how it runs a compiled C program?
a: For Python the processor runs the interpreter, and the interpreter reads the text and carries it out on every run. A C file is translated once by the compiler into machine code, and the processor follows that machine code directly.
```

```quiz
q: A C file calls `printf("Day %d\n");` with no value for the `%d`. Built with plain `gcc` and no flags it builds and prints a random-looking number. Why is the build command in this course given `-Wall -Werror`?
a: The line is legal C, so the compiler accepts it, and printf reads bytes from where the argument should have been. `-Wall` makes gcc report such likely mistakes, and `-Werror` refuses to build until they are fixed, so the bug never reaches a run.
```

```quiz
q: gcc reports `expected ';' before 'printf'` and names line 6, but line 6 looks correct. Where is the mistake likely to be, and why?
a: At the end of line 5. Line ends mean nothing to the compiler, so it notices the missing `;` only when it reaches the next word, which is on the following line.
```

```quiz
q: An executable built by gcc on this PC is copied to a machine with another kind of processor. Will it run, and why?
a: No. The file holds machine code, the instructions of one kind of processor. The C text could be compiled again there, but the executable itself only fits the processor and system it was built for.
```

## mistakes
- Running `./hello` after a change without building. You run the old program. The same happens after a build that failed with an error: gcc made no new file, and the old one is still there.
- Leaving out a `;`. gcc reports it at the next word, often one line further down. Look at the line above the one it names.
- Passing fewer values than there are `%d` gaps. `printf` reads whatever bytes lie where the argument should be. With your gcc line the build stops; pass one value for each gap.
- Reading only the last line of gcc's output. The first error is the real one; later ones often follow from it. Fix the first and build again.
- Building with a shorter command to save typing. Without `-Wall -Wextra -Werror` and the checkers, the mistakes the next lessons are about pass in silence.

## recap
- gcc translates the whole text into machine code once; the processor then runs that file directly, with no interpreter between.
- The text and the executable are two files. After every change to the text, build again.
- In C every variable has a fixed type, statements end with `;`, blocks stand in `{ }`, and the run starts in `main`, whose return value is the exit code.
- Your gcc line turns likely mistakes into build errors and builds two checkers into the program that stop it at a memory mistake.

## next
Next, types: how many bytes a value takes in memory, and how the same bytes can be read in more than one way.
