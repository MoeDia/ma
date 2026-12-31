---
id: c-make
title: make: build only what changed
part: programming
order: 1270
minutes: 25
needs: [c-compile-link]
---
## idea
A program of three files can be built with one long gcc line that compiles everything every time. A program of three hundred cannot: the build would take minutes after a one-line change. The last lessons showed the way out. Each `.c` file becomes its own object file, so only the files that changed need compiling again, and then one link. The problem is knowing which ones those are. A header that changed touches every file that includes it, and nobody keeps that in their head.

`make` keeps it in a file. A Makefile is a list of rules, and each rule has three parts:

```text
target: prerequisites
	recipe
```

```term target
the file a rule makes, named before the colon.
```

```term prerequisite
a file the target is made from, named after the colon. A rule may list several.
```

```term recipe
the commands under a rule that make its target. Each recipe line starts with a Tab.
```

The rules do not say what to do in which order. They say what depends on what, and `make` works the order out. It starts at the first target in the file. Before it decides anything about a target, it brings each of that target's prerequisites up to date in the same way. Then it asks one question: is the target missing, or older than any of its prerequisites? If so, it runs the recipe. If not, it skips it.

```term mtime
the time a file's contents last changed, kept by the file system for every file. It is the date `ls -l` shows.
```

Older and newer mean the mtime. `make` never reads your code and does not know what a compiler is. It compares times and runs commands. Change nothing, and it answers `make: 'main' is up to date.`

`CC = gcc` sets a make variable and `$(CC)` puts its value in. `CFLAGS` holds the flags once for every rule, and `+=` adds to a variable that is already set.

## example
In `~/code/c`, beside `score.h`, `score.c` and `main.c`, remove the old builds first: some were made with other flags. Then open a new file named `Makefile`:

```bash
cd ~/code/c
rm -f main main2 *.o
nvim Makefile
```

Type this. Each recipe line starts with one press of Tab, not with spaces.

```text
CC = gcc
CFLAGS = -std=c23 -Wall -Wextra -Werror -g
CFLAGS += -fsanitize=address,undefined -fno-sanitize-recover=all

main: main.o score.o
	$(CC) $(CFLAGS) -o main main.o score.o

main.o: main.c score.h
	$(CC) $(CFLAGS) -c main.c

score.o: score.c score.h
	$(CC) $(CFLAGS) -c score.c
```

The two `CFLAGS` lines together are your gcc line. Save, then run `make` twice. `touch` sets a file's mtime to now, as saving it would:

```bash
make
make
touch score.c
make
./main
```

```output
gcc -std=c23 ... -c main.c
gcc -std=c23 ... -c score.c
gcc -std=c23 ... -o main main.o score.o
make: 'main' is up to date.
gcc -std=c23 ... -c score.c
gcc -std=c23 ... -o main main.o score.o
average 1210
best 1230
```

`make` prints each command in full before running it; the flags are shortened to `...` here.

The first `make` found nothing built, so it ran all three recipes, the two objects before the link that needs them. The second compared times, found every target newer than its prerequisites, and ran nothing. After the `touch`, `score.c` was newer than `score.o`, so that object was made again. That made `score.o` newer than `main`, so the link ran too. `main.o` was left alone: neither `main.c` nor `score.h` had changed.

Now the case that surprises. Change a flag and build:

```bash
nvim Makefile
make
```

Add ` -O1` to the end of the first `CFLAGS` line, save and run `make`:

```output
make: 'main' is up to date.
```

The flags changed, so every object should be built again, and `make` did nothing. It compared times of the files it was told about: `main.c`, `score.c`, `score.h` and the objects. The Makefile is not among them, and no time changed. Take ` -O1` out again.

## deeper
The rules of the example draw this picture, and `make` walks it from the top down to your files and builds on the way back up:

```picture
                  main                 the link line
                 /    \
            main.o    score.o          the two -c lines
            /    \    /     \
      main.c    score.h    score.c     written by you
```

Every line between two names is one prerequisite. A changed file makes everything above it stale, and nothing else. `score.h` sits under both objects, so `touch score.h` rebuilds both and links: three commands. `make -n` prints the commands `make` would run and runs none of them, which lets you ask the question without building.

The picture is also the limit of `make`. It knows only the lines you drew. Leave `score.h` out of a rule, and a change to the struct in the header leaves an old object in place; the program links and misbehaves. The flag change in the example is the same gap: nothing in the picture stands for "the flags". `make` is exact about times and blind to everything else.

A recipe line is run by a shell, and `make` reads its exit code, the same number `$?` shows. Anything but 0 stops the build at once, with a line such as `make: *** [Makefile:12: score.o] Error 1`. So a failed compile never leads to a link of old parts.

Two shortcuts are worth reading, because most Makefiles use them. `make` has rules built in: it knows how to make `x.o` from `x.c`, and a program `x` from `x.c`, with your `CC` and `CFLAGS`. So `make trip` builds `trip` from `trip.c` with no rule written, which later lessons use. And one pattern rule can stand for many: `%.o: %.c score.h` with the recipe `$(CC) $(CFLAGS) -c $<` makes any object from its `.c` file. `%` matches the name, and `$<` is the first prerequisite.

Because the picture says which targets do not depend on each other, `make -j4` can run four recipes at the same time, one on each of four processor cores.

## exercise
Work in `~/code/c` with the Makefile of the example.

1. Predict first: after `touch main.c`, which commands will `make` run? After `touch score.h`? Check each guess with `make -n`, then run `make` to bring everything up to date.
2. Below the three rules, add two targets that name no file. `clean` removes `main` and every `.o`. `run` needs `main` and runs it. Keep `main`'s rule first, because `make` starts there. Run `make clean`, then `make -s run`; `-s` stops `make` printing each command. You should see only the program's two lines, `average 1210` and `best 1230`.
3. Predict, then try: run `touch clean`, which makes an empty file with that name, and then `make clean`. What does `make` say, and why? Then add the line `.PHONY: clean run` at the end of the Makefile and run `make clean` again. Remove the file with `rm clean`.
4. Change one thing and predict again: delete the two recipe lines under `main.o` and `score.o`, but keep both rule lines. What will `make clean` and then `make` print? Put the recipes back afterwards, or leave them out: both work.

```hint
clean's recipe is `rm -f main *.o`. run's prerequisite is main, and its recipe is `./main`. For step 3, ask make's one question about a target named clean that has no prerequisites: is the file missing?
```

```answer
1. After touch main.c: the -c line for main.c, then the link. After
   touch score.h: both -c lines, then the link, because both objects
   list score.h as a prerequisite.

2. Add at the end of the Makefile (each recipe line starts with a Tab):

   clean:
   	rm -f main *.o

   run: main
   	./main

   make clean prints rm -f main *.o. make -s run builds what is
   missing without printing it, then prints the two lines.

3. make: 'clean' is up to date.
   make treats clean as a file to be made. The file exists and the
   rule lists no prerequisite that could be newer, so there is
   nothing to do, and rm never runs. .PHONY tells make that these
   targets are not files: their recipes run every time they are
   asked for.

4. make clean prints rm -f main *.o. make then prints

   gcc -std=c23 ...   -c -o main.o main.c
   gcc -std=c23 ...   -c -o score.o score.c
   gcc -std=c23 ... -o main main.o score.o

   A rule with no recipe still states its prerequisites. For the
   command, make falls back on its built-in rule for making a .o
   from a .c, with your CC and CFLAGS. score.h still stands in both
   rule lines, so a change to it still rebuilds both.
```

## quiz
```quiz
q: How does `make` decide whether a target must be built again?
a: It compares modification times. A target is rebuilt when its file is missing or older than any of its prerequisites, after those prerequisites have been brought up to date themselves. It never looks inside the files.
```

```quiz
q: A Makefile builds main from main.o and score.o, and both objects list score.h as a prerequisite. You save a change to score.h and run `make`. Which commands run, and why?
a: Both compile commands and then the link. score.h is now newer than both objects, so both are stale; the fresh objects are then newer than main, so main is linked again.
```

```quiz
q: You change the compiler flags in a Makefile's `CFLAGS` line and run `make`. It says the program is up to date. Why, and what do you do?
a: make compares the times of the targets with the prerequisites listed in the rules. The flags are not a file in any rule, and no listed file changed. Remove the old objects, usually with `make clean`, and build again.
```

```quiz
q: A Makefile has a `clean` rule with no prerequisites. Somebody creates a file named `clean` in the folder, and now `make clean` says it is up to date. What rule of make explains this, and what is the fix?
a: make treats every target as a file: one that exists and has no newer prerequisite needs no work, so the recipe is skipped. Listing the target after `.PHONY:` tells make it is not a file, and its recipe runs every time.
```

```quiz
q: In a Makefile, why does a failed compile never end in a program linked from old object files?
a: make reads the exit code of every recipe line. A code other than 0 stops the build at once, before any target that depends on the failed one is made.
```

```quiz
q: A header is used by an object file but is missing from that object's prerequisites in the Makefile. What goes wrong, and when?
a: Nothing at first. When the header changes, make does not rebuild that object, because no listed prerequisite is newer. The program links from one old and one new object that disagree, for example about the fields of a struct.
```

## mistakes
- Spaces where the Tab goes. `make` stops with `missing separator`. Neovim on this PC types spaces for Tab in most files but keeps a real Tab in a file named `Makefile`. Elsewhere, Ctrl+V then Tab puts a real one in.
- Leaving a header out of the prerequisites. Change it, and `make` calls a stale object up to date. List every header a `.c` file includes.
- Trusting old objects after changing `CFLAGS`. `make` compares times, not flags. Run `make clean`, then `make`.
- No `.PHONY` line. A file that happens to be named `clean` or `run` then switches that target off.
- Putting `clean` first in the Makefile. A plain `make` starts at the first target, so it would remove the build. Keep the program's rule first.

## recap
- A Makefile states what each file is made from; `make` works out the order and the commands to run.
- A target is rebuilt when it is missing or older than a prerequisite. Only modification times are compared.
- `make` knows only what the rules list: a missing header or a changed flag goes unnoticed, and `make clean` is the reset.
- Targets that are commands, not files, belong after `.PHONY:`.
- `make name` builds `name` from `name.c` with your `CC` and `CFLAGS`, even with no rule for it.

## next
Next, gdb: stop a running program at any line and look at its variables and its stack.
