---
id: system-review
title: The whole system, once more
part: system
order: 530
minutes: 25
needs: [keeping-it-healthy, how-it-was-installed]
---
## idea
This part of the course had many lessons, and no one keeps that many separate facts. The problem of a review is to find the few ideas the facts hang on, so that a question you were never taught can still be answered. On this PC there are five.

1. **The process.** Everything that runs is a process, with a parent, a user, an environment and limits, all handed down from its parent. The chain starts at PID 1, and the boot is that chain being built.
2. **The file.** Everything that lasts is a file in one tree: programs, settings, logs, and also devices and the kernel's own facts. A setting is a line of text in a file you can read.
3. **The check.** Each time a process opens a file, the kernel compares the process's user and groups with the file's owner, group and bits. Root passes every check, and `sudo` borrows root for one command.
4. **The kernel in the middle.** No program touches hardware. It asks the kernel, and a driver does the work.
5. **The message.** Processes talk through sockets: a socket file for two programs on this PC, an address and a port for two machines.

```term layer
one level of a system, which offers something simple to the level above and uses the level below. A key press on this PC passes through five: the desktop, a program, a service, the kernel and the hardware.
```

Two managers keep the layers in order. xbps manages files: every program on the disk came from a package, and `update` renews them all. runit manages processes: it starts each service and starts it again if it ends.

On the desktop, almost every key is a line in `~/.config/sway/config`, and most lines run a small script in `~/.local/bin`:

```text
key                program               script or settings
Super+Enter        foot                  ~/.config/foot/foot.ini
Super+D            rofi, qalc            ~/.local/bin/launcher
Super+V            cliphist, rofi        ~/.local/bin/clipboard
Super+S            grim, slurp, satty    ~/.local/bin/shot
Super+R            wf-recorder           ~/.local/bin/record
Super+Escape       gtklock, swayidle     ~/.local/bin/lock
Super+Shift+E      rofi, zzz             ~/.local/bin/power
Super+/            rofi                  ~/.local/bin/keys
Super+- / =        wpctl, eww            ~/.local/bin/level
Super+Shift+- / =  ddcutil, eww          ~/.local/bin/level
Super+[ ] \        mpc, playerctl        ~/.local/bin/media
Super+Shift+B      foot, bluetui         ~/.local/bin/popup
Super+M            foot, wiremix         ~/.local/bin/popup
Super+T            Transmission          ~/.config/transmission/
Super+Shift+D      foot, aria2           ~/.local/bin/downloads
Super+G            rofi, umu             ~/.local/bin/games
Super+Shift+HJKL   swaymsg             ~/.local/bin/swap
```

When something misbehaves, walk down the layers and ask the same question at each: is this link there, and does it get what it needs?

## example
Follow one key, `Super+0`, which mutes the sound, through every layer. Each command shows one link.

```bash
grep -n 'mod+0' ~/.config/sway/config
grep -n 'set-mute' ~/.local/bin/level
ls -lg $XDG_RUNTIME_DIR/pipewire-0
sv status ~/.config/service/pipewire
```

```output
71:bindsym --to-code --no-repeat $mod+0 exec $bin/level volume mute
41:        mute)  wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle ;;
srwxr-xr-x - you you 22 Dec 11:55 /run/user/1000/pipewire-0
run: /home/you/.config/service/pipewire: (pid 792) 774220s
```

Read it from the top. Sway owns the keyboard, so it gets the key; line 71 of its config tells it to start the script `level`. Line 41 of that script runs `wpctl`, a small program that sends one request. The request goes through a socket file in your runtime folder. At the other end waits PipeWire, one of your own services, kept running by your `runsvdir`. PipeWire asks the kernel, and the kernel's sound driver moves the hardware. Your numbers will differ.

Now the question that surprises. At which step did this need root? At none. Every process in the chain is yours: Sway descends from your login, the script from Sway, and PipeWire from the supervisor that started at your login. The last link is a device file, and the check lets you through for a plain reason:

```bash
ls -lg /dev/snd/controlC0
id
```

```output
crw-rw---- 116,17 root audio 22 Dec 11:55 /dev/snd/controlC0
uid=1000(you) gid=1000(you) groups=1000(you),4(wheel),12(audio),
13(video),25(input),993(bluetooth),994(_pipewire),996(_seatd),
997(socklog)
```

The sound device is open to the group `audio`, and the installer put you in it. The whole desktop works this way. It needs no root, because each device it uses is a file open to a group you belong to. `sudo` is left for the system's own files and services.

## deeper
All of it in one picture:

```picture
 you press a key
      |
 Sway, your process                reads ~/.config/sway/config
      |  starts
 a script or program, yours        reads its settings in ~/.config
      |  a socket, or straight to a device file
 a service                         kept running by runit;
      |  system calls              settings in ~/.config or /etc
 the kernel: the check, drivers    options from GRUB, modules
      |
 hardware                          some of it runs firmware

 beside the layers:   xbps put every program file in place
                      the boot built the chain of processes
                      the logs record what each layer said
                      your backup holds the part that is only yours
```

Five questions find most faults. Each belongs to a group of lessons, and each has its commands.

- **Is it running?** `ps -C NAME`, or `sv status` for a service. A service whose seconds stay small is crashing.
- **As whom, and started by whom?** `ps -o user,pid,ppid,args`. The parent tells you where its environment and limits came from.
- **Which files does it read, and may it?** Its settings file, and `ls -lg` on what it opens. `xbps-query -o` says whether a package owns a file, and so whether an update will replace it.
- **What did it say?** Sway and what it starts write to `~/.local/state/sway.log`; services to `/var/log/socklog`; the kernel to its own messages.
- **Whom does it talk to?** `ss -tulpn` for ports, `ls -lg` for a socket file, and for the network the order address, route, names.

The questions have an order for a reason. Each layer depends on the ones under it, so a fault low down shows up as many faults higher up. When the sound, the music keys and the mixer fail together, the common link below them, PipeWire, is the place to look, not three programs.

Where did each layer get its settings? The same rule held in every lesson. What Void packages lives in `/usr` and is replaced by updates. What was decided for this PC lives in `/etc` and `/usr/local`. What is yours lives in your home. A change put in the right one of the three survives; a change put in `/usr` is gone at the next update.

## exercise
1. Predict first: `Super+Shift+B` opens the Bluetooth window. Which layers does it pass, and is the service at the end yours or the system's? Find each link: the line in the Sway config, the service with `ps -o user,pid,args -C bluetoothd`, and the driver with `lsmod`, where the module's name starts with `bt`.
2. For that chain, say which of the five questions each command answered.
3. Change one thing. Take the brightness key, `Super+Shift+=`. Predict which link of the chain is missing this time. Check with `grep -n brightness ~/.config/sway/config`, `grep -n ddcutil ~/.local/bin/level` and `ls -lg /dev/i2c-*`.
4. For each fault, name the first question you would ask and the command: (a) the music keys do nothing; (b) `ping -c 3 1.1.1.1` works but no page loads; (c) `update` installed a kernel and `uname -r` shows the old one.

```hint
A system service runs as root and is watched by the system's runsvdir. For step 3, ask whether brightness needs any program that keeps running.
```

```answer
1. grep -n 'Shift+b' ~/.config/sway/config

   65:bindsym --to-code --no-repeat $mod+Shift+b exec $bin/popup
   bluetooth bluetui --ascii              (one line, folded here)

   ps -o user,pid,args -C bluetoothd

   USER       PID COMMAND
   root       749 /usr/libexec/bluetooth/bluetoothd -n

   lsmod shows, among others:    btusb    81920  0

   Sway starts the script popup, which opens a terminal window
   running bluetui. bluetui asks bluetoothd, a system service that
   runs as root. bluetoothd asks the kernel, whose module btusb
   drives the adapter in a USB socket. Your numbers will differ.

2. grep on the config and the script: which files does it read?
   ps: is it running, and as whom? lsmod: is the kernel's link
   there? No command here asked what it said, or whom it talks to.

3. grep -n brightness ~/.config/sway/config

   72:bindsym --to-code $mod+Shift+minus exec $bin/level brightness -5
   73:bindsym --to-code $mod+Shift+equal exec $bin/level brightness +5

   grep -n ddcutil ~/.local/bin/level     shows the lines that run it

   ls -lg /dev/i2c-*     prints about twenty lines, most like

   crw-rw----  89,0 root video   22 Dec 11:55 /dev/i2c-0

   The service is missing. ddcutil runs once, opens the device file
   that leads to the monitor's cable, sends the new level and ends.
   Those files are open to the group video, which you are in. (One
   has the group _lights: the card's logo, from the lights lesson.)
   So there is no sv status to ask here: the links are the key, the
   script, a device file and the monitor.

4. (a) Is it running?  sv status ~/.config/service/mpd
   (b) Whom does it talk to? Numbers travel but names fail, so the
       link is DNS: cat /etc/resolv.conf
   (c) Is the new one running? No: the kernel in memory is the old
       one until a restart. uname -r after the restart.
```

## quiz
```quiz
q: On Linux a program fails to open a file with "Permission denied". Which two sets of facts did the kernel compare, and which command shows each?
a: The process's user and groups, shown by `id` or `ps -o user`, and the file's owner, group and permission bits, shown by `ls -l`. The kernel uses the first set of bits that fits: owner, then group, then others.
```

```quiz
q: On this Void PC, xbps and runit each manage one kind of thing. Which, and how do the two meet when a service is updated?
a: xbps manages files: it puts each package's files on the disk and replaces them at an update. runit manages processes: it starts each service and restarts it when it ends. An update changes the file; the service keeps running the old program in memory until it, or the PC, is restarted.
```

```quiz
q: The volume keys, the music keys and the sound mixer all stop working at once on this PC. Where do you look first, and why there?
a: At PipeWire, with `sv status ~/.config/service/pipewire`. All three depend on that one service, and a fault in a lower layer shows as several faults above it. Checking the shared link first is quicker than checking three programs.
```

```quiz
q: You edit a settings file and the program behaves exactly as before. Give three different reasons the system part of this course would suggest.
a: The program reads its settings only when it starts, so it must be restarted or told to reload. The file you edited is not the one it reads, for example a packaged copy under /usr that an update replaces. Or the value is inherited, like a limit or an environment variable, and is set only at login.
```

```quiz
q: On this PC the volume and brightness keys work without `sudo`, but restarting the network service needs it. What is the difference?
a: The keys end at device files that are open to groups you belong to, such as audio and video, so the kernel's check lets your own processes through. The network service is supervised by root's runsvdir, and only root may talk to that supervisor.
```

```quiz
q: Where does a change to this Void system belong so that it survives updates: under /usr, under /etc and /usr/local, or in your home?
a: Never under /usr outside /usr/local: packages own those files and an update replaces them. A change for the whole PC goes in /etc or /usr/local; a change for you alone goes in your home.
```

## mistakes
- Fixing the program first when a key does nothing. The key's line may be wrong, or its script. Start at the Sway config and walk down.
- Editing a file under `/usr/share` to change a setting. An update replaces it. Put the change in your home or in `/etc`.
- Reaching for `sudo` when a desktop program fails. The desktop runs as you from end to end; a program that needs root there has a different fault, and root only hides it.
- Restarting the PC as the first answer. It often works, and it erases the evidence: the process that was stuck, and its last messages on the screen. Ask the five questions first.
- Treating many faults as many problems. Look for the layer they share.

## recap
- Five ideas carry the system: the process, the file, the kernel's check, the kernel in the middle, and the message between processes.
- A key press walks down the layers: Sway, a script or program, sometimes a service, the kernel, the hardware. A fault is in one link.
- The desktop needs no root, because its devices are files open to your groups; `sudo` is for the system's files and services.
- xbps manages the files and runit the processes; `/usr` belongs to packages, `/etc` and `/usr/local` to this PC, your home to you.
- Five questions find most faults: is it running, as whom, which files, what did it say, whom does it talk to.

## next
Next, the programming part begins: the commands you typed one at a time go into a file, and the file becomes a program.
