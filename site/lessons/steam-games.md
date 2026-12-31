---
id: steam-games
title: Steam, a plain package
part: system
order: 470
minutes: 20
needs: [updates, workspaces]
---
## idea
Every program on this PC came as a package, built by Void from source that anyone can read, for this PC's 64-bit processor. A game breaks all three habits. It is built by its maker and its source is closed. It is often 32-bit. And most games were built for another operating system. The problem is how such programs can run here without a second way of installing things.

The answer starts with a plain package, `steam`, and three pieces around it.

```term nonfree
the Void repository for packages whose source is closed. Void can package them but cannot build or repair them. Steam lives there.
```

```term 32-bit program
a program whose instructions use addresses 32 bits wide. It can load only libraries built the same way, so a 64-bit library is no use to it.
```

```term multilib
the Void repositories that hold 32-bit builds of libraries for a 64-bit PC. Their packages end in `-32bit` and put their files in `/usr/lib32`.
```

```term Proton
a tool that comes inside Steam. It lets a game built for another operating system run on Linux, by answering each call the game makes to that system with the matching call of Linux.
```

The `steam` package is small, about 20 MB. It is a starter. On its first run it unpacks the real Steam into `~/.local/share/Steam`, and from then on Steam keeps itself current there and puts your games in that folder too. So two things update this corner of the PC: `update` renews the starter, the graphics libraries and the kernel; Steam renews itself and the games. xbps knows nothing about a game.

Two limits were raised for games. The kernel counts the files each process holds open and refuses more than a limit; a game under Proton can need hundreds of thousands. `/etc/security/limits.d/20-games.conf` sets that limit to 524288 at login. `/etc/sysctl.d/10-games.conf` lets one process have more separate regions of memory than the kernel's default.

Games open on workspace 3. The Sway config says `assign [class="^steam_app_.*$"] workspace number 3`, and Proton names each game's window `steam_app_` and a number. Steam's own window stays where you opened it. Start it from the launcher: `Super+D`, type `steam`, `Enter`.

## example
Ask where three packages came from. `-p repository` prints one fact about an installed package.

```bash
xbps-query -p repository steam
xbps-query -p repository mesa-vulkan-radeon
xbps-query -p repository mesa-vulkan-radeon-32bit
```

```output
https://repo-default.voidlinux.org/current/nonfree
https://repo-default.voidlinux.org/current
https://repo-default.voidlinux.org/current/multilib
```

Read the ends of the lines. Steam came from `nonfree`. The driver that lets a program use the card came from the main repository, and its 32-bit twin from `multilib`. The server's name at the front may differ on your PC.

Now look at one library that exists twice. `file` reads the first bytes of a file and says what kind it is; `-L` follows a link to the real file.

```bash
file -L /usr/lib/libGL.so.1
file -L /usr/lib32/libGL.so.1
```

```output
/usr/lib/libGL.so.1:   ELF 64-bit LSB shared object, ...
/usr/lib32/libGL.so.1: ELF 32-bit LSB shared object, ...
```

The lines are cut short here. Same name, same job, two builds. A 64-bit program is given the first and a 32-bit program the second.

Now the case that surprises. Open a new terminal that you will close afterwards, and predict each answer before you press `Enter`:

```bash
ulimit -n
ulimit -n 1024
bash -c 'ulimit -n'
ulimit -n 524288
```

```output
524288
1024
bash: ulimit: open files: cannot modify limit: Operation not permitted
```

`ulimit -n` prints the open-files limit of this shell. The second line lowered it, and the `bash` started from this shell got 1024 too: a limit is handed from parent to child, like the environment. The last line failed. A process may lower its own limit, but only root may raise it again. Close this terminal. A new one shows 524288, because it descends from your login and not from the terminal you changed.

## deeper
Why can a 32-bit program not borrow a 64-bit library? A library is not a separate process. Its instructions are placed inside the memory of the program that uses it, and the two call each other directly. Both must agree on how wide an address is, so the loader that starts a program refuses to mix them. One kernel runs both kinds side by side:

```picture
 64-bit program                     32-bit program
 (foot, Firefox, a new game)        (Steam itself, older games)
        |                                   |
 loads from /usr/lib                loads from /usr/lib32
 (mesa-dri, vulkan-loader ...)      (mesa-dri-32bit ...)
        |                                   |
        +------------- the kernel ----------+
                           |
                    the graphics card
```

That is why the steam package's own notes list `-32bit` packages to install beside it. `xbps-query -f steam` lists the package's files, and the notes are the one named `README.voidlinux`.

Proton is not an emulator. The game's instructions run straight on this processor, at full speed. Only the calls change: where the game asks the other system to open a file or draw a frame, Proton answers with Linux and with Vulkan, the drawing language the card's driver speaks. One of Proton's methods keeps a file open for every lock the game uses to keep its parts in step, and a large game has a great many. That is where the high limit comes from.

The limit itself follows a rule from the lesson on processes: a child starts as a copy of its parent. The login program reads `20-games.conf` once and sets the limit on your first process. Sway descends from it, the launcher from Sway, Steam from the launcher, and the game from Steam. Each inherited the number without reading any file. This is also why a change to that file shows only after the next login.

One more inherited value helps games. Your login sets the environment variable `MESA_SHADER_CACHE_MAX_SIZE` to `12G`, so the graphics library may keep up to 12 GB of small programs it has compiled for the card. The first minutes of a new game can stutter while they are built; later runs read them from the disk.

## exercise
Work in a terminal. Nothing here changes the system.

1. Predict first: how many of this PC's packages end in `-32bit`: none, a handful, or dozens? `xbps-query -l` lists installed packages, one per line, and `grep -c -- -32bit` counts the lines it is given that contain that text. Join them with `|`, which hands the list from the first command to the second.
2. Predict, then check with `file -L`: what kind of file is `/usr/lib32/libvulkan_radeon.so`, and which package owns it?
3. Print the value of `MESA_SHADER_CACHE_MAX_SIZE`. Then predict: if you type `MESA_SHADER_CACHE_MAX_SIZE=1G` in this terminal and start Steam from the launcher, which value does a game see?

```hint
xbps-query -o PATH names the package that owns a file. For step 3, ask which process is the parent of the launcher: this terminal, or Sway?
```

```answer
1. xbps-query -l | grep -c -- -32bit

   75

   Dozens. Your number may differ by a few. A 32-bit game needs a
   32-bit build of every library it touches: graphics, sound, the C
   library, and the libraries those need.

2. file -L /usr/lib32/libvulkan_radeon.so

   /usr/lib32/libvulkan_radeon.so: ELF 32-bit LSB shared object, ...

   xbps-query -o /usr/lib32/libvulkan_radeon.so

   mesa-vulkan-radeon-32bit-26.2.8_1: /usr/lib32/libvulkan_radeon.so
   (regular file)

   It is the 32-bit build of the card's Vulkan driver, from multilib.
   Your version number will differ.

3. echo $MESA_SHADER_CACHE_MAX_SIZE

   12G

   The game still sees 12G. The launcher is started by Sway, and Sway
   got its environment at login. Your terminal's change reaches only
   what is started from that terminal.
```

## quiz
```quiz
q: On a 64-bit Void PC, why must a 32-bit game have its own copies of libraries in /usr/lib32?
a: A library's instructions are loaded into the memory of the program that uses it, so both must use the same width of address. A 32-bit program can load only 32-bit libraries; the 64-bit ones in /usr/lib are no use to it.
```

```quiz
q: On this PC, `update` finished and listed nothing for Steam, yet Steam downloads an update of itself at its next start. Why are both right?
a: The `steam` package is only a small starter, which xbps updates. The real Steam lives in `~/.local/share/Steam` and renews itself and the games there. xbps does not know those files.
```

```quiz
q: In a terminal you run `ulimit -n 1024`, then start a program from that terminal. What open-files limit does the program have, and what does a second terminal show?
a: The program has 1024, because a child inherits its parent's limits. A second terminal shows the old value, 524288 on this PC: it descends from the login, not from the terminal that was changed.
```

```quiz
q: Someone says Proton must be slow because it imitates another computer. What is wrong with that?
a: Proton imitates no processor. The game's instructions run directly on this PC's processor; Proton only answers the game's calls to the other operating system with Linux ones.
```

```quiz
q: You raise the number in /etc/security/limits.d/20-games.conf, and `ulimit -n` in a new terminal still shows the old one. Why?
a: The file is read once, by the login program, which sets the limit on your first process. Everything since has inherited the old number. The new one shows after you log in again.
```

## mistakes
- Looking for a game on the workspace you started it from. The Sway config sends windows named `steam_app_...` to workspace 3. Press `Super+3`.
- Installing Steam a second time from a download on the web. Two Steams keep two sets of games in different folders. Use the Void package only.
- Expecting `update` to renew a game, or Steam to renew the card's driver. Each has its own half: xbps the packages, Steam its own folder in your home.
- Removing `-32bit` packages because "this PC is 64-bit". Steam itself is a 32-bit program and stops starting. They are in the package list on purpose.
- Lowering a limit with `ulimit` in a terminal you still need. You cannot raise it back. Close that terminal and open a new one.

## recap
- Steam is a small Void package from `nonfree`; the real Steam and the games live in `~/.local/share/Steam` and update themselves.
- A 32-bit program can load only 32-bit libraries, so `multilib` gives this PC a second set in `/usr/lib32`.
- Proton answers a game's calls to another operating system with Linux ones; the game's own instructions run directly.
- Limits and the environment are inherited from parent to child, starting at login; a change in one terminal reaches only that terminal's children.
- Games open on workspace 3, by a rule in the Sway config.

## next
Next: the small service that keeps the case lights in step with the monitor, and how a program that is not root is allowed to touch hardware.
