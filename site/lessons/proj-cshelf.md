---
id: proj-cshelf
title: Project: the shelf in C
part: programming
order: 1220
minutes: 30
needs: [c-structs]
---
## idea
Nothing new here: you build one program from what the C lessons taught, and each part has a reason.

The task: a shelf of three books. Each has a title, a number of pages, and the pages read so far. The program records some reading, prints how far each book is in percent, and names the longest title. In Python you would use a list of dictionaries. Here you decide where every byte lies.

Build it in four pieces, and build and run after each one:

1. The type: `struct book` with `char title[16]`, `int pages` and `int read`.
2. The shelf: an array of books, filled by field names.
3. The change: `read_pages` adds pages to one book, and never lets `read` pass `pages`.
4. The answers: `percent` for one book, `letters` to count a title, and a loop that prints the shelf and finds the longest title.

Five decisions are worth noticing before you type.

The title lies inside the struct. A book is then one box of 24 bytes that can be copied and stored whole. The price is a fixed limit: 16 bytes hold 15 letters and the zero byte.

`read_pages` takes a `struct book *`, because it must change the caller's book. `percent` takes a `const struct book *`: it only reads, and the type says so.

`percent` multiplies before it divides. Both numbers are ints, and int division drops the remainder.

The count of books is worked out, not typed: `sizeof shelf / sizeof shelf[0]`. Add a book to the braces and every loop still fits.

The loop walks the shelf with a pointer. `b` starts at `shelf`, the address of the first book, and `b++` moves it one whole book on. It stops when `b` reaches `shelf + count`, the address directly after the last book. That address may be worked out and compared. It must never be followed.

Two small things: `%%` in `printf` prints one percent sign, and `a ? b : c` is Python's `b if a else c`.

## example
First one book alone. In `~/code/c`, make `book.c`. It prints the percent twice, with the multiplication in two places. Predict both lines:

```c
#include <stdio.h>

struct book {
    char title[16];
    int pages;
    int read;
};

void read_pages(struct book *b, int n)
{
    b->read += n;
}

int main(void)
{
    struct book kokoro = {.title = "Kokoro", .pages = 248, .read = 100};
    read_pages(&kokoro, 24);
    printf("%s: %d of %d pages\n", kokoro.title, kokoro.read, kokoro.pages);
    printf("%d %%\n", kokoro.read * 100 / kokoro.pages);
    printf("%d %%\n", kokoro.read / kokoro.pages * 100);
    printf("one book: %zu bytes\n", sizeof kokoro);
    return 0;
}
```

Build it with your gcc line, ending in `-o book book.c`, and run `./book`:

```output
Kokoro: 124 of 248 pages
50 %
0 %
one book: 24 bytes
```

`read_pages` was given the address of `kokoro`, so `b->read += n` changed the book in `main`: 100 became 124.

The two percent lines hold the same numbers and the same signs. C works them out from left to right. In the first, 124 times 100 is 12400, and 12400 divided by 248 is 50. In the second, 124 divided by 248 comes first. Both are ints, the true answer is one half, and the half is dropped: 0. Then 0 times 100 is 0. No warning, no checker: this is correct C that answers a different question. When whole numbers are divided, multiply first.

One book is 16 + 4 + 4 bytes. The title ends at a multiple of 4, so there is no padding.

## deeper
Here is the shelf of the finished program in memory: one block of 72 bytes, with the loop's pointer on the second book.

```picture
 shelf                 shelf+1               shelf+2         shelf+3
 |                     |                     |                     |
 v                     v                     v                     v
 +----------+----+----++----------+----+----++----------+----+----+
 | Kokoro   |248 |124 || Musashi  |970 |194 || Spring.. |175 |175 |
 +----------+----+----++----------+----+----++----------+----+----+
 0          16   20    24         40   44    48         64   68    72
                       ^
                       b    b->title is here, b->pages 16 bytes on,
                            b->read 20 bytes on; b++ adds 24

 the numbers under the boxes are bytes from the start of the shelf
```

Everything in the loop is arithmetic on one address. `b++` adds 24, the size of a book, because pointer arithmetic counts in boxes of the type pointed at. `b->pages` reads 4 bytes at `b` plus 16. `b < shelf + count` compares two addresses. `longest = b` keeps an address, 8 bytes, and copies no book.

`shelf + 3` is byte 72: the first byte that is not the shelf. C allows a pointer to stand there so that a loop has something to compare with. Reading `b->pages` at that address would be the out of bounds read of the lesson on arrays.

Compare the Python shelf. A list of dictionaries is a row of arrows to objects that lie anywhere in memory, and every `book["pages"]` looks a key up in a hash table. It can hold a title of any length and a new field at any time. The C shelf is 72 bytes in one piece with every distance known before the run. It is small and fast, and it is rigid: a title of 16 letters does not fit, and a fourth book needs a new build.

Both limits come from sizes fixed in the text. The next lessons lift them with memory that is asked for while the program runs.

## exercise
First predict: Spring Snow has 175 pages, and you read 200 of them at once. Without the check in `read_pages`, what percent would the program print for it?

1. Pieces 1 and 2. In `~/code/c`, make `reading.c` with the `struct book` of the example. In `main`, make `struct book shelf[]` with three books: Kokoro, 248 pages, 124 read; Musashi, 970 pages, 97 read; Spring Snow, 175 pages, 0 read. Under it, put the count into `size_t count`. Build.
2. Piece 3. Write `read_pages` as in the example, and add the check: when `b->read` is more than `b->pages`, set it to `b->pages`. In `main`, read 97 pages of the second book and 200 of the third.
3. Piece 4. Write `int percent(const struct book *b)` and `int letters(const char *s)`, which counts until `s[n]` is `'\0'`. Loop over the shelf with a pointer. For each book print the title and the percent, and `, finished` behind it when every page is read. Keep a pointer to the book with the longest title, and print that title and its letters at the end. Build with your gcc line and run.
4. Predict, then print: how many bytes is the shelf, and how far apart are the addresses of the first and the third book?
5. Change one thing and predict again: add a fourth book, `The Sound of Waves`, 182 pages, 0 read. Count its letters first. What does gcc say? Then shorten the title to `Sound of Waves` and run. Which lines of `main` did you have to change for the fourth book?

```hint
The loop: for (const struct book *b = shelf; b < shelf + count; b++)
Start the longest one as const struct book *longest = &shelf[0];
and replace it when letters(b->title) is greater. The finished mark
is one more %s in the printf, filled by
b->read == b->pages ? ", finished" : ""
```

```answer
Without the check: 114 %. 200 * 100 / 175 is 114, a percent that
cannot be. read_pages is the one place that changes read, so the
check there keeps every book sensible.

reading.c:

#include <stdio.h>

struct book {
    char title[16];
    int pages;
    int read;
};

void read_pages(struct book *b, int n)
{
    b->read += n;
    if (b->read > b->pages) {
        b->read = b->pages;
    }
}

int percent(const struct book *b)
{
    return b->read * 100 / b->pages;
}

int letters(const char *s)
{
    int n = 0;
    while (s[n] != '\0') {
        n++;
    }
    return n;
}

int main(void)
{
    struct book shelf[] = {
        {.title = "Kokoro", .pages = 248, .read = 124},
        {.title = "Musashi", .pages = 970, .read = 97},
        {.title = "Spring Snow", .pages = 175, .read = 0},
    };
    size_t count = sizeof shelf / sizeof shelf[0];
    read_pages(&shelf[1], 97);
    read_pages(&shelf[2], 200);
    const struct book *longest = &shelf[0];
    for (const struct book *b = shelf; b < shelf + count; b++) {
        printf("%s: %d %%%s\n", b->title, percent(b),
               b->read == b->pages ? ", finished" : "");
        if (letters(b->title) > letters(longest->title)) {
            longest = b;
        }
    }
    printf("longest title: %s, %d letters\n", longest->title,
           letters(longest->title));
    printf("shelf: %zu bytes\n", sizeof shelf);
    printf("book 1 at %p, book 3 at %p\n", (void *)&shelf[0],
           (void *)&shelf[2]);
    return 0;
}

Kokoro: 50 %
Musashi: 20 %
Spring Snow: 100 %, finished
longest title: Spring Snow, 11 letters
shelf: 72 bytes
book 1 at 0x7fa87d300030, book 3 at 0x7fa87d300060

4. Three books of 24 bytes are 72. The two addresses differ by
   0x30, which is 48: two books. Your addresses differ; the
   distance does not.

5. The Sound of Waves has 18 letters, and the title has room for
   15. gcc stops the build:

   error: initializer-string for array of 'char' is too long

   With Sound of Waves, 14 letters, it builds, the shelf is 96
   bytes, and the longest title is now that one. Only the one new
   line in the braces was needed: count is worked out from the
   array, and every loop uses count.
```

## quiz
```quiz
q: A C program works out a percentage from two ints as `read / pages * 100`, with read 124 and pages 248. What does it give, and how should it be written?
a: 0. C works from left to right: 124 / 248 is an int division whose true answer is one half, and the half is dropped. 0 times 100 is 0. Multiply first: `read * 100 / pages` gives 50.
```

```quiz
q: In C, `b` is a pointer to a struct of 24 bytes inside an array of such structs. What does `b++` do to the address in `b`, and why?
a: It adds 24. Pointer arithmetic counts in boxes of the type pointed at, so one step moves a whole struct on, to the next element of the array.
```

```quiz
q: A C loop over an array `shelf` of three structs runs `for (b = shelf; b < shelf + 3; b++)`. `shelf + 3` is not an element of the array. Why is the loop still correct?
a: `shelf + 3` is the address directly after the last element. C allows that address to be worked out and compared, so it can mark where to stop. The loop never follows it: the body runs only while `b` is below it.
```

```quiz
q: A C struct keeps a book's title as `char title[16]` inside the struct. Name one thing this choice buys and one thing it costs.
a: It buys a struct that is one box: copied whole, stored side by side in an array, with no second place to look after. It costs a fixed limit: a title of more than 15 letters does not fit, since one byte is needed for the zero.
```

```quiz
q: In a C program, one function `percent` is declared with a `const struct book *` and another, `read_pages`, with a plain `struct book *`. What does the difference tell a reader, and who enforces it?
a: `percent` only reads the book; `read_pages` may change it. The compiler enforces the `const`: a write through that pointer stops the build.
```

## mistakes
- Passing `shelf[1]` where `&shelf[1]` is meant. A book is not the address of a book, and gcc refuses. Pass the address.
- Dividing before multiplying in whole numbers. `read / pages * 100` is 0 for every unfinished book. Write `read * 100 / pages`.
- Typing the count of books as a number in several places. Add a book and one loop still says 3. Work the count out once from `sizeof`.
- Writing the loop test as `b <= shelf + count`. The last round then follows the address after the shelf. The test is `<`.
- One `%` before the newline in `printf`'s text. gcc reports an unknown conversion and the build stops. Write `%%`.

## recap
- A struct, an array of it, and functions that take a pointer to one element are the plan of most small C programs.
- A function that changes a struct takes a pointer; one that only reads takes a `const` pointer.
- A pointer walks an array in steps of one element, up to the address directly after the last, which is compared and never followed.
- Fixed sizes make the data small, fast and rigid. With whole numbers, multiply before you divide.

## next
Next, the stack and the heap: where variables live, how long they live, and what a pointer is worth after its target is gone.
