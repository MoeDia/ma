---
id: rust-errors
title: Result and Option, errors as values
part: programming
order: 1350
minutes: 28
needs: [rust-ownership]
---
## idea
Some steps can fail through no fault of the program: a text is not a number, a file is not there. Each language you know has a way to say so, and each way has a gap. C reports failure in the answer itself: `fopen` gives `nullptr`, `sscanf` gives a count, and the reason sits in `errno`. Nothing makes the caller look, and a forgotten test lets the program run on with leftovers. Python raises an exception, which cannot be overlooked for long. But nothing in a function's first line says that it may raise, and a missing `except` is found on the day the failure happens.

Rust puts the failure into the return type, where the compiler can see it.

```term Result
the enum `Ok(value)` or `Err(error)`. Its type names both sides: a `Result<i32, String>` holds an `i32` when the step worked and a `String` when it failed. As with `Option`, the value is reached only through a `match`.
```

`text.parse::<i32>()` reads a text as a number. The part in `::<>` says which type to make. It returns a `Result<i32, ParseIntError>`: the number, or a value that says what was wrong with the text.

Most failures are not handled where they happen. They are passed up to a caller who knows what to do, as an exception climbs in Python. Rust has a sign for exactly that.

```term ?
written after an expression that gives a `Result`. On `Ok(value)` it gives the value and the function goes on. On `Err(error)` the function returns that `Err` at once. It is allowed only in a function that returns a `Result` itself.
```

So a failure travels upwards by ordinary returns, and every place where it can leave a function is marked with a `?` in the text.

```term panic
the program stopping itself with a message and exit code 101. It is meant for a program that is wrong, not for input that is wrong. `.unwrap()` on a `Result` gives the value on `Ok` and panics on `Err`.
```

That gives three tools. Use `Option` when "nothing there" needs no explanation. Use `Result` when the caller needs to know why. Let the program panic only when going on would mean a bug.

When a function can fail in several ways, make the error an enum of your own with one case for each. The caller's `match` must then name every one.

## example
In `~/code/rust`, make `add.rs`. `use` brings a name from the library within reach, as `from ... import` does in Python. `(a, b)` is a pair, a tuple as in Python, and the `for` line takes each pair of the array apart. Predict the three lines:

```rust
use std::num::ParseIntError;

fn add(a: &str, b: &str) -> Result<i32, ParseIntError> {
    let x = a.parse::<i32>()?;
    let y = b.parse::<i32>()?;
    Ok(x + y)
}

fn main() {
    for (a, b) in [("20", "22"), ("20", "ten"), ("", "5")] {
        match add(a, b) {
            Ok(n) => println!("{a} + {b} = {n}"),
            Err(e) => println!("{a} + {b}: {e}"),
        }
    }
}
```

```bash
rustc add.rs && ./add
```

```output
20 + 22 = 42
20 + ten: invalid digit found in string
 + 5: cannot parse integer from empty string
```

In the first round both `?` found an `Ok` and handed over the number. In the second, the `?` after `b.parse` found an `Err` and `add` returned it on the spot; the last line of `add` never ran. In the third, the first `?` already left. `main` is the place that knows what to do with a failure, here to print it, and its `match` has to name both cases. The error value knows how to print itself, and says what was wrong.

Each `?` is short for a `match` that you could write out:

```rust
    let x = match a.parse::<i32>() {
        Ok(n) => n,
        Err(e) => return Err(e),
    };
```

Now the case that surprises: do what C allows and ignore the answer. Add the line `add("1", "x");` at the start of `main` and build:

```output
warning: unused `Result` that must be used
  --> add.rs:10:5
   |
10 |     add("1", "x");
   |     ^^^^^^^^^^^^^
   |
   = note: this `Result` may be an `Err` variant, which should be
           handled
```

A warning does not stop the build, and the program runs as before. But the dropped failure was seen, and the build is no longer silent. In C, a `fclose` whose answer is thrown away reports nothing, and the lesson on files showed what can hide there. Take the line out.

Last, the short cut. Add these two lines at the end of `main`, build and run, then type `echo $?`:

```rust
    let n = "ten".parse::<i32>().unwrap();
    println!("{n}");
```

```output
thread 'main' (11385) panicked at add.rs:16:34:
called `Result::unwrap()` on an `Err` value: ParseIntError { kind:
InvalidDigit }
note: run with `RUST_BACKTRACE=1` environment variable to display a
backtrace
101
```

The three good lines print first. Then `unwrap` met an `Err`, and the program stopped itself at line 16, column 34, with the error inside the message. That is a defined stop at a known line, the opposite of following a null pointer in C. It is still the wrong tool for input a person typed. Take the two lines out.

## deeper
Here is one failure on its way out in each language:

```picture
 C        n = sscanf(text, "%d", &x);
          the answer says how it went. Nothing makes the caller
          look: x holds leftovers if the test is forgotten.

 Python   x = int(text)
          the failure jumps out of the function and up through the
          callers until an except catches it. No first line of a
          function says it can happen.

 Rust     let x = text.parse::<i32>()?;
          the failure is one case of the return type. It leaves by
          an ordinary return, at a place marked with ?, and the
          function's first line says Result.
```

A `Result` is an enum like any other: a small number for the case, and room for the larger of the two contents. A `Result<i32, ParseIntError>` takes 8 bytes. Returning an `Err` is an ordinary return, and the `?` costs one comparison. There is no second mechanism underneath, as there is behind Python's exceptions.

Because failure is a value, the tools for values work on it. `if let Ok(n) = answer { ... }` is a `match` with one arm, for when only one case matters. `answer.unwrap_or(0)` gives the value, or 0 on failure. `answer.expect("the page count must be a number")` is `unwrap` with a message of your own in the panic. `?` works on an `Option` too, in a function that returns an `Option`: `None` leaves at once.

A panic is not an exception to be caught. It is how a Rust program ends when it has found itself to be wrong: an index past the end, a sum that overflowed in a plain build, an `unwrap` on nothing. On the way out the values in each frame are still freed in order. The exit code 101 is the fact your bash scripts can test, as in the lesson on exit codes.

`main` may return a `Result` too. If it returns an `Err`, the program prints it and ends with exit code 1.

Where the simple story ends: `?` needs the error it passes on to fit the error type of the function around it. In `add` both are a `ParseIntError`. A function whose steps fail with different types needs one error type of its own that the others are turned into. An enum does that job, and the exercise builds one by hand.

## exercise
Work in `~/code/rust`.

1. Write `err.rs`. An enum `HalfError` has the cases `NotNumber` and `Odd(i32)`. A function `half(text: &str) -> Result<i32, HalfError>` parses the text. A text that is no number gives `Err(HalfError::NotNumber)`, an odd number `n` gives `Err(HalfError::Odd(n))`, and an even one gives `Ok` with half of it. `n % 2` is what is left over, as in Python. In `main`, for each of `"10"`, `"ten"` and `"7"`, print `half of 10 is 5`, `ten: no number` or `7 is odd`. Predict first: how many arms does the `match` in `main` need?
2. Predict, then try: delete the `Odd` arm in `main`. What does rustc say is not covered?
3. Add `quarter(text: &str) -> Result<i32, HalfError>`, which halves twice. Get the first half with `half(text)?`. Predict what `quarter("12")`, `quarter("10")` and `quarter("ten")` give, then print them as in step 1.
4. Change one thing and predict again: in `quarter`, take the `?` away. What does rustc say about the line that uses `h`?

```hint
Inside half, a match on the parse can return early:
Err(_) => return Err(HalfError::NotNumber),
The _ means "whatever is inside". In main, an arm can go two
levels deep: Err(HalfError::Odd(n)) => ...
For step 4, ask what type half(text) has without the ?.
```

```answer
1 and 3. err.rs:

   enum HalfError {
       NotNumber,
       Odd(i32),
   }

   fn half(text: &str) -> Result<i32, HalfError> {
       let n = match text.parse::<i32>() {
           Ok(n) => n,
           Err(_) => return Err(HalfError::NotNumber),
       };
       if n % 2 != 0 {
           return Err(HalfError::Odd(n));
       }
       Ok(n / 2)
   }

   fn quarter(text: &str) -> Result<i32, HalfError> {
       let h = half(text)?;
       if h % 2 != 0 {
           return Err(HalfError::Odd(h));
       }
       Ok(h / 2)
   }

   fn main() {
       for text in ["10", "ten", "7"] {
           match half(text) {
               Ok(h) => println!("half of {text} is {h}"),
               Err(HalfError::NotNumber) => println!("{text}: no number"),
               Err(HalfError::Odd(n)) => println!("{n} is odd"),
           }
       }
       for text in ["12", "10", "ten"] {
           match quarter(text) {
               Ok(q) => println!("a quarter of {text} is {q}"),
               Err(HalfError::NotNumber) => println!("{text}: no number"),
               Err(HalfError::Odd(n)) => println!("{n} is odd"),
           }
       }
   }

   half of 10 is 5
   ten: no number
   7 is odd
   a quarter of 12 is 3
   5 is odd
   ten: no number

   Three arms: Ok, and one for each case of the error. The
   failure of the parse was turned into a case of HalfError by
   hand, so half has one error type.

2. error[E0004]: non-exhaustive patterns:
   `Err(HalfError::Odd(_))` not covered

   rustc looks two levels deep: the Result, and the enum inside
   its Err.

3. quarter("10") fails in its own test, with 5. quarter("ten")
   fails inside half, and the ? passes that Err on unchanged.

4. error[E0369]: cannot calculate the remainder of
   `Result<i32, HalfError>` divided by `{integer}`

   Without the ?, h is the whole Result, not the number in it.
   The failure cannot be skipped by accident: the types do not
   fit until it is dealt with.
```

## quiz
```quiz
q: In Rust, what does the `?` in `let x = text.parse::<i32>()?;` do in each of the two cases, and what must be true of the function it is written in?
a: On `Ok(number)` it gives the number to `x` and the function goes on. On `Err(error)` the function returns that `Err` at once. The function must itself return a `Result`, so that it has a way to hand the failure to its caller.
```

```quiz
q: A C program ignores the value that `fclose` returns, and a Python function calls `int(text)` without a `try`. What happens in each when the step fails, and what does Rust do differently with a function that returns a `Result`?
a: In C nothing happens: the failure is lost and the program runs on. In Python an exception climbs until something catches it or the program ends, and nothing in the code showed it could. In Rust the value cannot be used without handling the `Err` case, and a `Result` that is thrown away draws a warning during the build.
```

```quiz
q: A Rust function can return `Option<i32>`, return `Result<i32, String>`, or panic. When is each of the three the right choice?
a: `Option` when there may be nothing to give and no reason needs telling. `Result` when the step can fail and the caller should learn why. A panic when the program itself is wrong and going on would be a bug. Bad input from a person is a `Result`, never a panic.
```

```quiz
q: A Rust program calls `"ten".parse::<i32>().unwrap()`. What happens when it runs, and how does that differ from following a null pointer in C?
a: `unwrap` finds an `Err` and panics: the program prints the file, line and error and ends with exit code 101. That is a defined stop at a known place. Following a null pointer in C is undefined behaviour, and the compiler may build anything.
```

```quiz
q: A Rust function's errors are an enum of your own with the cases `NotNumber` and `Odd(i32)`. Later a third case is added. What happens to the callers, and why is that better than a new error code in C?
a: Every `match` on the function's result that does not cover the new case stops the build. The compiler lists each caller that needs a decision. A new error code in C is one more number that old callers never test for, and nothing tells you.
```

```quiz
q: Rust's `?` passes a failure up to the caller, as an exception climbs in Python. How do the two differ in what the reader of the code can see?
a: Every place where a failure can leave a Rust function is marked with a `?`, and the function's first line says it returns a `Result`. In Python any call may raise, and neither the call nor the function's first line shows it.
```

## mistakes
- Using `.unwrap()` on input that can be wrong. The program panics on the first bad line. Match, or pass the failure up with `?`.
- Writing `?` in a function that returns a plain value. rustc says the `?` operator can only be used in a function that returns `Result` or `Option`. Change the return type, or handle the failure there with a `match`.
- Returning `n / 2` where the function promised a `Result`. rustc reports mismatched types. Wrap the good value: `Ok(n / 2)`.
- Silencing the warning about an unused `Result` with `let _ =`. The failure is still lost, now without a trace. Handle it.
- Making every failure a `String`. The caller can only print it. An enum lets the caller decide by case, and the compiler checks that each is handled.

## recap
- A step that can fail returns a `Result`: `Ok(value)` or `Err(error)`. The value cannot be reached without dealing with the failure.
- `?` passes an `Err` up to the caller at once and gives the value otherwise. It marks every place a failure can leave.
- `Option` for "nothing there", `Result` for "failed, and here is why", panic for "the program is wrong".
- An error enum of your own names every way a function can fail, and callers must handle each.
- A panic is a defined stop with exit code 101, not undefined behaviour.

## next
Next, `Vec`, `HashMap` and iterators: Rust's list and dictionary, and loops written as a chain of small steps.
