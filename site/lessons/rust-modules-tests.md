---
id: rust-modules-tests
title: A project that grows: modules, cargo and tests
part: programming
order: 1356
minutes: 30
needs: [rust-traits-generics]
---
## idea
One file and one `rustc` command were enough so far. A program that grows needs three more things: a way to cut it into files and say which parts of a file the others may use, a build command that knows all the files, and tests. In C that took headers with declarations, a Makefile, and a test program you wrote yourself. In Python the files were modules, and the tests needed pytest, a tool from outside the language. Rust ships one tool that does all three.

```term cargo
Rust's project tool. `cargo new pace` makes a project folder. Inside it, `cargo build` compiles, `cargo run` compiles and runs, `cargo check` only checks, and `cargo test` compiles and runs the tests. cargo calls rustc for you.
```

```term Cargo.toml
the file that describes a project: its name, its version, the edition of the language, and the outside packages it needs. The projects of these lessons need none, so everything works without a network.
```

```term module
a named part of a program. The line `mod pace;` in `src/main.rs` tells rustc to read `src/pace.rs` as the module `pace`. What it holds is reached with its name in front: `pace::days_left`.
```

There are no headers and no declarations. rustc reads all files of the project together, so the function itself is all another file needs.

```term pub
the word that makes a function, struct or field usable from outside its module. Without it, everything is private to the module it is written in.
```

Private is the default, the reverse of Python, where everything in a module can be imported and a leading underscore is only a request. What is not `pub` can be changed later without breaking any other file, and the compiler guarantees it.

```term #[test]
a mark on a function that makes `cargo test` run it. The test passes when the function returns and fails when it panics. `assert_eq!(a, b)` panics when the two differ, and shows both.
```

Tests are written in the same file as the code, in a module of their own that is compiled only for `cargo test`.

## example
Make a project and look at it:

```bash
cd ~/code/rust
cargo new pace
cd pace
cat Cargo.toml src/main.rs
cargo run
```

```output
    Creating binary (application) `pace` package
[package]
name = "pace"
version = "0.1.0"
edition = "2024"

[dependencies]
fn main() {
    println!("Hello, world!");
}
   Compiling pace v0.1.0 (/home/you/code/rust/pace)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.09s
     Running `target/debug/pace`
Hello, world!
```

cargo also prints a note with a link to its manual. It wrote a first program, made the folder a git repository, and `cargo run` built `target/debug/pace` and started it. The times differ.

Now a module. It answers one question: at so many pages a day, how many days until the book is done? Make `src/pace.rs`:

```rust
pub fn days_left(pages: u32, per_day: u32) -> Option<u32> {
    if per_day == 0 {
        return None;
    }
    Some(whole_days(pages, per_day))
}

fn whole_days(pages: u32, per_day: u32) -> u32 {
    pages / per_day
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exact_days() {
        assert_eq!(days_left(90, 30), Some(3));
    }

    #[test]
    fn rest_adds_a_day() {
        assert_eq!(days_left(100, 30), Some(4));
    }

    #[test]
    fn zero_never_ends() {
        assert_eq!(days_left(100, 0), None);
    }
}
```

`#[cfg(test)]` says: compile the next item only for tests. `use super::*;` brings everything of the module around it within reach, the private `whole_days` too. Replace `src/main.rs` with:

```rust
mod pace;

fn main() {
    for (pages, per_day) in [(248, 31), (248, 0)] {
        match pace::days_left(pages, per_day) {
            Some(days) => println!("{pages} pages: {days} days"),
            None => println!("{pages} pages: never, at 0 a day"),
        }
    }
}
```

```bash
cargo run
```

```output
   Compiling pace v0.1.0 (/home/you/code/rust/pace)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.04s
     Running `target/debug/pace`
248 pages: 8 days
248 pages: never, at 0 a day
```

It looks right: 8 days of 31 pages are 248. Now the case that surprises. Predict what the three tests say, then run them (two long lines are folded here):

```bash
cargo test
```

```output
running 3 tests
test pace::tests::exact_days ... ok
test pace::tests::zero_never_ends ... ok
test pace::tests::rest_adds_a_day ... FAILED

failures:

---- pace::tests::rest_adds_a_day stdout ----

thread 'pace::tests::rest_adds_a_day' (25511) panicked at
src/pace.rs:23:9:
assertion `left == right` failed
  left: Some(3)
 right: Some(4)

test result: FAILED. 2 passed; 1 failed; 0 ignored; 0 measured;
0 filtered out; finished in 0.00s
```

The run by hand used numbers that divide evenly. The test asked about 100 pages at 30 a day: three days leave 10 pages over, so the answer is 4, and the code said 3. `left` is the first value given to `assert_eq!` and `right` the second. The message names the test and the line of the failed comparison, 23. A whole number has a method that divides and rounds up. In `whole_days`, write `pages.div_ceil(per_day)` and run `cargo test` again:

```output
running 3 tests
test pace::tests::exact_days ... ok
test pace::tests::rest_adds_a_day ... ok
test pace::tests::zero_never_ends ... ok

test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured;
0 filtered out; finished in 0.00s
```

The order of the lines can differ: the tests run at the same time. `cargo test rest` runs only the tests with `rest` in their name.

Last, the wall around a module. As the first line of `main`, add `println!("{}", pace::whole_days(100, 30));` and run `cargo check`:

```output
error[E0603]: function `whole_days` is private
 --> src/main.rs:4:26
  |
4 |     println!("{}", pace::whole_days(100, 30));
  |                          ^^^^^^^^^^ private function
  |
note: the function `whole_days` is defined here
 --> src/pace.rs:8:1
```

`whole_days` has no `pub`, so only `pace` and the test module inside it may call it. Take the line out.

## deeper
Here is the project after a few builds:

```picture
 pace/
   Cargo.toml          what the project is
   Cargo.lock          the exact versions of outside packages:
                       written by cargo, kept in git
   .gitignore          holds /target: built files stay out of git
   src/
     main.rs           starts the program, says  mod pace;
     pace.rs           the module pace, with its tests
   target/
     debug/pace        from cargo build: plain, with checks
     release/pace      from cargo build --release: optimised
```

cargo does the job of `make`. It knows which files belong to the project, and it rebuilds only when one of them changed: run `cargo build` twice, and the second run prints only the `Finished` line. `cargo build -v` shows the `rustc` command it runs. `cargo check` stops after the checking stage and writes no program, which makes it the quick question "does it still build?".

The two builds are the two ends you know from C. The `dev` profile is like `gcc -O0 -g`: fast to build, slow to run, overflow tests left in. `--release` is like `-O2`: the tests on sums are gone and the code is optimised. The difference is large for iterator chains, which rely on the compiler placing every small call inline. A loop of 50 million steps in the exercise takes 0.47 seconds in the debug build on this PC and 0.03 in the release build.

`cargo test` builds a second executable. It holds your code, the modules marked `#[cfg(test)]`, and a `main` written by cargo that runs each test function on a thread of its own and catches its panic. One failing test does not stop the others. When any test fails, `cargo test` ends with a code that is not 0, so a script can rely on it. The program built by `cargo build` holds no test code at all.

Because the tests sit inside the module, they can call its private functions. A pytest file imports a module from outside and sees what any other file sees.

In a cargo project the language server from the lesson on the editor works for Rust: mistakes are marked while you type, and saving tidies the file. `cargo fmt` does the same tidying from the terminal.

Where the simple story ends: `[dependencies]` is where outside packages, called crates, are listed. cargo downloads them at the next build, which needs the network once, and `Cargo.lock` records the exact versions so that every later build uses the same ones. A later lesson uses one.

## exercise
Work in `~/code/rust/pace`.

1. Test first. In the `tests` module, add a test `share_is_rounded_up`: `pages_per_day(100, 3)` must be `Some(34)`, and `pages_per_day(100, 0)` must be `None`. Predict what `cargo test` says before the function exists, and run it.
2. Write `pub fn pages_per_day(pages: u32, days: u32) -> Option<u32>` in `src/pace.rs`: the pages to read each day to finish in that many days, rounded up. Run `cargo test` until four tests pass. Use the function in `main` to print `248 pages in 7 days: 36 a day`.
3. Predict first: what does `git status --short` list in the project folder? Is `target` in the list?
4. Add the lines below at the end of `main`. `1..=50_000_000` is every whole number from 1 to 50 million, and it is an iterator. Run `cargo build` and `cargo build --release`, then `time ./target/debug/pace` and `time ./target/release/pace`. Predict which is faster, and by about how much.

```rust
    let total: u64 = (1..=50_000_000)
        .map(|pages| pace::days_left(pages, 30).unwrap_or(0) as u64)
        .sum();
    println!("{total} days for all sizes up to 50 million pages");
```

```hint
For step 1, the test module is compiled like any other code. What
does rustc say about a name that does not exist? For step 2, the
shape is that of days_left: a test for 0 first, then div_ceil.
In main, if let Some(share) = ... { } is enough.
```

```answer
1. It does not build, so no test runs:

   error[E0425]: cannot find function `pages_per_day` in this scope

   This is the failing test that comes before the code, as in the
   lesson on writing tests first.

2. In src/pace.rs:

   pub fn pages_per_day(pages: u32, days: u32) -> Option<u32> {
       if days == 0 {
           return None;
       }
       Some(pages.div_ceil(days))
   }

   and in the tests module:

       #[test]
       fn share_is_rounded_up() {
           assert_eq!(pages_per_day(100, 3), Some(34));
           assert_eq!(pages_per_day(100, 0), None);
       }

   test result: ok. 4 passed; 0 failed; ...

   In main:

       if let Some(share) = pace::pages_per_day(248, 7) {
           println!("248 pages in 7 days: {share} a day");
       }

3. ?? .gitignore
   ?? Cargo.lock
   ?? Cargo.toml
   ?? src/

   cargo new made a repository with nothing committed yet. target
   is not listed: .gitignore names it. Built files can be made
   again from the source, so they do not belong in git.

4. Both print
   41666691666670 days for all sizes up to 50 million pages

   debug:    real 0m0.476s
   release:  real 0m0.028s

   About 17 times faster on this PC; your numbers differ. In the
   debug build every step of the chain is a real call, and every
   sum is tested for overflow. In the release build the chain is
   one tight loop.
```

## quiz
```quiz
q: In a Rust project, `src/main.rs` contains the line `mod pace;` and calls `pace::days_left(...)`. What does the `mod` line do, and what must be true of `days_left` for the call to build?
a: `mod pace;` tells rustc to read `src/pace.rs` as the module `pace`. The function must be marked `pub` there. Without `pub` it is private to its module, and the call from `main.rs` stops the build.
```

```quiz
q: A Rust function works when tried by hand with one pair of numbers, and `cargo test` then reports `left: Some(3)` and `right: Some(4)` for an `assert_eq!`. What do the two lines mean, and what did the hand run miss?
a: `left` is the first value given to `assert_eq!`, here what the code returned, and `right` the second, what the test expected. The hand run used numbers for which the code happens to be right. The test asked about a case the hand run did not try.
```

```quiz
q: Rust tests are functions marked `#[test]` inside a module marked `#[cfg(test)]`, in the same file as the code. What are two effects of that arrangement?
a: The tests can call the module's private functions, because they are inside it. And the test module is compiled only for `cargo test`, so the program built by `cargo build` holds no test code.
```

```quiz
q: `cargo build` and `cargo build --release` build the same Rust project. How do the two programs differ, and when do you use each?
a: The plain build is not optimised and keeps tests such as overflow checks: it builds fast and runs slowly, which suits daily work. The release build is optimised and drops those tests: it takes longer to build and runs much faster, so it is the one to measure and to hand out.
```

```quiz
q: In Python every name in a module can be imported by another file. In Rust a function in a module cannot be called from another file unless it is marked `pub`. What does the stricter default give you?
a: A guarantee from the compiler about what the rest of the program can depend on. Anything not marked `pub` can be renamed, changed or removed, and no other file can break, because no other file was able to use it.
```

```quiz
q: A cargo project folder holds `Cargo.toml`, `src/` and `target/`. Which of them are kept in git, which is not, and why?
a: `Cargo.toml` and `src/` are the source of the project and are kept, with `Cargo.lock`. `target/` holds what the compiler built. It can be made again from the source at any time, so cargo lists it in `.gitignore`.
```

## mistakes
- Making a new file in `src/` and never naming it with `mod`. rustc does not read files by itself: without `mod pace;` the file is not part of the program, and its mistakes are not even reported.
- Marking everything `pub` to quiet E0603. The wall is the point. Make public only what other files really need.
- Measuring or handing out the debug build. It can be many times slower. Use `cargo build --release` and the program in `target/release`.
- Testing only the cases you had in mind when writing the code. Add the edges: zero, a rest after dividing, the largest value.
- Running `rustc src/main.rs` inside a cargo project. It builds outside cargo's folders and leaves a stray `main` in the project. Use `cargo build`.

## recap
- `cargo new` makes a project; `cargo run`, `cargo check`, `cargo test` and `cargo build --release` build it in the way each name says.
- A file becomes a module when another file says `mod name;`. Everything in it is private unless marked `pub`.
- A `#[test]` function passes if it returns and fails if it panics; `assert_eq!` shows both values when they differ.
- Tests live in the module they test, are compiled only for `cargo test`, and may use private functions.
- The debug build is for working, the release build for running: the same source, very different speed.

## next
Next, a project: the pages left in a list of books, built from structs, an error enum, iterators and tests.
