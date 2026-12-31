---
id: rust-ownership
title: Ownership: one name frees each value
part: programming
order: 1340
minutes: 28
needs: [rust-variables]
---
## idea
The lesson on malloc ended with a rule that C could not check: every heap block has exactly one owner, who frees it once, after its last use. The memory bugs were that rule broken. No owner is a leak. Two owners is a double free. A block used after its owner freed it is a use after free. Python avoids the rule: it frees an object by itself when the last name pointing at it is gone, and pays for finding that out while the program runs. Rust keeps the rule and makes the compiler enforce it.

```term owner
in Rust, the one variable that holds a value. When the owner's scope ends, at its closing `}`, the value is freed. rustc writes that step into the program: there is no `free` to call, and none to forget.
```

```term String
text that can grow, with its bytes in a heap block. The variable itself is three numbers on the stack: the block's address, the length in use, and the room the block has. `String::from("Kokoro")` makes one from a text in quotes.
```

Those three numbers are the `scores`, `count` and `room` of your growing list in C, made into one type.

```term move
handing a value to a new owner. `let shelf = book;` copies the three numbers into `shelf`, and from that line on `book` may not be used. Passing a value to a function moves it into the function's parameter in the same way.
```

The old name is forbidden for a reason. After the copy, two variables hold the same address. If both stayed usable, both would free the block at the end: a double free. With a move there is always exactly one name responsible.

Numbers, `bool`, `char` and `&str` own no heap block. Copying their bytes gives two independent values, so both names stay usable. rustc calls such types `Copy`.

```term clone
`book.clone()` asks for a second heap block, copies the bytes into it, and gives the copy an owner of its own. It costs an allocation, so it is always written out.
```

A function that takes a `String` becomes its owner, and the block is freed when the function returns. A function that only needs to look takes `&String`, and the caller writes `&word`: the function is handed the address and the caller stays the owner. That is a borrow, and it has a lesson of its own soon.

## example
In `~/code/rust`, make `move.rs`. `as_ptr()` gives the address of the heap block, `len()` the length, `capacity()` the room. Predict which of the three variables share a block:

```rust
fn main() {
    let book = String::from("Kokoro");
    println!("book:  box {:p}, letters {:p}", &book, book.as_ptr());
    println!("       length {}, room {}", book.len(), book.capacity());

    let shelf = book;
    println!("shelf: box {:p}, letters {:p}", &shelf, shelf.as_ptr());

    let copy = shelf.clone();
    println!("copy:  box {:p}, letters {:p}", &copy, copy.as_ptr());
}
```

```bash
rustc move.rs && ./move
```

```output
book:  box 0x7ffd4d7ecee8, letters 0x55cc538e8d60
       length 6, room 6
shelf: box 0x7ffd4d7ecfa0, letters 0x55cc538e8d60
copy:  box 0x7ffd4d7ed018, letters 0x55cc538e8d80
```

Read the right-hand column. `book` and `shelf` name the same heap block: the move copied three numbers from one place in the frame to another and touched no letter. `copy` has a block of its own, 32 bytes further on, the step you measured between two small blocks in C. The boxes on the left lie on the stack, and each is a different variable. Your addresses differ.

The file has no `free`. Ask the tool from the lesson on memory bugs whether anything was left behind:

```bash
valgrind -q --leak-check=full ./move
```

It prints the four lines of the program and nothing else. Both blocks were freed at the closing `}` of `main`, by code that rustc added: one for `shelf`, one for `copy`, and none for `book`, which owned nothing by then.

Now use the old name. Add `println!("in the hand: {book}");` as the last line of `main` and build (the long line is folded here):

```output
error[E0382]: borrow of moved value: `book`
  --> move.rs:11:29
   |
 2 |     let book = String::from("Kokoro");
   |         ---- move occurs because `book` has type `String`,
   |              which does not implement the `Copy` trait
...
 6 |     let shelf = book;
   |                 ---- value moved here
...
11 |     println!("in the hand: {book}");
   |                             ^^^^ value borrowed here after move
```

The message names three places: where the value was made and why it moves, where it moved, and where it was used afterwards. A report from the address checker about a use after free named three places too: made, freed, used. This is the same story, told during the build, before a wrong program exists. "Borrowed" is the word for what `println!` does: it only looks. Take the line out again.

Now the case that surprises. Make `give.rs`:

```rust
fn letters(text: String) -> usize {
    text.len()
}

fn main() {
    let word = String::from("ember");
    println!("{} letters", letters(word));
    println!("{word}");
}
```

In C and in Python a function that counts letters leaves the caller's text alone. Predict what rustc says, then build:

```output
error[E0382]: borrow of moved value: `word`
 --> give.rs:8:16
  |
7 |     println!("{} letters", letters(word));
  |                                    ---- value moved here
8 |     println!("{word}");
  |                ^^^^ value borrowed here after move
  |
note: consider changing this parameter type in function `letters` to
      borrow instead if owning the value isn't necessary
 --> give.rs:1:18
  |
1 | fn letters(text: String) -> usize {
  |    -------       ^^^^^^ this parameter takes ownership of the value
```

The call moved `word` into the parameter `text`. `text` was the owner, `letters` returned, and the block was freed at its closing `}`. Line 8 would read freed memory, the exact bug of `after.c`, where a function freed a block its caller still used. The note says what to do: let the function borrow. Write `text: &String` in line 1 and `letters(&word)` in line 7, and it prints `5 letters` and `ember`.

## deeper
Here is `move.rs` before and after line 6:

```picture
 let book = String::from("Kokoro");

 stack: main's frame               heap
 +------------------------+
 | book   address   o------------> +---+---+---+---+---+---+
 |        length    6     |        | K | o | k | o | r | o |
 |        room      6     |        +---+---+---+---+---+---+
 +------------------------+

 let shelf = book;

 +------------------------+
 | book   (not usable)    |        +---+---+---+---+---+---+
 +------------------------+   +--> | K | o | k | o | r | o |
 | shelf  address   o---------+    +---+---+---+---+---+---+
 |        length    6     |
 |        room      6     |        one block, one owner, and
 +------------------------+        one free, at shelf's }
```

Nothing happens to `book` at run time. Its 24 bytes still lie in the frame, unchanged. "Not usable" exists only in the compiler: it refuses every line that names `book` after the move. So a move costs one copy of 24 bytes and no bookkeeping at all.

The same line, `b = a`, means three things in the three languages:

```picture
 C       char *b = a;   the address is copied. Both names work, and
                        nothing records who frees: a rule you keep.

 Python  b = a          the arrow is copied, and the object counts
                        its arrows while the program runs. It is
                        freed when the count reaches 0.

 Rust    let b = a;     the three numbers are copied, and a is
                        struck out during the build. The owner
                        frees at its closing brace.
```

Python's way is safe and costs a little at every assignment. C's way costs nothing and is safe only if you never slip. Rust's way costs nothing at run time and is checked, and the price is paid by you, at build time: some programs that would work are refused until you say who owns what.

A scope can be smaller than a function. Any pair of braces is one, and a value made inside is freed at the inner `}`. Values are freed in the reverse of the order they were made, as frames are given back on the stack.

Where the simple story ends: some data truly needs several owners, and the library has a type for it that counts its owners while the program runs, as Python does. You pay for the counting only where you ask for it. And Rust promises no double free and no use after free. It does not promise that no block is ever kept too long.

## exercise
Work in `~/code/rust`.

1. Write `own.rs`. A function `shout(text: &String)` prints `text.to_uppercase()`. In `main`, let `word` be `String::from("ember")`, call `shout(&word)`, let `other` be `word.clone()`, and print `other` and `word` on one line. Before you run it: how many heap blocks exist at the end of `main`, and who owns each?
2. Predict first: does `let n = 3; let m = n; println!("{n} {m}");` build? Add it and see.
3. Add a function `label(text: String)` that prints the text between square brackets. At the end of `main`, call it twice with the loop below. It runs its body with `round` as 0 and then 1, like `range(2)` in Python. Predict what rustc says about the second round, then build.

```rust
    for round in 0..2 {
        println!("round {round}");
        label(word);
    }
```

4. Repair it in two ways and say what each costs: once with `clone`, once by changing `label` to borrow.

```hint
In step 3, ask who owns the letters after the first call of label
has returned. For step 4, one repair makes a new block in every
round, and the other changes two places: the fn line and the call.
```

```answer
1. own.rs:

   fn shout(text: &String) {
       println!("{}", text.to_uppercase());
   }

   fn main() {
       let word = String::from("ember");
       shout(&word);
       let other = word.clone();
       println!("{other} {word}");
   }

   EMBER
   ember ember

   Two blocks at the end: word owns the first and other owns the
   clone. (to_uppercase made a third, a new String that println!
   used and that was freed at the end of that line.) shout only
   borrowed, so main still owned word afterwards.

2. Yes, it prints 3 3. An i32 owns no heap block, so it is copied,
   and both names stay usable.

3. error[E0382]: use of moved value: `word`
     --> own.rs:19:15
      |
   17 |     for round in 0..2 {
      |     ----------------- inside of this loop
   18 |         println!("round {round}");
   19 |         label(word);
      |               ^^^^ value moved here, in previous
      |                    iteration of loop

   Your line numbers may differ. The first round moves word into
   label, which frees it on return. The second round would hand
   over a freed block. rustc sees this without running the loop.

4. With clone: label(word.clone()); builds and prints round 0,
   [ember], round 1, [ember]. Each round asks for a new block,
   copies five bytes, and frees the block inside label. With a
   borrow: fn label(text:
   &String) and label(&word). No block is made or freed in the
   loop; label reads the caller's letters through an address. The
   borrow is the better repair when the function only looks.
```

## quiz
```quiz
q: In Rust, `let book = String::from("Kokoro");` is followed by `let shelf = book;`. What is copied, how many heap blocks exist, and which name may still be used?
a: Three numbers are copied: the block's address, the length and the room. There is still one heap block. Only `shelf` may be used: the value moved, and rustc refuses any later use of `book`.
```

```quiz
q: Why does Rust forbid the old name after a `String` is moved, when C lets both pointers be used after `char *b = a;`?
a: Both variables would hold the same address, and both would free the block when their scope ends: a double free. By allowing one name only, there is always exactly one owner responsible for the one free. C leaves that to a rule the programmer must keep.
```

```quiz
q: A Rust function is declared `fn letters(text: String) -> usize`. After `letters(word)`, the caller prints `word` and the build fails. What happened to the text, and how is the function changed so the caller keeps it?
a: The call moved the String into the parameter `text`, and it was freed when the function returned. Declare the parameter as `&String` and call `letters(&word)`: the function then borrows, reading through an address, and the caller stays the owner.
```

```quiz
q: In Rust, `let n = 3; let m = n;` leaves both names usable, but the same two lines with a `String` do not. What is the difference between the two types?
a: An `i32` is four bytes with nothing behind them, so a copy is a complete, independent value. A `String` holds the address of a heap block. Copying it would give two owners of one block, so it moves instead.
```

```quiz
q: A Rust program makes two Strings on the heap and contains no call that frees them, yet valgrind reports no leak. Where is the memory given back?
a: At the closing brace of each owner's scope. rustc adds the freeing code there during the build, once for each value that still has an owner, and nothing for a variable whose value was moved away.
```

```quiz
q: Python, C and Rust each decide differently when a heap value is freed. Name the three ways and what each costs.
a: Python counts the names that point at an object while the program runs and frees at zero: safe, with a small cost at run time. C frees when the programmer calls `free`: no cost, and unchecked. Rust frees when the single owner's scope ends, decided during the build: no cost at run time, and the compiler refuses programs where ownership is unclear.
```

## mistakes
- Using a name after its value moved. rustc stops with E0382 and marks the move. Lend the value with `&` when the other side only needs to look.
- Cloning everything to quiet the compiler. It builds, and each clone asks for a block and copies every byte. Clone when you really need a second, separate value.
- Writing `&` in the call and not in the function's line, or the other way round. A `String` and a `&String` are different types, and rustc reports mismatched types. Both places need it.
- Expecting a moved value to be freed at the move. Nothing is freed there. The block lives on under its new owner and is freed at that owner's closing brace.
- Passing a value into a function "to be safe" and then needing it again. A parameter of type `String` takes the value for good. Give it back with a return, or borrow.

## recap
- Every value has exactly one owner, a variable. When the owner's scope ends, rustc frees the value: no `free` is written.
- An assignment or a call moves a `String`: three numbers are copied, the heap block stays, and the old name may not be used again.
- Types with no heap block behind them, such as numbers, are copied instead, and both names stay usable.
- `clone` makes a real second block and is always written out.
- A move costs nothing at run time. The checking is done during the build, and the message names where the value was made, moved and used.

## next
Next, shapes for your data: structs with methods, and enums whose every case the compiler makes you handle.
