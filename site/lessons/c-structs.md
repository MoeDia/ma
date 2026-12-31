---
id: c-structs
title: Structs: your own types, fields side by side
part: programming
order: 1210
minutes: 26
needs: [c-pointers]
---
## idea
An array holds many values of one type. A practice session is a name and a number of minutes: two things of different types that belong together. Kept in two arrays, one of names and one of numbers, they drift apart the first time one array is sorted and the other is not. Python would use a dictionary or a class. C lets you define a box with several parts.

```term struct
a type you define yourself: a few named values of any types, stored side by side in one box, in the order you wrote them.
```

```term field
one named part of a struct, such as `minutes`. A dot reaches it: `s.minutes`.
```

`struct session { char app[8]; int minutes; };` defines the type. It makes no variable; it tells the compiler the layout. `struct session s = {.app = "chess", .minutes = 25};` makes one and fills its fields by name. A field you leave out is set to zero.

A struct is a value like an `int`. `b = a` copies every byte of `a` into `b`, and a function that is handed a struct gets a copy. This is the opposite of Python, where `b = a` gave one object a second name. So a function that should change a struct takes a pointer to it. Through a pointer a field is reached with an arrow: `s->minutes` is short for `(*s).minutes`.

A struct holds no functions. Where a Python class keeps data and methods together, C keeps a struct of plain bytes and, beside it, functions that take a pointer to it. Large C programs are built this way.

One detail of the layout surprises everyone once.

```term padding
unused bytes the compiler leaves inside a struct, so that each field starts at an address its type can use. An `int` starts at a multiple of 4, a `double` or a pointer at a multiple of 8.
```

Because of padding, the size of a struct can be more than the sum of its fields, and the order of the fields can change the size.

## example
In `~/code/c`, make `structs.c`: a type of your own, an array of it, a function that changes one, and a copy.

```c
#include <stdio.h>

struct session {
    char app[8];
    int minutes;
};

void add(struct session *s, int minutes)
{
    s->minutes += minutes;
}

int main(void)
{
    struct session week[] = {
        {.app = "chess", .minutes = 25},
        {.app = "typing", .minutes = 15},
    };
    add(&week[1], 10);
    for (size_t i = 0; i < sizeof week / sizeof week[0]; i++) {
        printf("%s %d min\n", week[i].app, week[i].minutes);
    }
    printf("one session: %zu bytes\n", sizeof week[0]);

    struct session copy = week[0];
    copy.minutes = 99;
    printf("week[0] %d, copy %d\n", week[0].minutes, copy.minutes);
    return 0;
}
```

Build it with your gcc line, ending in `-o structs structs.c`, and run `./structs`. Predict the last line first:

```output
chess 25 min
typing 25 min
one session: 12 bytes
week[0] 25, copy 99
```

`week` is an array of two sessions, 24 bytes in a row. `add` was given the address of the second one, so `s->minutes += 10` changed the session in the array. One session is 8 bytes of name plus 4 of int: 12.

The last line is the one to remember. `copy = week[0]` made a second struct with its own 12 bytes, and changing it left the array alone. Do the same in Python with a list or a dictionary and both names show 99.

Now the case that surprises. Make `pad.c`. `offsetof` from `<stddef.h>` gives the distance of a field from the start of its struct. Both structs hold one int and two chars, 6 bytes of data. Predict both sizes:

```c
#include <stddef.h>
#include <stdio.h>

struct loose {
    char a;
    int n;
    char b;
};

struct tight {
    int n;
    char a;
    char b;
};

int main(void)
{
    printf("loose: %zu bytes, a at %zu, n at %zu, b at %zu\n",
           sizeof(struct loose), offsetof(struct loose, a),
           offsetof(struct loose, n), offsetof(struct loose, b));
    printf("tight: %zu bytes, n at %zu, a at %zu, b at %zu\n",
           sizeof(struct tight), offsetof(struct tight, n),
           offsetof(struct tight, a), offsetof(struct tight, b));
    return 0;
}
```

```output
loose: 12 bytes, a at 0, n at 4, b at 8
tight: 8 bytes, n at 0, a at 4, b at 5
```

The same three fields take 12 bytes in one order and 8 in the other. In `loose`, `n` could not start at byte 1, so three bytes were left empty before it, and three more after `b`.

## deeper
Here are both layouts, one character for each byte. A dot is a byte of padding:

```picture
 struct loose   12 bytes         struct tight   8 bytes

 byte  0   1   2   3             byte  0   1   2   3
     +---+---+---+---+               +---+---+---+---+
     | a | . | . | . |               |       n       |
     +---+---+---+---+               +---+---+---+---+
     |       n       |               | a | b | . | . |
     +---+---+---+---+               +---+---+---+---+
     | b | . | . | . |
     +---+---+---+---+
```

Two rules make this picture. Each field starts at a multiple of its own size, because the processor reads an `int` in one step only when its address divides by 4. And the whole struct is filled up to a multiple of its largest field, so that in an array of them every element starts right. That second rule explains the three bytes after `b`: without them, the `n` of the next `loose` in an array would start at byte 9.

The padding is real memory. A million `loose` structs take 12 MB, a million `tight` ones 8 MB. Sorting the fields from large to small keeps a struct small, and `offsetof` shows what you got.

A struct in an array is the mechanism of the lesson on arrays again: `week[1]` is the address of `week` plus 1 times 12, and `week[1].minutes` is 8 bytes further on. Every one of those numbers is known when gcc builds the program. Python finds `s.minutes` by looking the name up in a dictionary while the program runs.

Where the simple story ends: a copy is only as deep as the bytes. A struct with a field `const char *text` holds an address. Copy the struct and both copies hold the same address, so both lead to the same text. It is what `.copy()` did with a list of lists: one level deep. A field that is an array, such as `char app[8]`, lies inside the struct and is copied with it.

Two structs cannot be compared with `==`. The padding bytes hold leftovers, so comparing all bytes would give wrong answers; compare the fields that matter.

## exercise
Work in `~/code/c`.

1. Write `rating.c`. Define `struct player` with `char name[16]` and `int rating`. Write `void play(struct player *winner, struct player *loser)` that moves 8 points from the loser to the winner. Make a player named `you` with 1200 and one named `bot` with 1100, let `you` win, and print both names with their ratings.
2. Predict first: put `struct player before = me;` on the line above the call of `play`, and print `before.rating` at the end. Which number appears?
3. Predict, then print it: how many bytes is one `struct player`?
4. Change one thing and predict again. In a new file `wide.c`, define `struct wide { char a; double d; char b; };` and print its size. Then find an order of the same three fields that takes less, and print that size too.

```hint
In play, the arrow reaches the fields: winner->rating += 8; and
loser->rating -= 8;. Call it as play(&me, &bot). A double starts at
a multiple of 8, and the whole struct is filled up to a multiple of
8 as well.
```

```answer
1 to 3. rating.c:

   #include <stdio.h>

   struct player {
       char name[16];
       int rating;
   };

   void play(struct player *winner, struct player *loser)
   {
       winner->rating += 8;
       loser->rating -= 8;
   }

   int main(void)
   {
       struct player me = {.name = "you", .rating = 1200};
       struct player bot = {.name = "bot", .rating = 1100};
       struct player before = me;
       play(&me, &bot);
       printf("%s %d\n", me.name, me.rating);
       printf("%s %d\n", bot.name, bot.rating);
       printf("before the game: %d\n", before.rating);
       printf("one player: %zu bytes\n", sizeof me);
       return 0;
   }

   you 1208
   bot 1092
   before the game: 1200
   one player: 20 bytes

   before is a copy made before the game, with its own 20 bytes, so
   it still holds 1200. 16 bytes of name end at a multiple of 4,
   so the int follows with no padding: 16 + 4.

4. struct wide is 24 bytes: a, 7 bytes of padding, d at byte 8,
   b at byte 16, and 7 more bytes to reach a multiple of 8. With
   the double first,

   struct narrow {
       double d;
       char a;
       char b;
   };

   it is 16: d, then a and b at bytes 8 and 9, and 6 bytes of
   padding.
```

## quiz
```quiz
q: In C, `struct session copy = week[0];` is followed by `copy.minutes = 99;`. Does `week[0].minutes` change? How does this differ from `copy = week[0]` on a Python list of dictionaries?
a: No. Assigning a struct copies all its bytes into a second box, and the change is made to that box. In Python the assignment would give the same object a second name, so the change would show through both.
```

```quiz
q: A C struct is declared with the fields `char a; int n; char b;` in that order, on a PC where an int takes 4 bytes. Why is its size 12 and not 6?
a: An int must start at a multiple of 4, so 3 unused bytes follow `a`. The struct's size must be a multiple of 4 as well, so that the next one in an array starts right, which adds 3 bytes after `b`. That is 1 + 3 + 4 + 1 + 3.
```

```quiz
q: In C, a function should add minutes to a `struct session` that belongs to its caller. Why must it take a `struct session *`, and how does it reach the field?
a: A struct handed over directly is copied, and the function would change its own copy. With a pointer it works on the caller's struct. The field is reached with an arrow, `s->minutes`, which means `(*s).minutes`.
```

```quiz
q: A C struct has a field `const char *text`. The struct is copied with `b = a`. After the copy, how many texts exist in memory, and why?
a: One. The field holds an address, and the copy copies that address, so both structs point at the same text. Only the bytes of the struct itself are copied.
```

```quiz
q: In C, `week` is an array of structs that are 12 bytes each, and the field `minutes` lies 8 bytes from the start of a struct. If `week` starts at address 1000, where is `week[2].minutes`?
a: At 1032. Element 2 starts at 1000 + 2 * 12 = 1024, and the field is 8 bytes further on. All of this is worked out by the compiler before the program runs.
```

```quiz
q: Two C structs hold the same three fields, a double and two chars, in different orders. One is 24 bytes, the other 16. Which order is the smaller one, and why?
a: The one with the double first. A double must start at a multiple of 8. With a char before it, 7 bytes of padding are needed, and 7 more after the last char. With the double first, both chars follow directly and only 6 bytes of padding end the struct.
```

## mistakes
- Using a dot on a pointer, as in `s.minutes` where `s` is a `struct session *`. A pointer needs the arrow, `s->minutes`; gcc says so.
- Handing a struct to a function that should change it, without `&`. The function changes its own copy and yours stays as it was.
- Putting a text of 8 letters into `char app[8]`. gcc accepts it, and there is no room for the zero byte, so printing the name reads on into the next field. Give the array one byte more than the longest text.
- Adding up the field sizes to get the size of a struct. Padding makes it larger. Ask `sizeof`.
- Comparing two structs with `==`. gcc refuses it. Compare the fields.

## recap
- A struct is one box with named fields side by side, in the order you wrote them. A dot reaches a field; through a pointer, an arrow does.
- Assigning or passing a struct copies all its bytes. To change the caller's struct, pass its address.
- The compiler adds padding so each field starts where its type needs, so order changes the size. `sizeof` and `offsetof` show the real layout.
- A struct holds only bytes. A pointer inside it is copied as an address, and the thing it points at is not copied.

## next
Next, a project: a shelf of books in C, built from a struct, an array and pointers.
