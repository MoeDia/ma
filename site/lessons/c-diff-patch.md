---
id: c-diff-patch
title: A change kept as a file: diff and patch
part: programming
order: 1310
minutes: 28
needs: [c-config-header, git-log-diff]
---
## idea
You changed one line of a program. Tomorrow you want the same change in another copy of it, or you want to hand it to someone, or take it out again. Passing on the whole changed file is a poor way: the other copy may have changes of its own elsewhere in that file, and your file would wipe them out. What should travel is the change itself.

You know its written form from git: `git diff` shows the lines taken out with `-` and the lines put in with `+`. That text is not only for reading. Saved in a file, a program can carry it out.

```term patch
a file that describes a change to one or more files: for each place, the lines to take out and the lines to put in, with a few unchanged lines around them.
```

`diff -u old new` compares two files and prints their difference in this form. `patch` reads such a file and makes the change. In a git repository, `git diff` writes it and `git apply` carries it out.

A patch is made of hunks, each under a line such as `@@ -23,6 +23,6 @@`: in the old file this piece is 6 lines from line 23, and in the new file 6 lines from line 23.

```term context lines
the unchanged lines a patch shows around a change, up to three above and three below, each starting with a space. They are how the place is found again.
```

The context is what lets a patch travel. `patch` does not trust the line number alone. If the context is not at line 23, because the file has grown or shrunk above it, `patch` searches nearby and makes the change where the context is. If the lines themselves have changed, it refuses the hunk and does not guess: somebody else changed the same place, and a person must decide.

The file names at the top of a patch carry a folder, as in `greet/greet.c`. `-p1` tells `patch` to drop the first folder from each name, so it finds `greet.c` in the folder you stand in.

Patches are for your own code, or for a copy of a program that you build yourself. The programs Void installs are never patched on this PC: an update would replace them.

## example
Use the greet program of the last lesson. Copy the folder and change one line in the copy:

```bash
cd ~/code/c
cp -r greet greet-new
nvim greet-new/greet.c
```

In the copy, put a `!` into the `printf` line, so that its text reads `"%s%s, %s!%s\n"`. Save, then compare the old file with the new one:

```bash
diff -u greet/greet.c greet-new/greet.c
```

```output
--- greet/greet.c       2026-12-31 08:06:46.482593425 +0400
+++ greet-new/greet.c   2026-12-31 08:07:34.253923452 +0400
@@ -23,6 +23,6 @@
             text = greetings[i].text;
         }
     }
-    printf("%s%s, %s%s\n", color, text, name, PLAIN);
+    printf("%s%s, %s!%s\n", color, text, name, PLAIN);
     return 0;
 }
```

Two lines name the files, with the times they last changed; yours differ. Then one hunk: three lines of context, the old line, the new line, and the two lines that were left before the file ends. Save the difference and apply it to the original:

```bash
diff -u greet/greet.c greet-new/greet.c > shout.patch
cd greet
patch -p1 < ../shout.patch
make && ./greet
```

```output
patching file greet.c
gcc -std=c23 -Wall -Wextra -Werror -g -o greet greet.c
Good morning, reader!
```

`patch` read the change from its standard input, dropped `greet/` from the name, and changed `greet.c` in this folder. The greeting shows your own word and hour. `-R` runs a patch backwards:

```bash
patch -R -p1 < ../shout.patch
```

Now the case that surprises. Make the file different from the one the patch was made from. Open `greet.c` and add two lines at the very top: a comment, `// greet: a greeting that follows the hour` (the compiler ignores a line that starts with `//`), and an empty line. Every line below has moved down by two, and the patch still says 23. Predict, then apply it again:

```bash
patch -p1 < ../shout.patch
```

```output
patching file greet.c
Hunk #1 succeeded at 25 (offset 2 lines).
```

`patch` looked at line 23, did not find the context, searched, found it two lines further down and made the change there. It also kept the file as it was before in `greet.c.orig`, as it does whenever a hunk did not fit exactly. Remove that copy with `rm greet.c.orig`.

## deeper
How `patch` places a hunk, step by step: it goes to the line the `@@` line names and compares the context and the `-` lines with the file. If they match, it swaps the `-` lines for the `+` lines. If not, it tries the same comparison a line up, a line down, and further out. If that fails too, it may ignore the outermost context lines and try again; when that works it says `with fuzz 1`. If nothing fits, the hunk is rejected: the file is left alone, the hunk is saved in a file ending in `.rej`, and the exit code is 1.

This is the conflict you met when merging in git, in another dress. A change is described relative to its surroundings. Where the surroundings still exist, the change can be replayed. Where two people changed the same lines, no program can know what both meant.

The names in a patch and the `-p` number work like this:

```picture
 made in ~/code/c with diff:   greet/greet.c    greet-new/greet.c
   -p0  uses the name whole    greet/greet.c    run in ~/code/c
   -p1  drops one folder       greet.c          run in ~/code/c/greet

 made by git diff:             a/greet.c        b/greet.c
   -p1  drops a/ and b/        greet.c          run in the repository
```

git invents the folders `a` and `b` so that its patches always need `-p1`, which is also what `git apply` assumes.

`diff` reports through its exit code as well: 0 when the files are the same, 1 when they differ, 2 when something went wrong, such as a missing file. A script can therefore ask `if diff -q a b` without reading any output.

`patch` and `git apply` differ in one habit. `patch` applies every hunk it can and leaves the rest as `.rej` files, so a file may end up half changed. `git apply` is all or nothing: if one hunk in one file does not fit, no file is touched.

A patch is plain text. Read one before you apply it, as you would read code before running it: it says exactly which lines of which files will change, and nothing can hide in it.

## exercise
Work in `~/code/c/greet`. The patch is applied, and the comment stands at the top of `greet.c`.

1. Predict first: you undo the patch, then change the `printf` line yourself in another way, with a `.` where the patch puts a `!`. What will `patch` do with `shout.patch` now? Do it: `patch -R -p1 < ../shout.patch`, edit the line, then try `patch --dry-run -p1 < ../shout.patch`, which only reports, and then the real `patch -p1 < ../shout.patch`. Look at what `ls` shows. Afterwards take the `.` out again and remove `greet.c.rej` and `greet.c.orig`.
2. Now the git way, with a change in two files. Make a repository of the three files you wrote: run `git init`, then `git add greet.c config.def.h Makefile`, then `git commit -m "Greet by the hour"`.
3. Add a setting named `exclaim`. In `config.def.h`, under the `color` line, add `static const bool exclaim = true;`. In `greet.c`, make the `printf` print `"!"` when `exclaim` is true and `""` when it is not. Save the change as a patch with `git diff > ../exclaim.patch`, then throw it away with `git restore greet.c config.def.h`.
4. Test the patch with `git apply --check ../exclaim.patch`, which changes nothing and is silent when all is well. Apply it with `git apply ../exclaim.patch`, and run `make`. Read gcc's error, explain it from the last lesson, fix it and run `./greet`.
5. Change one thing and predict again: what happens if you run the same `git apply` a second time? Try it. Then undo the patch with `git apply -R ../exclaim.patch`.

```hint
For step 3 the new printf takes one more %s and one more argument: `exclaim ? "!" : ""`. For step 4, ask which config file greet.c includes, and whether the patch touched that file. For step 5, the patch says which lines it expects to find before the change.
```

```answer
1. Both refuse. The dry run says "checking file greet.c" and the
   same failure; the real run says:

   patching file greet.c
   Hunk #1 FAILED at 23.
   1 out of 1 hunk FAILED -- saving rejects to file greet.c.rej

   The context still matches, but the line to take out is no longer
   in the file: you changed it. patch will not choose between your
   "." and its "!". greet.c is untouched, greet.c.rej holds the
   hunk that did not fit, and greet.c.orig is a copy of the file
   from before the try. (The undo before it reported an offset of
   2 lines, for the same reason as in the example.)

3. The printf in greet.c:

       printf("%s%s, %s%s%s\n", color, text, name,
              exclaim ? "!" : "", PLAIN);

   exclaim.patch (the index lines may differ on your PC):

   diff --git a/config.def.h b/config.def.h
   index cfb684b..5fb1a84 100644
   --- a/config.def.h
   +++ b/config.def.h
   @@ -1,5 +1,6 @@
    static const char *name = "friend";
    static const char *color = GREEN;
   +static const bool exclaim = true;
    static const struct greeting greetings[] = {
        {.from = 0, .text = "Good night"},
        {.from = 5, .text = "Good morning"},
   diff --git a/greet.c b/greet.c
   index c7834a6..2a2a53a 100644
   --- a/greet.c
   +++ b/greet.c
   @@ -25,6 +25,7 @@ int main(void)
                text = greetings[i].text;
            }
        }
   -    printf("%s%s, %s%s\n", color, text, name, PLAIN);
   +    printf("%s%s, %s%s%s\n", color, text, name,
   +           exclaim ? "!" : "", PLAIN);
        return 0;
    }

   One patch, two files, one hunk each. The second hunk says 6
   lines became 7.

4. make stops: error: 'exclaim' undeclared. The patch added the
   setting to config.def.h, but greet.c includes config.h, your
   own copy, which no patch knows about. Add the same line to
   config.h, under the color line:

   static const bool exclaim = true;

   Then make && ./greet prints the greeting with a "!".

5. git refuses and changes nothing:

   error: patch failed: config.def.h:1
   error: config.def.h: patch does not apply
   error: patch failed: greet.c:25
   error: greet.c: patch does not apply

   The patch expects the files as they were before the change, and
   they already hold it. git apply -R takes the change out again;
   the exclaim line in config.h stays, and does no harm.
```

## quiz
```quiz
q: A patch made with `diff -u` says its change is at line 23. Since it was made, two lines were added at the top of the target file. What does the `patch` program do, and what makes that possible?
a: It applies the change at line 25 and reports an offset of 2 lines. A hunk carries unchanged context lines around the change; when they are not at the stated line, patch searches nearby for them and applies the change where they are.
```

```quiz
q: The `patch` program reports `Hunk #1 FAILED` and writes a file ending in `.rej`. What does that mean about the target file, and why did patch not make the change anyway?
a: The lines the hunk expects, its context or the lines it removes, are no longer in the file: that place was changed in another way. Patch cannot know which change should win, so it leaves the place alone and saves the hunk in the `.rej` file for a person to apply by hand.
```

```quiz
q: A patch names its file as `greet/greet.c`, and you stand inside the folder `greet`. Which option makes `patch` find the file, and what does the option do?
a: `-p1`. It strips the first folder from every file name in the patch, so `greet/greet.c` becomes `greet.c`, which exists in the current folder.
```

```quiz
q: In a diff with `-u`, what do the two pairs of numbers in the line `@@ -25,6 +25,7 @@` say?
a: The piece starts at line 25 of the old file and covers 6 lines there; in the new file it starts at line 25 and covers 7 lines. So this hunk made the file one line longer.
```

```quiz
q: Why is a patch a better way to pass on a small change to a program than a copy of the whole changed file?
a: A patch holds only the changed lines and their surroundings, so it can be applied to a copy that has other changes elsewhere without undoing them. A whole file would replace everything, including the other person's own changes.
```

```quiz
q: A patch touches two files. In one of them a hunk does not fit. How do `patch` and `git apply` differ in what they leave behind?
a: `patch` applies every hunk that fits and saves the others in `.rej` files, so the files can end up partly changed. `git apply` checks everything first and, if anything does not fit, changes no file at all.
```

## mistakes
- Applying a patch from the wrong folder or with the wrong `-p`. `patch` cannot find the file and asks `File to patch:`. Press Ctrl+C, compare the names at the top of the patch with where you stand, and count the folders to drop.
- Applying the same patch twice. `patch` notices that the change is already there and asks whether to reverse it; answer `n`. Test first with `patch --dry-run` or `git apply --check`.
- Leaving `.orig` and `.rej` files lying about after a hunk moved or failed. They are not part of the program. Read them, then remove them.
- Running `git diff > x.patch` with other changes in the folder. They all land in the patch. Name the files, as in `git diff greet.c config.def.h`, or commit the rest first.
- Patching a program that Void installed. The next update replaces it. Keep patches for code you build yourself.

## recap
- A patch is a change written down: lines out, lines in, and context around them. `diff -u` and `git diff` write one; `patch` and `git apply` carry one out.
- The context finds the place again when lines have moved; when the place itself has changed, the hunk is rejected and a person decides.
- `-p1` drops the first folder from the names in a patch; `-R` applies a patch backwards.
- Test before you change anything: `patch --dry-run` or `git apply --check`.
- A patch changes only the files it names. Your own `config.h` is not among them, so a new setting must be added there by hand.

## next
Next, the C track is done: go on to Rust, which keeps C's speed and lets the compiler catch the memory bugs for you.
