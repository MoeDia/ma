---
id: find-and-xargs
title: Act on every file found
part: programming
order: 596
minutes: 27
needs: [sed-and-awk]
---
## idea
A glob such as `*.jpg` gathers names in one folder. Real jobs reach further: every picture below this folder, however deep; every file not touched for a month; every empty file. And finding them is half the job, because then a command must run on each. The problem is to choose files by more than their name, through a whole tree, and hand them to another program safely.

```term find
a program that walks a tree of folders. For every name it meets, it works through your tests from left to right; if all are true, it carries out your action. With no action, it prints the path.
```

The shape is `find WHERE TESTS ACTION`. The tests you need most:

- `-name '*.jpg'` fits the last part of the path against a glob. Quote it: the star is for find, not for bash.
- `-type f` is true for a file, `-type d` for a folder.
- `-size +1M` is true for more than one mebibyte; `-empty` for no bytes at all.
- `-mtime -7` is true when the content changed less than 7 days ago; `+7` means more than 7. find counts whole days and drops the rest, so `+7` starts at 8 days.

Tests in a row are joined by "and", and the first one that says no ends the work on that name, like `&&` between commands.

The action `-exec COMMAND {} +` runs a command with the found paths written where `{}` stands. `-delete` removes what passed the tests.

The other way to act is a pipe. But a pipe brings text to a program's stdin, and `rm`, `cp` and `wc -c` want file names as arguments. One small program stands between the two.

```term xargs
a program that reads words from its stdin and runs a command with those words added as arguments: `find ... | xargs wc -c`.
```

At the prompt, `fd` is the daily finder: shorter to type, and it skips hidden files and whatever `.gitignore` names. `find` is the one for scripts. It belongs to Void's base system, it sees every file, and its tests cover size, age and kind.

Before any command that changes files, do a dry run: let the same line print what it would do.

## example
Make a small tree. `truncate -s 2M` sets a file's size to two mebibytes.

```bash
mkdir -p ~/code/bash/album/{day1,day2}
cd ~/code/bash/album
touch day1/temple.jpg day2/castle.jpg "day2/night market.jpg"
echo "bring coins" > day1/notes.txt
truncate -s 2M day2/castle.jpg
find . | sort
```

```output
.
./day1
./day1/notes.txt
./day1/temple.jpg
./day2
./day2/castle.jpg
./day2/night market.jpg
```

With no test, every name passes, folders too. find prints in the order the folders keep their names, which is not the alphabet, so `sort` is added here. Now tests. Guess each answer first:

```bash
find . -name '*.jpg' -size +1M
find . -type f -empty | sort
```

```output
./day2/castle.jpg
./day1/temple.jpg
./day2/night market.jpg
```

Now act. `echo` in front of a command makes the dry run:

```bash
find . -name '*.jpg' -exec echo wc -c {} +
find . -name '*.jpg' -exec wc -c {} +
```

```output
wc -c ./day2/night market.jpg ./day2/castle.jpg ./day1/temple.jpg
      0 ./day2/night market.jpg
2097152 ./day2/castle.jpg
      0 ./day1/temple.jpg
2097152 total
```

The order of your three names may differ. One `wc` ran, with all three paths as its arguments.

Now the case that surprises: the same job through a pipe.

```bash
find . -name '*.jpg' | xargs wc -c
```

```output
wc: ./day2/night: No such file or directory
wc: market.jpg: No such file or directory
2097152 ./day2/castle.jpg
      0 ./day1/temple.jpg
2097152 total
```

xargs cuts its input into words at every space and line end. It had no way to know that `night market.jpg` is one name. With `rm` in place of `wc`, it would have tried to remove a file called `market.jpg`. The repair is to separate the names by something no name can hold:

```bash
find . -name '*.jpg' -print0 | xargs -0 wc -c
```

Now all three files are counted. `-print0` ends each path with a zero byte in place of a line end, and `-0` tells xargs to cut only there.

## deeper
For every name in the tree, find runs your expression like a line of `&&`:

```picture
 find . -name '*.jpg' -size +1M -print

 .                       -name: no.   Next name.
 ├─ day1                 -name: no.   Next name.
 │   ├─ notes.txt        -name: no.   Next name.
 │   └─ temple.jpg       -name: yes.  -size: no.  Next name.
 └─ day2                 -name: no.   Next name.
     ├─ castle.jpg       -name: yes.  -size: yes.  -print runs.
     └─ night market.jpg -name: yes.  -size: no.  Next name.
```

An action is one more link in that chain, and it runs when the chain reaches it. That makes the order matter. `find . -print -name '*.jpg'` prints every name, since `-print` comes before the test. In the same way `find . -delete -name '*.tmp'` removes the whole tree: `-delete` is reached for every name before `-name` is asked. Tests first, the action last.

`-exec` and xargs solve the same problem by different roads:

```picture
 find ... -exec wc -c {} +       find ... -print0 | xargs -0 wc -c

 find keeps the paths as         find writes bytes into a pipe;
 separate words and starts       xargs cuts them into words
 wc itself                       again and starts wc
```

With `-exec` the names never become one stream of text, so no space can split them. Through a pipe they do, and only the zero byte brings the borders back: a path may hold any byte except zero.

The ending of `-exec` chooses how many processes start. `{} +` collects the paths and starts the command once. `{} \;` starts it once for every path, which is slower, and needed when the command takes only one file. The backslash keeps bash from reading the `;` as the end of your line.

Both `+` and xargs respect the limit you met with globs: a new process can take about two million bytes of arguments. When more names are found, the command is run several times, each with as many as fit. A glob cannot do that, which is why `rm *` can fail in a huge folder where `find . -type f -delete` works.

## exercise
Work in `~/code/bash/album`.

1. Predict, then run: how many lines do `find . -type f | wc -l` and `find . -type d | wc -l` print?
2. Run `touch -d '10 days ago' day1/notes.txt`, which sets the file's time into the past. Predict what `find . -type f -mtime +7` prints, then what `-mtime -7` prints.
3. The job: remove the empty `.jpg` files. First print them with find. Then write the removing line with `echo rm` as a dry run. Then run it for real, and list what is left.
4. Change one thing and predict: run `find . -name '*.jpg' | xargs -n 1 echo got` (`-n 1` gives each run one word). How many lines would there have been before step 3, and how many are there now?
5. Do step 1's first count with `fd`. It needs `--type f`.

```hint
Count the folders with the dot itself. For step 3, the tests are
-name '*.jpg' -empty, and the dry run is -exec echo rm {} +.
In step 4, count words, not files.
```

```answer
1. 4 and 3. Four files; the folders are ., ./day1 and ./day2.

2. find . -type f -mtime +7
   ./day1/notes.txt

   With -7, the three jpg files: they were made minutes ago.

3. find . -name '*.jpg' -empty
   ./day2/night market.jpg
   ./day1/temple.jpg

   find . -name '*.jpg' -empty -exec echo rm {} +
   rm ./day2/night market.jpg ./day1/temple.jpg

   find . -name '*.jpg' -empty -exec rm {} +
   find . -type f | sort
   ./day1/notes.txt
   ./day2/castle.jpg

   The dry run shows the words with spaces between, so you
   cannot see there that "night market.jpg" is one argument.
   It is: -exec hands each path over whole. -delete in place
   of -exec rm {} + does the same.

4. Before step 3, four lines: got ./day2/night, got market.jpg
   and one each for the other two. xargs cut the name with the
   space into two words. Now one line: got ./day2/castle.jpg

5. fd --type f | wc -l
   2
```

## quiz
```quiz
q: `find . -name '*.log' | xargs rm` is run in a tree that holds a file named `old data.log`. What does `rm` receive for that file, and how do you repair the line?
a: Two arguments, `./old` and `data.log`: xargs cuts its input at spaces and line ends. `rm` fails on both, or removes another file that has one of those names. Use `find . -name '*.log' -print0 | xargs -0 rm`, or `-exec rm {} +`.
```

```quiz
q: Why does `find . -delete -name '*.tmp'` remove everything under the folder, when `find . -name '*.tmp' -delete` removes only the .tmp files?
a: find works through its expression from left to right for every name, and stops at the first test that says no. With `-delete` first, the action runs for every name before `-name` is asked. With `-name` first, only names that pass reach `-delete`.
```

```quiz
q: Why is the pattern quoted in `find . -name '*.txt'`? What can happen without the quotes?
a: The star is meant for find. Unquoted, bash expands `*.txt` first when a file in the working folder fits. find then gets that one name as its pattern and finds only files with that name, or it gets several names and stops with an error.
```

```quiz
q: In `find`, what is the difference between ending `-exec` with `{} +` and with `{} \;`?
a: `{} +` collects the found paths and starts the command once with all of them as arguments. `{} \;` starts the command once for each path. The first is faster; the second is for commands that take a single file.
```

```quiz
q: Why can a pipe not hand file names straight to `rm`, as in `find . -name '*.bak' | rm`?
a: A pipe joins find's output to rm's stdin, and `rm` never reads its stdin. It takes names only as arguments. `xargs` reads the names from the pipe and starts `rm` with them as arguments.
```

```quiz
q: You want every file under ~/notes that changed in the last two days. Write the find command, and say what `-mtime +2` would give in its place.
a: `find ~/notes -type f -mtime -2`. The minus means less than two days ago. `-mtime +2` gives the files whose content last changed more than two days ago.
```

## mistakes
- Piping find into `xargs` with no `-print0` and `-0`. A name with a space becomes two words, and the command acts on files you did not mean. Use `-print0 | xargs -0`, or `-exec`.
- Putting `-delete` before the tests. It runs for every name and empties the tree. Write the tests first, run the line without `-delete` to read the list, then add `-delete` at the end.
- Leaving the quotes off `-name *.jpg`. It works until a file in the working folder fits the glob; then bash rewrites your pattern. Quote it every time.
- Running a changing command with no dry run. Put `echo` in front of the command inside `-exec` first and read what would run.
- Expecting find's output in alphabetical order. It follows the folders' own order. Add `| sort` when the order matters.

## recap
- find walks a tree and, for every name, runs its tests from left to right; the action comes last.
- `-name` (quoted), `-type`, `-size`, `-mtime` and `-empty` choose; `-exec COMMAND {} +` acts on what passed.
- xargs turns text on stdin into arguments. It cuts at spaces unless find writes `-print0` and xargs reads with `-0`.
- Print before you change: the list first, then `echo` in front of the command, then the real run.
- `fd` is for the prompt; find is for scripts and for tests by size, age and kind.

## next
Next: a small project, the packing report, built from a loop, an `if` and the filters of these lessons.
