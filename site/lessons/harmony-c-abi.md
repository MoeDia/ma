---
id: harmony-c-abi
title: Harmony, the C ABI
part: projects
order: 40
minutes: 28
needs: [harmony-data-between]
---
## idea
The last lesson passed data between two processes. That always costs the same things: the data is turned into bytes, crosses the kernel, and is parsed on the other side. Sometimes you want less than that. You want a Python program to use one fast function that already exists in C, a million times, with no second process at all. The problem: how can code written in one language call code written in another inside one process?

Start from what a call is. The lesson on assembly showed it: the caller puts the first arguments in the registers `rdi`, `rsi`, `rdx` and so on, runs `call` with an address, and finds the answer in `rax`. Machine code holds no trace of the language it came from. So any code that puts the right values in the right registers can call any function, whoever compiled it.

```term ABI
application binary interface: the agreement between compiled pieces of code about how a call is made. It says which registers carry the arguments, where the answer comes back, how wide each kind of value is, and what name a function has in the file. The one that every language on Linux can speak is C's.
```

```term shared library
a file of compiled functions with no `main`, ending in `.so`. A program maps it into its memory and calls the functions by name. `libc.so.6` is one.
```

Each language has a way to speak the C ABI.

- **Python** has `ctypes`. `ctypes.CDLL("./libadd.so")` maps a library into the running `python3`, and `lib.add(2, 3)` puts 2 and 3 where C expects them and calls.
- **Rust** declares the function in an `extern "C"` block, and rustc compiles an ordinary call to it.
- **Lua** goes the other way round. Its engine is a C library, made to be mapped into a C program that then calls it. That is how Neovim runs your `init.lua`: `ldd /usr/bin/nvim` names `libluajit`, the Lua engine it uses.

Four things must match on both sides of such a call: the name, the number and kinds of the arguments, the kind of the answer, and who frees any memory that crosses. Nothing checks them. The compiler of one side never sees the other side, and the library file records names only, not types. A mismatch is not an error message. It is a wrong number.

## example
One C file with two functions. In `~/code/harmony`, save `add.c`:

```c
int add(int a, int b)
{
    return a + b;
}

double half(double x)
{
    return x / 2;
}
```

Build it as a shared library and list the names it offers. `-shared` makes a library, not a program, and `-fPIC` makes code that works at whatever address it is mapped:

```bash
cd ~/code/harmony
gcc -std=c23 -Wall -Wextra -Werror -O2 -shared -fPIC \
    -o libadd.so add.c
nm -D --defined-only libadd.so
```

```output
0000000000001100 T add
0000000000001110 T half
```

Two names and two places in the file. That is all a caller can learn from it: nothing says that `add` takes two ints.

Call it from Python. Save `abi.py`:

```python
import ctypes

lib = ctypes.CDLL("./libadd.so")
print(lib.add(2, 3))
```

```bash
python3 abi.py
```

```output
5
```

`python3` never saw `add.c`, and no second process ran. `CDLL` mapped the file into its own memory, as the loader maps libc. The call put 2 in `edi` and 3 in `esi`, jumped to `add`, and read the answer from `eax`.

The same from Rust. Save `call.rs`:

```rust
unsafe extern "C" {
    fn add(a: i32, b: i32) -> i32;
    fn half(x: f64) -> f64;
}

fn main() {
    let sum = unsafe { add(2, 3) };
    let h = unsafe { half(3.0) };
    println!("{sum} {h}");
}
```

`-L .` tells rustc to look for libraries in this folder, and `-l add` names `libadd.so`. A program looks for its libraries again each time it starts, and only in the system's folders. The variable `LD_LIBRARY_PATH` adds a folder for one run:

```bash
rustc -O -L . -l add call.rs
LD_LIBRARY_PATH=. ./call
```

```output
5 1.5
```

The block states what you believe about the C side: `i32` for C's `int`, `f64` for `double`. rustc cannot check it, so both the block and each call must be marked `unsafe`: here you vouch for what the compiler cannot see.

Now the case that surprises. Add this line at the end of `abi.py` and run it. Half of 3 is 1.5:

```python
print(lib.half(3))
```

```output
5
0
```

No error, and a wrong answer. Python was never told what `half` takes, and assumes ints. It put 3 in `edi` and read the answer from `eax`. But the ABI sends a `double` through another set of registers: `half` took its argument from `xmm0`, where nobody had put anything, and left its answer there, where nobody looked. The 0 is what happened to be in `eax`; another PC may show another number.

Tell Python the truth and it works. Put these two lines before the `print`:

```python
lib.half.argtypes = [ctypes.c_double]
lib.half.restype = ctypes.c_double
```

```output
5
1.5
```

## deeper
```picture
 Python                              Rust
 lib.add(2, 3)                       unsafe { add(2, 3) }
 ctypes, while running:              rustc, while building:
   edi = 2, esi = 3, call              edi = 2, esi = 3, call
              \                         /
               v                       v
       libadd.so   add:   lea (%rdi,%rsi,1),%eax
                          ret
               answer in eax, for either caller

 half(double):   argument in xmm0, answer in xmm0
 a caller that believes "int":
   writes edi    half never reads it
   reads eax     half never wrote it
```

`objdump -d libadd.so` shows that `add` is the one `lea` instruction of the lesson on assembly. When Python calls it, the processor runs exactly that instruction. This is how a slow language gets a fast part: the standard library of Python is full of functions written in C and reached this way.

The cost of the crossing can be measured. On the PC this was written on, a million calls of `lib.add` from a Python loop took 0.17 seconds: about a sixth of a millionth of a second each, nearly all of it Python's own work around the call. Starting a C program took a thousand times longer than that, each time.

The ABI carries only what C has: whole numbers, floating-point numbers, pointers, and structs of these. A Python list or a Rust `String` cannot cross. Text crosses as a pointer to bytes that end in a 0 byte, which is why Python passes `b"Kyoto"`, bytes, where C wants `const char *`.

Names must match too. C keeps the name as written: `add`. Rust changes the names of its functions in the file, so that two modules can each have an `add`. To offer a function to C callers, Rust needs `#[unsafe(no_mangle)]`, which keeps the name, and `extern "C"`, which makes the function take its arguments the C way.

Where the simple story ends: the call is not the hard part. A pointer that crosses the ABI says nothing about who made the memory behind it, how long it lives, or who frees it. Rust's borrow checker and Python's counting stop at the border. That is the subject of the next lesson.

## exercise
Work in `~/code/harmony`. Each step asks for a guess before the run.

1. libc is a shared library like any other. Predict what this prints, then save it as `libc.py` and run it:
   `import ctypes`, then `libc = ctypes.CDLL("libc.so.6")`, then `print(libc.strlen(b"Kyoto"))`.
2. Run `./call` without `LD_LIBRARY_PATH`. Predict what happens, then ask `ldd call | grep add` why.
3. Lie to rustc. Copy `call.rs` to `wrong.rs`, and in it declare only `fn half(x: i32) -> i32;` and print `unsafe { half(3) }`. Predict: does it build? Run it twice with `LD_LIBRARY_PATH=. ./wrong`.
4. Now the other direction. Write `triple.rs` with one function, `pub extern "C" fn triple(x: i32) -> i32`, that returns `x * 3`, with `#[unsafe(no_mangle)]` on the line above it. Build it with `rustc -O --crate-type cdylib -o libtriple.so triple.rs`, check the name with `nm -D --defined-only libtriple.so | grep triple`, and call `triple(14)` from Python.
5. Change one thing and predict: remove the `#[unsafe(no_mangle)]` line, build again, and run the `nm` line and the Python call again.

```hint
For step 2, building and starting are two moments: who looks for
libadd.so at each, and where? For step 3, rustc can only check
your declaration against itself. For step 5, a caller finds a
function by its name in the file and by nothing else.
```

```answer
1. 5. strlen is a C function in libc.so.6, and python3 has that
   file mapped already. ctypes passes b"Kyoto" as a pointer to
   its bytes, which end in a 0 byte, and strlen counts up to it.

2. ./call: error while loading shared libraries: libadd.so:
   cannot open shared object file: No such file or directory

   ldd call | grep add
       libadd.so => not found

   rustc found the library while building, because of -L. The
   executable records only the name. At each start the loader
   looks for that name in the system's folders, and
   ~/code/harmony is not one of them.

3. It builds without a word: the declaration agrees with the
   call. Two runs printed

   1364306496
   13007424

   Your numbers will differ. half read xmm0, which held nothing
   meant for it, and the caller read eax, which half never set.
   This is why the block is unsafe: the types are your promise.

4. triple.rs:

   #[unsafe(no_mangle)]
   pub extern "C" fn triple(x: i32) -> i32 {
       x * 3
   }

   nm prints one line ending in  T triple

   three.py:

   import ctypes

   lib = ctypes.CDLL("./libtriple.so")
   print(lib.triple(14))

   python3 three.py
   42

   Python called machine
   code that rustc made, through the C ABI, and neither side
   knows the other's language.

5. nm prints nothing, and Python stops with

   AttributeError: ./libtriple.so: undefined symbol: triple

   Without no_mangle rustc does not put the plain name triple in
   the library, so there is nothing for a caller to find.
```

## quiz
```quiz
q: Python code calls a function in a C shared library through `ctypes`, with no second process and no pipe. What makes that possible, given that Python and C are different languages?
a: A compiled function is machine code that expects its arguments in fixed registers and leaves its answer in one. That agreement is the C ABI. `ctypes` maps the library into `python3`'s own memory, puts the values where the ABI says, and calls the address. The machine code holds no trace of C.
```

```quiz
q: A C library has `double half(double x)`. Python calls `lib.half(3)` through `ctypes` without declaring any types and gets 0, with no error. Why is the answer wrong, and why is there no error?
a: Undeclared, ctypes assumes ints: it passes 3 in an integer register and reads the answer from `eax`. The ABI passes and returns a `double` in the `xmm` registers, so the function never saw the 3 and the caller never saw its answer. There is no error because the library file holds names only, no types, so nothing can check.
```

```quiz
q: A Rust program that calls a C function builds with `rustc -L . -l add`, but running it fails with "cannot open shared object file". What is missing, and why did the build work?
a: At build time rustc found `libadd.so` in the folder given with `-L`. The executable records only the library's name, and at every start the loader looks for it in the system's folders. Run it with `LD_LIBRARY_PATH=.` to add the folder, or put the library where the loader looks.
```

```quiz
q: Why must a Rust `extern "C"` block, and each call into it, be marked `unsafe`?
a: The block is a claim about code rustc never sees: the argument types, the return type, and what the function does with memory. rustc can check the calls against the claim but not the claim against the C code. `unsafe` marks the places where the programmer, not the compiler, vouches for it.
```

```quiz
q: What can cross the C ABI as an argument, and how does a piece of text cross?
a: Only what C has: whole numbers, floating-point numbers, pointers, and structs of them. Text crosses as a pointer to its bytes, ended by a 0 byte. A Python `str` or a Rust `String` is not passed as it is; the caller hands over a pointer to bytes laid out the C way.
```

```quiz
q: A Rust library defines `pub extern "C" fn triple(...)`, but a Python caller gets "undefined symbol: triple". What is the likely cause?
a: The `#[unsafe(no_mangle)]` line is missing. Rust normally changes function names in the compiled file, so the plain name `triple` is not there. A caller finds a function only by its name in the file, and `no_mangle` keeps that name as written.
```

## mistakes
- Calling a function through `ctypes` without setting `argtypes` and `restype` when it takes or returns anything but an `int`. The result is a wrong number, not an error. Declare both for every function you call.
- Trusting a clean build of an `extern "C"` block. The build only proves that the Rust side agrees with itself. Read the C header and copy each type.
- Forgetting `-shared -fPIC`. gcc then tries to build a program and stops because there is no `main`.
- Passing a Python `str` where C wants `char *`. ctypes passes it as wide characters, not as the bytes C expects. Pass bytes: `b"Kyoto"`, or `text.encode()`.
- Expecting the loader to find a library in the current folder. It looks in the system's folders; name the folder with `LD_LIBRARY_PATH` for a trial.

## recap
- A call is values in registers and a jump; machine code does not remember its language, so any language that follows the C ABI can call any compiled function.
- `ctypes` maps a `.so` into `python3` and calls by name; Rust declares the function in `unsafe extern "C"` and calls it like any other.
- The name, the argument kinds, the return kind and the ownership of memory must match on both sides, and nothing checks them.
- Only numbers, pointers and structs of them cross; text goes as a pointer to bytes ending in 0.
- A call across the ABI costs a tiny part of what starting a program costs, which is how slow languages borrow fast code.

## next
Next, memory side by side: who frees a value in Python, Lua, C and Rust, and what that means for a pointer that crosses between them.
