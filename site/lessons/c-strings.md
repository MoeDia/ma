---
id: c-strings
title: Strings: bytes that end in a zero
part: programming
order: 1190
minutes: 26
needs: [c-arrays]
---
## idea
Text is bytes: the lesson on ASCII and UTF-8 showed that `Kyoto` is the five numbers 75, 121, 111, 116, 111. So in C a word is an array of `char`. That brings back the problem of the last lesson. An array stores no length. When `printf` is handed a word, how does it know where the word ends?

C's answer is a mark in the data itself.

```term C string
an array of `char` in which a byte of value 0 follows the last letter. The zero byte is written `'\0'`. Everything that handles strings reads on until it meets that byte.
```

`char name[] = "Kyoto";` makes such an array. The size is left out, so the compiler counts: five letters and the zero byte it adds for you, 6 bytes. The gap `%s` in `printf` prints bytes from the start until the zero.

```term strlen
a function from `<string.h>` that counts the bytes before the zero byte. The zero itself is not counted. It finds the length by walking the string, every time it is called.
```

```term size_t
the type of a size or a count of bytes: a whole number that is never below zero, 8 bytes on this PC. `sizeof` and `strlen` give this type, and `printf` shows it with `%zu`.
```

So `strlen(name)` is 5 and `sizeof name` is 6. The first is about the text, the second about the box.

The zero byte is the only end a string has, and two things follow. Write a zero into the middle and the string is shorter for every function, though the array has not changed. Lose the zero and every function reads on, out of the array, until some zero byte happens to turn up.

The other functions of `<string.h>` walk to the zero as well. `strcmp(a, b)` compares two strings byte by byte and gives 0 when they are equal. You need it because `a == b` on two arrays would compare their addresses, not their letters. `strcpy(to, from)` copies bytes up to and including the zero. It is told nothing about the size of the array it writes into.

A `while` loop is written as in Python, with the test in round brackets and the body in braces. `!=` means "is not equal", `&&` means "and", `||` means "or".

## example
In `~/code/c`, make `strings.c`. Predict the row of numbers before you run it:

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[] = "Kyoto";
    printf("%s: %zu letters, %zu bytes\n", name, strlen(name), sizeof name);
    for (size_t i = 0; i < sizeof name; i++) {
        printf("%d ", name[i]);
    }
    printf("\n");
    name[3] = '\0';
    printf("%s: %zu letters, %zu bytes\n", name, strlen(name), sizeof name);
    return 0;
}
```

Build it with your gcc line, ending in `-o strings strings.c`, and run `./strings`:

```output
Kyoto: 5 letters, 6 bytes
75 121 111 116 111 0 
Kyo: 3 letters, 6 bytes
```

The loop ran over all six boxes, and the sixth holds 0: the end mark. After `name[3] = '\0';` the array is still 6 bytes, and the letters `t` and `o` are still in boxes 3 and 4. No function will ever reach them, because each one stops at the first zero.

Now the case that surprises: a string that has lost its zero. Make `nozero.c`:

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char code[] = "secret";
    char name[] = "Kyoto";
    name[5] = '!';
    printf("%s\n", name);
    printf("%zu letters\n", strlen(name));
    printf("%s\n", code);
    return 0;
}
```

`name[5]` is inside the array: it is the sixth box, the one that held the zero. Build with the plain flags, ending in `-o nozero nozero.c`, and predict the first line before you run it:

```output
Kyoto!secret
12 letters
secret
```

`printf` was asked for `name` and printed another variable too. With the zero gone, it read on past the end of `name`. On this PC gcc had put `code` directly behind it, so the next bytes were `secret`, and the first zero it met was the one that ends `code`. `strlen` walked the same way and counted 12. This is how programs leak data they were never asked to show: a missing zero, and the bytes that follow go out with the text.

Build the same file with your gcc line and run it. The report is long; these are the lines that matter:

```output
==14757==ERROR: AddressSanitizer: stack-buffer-overflow on address ...
READ of size 7 at 0x7fd1b5200026 thread T0
    #0 0x7fd1b7e69d94  (/usr/lib/libasan.so.8+0x69d94)
    #1 0x55565792e399 in main /home/you/code/c/nozero.c:9
  ...
  This frame has 2 object(s):
    [32, 38) 'name' (line 7) <== Memory access at offset 38 overflows
    [64, 71) 'code' (line 6)
```

Read it in three steps. The `ERROR` line names the kind of mistake: a read or write past an array that lives in a function. The lines with `#` are the calls that led there, the innermost first. `#0` is inside the checker's own library; the first line that names your file, `nozero.c:9`, is the `printf`. The last part names the variable: `name` takes bytes 32 to 38 of the function's memory, and the access at 38 is the first byte past it. The long numbers differ on every run.

## deeper
Here is the memory of the plain build while `printf` walked it:

```picture
 name (6 bytes)                 code (7 bytes)
 +---+---+---+---+---+---+ +---+---+---+---+---+---+----+
 | K | y | o | t | o | ! | | s | e | c | r | e | t | \0 |
 +---+---+---+---+---+---+ +---+---+---+---+---+---+----+
   0   1   2   3   4   5
                       ^
                       the zero was here

 %s starts at box 0 and stops only at this zero -----^
```

Why does C mark the end in the data, when a stored length would be safer? Because of what an array's name gives: one address. With the end marked inside the bytes, that one address is everything a function needs to be handed a text of any length. The next lesson builds on exactly this.

The design has three costs, and each is worth knowing.

Length is not free. `strlen` walks the whole string, so its work grows with the length: O(n), in the words of the lesson on how work grows. Python's `len` reads a number that is stored with the string. Calling `strlen` in the test of a loop walks the string again on every round.

A zero byte cannot be part of the text, since it would end it. So a C string cannot hold arbitrary bytes, such as the contents of a picture.

A byte is not a letter. `strlen("café")` is 5: in UTF-8 the `é` is two bytes, as the lesson on text showed. C counts bytes and knows nothing of characters.

The largest cost is the copy. `strcpy` writes until it has copied the zero, whether or not the destination has room. A string longer than its array overwrites what lies behind it, as `mon[4] = 99` did. Never copy a string into an array without knowing that it fits. `snprintf(to, sizeof to, "%s", from)` is the bounded way: it writes at most `sizeof to` bytes, cuts the text if it must, and always ends it with a zero.

## exercise
Work in `~/code/c`.

1. Write `word.c`. Start with `char word[] = "Linux";`. Count its letters without `strlen`: a `size_t n` that starts at 0, and a `while` loop that adds 1 while `word[n]` is not `'\0'`. Print the word, `n` and `sizeof word`. Then turn every small letter into a capital and print the word again. A capital is 32 less than its small letter.
2. Predict first: `char cafe[] = "café";`. What are `strlen(cafe)` and `sizeof cafe`? Add a line that prints both.
3. Add a test with `strcmp`: print `the same text` when `word` now equals `"LINUX"`.
4. Change one thing and predict again: before `return 0;`, add `char small[4];`, then `strcpy(small, word);`, then print `small`. How many bytes does `strcpy` write, and how many boxes does `small` have? Build with your gcc line, run, and read the report as the example showed. Take the three lines out again.

```hint
A small letter lies between 'a' and 'z':
if (word[i] >= 'a' && word[i] <= 'z') { word[i] = word[i] - 32; }
é is two bytes in UTF-8. strcmp gives 0 for equal strings, so the
test is strcmp(word, "LINUX") == 0. strcpy copies the zero too.
```

```answer
1 to 3. word.c:

   #include <stdio.h>
   #include <string.h>

   int main(void)
   {
       char word[] = "Linux";
       size_t n = 0;
       while (word[n] != '\0') {
           n++;
       }
       printf("%s: %zu letters, %zu bytes\n", word, n, sizeof word);
       for (size_t i = 0; i < n; i++) {
           if (word[i] >= 'a' && word[i] <= 'z') {
               word[i] = word[i] - 32;
           }
       }
       printf("%s\n", word);
       char cafe[] = "café";
       printf("%zu letters? %zu bytes\n", strlen(cafe), sizeof cafe);
       if (strcmp(word, "LINUX") == 0) {
           printf("the same text\n");
       }
       return 0;
   }

   Linux: 5 letters, 6 bytes
   LINUX
   5 letters? 6 bytes
   the same text

   The while loop is strlen, written by hand. café has four letters
   and five bytes before the zero, because é takes two; with the
   zero the array is 6 bytes.

4. strcpy writes 6 bytes, L I N U X and the zero, into an array of
   4. The run stops:

   ERROR: AddressSanitizer: stack-buffer-overflow on address ...
   WRITE of size 6 at 0x7f97ad200034 thread T0
       #1 0x56164b7208bf in main /home/you/code/c/word.c:24
     This frame has 3 object(s):
       [48, 52) 'small' (line 23) <== Memory access at offset 52

   It is a WRITE this time, and line 24 is the strcpy. Built with
   the plain flags the program prints LINUX and ends: two bytes
   were written past small into memory that belongs to something
   else, and nothing showed it.
```

## quiz
```quiz
q: In C, `char name[] = "Kyoto";` is declared. What are `strlen(name)` and `sizeof name`, and why do they differ?
a: 5 and 6. The compiler adds a zero byte after the five letters, so the array is 6 bytes. `strlen` counts the bytes before the zero; `sizeof` gives the size of the whole array.
```

```quiz
q: In a C program, `name` holds the string "Kyoto" and the line `name[3] = '\0';` runs. What does printing `name` with `%s` show, and what happened to the other letters?
a: It shows `Kyo`. Every string function stops at the first zero byte. The letters `t` and `o` are still in the array's memory, but nothing that treats the array as a string reaches them.
```

```quiz
q: A C program overwrites the zero byte at the end of a char array and then prints the array with `%s`. The output shows the text followed by the contents of another variable. Explain how.
a: `%s` prints bytes until it meets a zero byte. With the end mark gone it reads on past the array into whatever lies next in memory, here the other variable, and stops only at that variable's zero.
```

```quiz
q: Why is `strlen` in C slower on a long string than on a short one, while `len` in Python takes the same time for both?
a: A C string stores no length, so `strlen` must walk byte by byte to the zero: its work grows with the length. Python keeps the length as a number beside the string and only reads it.
```

```quiz
q: In C, two char arrays `a` and `b` both hold the text "tea". Why is `a == b` the wrong way to ask whether the texts are equal, and what is the right way?
a: The name of an array gives its address, so `a == b` would compare two addresses, which differ. `strcmp(a, b)` compares the bytes one by one and gives 0 when the texts are equal.
```

```quiz
q: A C program copies a string of 5 letters into `char small[4]` with `strcpy`. How many bytes are written, and where do they go?
a: Six: the five letters and the zero byte. `strcpy` is not told the size of the destination, so the last two bytes are written past the end of the array into memory that belongs to something else.
```

## mistakes
- Giving an array exactly as many bytes as the text has letters. There is no room for the zero. Leave the size out and let the compiler count, or add one.
- Taking `sizeof` for the length of the text. It gives the size of the array, zero byte included, and inside a function that was handed the string it gives 8. Use `strlen` for the text.
- Comparing strings with `==`. That compares addresses. With your gcc line the build stops; use `strcmp(a, b) == 0`.
- Copying with `strcpy` into an array whose size you have not compared with the text. Use `snprintf(to, sizeof to, "%s", from)`.
- Calling `strlen` in the test of a loop, as in `i < strlen(s)`. The string is walked again on every round. Take the length once, before the loop.

## recap
- A C string is an array of `char` with a zero byte after the last letter. Nothing else marks its end.
- `strlen`, `%s`, `strcmp` and `strcpy` all walk from the first byte to the zero byte.
- A zero in the middle shortens the string; a missing zero makes every function read on into the memory behind the array.
- C counts bytes, not letters, and a copy must be told how much room there is.

## next
Next, pointers: an address kept in a variable of its own, which is how a string or an array is handed to a function.
