---
id: volume-and-brightness
title: Volume and brightness
part: system
order: 160
minutes: 20
needs: [the-bar]
---
## idea
Volume and brightness look like twins: two keys each, a level from 0 to 100, the same small pop-up. They are not. The volume is a number inside a program on this PC. The brightness is a setting inside another machine, the monitor. The keys hide that difference, and it explains everything odd about them.

```keys
Super+=          volume up 5 %
Super+-          volume down 5 %
Super+0          mute, or unmute
Super+Shift+=    brightness up 5 %
Super+Shift+-    brightness down 5 %
```

Hold a level key and it repeats. Each press shows a pop-up low on the screen for about a second: an icon, a line that fills with the level, and the level as a number, like `40%`. The bar does not show these levels; the pop-up appears when they change.

```term level pop-up
the small box that shows the new volume or brightness for a moment after a key
```

All five keys run one small script, `~/.local/bin/level`. For volume it speaks to PipeWire.

```term PipeWire
the program all sound on this PC passes through, on its way from the programs that play it to the speakers or headphones
```

PipeWire keeps a volume for the output in use and applies it to every sound that leaves. The script changes that number with the command `wpctl`, and the sound changes at once. The top is 100 %.

For brightness there is no such program, because the light is made inside the monitor. The script sends the monitor a short message over the video cable, with the program ddcutil.

```term DDC/CI
a way for a PC to read and set a monitor's own settings, such as brightness, by short messages over the video cable
```

The monitor's own backlight changes, the same as its buttons would do. A message takes time, and the monitor is slow to follow, so the picture may need up to a second to catch up with the pop-up.

## example
Read both levels from a terminal, the way the script does:

```bash
wpctl get-volume @DEFAULT_AUDIO_SINK@
ddcutil --brief getvcp 10
```

```output
Volume: 0.45
VCP 10 C 55 100
```

Your numbers will differ. The first line says the volume is 0.45 of the full level: 45 %. `@DEFAULT_AUDIO_SINK@` means the output in use now. In the second line, `10` is the monitor's code for brightness, `55` is the level now, and `100` is the highest it can be.

Press `Super+=` once and run the first command again: the number is 0.05 higher. One press is one step of 5 %.

Now the case that surprises. Press `Super+0` and read the volume again. With the numbers above, it prints `Volume: 0.50 [MUTED]`. The number did not go to 0. Mute is a separate switch beside the volume, not a volume of nothing.

So predict this before you try it: still muted, press `Super+=` once. The pop-up shows the muted icon at 55 %, and you hear nothing. The key changed the number; nobody touched the switch. Press `Super+0` again and the sound is back, at 55 %.

## deeper
The two paths, side by side:

```picture
 Super+=  -->  Sway  -->  level  -->  wpctl  -->  PipeWire
                                                  volume 0.45 -> 0.50
                                                  (a number in a program)

 Super+Shift+=  -->  Sway  -->  level  -->  ddcutil
                                               |
                                           /dev/i2c-N   a line in the cable
                                               |
                                           the monitor's own small
                                           computer: brightness 55 -> 60
```

Sway receives every key first. It finds the chord in its settings and starts the script. From there the paths part.

The volume path stays inside the PC, so it is quick and the answer can be trusted: after the change, the script asks PipeWire for the level and shows what PipeWire says.

The brightness path leaves the PC. Besides the picture, the cable carries a slow line for short messages. The system shows that line as a file, `/dev/i2c-` and a number. Such a file belongs to the administrator; a rule in `/etc/udev/rules.d/60-i2c-display.rules` opens it to the group `video`, and your user is in that group. That is why ddcutil works without a password.

Asking the monitor takes about a tenth of a second on this PC, far too long to do on every repeat of a held key. So the script keeps the last known brightness in a small file in memory. A press changes that remembered number and shows the pop-up at once. Then one copy of the script sends the newest number to the monitor, and other presses do not queue behind it. The remembered number is trusted for one minute; after that the script asks the monitor again.

This is where the simple story ends. The brightness pop-up shows what was asked for, not what the monitor did. For up to a minute it knows nothing of a change made with the monitor's own buttons.

The pop-up itself is a picture drawn in advance: one for every step of 5, kept in `~/.cache/levels`. The script shows the nearest one. If a program set the volume to 42 %, the next key makes it 47 %, and the pop-up says 45 %.

## exercise
1. Read the volume. Press `Super+0`. Predict what the read prints now, then run it. Unmute.
2. Press a brightness key once. Then print the remembered number with `cat $XDG_RUNTIME_DIR/level/brightness`, ask the monitor with `ddcutil --brief getvcp 10`, and compare the two.
3. Predict first, then do these three things within one minute: press `Super+Shift+-` once; set the brightness directly, as the monitor's own buttons would, with `ddcutil setvcp 10 30`; press `Super+Shift+=` once. What does the last pop-up show, and what does the monitor do?
4. Change one thing: set 30 again, then remove the remembered number with `rm $XDG_RUNTIME_DIR/level/brightness` (`rm` removes a file), and press `Super+Shift+=`. What does the pop-up show now?

```hint
$XDG_RUNTIME_DIR is replaced by the shell with the name of a folder kept in memory for your login. For step 3, ask which number the script adds 5 to: the one it remembers, or the one in the monitor?
```

```answer
1. wpctl get-volume @DEFAULT_AUDIO_SINK@
   prints the same number as before, with [MUTED] after it, such as
   Volume: 0.45 [MUTED]
   Mute is a switch beside the volume. Super+0 again unmutes.

2. Both show the same number, such as 60 and VCP 10 C 60 100. The
   file holds what the script last asked for, and the monitor
   followed.

3. Say the level was 60. The first key makes it 55. The last pop-up
   shows 60%, and the monitor jumps from 30 to 60. The script never
   learned about the 30: it added 5 to the number it remembers, and
   it trusts that number for a minute after each key.

4. 35%. With no remembered number, the script asks the monitor
   first, reads 30, adds 5 and sends 35.
```

## quiz
```quiz
q: On this PC a volume key acts at once, but after a brightness key the monitor may take up to a second. What is the difference between the two?
a: The volume is a number inside PipeWire, a program on the PC, so changing it is immediate. The brightness is a setting inside the monitor: the PC sends a message over the video cable, and the monitor is slow to answer and to follow.
```

```quiz
q: The sound is muted with Super+0, and then Super+= is pressed once. After unmuting, how loud is it compared with before, and why?
a: 5 % louder. Mute is a separate switch beside the volume. The volume key changed the number while the switch stayed on, so nothing was heard until the unmute.
```

```quiz
q: You change the brightness with the monitor's own buttons and then press Super+Shift+= right away. The pop-up shows a number that does not fit. Why?
a: The script keeps the last brightness it knows in a small file and trusts it for a minute, so that a key never waits for the slow monitor. It added 5 to that remembered number, not to the one you set by hand.
```

```quiz
q: The program ddcutil talks to the monitor through a file such as /dev/i2c-5. Why can your user run it without a password on this PC?
a: A rule gives the files of the monitor's message line to the group `video`, and your user is a member of that group. Without the rule only the administrator could open them.
```

```quiz
q: A program has set the volume to 42 %. You press Super+= once. What is the volume now, and what does the pop-up show?
a: The volume is 47 %: a press adds 5. The pop-up shows 45 %, because it is one of the pictures drawn in advance for each step of 5, and the script shows the nearest.
```

## mistakes
- Pressing a brightness key again because the screen did not change at once. The pop-up is immediate, the monitor is not. Wait a second before you judge.
- Changing brightness with the monitor's buttons, then trusting the pop-up. For a minute the keys count from the remembered number. After that the script reads the monitor again.
- Turning a quiet song up past 100 % and hearing nothing louder. 100 % is the top on purpose: the script tells `wpctl` never to go higher. Turn up the speakers.
- Turning the volume up while muted and wondering why it stays silent. The number moved, the switch did not. Press `Super+0`.
- Getting no pop-up and no change from the brightness keys. The monitor did not answer. Run `ddcutil detect`; if it lists no monitor, turn on DDC/CI in the monitor's own menu.

## recap
- Volume is a number inside PipeWire; the keys change it with `wpctl`, at once, up to 100 %.
- Mute is a separate switch: the volume number stays while the sound is off.
- Brightness lives in the monitor; the keys send it a message over the cable with ddcutil, and the monitor follows slowly.
- The script remembers the brightness for a minute so a key never waits, which means the pop-up shows what was asked, not what the monitor did.

## next
Next, the look of the desktop: where its colours and fonts are written down, and how the picture behind your windows gets there.
