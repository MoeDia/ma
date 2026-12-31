---
id: how-it-was-installed
title: How this system was installed
part: system
order: 500
minutes: 24
needs: [the-boot]
---
## idea
The last lesson followed a start-up from an installed disk. Before the first one, the disk was empty: no partitions, no kernel, no GRUB, no user. The problem an installer solves is building a system that has never run, from the outside, so that the chain of the boot finds every link in place.

```term live system
a whole Void that runs from a USB stick and from memory, without touching the PC's disk. The installer is a program inside it.
```

On this PC the stick starts the installer by itself. It first checks that the PC started in UEFI mode, and in the background it measures Void's download servers and keeps the fastest. Then it asks, one question to a screen: your name, a name for the PC, a password (twice), and the disk, chosen with the arrow keys. A last page shows your answers and starts on "Go back". Nothing on the PC changes until you confirm there.

Then it works alone, in four steps.

1. **Preparing the disk.** Everything on it is erased. It gets a 512 MB partition with a FAT filesystem, labelled `EFI`, and one ext4 partition, labelled `void`, for the rest. The installer mounts the new ext4 filesystem at the folder `/mnt` of the live system.
2. **Downloading.** Every package in the list comes from Void's repository, sixteen at a time.
3. **Installing programs.** xbps unpacks them, not into the live system's own `/`, but into `/mnt`. It checks each package's signature first.
4. **Setting up your system.** The settings, your user and the boot loader are put in place.

```term chroot
to start a program with a chosen folder as its `/`. Run with `/mnt` as its root, a program that writes `/etc/hostname` really writes `/mnt/etc/hostname`, on the new disk.
```

The fourth step is a script run in a chroot. From inside it sees only the new system, so the ordinary tools work on it: `useradd` makes your user, `grub-install` puts GRUB on the EFI partition, and dracut builds the initramfs. Just before it, the installer writes `/etc/fstab` with the UUIDs of the two filesystems it made.

At the end the installer unmounts the disk and asks you to take the stick out. Everything it printed went to `/tmp/installer.log` on the live system.

## example
The traces are still on the disk. Start with two lists you read in the lesson on disks, and see them now as the installer's work:

```bash
lsblk -o NAME,FSTYPE,LABEL,UUID,MOUNTPOINTS
cat /etc/fstab
```

```output
NAME        FSTYPE LABEL UUID                                 MOUNTPOINTS
nvme0n1
├─nvme0n1p1 vfat   EFI   45E6-806C                            /boot/efi
└─nvme0n1p2 ext4   void  f3084878-92d9-40f7-9a3c-b4d4243ad0d1 /
UUID=f3084878-92d9-40f7-9a3c-b4d4243ad0d1 / ext4 defaults,noatime 0 1
UUID=45E6-806C /boot/efi vfat defaults,umask=0077 0 2
tmpfs /tmp tmpfs defaults,nosuid,nodev,mode=1777 0 0
```

Step 1 made the two partitions and their filesystems, with the labels `EFI` and `void`. Each new filesystem got a fresh UUID at that moment. The installer asked for both and wrote them into the first two lines of `fstab`; nobody typed them. The third line was added for this PC: `/tmp` is kept in memory. The same UUID stood in the kernel's options in the last lesson, as `root=UUID=...`, written by the same step. Your UUIDs will differ.

Now read the order of the steps from dates. Predict first: which is older, the package `base-system` or the file `/etc/hostname`, and by how much?

```bash
xbps-query -p install-date base-system
xbps-query -p install-date firefox
ls -l /etc/hostname
```

```output
2026-12-19 08:48 UTC
2026-12-19 08:54 UTC
.rw-r--r-- 5 root 19 Dec 12:55 /etc/hostname
```

The base of the system landed first and Firefox six minutes later: that is step 3 working down its list. The surprise is the last line. 12:55 looks like four hours after the packages. It is one minute after. xbps prints its dates in UTC, and `ls` prints this PC's own time, which is four hours ahead. So step 4 wrote the PC's name as soon as the last package was in place. Your dates will differ.

## deeper
During the install there are two trees, and the trick is that one is mounted inside the other:

```picture
 the live system (in memory)              the PC's disk
 /                                        nvme0n1
 ├── usr/local/bin/installer              ├── p1   FAT    EFI
 ├── tmp/installer.log                    └── p2   ext4   void
 └── mnt/  <------------- p2 is mounted here
      ├── boot/efi/  <--- p1 is mounted here
      ├── usr/  etc/  var/ ...   xbps unpacks the packages here
      └── home/you/              made by the script in the chroot
```

Mounting is the idea from the lesson on the file tree: a filesystem appears under a folder. The installer uses it to reach a disk that is not yet a system. After the restart the same ext4 filesystem is mounted at `/` instead, and what was `/mnt/etc` is simply `/etc`.

Three things make the result trustworthy. First, the stick carries no desktop and no packages, only the installer, so every package is the current one from Void's repository. Second, each package is signed, and xbps checks the signature against Void's public key before it unpacks anything. A package changed on the way is refused, whichever server sent it. The installer copies that key into the new system, which is why `update` trusts the same signer. Third, the kernel hold in `/etc/xbps.d` is in place before the first package lands.

The setup script leaves everything in places that an update never overwrites: the system's settings in `/etc` and `/usr/local`, yours in your home. It links the services into `/var/service`, turns on the automatic login, writes the kernel's options into `/etc/default/grub`, and adds your user to the groups that open devices to you. `id` lists them.

Your password is handed to the script once and is never written to the disk as you typed it. What is stored instead is the subject of a later lesson.

The simple story has limits. The disk is not encrypted: anyone who holds it can read it from another system, as the live stick could. And the log lived in the live system's memory. Once you restart, it is gone, so a failed install must be read before the restart: the page that reports a failure offers a command line for that.

## exercise
1. Predict first: which line of `/etc/fstab` would still be right if the disk were moved to another PC as its second disk? Explain from what a UUID is.
2. Find three traces of the setup script: `cat /etc/hostname`, `ls -l /etc/localtime` and `id`. Say what each one shows.
3. Ask xbps when the base of the system was installed: `xbps-query -p install-date base-system`.
4. Change one thing. Plug in a USB stick and run the `lsblk` line again. Predict first: does the stick appear in `/etc/fstab`, and do the two old lines still find their partitions? Eject the stick as you learnt.

```hint
For step 1, ask where the UUID is kept. For step 4: fstab is a file, and nothing rewrote it; who mounted the stick?
```

```answer
1. All three. The two UUID lines name filesystems by a name stored
   inside each filesystem, so they fit wherever the disk sits and
   whatever the kernel calls it. The tmpfs line names no disk.

2. cat /etc/hostname          the PC's name you typed at the installer
   ls -l /etc/localtime       a link to /usr/share/zoneinfo/Asia/Dubai:
                              the time zone
   id                         uid=1000(you) ... groups=1000(you),
                              4(wheel),12(audio),13(video),25(input),
                              993(bluetooth),994(_pipewire),996(_seatd),
                              997(socklog)

   wheel lets you use sudo; audio, video and input open those devices;
   socklog lets you read the logs. The numbers may differ.

3. 2026-12-19 08:48 UTC

   The day and time of the install, in UTC. Yours will differ.

4. lsblk shows a new disk, sda, with its own label and UUID, mounted
   under /run/media/you. It is not in /etc/fstab: that file lists
   what is mounted at every start, and udiskie mounted the stick when
   it was plugged in. The two old lines are untouched and still
   right, because they never named a disk by its place in the list.
```

## quiz
```quiz
q: An installer must create users and install a boot loader for a system that has never started. How can ordinary tools such as `useradd` work on a disk that is only mounted at /mnt?
a: They are run in a chroot: started with /mnt as their root folder. To them /mnt/etc is /etc, so they change the new system's files exactly as they would on a running one.
```

```quiz
q: During an install from a live system, the new disk's filesystem is mounted at /mnt. After the restart the same files are found under /. Were they moved?
a: No. A mount only attaches a filesystem at a folder. The files live in the filesystem; during the install it was attached at /mnt, and at start-up the kernel attaches it at /. What was /mnt/etc is now /etc.
```

```quiz
q: This PC's installer downloads every package during the install, from whichever server is fastest. Why can a package altered on the way not end up installed?
a: Every Void package is signed, and xbps checks the signature against Void's public key before unpacking. An altered package fails that check, whatever server sent it.
```

```quiz
q: The USB stick that installs this PC holds no packages; every one is downloaded during the install. Name what that gains and what it costs.
a: The gain: every package is the current one from Void's repository, so the new system needs no update on its first day, and the stick stays small. The cost: the install cannot work without a network connection.
```

```quiz
q: An install from a live USB system stops with an error. Why must its log be read before the PC is restarted?
a: The log is in /tmp of the live system, which is held in memory. A restart empties memory, and nothing was written to the stick.
```

## mistakes
- Leaving the stick in at the restart. The PC may start the live system again. Take it out, then press `Enter`.
- Starting the installer without the network cable. It needs the repository for every package and stops with "there is no internet". Plug the cable in and choose "Try again".
- Choosing the disk in a hurry. Everything on it is erased and nothing can bring it back. The last page starts on "Go back" for that reason.
- Editing `/etc/fstab` to use a device name because it reads more easily. The PC then fails to start on the day the kernel numbers the disks differently. Keep the UUIDs.
- Thinking the install copied a finished picture of a system. It ran the same xbps you use, into another folder, so every later `update` continues from the same records.

## recap
- An installer builds a system from the outside: it makes partitions and filesystems, mounts the new one at a folder, and fills it.
- xbps installs into that folder, and a chroot lets the usual tools set up users, services and GRUB there.
- The installer wrote `/etc/fstab` and the kernel's options with the UUIDs of the filesystems it had just made.
- Every package was fetched fresh and checked against Void's key, and the dates xbps keeps still show the order of the steps.
- Nothing was written until the last question, and the log of the install is gone after the restart.

## next
Next: a short routine that keeps this installed system healthy.
