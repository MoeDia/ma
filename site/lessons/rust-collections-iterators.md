---
id: rust-collections-iterators
title: Vec, HashMap and iterators
part: programming
order: 1352
minutes: 30
needs: [rust-errors]
---
## idea
Python handed you a list and a dictionary that grow by themselves. In C you built the growing list by hand: an address, a count, a room, and `realloc` when it was full. Rust's library has both collections ready, with the types of their contents fixed during the build and the ownership rules applied to them.

```term Vec
a list that grows, holding values of one type: `Vec<i32>`. It is three numbers on the stack and a heap block, the list of `grow.c` as a type. `Vec::new()` is empty, `vec![3, 1, 4]` starts filled, `push` adds at the end. `scores[7]` panics past the end; `scores.get(7)` gives an `Option`.
```

```term HashMap
Rust's dictionary, a hash table: `HashMap<&str, u32>` maps texts to numbers. `insert(key, value)` stores a pair. `get(key)` gives an `Option`, because the key may be missing, where Python raises a KeyError.
```

A `for` loop over a collection has three forms, and they differ in ownership. `for x in &list` lends each item for reading. `for x in &mut list` lends each for writing. `for x in list` moves the whole list into the loop, which uses it up: the name cannot be used afterwards.

```term iterator
a value that hands out items one at a time. It has a method `next` that gives `Some(item)`, and `None` when nothing is left. `list.iter()` makes one that lends the items. It is the `__next__` of Python, with `None` in place of StopIteration.
```

```term closure
a function without a name, written between bars: `|score| score * 2`. It may use the variables around it. It is the `lambda` of Python.
```

Iterators have methods that turn one iterator into another. `map(f)` gives each item changed by `f`. `filter(f)` keeps the items for which `f` says true. Neither does any work when it is called. Like a generator in Python, each is a step that waits to be asked.

The work starts when something pulls: a `for` loop, or a method such as `sum()`, `count()`, `max()` or `collect()`. `collect()` builds a collection from the items, and the type on the left says which one.

## example
In `~/code/rust`, make `list.rs`. Predict how the room grows:

```rust
fn main() {
    let mut scores: Vec<i32> = Vec::new();
    for n in [3, 1, 4, 1, 5] {
        scores.push(n);
        println!("{} scores, room {}", scores.len(), scores.capacity());
    }
    println!("{:?}", scores);
    println!("{:?} {:?}", scores.get(1), scores.get(7));

    let total: i32 = scores.iter().sum();
    let big: Vec<i32> = scores
        .iter()
        .map(|score| score * 2)
        .filter(|double| *double > 5)
        .collect();
    println!("total {total}, big {:?}", big);
}
```

```bash
rustc list.rs && ./list
```

```output
1 scores, room 4
2 scores, room 4
3 scores, room 4
4 scores, room 4
5 scores, room 8
[3, 1, 4, 1, 5]
Some(1) None
total 14, big [6, 8, 10]
```

The first `push` asked for a block of four, and the fifth doubled it: `grow.c`, done for you. `get(7)` answered `None` where an index would have panicked. The chain reads from top to bottom as steps: lend each score, double it, keep the doubles above 5, collect what is left into a new `Vec`. `filter` lends each item to its test, so the closure follows the reference with `*`. In Python it is `[d for d in (s * 2 for s in scores) if d > 5]`.

Now the case that surprises. Make `lazy.rs`, where both closures print as they work. Predict the order of the lines:

```rust
fn main() {
    let scores = vec![3, 1, 4];
    let steps = scores
        .iter()
        .map(|s| {
            println!("  doubling {s}");
            s * 2
        })
        .filter(|d| {
            println!("  testing {d}");
            *d > 5
        });
    println!("the chain is built");
    let big: Vec<i32> = steps.collect();
    println!("{:?}", big);
}
```

```output
the chain is built
  doubling 3
  testing 6
  doubling 1
  testing 2
  doubling 4
  testing 8
[6, 8]
```

Building the chain ran no closure at all. `collect` then pulled, and each score went through both steps before the next one started. There was never a list of doubles. This is the generator pipeline of Python: one item travels the whole chain at a time.

Last, a dictionary. Make `days.rs`: minutes of reading, added up for each day.

```rust
use std::collections::HashMap;

fn main() {
    let log = [("mon", 25), ("tue", 40), ("mon", 20), ("wed", 30)];
    let mut minutes: HashMap<&str, u32> = HashMap::new();
    for (day, spent) in log {
        *minutes.entry(day).or_insert(0) += spent;
    }
    println!("{:?}", minutes);
    println!("{:?} {:?}", minutes.get("mon"), minutes.get("sun"));

    let mut rows: Vec<(&str, u32)> = minutes.into_iter().collect();
    rows.sort();
    for (day, spent) in rows {
        println!("{day}: {spent}");
    }
}
```

Run it twice and compare the first lines:

```output
{"mon": 45, "wed": 30, "tue": 40}
Some(45) None
mon: 45
tue: 40
wed: 30
```

`entry(day).or_insert(0)` is Python's `counts.get(day, 0)` and the store in one step: it finds the day's box, putting a 0 there first if the day is new, and gives a `&mut` to it. The `*` follows that reference to add. The first line differs from run to run: a `HashMap` has no order, and it is shuffled anew each time the program starts. For a fixed order the pairs are moved out with `into_iter()`, collected into a `Vec` and sorted. After that line `minutes` is gone: it was moved into the chain.

## deeper
`for` is a short way of writing calls to `next`. You can make the calls yourself:

```rust
    let scores = vec![3, 1, 4];
    let mut it = scores.iter();
    println!("{:?} {:?}", it.next(), it.next());
    println!("{:?} {:?}", it.next(), it.next());
```

It prints `Some(3) Some(1)` and then `Some(4) None`. The iterator over a `Vec` is two addresses: where it stands and where the block ends. `map` and `filter` each wrap the iterator below in a small struct that also holds the closure:

```picture
 scores.iter().map(...).filter(...)       16 bytes, on the stack

 +- Filter ---------------------------+
 |  the test |d| *d > 5               |   next: ask Map until the
 |  +- Map --------------------------+|         test says true
 |  |  the step |s| s * 2            ||   next: ask Iter, apply
 |  |  +- Iter ---------------------+||         the step
 |  |  |  here o--> [ 3 | 1 | 4 ]   |||   next: give the box, move
 |  |  |  end                       |||         one box on
 |  |  +----------------------------+||
 |  +--------------------------------+|
 +------------------------------------+
```

`collect` calls `next` on the outside, and each layer asks the one inside. That is the order you saw in `lazy.rs`. The whole chain is one value of 16 bytes with no heap block: the closures here use nothing from outside, so they take no room.

In Python each generator is an object on the heap, and each `next` is a call made while the program runs. Here every type in the chain is known during the build. With `-O`, rustc places the calls inline, and what is left is one loop with a doubling and a comparison in it, the machine code a `for` with an `if` written by hand would give. The chain costs nothing over the loop.

The borrow rules explain the three `for` forms. `push` may move the block, as `realloc` does, so it needs `&mut` access to the `Vec`. A loop over `&list` is a reader for as long as it runs. A `push` to the same list inside that loop is a writer beside a reader, and rustc refuses it. In Python the same loop runs, and the list grows under the loop's feet.

The shuffled order of a `HashMap` is deliberate. The lesson on hash tables showed that many keys in one bucket make a table slow. Someone who knew the hash function could send such keys on purpose, so each run mixes in a random number. Python's `dict` keeps the order of insertion and Rust's `HashMap` promises none. The library's `BTreeMap` has the same methods and keeps its keys sorted.

## exercise
Work in `~/code/rust`.

1. Write `shelf.rs`. Start `main` with the list below. With iterator chains, work out the total number of pages (`book.1` is the second part of a pair), and collect the titles of the books with more than 200 pages into a `Vec<&str>`. Print both. Predict them first.

```rust
    let books = vec![
        ("Kokoro", 248),
        ("Musashi", 970),
        ("Botchan", 176),
        ("Spring Snow", 389),
    ];
```

2. `books.iter().max_by_key(|book| book.1)` finds the book with the most pages. Predict its type before you print it with `{:?}`. Why is it not a plain pair?
3. Make an empty `Vec<String>` called `titles`, and fill it in a `for` loop over `&books` with `book.0.to_uppercase()`. In a second loop, `for title in titles`, print each title and its length. After the loop print `titles.len()`. Predict what rustc says, and repair it with one character.
4. Change one thing and predict again: inside the repaired loop, replace the print with `titles.push(title.clone());`. Which rule is broken?
5. Predict, then try: add the line `books.iter().map(|book| book.1 * 2);` at the end. What runs?

```hint
The total is a map to the page number and then sum(), with the
type written on the left: let total: u32 = ...; For step 2, ask
what the answer would be for an empty list. For step 3, look at
the three forms of for in the idea.
```

```answer
1 to 3. shelf.rs:

   fn main() {
       let books = vec![
           ("Kokoro", 248),
           ("Musashi", 970),
           ("Botchan", 176),
           ("Spring Snow", 389),
       ];
       let total: u32 = books.iter().map(|book| book.1).sum();
       let long: Vec<&str> = books
           .iter()
           .filter(|book| book.1 > 200)
           .map(|book| book.0)
           .collect();
       let longest = books.iter().max_by_key(|book| book.1);
       println!("{total} pages, long: {:?}", long);
       println!("{:?}", longest);

       let mut titles: Vec<String> = Vec::new();
       for book in &books {
           titles.push(book.0.to_uppercase());
       }
       for title in &titles {
           println!("{title} has {} letters", title.len());
       }
       println!("{} titles", titles.len());
   }

   1783 pages, long: ["Kokoro", "Musashi", "Spring Snow"]
   Some(("Musashi", 970))
   KOKORO has 6 letters
   MUSASHI has 7 letters
   BOTCHAN has 7 letters
   SPRING SNOW has 11 letters
   4 titles

2. It is an Option of a reference to a pair. An empty list has no
   longest book, so the answer may be None. Python's max raises a
   ValueError for an empty list when the program runs.

3. With for title in titles:

   error[E0382]: borrow of moved value: `titles`
   22 |     for title in titles {
      |                  ------ `titles` moved due to this implicit
      |                         call to `.into_iter()`
   ...
   25 |     println!("{} titles", titles.len());
      |                           ^^^^^^ value borrowed here after
      |                                  move
   help: consider iterating over a slice of the `Vec<String>`'s
         content to avoid moving into the `for` loop
      |
   22 |     for title in &titles {
      |                  +

   The loop took the whole Vec and freed it at its end. The one
   character is the &.

4. error[E0502]: cannot borrow `titles` as mutable because it is
   also borrowed as immutable. The loop is a reader of titles
   until it ends, and push is a writer: many readers or one
   writer. A push could move the block the loop is walking.

5. Nothing runs, and rustc warns:

   warning: unused `Map` that must be used
      = note: iterators are lazy and do nothing unless consumed

   map only built a step. Nothing pulled an item through it.
```

## quiz
```quiz
q: In Rust, `scores.iter().map(|s| s * 2)` is written on a line by itself, and nothing is doubled. Why, and what makes the work happen?
a: `map` only wraps the iterator in another one. Iterators are lazy: a step runs when an item is asked for. Something must pull, such as a `for` loop, `sum()` or `collect()`. rustc warns about an iterator that is built and never used.
```

```quiz
q: A Rust loop `for title in titles` runs over a `Vec<String>`, and a later line that uses `titles` does not build. What happened, and which form of the loop keeps the list?
a: `for title in titles` moves the whole `Vec` into the loop, which hands out each `String` and frees the list at the end. `for title in &titles` only lends the items for reading, and the list stays with its owner.
```

```quiz
q: Rust refuses `scores.push(1)` inside a loop `for s in &scores`. Which rule is that, and what could go wrong in a language that allows it?
a: Many readers or one writer. The loop holds a reader for as long as it runs, and `push` needs to write. A push may move the heap block to a new place, and the loop would go on reading the old, freed one. In Python the loop runs on over a list that grows beneath it.
```

```quiz
q: In Rust, `map.get("sun")` on a `HashMap` returns an `Option`, where Python's `d["sun"]` raises a KeyError for a missing key. What does the caller have to do in Rust, and when is a forgotten missing-key case found in each language?
a: The caller must handle both `Some(value)` and `None` before using the value, so a forgotten case is found during the build. In Python it is found when the program runs and the key happens to be missing.
```

```quiz
q: A Rust iterator chain with `map` and `filter` and a hand-written `for` loop with an `if` do the same job. How do they compare in speed in a build with `-O`, and why?
a: They are equal. Every type in the chain is known during the build, so the compiler places the calls to `next` and to the closures inline. What remains is one loop, the same kind of machine code as the hand-written one, with no heap block and no calls.
```

```quiz
q: A Rust program prints a `HashMap` with `{:?}`, and the order of the pairs changes from run to run. Why, and how do you print in a fixed order?
a: A `HashMap` promises no order, and each run mixes a fresh random number into its hash function so that nobody can craft keys that all land in one bucket. Collect the pairs into a `Vec` and sort it, or use a `BTreeMap`, which keeps its keys sorted.
```

## mistakes
- Writing `for x in list` and using the list afterwards. The loop took it. Write `for x in &list`.
- Building a chain and never pulling from it. `map` and `filter` alone do nothing. End with `collect()`, `sum()` or a `for`.
- Leaving out the type for `collect()` or `sum()`. rustc cannot know what to build, and asks for a type annotation. Write it on the left: `let big: Vec<i32> = ...`.
- Indexing with `list[i]` when `i` may be too large. The program panics. Use `get(i)` and handle `None`.
- Relying on the order of a `HashMap`. It differs on every run. Sort before printing or comparing.

## recap
- `Vec<T>` is the growing heap list of C as a type; `HashMap<K, V>` is the dictionary. `get` returns an `Option` on both.
- `for x in &list` reads, `for x in &mut list` writes, `for x in list` uses the list up.
- An iterator hands out items through `next`, which gives `Some(item)` or `None`.
- `map` and `filter` are lazy steps; `collect`, `sum` or a `for` pulls items through, one at a time.
- A chain is built from types known during the build, and with `-O` it becomes one plain loop.

## next
Next, traits and generics: one function for many types, with a promise the compiler checks.
