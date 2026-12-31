---
id: proj-pagesleft
title: Project: pages left, in Rust
part: programming
order: 1360
minutes: 40
needs: [rust-errors]
---
## idea
Nothing new here: you build one small program from what the Rust lessons taught, and each part has a reason.

The task: each line of text describes a book as `title;pages;read`, such as `Kokoro;248;124`. The program prints how many pages are left in each book and the total still to read. Lines come from people, so some are wrong: a number is mistyped, a field is missing, or more pages were read than the book has. A wrong line is reported with its reason and skipped. It must never stop the program or slip into the total.

The design rests on one decision: a line is checked once, at the border, and what comes out of the check is a type that cannot be wrong.

- `Book` is a struct with a public `title` and two private numbers, `pages` and `read`. Because they are private, no other file can build a `Book` by hand.
- `parse(line)` is the only door. It returns a `Result<Book, LineError>` and gives `Ok` only when `read` is not larger than `pages`.
- `left()` can then subtract without a test: every `Book` that exists has passed through the door.
- `LineError` is an enum with one case for each way a line can be wrong, and each case carries what the message needs.

Build it in four pieces as a cargo project, and run `cargo test` after each one:

1. `src/book.rs`: the struct, `left`, and a first test. The example does this piece.
2. The error enum, and a private helper `number` that turns a text into a `u32` or a `LineError`.
3. `parse`, with a test for a good line and one for each kind of bad line.
4. `Display` for the error, and `main`: a loop over the lines, a `match` on each result, and a running total.

The tests come with each piece, in the module, so every later change is checked against all the earlier ones.

## example
Make the project and its first piece:

```bash
cd ~/code/rust
cargo new pagesleft
cd pagesleft
nvim src/book.rs
```

```rust
#[derive(Debug, PartialEq)]
pub struct Book {
    pub title: String,
    pages: u32,
    read: u32,
}

impl Book {
    pub fn left(&self) -> u32 {
        self.pages - self.read
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn left_is_pages_minus_read() {
        let book = Book {
            title: String::from("Kokoro"),
            pages: 248,
            read: 124,
        };
        assert_eq!(book.left(), 124);
    }
}
```

In `src/main.rs`, keep the `main` that cargo wrote and put `mod book;` above it. Then:

```bash
cargo test
```

```output
running 1 test
test book::tests::left_is_pages_minus_read ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured;
0 filtered out; finished in 0.00s
```

The test sits inside the module, so it may fill the private fields. Now try the same from outside. Replace `main` with this, predict what `cargo check` says, and run it:

```rust
fn main() {
    let book = book::Book {
        title: String::from("Spring Snow"),
        pages: 175,
        read: 200,
    };
    println!("{}: {} pages left", book.title, book.left());
}
```

```output
error[E0451]: fields `pages` and `read` of struct `Book` are private
 --> src/main.rs:6:9
  |
4 |     let book = book::Book {
  |                ---------- in this type
5 |         title: String::from("Spring Snow"),
6 |         pages: 175,
  |         ^^^^^ private field
7 |         read: 200,
  |         ^^^^ private field
```

That refusal is the design at work. This book has 175 pages and 200 read. If `main` could build it, `left` would work out 175 minus 200 in a `u32`: a panic in the debug build, and 4294967271 pages left in the release build. With private fields, the only code that can make a `Book` is code in `book.rs`, and the exercise puts a check there. Put the plain `main` back.

## deeper
Here is the path of one line through the finished program:

```picture
 "Spring Snow;175;200"       text from outside: anything may be in it
          |
          |  book::parse     the only door into the module
          v
 Result<Book, LineError>
     |             |
     | Ok          | Err     main must match both
     v             v
   Book          LineError   Fields(2), NotNumber("9x7") or
   read <= pages             PastEnd(200, 175): each case has
   for certain               an arm that writes its message
```

The idea has a short name: check at the border, then trust the type. Input is checked in one place, and the result of the check is not a `true` that someone may forget to look at. It is a value of a type that only the check can produce. Everything behind the door works with data that is known to be good, and needs no tests of its own.

Sort the mistakes this program can meet by who catches them:

```picture
 caught during the build       a Book built outside its module
                               a LineError case with no message
                               a parse result used without a match
                               a private helper called from main

 caught by cargo test          wrong arithmetic in left or parse
                               a message that changed by accident

 handled while running         the faults of the input itself, each
                               turned into a value and printed
```

Only the last row costs anything at run time, and it is the row that has to: no compiler can know what a person will type.

Compare the same project in the other two languages. In the shelf project in C, a book was a struct whose fields any function could write, and a C function that fails returns a special value that the caller has to remember to test. In Python the class would look tidy, and still any line anywhere could set `book.read = 999`, and a forgotten `except` would show itself on the day a bad line arrived. Both versions can be made correct. In neither does the language tell you when they stop being correct.

`parse` builds a `Vec` of the three fields for each line. That is a small heap block made and freed once for each line, and it is the plain way to write it. A program that reads millions of lines would take the fields from the iterator one at a time.

Where the simple story ends: the wall stands around the module, not around the struct. The tests, and any other function you add to `book.rs`, can still fill the fields by hand. The smaller the module, the more its promise is worth.

## exercise
Work in `~/code/rust/pagesleft`. Predict first: the line `Spring Snow;175;200` says 200 pages read of 175. Should `parse` give `Ok` with 0 pages left, or an `Err`? Decide before you write piece 3.

1. Piece 2. In `src/book.rs`, add `pub enum LineError` with the cases `Fields(usize)` for a wrong number of fields, `NotNumber(String)` for the text that is no number, and `PastEnd(u32, u32)` for pages read and pages in the book. Derive `Debug` and `PartialEq` for it. Add a private `fn number(text: &str) -> Result<u32, LineError>` that parses a `u32`. `text.to_string()` makes the `String` for the error. `cargo test` warns that `number` is never used; the next piece uses it.
2. Piece 3. Write `pub fn parse(line: &str) -> Result<Book, LineError>`. `line.split(';')` is an iterator over the parts; collect it into a `Vec<&str>`. Anything but three fields is an error. Get both numbers with `number(...)?`. Add four tests: `Kokoro;248;124` has 124 left, `Musashi;970;9x7` is `NotNumber`, `Spring Snow;175;200` is `PastEnd`, and `Botchan;176` is `Fields(2)`. Run `cargo test` until five tests pass.
3. Piece 4. Add `use std::fmt;` and write `impl fmt::Display for LineError`, with a message for each case. In `main`, loop over the five lines below. Print `Kokoro: 124 pages left` for a good line, and for a bad one the line and the reason. End with the total. Predict the total before `cargo run`.

```rust
    let lines = [
        "Kokoro;248;124",
        "Musashi;970;9x7",
        "Spring Snow;175;200",
        "Botchan;176",
        "Snow Country;175;0",
    ];
```

4. Change one thing and predict again. A line may have an empty title, as in `;100;5`. Add the case `NoTitle,` to the enum and run `cargo check` before you change anything else. Where does rustc stop? Finish the case: a message, the check in `parse` with `fields[0].is_empty()`, and a test.
5. All or nothing. `collect()` can build a `Result` that holds a `Vec`: it is `Ok` with every book when every line is good, and otherwise the first `Err`. Add the lines below to `main` and predict what they print.

```rust
    let shelf: Result<Vec<book::Book>, book::LineError> =
        lines.iter().map(|line| book::parse(line)).collect();
    match shelf {
        Ok(books) => println!("all {} lines are good", books.len()),
        Err(why) => println!("first bad line: {why}"),
    }
```

```hint
number is a match on text.parse::<u32>(): Ok(n) gives Ok(n), and
Err(_) gives Err(LineError::NotNumber(text.to_string())). In
parse, test fields.len() != 3 first, then the two numbers, then
read > pages. In a test, parse(...).unwrap() is the right tool: a
panic there is a failed test. To compare an error, write
assert_eq!(parse("..."), Err(LineError::Fields(2))).
```

```answer
The prediction: an Err. 200 of 175 is a mistake in the line, not
a finished book, and 0 would hide it in the total.

src/book.rs, pieces 1 to 4:

   use std::fmt;

   #[derive(Debug, PartialEq)]
   pub struct Book {
       pub title: String,
       pages: u32,
       read: u32,
   }

   impl Book {
       pub fn left(&self) -> u32 {
           self.pages - self.read
       }
   }

   #[derive(Debug, PartialEq)]
   pub enum LineError {
       Fields(usize),
       NotNumber(String),
       PastEnd(u32, u32),
   }

   impl fmt::Display for LineError {
       fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
           match self {
               LineError::Fields(n) => write!(f, "{n} fields, 3 wanted"),
               LineError::NotNumber(t) => write!(f, "{t} is not a number"),
               LineError::PastEnd(r, p) => write!(f, "page {r} of {p}"),
           }
       }
   }

   fn number(text: &str) -> Result<u32, LineError> {
       match text.parse::<u32>() {
           Ok(n) => Ok(n),
           Err(_) => Err(LineError::NotNumber(text.to_string())),
       }
   }

   pub fn parse(line: &str) -> Result<Book, LineError> {
       let fields: Vec<&str> = line.split(';').collect();
       if fields.len() != 3 {
           return Err(LineError::Fields(fields.len()));
       }
       let pages = number(fields[1])?;
       let read = number(fields[2])?;
       if read > pages {
           return Err(LineError::PastEnd(read, pages));
       }
       Ok(Book {
           title: fields[0].to_string(),
           pages,
           read,
       })
   }

The tests, inside mod tests, after the first one:

       #[test]
       fn a_good_line() {
           let book = parse("Kokoro;248;124").unwrap();
           assert_eq!(book.title, "Kokoro");
           assert_eq!(book.left(), 124);
       }

       #[test]
       fn a_bad_number() {
           let wanted = LineError::NotNumber("9x7".to_string());
           assert_eq!(parse("Musashi;970;9x7"), Err(wanted));
       }

       #[test]
       fn read_past_the_end() {
           let wanted = LineError::PastEnd(200, 175);
           assert_eq!(parse("Spring Snow;175;200"), Err(wanted));
       }

       #[test]
       fn too_few_fields() {
           assert_eq!(parse("Botchan;176"), Err(LineError::Fields(2)));
       }

src/main.rs, with the list of lines at the top of main:

   mod book;

   fn main() {
       let lines = [ ... ];
       let mut total = 0;
       for line in lines {
           match book::parse(line) {
               Ok(book) => {
                   total += book.left();
                   println!("{}: {} pages left", book.title, book.left());
               }
               Err(why) => println!("skipped \"{line}\": {why}"),
           }
       }
       println!("{total} pages to go");
   }

   Kokoro: 124 pages left
   skipped "Musashi;970;9x7": 9x7 is not a number
   skipped "Spring Snow;175;200": page 200 of 175
   skipped "Botchan;176": 2 fields, 3 wanted
   Snow Country: 175 pages left
   299 pages to go

A \" inside a text is a quote sign that does not end the text.
The match on self in fmt works through a reference, so n, t, r
and p are references to the insides, and write! follows them.

4. rustc stops at the match in fmt:

   error[E0004]: non-exhaustive patterns: `&LineError::NoTitle`
   not covered

   It does not stop in main: main prints every error through
   Display and never names the cases. The new arm is
   LineError::NoTitle => write!(f, "no title"), and the check in
   parse, after the test for three fields, is
   if fields[0].is_empty() { return Err(LineError::NoTitle); }

5. first bad line: 9x7 is not a number

   collect stopped at the second line and never parsed the rest.
   The loop above reports every bad line and keeps the good ones;
   this form answers one question, whether the whole list is
   good. The type on the left chose between them.
```

## quiz
```quiz
q: A Rust struct `Book` has private fields `pages` and `read`, and the only public function that builds one refuses a line where `read` is larger than `pages`. Why can the method `left`, which works out `pages - read` in a `u32`, do without a test?
a: No code outside the module can build or change a `Book`, so every `Book` that exists came through the checking function and has `read` no larger than `pages`. The subtraction can never go below zero. The check was done once, and the type carries its result.
```

```quiz
q: A Rust program reads lines typed by people. A line with a mistyped number should be reported and skipped. Why is a `Result` with an error enum the right tool here, and a panic the wrong one?
a: Bad input is an expected event, not a bug in the program. A `Result` lets the caller print the reason and go on with the next line, and an enum lets it tell the kinds of mistake apart. A panic would end the whole program at the first bad line.
```

```quiz
q: In a Rust project, an error enum gets a new case. `cargo check` reports an error in the function that turns errors into messages, and none in `main`, which prints the errors. Why the difference?
a: The message function has a `match` with one arm for each case, and a `match` must cover every case. `main` only prints the error through the `Display` trait and never names a case, so nothing in it needs to change.
```

```quiz
q: In Rust, the same iterator of `Result` values can be collected into a `Vec` of results or into one `Result` that holds a `Vec`. What does the second form give, and when does it stop?
a: It gives `Ok` with all the values if every item is `Ok`, and otherwise the first `Err`. It stops pulling items at that first failure. It answers "is the whole list good?", where the first form keeps every single outcome.
```

```quiz
q: The same small program checks its input in C, in Python and in Rust. In which of them does the language itself stop other code from building a book with more pages read than it has, and how?
a: Only in Rust. With private fields and one public function that builds the value, code outside the module cannot make or alter a `Book`, and the compiler enforces that. In C any function can write the struct's fields, and in Python any line can assign to the object's attributes.
```

## mistakes
- Making the fields `pub` so that `main` can build a `Book` quickly. The door is gone, and `left` can now meet a book that makes it panic. Keep the fields private and go through `parse`.
- Using `.unwrap()` on the numbers inside `parse`. The first mistyped line ends the program. Pass the failure up with `?`.
- Answering a wrong line with a made-up value, such as 0 pages left. The total looks fine and is wrong. Return an `Err` and let the caller decide.
- Writing all of `book.rs` before the first `cargo test`. When ten things fail at once, the cause can be anywhere. Build and test one piece at a time.
- Comparing error messages as text in the tests. A reworded message breaks them. Compare the enum values, which is why the enum derives `PartialEq`.

## recap
- Check input once, at the border, and let the check produce a type that cannot hold a wrong value.
- Private fields and one public function that builds the value make the compiler guard that promise.
- An error enum names every way the input can be wrong; `?` passes a failure up, and `main` decides what to do with it.
- Tests live beside the code and are run after every piece.
- The same iterator can be collected in more than one way; the type on the left decides.

## next
Next, a small tool: the word counter from the Python lessons again, this time reading a real file and its command line in Rust.
