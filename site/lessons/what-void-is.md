---
id: what-void-is
title: What Void is, and where things live
part: system
order: 290
minutes: 20
needs: [files-and-paths]
---
## idea
The kernel shares the processor, the memory and the disk among programs. Alone it gives you nothing to type into: no shell, no `ls`, no desktop. Thousands of programs must be gathered around it, built so that they fit each other, started in the right order and kept up to date. The problem is that somebody has to make all of those choices, and keep making them.

```term distribution
a kernel together with the programs chosen to go with it, a way to install and update them, and a way to start them when the PC starts.
```

This PC runs the distribution Void Linux. Void is independent: it is not built on top of another distribution. Its volunteers build the packages and sign them. Three choices make Void what it is.

```term package
one program, or one set of files, as Void ships it: an archive of files with a name, a version and a list of the other packages it needs.
```

```term xbps
Void's package manager: the programs `xbps-install`, `xbps-remove` and `xbps-query`. They fetch packages from Void's signed repositories, put the files in place, and remember which package owns which file.
```

```term runit
the first program the kernel starts on Void, PID 1. It runs the start-up scripts, then starts each service (a program that works in the background, such as the one for the network) and starts it again if it stops.
```

```term rolling
without numbered releases of the whole system: each package is replaced by its newer version when that is ready, and an update brings whatever is new that day.
```

Rolling does not mean automatic. Nothing changes until you ask for an update, which a later lesson covers.

Two more facts about this PC. It uses Void's glibc build: glibc is the C library, the piece almost every program calls to reach the kernel, and the one Steam's games expect. And its kernel is held on the 6.18 long-term series: an update brings fixes for 6.18 and never jumps to another series.

The rule for where things live follows from xbps remembering who owns what. A file that came from a package belongs to that package, and an update may replace it. Your own changes go where no package puts files:

- `/usr/bin`, `/usr/lib`, `/usr/share`: the packages' programs and their data. Leave them to xbps.
- `/etc`: settings. A package puts the first version there, and xbps keeps your edits.
- `/usr/local`: files made for this PC alone, such as the program behind its lights, and this course.
- Your home: your files, your settings in `~/.config`, and the scripts behind your keys in `~/.local/bin`.

## example
Ask the PC what it is, which kernel runs, and what runit keeps running.

```bash
grep PRETTY /etc/os-release
uname -r
ls /var/service
```

```output
PRETTY_NAME="Void Linux"
6.18.68_1
agetty-autologin-tty1  chronyd  lights     socklog-unix
agetty-tty2            dbus     nanoklogd  turnstiled
bluetoothd             dhcpcd   seatd      udevd
```

`/etc/os-release` is a text file in which every distribution writes its name; `grep` printed the one line that holds `PRETTY`. `uname -r` asks the running kernel for its version. In `6.18.68_1`, `6.18` is the series, `68` counts the fixes made to it, and `_1` is Void's own count of how often it has built this version. The `68` grows with updates; the `6.18` stays. `/var/service` holds one name for each service runit watches: the network (`dhcpcd`), the clock (`chronyd`), the logs (`socklog-unix`), the lights and the rest.

Now ask xbps who owns three files. Before you run them, guess which of the three no package owns.

```bash
xbps-query -o /usr/bin/sway
xbps-query -o /etc/fstab
xbps-query -o ~/.local/bin/level
```

```output
sway-1.12_1: /usr/bin/sway (regular file)
base-files-0.146_1: /etc/fstab (configuration file)
```

Three questions, two answers. The package `sway`, version 1.12, owns the program, as a regular file: an update of sway replaces it. `/etc/fstab` came from the package `base-files`, but as a configuration file: xbps treats those with care, as the next section shows. For `level`, the script that changes the volume, xbps printed nothing. No package owns it, so no update will ever touch it. The version numbers on your screen may be newer.

## deeper
An update is a comparison of two lists. A repository publishes an index: every package with its newest version. xbps keeps its own list of what is installed, under `/var/db/xbps`. For each package whose version in the index is higher, xbps downloads the archive, checks Void's signature on it, and unpacks it over the old files. Files the new version no longer has are removed. That is the whole of "rolling": the index always holds the newest build, and no step ever replaces the system as one piece.

A configuration file gets a three-way comparison: the file as the old package shipped it, the file on the disk now, and the file in the new package.

```picture
 old default   on the disk   new default    what xbps does

 A             A             A              nothing
 A             A             B              installs B
 A             yours         A              keeps yours
 A             yours         B              keeps yours, and saves B
                                            beside it as file.new-VERSION
```

On this PC a short list in `/etc/xbps.d/20-keep.conf` names the settings files that were changed at install, such as `/etc/fstab` and `/etc/hostname`. For those xbps keeps yours and writes no second file. The kernel is held by two lines in `/etc/xbps.d/10-kernel.conf`: they tell xbps to ignore the package named `linux`, which is the one that would move to a new series.

runit works in three stages, and each is a short shell script you can read. `/etc/runit/1` runs once: it mounts the disks, loads the drivers and sets the PC's name. `/etc/runit/2` starts the program that watches `/var/service`, and lasts for as long as the PC is on. `/etc/runit/3` runs at shutdown. Because runit is PID 1, every other process on the PC is its child, grandchild or further down: it is the root of the process tree you saw with `ps`.

The ownership rule has an edge. Files that a program writes while it runs, such as logs under `/var/log` or a cache in your home, belong to no package either. xbps knows only what it unpacked.

## exercise
Work in any terminal. Nothing here changes a file.

1. Predict first: in which top folders does the package `sway` keep its files? Then run `xbps-query -f sway`, which lists every file the package owns.
2. Find where the program `bash` lives with `command -v`, then ask xbps which package owns that file.
3. Predict, then check with `xbps-query -o`: is `/usr/local/bin/lights` owned by a package? Is `~/.bashrc`? What does each answer mean for the next update?
4. Run `ps -p 1 -o pid,comm`. Which program is process 1, and what would the PC lose if it were not there?

```hint
A package's files follow the rule from the idea: programs in /usr/bin, data in /usr/share, a first settings file in /etc. An empty answer from xbps-query -o is an answer too.
```

```answer
1. xbps-query -f sway

   /etc/sway/config
   /usr/bin/sway
   /usr/bin/swaybar
   /usr/bin/swaymsg
   ...

   One settings file in /etc, four programs in /usr/bin, and the rest
   in /usr/share. Nothing in /usr/local and nothing in your home:
   packages never put files there.

2. command -v bash
   /usr/bin/bash
   xbps-query -o /usr/bin/bash
   bash-5.3_2: /usr/bin/bash (regular file)

3. xbps-query -o /usr/local/bin/lights
   xbps-query -o ~/.bashrc

   Both print nothing. The lights program was built for this PC and
   ~/.bashrc is yours, so an update leaves both exactly as they are.

4. ps -p 1 -o pid,comm

     PID COMMAND
       1 runit

   runit started every service and restarts any that stops. Without
   it nothing would bring up the network, the logs or the login.
```

## quiz
```quiz
q: Void Linux is a rolling distribution. What does that mean, and does the PC update by itself?
a: There are no numbered releases of the whole system: each package is replaced by its newer version when it is ready. Nothing updates by itself; packages change only when you run an update.
```

```quiz
q: On Void, `xbps-query -o FILE` prints nothing for a file. What does that tell you, and what will the next update do to the file?
a: No package owns the file: it was made for this PC or by you. xbps only replaces files it unpacked, so the update leaves it alone.
```

```quiz
q: On Void you edit a settings file in /etc that came from a package. Later an update carries a new default version of that file. What happens to your edit, and why?
a: It stays. xbps compares the old default, your file and the new default; because yours differs from the old default it keeps yours, and saves the new default beside it as file.new-VERSION.
```

```quiz
q: Why is a change made by hand to a program in /usr/bin lost sooner or later on Void?
a: The file belongs to a package as a regular file. When that package is updated, xbps unpacks the new version over it without looking at what you changed.
```

```quiz
q: `uname -r` prints 6.18.68_1 on this PC. After many updates, which parts of that may differ and which will not, and why?
a: The 68 and the _1 grow, as fixes arrive and Void rebuilds the package. The 6.18 stays, because xbps is told to ignore the package that would move the kernel to a new series.
```

```quiz
q: On Void, what does runit do after the PC has finished starting?
a: It keeps watching the services named in /var/service for as long as the PC is on, and starts any service again if it stops.
```

## mistakes
- Following a guide written for another distribution. Its package manager and its service commands do not exist here, so the commands fail. Read the Void handbook at [docs.voidlinux.org](https://docs.voidlinux.org/), or `man xbps-install`.
- Changing a file under `/usr` by hand. It works until the package is updated, and then the change is gone without a word. Put the change in `/etc`, `/usr/local` or your home.
- Putting your own script in `/usr/bin`. xbps does not know it, so nothing protects it or removes it cleanly. `~/.local/bin` is yours and is first in `PATH`.
- Reading "rolling" as "updates itself". Nothing is fetched until you run the update, so a PC left alone stays exactly as it is.

## recap
- A distribution is a kernel plus the chosen programs, a package manager and a start-up system; Void's are xbps and runit.
- xbps remembers which package owns each file. What a package owns, an update may replace; what no package owns is never touched.
- Your changes live in `/etc` (kept when edited), `/usr/local` and your home.
- runit is PID 1: it starts the services in `/var/service` and restarts them when they stop.
- Rolling means package by package, when you ask.

## next
Next you walk the whole tree from `/`, and meet three folders that are not on the disk at all.
