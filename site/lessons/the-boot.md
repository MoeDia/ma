---
id: the-boot
title: The boot, from GRUB to the desktop
part: system
order: 490
minutes: 24
needs: [services-runit]
---
## idea
A running PC is the kernel in memory, with services and a desktop on top. At power-on memory is empty. The kernel is a file on the disk, but reading a file from a disk is the kernel's own job. The problem of starting is this circle, and the way out is a chain: each link is a small program that knows only enough to find and start the next, larger one.

```term UEFI
the main board's own firmware, kept in a chip. It runs first, wakes the hardware, and can read one simple kind of filesystem to find a program to start.
```

```term boot loader
a small program whose one job is to load the kernel into memory and start it. On this PC it is GRUB.
```

```term initramfs
a small filesystem packed into one file. The boot loader puts it in memory beside the kernel; it holds the few modules and tools the kernel needs to reach the real disk.
```

```term init
the first program the kernel starts, with PID 1. Every other process descends from it. On Void it is runit.
```

The links, in order:

1. **UEFI** finds GRUB on the small EFI partition.
2. **GRUB** waits 1 second, hidden. Then it loads two files from `/boot`, the kernel and the initramfs, and gives the kernel a line of options.
3. **The kernel** starts, unpacks the initramfs, loads from it what it lacks to read the disk, and mounts the real `/`.
4. **runit, stage 1** runs the scripts in `/etc/runit/core-services` once: udev loads the remaining drivers, the filesystems are mounted, the PC gets its name.
5. **runit, stage 2** starts a watcher for every service linked in `/var/service`.
6. One of those services, **agetty-autologin-tty1**, logs you in on the first text screen without a password. Your login shell, bash, reads `~/.bash_profile`, which ends by turning itself into Sway.
7. **Sway** reads `~/.config/sway/config` and runs `~/.local/bin/lock start`. Once the lock covers the screen, the rail, the clipboard history and the wallpaper start behind it. If the screen cannot be locked, Sway closes again.

Beside this chain, turnstile starts your own services from `~/.config/service`.

To see GRUB's menu, hold `Shift`, or press `Esc` or `F4`, during its one second.

## example
The chain is still visible on the running PC, because every process remembers its parent. You climbed such a ladder in the lesson on processes; read it now as the record of the boot. Walk it backwards from Sway. `ps -C NAME` finds a process by name, `-p` by PID; read the PPID column and ask about that number next.

```bash
ps -o pid,ppid,user,args -C sway
ps -o pid,ppid,user,args -p 737
ps -o pid,ppid,user,args -p 734
ps -o pid,ppid,user,args -p 717
ps -o pid,ppid,user,args -p 1
```

```output
  PID  PPID USER     COMMAND
  854   737 you      sway
  737   734 root     login -- you
  734   717 root     runsv agetty-autologin-tty1
  717     1 root     runsvdir -P /run/runit/runsvdir/current log: ...
    1     0 root     runit
```

The heading is shown once here, and your PIDs will differ: use the numbers your own screen gives. Sway's parent is `login`. Its parent is `runsv`, the watcher runit keeps for one service. Above that is `runsvdir`, which watches the folder of links, and above that runit itself, PID 1. Its parent is 0: no process started it, the kernel did.

Now the surprise. The idea named two more programs in this chain, `agetty` and `bash`, and neither is in the list. They did not end and they are not hidden. `agetty` turned itself into `login`, and bash turned itself into Sway: the last line of `~/.bash_profile` is `exec sway`. It is the `exec` you met in a service's `run` file: the shell does not start a child, it turns into the program. The PID stays; the program in it changes. So Sway sits exactly where your login shell was.

The options GRUB handed over can be read as well:

```bash
cat /proc/cmdline
```

```output
BOOT_IMAGE=/boot/vmlinuz-6.18.68_1 root=UUID=f3084878-... ro quiet
loglevel=3 console=tty3 vt.global_cursor_default=0 mitigations=off
split_lock_detect=off nowatchdog nmi_watchdog=0 preempt=full
```

It is one long line, folded here. `BOOT_IMAGE` is the kernel file GRUB loaded, and `root=UUID=...` names the filesystem to mount as `/`. Your version and UUID will differ.

## deeper
Each link reads the next one from a place it can understand:

```picture
 UEFI           in a chip; reads the EFI partition (FAT, 512 MB)
   |
 GRUB           reads /boot:  vmlinuz-VERSION   initramfs-VERSION.img
   |
 kernel         in memory, with GRUB's options;
   |            unpacks the initramfs, loads ext4, mounts /
 runit, PID 1   stage 1: /etc/runit/core-services/*.sh, once
   |            stage 2: one runsv for each link in /var/service
 agetty -> login -> bash -> Sway     each one becomes the next
   |
 lock screen, then the rail and the rest behind it
```

Why an initramfs at all? The last lesson showed that the disk's driver is built into the kernel. The filesystem on that disk is another matter: `modinfo -F filename ext4` prints a file under `/lib/modules`. That file lies on the very filesystem it is needed to read. So a copy travels in the initramfs, which GRUB can load because GRUB has small disk and filesystem readers of its own. PID 1 begins as a small program inside the initramfs; once the real disk is mounted it becomes runit, by `exec`. The tool `dracut` builds the initramfs for this PC's hardware only, each time a kernel is installed; that is the pause near the end of a kernel update. The same update adds the new kernel to GRUB's menu and keeps the one that was running, under the line that starts "Advanced options". If a new kernel ever fails to start, that line is the way back.

The options come from `/etc/default/grub`, from the line `GRUB_CMDLINE_LINUX_DEFAULT`. `quiet loglevel=3 console=tty3` sends the few start-up messages to the third text screen, so the screen you see stays black until the lock appears; `Ctrl+Alt+F3` shows them, `Ctrl+Alt+F1` returns. `vt.global_cursor_default=0` hides the blinking cursor. The rest trade safety margins for speed: `mitigations=off` drops the slowdowns that guard against a family of processor attacks, `split_lock_detect=off` stops the kernel slowing games that use a certain costly kind of lock, `nowatchdog nmi_watchdog=0` removes two timers, and `preempt=full` lets the kernel interrupt any work for your input. GRUB does not read that file at start. It reads a menu file made from it, so after an edit you must run `sudo update-grub`.

Two of the stage 1 scripts were added for this PC: `90-cpu-performance.sh` tells every core to prefer speed to saving power, and `95-trim.sh` tells the SSD which blocks are free. Sway's own messages go to `~/.local/state/sway.log`, not to the system's logs, because Sway is your process and not a service.

## exercise
1. Predict first: your music service mpd is watched by a `runsv` too. Is its `runsvdir` the same process as the one above Sway's `login`? Walk up from `ps -o pid,ppid,user,args -C mpd` until you reach PID 1, and watch the USER column.
2. Predict: how long after the kernel started was the real disk mounted: under ten seconds, or more? The kernel's messages tell. Run `grep "Run /init" /var/log/socklog/kernel/current` and `grep "EXT4-fs" /var/log/socklog/kernel/current`, and read the seconds in square brackets on the last lines.
3. Find the evidence of one stage 1 script: `cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference`. Which script wrote that word?
4. Change one thing in your head, and predict. Suppose the link `/var/service/bluetoothd` were removed and the PC restarted. Which links of the chain run as before, and what is different on the desktop?

```hint
In step 1 the chain is longer than Sway's: a system service stands between your services and runit. In step 4, ask which link reads /var/service.
```

```answer
1. ps -o pid,ppid,user,args -C mpd      then -p with each PPID

     791   790 you      mpd --no-daemon
     790   770 you      runsv mpd
     770   768 you      runsvdir -P /home/you/.config/service log: ...
     768   747 root     turnstiled
     747   732 root     turnstiled
     732   717 root     runsv turnstiled
     717     1 root     runsvdir -P /run/runit/runsvdir/current ...

   Not the same. Your services have a runsvdir of their own, running
   as you, which watches ~/.config/service. The system service
   turnstiled started it when you logged in. Both branches meet at
   the system's runsvdir, one step below PID 1.

2. grep "Run /init" /var/log/socklog/kernel/current
   ... [    0.394462] Run /init as init process

   grep "EXT4-fs" /var/log/socklog/kernel/current
   ... [    1.752816] EXT4-fs (nvme0n1p2): mounted filesystem ... ro
   ... [    4.190939] EXT4-fs (nvme0n1p2): re-mounted ... r/w.

   Well under ten seconds. At 0.39 s the kernel started the first
   program inside the initramfs. At 1.75 s the real disk was mounted,
   read-only at first (the ro in the options); a stage 1 script made
   it writable a moment later. The file holds earlier starts too, so
   read the last lines. Your times will differ.

3. performance

   /etc/runit/core-services/90-cpu-performance.sh wrote it, in stage 1.

4. UEFI, GRUB, the kernel and stage 1 run exactly as before. In
   stage 2, runsvdir finds no link for bluetoothd and starts no
   watcher for it. The desktop appears as always; only Bluetooth does
   not work, because nothing started its service. The folder
   /etc/sv/bluetoothd is untouched, so linking it again brings the
   service back.
```

## quiz
```quiz
q: When a PC is switched on, the kernel is a file on the disk, yet reading files from a disk is the kernel's job. How does starting get round this circle?
a: With a chain of ever larger programs. The main board's firmware can read only enough to load a boot loader; the boot loader can read only enough to load the kernel and the initramfs into memory; only then does the kernel take over.
```

```quiz
q: On Void, `ps` shows that the program with PID 1 is runit and its parent is 0. What does the 0 mean, and why does PID 1 matter?
a: No process started it: the kernel did. Every other process descends from PID 1, so it is the root of the whole tree of processes.
```

```quiz
q: On this PC bash reads `~/.bash_profile` and starts Sway, yet no bash appears between `login` and `sway` in the list of processes. Why?
a: The file ends with `exec sway`. `exec` does not start a child: the shell turns itself into the named program and keeps its PID. So Sway stands exactly where the login shell was.
```

```quiz
q: The disk's driver is built into this PC's kernel, but the ext4 filesystem is a module stored on the ext4 disk. How can the kernel ever mount that disk?
a: A copy of the module travels in the initramfs, a small filesystem that the boot loader places in memory beside the kernel. The kernel loads the module from there, mounts the real disk, and goes on from it.
```

```quiz
q: You edit the kernel options in /etc/default/grub on Void and restart. Nothing changed. What was missed, and why is it needed?
a: `sudo update-grub`. GRUB does not read /etc/default/grub when the PC starts; it reads a menu file that is generated from it. Until that file is made again, the old options are used.
```

```quiz
q: After a kernel update on this PC, the new kernel will not start. What is the way back?
a: Hold Shift at power-on to show GRUB's menu, open the line that starts "Advanced options", and choose the older kernel. An update keeps the kernel that was running as a spare for exactly this.
```

## mistakes
- Pressing a key for GRUB's menu once the screen has gone black for good. The second has passed. Hold `Shift` from the moment you press the power button.
- Looking for Sway's errors in the system logs. Sway is your own process and writes to `~/.local/state/sway.log`.
- Editing `/etc/default/grub` and forgetting `sudo update-grub`. Nothing changes, because GRUB reads the generated menu file.
- Expecting `bash` under `login` in the process list and deciding the login is broken. `exec` replaced the shell with Sway on purpose.
- Removing "the old kernel" by hand right after an update. It is the entry under "Advanced options" that saves you if the new one fails.

## recap
- Starting is a chain: UEFI, GRUB, the kernel with its initramfs, runit, a login, Sway. Each link knows only enough to start the next.
- The kernel starts one program, PID 1, and every process descends from it; `ps` with the PPID column shows the chain on the running PC.
- The initramfs carries what the kernel needs to reach the real disk, and is built again with every kernel.
- The kernel's options live in `/etc/default/grub` and take effect only after `sudo update-grub` and a restart.
- When a link fails, look where that link writes: GRUB's menu, the kernel's messages, a service's state, or Sway's log.

## next
Next: how the installer put all of this on an empty disk, link by link.
