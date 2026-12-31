---
id: updates
title: Updates happen when you ask
part: system
order: 440
minutes: 22
needs: [what-void-is]
---
## idea
Every program on this PC came as a package from Void's repositories. The people who write those programs keep fixing them: errors, security holes, support for new hardware. A fix does nothing until its files replace the old ones on your disk. The problem is who decides when that happens. A PC that changes its own files while you work can break a program in the middle of a task, or ask for a restart at a bad moment. On this PC nothing updates by itself: files change only when you start an update.

```term package
one program's files packed into a single file, with a name, a version and a list of the other packages it needs. Void builds and signs each one.
```

```term repository
a server that holds Void's packages, together with an index: one list of every package and its newest version.
```

An update is a comparison of two lists. xbps, the package manager, keeps a list of what is installed here, with versions. The repository's index says what is newest. `xbps-install -S` fetches a fresh copy of the index. `-u` then compares: every installed package that has a higher version in the index goes into one job.

```term transaction
one whole job of xbps. It works out everything that must change, shows the list and asks once, then downloads and checks every package before it unpacks the first.
```

Type `update` in a terminal. It is a function in your `~/.bashrc` that runs these as root, in order, and stops at the first one that fails:

- `xbps-install -Syu xbps` fetches the index and updates xbps itself, in a transaction of its own. `-y` answers yes.
- `xbps-install -u` updates everything else. It shows the list and asks `[Y/n]`.
- `xbps-remove -oy` removes packages that came only because another needed them, and that nothing needs now.
- `vkpurge rm all` removes kernels older than the running one.
- `rm -rf /var/cache/xbps/*` removes the downloaded package files.
- A `find` line names any new default settings file (see below).

Last, `icons` rebuilds the folder icons, in case their package changed.

Two things are held back on purpose. The kernel stays on the 6.18 long-term series: `/etc/xbps.d/10-kernel.conf` tells xbps to ignore the `linux` package, which follows the newest series. The installed package, `linux6.18`, still gets its fixes. And settings files you changed in `/etc` are kept: when a package brings a new version of such a file, xbps leaves yours and puts the new one beside it as `file.new-<version>`. Files you never touched are replaced.

## example
Ask what an update would do, without doing it. First compare one package in the two lists by hand, then let xbps compare them all. `-n` is a dry run: xbps works out the transaction, prints it and changes nothing, so it needs no `sudo`.

```bash
xbps-query -p pkgver firefox
xbps-query -Rp pkgver firefox
xbps-install -un | cut -d ' ' -f 1,2
```

```output
firefox-162.0.1_1
firefox-162.0.2_1
cairo-1.18.6_1 update
firefox-162.0.2_1 update
fnott-1.9.0_1 update
glib-2.88.3_3 update
...
linux6.18-6.18.70_1 update
```

`xbps-query -p pkgver` reads the installed list; with `-R` it reads the index. The two versions differ, so firefox is in the transaction. In `162.0.2_1` the part before `_` is the program's own version, and the number after it counts Void's builds of that version. The `|` passes the output on to `cut`, which keeps the first two words of each line so that the lines fit this page; without it each line also names the machine type, the repository and two sizes in bytes. Your list will differ, and it is empty when nothing is newer.

One limit: without `-S` the comparison uses the index as it was last fetched. `sudo xbps-install -Sun` fetches a fresh one first. That step needs root, because the copy of the index is kept under `/var/db/xbps`.

Now the case that surprises. After an update of the kernel or of Firefox, the old one is still what runs. See why with a program of your own. `$!` is the PID of the program last started with `&`.

```bash
mkdir -p ~/try/update && cd ~/try/update
cp /usr/bin/sleep nap
./nap 300 &
rm nap
ls
readlink /proc/$!/exe
kill $!
```

```output
[1] 16655
/home/you/try/update/nap (deleted)
```

`ls` prints nothing: the name `nap` is gone from the folder. The program runs on all the same. A process does not hold a copy of its file's name. It holds the file itself open, and a file's contents stay on the disk until the last name and the last open use are both gone. The kernel says so in its own words: `(deleted)`. Your PID will differ, and after `kill` bash reports the job as `Terminated` at the next prompt.

## deeper
An update does to `/usr/bin/firefox` what you did to `nap`: xbps removes the old file and writes a new one under the same name. The Firefox you have open still runs the old contents until you close it. The kernel is the extreme case. It is loaded once, when the PC starts, so a new kernel runs only after a restart. That is the whole rule behind "restart when the update is done".

```picture
 installed here            the index, fetched by -S
 firefox   162.0.1_1       firefox   162.0.2_1      higher: update
 foot      1.28.0_1        foot      1.28.0_1       same: skip
 linux6.18 6.18.68_1       linux6.18 6.18.70_1      higher: update
                           linux                    ignored

 one transaction:
 download --> verify --> unpack --> configure
```

xbps prints each step of the transaction as it starts. "Downloading packages" puts every package file into `/var/cache/xbps`. "Verifying package integrity" checks each file's signature against Void's key, which came with the system. One bad file stops the transaction here, with nothing changed. "Unpacking packages" writes the new files into the tree. "Configuring unpacked packages" runs each package's own set-up step. For a kernel that step builds the files the PC starts from and rewrites the boot menu, which is why it takes the longest.

Why everything at once, and never one package alone? Programs share files called libraries (the next lesson), and the index describes one moment at which all packages fit together. A single program taken from a fresh index can be built for a newer library than the one you have. xbps checks for this and refuses such a transaction. The full update is the cure.

Void has no big version upgrades. Packages change one by one, as they are ready, so a long gap between updates means a longer list, and still one transaction.

## exercise
1. Predict first: `uname -r` prints the kernel that runs, and `xbps-query -p pkgver linux6.18` the kernel package that is installed. In which situation do the two numbers differ? Run both.
2. Is a newer kernel waiting? Run `xbps-install -un | rg linux6.18`; `rg` keeps the lines that hold the word.
3. Run `update`. Read the list before you answer `Y`. When it has finished, predict which of the two commands of step 1 now prints a new number, then run both.
4. Restart, and run both once more.

```hint
The kernel that runs was loaded into memory when the PC started. An update changes files on the disk. Which of the two commands reads memory, and which reads xbps's list?
```

```answer
1. uname -r
   6.18.68_1
   xbps-query -p pkgver linux6.18
   linux6.18-6.18.68_1

   They match when no kernel was updated since the PC started. They
   differ between a kernel update and the next restart.

2. xbps-install -un | rg linux6.18
   linux6.18-6.18.70_1 update x86_64
   https://repo-default.voidlinux.org/current 189026111 182827019

   That is one line on the screen; your numbers and the repository's
   name may differ. A line means a newer kernel is in the index. No
   line: none is.

3. update shows a table (Name, Action, Version, New version, Download
   size), three lines of sizes, and "Do you want to continue? [Y/n]".
   Afterwards only xbps-query prints the new number, 6.18.70_1.
   uname -r still prints 6.18.68_1: the old kernel is still the one
   in memory.

4. After the restart both print 6.18.70_1. The kernel you ran before
   stays in /boot as a spare; the next update removes it.
```

## quiz
```quiz
q: On Void, what does `-S` do in `xbps-install -Su`, what does `-u` do, and why does a real update need both?
a: `-S` fetches a fresh index from the repository; `-u` compares every installed package with the index and updates those with a higher version there. Without `-S` the comparison uses an old index and can miss what is new.
```

```quiz
q: A kernel update on Void has just finished, and `uname -r` still prints the old version. Is something wrong?
a: No. The update changed files on the disk. The kernel that runs was loaded into memory when the PC started, so the new one runs only after a restart.
```

```quiz
q: Firefox is open while an update replaces Firefox's files. Why does the open Firefox keep working, and when does the new version run?
a: The running process holds the old files open, and a removed file's contents stay on the disk until the last open use ends. The new version runs the next time Firefox is started.
```

```quiz
q: Why does xbps download and verify every package of a transaction before it unpacks the first one?
a: So that a failed download or a bad signature stops the job while nothing has changed. The system is not left half old and half new for that reason.
```

```quiz
q: On this PC an update never moves to a new kernel series, yet the kernel still gets fixes. How?
a: `/etc/xbps.d/10-kernel.conf` makes xbps ignore the `linux` package, which follows the newest series. The installed package is `linux6.18`, and it is updated within 6.18 like any other.
```

```quiz
q: You edited a settings file in `/etc` that belongs to a package, and an update brings a new version of that file. What does xbps do, and what if you had never edited it?
a: It keeps your file and writes the new one beside it as `file.new-<version>`, so your change is not lost. A file you never touched is replaced by the new one.
```

## mistakes
- Answering `Y` without reading the list. You miss that a kernel is in it, or a very large download. Read the names, then answer.
- Turning the PC off while `update` runs. A transaction stopped while unpacking leaves packages half installed. Let it finish, then restart.
- Updating one program alone with `sudo xbps-install -S firefox`. The fresh index may hold a program built for libraries newer than yours, and xbps refuses. Run `update`: everything moves together.
- Going on for days without a restart after a kernel update. The fix is on the disk, and the old kernel is still the one in memory. `uname -r` shows which one runs.
- Removing `/etc/xbps.d/10-kernel.conf` to "get everything". The next update can bring a new kernel series. Read [the kernel page](https://docs.voidlinux.org/config/kernel.html) first.

## recap
- Nothing updates by itself here: `update` is the one command, and it asks before it changes anything.
- An update compares the installed list with the repository's index, and changes every package with a higher version in one transaction.
- Every package is downloaded and its signature checked before any file is replaced.
- A running program keeps the files it started from. A new program runs when it is next started, a new kernel after a restart.
- The kernel stays on 6.18, and settings files you changed in `/etc` are kept.

## next
Next: what is inside a package, and how xbps knows which other packages each one needs.
