---
id: rust-first-steps
title: Rust, from the first print
part: programming
order: 1320
minutes: 22
needs: [c-first-program]
---
## idea
C gave you speed and a clear view of the machine, and it left every promise about memory to you. A plain build printed 7 from a block that had been freed, and it took a long flag line and two checkers to see the mistake. Python makes the opposite trade: it checks every step while the program runs, and pays for the checks each time. Rust is a third way. It is compiled to machine code as C is, with nothing running underneath, and its compiler refuses the programs that C would build with a bug inside. The checks happen once, at build time, so the finished program pays nothing for them.

The next lessons build that idea one piece at a time. This one is about the first program and about the compiler, because in Rust the compiler's messages do much of the teaching.

```term rustc
the Rust compiler. `rustc first.rs` reads the file and writes the executable `first` beside it. Running `./first` afterwards needs neither rustc nor the `.rs` file.
```

There is no flag line to remember. What `-Wall -Wextra -Werror` and the checkers found in C, rustc looks for by default.

The shape is close to C. `fn` makes a function, the program starts in `main`, a body sits between `{` and `}`, and a statement ends with `;`. `let` makes a variable. No type is written: rustc works it out from the value.

`println!` prints a line, and the `!` is part of its name.

```term macro
code that writes code. A name that ends in `!`, such as `println!`, is replaced by rustc with ordinary Rust before the program is compiled, and the result is checked like everything else.
```

```term hole
a `{}` in the text of `println!`. The next value after the comma fills it. `{name}` is filled by the variable called `name`. To print a real brace, double it: `{{` and `}}`.
```

There is no `%d` to choose. rustc knows the type of each value and prints it the right way. And because the macro is worked out during the build, rustc counts the holes and the values. In C a `printf` with a missing value was legal, and only a warning flag stood in the way. In Python a wrong name inside an f-string fails when that line runs. In Rust neither mistake produces a program.

## example
Make the folder for this track and a first file:

```bash
mkdir -p ~/code/rust
cd ~/code/rust
nvim first.rs
```

```rust
fn main() {
    let tea = "green tea";
    let minutes = 3;
    println!("{tea}: {minutes} minutes");
    println!("2 plus 3 is {}", 2 + 3);
    println!("{} cups, {} minutes each", 2, minutes);
    println!("an empty hole looks like {{}}");
}
```

Build it, then run it:

```bash
rustc first.rs
./first
```

```output
green tea: 3 minutes
2 plus 3 is 5
2 cups, 3 minutes each
an empty hole looks like {}
```

`rustc` printed nothing, which means it found nothing to say. The fourth line of the file filled two holes by name. The fifth worked out `2 + 3` and put the 5 into the empty hole. The sixth filled two empty holes in order, from the two values after the text. The last printed a pair of braces because they were doubled.

Now break it in two places, to see how rustc speaks. In line 5 delete `, 2 + 3`, and in line 7 delete the `!`. Predict what `rustc first.rs` does, then run it:

```output
error: 1 positional argument in format string, but no arguments were
given
 --> first.rs:5:27
  |
5 |     println!("2 plus 3 is {}");
  |                           ^^

error[E0423]: cannot find function `println` in this scope
 --> first.rs:7:5
  |
7 |     println("an empty hole looks like {{}}");
  |     ^^^^^^^ not found in this scope
  |
  = note: a macro named `println` exists in another namespace
help: use `!` to invoke the macro
  |
7 |     println!("an empty hole looks like {{}}");
  |            +

error: aborting due to 2 previous errors
```

Every message has the same parts, and you read them from the top:

1. The first line says what is wrong. `error` stops the build. A code in brackets, such as `E0423`, is the name of this kind of mistake.
2. The `-->` line is the place: file, line, column, as gcc wrote it.
3. Below it is your own line, with `^` under the exact characters meant. Here the two `^^` sit under the hole that got no value.
4. `help:` shows a repair as rustc would write it: your line again, with `+` under what to add.

Both mistakes are reported in one run, and no program was written: `./first` is still the old one, as with gcc. Put the two pieces back and build again.

The case that surprises is the size of what you built:

```bash
wc -c first
ldd first | grep libc
```

```output
446832 first
	libc.so.6 => /usr/lib/libc.so.6 (0x00007fde87099000)
```

About 450 KB, where a C program that prints one line takes about 20 KB. The lesson on compiling and linking showed why the C program is small: `printf` is not in it, only a note that it lives in the shared file `libc.so.6`. Rust's own library, the code behind `println!` and much more, is copied into every program instead. `ldd` shows that the program still leans on the C library underneath, for the system calls. The address differs on every run, and the size may differ by a little.

## deeper
`rustc` does in one command what `gcc` did in the steps you took apart, and it adds one stage that gcc does not have:

```picture
 first.rs
    |
    |  1. expand the macros: println!(...) becomes plain Rust
    v
    |  2. check: every name, every type, and who owns each value
    |     (an error here stops everything; nothing is written)
    v
    |  3. translate to machine code, as gcc -c does
    v
    |  4. link: rustc starts cc, which starts the linker ld,
    |     and Rust's library is copied in
    v
  first      an ELF executable, started like any other program
```

Stage 2 is where Rust differs from C. gcc checks types and little else: whether an address still leads to a living box is left to you and to the checkers at run time. rustc checks that too, from the text alone, and the lesson on ownership shows how. Stage 4 is the linker of the C lessons. You can watch it being started with the tool from the lesson on system calls:

```bash
strace -f -e trace=execve rustc first.rs 2>&1 | grep -c /usr/bin/
```

It prints 3: `rustc` itself, then `/usr/bin/cc` and `/usr/bin/ld`.

A macro is not the `#define` of C. The preprocessor pasted text before the C compiler saw it, and checked nothing. A Rust macro receives the parsed pieces of your line and must hand back valid Rust, which then goes through stage 2. That is how `println!` can do what no Rust function may: take any number of values, of any type that can be printed, and compare them with the text during the build. It is the answer to the `printf` problem of your first C program, where the text and the values could disagree and the function could not know.

Where the simple story ends: `rustc first.rs` builds as `gcc` does at `-O0`, plainly and with extra checks left in. `rustc -O` is the counterpart of `-O2`. And one command for one file only goes so far. Real projects are built with a tool called cargo, which has a lesson of its own.

## exercise
Work in `~/code/rust`.

1. Write `hello.rs`. Its `main` prints `Hello from Rust`, then `2 plus 3 is 5` with `2 + 3` in a hole, then `tea and 1.5` with the text `"tea"` and the number `1.5` in two holes. Build and run it. Run `ls`: which files are there now?
2. Predict first: change `Hello from Rust` to `Hello again`, save, and run `./hello` without building. What prints, and why?
3. Change one thing and predict again: give the last line a third value, `println!("{} and {}", "tea", 1.5, 3);`. Does it build? Read the message: what does the `^` point at?
4. Take the third value out, and delete the `;` at the end of the first `println!` line. Read the message and find the repair in it.

```hint
A hole and a value belong together, one for one. rustc counts both
during the build. For step 2: which file does ./hello run, and when
was it last written?
```

```answer
1. hello.rs:

   fn main() {
       println!("Hello from Rust");
       println!("2 plus 3 is {}", 2 + 3);
       println!("{} and {}", "tea", 1.5);
   }

   rustc hello.rs
   ./hello

   Hello from Rust
   2 plus 3 is 5
   tea and 1.5

   ls shows hello beside hello.rs (and first, first.rs). One pair
   of holes took a text and a number: no %s or %f was needed.

2. Hello from Rust. ./hello is the executable from the last build.
   Saving the .rs file changes nothing until rustc runs again, as
   with gcc. In Python the next run would show the change, because
   python3 reads the text every time.

3. No:

   error: argument never used
    --> hello.rs:4:39
     |
   4 |     println!("{} and {}", "tea", 1.5, 3);
     |              -----------              ^ argument never used
     |              |
     |              formatting specifier missing

   The ^ sits under the 3, the value with no hole, and the line of
   dashes marks the text that should have had one more.

4. error: expected `;`, found `println`
    --> hello.rs:2:32
     |
   2 |     println!("Hello from Rust")
     |                                ^ help: add `;` here

   The ^ marks the gap after the closing bracket, and the help says
   what goes there.
```

## quiz
```quiz
q: Rust's `println!("{} and {}", 1);` has two holes and one value. What happens, and when? What did C do with a `printf` in the same state?
a: rustc refuses to build it: the macro is worked out during the build, so holes and values are counted then. In C the call was legal; `printf` read whatever bytes lay where the second value should have been, and only a warning flag reported it.
```

```quiz
q: You edit a Rust file `hello.rs`, save it, and run `./hello`. The old output appears. Why, and what is missing?
a: `./hello` is the executable written by the last `rustc hello.rs`. It is machine code in a file of its own and does not read the `.rs` file. Build again with `rustc hello.rs`, then run.
```

```quiz
q: A message from rustc has a first line, a line that starts with `-->`, your source line with `^` marks, and often a `help:` part. What does each of the four tell you?
a: The first line names the mistake, sometimes with a code such as E0423. The `-->` line gives the file, line and column. The `^` marks sit under the exact characters meant. `help:` shows the repaired line, with `+` under what to add.
```

```quiz
q: Why is `println!` in Rust a macro and not a function?
a: A Rust function takes a fixed number of arguments of fixed types. `println!` takes any number of values of any printable type, and it must compare them with the holes in the text during the build. A macro is expanded by the compiler into ordinary code, so it can do both.
```

```quiz
q: A Rust program that prints one line is about 450 KB on this PC, and the same program in C about 20 KB. Where does the difference come from?
a: The C program holds only a note that `printf` lives in the shared C library, which is loaded when the program starts. Rust's own library is copied into each executable by the linker, so the file carries that code with it.
```

```quiz
q: Python, C and Rust each find a misspelt variable name at a different moment or not at all. When does each one report it?
a: Python reports it when the line runs, as a NameError, so a line that is never reached is never checked. gcc and rustc report it during the build, for every line, and write no program. All of Rust's checks are of that kind: done once, before anything runs.
```

## mistakes
- Writing `println("hi")` without the `!`. rustc looks for a function of that name, finds none, and its help line shows where the `!` goes.
- Running the program after an edit without building. The old executable runs. Use `rustc hello.rs && ./hello`: the `&&` runs the program only if the build worked.
- Reading only the last line of a long message. `aborting due to 2 previous errors` is the summary. Start at the top: the first error is often the cause of the ones after it.
- Looking for a format letter such as `%d`. A hole is `{}` for every type, and rustc picks how to print the value.
- Writing a single `{` in the text to print a brace. rustc reads it as the start of a hole and stops. Double it.

## recap
- Rust is compiled to machine code like C, and its compiler does the checking that C left to you and that Python does while running.
- `rustc file.rs` writes an executable beside the file. An error means no program is written and the old one stays.
- `println!` is a macro: `{}` and `{name}` are holes, and holes and values are matched during the build.
- Read a message from the top: what, where (`-->`), the marked line, and the `help:` that shows the fix.

## next
Next, variables and types in Rust: why a variable cannot change unless you say so, and what Rust does with the sums that were undefined in C.
