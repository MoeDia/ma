---
id: packages-deeper
title: What a package is: files, needs and libraries
part: system
order: 442
minutes: 24
needs: [updates]
---
## idea
An update replaces packages. But what is one? A program is rarely a single file. `mpc`, the small command that controls the music, is one file in `/usr/bin`, a manual page and some notes. It still cannot run alone: part of its code lives in another file, which the music service `mpd` uses too. Somebody has to remember which files belong together and what each program needs. Without that record, removing a program would leave files behind, or take away a file that another program still needs.

A package is that record, together with the files. It holds the files with their full paths, and a short description: a name, a version, and a list of needs.

```term dependency
a package that another package needs in order to work. xbps installs a package's dependencies with it, and their dependencies, and so on.
```

```term shared library
a file of ready-made code that programs load when they start, named like `libNAME.so.2`. One copy on the disk serves every program that needs it.
```

xbps keeps what it knows about every installed package under `/var/db/xbps`, and `xbps-query` reads it. None of these needs `sudo`:

- `xbps-query -f NAME` lists the files of a package.
- `xbps-query -o PATH` names the package that owns a file.
- `xbps-query -x NAME` lists what a package needs.
- `xbps-query -X NAME` lists the installed packages that need it.
- `xbps-query -m` lists the packages somebody asked for by name.
- `xbps-query -Rs WORD` searches the repository; `[*]` marks what is installed.

The `-m` list matters. xbps marks every installed package as manual or automatic. Manual means it was asked for by name, at install or by you later. Automatic means it came only because another package needed it. On this PC about one package in six is manual; the rest came as needs.

```term orphan
an automatic package that no installed package needs any more. Nothing would miss it, so `update` removes it.
```

This is how a removal can leave things behind. `xbps-remove NAME` removes one package and no more. What came with it stays, now needed by nothing: orphans. `xbps-remove -R NAME` takes them along in the same transaction, and `xbps-remove -o` sweeps up all orphans later.

## example
Follow `mpc` through the record. Predict first: how many packages does a one-file program need?

```bash
xbps-query -o /usr/bin/mpc
xbps-query -x mpc
xbps-query -X libmpdclient
```

```output
mpc-0.35_1: /usr/bin/mpc (regular file)
glibc>=2.38_1
libmpdclient>=0.28_1
mpc-0.35_1
mpd-0.24.18_3
```

The first line names the owner of the file. The next two are the needs of `mpc`, each with the lowest version that will do: `glibc`, the C library that almost every program uses, and `libmpdclient`, the code that speaks to the music service. The last two lines answer the opposite question: `libmpdclient` is needed by `mpc` and by `mpd`. Your versions may differ.

Now the case that surprises. `-n` is a dry run, as in the last lesson: it prints the transaction and changes nothing. `| wc -l` passes the output to `wc`, which counts its lines.

```bash
xbps-remove -n libmpdclient
xbps-remove -n syncplay | wc -l
xbps-remove -Rn syncplay | wc -l
```

```output
libmpdclient-2.28_1 in transaction breaks installed pkg `mpc-0.35_1'
libmpdclient-2.28_1 in transaction breaks installed pkg `mpd-0.24.18_3'
ERROR: Transaction aborted due to unresolved dependencies.
1
24
```

xbps refuses to remove a package that others need: the record says who would break. And removing `syncplay` alone is a transaction of one package, though 23 more came only for it. They would stay as orphans. With `-R` all 24 go together. Your counts may differ.

## deeper
The list of needs is not written by hand from nothing. It follows from what is inside the program file. `ldd` prints the libraries a program loads; `cut -d '(' -f 1` drops the end of each line, a number that differs at every run.

```bash
ldd /usr/bin/mpc | cut -d '(' -f 1
readlink /usr/lib/libmpdclient.so.2
```

```output
	linux-vdso.so.1 
	libmpdclient.so.2 => /usr/lib/libmpdclient.so.2 
	libc.so.6 => /usr/lib/libc.so.6 
	/lib64/ld-linux-x86-64.so.2 => /usr/lib64/ld-linux-x86-64.so.2 
libmpdclient.so.2.28
```

The program file holds only names: `libmpdclient.so.2`, `libc.so.6`. When it starts, the kernel first runs a helper, the loader (the `ld-linux` line). The loader finds each name in `/usr/lib` and places the file in the new process's memory, and only then does `mpc` itself begin. The first line has no file: it is a little code that the kernel lends to every process.

```picture
 package mpc                 package libmpdclient
 /usr/bin/mpc                /usr/lib/libmpdclient.so.2      (a link)
   asks for                     |
   libmpdclient.so.2 ---------->+--> libmpdclient.so.2.28    (the file)
   libc.so.6 ------------+
                         +---------> package glibc
 package mpd             |           /usr/lib/libc.so.6
 /usr/bin/mpd -----------+
```

The name a program asks for is a symbolic link, the kind from the lesson on links. The `2` is a promise: every file behind `libmpdclient.so.2` can be used in the same way. A fix makes `2.29`, the link moves, and no program has to change. When the way of using it changes, the name becomes `.so.3`, and a program that still asks for `.so.2` no longer starts. That is the reason from the last lesson for updating everything together.

A library is also shared in memory. The kernel keeps one copy of the file's pages, and every process that loads it sees the same ones.

Where packages come from: `xbps-query -L` lists the repositories with the number of packages in each, and the words `(RSA signed)`. A package travels as one file, an archive like those in the lesson on archives. It holds the files and two lists: the description, and every file with its hash. Beside it lies a small signature. xbps checks the signature against Void's key before it unpacks anything. How a signature works is a later lesson.

## exercise
Every step here is a query or a dry run. Nothing is removed.

1. `jq` is a tool that this PC's scripts use. Run `ldd /usr/bin/jq | cut -d '(' -f 1`. One line names `libonig.so.5`. Predict the name of the package that owns `/usr/lib/libonig.so.5`, then ask with `xbps-query -o`.
2. Ask which installed packages need that package.
3. Predict first: will `xbps-remove -Rn jq` list that package too? Run it.
4. Change one thing and predict again: what does `xbps-remove -n` say for the library's package itself?

```hint
A library's file name and its package's name need not match: only -o tells you. For step 3, -R takes a dependency along only when nothing else that is installed needs it. Look at your answer to step 2.
```

```answer
1. ldd shows libjq.so.1, libonig.so.5, libc.so.6 and libm.so.6.

   xbps-query -o /usr/lib/libonig.so.5
   oniguruma-6.9.10_1: /usr/lib/libonig.so.5 ->
   /usr/lib/libonig.so.5.5.0 (link)

   (One line on the screen.) The package is oniguruma: the name
   could not be guessed from the file.

2. xbps-query -X oniguruma
   bat-0.27.0_1
   delta-0.23.0_1
   jq-1.8.2_1

3. xbps-remove -Rn jq prints one line, for jq alone. oniguruma would
   not become an orphan: bat and delta still need it.

4. xbps-remove -n oniguruma
   oniguruma-6.9.10_1 in transaction breaks installed pkg `bat-0.27.0_1'
   oniguruma-6.9.10_1 in transaction breaks installed pkg `delta-0.23.0_1'
   oniguruma-6.9.10_1 in transaction breaks installed pkg `jq-1.8.2_1'
   ERROR: Transaction aborted due to unresolved dependencies.

   A needed package cannot be removed from under the programs that
   need it.
```

## quiz
```quiz
q: On Void, a program was installed by name, and xbps brought twenty other packages with it. Later you remove the program with `xbps-remove NAME`. What happens to the twenty, and how do they go?
a: They stay, as orphans: automatic packages that nothing needs now. `xbps-remove -o` removes all orphans (`update` runs it), and `xbps-remove -R NAME` would have taken them in the same transaction.
```

```quiz
q: You find a file in `/usr/lib` and want to know which package put it there. Which command tells you, and why can you not go by the file's name?
a: `xbps-query -o PATH` names the owner. A package's name and the names of its files need not match, so only xbps's record of files can tell.
```

```quiz
q: A program asks for `libfoo.so.2`, and that name is a symbolic link to `libfoo.so.2.28`. Why is a link used, in place of putting the full version in the program?
a: The `2` promises one way of using the library. A fix brings `2.29` and the link moves to it, so every program gets the fix with no change. Only when the way of using it changes does the name become `.so.3`.
```

```quiz
q: Two packages need the same library package. You ask xbps to remove one of the two with `-R`. Is the library removed? Why?
a: No. `-R` takes along only dependencies that nothing else installed needs. The other package still needs the library, so it stays.
```

```quiz
q: What is the difference between a manual and an automatic package in xbps, and what does it decide?
a: Manual: somebody asked for it by name. Automatic: it came only as another package's need. Only automatic packages can become orphans and be swept away when nothing needs them.
```

```quiz
q: `ldd` on a program prints five libraries. Are those five files stored inside the program's own file?
a: No. The program file holds only their names. The loader finds the files in `/usr/lib` each time the program starts, which is why one copy can serve many programs, and why a missing library stops a program from starting.
```

## mistakes
- Relying on a program that you never asked for by name. It is automatic: on the day nothing needs it, `update` removes it as an orphan. Mark it as yours with `sudo xbps-pkgdb -m manual NAME`.
- Copying a library file by hand into `/usr/lib` to make a program start. xbps does not know the file, never updates it, and the next update can break the program again. Let xbps bring it: a full `update` repairs a library that is behind, and `xbps-query -Rs WORD` searches the repository by name.
- Reading `xbps-query -x NAME` as the full list of what a program pulls in. It prints only the direct needs; each of those has needs of its own. The dry run `xbps-install -n NAME` shows the whole transaction.
- Removing files of a package by hand with `rm`. xbps still lists the package as installed, and nothing puts the files back until it is installed again. Remove packages with `xbps-remove`.

## recap
- A package is files plus a description: name, version and needs. xbps keeps that record for everything installed.
- `xbps-query` answers from the record: `-f` files, `-o` owner, `-x` needs, `-X` needed by, `-m` asked for by name.
- Programs load shared libraries by name when they start; the needs of a package follow from those names.
- A package that others need cannot be removed; an automatic package that nothing needs is an orphan and is swept away.
- Packages come signed from the repository, and xbps checks the signature before it unpacks.

## next
Next: the programs that run with no window from start to shutdown, and how runit keeps them running.
