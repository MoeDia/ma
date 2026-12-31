---
id: keeping-it-healthy
title: A short routine keeps it healthy
part: system
order: 510
minutes: 22
needs: [updates, services-runit]
---
## idea
An installed system does not stay as the installer left it. Updates replace files, programs write logs and keep downloads, and a service can start failing after a change. None of this announces itself. The problem is to notice such drift while it is small, without watching the PC all day.

The answer is a routine: the same few checks, in the same order, every few weeks. Each check compares what is with what should be.

```term routine
the same short list of checks, done in the same order each time, so that a change stands out.
```

```term cache
a folder of copies kept to save work later. xbps keeps the package files it downloaded in `/var/cache/xbps`.
```

1. **Update.** Type `update`, read the list, answer, and restart when it is done. The function updates xbps and every package, then removes orphans, kernels older than the running one, and the cache.
2. **Check the packages.** `sudo xbps-pkgdb -a` compares every installed file with the hash that was recorded when its package was installed, and checks that every dependency is met.
3. **Look for leftovers.** `xbps-query -O` lists orphans, the packages nothing needs any more, and `vkpurge list` lists old kernels.
4. **Read the services.** `sudo sv status /var/service/*` for the system's, `sv status ~/.config/service/*` for yours. Every line should start with `run:` and show a large number of seconds.
5. **Read the errors.** `tail /var/log/socklog/errors/current` shows the last lines that any service marked as an error.
6. **Measure the space.** `df -h /` shows how full the disk is.

The order has a reason. The update changes more than anything else you do, so it comes first, and the restart puts the new kernel and the new programs to work. The checks then describe the system as it will run for the next weeks.

Steps 2 and 3 print nothing when all is well. Silence is their answer. A tool that reports only problems is easy to read: any line at all deserves your attention.

Nothing on this PC updates by itself. Between two routines, the system's files change only when you change them, which is why a few weeks apart is enough.

## example
Start with a check that needs no `sudo`. `uptime` says how long the PC has been running; then ask your own services how long they have run.

```bash
uptime
sv status ~/.config/service/*
```

```output
 08:13:01 up 8 days, 20:17,  2 users,  load average: 0.37, 0.29, 0.26
run: /home/you/.config/service/dbus: (pid 794) 764235s
run: /home/you/.config/service/mpd: (pid 791) 764235s
run: /home/you/.config/service/pipewire: (pid 792) 764235s
run: /home/you/.config/service/turnstile-ready: (pid 793) 764235s
```

8 days and 20 hours are about 764 000 seconds. Every service shows almost exactly that: each was started once, at login, and has never stopped. That match is the healthy sign. A service that crashed yesterday and was restarted by runit would show a number near 86 000 while the others show 764 000. One that crashes over and over shows a few seconds, and a different PID each time you look. Your numbers will differ.

Now the disk. `df -h /` gives the one number that matters:

```bash
df -h /
```

```output
Filesystem      Size  Used Avail Use% Mounted on
/dev/nvme0n1p2  916G   32G  838G   4% /
```

`Avail` is what you can still write. It is less than `Size` minus `Used`, because ext4 keeps a part for root, as the lesson on disks showed.

When `Avail` shrinks, the next question is what grew, and here is the case that surprises. Build a small folder with one visible part and one hidden part, and measure it twice. Predict first: will the two answers agree?

```bash
mkdir -p ~/try/space/seen ~/try/space/.hidden
echo Kyoto > ~/try/space/seen/plan.txt
cp /usr/bin/bash ~/try/space/.hidden/
cd ~/try/space
du -sh *
du -sh .
```

```output
4.0K	seen
1.5M	.
```

The parts add up to 4.0K and the whole is 1.5M. Nothing is wrong with `du`. The shell expanded `*` before `du` ran, and `*` never matches a name that starts with a dot, so `du` was given only `seen`. The folder `.hidden` was not measured because it was not named. In a real home this hides the largest folders of all: `~/.cache`, and `~/.local`, where Steam keeps its games. Leave the folder with `cd`, then remove the test with `rm -r ~/try/space`.

## deeper
Seen together, the routine is one idea used six times:

```picture
 check               compares                        all is well when
 -----------------   -----------------------------   -----------------
 update              installed with the repository   nothing is newer
 xbps-pkgdb -a       files with recorded hashes      it prints nothing
 xbps-query -O       packages with what needs them   it prints nothing
 sv status           seconds running with uptime     they match
 errors/current      new lines with last time's      nothing new repeats
 df -h /             space used with space there     Avail is plentiful
```

The package check uses the hash you met with encryption. When xbps installs a package it records a SHA-256 hash for each file. `xbps-pkgdb -a` reads the files as they are now and compares. A file that was altered, damaged by a failing disk, or removed gives a different hash or none, and the tool names it. It reads every file of every package, which takes a little while.

Know what it cannot see. It checks only files that belong to packages. The files made for this PC in `/usr/local`, the settings written into `/etc` at install, and everything in your home belong to no package. No routine on this PC checks or copies those. That is the gap the next lesson fills.

The logs cannot fill the disk. The log service keeps each kind of message in a folder of its own under `/var/log/socklog`, in files of a fixed size, and deletes the oldest when a folder holds more than ten old ones. So the logs show the recent past, not all of it. The times in them are in UTC, four hours behind this PC's clock.

Two of the checks have a blind side. `df` counts a whole filesystem, so it shows that space went but not where. `du` shows where, but only in the folders you name, and it cannot enter folders you may not read. Use `df` to notice and `du` to find.

An error line is not always a fault. A device may complain now and then on a healthy PC. The routine teaches you what this PC's normal looks like, so that a new line, or one that repeats many times, stands out.

## exercise
Do the routine once, from step 2 on. Predict before each command.

1. Predict what `xbps-query -O` and `vkpurge list` print on a PC that was updated with `update`. Run both.
2. Run `sudo xbps-pkgdb -a`. While it works, say what a line of output would mean.
3. Run `uptime` and `sudo sv status /var/service/*`. Which number should the seconds be close to?
4. Read the last error lines: `tail -n 5 /var/log/socklog/errors/current`. For one line, say when it happened in this PC's time.
5. Run `du -sh ~/* | sort -h`; `|` hands the sizes to `sort -h`, which puts the largest last. Then change one thing: predict whether `~/.cache` was in that list, and run `du -sh ~/.cache ~/.local`.

```hint
Silence is an answer. For step 4, the log's clock is UTC. For step 5, think of what * does with names that start with a dot.
```

```answer
1. xbps-query -O
   vkpurge list

   Both print nothing. update removed the orphans and the kernels
   older than the running one, so there is nothing left to list.

2. sudo xbps-pkgdb -a

   It prints nothing and returns after a while. A line would name a
   package and a file whose hash no longer matches the record, a file
   that is missing, or a dependency that is not installed.

3. uptime
   sudo sv status /var/service/*

   run: /var/service/chronyd: (pid ...) ...s      and so on

   Every line starts with run: and the seconds are close to the
   uptime, counted in seconds: each service has run since the start.

4. tail -n 5 /var/log/socklog/errors/current

   Each line starts with a date and time, then the kind and level,
   such as kern.err, then the message. A line stamped 03:44 happened
   at 07:44 on this PC's clock, which is four hours ahead of UTC.
   No lines at all is fine too.

5. du -sh ~/* | sort -h

   The folders you can see, smallest first.

   du -sh ~/.cache ~/.local

   ~/.cache was not in the first list: * does not match names that
   begin with a dot. These two are often larger than everything the
   first command showed.
```

## quiz
```quiz
q: On Void, `sudo xbps-pkgdb -a` finishes and prints nothing at all. What did it do, and what does the silence mean?
a: It compared every file of every installed package with the hash recorded at install, and checked the dependencies. It reports only problems, so no output means every file is present and unchanged.
```

```quiz
q: A PC has been up for nine days. `sv status` shows one service with 40 seconds and all the others with about 780 000. What happened, and what would you look at next?
a: That service stopped and runit started it again 40 seconds ago; the others have run since the start. Look again: if the number stays small and the PID changes, it keeps crashing, and its messages in the logs say why.
```

```quiz
q: The log folders under /var/log/socklog on this PC never grow beyond a few megabytes each. What does that mean when you look for a message from three months ago?
a: It may be gone. The log service writes files of a fixed size and deletes the oldest when a folder holds more than ten old ones. The logs cannot fill the disk, but they show only the recent past.
```

```quiz
q: You run `du -sh ~/*` to find what fills your home, and the sizes add up to far less than the disk says is used. What did the command miss?
a: Hidden folders. The glob `*` does not match names that start with a dot, so folders such as `~/.cache` and `~/.local` were never measured. Name them in the command.
```

```quiz
q: Why does the health routine on this PC start with the update and a restart, and only then run the checks?
a: The update changes more files than anything else, and the restart puts the new kernel and programs to work. Checks made before that would describe a system that is about to change.
```

```quiz
q: Which files on this Void PC does `xbps-pkgdb -a` never check, however long it runs?
a: Files that belong to no package: everything in your home, the files made for this PC in /usr/local, and settings created in /etc. xbps recorded no hash for them, so only a backup protects them.
```

## mistakes
- Relying on a program that came only as part of another. Once nothing needs it, `update` removes it as an orphan. Keep it with `sudo xbps-pkgdb -m manual NAME`.
- Reading silence as "the command did not work". These tools print only problems. Nothing printed is the good result.
- Doing the checks first and the update last. The update then changes what you checked.
- Waiting for `Use%` to reach 100 before making room. `Avail` reaches zero earlier, and programs fail in confusing ways when they cannot write. Act when `Use%` passes 80.
- Reading the logs only after something breaks. Without having seen the normal lines, you cannot tell which line is new.

## recap
- A routine is a few checks in a fixed order; each compares what is with what should be.
- Update and restart first, then check: packages against their hashes, leftovers, services against the uptime, errors, space.
- For the package checks, no output is the good answer.
- A service's seconds tell its story: close to the uptime is steady, small and changing is crashing.
- The routine covers the system's files. Nothing in it protects your own.

## next
Next: backups, a copy of your own files somewhere else, which no check on this PC can replace.
