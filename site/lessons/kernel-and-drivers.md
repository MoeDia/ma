---
id: kernel-and-drivers
title: The kernel and its drivers
part: system
order: 484
minutes: 24
needs: [lights-and-cooler]
---
## idea
In the last lesson a driver turned the processor's sensor into a file, and udev made device files "as the kernel finds devices". This lesson is about that layer.

You know the kernel as the one program that controls the hardware and shares it out. It has four standing jobs: it shares the processor's cores among the processes, hands out memory, keeps the filesystems, and carries the network. Under all four it must talk to the hardware itself.

That last job has a problem of size. There are many thousands of kinds of device, and each speaks its own language. A kernel that held the code for all of them would fill memory with code this PC never uses. A kernel that held code for a few would run on few PCs.

```term driver
the part of the kernel that knows how to talk to one kind of device. It offers the device to the rest of the system in a standard form: a disk as numbered blocks, a sensor as a number in a file.
```

```term module
a piece of the kernel kept as a file on the disk and added to the running kernel only when it is needed. Most drivers are modules. They live in `/lib/modules`, in a folder named after the kernel's version.
```

So the kernel on this PC is a core, one file of about 15 MB in `/boot`, plus about 150 modules chosen from more than 5000 on the disk. The choice is made by the hardware. Every device carries numbers that say who made it and what it is. When the kernel finds a device, udev looks those numbers up in a list built from the modules and loads the one that claims them. Plug in a new kind of device, and its module is loaded at that moment.

```term firmware
a program that runs inside a device, on the device's own small processor. Some devices forget it at power-off, so their driver must hand it over at every start, from a file under `/usr/lib/firmware`.
```

Void packages firmware apart from the kernel. This PC's graphics card cannot start without the files in the package `linux-firmware-amd`.

Five commands look at this layer and change nothing: `uname -r` prints the running kernel's version, `lspci -k` lists the devices on the main board with their drivers, `lsusb` lists the USB devices, `lsmod` lists the loaded modules, and `modinfo` describes one module.

## example
Ask which kernel runs, and which driver serves each device.

```bash
uname -r
lspci -k
```

`lspci -k` prints a block for every device. These three are the ones to find, with the long names cut here:

```output
6.18.68_1
03:00.0 VGA compatible controller: ... [Radeon RX 9060 XT] (rev c0)
        Kernel driver in use: amdgpu
        Kernel modules: amdgpu
04:00.0 Non-Volatile memory controller: ... NVME SSD ... (rev 01)
        Kernel driver in use: nvme
        Kernel modules: nvme
08:00.0 Ethernet controller: ... 2.5GbE Controller (rev 05)
        Kernel driver in use: r8169
        Kernel modules: r8169
```

The graphics card is driven by `amdgpu`, the disk by `nvme`, the wired network by `r8169`. Your version will be a later one. Now list the loaded modules:

```bash
lsmod
```

It prints about 150 lines. Among them:

```output
Module                  Size  Used by
r8169                 139264  0
k10temp                12288  0
amdgpu              15675392  25
```

`Size` is the memory the module takes, in bytes: the graphics driver alone takes about 15 MB.

Now the case that surprises. Look for `nvme` in that list. It is not there, though `lspci` says it is in use. Ask `modinfo` where each driver's file is; `-F filename` prints that one fact.

```bash
modinfo -F filename amdgpu
modinfo -F filename nvme
```

```output
/lib/modules/6.18.68_1/kernel/drivers/gpu/drm/amd/amdgpu/amdgpu.ko.zst
(builtin)
```

The graphics driver is a file, loaded after the kernel started. The disk's driver has no file: it was built into the kernel's core. The reason is an order problem. Modules are files on the disk, so the code that reads the disk cannot be fetched from the disk.

## deeper
Here is the whole layer, with the names from this PC:

```picture
 programs    foot      Firefox      mpd      lights daemon
               |  system calls, and files in /dev /sys /proc
 ---------------------------------------------------------------
 kernel      processes   memory   filesystems   network
             drivers:  nvme (built in)
                       amdgpu  r8169  k10temp ...  (modules,
                       loaded from /lib/modules/6.18.68_1)
 ---------------------------------------------------------------
 hardware    disk    graphics card    network    sensors    USB
                     (runs firmware its driver handed over)
```

How is a module chosen? The kernel shows every device in `/sys`, with its numbers in a file named `modalias`. For the graphics card that file holds `pci:v00001002d00007590...bc03sc00i00`. Each module lists patterns it accepts, and one of `amdgpu`'s is `pci:v00001002d*sv*sd*bc03sc00i00*`. The stars mean what they mean in a shell glob: anything. The pattern fits, so udev loads `amdgpu`. `modinfo -F alias amdgpu` prints all its patterns.

A module is not a process. Once loaded it is part of the kernel, with the kernel's full power: no permission bits stand between it and the hardware. That is why only root may load one, and why this lesson only looks.

Each module is built for exactly one kernel. `modinfo -F vermagic amdgpu` prints `6.18.68_1 ...`, and a kernel refuses a module whose mark differs from its own version. This explains a rule you met with updates. The kernel is loaded from `/boot` into memory once, at the start. An update writes a new kernel file and a new folder of modules, but the old kernel is still the program in memory, and nothing can swap it while it runs everything else. Only a restart loads the new one. Until then `update` leaves the running kernel's modules on the disk, because a device you plug in may still need one.

The kernel reports what it does in a list of messages kept in memory. `sudo dmesg` prints that list. On this PC a service also copies every message into `/var/log/socklog/kernel/current`, which you may read without `sudo`. Each message starts with the seconds since the kernel started, in square brackets.

The simple story has a limit. For the graphics card, `amdgpu` is only half of the driver: the half that owns the card. The other half lives in ordinary libraries that programs load, which the next lesson meets.

## exercise
1. Predict first: is the network driver `r8169` a file or built in? Is it marked for the same kernel as `uname -r` prints? Check with `modinfo -F filename r8169` and `modinfo -F vermagic r8169`.
2. Count. `grep -c . FILE` counts the lines of a file. `/proc/modules` has one line for each loaded module, and `modules.dep` in the kernel's folder under `/lib/modules` has one line for each module on the disk. Predict which is larger, and by how much.
3. Run `lsusb` and find the line with the ID `1a2c:4184`. That is the display on the CPU cooler. What does it say it is?
4. Change one thing. Note the count from `/proc/modules`. Plug in a USB stick, wait a few seconds, and predict: is the count the same? Then read the kernel's last messages with `tail -n 12 /var/log/socklog/kernel/current`. Eject the stick as you learnt.

```hint
The folder under /lib/modules has the name uname -r prints. For step 4: has this PC needed a driver for USB sticks since it started?
```

```answer
1. modinfo -F filename r8169

   /lib/modules/6.18.68_1/kernel/drivers/net/ethernet/realtek/r8169.ko.zst

   modinfo -F vermagic r8169

   6.18.68_1 SMP preempt mod_unload

   A file, so a module, built for exactly the running kernel. The
   network is not needed to reach the disk, so it need not be built in.

2. grep -c . /proc/modules

   149

   grep -c . /lib/modules/6.18.68_1/modules.dep

   5585

   About one module in forty is loaded: only those whose devices are
   in this PC. Your numbers will differ a little.

3. Bus 001 Device 004: ID 1a2c:4184 ... USB Gaming Keyboard

   The display says it is a keyboard. The kernel believes what a
   device says about itself and gives it the keyboard driver. A udev
   rule on this PC keeps it away from the desktop's input, because it
   has no keys.

4. The count goes up by a few, if this is the first stick since the
   PC started. The messages show why (dates at the front left out):

   usb 1-4: new high-speed USB device number 5 using xhci_hcd
   usb-storage 1-4:1.0: USB Mass Storage device detected
   usbcore: registered new interface driver usb-storage
   sd 6:0:0:0: [sda] Attached SCSI removable disk

   The kernel found a new device, udev loaded the module usb-storage
   for it, and the stick became the disk sda. A second stick loads
   nothing new: the driver is already in the kernel.
```

## quiz
```quiz
q: Linux has drivers for many thousands of kinds of device. Why does the kernel on one PC not hold them all in memory?
a: Most drivers are modules: files on the disk that are added to the running kernel only when a device that needs them is found. Memory holds only the drivers for the hardware that is really there.
```

```quiz
q: On this PC `lspci -k` says the disk's driver in use is `nvme`, but `lsmod` shows no line for `nvme`. How can both be true?
a: `lsmod` lists only modules that were loaded from files. The `nvme` driver is built into the kernel's core, because the kernel needs it before it can read any file from the disk. `modinfo -F filename nvme` prints `(builtin)`.
```

```quiz
q: On Void, a kernel update has just finished and the PC was not restarted. Which kernel is running, and why can the new one not take over at once?
a: The old one. The kernel is loaded into memory once, when the PC starts, and it is the program that runs everything else, so it cannot be swapped while it runs. The new file on the disk is used at the next start.
```

```quiz
q: A device's driver is loaded, but the device still does not work, and the kernel's messages say a file could not be found. What kind of file is likely missing?
a: Firmware: the program that runs inside the device itself. The driver must hand it to the device at every start from `/usr/lib/firmware`, and the files come in separate packages such as `linux-firmware-amd`.
```

```quiz
q: When a new USB device is plugged in, how does Linux decide which module to load for it?
a: The device carries numbers that say who made it and what kind of thing it is. Every module lists the patterns of numbers it can drive. udev finds the module whose pattern fits and loads it.
```

```quiz
q: Why may only root load a kernel module?
a: A loaded module becomes part of the kernel and has its full power over the hardware and over every process. No permission check applies inside the kernel, so loading one is trusted to root alone.
```

## mistakes
- Expecting a new kernel to run right after `update`. The old one stays in memory. Restart, then `uname -r` shows the new version.
- Removing a firmware package to save space. The driver still loads, but the device has no program to run: for the graphics card that can mean no picture at the next start.
- Reading `lsmod` as the list of all drivers. Built-in drivers are missing from it. `lspci -k` shows the driver in use for each device, built in or not.
- Trusting the name a device prints in `lsusb`. It is only what the device says about itself: on this PC a small display calls itself a keyboard.
- Running `dmesg` without `sudo` and taking the refusal for a fault. Reading the kernel's messages is kept to root here; read `/var/log/socklog/kernel/current` instead.

## recap
- The kernel shares out the processor, the memory, the filesystems and the network, and drives every device through a driver.
- Most drivers are modules: files in `/lib/modules/VERSION`, loaded when a device's numbers fit a module's pattern.
- A few drivers are built into the kernel's core, because the kernel needs them before it can read the disk.
- Firmware runs inside the device; the driver hands it over from `/usr/lib/firmware` at every start.
- The running kernel cannot be replaced while it runs, and modules fit only their own kernel, so a kernel update needs a restart.

## next
Next: how a picture gets from a program to the glass, where the graphics driver's other half and Sway do their work.
