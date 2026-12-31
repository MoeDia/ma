---
id: rust-traits-generics
title: One function for many types: traits and generics
part: programming
order: 1354
minutes: 30
needs: [rust-collections-iterators]
---
## idea
A function that prints a short description should work for a book and for a trip. Python makes that easy: a function may call `item.summary()` on anything, and it works for every object that has the method. That is duck typing, and its cost is that a wrong object is found when the line runs, with an AttributeError. C offers the `void *`, an address with the type thrown away, which is what `malloc` returns. A function that takes one accepts anything, and the compiler can check nothing about what it is given.

Rust wants one function for many types as well, with the check done during the build. It needs a way to say what a type must be able to do.

```term trait
a named list of methods that a type can promise to have: `trait Summary { fn summary(&self) -> String; }`. A type keeps the promise with `impl Summary for Book { ... }`, which holds the bodies.
```

```term generic
written for a type to be named later. `fn announce<T>(item: &T)` has a type parameter `T`, and each call fills it in with a real type. `Vec<T>` and `Option<T>` are generic types.
```

```term bound
a condition on a type parameter: `<T: Summary>` reads "any type T that has made the promise Summary". Inside the function, the methods of the bound are the only thing known about `T`.
```

The check runs on both sides. A call with a type that lacks the trait does not build. And the function's body may use only what the bound promises, so it is sure to work for every type that will ever be passed.

You have used traits all along. A `{}` hole needs the trait `Display`, and `{:?}` needs `Debug`. `==` needs `PartialEq`, and `>` needs `PartialOrd`. `.clone()` is the method of `Clone`. The move messages named `Copy`. An iterator is anything with the trait `Iterator`, whose one required method is `next`.

```term derive
a line above a struct or enum that asks rustc to write an `impl` for it: `#[derive(Debug, Clone, PartialEq)]`. It works when every field has the trait already.
```

`format!` works like `println!` and gives the text back as a `String`.

## example
In `~/code/rust`, make `summary.rs`:

```rust
struct Book {
    title: String,
    pages: u32,
}

struct Trip {
    city: String,
    nights: u32,
}

trait Summary {
    fn summary(&self) -> String;
}

impl Summary for Book {
    fn summary(&self) -> String {
        format!("{} ({} pages)", self.title, self.pages)
    }
}

impl Summary for Trip {
    fn summary(&self) -> String {
        format!("{} nights in {}", self.nights, self.city)
    }
}

fn announce<T: Summary>(item: &T) {
    println!("new: {}", item.summary());
}

fn main() {
    let book = Book {
        title: String::from("Kokoro"),
        pages: 248,
    };
    let trip = Trip {
        city: String::from("Kyoto"),
        nights: 3,
    };
    announce(&book);
    announce(&trip);
}
```

```bash
rustc summary.rs && ./summary
```

```output
new: Kokoro (248 pages)
new: 3 nights in Kyoto
```

One `announce`, two types. Each call filled in `T`: with `Book` in the first, with `Trip` in the second. Now pass something that made no promise. Add `announce(&7);` as the last line of `main` and build:

```output
error[E0277]: the trait bound `{integer}: Summary` is not satisfied
  --> summary.rs:42:14
   |
42 |     announce(&7);
   |     -------- ^^ the trait `Summary` is not implemented for
   |     |           `{integer}`
   |     required by a bound introduced by this call
...
note: required by a bound in `announce`
  --> summary.rs:27:16
   |
27 | fn announce<T: Summary>(item: &T) {
   |                ^^^^^^^ required by this bound in `announce`
```

The message names the call, the type that lacks the trait, and the bound that asked for it. The same call in Python starts to run and fails inside the function: `'int' object has no attribute 'summary'`. Take the line out.

Now the case that surprises. Print the book itself: add `println!("{}", book);` and build.

```output
error[E0277]: `Book` doesn't implement `std::fmt::Display`
  --> summary.rs:42:20
   |
42 |     println!("{}", book);
   |               --   ^^^^ `Book` cannot be formatted with the
   |               |         default formatter
   |               required by this formatting parameter
```

rustc can print a `u32` and a `String`, and still does not guess how a `Book` should look. The same goes for `==` and for `.clone()`: a new type can do nothing until it promises. Make `show.rs`, where three promises are derived and the fourth is written by hand:

```rust
use std::fmt;

#[derive(Debug, Clone, PartialEq)]
struct Book {
    title: String,
    pages: u32,
}

impl fmt::Display for Book {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{} ({} pages)", self.title, self.pages)
    }
}

fn main() {
    let book = Book {
        title: String::from("Kokoro"),
        pages: 248,
    };
    let copy = book.clone();
    println!("{book}");
    println!("{:?}", copy);
    println!("same? {}", book == copy);
}
```

```output
Kokoro (248 pages)
Book { title: "Kokoro", pages: 248 }
same? true
```

`Display` has one method, `fmt`, which writes the value into the formatter `f` with `write!`, a third relative of `println!`. That is the `__str__` of Python. The derived `Debug` is its `__repr__`, the derived `PartialEq` its `__eq__`: two books are equal when all their fields are. In Python two objects of a class without `__eq__` compare as different, without any message. Here the comparison does not build until the promise is made.

## deeper
A generic function is compiled once for each type it is used with. Make `largest.rs`:

```rust
fn largest<T: PartialOrd>(items: &[T]) -> &T {
    let mut best = &items[0];
    for item in items {
        if item > best {
            best = item;
        }
    }
    best
}

fn main() {
    println!("{}", largest(&[3, 1, 4, 1, 5]));
    println!("{}", largest(&[2.5, 9.75, 0.5]));
    println!("{}", largest(&["tea", "water", "milk"]));
}
```

It prints 5, 9.75 and water. Build it with plain `rustc largest.rs` and list the names in the executable with the tool from the lesson on linking:

```bash
nm -C largest | grep "largest::largest"
```

```output
000000000000b860 t largest::largest::<f64>
000000000000b920 t largest::largest::<i32>
000000000000b7a0 t largest::largest::<&str>
```

Three functions in the machine code, from one in the text. Each is built for its type: the `i32` copy compares whole numbers, the `f64` copy compares numbers with a point, and the `&str` copy compares texts byte by byte.

```picture
 one function in three languages

 C       void *      one copy of machine code. It gets an address
                     and is told sizes. Nothing checks the type.

 Python  def f(x)    one copy. Each x.method() looks the name up
                     in the object while the program runs.

 Rust    fn f<T>     one copy for each type used, made during the
                     build. Each call inside is direct.
```

Because each copy knows its type, a call inside it is an ordinary call that the compiler can place inline. This is why the iterator chains of the last lesson cost nothing: `map` and `filter` are generic over the closure they hold. The price is a longer build and a larger executable.

The freeing that rustc adds at a closing brace is a trait as well. `Drop` has one method, `drop`, which runs when a value's owner goes out of scope. `String` and `Vec` use it to free their heap blocks, and the exercise uses it to watch ownership at work.

Where the simple story ends: a generic call needs the real type during the build. A list that mixes books and trips has no single `T`. For that, Rust has `dyn Summary`: a reference that carries, beside the address of the value, the address of a table of that type's methods, looked up while the program runs. It is Python's way, chosen only where it is needed.

## exercise
Work in `~/code/rust`.

1. Type `largest.rs` from above, with the first line as `fn largest<T>(items: &[T]) -> &T {`, without the bound. Predict what rustc objects to, then build. Apply the help it prints.
2. Predict how many lines `nm -C largest | grep -c "largest::largest"` counts if you add a fourth call, `largest(&[7, 8])`. Try it.
3. Write `drop.rs`. A struct `Loud` has a field `name: String`. Give it the trait `Drop`: the method is `fn drop(&mut self)` and prints `freeing` and the name. A function `take(item: Loud)` prints `take has` and the name. In `main`, make a `Loud` named `a` and one named `b`, call `take(a)`, then print `end of main, b is still here`, taking the `b` from `b.name`. Predict the order of all four lines before you run it.
4. Change one thing and predict again: make `take` borrow, with `item: &Loud` and `take(&a)`. In which order are `a` and `b` freed now?

```hint
For step 1, the body compares two values of type T. Which trait
stands behind > ? For step 3, a value is freed where its owner's
scope ends. Who owns a after the call, and where does that
owner's scope end?
```

```answer
1. error[E0369]: binary operation `>` cannot be applied to type
   `&T`
     |
   4 |         if item > best {
     |            ---- ^ ---- &T
     |            |
     |            &T
     |
   help: consider restricting type parameter `T` with trait
         `PartialOrd`
     |
   1 | fn largest<T: std::cmp::PartialOrd>(items: &[T]) -> &T {
     |             ++++++++++++++++++++++

   Without a bound nothing is known about T, so nothing may be
   done with it. The body is checked once, against the bound, and
   not again for each call. <T: PartialOrd> is enough: the short
   name is known everywhere.

2. Still 3. [7, 8] is an array of i32, and the copy for i32 exists
   already. A copy is made for each type, not for each call.

3. drop.rs:

   struct Loud {
       name: String,
   }

   impl Drop for Loud {
       fn drop(&mut self) {
           println!("freeing {}", self.name);
       }
   }

   fn take(item: Loud) {
       println!("take has {}", item.name);
   }

   fn main() {
       let a = Loud {
           name: String::from("a"),
       };
       let b = Loud {
           name: String::from("b"),
       };
       take(a);
       println!("end of main, {} is still here", b.name);
   }

   take has a
   freeing a
   end of main, b is still here
   freeing b

   a moved into take, so it is freed at take's closing brace,
   before main goes on. b is freed at the end of main. Nothing is
   printed for a there: main no longer owned it.

4. take has a
   end of main, b is still here
   freeing b
   freeing a

   main kept both. They are freed at its closing brace in the
   reverse of the order they were made.
```

## quiz
```quiz
q: A Rust function is declared `fn announce<T: Summary>(item: &T)`. What does `<T: Summary>` say, and what happens when the function is called with a type that has no `impl Summary`?
a: It says the function works for any type `T` that has promised the methods of the trait `Summary`. A call with a type that has not made the promise does not build: rustc names the call, the type and the bound.
```

```quiz
q: A Python function calls `item.summary()` on whatever it is given, and a Rust function takes `item: &T` with `T: Summary`. Both are passed a number by mistake. When and where does each language report it?
a: Python reports it when the line runs, inside the function, as an AttributeError; a call that is never reached is never checked. Rust reports it during the build, at the call, because the number's type has not implemented the trait.
```

```quiz
q: A generic Rust function `largest<T: PartialOrd>` is called with a slice of `i32`, a slice of `f64` and a slice of `&str`. How many copies of it are in the executable, and what does that buy?
a: Three, one for each type, made by the compiler during the build. Each copy uses the right instructions for its type and calls other functions directly, so they can be placed inline. The cost is a larger program and a longer build.
```

```quiz
q: In Rust, printing a struct of your own with `println!("{}", book)` does not build, though its fields are a `String` and a `u32`. Why, and what are the two ways to make a struct printable?
a: `{}` needs the trait `Display`, and a new type has no traits until it is given them. Write `impl fmt::Display for Book` with a `fmt` method for `{}`, or put `#[derive(Debug)]` above the struct and print with `{:?}`.
```

```quiz
q: Inside a Rust function `fn largest<T>(items: &[T])` with no bound on `T`, the line `if item > best` does not build, even if every caller passes numbers. Why is the body checked that way?
a: The body is checked once, for all types that could ever be passed, and without a bound nothing is known about `T`. The bound `T: PartialOrd` states the promise the body relies on. In return, a call that builds is sure to work inside the function.
```

```quiz
q: C's `void *` and Rust's generic `<T>` both let one function handle many types. What does each know about the type inside the function?
a: A `void *` is an address with the type thrown away: the function must be told sizes and trusts them, and the compiler checks nothing. A generic function is compiled separately for each real type, so inside each copy the type is fully known and checked.
```

## mistakes
- Expecting a new struct to print, compare or clone by itself. Each of those is a trait. Derive `Debug`, `Clone` and `PartialEq`, and write `Display` by hand.
- Using an operator or a method on a `T` without a bound for it. rustc stops and names the trait to add.
- Deriving a trait for a struct that has a field without it. The derive fails and points at the field. Give the field's type the trait first.
- Writing `impl Book { fn summary ... }` when a trait was meant. The method exists, but the type has not promised `Summary`, and a generic function with that bound still refuses it. Write `impl Summary for Book`.
- Reaching for `dyn` first. A generic function is checked more closely and runs faster. Use `dyn` when one collection must hold different types.

## recap
- A trait is a promise of methods. `impl Trait for Type` keeps it, and `#[derive(...)]` lets rustc write the common ones.
- A generic function with a bound, `<T: Trait>`, works for every type that made the promise, and is checked during the build at the call and in the body.
- Each use with a new type compiles a separate copy, so generic code runs as fast as code written for one type.
- `{}`, `{:?}`, `==`, `>`, `.clone()`, iterators and the freeing at a closing brace are all traits: `Display`, `Debug`, `PartialEq`, `PartialOrd`, `Clone`, `Iterator`, `Drop`.

## next
Next, a project that grows: several files as modules, cargo to build them, and tests that live beside the code.
