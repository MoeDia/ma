---
id: rust-small-tool
title: A small tool in Rust
part: programming
order: 1370
minutes: 35
needs: [rust-errors]
---
## idea
You wrote a word counter in Python: it took a file on the command line, printed the most frequent words first, and said something sensible about a missing file. This lesson builds the same tool in Rust. The pieces are the ones you know, a `HashMap`, a sort and a `Result`. What is new is the outside world, and one question Python never asked: who owns the text?

A tool talks to the outside in four ways, and Rust has a plain name for each.

```term env::args
`std::env::args()` is an iterator over the words of the command line. The first is the program's own name, so a tool called with one file sees two. Collected into a `Vec<String>`, the file's name is `args[1]`.
```

```term read_to_string
`std::fs::read_to_string(path)` reads a whole file into one `String`. It returns a `Result`, because the file may be missing, may be a folder, or may hold bytes that are not text.
```

```term eprintln!
`println!` for complaints: it writes to standard error, place 2, so that a pipe or a file full of answers stays clean.
```

```term process::exit
`std::process::exit(code)` ends the program at once with that exit code. A tool ends with 0 when it worked, 1 when it failed, and 2 when it was called the wrong way.
```

Now the question of ownership. The file's text is one `String`, a single heap block. `text.split_whitespace()` is an iterator that hands out each word as a `&str`: an address and a length inside that block. No letter is copied. A `HashMap<&str, usize>` can use those slices as its keys, so counting three million words makes no new string at all.

The price is the rule about references. The map borrows from the text, so the text must stay alive for as long as the map is used. That decides the shape of the program: `main` reads the text and owns it, and the functions that count and sort are lent it.

`{n:>4}` in a hole prints `n` to the right in a field four wide, the same sign as in a Python f-string.

## example
Make the project and a file of words:

```bash
cd ~/code/rust
cargo new wordcount
cd wordcount
printf 'red blue red green blue red\n' > words.txt
nvim src/main.rs
```

```rust
use std::collections::HashMap;
use std::env;
use std::fs;
use std::process;

fn count_words(text: &str) -> HashMap<&str, usize> {
    let mut counts = HashMap::new();
    for word in text.split_whitespace() {
        *counts.entry(word).or_insert(0) += 1;
    }
    counts
}

fn ranked(counts: HashMap<&str, usize>) -> Vec<(&str, usize)> {
    let mut rows: Vec<(&str, usize)> = counts.into_iter().collect();
    rows.sort();
    rows.sort_by(|a, b| b.1.cmp(&a.1));
    rows
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 2 {
        eprintln!("usage: wordcount FILE");
        process::exit(2);
    }
    let text = match fs::read_to_string(&args[1]) {
        Ok(text) => text.to_lowercase(),
        Err(why) => {
            eprintln!("wordcount: {}: {why}", args[1]);
            process::exit(1);
        }
    };
    for (word, n) in ranked(count_words(&text)) {
        println!("{n:>4} {word}");
    }
}
```

What follows `--` on a `cargo run` line is handed to your program. Predict the output of each of the three runs:

```bash
cargo run -- words.txt
cargo run -q -- none.txt; echo "exit $?"
cargo run -q; echo "exit $?"
```

```output
   Compiling wordcount v0.1.0 (/home/you/code/rust/wordcount)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.17s
     Running `target/debug/wordcount words.txt`
   3 red
   2 blue
   1 green
wordcount: none.txt: No such file or directory (os error 2)
exit 1
usage: wordcount FILE
exit 2
```

`-q` keeps cargo's own lines quiet. Read `main` from the top. The arguments are collected, and anything but one file name ends the program with a usage line and code 2. The `match` on `read_to_string` gives the text, made lower case once, or prints the reason and ends with code 1. `process::exit` never returns, so that arm needs no value. The error value came from the kernel and prints as the message you know from C's `perror`.

`count_words` is the loop of the lesson on collections. `ranked` takes the map for good, moves its pairs into a `Vec`, and sorts twice. `rows.sort()` orders the pairs by word. `sort_by` takes a closure that compares two rows: `b.1.cmp(&a.1)` compares the counts with `b` first, so the larger count comes first. This sort keeps rows that compare equal in their old order, so words with the same count stay alphabetical, as Python's stable sort did.

Now the case that surprises. `main` would look tidier if one function read the file and counted. Add this above `main` and run `cargo check`:

```rust
fn count_file(path: &str) -> HashMap<&str, usize> {
    let text = fs::read_to_string(path).unwrap().to_lowercase();
    count_words(&text)
}
```

```output
error[E0515]: cannot return value referencing local variable `text`
  --> src/main.rs:23:5
   |
23 |     count_words(&text)
   |     ^^^^^^^^^^^^-----^
   |     |           |
   |     |           `text` is borrowed here
   |     returns a value referencing data owned by the current
   |     function
```

The map's keys are addresses inside `text`. `text` belongs to `count_file` and is freed at its closing brace, so the function would return a map full of pointers into a freed block. In C this builds: it is the address of a local returned to the caller, on the heap this time, and the first lookup reads freed memory. Rust makes you choose. Either the caller owns the text and lends it, as `main` does, or the map owns copies of its words, a `HashMap<String, usize>`, at the price of one small block for each different word. Delete `count_file`.

## deeper
Here is the memory of the finished run:

```picture
 main's frame            heap

 text    o-------------> r e d _ b l u e _ r e d _ g r e e n _ ...
 (owner)                 ^       ^           ^
                         |       |           |
 rows    o---> +---------|-------|-----------|------+
 (owner)       | ("red", 3)  ("blue", 2)  ("green", 1) |
               +---------------------------------------+
               each word: an address into text and a length
```

Two heap blocks matter: the text, and the list of rows. Each row holds an address into the text, a length and a count: 24 bytes. The text is freed at the end of `main`, after the last row was printed, and rustc has checked that order. Nothing was copied but the one lower-case version of the whole file.

Python does the same job with other means. `f.read().lower().split()` makes a new string object for every word, three million of them for a file of three million words, and each is counted and freed while the program runs. Measured on this PC with such a file of 14 MB:

```picture
 python3 count.py big.txt                 0.23 s
 target/debug/wordcount big.txt           0.60 s
 target/release/wordcount big.txt         0.04 s
```

The debug build is slower than Python. Its iterator steps are real calls and its sums are tested, while Python's `split` and dictionary are optimised C inside the interpreter. The release build is about six times faster than Python here. On the six words of `words.txt` the difference is all in the start: about 0.02 seconds for `python3` to load itself, against a thousandth of a second. Your numbers differ; measure the release build.

`read_to_string` does two things beyond reading. It asks for one block that holds the whole file, so a file larger than memory cannot be counted this way. And it checks that the bytes are valid UTF-8, the encoding from the lesson on text as bytes, because a `String` promises to hold nothing else. Run the tool on its own executable and it answers `stream did not contain valid UTF-8` with exit code 1.

Where the simple story ends: a word here is whatever stands between spaces, so `blue.` and `blue` are two words, as they were in Python. And a real tool with many options would use a crate for the command line, as Python used `argparse`. Two arguments can be read by hand.

## exercise
Work in `~/code/rust/wordcount`.

1. Type the example and make it run. Then predict the output and the exit code of `cargo run -q -- .` and of `cargo run -q -- target/debug/wordcount`, and try both.
2. Predict, then change the data: run `printf 'Red blue.\n' >> words.txt` and count again. How many lines print, and in which order? Put the first file back with the `printf` line of the example.
3. Add an optional second argument: `wordcount FILE 2` prints only the two most frequent words. A wrong number of arguments still gives the usage line, and a second argument that is no number gives `wordcount: two is not a number`, both with exit code 2. An iterator's `take(n)` passes on at most `n` items.
4. Add a test module with two tests: `count_words("red blue red")` has 2 for `red` and nothing for `green`, and `ranked` puts the largest count first and equal counts in alphabetical order. Run `cargo test`.
5. Measure. Make a large file with `yes "$(cat words.txt)" | head -n 500000 > big.txt`. Build with `cargo build --release`. Predict which is fastest, then time `target/debug/wordcount big.txt`, `target/release/wordcount big.txt` and, if you still have it, `python3 ~/code/python/count.py big.txt`.
6. Make it a command. `cp target/release/wordcount ~/.local/bin/` puts the program in a folder on your PATH. Go to another folder and run `wordcount ~/code/rust/wordcount/words.txt 1`. Remove it again with `rm ~/.local/bin/wordcount`.

```hint
For step 3, keep the number in a variable that starts as
usize::MAX, the largest usize, and replace it when args.len() is
3. into_iter() on the Vec of rows gives an iterator you can call
take on. For step 4, a HashMap's get gives an Option of a
reference: Some(&2). A Vec can be compared with an array of the
same items by assert_eq!.
```

```answer
1. cargo run -q -- . prints
   wordcount: .: Is a directory (os error 21)
   and the other prints
   wordcount: target/debug/wordcount: stream did not contain
   valid UTF-8
   Both end with exit code 1. One match arm handles every reason
   a read can fail, because the reason travels inside the Err.

2. Four lines:

      4 red
      2 blue
      1 blue.
      1 green

   Red joined red, because the text is made lower case before
   counting. "blue." is another key. It stands before green: the
   two have the same count and are in alphabetical order.

3 and 4. The new main, and the tests at the end of the file:

   fn main() {
       let args: Vec<String> = env::args().collect();
       if args.len() < 2 || args.len() > 3 {
           eprintln!("usage: wordcount FILE [HOW_MANY]");
           process::exit(2);
       }
       let mut top = usize::MAX;
       if args.len() == 3 {
           top = match args[2].parse::<usize>() {
               Ok(n) => n,
               Err(_) => {
                   eprintln!("wordcount: {} is not a number", args[2]);
                   process::exit(2);
               }
           };
       }
       let text = match fs::read_to_string(&args[1]) {
           Ok(text) => text.to_lowercase(),
           Err(why) => {
               eprintln!("wordcount: {}: {why}", args[1]);
               process::exit(1);
           }
       };
       let rows = ranked(count_words(&text));
       for (word, n) in rows.into_iter().take(top) {
           println!("{n:>4} {word}");
       }
   }

   #[cfg(test)]
   mod tests {
       use super::*;

       #[test]
       fn counts_each_word() {
           let counts = count_words("red blue red");
           assert_eq!(counts.get("red"), Some(&2));
           assert_eq!(counts.get("green"), None);
       }

       #[test]
       fn largest_first_then_by_word() {
           let rows = ranked(count_words("b a c b a d"));
           assert_eq!(rows, [("a", 2), ("b", 2), ("c", 1), ("d", 1)]);
       }
   }

   cargo run -q -- words.txt 2 prints the lines for red and blue.
   cargo test reports 2 passed. The two functions could be tested
   without any file because they take and return values; only
   main touches the outside world.

5. On this PC: debug 0.60 s, release 0.04 s, Python 0.23 s. The
   debug build loses even to Python, and the release build is
   about fifteen times faster than the debug build. All three
   print 1500000 red, 1000000 blue and 500000 green.

6. wordcount prints "   3 red" from any folder: the shell found
   the program on the PATH, and the program needs nothing else,
   neither cargo nor the source.
```

## quiz
```quiz
q: A Rust word counter reads a file into one `String` and counts with a `HashMap<&str, usize>`. What are the keys of the map made of, and what does that save compared with keys of type `String`?
a: Each key is a slice: the address of a word inside the text's heap block, and its length. No word is copied, so counting makes no new heap block for any word. `String` keys would need one small block for each different word.
```

```quiz
q: A Rust function reads a file into a local `String`, builds a `HashMap<&str, usize>` whose keys are slices of that text, and returns the map. The build fails. Why, and what are the two ways out?
a: The local text is freed when the function returns, and the map's keys would point into the freed block. A reference must not outlive its value. Either the caller owns the text and lends it to the function, or the map owns copies of the words as `String` keys.
```

```quiz
q: A command-line tool in Rust prints its results with `println!` and its complaints with `eprintln!`, and ends with exit code 0, 1 or 2. Why two macros, and what are the codes for?
a: `println!` writes to standard output and `eprintln!` to standard error, so a pipe or a file receives only the answers while the person still sees what went wrong. The exit code is for the shell and for scripts: 0 for success, 1 for a failure such as a missing file, 2 for a wrong call.
```

```quiz
q: Rust's `std::fs::read_to_string` can fail for a missing file, for a folder, and for a file that is not text. A tool handles all three with one `match` arm. How can one arm be enough?
a: The function returns a `Result`, and the `Err` side carries a value that knows the reason and prints it. The arm does the same thing for every reason: print the message to standard error and end with exit code 1.
```

```quiz
q: A Rust tool is timed as a debug build, as a release build, and against the same tool in Python. The debug build is the slowest of the three. Why is that no surprise, and which build should be compared with Python?
a: A debug build is not optimised: every step of an iterator chain is a real call, and every sum is tested for overflow. Python's string and dictionary operations run as optimised machine code inside the interpreter. The release build is the one people run, so it is the one to measure.
```

```quiz
q: A list of pairs of a word and a count is sorted in Rust first with `rows.sort()` and then with `rows.sort_by(|a, b| b.1.cmp(&a.1))`. What is the final order, and why does the first sort still matter after the second?
a: The largest count comes first, and words with equal counts are in alphabetical order. The second sort is stable: rows that compare as equal keep the order they had, which is the alphabetical order from the first sort.
```

## mistakes
- Using `args[1]` without testing `args.len()`. A call with no file panics with an index out of bounds. Test the length and print a usage line.
- Printing errors with `println!`. In a pipe, the complaint is counted as data by the next program. Use `eprintln!`.
- Calling `.unwrap()` on `read_to_string`. A missing file ends in a panic with exit code 101 and a line about `unwrap` that means nothing to the person. Match, print the reason, and exit with 1.
- Returning slices of a text that the function itself owns. rustc stops with E0515. Let the caller own the text, or return owned `String` values.
- Timing or installing the debug build. Use `cargo build --release` and the program in `target/release`.

## recap
- A tool reads `env::args()`, prints answers with `println!` and complaints with `eprintln!`, and ends with an exit code the shell can test.
- Reading a file returns a `Result`; one `match` turns every failure into a message and exit code 1.
- Words can be slices of the one text that was read: nothing is copied, and the text's owner must outlive everything that borrows from it.
- Who owns the data decides the shape of the program: `main` owns, the functions borrow.
- The release build is a single file that runs without cargo, and it is the one to measure.

## next
Next, the captures project, told in commits: a small project whose git history shows how it was made.
