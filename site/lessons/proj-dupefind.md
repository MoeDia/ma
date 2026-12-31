---
id: proj-dupefind
title: The duplicate finder and its benchmark
part: programming
order: 1430
minutes: 40
needs: [proj-snake]
---
## idea
The snake's tests answer one question: is the program right? A program can be right and still too slow. The problem with slowness is that everybody has a guess about its cause, and the guess is usually wrong. A change made on a guess costs an evening, makes the code harder to read, and may gain nothing. The lesson on a slow PC gave the rule for the whole machine: look first. For one program it reads: measure before you change anything, and again after.

```term benchmark
a measurement of how long a program takes, made by a command that anyone can run again.
```

Three questions come in order, and each has a tool you have met.

- How long? `time` in front of a command prints `real`: the time on the clock from start to end.
- Whose work? The other two lines of `time` split the processor's work.

```term user and sys
`user` is the time the processor spent in the program's own code and its libraries. `sys` is the time the kernel spent working for the program, inside system calls.
```

- Which work? `strace -c` runs the program and prints a table of its system calls, counted by name.

One run proves little, because another program may have been busy at that moment. Run three times and keep the middle number.

A number is a claim, like the claims in a README. It is worth something when it says four things: the date, the number, the command that produced it, and what it ran on, which means the build, the data and the machine. Then anyone, you included, can run it again next year and compare. Compare only like with like.

The order of work follows from this. Make the program right, and keep a test that proves it. Measure. Find the largest cost, remove it, run the test, measure again. Stop when what is left does not matter.

The project: dupefind lists the files in a folder that hold exactly the same bytes.

## example
Make a cargo project. `cargo new` starts a repository and writes a `.gitignore` that holds `/target`, with the slash you know from the last project but one. Add the folder of test data to it:

```bash
cd ~/code/projects
cargo new dupefind
cd dupefind
echo "/data" >> .gitignore
nvim src/main.rs
```

Four pieces of the standard library are new. `fs::read_dir(folder)` is an iterator over the entries of a folder, and `entry.path()` gives each one's path as a `PathBuf`. A `PathBuf` owns a path as a `String` owns text, and `&Path` is its borrowed form, like `&str`. `fs::read(path)` reads a whole file into a `Vec<u8>`, its bytes. `path.display()` makes a path printable.

```rust
use std::env;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use std::process;

fn files_in(folder: &str) -> io::Result<Vec<PathBuf>> {
    let mut files = Vec::new();
    for entry in fs::read_dir(folder)? {
        let path = entry?.path();
        if path.is_file() {
            files.push(path);
        }
    }
    files.sort();
    Ok(files)
}

fn same(a: &Path, b: &Path) -> io::Result<bool> {
    Ok(fs::read(a)? == fs::read(b)?)
}

fn report(folder: &str) -> io::Result<()> {
    let files = files_in(folder)?;
    let mut pairs = 0;
    for i in 0..files.len() {
        for j in i + 1..files.len() {
            if same(&files[i], &files[j])? {
                println!("{} = {}", files[i].display(), files[j].display());
                pairs += 1;
            }
        }
    }
    println!("{pairs} pairs among {} files", files.len());
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 2 {
        eprintln!("usage: dupefind FOLDER");
        process::exit(2);
    }
    if let Err(why) = report(&args[1]) {
        eprintln!("dupefind: {}: {why}", args[1]);
        process::exit(1);
    }
}
```

The plan is the plainest one: take every pair of files, read both, compare. Now the data. Save this as `make-data.sh` and make it executable. It writes 150 files of random bytes, each a little longer than the last, and three copies:

```bash
#!/usr/bin/env bash
set -euo pipefail

mkdir -p data
for i in {1..150}; do
    head -c $((200000 + i * 100)) /dev/urandom > data/f$i.bin
done
cp data/f7.bin data/copy-a.bin
cp data/f7.bin data/copy-b.bin
cp data/f90.bin data/copy-c.bin
```

Build the program twice and run it once:

```bash
./make-data.sh
cargo build -q
cargo build -q --release
./target/release/dupefind data
```

```output
data/copy-a.bin = data/copy-b.bin
data/copy-a.bin = data/f7.bin
data/copy-b.bin = data/f7.bin
data/copy-c.bin = data/f90.bin
4 pairs among 153 files
```

It is right, and it takes a moment. The first guess of most people who know Rust: the release build will be many times faster, as it was in the lesson on cargo. Predict the two times, then measure.

```bash
time ./target/debug/dupefind data > /dev/null
time ./target/release/dupefind data > /dev/null
```

```output

real    0m0.521s
user    0m0.009s
sys     0m0.511s

real    0m0.536s
user    0m0.009s
sys     0m0.523s
```

These are this PC's numbers; yours differ, and they differ a little from run to run. The two builds take the same time. The other lines say why. Of half a second, the program's own code used 9 thousandths. The rest is `sys`: the kernel, working on system calls. The optimiser makes your code faster, and your code was never the cost. One measurement has ruled out the favourite guess.

## deeper
Where did the half second go? Count the work that the code asks for:

```picture
 153 files, every pair once      153 x 152 / 2 = 11 628 pairs
 each pair reads both files      23 256 whole files read
 about 207 KB a file             4.8 GB copied, out of 31 MB of data

 time of the first version
 +----------------------------------------------------+---+
 | sys  0.511 s   the kernel opens, reads and copies  | u |
 +----------------------------------------------------+---+
                           user 0.009 s: your code, comparing
```

Every file is read 152 times, once for each partner. The files were written a minute ago, so they are in the page cache, the kernel's copy of file contents in memory from the lesson on memory. No disk is involved. Each read is a copy from the kernel's memory into a fresh `Vec`, and the program copies nearly five gigabytes to compare 31 megabytes.

That also marks a limit of this benchmark. The first run after a restart would have to read the disk and would be slower. The cache cannot be emptied without root, so the honest thing is to say what was measured: files already in memory.

The cure is in the file system. It keeps the length of every file beside its other facts, in the inode of the lesson on links. `fs::metadata(path)?.len()` asks for it with one small system call, `statx`, which touches no content. Two files of different lengths cannot be equal, so most pairs can be answered without a read. Equal lengths prove nothing, so those pairs are still read and compared.

How much that gains depends on the data. Here 150 files have 150 different lengths, and almost every pair is settled by the question. A folder of files that are all the same length would gain nothing. A benchmark measures a program on some data, never a program alone.

The lesson on how work grows applies too. Pairs grow with the square of the number of files: ten times the files, a hundred times the pairs. Even the cheap question is asked 23 256 times here. Asking each length once, or grouping files by length in a `HashMap`, would grow in step with the number of files. Whether that is worth more code is again a question for a measurement.

Two cautions about the tools. `strace` slows a program down a great deal, so use it to count calls and never to time them. And `time` is built into bash and writes its three lines to the terminal, so `> /dev/null` hides the program's output and not the times.

## exercise
Work in `~/code/projects/dupefind`, with the program and the data of the example.

1. Predict from the code how many files the program opens for 153 files. Then count: run `strace -c ./target/release/dupefind data > /dev/null` and read the rows `openat` and `read`.
2. Keep it right. Write `test.sh`: in strict mode, it makes a temporary folder that a trap removes, writes four small files there with `echo` (`one` into `a`, `one` into `b`, `two` into `c`, `three` into `d`), builds the release program with `cargo build -q --release`, runs it on the folder, and passes only if `grep -x` finds the line `1 pairs among 4 files`. Run it, and commit everything as the first commit.
3. Write `bench.sh`: three runs of the release program on `data`, with its output thrown away, and for each run one line with the time in milliseconds. `date +%s%N` prints the nanoseconds since 1970; take it before and after, and divide the difference by 1000000 inside `$(( ))`. Run it, and take the middle with `./bench.sh | sort -n | head -n 2 | tail -n 1`.
4. The cure. Which cheap question lets `same` answer `false` without reading a byte? Add it as the first lines of `same`. Predict the new time. Run `./test.sh`, then `./bench.sh`. Commit with a subject that says what the commit does and a body that gives both numbers.
5. Count again with `strace -c`. Predict the rows `statx` and `read` first.
6. Predict, then go a step too far. Make `same` compare the lengths only and read nothing. Run `./test.sh; echo "exit $?"`, then `./bench.sh`, then the program on `data`. Which of the three notices the fault, and why do the other two not? Undo it with `git restore src/main.rs` and run the test.
7. Write the `README.md`, with a last line that states the speed as a claim: the date, the number, the command, and what it ran on. Commit it.
8. Change the data in thought and predict again: every file is exactly 200000 bytes long. What does `bench.sh` print for the program with the size check?

```hint
The question is the length: compare fs::metadata(a)?.len() with
fs::metadata(b)?.len(), and return Ok(false) when they differ.
In bench.sh, start=$(date +%s%N) before the run and
end=$(date +%s%N) after it. For step 6, look at the four test
files: which of them have the same length and different bytes?
```

```answer
1. Each pair opens two files: 11 628 pairs, 23 256 opens, and a
   handful more for the folder and the program's own libraries.
   The top of the table (the seconds are this PC's):

   % time     seconds  usecs/call     calls    errors syscall
   ------ ----------- ----------- --------- --------- -----------
    79.11    0.473012          10     46517           read
    13.13    0.078480           2     34878           brk
     3.08    0.018440           0     23261           openat
     2.36    0.014094           0     23409           statx
     2.32    0.013883           0     23261           close

   Two reads for each open: one fetches the bytes, and one more
   learns that the file has ended. brk is the heap growing and
   shrinking for each Vec. The statx row shows that fs::read
   already asks each file's length, to size its Vec, and then
   reads the file all the same.

2. test.sh:

   #!/usr/bin/env bash
   set -euo pipefail

   folder=$(mktemp -d)
   trap 'rm -rf "$folder"' EXIT
   echo one > "$folder/a"
   echo one > "$folder/b"
   echo two > "$folder/c"
   echo three > "$folder/d"
   cargo build -q --release
   ./target/release/dupefind "$folder" | grep -x "1 pairs among 4 files"

   chmod +x test.sh
   ./test.sh
   1 pairs among 4 files

   git add .
   git commit -m "find equal files by comparing every pair"

3. bench.sh:

   #!/usr/bin/env bash
   set -euo pipefail

   for run in 1 2 3; do
       start=$(date +%s%N)
       ./target/release/dupefind data > /dev/null
       end=$(date +%s%N)
       echo "$(((end - start) / 1000000)) ms"
   done

   534 ms
   534 ms
   530 ms

   The middle is 534 ms.

4. The length of each file.

   fn same(a: &Path, b: &Path) -> io::Result<bool> {
       if fs::metadata(a)?.len() != fs::metadata(b)?.len() {
           return Ok(false);
       }
       Ok(fs::read(a)? == fs::read(b)?)
   }

   ./test.sh still prints 1 pairs among 4 files, and ./bench.sh:

   5 ms
   5 ms
   5 ms

   A hundred times faster, for three lines.

   git commit -am "compare sizes before contents" \
       -m "bench.sh: 534 ms before, 5 ms after, on 153 files."

5.  99.99    0.016107           0     23417           statx
      0.00    0.000000           0        21           read

   23 256 questions about a length, and reads only for the four
   pairs whose lengths are equal: 8 files.

6. ./test.sh prints nothing and its exit code is 1. bench.sh
   prints 4 or 5 ms. The program on data still prints
   4 pairs among 153 files.

   Only the test notices. Its files a, b and c are all four bytes
   long, so the broken program calls them three pairs, and grep
   does not find its line. In data, no two different files have
   the same length, so that data cannot tell the wrong program
   from the right one. And a benchmark measures time: it says
   nothing about answers. A faster wrong program is worth
   nothing, which is why the test runs before the benchmark.

7. README.md:

   # dupefind

   Finds the files in a folder that hold the same bytes.

   Needs: Rust with cargo, to build it.

   Run:

       ./make-data.sh
       cargo build -q --release
       ./target/release/dupefind data

   It prints each pair of equal files, and a last line such as:
   4 pairs among 153 files

   Tests:

       ./test.sh

   Speed: on 2026-12-31, 5 ms, the middle of 3 runs of ./bench.sh:
   the release build on the 153 files of make-data.sh, about 200 KB
   each and already in memory, on a PC with 12 cores and an NVMe disk.

   Your date, number and machine differ. The check of the
   bookshelf project passes on it, because make-data.sh is the
   README's first command and a clone can make its own data.

8. About half a second again: on this PC 517 ms. Every pair has
   equal lengths, the question settles nothing, and every file
   is read 152 times as before. The check is a gain on data with
   many different lengths, and no gain on this data.
```

## quiz
```quiz
q: A Rust program compares every pair of files in a folder by reading both files whole. Its debug build and its release build take the same half second. What does that tell you about where the time goes?
a: The time is not in the program's own code, which is what the optimiser speeds up. It is in work the program asks the kernel to do, here opening, reading and copying files. `time` shows it as a large `sys` and a tiny `user`.
```

```quiz
q: `time` prints three lines for a command: real, user and sys. What does each one measure?
a: `real` is the time on the clock from start to end. `user` is processor time spent in the program's own code and libraries. `sys` is processor time the kernel spent working for the program inside system calls.
```

```quiz
q: A program is made a hundred times faster by a clever shortcut, and its benchmark confirms the speed. Why must a test of its answers run before anyone trusts the number?
a: A benchmark measures time and says nothing about answers. The shortcut may have made the program wrong, and the benchmark's data may be data on which the wrong program happens to answer correctly. Only a test with a known result shows that the fast program is still right.
```

```quiz
q: A README says of a tool: "it is fast". What four things turn that into a claim someone can check?
a: The date, the number, the command that produced it, and what it ran on: which build, which data and which machine. With those, anyone can run the command again and compare like with like.
```

```quiz
q: A duplicate finder checks file lengths before it reads contents, and that made it a hundred times faster on a folder of files with many different lengths. How fast is it on a folder where every file has the same length?
a: As slow as without the check. Equal lengths settle nothing, so every pair is still read and compared. A benchmark measures a program on particular data, and the gain belonged to that data.
```

```quiz
q: Why is a benchmark run three times with the middle number kept, and not once, and not with the best number kept?
a: A single run may have been slowed by another program or by a first read from the disk. The best of three is the luckiest moment, not the usual one. The middle number is not moved by one unusually slow or fast run.
```

## mistakes
- Making a change because it "must" be faster, without a number before and after. You cannot tell whether it helped, and often it did not. Measure, change one thing, measure again.
- Reaching for the release build, or a cleverer loop, when the time is in `sys`. Your code is not the cost. Read all three lines of `time` first.
- Trusting a benchmark as a test. A wrong program can be fast and can print the right answer on the benchmark's data. Run the test before the benchmark, every time.
- A number with no date, command, build, data and machine. Nobody can run it again or compare with it. Write the whole claim.
- Timing a program under `strace`. The tracing itself takes most of the time. Count with `strace -c`, time with `time`.

## recap
- Measure before you change and after: guesses about where time goes are usually wrong.
- `time` says how long and splits the work into `user`, your code, and `sys`, the kernel; `strace -c` counts which system calls.
- Find the largest cost and remove that; stop when what is left does not matter.
- A benchmark is of a program on some data, in some state of the cache; say which, and keep the middle of several runs.
- A test of the answers runs before the benchmark, because a faster wrong program is worth nothing.

## next
Next: a first terminal interface in Rust with ratatui, where the game loop of the snake meets a terminal that hands over every key at once.
