---
id: rust-structs-enums
title: Shapes for your data: structs, enums and match
part: programming
order: 1342
minutes: 30
needs: [rust-ownership]
---
## idea
A struct in C keeps a few values side by side under one name, and a class in Python adds the functions that work on them. Both say "this and this and this". Much real data has another shape: "this or that". A book is unread, or being read at some page, or finished. Neither language can say "or". In C you kept a number for the case and a field that only meant something in one of the cases. In Python you used `None`, or two flags. Nothing stopped a value that made no sense, such as a finished book at page 3, and nothing told you when a new case was forgotten somewhere. Rust has a type for "or", and the compiler checks every use of it.

```term struct
a type of your own made of named fields, as in C: `struct Book { title: String, pages: u32 }`. A value is written `Book { title: ..., pages: ... }`, and a field is read with a dot. `u32` is a whole number of 4 bytes without a sign.
```

```term impl
a block that holds the functions of a type. One whose first parameter is `&self` is a method, called with a dot: `book.left()`. `&self` borrows the value to read it, and `&mut self` borrows it to change it. A function without `self` is called on the type, as in `Book::new(...)`.
```

```term enum
a type whose value is exactly one of the cases you list. Each case may carry data of its own: `enum State { Unread, Reading(u32), Finished }`. A value is written `State::Reading(124)`.
```

```term match
a choice by case. Each arm is a pattern, `=>`, and what to do. A pattern such as `State::Reading(page)` also takes the data out and names it. rustc refuses a `match` that leaves a case out.
```

The page number exists only inside `Reading`, and a `match` arm is the only way to reach it. So data that belongs to one case cannot be read in another.

The library uses the same tool for a value that may be missing.

```term Option
the enum `Some(value)` or `None`. A function that may have no answer returns an `Option`, and the caller has to `match` before it can touch the value. Rust has no null pointer and no `None` that fits every type.
```

## example
In `~/code/rust`, make `book.rs`:

```rust
enum State {
    Unread,
    Reading(u32),
    Finished,
}

struct Book {
    title: String,
    pages: u32,
    state: State,
}

impl Book {
    fn new(title: &str, pages: u32) -> Book {
        Book {
            title: String::from(title),
            pages,
            state: State::Unread,
        }
    }

    fn left(&self) -> u32 {
        match self.state {
            State::Unread => self.pages,
            State::Reading(page) => self.pages - page,
            State::Finished => 0,
        }
    }

    fn read_to(&mut self, page: u32) {
        if page >= self.pages {
            self.state = State::Finished;
        } else {
            self.state = State::Reading(page);
        }
    }
}

fn main() {
    let mut book = Book::new("Kokoro", 248);
    println!("{}: {} pages left", book.title, book.left());
    book.read_to(124);
    println!("{}: {} pages left", book.title, book.left());
    book.read_to(248);
    println!("{}: {} pages left", book.title, book.left());
}
```

```bash
rustc book.rs && ./book
```

```output
Kokoro: 248 pages left
Kokoro: 124 pages left
Kokoro: 0 pages left
```

`Book::new` builds a value field by field; `pages` alone is short for `pages: pages`. The struct owns its title: when `book` is freed at the end of `main`, the title's heap block is freed with it. `left` only reads, so it takes `&self`. `read_to` changes the state, so it takes `&mut self`, and `main` had to write `let mut book` to allow it. In `left`, the arm `State::Reading(page)` does two things at once: it tests the case and gives the number inside a name. `match` is also a value: `left` returns whatever the chosen arm works out.

Now add a fourth case. A book can be lent out: put `Lent,` after `Finished,` in the enum, change nothing else, and build. Predict what rustc objects to:

```output
error[E0004]: non-exhaustive patterns: `State::Lent` not covered
  --> book.rs:24:15
   |
24 |         match self.state {
   |               ^^^^^^^^^^ pattern `State::Lent` not covered
   |
note: `State` defined here
  --> book.rs:1:6
   |
 1 | enum State {
   |      ^^^^^
...
 5 |     Lent,
   |     ---- not covered
```

The enum grew, and rustc went to the `match` that now has a hole. In a larger program it lists every such `match`, one error each, and that list is your work plan. In Python an `if` chain with a missing case runs on and returns `None`. Take `Lent,` out again.

Now a function that may have no answer. Add this method to the `impl` block:

```rust
    fn page(&self) -> Option<u32> {
        match self.state {
            State::Reading(page) => Some(page),
            State::Unread | State::Finished => None,
        }
    }
```

A `|` between two patterns means "or". In `main`, before the second `read_to`, ask for the bookmark, and print it once more at the very end:

```rust
    match book.page() {
        Some(page) => println!("bookmark at page {page}"),
        None => println!("no bookmark"),
    }
```

```rust
    println!("bookmark: {:?}", book.page());
```

```output
Kokoro: 248 pages left
Kokoro: 124 pages left
bookmark at page 124
Kokoro: 0 pages left
bookmark: None
```

`{:?}` is a hole that prints a value the way a programmer writes it, which is useful for a look at an `Option`. Now the case that surprises. A bookmark is a number, so try to add to it: change the last line to `println!("next page {}", book.page() + 1);` and build:

```output
error[E0369]: cannot add `{integer}` to `Option<u32>`
  --> book.rs:57:42
   |
57 |     println!("next page {}", book.page() + 1);
   |                              ----------- ^ - {integer}
   |                              |
   |                              Option<u32>
```

An `Option<u32>` is not a `u32`. It is a box that may be empty, and no arithmetic works on the box. In C the function would return a page number or a special value such as -1, and adding 1 to the -1 would build and run. In Python it would return `None`, and `None + 1` fails with a TypeError on the day that path is taken. Here the build stops until you `match` and say what happens in both cases.

## deeper
An enum value in memory is a small number that says which case it is, followed by room for the data of the largest case:

```picture
 size of State: 8 bytes

                      which case    data
                     +------------+------------+
 State::Unread       |   Unread   |  not used  |
                     +------------+------------+
 State::Reading(124) |  Reading   |    124     |
                     +------------+------------+
 State::Finished     |  Finished  |  not used  |
                     +------------+------------+
                         4 bytes      4 bytes
```

This is what you would build by hand in C: a struct with an `int` for the case and a field for the page. The bytes are the same. The difference is the door. In C any line may read the page field, whatever the case says, and gets leftovers when the case is wrong. In Rust the only way to the data is a `match` arm for the right case, so the mistake cannot be written.

The same idea decides how to model data. A `Book` with two flags, `started` and `finished`, and a `page` has four combinations of flags, and two of them make no sense. The enum has exactly the three legal shapes. When wrong states cannot be built, no code has to test for them.

A `Book` is 40 bytes in the frame: 24 for the three numbers of its `String`, 4 for `pages`, 8 for the state, and 4 of padding, the filler you met with C structs. Moving a `Book` copies those 40 bytes, and the title's letters stay where they are on the heap. Ownership forms a tree: `main` owns `book`, and `book` owns its title.

`Option` costs nothing where it matters most. `std::mem::size_of::<T>()` gives the size of a type, like `sizeof` in C. An `Option<u32>` is 8 bytes: the case, then the number. An `Option` of a reference is 8 bytes, the same as the reference alone, because `None` is stored as address 0. Inside the machine it is the null pointer of C. The difference is that the type says "this may be missing", and the compiler makes every user look first.

Where the simple story ends: an arm written `_ =>` matches every case not named above it. It is sometimes right, and it switches the check off: a case added later falls into it without a word.

## exercise
Work in `~/code/rust`. Prices are whole numbers of cents.

1. Write `order.rs`. An enum `Drink` has the cases `Water`, `Tea` and `Coffee(u32)`, where the number is how many shots of coffee go in. A struct `Order` has a `drink` and a number of `cups`. Give it `Order::new(drink, cups)` and a method `total(&self) -> u32`: water costs 0, tea 250, coffee 300 plus 50 for each shot, times the cups. In `main`, make the three orders below and print each total. Predict the three numbers first.

```rust
    let orders = [
        Order::new(Drink::Water, 1),
        Order::new(Drink::Tea, 2),
        Order::new(Drink::Coffee(2), 3),
    ];
    for order in orders {
        println!("{} cents", order.total());
    }
```

2. Values between square brackets make an array, as in C, and `for` walks it as in Python. Add a method `shots(&self) -> Option<u32>`: the number for a coffee, `None` for the rest. In the loop, print `2 shots in each cup` or `no coffee in it`.
3. Predict, then try: delete the `None` arm in `main`. Does it build?
4. Change one thing and predict again: add `Juice,` to the enum and build. How many errors, and at which lines? Repair them: juice costs 350, and add a fourth order so the new case is used.
5. Predict what these print, then add them to `main`: `let level: u8 = 250;`, then `println!("{:?}", level.checked_add(10));` and the same with 5.

```hint
total can match on self.drink and keep the price in a variable:
let price = match self.drink { ... }; then price * self.cups.
In shots, one arm gives Some(shots) and one arm names the two
other cases with a | between them. checked_add answers the
question "does the sum fit?" with an Option.
```

```answer
1 and 2. order.rs:

   enum Drink {
       Water,
       Tea,
       Coffee(u32),
   }

   struct Order {
       drink: Drink,
       cups: u32,
   }

   impl Order {
       fn new(drink: Drink, cups: u32) -> Order {
           Order { drink, cups }
       }

       fn total(&self) -> u32 {
           let price = match self.drink {
               Drink::Water => 0,
               Drink::Tea => 250,
               Drink::Coffee(shots) => 300 + 50 * shots,
           };
           price * self.cups
       }

       fn shots(&self) -> Option<u32> {
           match self.drink {
               Drink::Coffee(shots) => Some(shots),
               Drink::Water | Drink::Tea => None,
           }
       }
   }

   fn main() {
       let orders = [
           Order::new(Drink::Water, 1),
           Order::new(Drink::Tea, 2),
           Order::new(Drink::Coffee(2), 3),
       ];
       for order in orders {
           println!("{} cents", order.total());
           match order.shots() {
               Some(n) => println!("  {n} shots in each cup"),
               None => println!("  no coffee in it"),
           }
       }
   }

   0 cents
     no coffee in it
   500 cents
     no coffee in it
   1200 cents
     2 shots in each cup

3. No: error[E0004]: non-exhaustive patterns: `None` not covered.
   An Option has two cases, and a match must name both.

4. Two errors, both E0004 with `Drink::Juice` not covered: one at
   the match in total and one at the match in shots. Add
   Drink::Juice => 350, to the first, and write the second arm of
   shots as Drink::Water | Drink::Tea | Drink::Juice => None.
   Without an order that uses it, rustc warns that the variant
   Juice is never constructed.

5. None, then Some(255). 250 + 10 does not fit in a u8, and
   checked_add says so with None instead of panicking or wrapping.
   250 + 5 fits. This is "ask before the step" as a method.
```

## quiz
```quiz
q: A Rust enum is `enum State { Unread, Reading(u32), Finished }`. A new case `Lent` is added, and the program has three `match` blocks on a `State`. What happens at the next build, and why is that useful?
a: The build fails with one error for each `match` that does not cover `Lent`. A `match` must handle every case, so the compiler lists every place that needs a decision about the new case. Nothing is forgotten silently.
```

```quiz
q: A Rust function returns `Option<u32>`, and the caller writes `result + 1`. Why does this not build, and what would the same mistake do in C and in Python?
a: An `Option<u32>` is `Some(number)` or `None`, not a number, so arithmetic on it is a type error; the caller must `match` first. In C a special value such as -1 would be added to without complaint. In Python `None + 1` raises a TypeError when that line runs.
```

```quiz
q: In Rust's `enum State { Unread, Reading(u32), Finished }`, how can code get at the page number, and why can it never read a page number from an `Unread` value?
a: Only through a `match` arm with the pattern `State::Reading(page)`, which runs only when the value is that case. The data of a case cannot be reached any other way, so there is no line that reads it in the wrong case.
```

```quiz
q: A Rust method is declared `fn read_to(&mut self, page: u32)`. What must be true of the variable it is called on, and what does `&mut self` say that `&self` does not?
a: The variable must be made with `let mut`. `&mut self` says the method borrows the value in order to change it; `&self` borrows it only to read.
```

```quiz
q: A book is modelled with two flags, `started` and `finished`, and a page number. Why is an enum with the cases unread, reading at a page, and finished a better model?
a: Two flags allow four combinations, and some of them make no sense, such as finished and not started, or a page number for an unread book. The enum can only hold the three legal shapes, so no code has to test for the wrong ones.
```

```quiz
q: In Rust, an `Option` of a reference takes 8 bytes, the same as the reference alone. How is `None` stored, and what is then the difference from a null pointer in C?
a: `None` is stored as address 0, exactly like a null pointer. The difference is in the type: the compiler knows the value may be missing and refuses any use that has not first matched on `Some` and `None`.
```

## mistakes
- Ending a `match` with `_ =>` out of habit. It builds today, and a case added next month falls into it in silence. Name the cases, joined by `|` where they share an arm.
- Calling a method that takes `&mut self` on a variable made without `mut`. rustc stops with E0596 and shows where `mut` goes.
- Writing `Reading(124)` without the enum's name. A case is written `State::Reading(124)`. Only `Some` and `None` are known everywhere without their prefix.
- Using a special number such as 0 or -1 for "nothing", as in C. The caller can forget to test for it. Return an `Option`.
- Putting a `;` after the last expression of a function or an arm. The value is thrown away, and rustc reports mismatched types.

## recap
- A struct is "this and this"; an enum is "exactly one of these", and each case can carry its own data.
- `impl` holds a type's functions. `&self` reads, `&mut self` changes, and a function without `self` is called on the type.
- `match` must cover every case, and a pattern is the only way to the data inside a case.
- `Option` is the enum `Some(value)` or `None`: a value that may be missing is a different type from one that is always there.
- Model data so that wrong states cannot be written. Then nothing has to check for them.

## next
Next, references: lending a value without giving it away, and the one rule that makes the dangling pointers of C impossible.
