---
id: lights-and-cooler
title: The lights follow the monitor
part: system
order: 480
minutes: 20
needs: [services-runit, lock-screen]
---
## idea
You know that a device is a file in `/dev`, and that the permission bits on a file decide who may open it. The lights in this PC are devices: the motherboard's lights, the keyboard's, the logo on the graphics card, and the small display on the CPU cooler. The problem is who drives them. Programs that touch hardware often run as root, and root may open everything, the keyboard's keys included. A light is not worth that risk.

First the rule the lights follow. You never set any of it.

- The monitor is on: every light is one steady Void green, and the cooler shows the CPU temperature.
- The monitor is off, or the PC sleeps: everything is dark, at the same moment.

One program does this, `lights`, a service in `/etc/sv/lights`. Three pieces keep it small and safe.

```term daemon
a program that runs in the background and waits for requests. `lights daemon` is the service itself.
```

**A user of its own.** The service's `run` file does a little setup as root, then starts the daemon as `_lights`, a user made only for this service. It cannot log in and is in no other group.

```term udev
the service that makes the files in `/dev` as the kernel finds devices. Rule files in `/etc/udev/rules.d` tell it which owner, group and bits each file gets.
```

**Four device files.** One rule file gives the group `_lights` the four lighting devices and nothing more. The part of the keyboard that carries your key presses stays root's.

```term socket file
a file through which running programs on the same PC talk. One program waits at it; others connect, send a message and read the answer. It has an owner, a group and bits like any file.
```

**A socket for orders.** The daemon waits at `/run/lights/sock`. `lights on`, `lights off` and `lights status` are the same program run as you: it sends one word through the socket, waits, and prints the answer. Only members of the group `wheel` may open the socket.

You rarely send those words yourself. The lock script does: after 8 seconds with no key it turns the monitor off and runs `lights off`, and a key runs `lights on`. For sleep, `zzz` runs the scripts in `/etc/zzz.d`: one sends `lights sleep` before, another `lights wake` after.

## example
Look at the three pieces. `ps -C lights` lists the processes named `lights`, and `-o` chooses the columns.

```bash
ps -o user,pid,ppid,args -C lights
ls -lg /dev/hidraw*
ls -lg /run/lights
```

```output
USER       PID  PPID COMMAND
_lights    753   723 /usr/local/bin/lights daemon
crw------- 237,0 root root    22 Dec 11:55 /dev/hidraw0
crw-rw---- 237,1 root _lights 22 Dec 11:55 /dev/hidraw1
crw------- 237,2 root root    22 Dec 11:55 /dev/hidraw2
crw------- 237,3 root root    22 Dec 11:55 /dev/hidraw3
crw------- 237,4 root root    22 Dec 11:55 /dev/hidraw4
crw-rw---- 237,5 root _lights 22 Dec 11:55 /dev/hidraw5
crw------- 237,6 root root    22 Dec 11:55 /dev/hidraw6
crw-rw---- 237,7 root _lights 22 Dec 11:55 /dev/hidraw7
crw------- 237,8 root root    22 Dec 11:55 /dev/hidraw8
srwxrwx--- - _lights wheel 22 Dec 11:55 sock
```

The daemon runs as `_lights`. The `hidraw` files are the raw channels of USB keyboards, mice and the like. The first letter `c` marks a device file. Three of them have the group `_lights` and `rw` for that group; the rest are `rw` for root alone. (The fourth lighting device, the card's logo, is a file of another kind, `/dev/i2c-` and a number.) The last line starts with `s`, a socket, open to its owner and to `wheel`. Your PIDs, dates and the numbers after `hidraw` will differ.

Here is the surprise in that list. The keyboard is one thing on the desk but more than one file in `/dev`: one file carries the keys you press, another its lights. Only the second has the group `_lights`. If the lights program had a fault, the kernel would still refuse it your key presses, because the refusal is in the file's bits and not in the program's good behaviour.

Now ask the service what it sees:

```bash
lights status
```

```output
lights on
motherboard ok
keyboard ok
card ok
display ok
temperature 41
```

The first line is what the lights should show now. Each device says `ok`, `missing` (its file was not found) or `failed` (found, but it did not take the last change). The last line is the CPU temperature in degrees Celsius, as sent to the cooler.

## deeper
The daemon never watches the monitor. It is told, by the same script that turns the monitor off. Here is what the lock script arranges after `Super+Escape`, if no key is touched:

```picture
 0 s            5 s                     8 s
  |--------------|-----------------------|----------------->
  locked         lights soon             monitor off
                 the cooler display      lights off
                 is sent no more         everything is dark
                 temperatures            together
```

The cooler display has no off switch. It goes dark by itself 3 seconds after the last temperature it was sent. So `lights soon` stops the temperatures at 5 seconds, and the display goes dark at 8, with the rest. A key at 6 seconds runs `lights on`: the temperature is back before the display ever went dark.

Being told has a limit. If something else turns the monitor off, such as the button on the monitor itself, nobody tells the daemon and the lights stay lit.

The temperature comes from the kernel, through a file. A driver named `k10temp` reads the processor's sensor and shows it in the virtual filesystem `/sys`, as a number in thousandths of a degree. The daemon reads that file once a second, smooths the jumps, and sends the display a fresh number five times a second.

Every request waits for the daemon's answer, and the daemon answers only after the devices took the change. That is why `lights status` can say `failed` for one device.

Two moments show the service is an ordinary one. When runit stops it, at shutdown or with `sv down`, it gets the TERM signal, turns everything dark, and ends. And before it starts, in the first seconds after power-on, each device shows whatever effect it has stored in itself, because `lights` never writes into a device's own memory. A burst of other colours at power-on is not a fault.

## exercise
1. Predict first: which user runs `lights daemon`, and which program is its parent? Run the `ps` line from the example, then `ps -o user,pid,args -p` with the number from the PPID column.
2. Run `grep . /sys/class/hwmon/hwmon*/name` to find the folder whose name is `k10temp`, then `cat` the file `temp1_input` in that folder. Predict from that number what the last line of `lights status` says, then run it.
3. Press `Super+Escape` and count until the screen goes dark. Unlock.
4. Change one thing. Lock again, and press `Shift` at about 6 seconds. Predict first: does the cooler display go dark, and when does the monitor go off now?

```hint
grep . prints every line of each file with the file's name in front. The file holds thousandths of a degree. For step 4, look at the picture: what was sent at 5 seconds, and what does a key send?
```

```answer
1. ps -o user,pid,ppid,args -C lights

   USER       PID  PPID COMMAND
   _lights    753   723 /usr/local/bin/lights daemon

   ps -o user,pid,args -p 723

   USER       PID COMMAND
   root       723 runsv lights

   The daemon is _lights. Its parent is runsv, runit's watcher for
   this one service, which is root: only root may start a process as
   another user.

2. grep . /sys/class/hwmon/hwmon*/name

   /sys/class/hwmon/hwmon3/name:k10temp      (among other lines)

   cat /sys/class/hwmon/hwmon3/temp1_input

   48625

   That is 48.625 degrees. lights status ends with a line close to
   temperature 49: the same reading, rounded and smoothed, so it can
   differ by a degree or two. Your folder's number and the
   temperature will differ.

3. The monitor, the lights and the cooler display go dark together,
   8 seconds after the lock.

4. The display stays lit. At 5 seconds it stopped getting numbers;
   your key at 6 ran lights on, and the numbers came back before its
   3 seconds were over. The key also starts the count again, so the
   monitor goes off 8 seconds after that key.
```

## quiz
```quiz
q: On this PC the lights service runs as the user `_lights`, not as root. What does that protect, and how?
a: If the program has a fault, it can open only what `_lights` may open: four lighting device files. The kernel checks the permission bits at every open, so the keyboard's key file and all your files stay closed to it.
```

```quiz
q: This PC's monitor is switched off with the button on the monitor itself, not by the lock screen. Do the case lights go dark? Why?
a: No. The lights daemon does not watch the monitor. It acts only when it is told through its socket, and only the lock script and the sleep scripts tell it.
```

```quiz
q: Why does the lock script on this PC send `lights soon` 3 seconds before it turns the monitor off?
a: The cooler display cannot be switched off at once. It goes dark 3 seconds after the last temperature it receives, so the temperatures stop 3 seconds early and everything goes dark at the same moment.
```

```quiz
q: A user who is not in the group `wheel` types `lights off`. What happens, and which rule decides it?
a: It fails. The command must open the socket file `/run/lights/sock`, which allows only its owner `_lights` and the group `wheel`. For anyone else the kernel refuses the open, as with any file.
```

```quiz
q: `lights status` prints `keyboard missing`. What does that tell you, and what is a likely cause?
a: The daemon did not find the keyboard's lighting device file, most likely because the keyboard is unplugged. The daemon looks again every two seconds and lights the device when it returns.
```

## mistakes
- Thinking the lights broke when they went dark with a locked screen. That is the rule at work. Press a key.
- Running `lights on` to light the case while the monitor is off. The next lock or wake sets them again, because the monitor's state decides.
- Restarting the service with `sv restart lights` and no `sudo`. It is a system service and answers only to root. Use `sudo sv restart lights`.
- Changing the bits of a file in `/dev` with `chmod` to "fix" a device. udev makes those files anew at every start and every replug, so the change is lost. The rule file is where the bits come from.

## recap
- One rule: monitor on, everything lit and the temperature shown; monitor off or asleep, everything dark together.
- The daemon runs as `_lights`, and udev gives that group four device files and no others, so the kernel itself keeps it away from your keys.
- Orders travel as single words through a socket file that only `wheel` may open; the lock script and the sleep scripts send them.
- The daemon is told about the monitor, it does not watch it: what nobody tells it, it does not know.

## next
Next: the kernel and its drivers, the layer that found those devices and made a file for each of them.
