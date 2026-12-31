---
id: rust-borrowing
title: Lending without giving: references
part: programming
order: 1344
minutes: 30
needs: [rust-structs-enums]
---
## idea
Ownership alone is clumsy: a function that only wants to read a `String` would have to take it and hand it back. C's answer was the pointer. Then the trouble began, because nothing tied an address to the life of the box behind it. The address of a local outlived its frame. A pointer into a block went stale when `realloc` moved the block. A function freed what it was only lent. Rust keeps the pointer and adds the missing tie.

```term reference
a pointer that the compiler checks. `&book` makes one, and its type is written `&String`. Making one is called borrowing: the owner stays the owner. `*r` follows a reference as in C, and a method call or `println!` follows it for you.
```

```term &mut
a reference that may also write: `&mut text`, of type `&mut String`. The variable behind it must be `mut`.
```

rustc holds every borrow to two rules:

- A reference never outlives the value it points at.
- At any moment a value has either any number of `&` references, or exactly one `&mut` reference and no other. Many readers, or one writer.

The first rule removes the dangling pointer. The second removes the stale one: a writer may move or free what it writes to, so no reader may be looking while it does.

A borrow lasts from the line that makes the reference to the last line that uses it. It does not last to the closing brace.

```term slice
a reference to a run of boxes inside something else, kept as two numbers: an address and a length. `&scores[0..2]` borrows the first two boxes of an array of `i32`, and its type is `&[i32]`. `0..2` means index 0 up to, and not including, 2.
```

```term &str
a slice of text: the address of its first byte and its length in bytes. `&text[0..5]` borrows five bytes of a `String`. A text in quotes is a `&str` too: it points into the read-only part of the program, as it did in C.
```

A slice is C's "pointer and count", joined into one value that cannot lose its count. A function that reads text takes `&str`. It then accepts a text in quotes, a part of a `String`, and a whole `String` lent with `&`, because rustc turns a `&String` into a `&str` by itself.

## example
In `~/code/rust`, make `borrow.rs`. `sum` is the function of `walk.c`, without the separate count:

```rust
fn sum(scores: &[i32]) -> i32 {
    let mut total = 0;
    for score in scores {
        total += score;
    }
    total
}

fn add_tea(text: &mut String) {
    text.push_str(" tea");
}

fn main() {
    let scores = [3, 1, 4, 1, 5];
    println!("sum {} of {} scores", sum(&scores), scores.len());
    println!("first two: {}", sum(&scores[0..2]));

    let mut text = String::from("green");
    add_tea(&mut text);
    let word = &text[0..5];
    let rest = &text[6..];
    println!("{text} = {word} + {rest}");
    println!("word: {:p}, {} bytes", word.as_ptr(), word.len());
    println!("rest: {:p}, {} bytes", rest.as_ptr(), rest.len());
}
```

```bash
rustc borrow.rs && ./borrow
```

```output
sum 14 of 5 scores
first two: 4
green tea = green + tea
word: 0x55589db13d60, 5 bytes
rest: 0x55589db13d66, 3 bytes
```

`sum` was lent all five boxes and then two of them, and `main` still owned the array afterwards. `add_tea` was lent the `String` for writing: the call says `&mut`, so a reader of `main` sees that `text` may change there. `push_str` adds text at the end. `word` and `rest` are two readers at once, which is allowed, and neither copied a letter: `rest` starts 6 bytes after `word`, inside the same heap block. `&text[6..]` runs to the end. Your addresses differ.

Now the stale pointer of C. Make `grow.rs`. The second `String` is there so that something lies behind the block of the first. Predict the two addresses:

```rust
fn main() {
    let mut text = String::from("green");
    let other = String::from("black");
    let word = &text[0..5];
    println!("{word} at {:p}, {other} behind it", word.as_ptr());
    text.push_str(" tea, two cups, three minutes");
    println!("{text} at {:p}", text.as_ptr());
}
```

```output
green at 0x55ee0d86ad60, black behind it
green tea, two cups, three minutes at 0x55ee0d86ada0
```

The block moved. The longer text did not fit where it was, so `push_str` did what `realloc` did in `grow.c`: a new block, the bytes copied, the old block freed. `word` still holds the old address, `...d60`. That is harmless here, because `word` is never used after line 5.

Now use it. Add `println!("{word}");` as the last line, and build:

```output
error[E0502]: cannot borrow `text` as mutable because it is also
borrowed as immutable
 --> grow.rs:6:5
  |
4 |     let word = &text[0..5];
  |                 ---- immutable borrow occurs here
5 |     println!("{word} at {:p}, {other} behind it", word.as_ptr());
6 |     text.push_str(" tea, two cups, three minutes");
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow
  |                                              occurs here
7 |     println!("{text} at {:p}", text.as_ptr());
8 |     println!("{word}");
  |                ---- immutable borrow later used here
```

Read "immutable borrow" as a reader and "mutable borrow" as a writer. The message names three places: where the reader was made, where the writer comes in, and where the reader is used afterwards. Line 8 would have read freed memory. In C this builds, and a plain run prints `green` or rubbish, depending on what the heap did with the old block.

The surprise is that the first version built at all, with the same lines 4 and 6. The reason is the length of a borrow: in the first version the reader's last use was line 5, so by line 6 no reader existed, and the writer was alone.

## deeper
Here are the three variables of `borrow.rs` after `add_tea`:

```picture
 stack: main's frame          heap
 +--------------------+
 | text   address  o--------> +---+---+---+---+---+---+---+---+---+
 |        length   9  |       | g | r | e | e | n |   | t | e | a |
 |        room     10 |       +---+---+---+---+---+---+---+---+---+
 +--------------------+         ^                       ^
 | word   address  o------------+                       |
 |        length   5  |                                 |
 +--------------------+                                 |
 | rest   address  o------------------------------------+
 |        length   3  |
 +--------------------+
```

`text` owns the block and has three numbers. `word` and `rest` own nothing and have two: they will never free or grow anything, so they need no room. When the program runs, a reference is a plain address, 8 bytes, and a slice is 16. No counting and no test happens when one is made, copied or followed. The only tests left at run time are the bounds: `&text[0..20]` panics with `end byte index 20 is out of bounds`, where C would have read past the block.

Each rule is the cure for bugs you have met:

```picture
 the rule                         what it makes impossible

 a reference never outlives       the address of a local kept after
 its value                        the return (gone.c); a block read
                                  after its owner freed it (after.c)

 many readers, or one writer      a pointer into a block that was
                                  moved by growing it; a list changed
                                  while a loop walks over it
```

The last case exists in Python too. Remove an item from a list inside a `for` loop over that list, and the loop skips the item after it, without any error.

```term lifetime
the stretch of a program in which a reference may be used. It must lie inside the life of the value the reference points at.
```

Inside a function rustc works lifetimes out alone. At a function's edge it sees only the first line. With `fn first_word(text: &str) -> &str` one reference goes in, so the result must borrow from it. With two going in, rustc cannot tell which one the result borrows from, and asks you to say it: `fn longer<'a>(a: &'a str, b: &'a str) -> &'a str`. `'a` is a name for a lifetime. The line reads: the result may be used only while both `a` and `b` are alive. It changes nothing in the machine code. It is a note for the checker, as `const` in a C parameter was a note for the compiler.

Where the simple story ends: the checker is careful, not clever. `&mut scores[0]` and `&mut scores[1]` at the same time are refused, though they are different boxes, because rustc does not look into the indexes. Such code is restructured, or uses a library function made for the purpose.

## exercise
Work in `~/code/rust`.

1. Write `word.rs`. A function `first_word(text: &str) -> &str` returns the part of the text before the first space, or the whole text if there is none. `text.find(' ')` gives the index of the first space as an `Option<usize>`. In `main`, let `title` be `String::from("Spring Snow")`, keep `first_word(&title)` in `word`, and print it. Then print `first_word("Kokoro")`.
2. Predict first: make `title` a `mut` variable and add `title.push_str(", part one");` between the line that makes `word` and the line that prints it. Does it build? Then move the `push_str` line below the print. And now?
3. Change one thing and predict again. Replace the body of `main` with the lines below and build. Which C program is this?

```rust
    let kept;
    {
        let inner = String::from("Snow Country");
        kept = first_word(&inner);
    }
    println!("{kept}");
```

4. Add this function and call it with two titles. Read what rustc says, and apply the help it gives.

```rust
fn longer(a: &str, b: &str) -> &str {
    if a.len() >= b.len() {
        a
    } else {
        b
    }
}
```

```hint
In first_word, match on the Option: Some(i) gives the slice
&text[0..i], None gives text itself. For step 2, find the reader,
the writer, and the reader's last use. For step 3, ask where inner
is freed and where kept is used.
```

```answer
1. word.rs:

   fn first_word(text: &str) -> &str {
       match text.find(' ') {
           Some(i) => &text[0..i],
           None => text,
       }
   }

   fn main() {
       let title = String::from("Spring Snow");
       let word = first_word(&title);
       println!("{word}");
       println!("{}", first_word("Kokoro"));
   }

   Spring
   Kokoro

   word is a slice into the letters that title owns. Nothing was
   copied.

2. Between the two lines it does not build:

   error[E0502]: cannot borrow `title` as mutable because it is
   also borrowed as immutable
   10 |     let word = first_word(&title);
      |                           ------ immutable borrow occurs here
   11 |     title.push_str(", part one");
      |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here
   12 |     println!("{word}");
      |                ---- immutable borrow later used here

   word points into title's block, and push_str may move that
   block. Below the print it builds: the reader's last use is over
   before the writer starts.

3. error[E0597]: `inner` does not live long enough
   11 |         let inner = String::from("Snow Country");
      |             ----- binding `inner` declared here
   12 |         kept = first_word(&inner);
      |                           ^^^^^^ borrowed value does not
      |                                  live long enough
   13 |     }
      |     - `inner` dropped here while still borrowed
   14 |     println!("{kept}");
      |                ---- borrow later used here

   It is gone.c: an address that outlives the thing it points at.
   inner is freed at the inner brace, and kept would point into
   the freed block. "Dropped" is rustc's word for freed.

4. error[E0106]: missing lifetime specifier
     = help: this function's return type contains a borrowed
       value, but the signature does not say whether it is
       borrowed from `a` or `b`
   help: consider introducing a named lifetime parameter
     |
   1 | fn longer<'a>(a: &'a str, b: &'a str) -> &'a str {
     |          ++++     ++          ++          ++

   With that first line it builds, and
   println!("{}", longer("Kokoro", "Spring Snow")); prints
   Spring Snow. The result may be either argument, so it may be
   used only while both are alive.
```

## quiz
```quiz
q: Rust allows any number of `&` references to a value at once, or one `&mut` reference, but never both together. Which bug from C does this rule make impossible, and how?
a: The stale pointer. A writer may grow a block, and growing may move it and free the old one, as `realloc` does. A reader that still held the old address would read freed memory. With no reader alive while a writer exists, no such address can be left over.
```

```quiz
q: In Rust, `let word = &text[0..5];` is followed by `text.push_str("...");` and then `println!("{word}");`. The build fails. It succeeds when the `println!` line is moved above the `push_str`. Why?
a: A borrow lasts from where the reference is made to its last use. With the print last, the reader `word` is still alive when `push_str` needs to write, which breaks "many readers or one writer". With the print first, the reader's life is over before the writer starts.
```

```quiz
q: A Rust `&str` is made of two numbers and a `String` of three. What are they, and why does the `&str` not need the third?
a: A `&str` holds the address of the first byte and the length. A `String` holds address, length and the room of its heap block. A `&str` only borrows bytes that something else owns: it never grows or frees them, so it has no use for the room.
```

```quiz
q: A C function returns the address of one of its local variables, and the program builds. What does Rust do with a function that returns a reference to its own local variable, and which rule is behind it?
a: The build fails. A reference must not outlive the value it points at, and a local is freed when the function returns, so the reference would dangle from its first moment. The function has to return the value itself, which moves it to the caller.
```

```quiz
q: In Rust, what does `'a` mean in `fn longer<'a>(a: &'a str, b: &'a str) -> &'a str`, and what does it cost when the program runs?
a: `'a` names a lifetime. The line says the returned reference borrows from `a` or `b` and may be used only while both are alive. It is information for the compiler's check and produces no machine code, so it costs nothing at run time.
```

```quiz
q: When a Rust program runs, what is a reference made of, and which of the borrow rules are tested then?
a: A reference is a plain address of 8 bytes, or address and length for a slice. None of the borrow rules are tested at run time: all of that checking happens during the build. Only the bounds of an index or a slice are tested while running.
```

## mistakes
- Returning a reference to something made inside the function. The value is freed at the return. Return the value itself and let it move to the caller.
- Keeping a slice of a `String` or a list and then changing the owner. rustc stops with E0502. Finish reading first, or make an owned copy of the part with `.to_string()`.
- Declaring a parameter as `&String` when the function only reads text. It then refuses a text in quotes. Take `&str`.
- Reading a borrow error as a quarrel about syntax and adding `clone` until it builds. Each such message describes a real bug of C. Ask which one, and repair the order of the lines.
- Slicing text at a byte that lies inside a character. A slice counts bytes, and a letter with an accent takes two. The program panics at that line.

## recap
- A reference is a pointer the compiler checks: `&` to read, `&mut` to write.
- A reference never outlives its value: no dangling pointer.
- Many readers or one writer, never both: no stale pointer into a block that moved.
- A borrow lasts until the reference's last use, not to the end of the scope.
- A slice is an address and a length. `&str` is a slice of text, and functions that read text take it.

## next
Next, errors as values: `Result` is an enum like `Option`, and it takes the place of the error code in C and the exception in Python.
