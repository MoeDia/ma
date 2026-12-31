---
id: c-config-header
title: Settings in a header: config.h
part: programming
order: 1300
minutes: 25
needs: [c-make]
---
## idea
Most programs read their settings from a file each time they start, as the lesson on settings showed for this PC. That takes code: open the file, read its lines, understand them, complain about a mistake, cope with a file that is missing. For a small program, that code can be longer than the program itself.

There is another answer. The settings are C. They sit in a header named `config.h`, the compiler builds them into the program, and changing a setting means editing the header and running `make`. Nothing is read at start, and the compiler checks every setting. The price is that a change needs the source and a compiler, which suits small tools you build yourself.

The pattern has three parts:

- `greet.c` defines the types and does the work. It includes `config.h` at the place where the settings belong.
- `config.def.h` holds the defaults.
- The Makefile copies `config.def.h` to `config.h` only when `config.h` is missing. So `config.h` is yours, and new defaults never overwrite it.

The settings lean on two things. The first is the preprocessor's `#define`.

```term macro
a name that `#define` gives to a piece of text. The preprocessor replaces the name by the text wherever it appears, before the compiler sees the file.
```

`#define GREEN "\033[32m"` makes `GREEN` stand for a string: the code a terminal reads as "switch to green". A macro can take an argument: `LENGTH(X)` becomes `(sizeof X / sizeof X[0])`, the count of any array.

The second is a table: an array of structs, filled with designated initializers. The program walks the table and keeps the last greeting whose hour has begun. Adding a greeting is then adding a line of data, and no code changes.

One word has a new meaning here. Inside a function, `static` made a variable last for the whole run. In front of a variable outside every function, `static` means private to this `.c` file: the linker never sees the name. Each setting is `static const`: private, and never changed while the program runs.

## example
Make a folder for the program:

```bash
mkdir -p ~/code/c/greet && cd ~/code/c/greet
```

`greet.c`:

```c
#include <stdio.h>
#include <time.h>

#define GREEN "\033[32m"
#define BLUE "\033[34m"
#define PLAIN "\033[0m"
#define LENGTH(X) (sizeof X / sizeof X[0])

struct greeting {
    int from;
    const char *text;
};

#include "config.h"

int main(void)
{
    time_t now = time(nullptr);
    int hour = localtime(&now)->tm_hour;
    const char *text = greetings[0].text;
    for (size_t i = 0; i < LENGTH(greetings); i++) {
        if (hour >= greetings[i].from) {
            text = greetings[i].text;
        }
    }
    printf("%s%s, %s%s\n", color, text, name, PLAIN);
    return 0;
}
```

`config.def.h`:

```c
static const char *name = "friend";
static const char *color = GREEN;
static const struct greeting greetings[] = {
    {.from = 0, .text = "Good night"},
    {.from = 5, .text = "Good morning"},
    {.from = 12, .text = "Good afternoon"},
    {.from = 18, .text = "Good evening"},
};
```

`Makefile`, each recipe line starting with a Tab:

```text
CC = gcc
CFLAGS = -std=c23 -Wall -Wextra -Werror -g

greet: greet.c config.h
	$(CC) $(CFLAGS) -o greet greet.c

config.h:
	cp config.def.h config.h

clean:
	rm -f greet

.PHONY: clean
```

Build and run:

```bash
make
./greet
```

```output
cp config.def.h config.h
gcc -std=c23 -Wall -Wextra -Werror -g -o greet greet.c
Good morning, friend
```

The greeting is green and depends on the hour of your clock. `time` gives the seconds since the start of 1970, and `localtime` turns them into this PC's date and hour. `make` saw that `greet` needs `config.h`, found no such file, and ran the rule that makes one by copying the defaults. Then it compiled.

See the paste for yourself. `-E` stops after the preprocessor, and `grep` keeps two of its lines:

```bash
gcc -std=c23 -E -P greet.c | grep "static const char"
```

```output
static const char *name = "friend";
static const char *color = "\033[32m";
```

The lines of `config.h` stand inside `greet.c`, and `GREEN` has already been replaced by its text. The compiler sees one file.

Now the case that surprises. Open `config.def.h`, change `friend` to `traveller`, save and run `make`:

```output
make: 'greet' is up to date.
```

Nothing was built, and `./greet` still says `friend`. `greet.c` includes `config.h`, not `config.def.h`, and no rule names the defaults as a prerequisite of anything. They are used once, to make a `config.h` that does not exist yet. Change the word back.

## deeper
```picture
 config.def.h --- cp, only when config.h is missing ---> config.h
                                                             |
 greet.c ------ #include "config.h" pastes it in <-----------+
    |
    v  gcc
  greet        the settings are bytes inside the program
```

The rule `config.h:` has no prerequisites. `make` asks its one question, whether the target is missing or older than a prerequisite, and for a file that exists the answer is always no. It is the behaviour that broke `clean` when a file of that name existed, used here on purpose: once you have a `config.h`, `make` never touches it again.

The settings end up in the executable. `strings greet | grep Good` prints the four greetings out of the program file. And the program reads no settings when it starts: `strace -e trace=openat ./greet` shows three files being opened, the two the loader needs and `/etc/localtime` for the hour. A setting cannot be missing or unreadable at run time, because there is nothing to read.

This header is a different kind from `score.h`. That one held promises and could be pasted anywhere, any number of times. This one is a piece of the program cut out, and it is pasted exactly once, at a place that matters: it uses `struct greeting` and `GREEN`, so the `#include` must come after both. Move it to the top of `greet.c`, and the compiler stops at names it has not met yet.

Because the settings are C, the compiler checks them like any other code. A greeting with `.from = "five"` is refused at build time with a message that names `config.h` and the line. A program that reads a settings file can only find such a mistake while it runs.

The limit is the same fact seen from the other side. One build has one set of settings, and whoever wants others needs the source, a compiler and a minute. Programs that many people share with different wishes read a file.

## exercise
Work in `~/code/c/greet`.

1. Predict first: after you save a change to `config.h`, which commands will `make` run, and will the `cp` line be among them? Then make the program yours, in `config.h` only: put another word in place of `friend`, make the colour blue, and add a last greeting, `Time to sleep`, from 22 o'clock. Run `make` and `./greet`.
2. Test another hour without waiting for it. The C library takes the place whose clock it uses from the variable `TZ`. Run `TZ=Asia/Tokyo date` to see the hour there, predict the greeting, then run `TZ=Asia/Tokyo ./greet`.
3. Change one thing and predict again: in `config.h`, write `.from = "five"` in the morning line. When does the mistake show: at `make`, or when `./greet` runs in the morning? Try it, then put the 5 back.
4. Explain the surprise of the example in your own words, then answer: what would you type to start again from the defaults, and what would you lose?

```hint
A new line goes at the end of the table, because the table must stay in the order of the hours: `{.from = 22, .text = "Time to sleep"},`. The colour is the macro BLUE. For step 1, ask make's question about config.h: is it missing?
```

```answer
1. config.h, for a reader who chose the word "reader":

   static const char *name = "reader";
   static const char *color = BLUE;
   static const struct greeting greetings[] = {
       {.from = 0, .text = "Good night"},
       {.from = 5, .text = "Good morning"},
       {.from = 12, .text = "Good afternoon"},
       {.from = 18, .text = "Good evening"},
       {.from = 22, .text = "Time to sleep"},
   };

   make runs only the gcc line: config.h is a prerequisite of greet
   and is now newer than it. The cp line does not run, because
   config.h exists. ./greet prints the greeting for this hour in
   blue, and "Time to sleep, reader" after 22 o'clock.

2. The greeting follows the hour that date printed for that place:
   at 13 o'clock there, "Good afternoon". The program did not
   change; localtime asked the C library for the local hour, and
   TZ told the library which place is local.

3. At make. gcc refuses to put a string where the struct has an
   int and names the file and the line:
   config.h:5:14: error: initialization of 'int' from 'char *' ...
   No program is built, so there is nothing that could fail later.

4. greet.c includes config.h. config.def.h is only the source of
   the first copy, and the copy rule runs only while config.h is
   missing. To start again: rm config.h, then make, which copies
   the defaults once more. You lose every setting you made in
   config.h, so keep a copy of it if it took work.
```

## quiz
```quiz
q: A small C program keeps its settings in config.h, which the Makefile creates by copying config.def.h only when config.h does not exist. You edit config.def.h and run make. Nothing is rebuilt. Why?
a: The program includes config.h, and only config.h is a prerequisite of the program. config.def.h is used once, to create a missing config.h; when that file exists its rule has nothing to do, so a change to the defaults reaches nothing.
```

```quiz
q: What does the C preprocessor do with a macro defined as `#define GREEN "\033[32m"`, and when?
a: Before the compiler runs, it replaces every later appearance of the name GREEN in the file by the text "\033[32m". The compiler never sees the name, only the string.
```

```quiz
q: A program's settings are C code in a header that is compiled in, and one setting has the wrong type, a string where a number belongs. When is the mistake found, and how does that differ from a program that reads a settings file at start?
a: At build time: the compiler refuses the header and names the line, so no faulty program exists. A program that reads a settings file can only notice a bad value while it runs, and needs its own code to check and complain.
```

```quiz
q: In C, a header that defines a table of settings is included in the middle of a .c file, below a struct definition and some #define lines. Why not at the top with the other includes?
a: `#include` pastes the file's text at exactly that line. The settings use the struct type and the macros, and the compiler reads from top to bottom, so those must already have been defined above the pasted text.
```

```quiz
q: A Makefile rule has a target, no prerequisites, and a recipe that creates the target file. How often does its recipe run, and why is that useful for a settings file?
a: Only when the file does not exist: a target with no prerequisites can never be older than one. For a settings file this means the defaults are copied once, and the user's edited copy is never overwritten by a later build.
```

## mistakes
- Editing `config.def.h` and expecting a change. The program is built from `config.h`. Edit that one.
- Leaving out the comma at the end of a table line. gcc points at the following line, where it first notices; look one line up.
- Taking new defaults and forgetting your copy. When a newer `config.def.h` gains a setting that `greet.c` uses, your older `config.h` lacks it, and gcc says the name is undeclared. Copy the new line into `config.h` too.
- Leaving `config.h` off the prerequisites of the program. A change to the settings then leaves the old program in place, and `make` calls it up to date.
- Putting the new greeting in the middle of the table without minding the hours. The loop keeps the last line whose hour has begun, so the table must stay sorted by `from`.

## recap
- Settings can be C code in `config.h`, built into the program: nothing is read at start, and the compiler checks every value.
- `config.def.h` holds the defaults; a rule without prerequisites copies it to `config.h` once, and from then on `config.h` is yours.
- `#include` pastes text at the line where it stands, and a macro is replaced by its text before the compiler runs.
- A table of structs turns settings into data: a new entry is a new line, with no change to the code.
- The trade: a change needs the source and a rebuild, so this fits small programs you build yourself.

## next
Next, a change kept as a file: diff and patch, tried on this program.
