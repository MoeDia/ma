---
id: rust-variables
title: Variables and types in Rust
part: programming
order: 1330
minutes: 25
needs: [rust-first-steps]
---
## idea
In Python a name is a label, and you may move it to any object at any time. In C a variable is a box with a fixed type, and three things about the box were left open: it holds leftover bytes until you write it, the size of an `int` is the system's choice, and a sum too large for the box is undefined. Rust keeps the box and closes all three gaps.

`let` makes a variable, and a variable made this way can never be given a second value. To allow change, say so.

```term mut
the word that lets a variable be written again: `let mut cups = 3;`. Without it, a second assignment stops the build.
```

Most variables are written once, so this costs little. In return, every place where something changes is marked in the text, and the later lessons on lending rest on rustc knowing exactly who may write.

Every value has a type that is fixed during the build. You seldom write it, because rustc works it out. When you want another one, it goes after a colon: `let level: u8 = 7;`.

```term i32
Rust's usual whole number: 4 bytes with a sign, about minus 2.1 billion to 2.1 billion. The name is the size: `i64` has 8 bytes, `u8` is one byte without a sign, 0 to 255. These sizes are the same on every PC.
```

```term usize
a whole number without a sign that is as wide as an address: 8 bytes on this PC. Lengths, counts and indexes have this type. It is the `size_t` of C.
```

A number with a point is an `f64`, 8 bytes. `true` and `false` are a `bool`. One character in single quotes is a `char`, which takes 4 bytes because it can hold any character of any script. Text in double quotes is a `&str`.

Types never mix by themselves. An `i32` times an `f64` does not build: you convert with `as`, as in `cups as f64`, and the text shows that it happens.

```term shadowing
a second `let` with a name that exists already. It makes a new variable, which may have another type, and the old one can no longer be reached by that name.
```

Two rules replace the gaps of C. A variable cannot be read before it is written: rustc follows every path through the function and refuses if one of them reads too early. And overflow is never undefined, as the second example shows.

## example
In `~/code/rust`, make `tea.rs`:

```rust
fn main() {
    let tea = "green tea";
    let mut cups = 3;
    cups = cups - 1;
    let price: f64 = 1.25;
    let hot = true;
    let grade = 'A';
    let level: u8 = 7;
    println!("{tea}: {cups} cups at {price} each");
    println!("hot {hot}, grade {grade}, level {level}");
    println!("total {}", price * cups as f64);

    let pages = "248";
    let pages = pages.len();
    println!("pages is now the number {pages}");
}
```

```bash
rustc tea.rs && ./tea
```

```output
green tea: 2 cups at 1.25 each
hot true, grade A, level 7
total 2.5
pages is now the number 3
```

`cups` changed because of its `mut`. `cups as f64` made an `f64` from the `i32` before the multiplication. `pages` was first a text, and the second `let` made a new `pages` that holds its length, 3, a `usize`. That is shadowing: two variables, one after the other, not one variable that changed its type.

Now take the `mut` away and build. Predict which line rustc marks:

```output
error[E0384]: cannot assign twice to immutable variable `cups`
 --> tea.rs:4:5
  |
3 |     let cups = 3;
  |         ---- first assignment to `cups`
4 |     cups = cups - 1;
  |     ^^^^^^^^^^^^^^^ cannot assign twice to immutable variable
  |
help: consider making this binding mutable
  |
3 |     let mut cups = 3;
  |         +++
```

This message has two marks. The `^` marks are the place of the mistake, and the `-` marks show an earlier place that explains it. Most of rustc's longer messages work this way: read the dashes as "because of this", and the carets as "this is not allowed". Put the `mut` back.

The second example is two C programs you know. `uninit.c` read a variable that one path never wrote, and neither gcc nor the address checker noticed. `more.c` added 1 to the largest `int`, and printed one answer plainly built and another with `-O2`. Here are both in Rust. Make `pick.rs`:

```rust
fn pick(day: i32) -> i32 {
    let minutes;
    if day < 5 {
        minutes = 25;
    }
    minutes
}

fn main() {
    println!("day 2: {} minutes", pick(2));
    println!("day 6: {} minutes", pick(6));
}
```

A function says what it gives back after `->`, and its last line, written without a `;`, is the value it returns. `rustc pick.rs` answers (long lines are folded here to fit the page):

```output
error[E0381]: used binding `minutes` is possibly-uninitialized
 --> pick.rs:6:5
  |
2 |     let minutes;
  |         ------- binding declared here but left uninitialized
3 |     if day < 5 {
  |        ------- if this `if` condition is `false`, `minutes` is
  |                not initialized
4 |         minutes = 25;
5 |     }
  |      - an `else` arm might be missing here, initializing `minutes`
6 |     minutes
  |     ^^^^^^^ `minutes` used here but it is possibly-uninitialized
```

rustc walked both paths, found the one where nothing is written, and named the missing `else`. In C that needed valgrind and a run that happened to take the path.

Now `more.rs`. Predict what each build prints for the largest `i32`:

```rust
fn can_grow(n: i32) -> bool {
    let next = n + 1;
    next > n
}

fn main() {
    println!("can 5 grow? {}", can_grow(5));
    println!("can the top grow? {}", can_grow(i32::MAX));
}
```

```bash
rustc more.rs && ./more
rustc -O more.rs && ./more
```

```output
can 5 grow? true

thread 'main' (10167) panicked at more.rs:2:16:
attempt to add with overflow
note: run with `RUST_BACKTRACE=1` environment variable to display a
backtrace
can 5 grow? true
can the top grow? false
```

The plain build stopped at the sum itself and named line 2, column 16. That stop is called a panic: the program ends on purpose with a message and exit code 101. The build with `-O` leaves the test out, and the sum wraps round to the lowest `i32`, so the comparison says `false`. Neither build said `true`, the answer gcc produced with `-O2`. Wrapping is a rule in Rust, so rustc may not reason "this sum never overflows" and delete the comparison. The number in brackets is a thread ID and differs on each run.

## deeper
The frame of `main` in `tea.rs` is the frame you drew for C. Print four addresses with `println!("{:p}", &cups);` and the like, and you get a picture such as this one:

```picture
 address          box                      type   bytes
                 +----------------------+
 0x7ffde7c0fecc  |          2           |  cups   i32    4
                 +----------------------+
 0x7ffde7c0fed0  |         1.25         |  price  f64    8
                 +----------------------+
 0x7ffde7c0fedf  |         true         |  hot    bool   1
                 +----------------------+
 0x7ffde7c0fee7  |          7           |  level  u8     1
                 +----------------------+
```

A type is the same thing as in C: a number of bytes and a way to read them. `{:p}` in a hole prints an address, and `&cups` gives one, as in C. Your addresses differ, and rustc may lay the boxes out in another order.

The lesson on undefined behaviour sorted every C operation into three kinds: defined, the system's choice, and undefined. Rust empties the last two rows. Sizes are in the names, so an `i32` is never the system's choice. And each undefined case of C has a defined answer here:

```picture
 the case                 C                  Rust

 a variable never         leftover bytes     the build stops (E0381)
 written is read

 a sum too large          undefined: the     plain build: panic
 for the type             compiler assumes   with -O: wraps, by rule
                          it cannot happen

 an int that holds 300    cut to 44, in      the build stops; `as`
 is stored in one byte    silence            cuts, and shows it
```

The plain build and the `-O` build still differ in one thing, and it is deliberate. Overflow is treated as a mistake you want to hear about while you work, so the plain build tests every sum. The fast build drops the tests to save time. When wrapping is what you mean, say so and both builds agree: `n.wrapping_add(1)`. When you want to know whether it fits, ask before the step, `n < i32::MAX`, exactly as in C.

`mut` belongs to the name, not to the value. That is new against both languages you know. In Python, whether a thing can change depends on its type: a list can, a string cannot. In C, everything can change unless marked `const`. In Rust nothing can change unless marked `mut`.

Where the simple story ends: Rust has a word, `unsafe`, that marks a block in which a few of C's promises are yours again. The library uses it inside, for the things only raw addresses can do. Nothing in this course needs it.

## exercise
Work in `~/code/rust`.

1. Write `vars.rs`. In `main`: a `cups` that starts at 3 and loses 1, a `tea` holding `"mint tea"`, and a `level` that is a `u8` of 7. Print `mint tea: 2 cups` and `level 7`.
2. Predict first, then try: set the level with `let level: u8 = 300;`. Does it build? Put 7 back.
3. Add `fn add_ten(n: u8) -> u8 { n + 10 }` above `main`, and print `add_ten(level)` and then `add_ten(250)`. Predict what `rustc vars.rs && ./vars` prints for each.
4. Change one thing and predict again: build with `rustc -O vars.rs` and run. What is the last line now, and where does that number come from?
5. Does `let wide: i64 = 5; let small: i32 = wide;` build? Read the message, then repair it with `as`.

```hint
A u8 has one byte: 0 to 255. 250 + 10 is 260, which is 256 + 4.
Think of more.rs: what does a plain build do with a sum that does
not fit, and what does a build with -O do?
```

```answer
1 and 3. vars.rs:

   fn add_ten(n: u8) -> u8 {
       n + 10
   }

   fn main() {
       let mut cups = 3;
       let tea = "mint tea";
       cups = cups - 1;
       println!("{tea}: {cups} cups");
       let level: u8 = 7;
       println!("level {level}");
       println!("level {}", add_ten(level));
       println!("level {}", add_ten(250));
   }

2. No:

   error: literal out of range for `u8`
    --> vars.rs:6:21
     |
   6 |     let level: u8 = 300;
     |                     ^^^
     |
     = note: the literal `300` does not fit into the type `u8`
             whose range is `0..=255`

   In C, an int that holds 300 goes into a one-byte variable
   without a word, and 44 is stored: the low byte.

3. mint tea: 2 cups
   level 7
   level 17

   thread 'main' (16944) panicked at vars.rs:2:5:
   attempt to add with overflow

   260 does not fit in a u8. The plain build tests the sum and
   panics at line 2, inside add_ten. echo $? prints 101.

4. The last line is level 4. With -O the test is left out and the
   sum wraps: 260 - 256 = 4. It is the same answer on every PC and
   with every compiler version, because wrapping is the rule.

5. No: error[E0308]: mismatched types, expected `i32`, found `i64`.
   An i64 may hold a number that an i32 cannot, so rustc will not
   convert in silence. let small: i32 = wide as i32; builds, and
   the `as` tells the reader that bytes may be cut off.
```

## quiz
```quiz
q: In Rust, `let cups = 3;` is followed by `cups = cups - 1;`. What happens, and what does the repair look like?
a: The build stops with E0384, "cannot assign twice to immutable variable". A variable can only be written again if it was made with `let mut cups = 3;`. Change is allowed only where the text says so.
```

```quiz
q: A Rust function declares `let minutes;`, sets it inside an `if` with no `else`, and then returns it. Why does this not build, when the same code in C builds and runs?
a: rustc follows every path through the function, and on the path where the `if` is false nothing was written to `minutes`. Reading a variable before it is written is a build error in Rust. C allows it and the read gives leftover bytes, which is undefined behaviour.
```

```quiz
q: The Rust function `fn next(n: i32) -> i32 { n + 1 }` is called with the largest `i32`. What happens in a plain build, and what in a build with `-O`? How does that differ from C?
a: The plain build panics with "attempt to add with overflow". The `-O` build wraps round to the lowest `i32`. Both are defined rules. In C the sum is undefined, so the compiler may assume it never happens and remove tests that depend on it.
```

```quiz
q: In Rust, `let pages = "248";` is followed by `let pages = pages.len();`. Is one variable changing its type? What is this called?
a: No. The second `let` makes a new variable with the same name, here a `usize`, and the old text can no longer be reached by that name. It is called shadowing. A variable's own type never changes.
```

```quiz
q: Rust refuses `price * cups` when `price` is an `f64` and `cups` an `i32`, although C would compute it. What does Rust want, and what is gained?
a: A conversion written in the text: `price * cups as f64`. Types never mix by themselves, so every place where a value is converted, and may lose something, can be seen by the reader.
```

```quiz
q: Python decides by type whether a value can change, and C lets everything change unless it is marked `const`. What does Rust do?
a: Nothing can change unless its name was made with `mut`. The mark belongs to the variable, not to the type: the same kind of value can be fixed under one name and changeable under another.
```

## mistakes
- Changing a variable that was made without `mut`. The build stops with E0384, and the help line shows where `mut` goes. Add it only when the value really has to change.
- Mixing number types, as in `2 + 1.5` or an `i32` with an `i64`. rustc refuses. Convert one side with `as`, or write both the same way: `2.0 + 1.5`.
- Trusting a sum because the `-O` build printed a number. The plain build would have panicked. Run the plain build while you work, and use `wrapping_add` only where wrapping is what you mean.
- Using `as` to make a number fit a smaller type without thinking. An `i32` that holds 300 becomes 44 with `as u8`: `as` cuts the high bytes off and says nothing more.
- Reading a shadowed name as a change of type. The old variable still exists until its scope ends; only the name moved on.

## recap
- `let` makes a variable that cannot change; `let mut` makes one that can.
- A type is a number of bytes and a way to read them, fixed during the build. The size is in the name: `i32`, `u8`, `f64`, `usize`.
- Types never mix in silence: convert with `as`.
- A variable cannot be read before it is written; rustc checks every path.
- Overflow is never undefined: the plain build panics, the `-O` build wraps, and `wrapping_add` says which you mean.

## next
Next, ownership: who frees a block of the heap, decided by the compiler and not by a rule people keep.
