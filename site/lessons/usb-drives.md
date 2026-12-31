---
id: usb-drives
title: USB drives, from plug to eject
part: system
order: 320
minutes: 22
needs: [opening-files]
---
## idea
A USB stick is a disk you carry. When you plug it in, its files should appear in the one tree, and it must be safe to pull out again. Two problems hide in that.

The first: mounting changes the tree for the whole PC, which is root's work, and yet your own stick should not cost you a password. The second: the kernel does not write to a disk at the moment a program saves. It keeps the new bytes in memory and writes them a little later, in the background. A stick pulled out too early holds half a file.

A chain of small parts solves the first problem:

- The kernel sees the stick and makes device files for it: `/dev/sda` for the whole stick, `/dev/sda1` for the part that holds its files.
- udiskie, a small program of yours that starts with the desktop, hears of it and asks the system's disk service to mount it.
- A rule file in `/etc` lets members of the group wheel do exactly this, mount, eject and power off drives, with no password.
- The stick is mounted in a new folder named after its label, such as `/run/media/you/STICK`.
- `USB` appears at the foot of the bar.

```term unmount
to detach a filesystem from the tree, after everything that waits in memory has been written to it. It is refused while any program still uses a file or folder there.
```

```term eject
to unmount a drive and then power it down. After that it is safe to pull out.
```

Eject solves the second problem, because it does not return until every byte is on the stick.

Click `USB` in the bar and a small panel opens beside it: the drive's name, how much room is free, **Open** and **Eject**. Open shows the folder in Thunar. Eject unmounts the drive and switches it off, and a notice says "You can pull it out now." If something on the drive is still in use, the notice says so and nothing is lost: close it and eject again. With more than one drive plugged in, a number stands under `USB` and the panel lists them all.

## example
Plug in a stick. This one has the label `STICK`; use your own label in the commands. First see where it landed:

```bash
lsblk -o NAME,SIZE,LABEL,MOUNTPOINTS
```

```output
NAME          SIZE LABEL MOUNTPOINTS
sda          14.9G
└─sda1       14.9G STICK /run/media/you/STICK
nvme0n1     931.5G
├─nvme0n1p1   512M EFI   /boot/efi
└─nvme0n1p2   931G void  /
```

`lsblk` lists every disk with its parts, and where each part is mounted. The stick is `sda`, its one part `sda1` holds the files, and they are in the tree under `/run/media/you/STICK`. The two lines under `nvme0n1` are the PC's own disk. Your names and sizes will differ.

Copy a file to it and read it back like any other folder:

```bash
cp ~/try/open/green.png /run/media/$USER/STICK/
ls /run/media/$USER/STICK
```

`$USER` is the environment variable that holds your user name. `ls` shows `green.png` among whatever the stick held. Now the case that surprises. Walk into the stick with the terminal, then click `USB` in the bar and **Eject**. Predict what happens.

```bash
cd /run/media/$USER/STICK
```

```output
STICK is still in use
Close the files and windows that use it, then eject it again.
```

That is the notice, and the stick stays mounted. Nothing was copying. But your shell's working folder is on the stick, and a filesystem cannot be detached while a process stands in it or has a file of it open. Leave, and eject from the terminal this time:

```bash
cd
udiskie-umount -d /run/media/$USER/STICK
lsblk -o NAME,SIZE,LABEL,MOUNTPOINTS
```

```output
NAME          SIZE LABEL MOUNTPOINTS
nvme0n1     931.5G
├─nvme0n1p1   512M EFI   /boot/efi
└─nvme0n1p2   931G void  /
```

`udiskie-umount -d` unmounts the folder and powers the drive down, which is what **Eject** does. The stick is gone from the list, `USB` is gone from the bar, and the folder under `/run/media` is gone too. Now pull it out.

## deeper
Why does the kernel hold writes back? Memory is thousands of times quicker than a USB stick. So `cp` hands its bytes to the kernel, the kernel keeps them in memory and says "done", and writes them out behind your back. You can watch the amount that waits:

```bash
grep Dirty /proc/meminfo
```

```output
Dirty:               520 kB
```

That number is the data in memory that no disk holds yet, for all disks together, and it changes every second. Copy a film to a stick and it jumps up, then sinks while the stick's light flickers. `cp` has long returned by then, and Thunar's progress window has closed. `sync` is a command that waits until everything that waits has been written. Unmounting does the same for one filesystem, which is why eject can take a while after a big copy.

The chain from plug to folder, drawn:

```picture
 stick in the socket
    |  kernel: a new disk        /dev/sda, /dev/sda1
    v
 the disk service (root)  <---- asks ----  udiskie (you)
    |  is this user allowed?     a rule in /etc: wheel may
    v
 mount /dev/sda1 at /run/media/you/STICK
    |
    v
 the bar shows USB;  the panel: name, room, Open, Eject
```

The folder is under `/run` for a reason from the lesson on the tree. `/run` is memory and starts empty at every boot, so a mount folder exists exactly as long as the mount does. No stale folder is left behind after a power cut.

Most sticks carry a FAT filesystem, because every kind of device can read it. FAT stores no owner and no permission bits. The kernel fills the gap: every file on the stick is shown as yours, and the bits you see are made up at mount time. Its common kind, FAT32, has another limit: one file must be smaller than 4 GiB. A larger film fails with "File too large", however much room is free.

If a stick is empty, damaged or of a kind this PC cannot read, `USB` still shows, and **Open** answers with a notice that the drive cannot be opened.

To move files between this PC and a phone you need no stick. LocalSend sends them over your home network. Start it from the launcher and open LocalSend on the phone as well. On the sending side choose Send, pick the files, then the other device; on the receiving side accept. Files sent to this PC land in `~/Downloads`. Each side finds the other only while LocalSend is open on both.

## exercise
You need a USB stick whose contents you do not mind adding one file to.

1. Run `lsblk -o NAME,SIZE,LABEL,MOUNTPOINTS`, plug the stick in, and run it again. Predict first which lines are new and what the last column says.
2. Click `USB` in the bar, then **Open**. Copy one picture into the stick's folder with Thunar, then close that window.
3. In a terminal, `cd` into the stick's folder. Predict: can the stick be ejected now? Click `USB` and **Eject**, and read the notice. Then free the stick and eject again.
4. Change one thing: plug the stick in again, and this time eject from the terminal. Check with `lsblk` before you pull it out.

```hint
The last column of lsblk is the folder where a part is mounted; an empty one means not mounted. A shell that stands in a folder is a process that uses it.
```

```answer
1. Two new lines: the stick, for example sda, and under it its
   part, sda1, with the label and the folder
   /run/media/you/LABEL in the last column. udiskie mounted it
   by itself.

2. Thunar opens on /run/media/you/LABEL. Drag the picture in, or
   copy it with Ctrl+C and paste it with Ctrl+V.

3. cd /run/media/$USER/LABEL

   It cannot. The notice reads:

   LABEL is still in use
   Close the files and windows that use it, then eject it again.

   The shell's working folder is on the stick, so the unmount is
   refused. Type cd to go home, click USB and Eject again:

   LABEL
   You can pull it out now.

4. udiskie-umount -d /run/media/$USER/LABEL
   lsblk -o NAME,SIZE,LABEL,MOUNTPOINTS

   The stick's lines are gone from the list. It is unmounted and
   switched off; pull it out.
```

## quiz
```quiz
q: Copying to a USB stick looks finished: the progress window has closed. Why can pulling the stick out now still ruin the file?
a: The kernel first keeps written bytes in memory and writes them to the stick afterwards, in the background. The program is told "done" before the stick has everything. Ejecting waits until all of it is written.
```

```quiz
q: You try to eject a USB drive and are told it is still in use, though no copy is running. What can be holding it, and what do you do?
a: Any process that has a file of the drive open or whose working folder is on it: a terminal that did cd into it, a player that shows a film from it, a document left open. A filesystem in use cannot be unmounted. Leave the folder or close the program, then eject again.
```

```quiz
q: On this PC, where in the tree does a USB stick with the label PHOTOS appear, and why is that place under /run?
a: At /run/media/ and your user name, then PHOTOS. /run is kept in memory and starts empty at every boot, so the mount folder exists only while the stick is mounted and never lies about a drive that is gone.
```

```quiz
q: Mounting a filesystem is root's work. Why does plugging in a stick on this PC need no password?
a: A program of yours, udiskie, asks the system's disk service to mount it, and a rule file in /etc allows members of the group wheel to mount, eject and power off drives without a password. Only that is allowed, not root's rights in general.
```

```quiz
q: A film of 5 GiB will not copy to a USB stick that has 20 GiB free: "File too large". What is the cause?
a: The stick carries a FAT32 filesystem, which cannot hold a single file of 4 GiB or more. The free room does not matter; the limit is on one file.
```

```quiz
q: On a FAT stick every file shows you as its owner, even files another person put there. Why?
a: FAT stores no owner and no permission bits. The kernel makes them up when it mounts the stick, and gives every file to the user it was mounted for.
```

## mistakes
- Pulling the stick out right after a copy. The last writes may still be in memory, and the file on the stick is broken. Eject first, then pull.
- Ejecting while a terminal stands in the stick's folder or a program has one of its files open. The unmount is refused and the notice says the drive is in use. Leave the folder or close the file, then eject again.
- Looking for the stick in your home or in `/mnt`. It is under `/run/media/` and your user name. Click `USB` and **Open**, or read the last column of `lsblk`.
- Taking the end of the progress window for the end of the writing. It only means the bytes reached memory. The notice after **Eject** is the real end.
- Opening LocalSend on the phone only. Each device finds the other only while LocalSend is open on both, on the same network.

## recap
- Plugging in: the kernel makes `/dev/sda1`, udiskie has it mounted at `/run/media/you/LABEL`, and the bar shows `USB`.
- Writes wait in memory first. Eject unmounts, which writes everything out, and then powers the drive down.
- A filesystem cannot be unmounted while a process uses a file or folder on it.
- FAT sticks keep no owners or bits, and FAT32 takes no file of 4 GiB or more.
- `lsblk` shows every disk, its parts and where they are mounted.

## next
Next you look at the PC's own disk the same way: partitions, filesystems, and how each is mounted into the tree at start-up.
