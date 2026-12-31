---
id: sound-pipewire
title: Sound with PipeWire and wiremix
part: system
order: 390
minutes: 22
needs: [volume-and-brightness, terminal-first-steps]
---
## idea
The volume keys run a script, and the script asks something called PipeWire. This lesson is about that something. The problem it solves: a PC has one pair of speakers and many programs that want them. A video in Firefox, a film in mpv, the music player and a game may all make sound in the same second. If each program wrote to the sound card itself, the first would hold it and the rest would be silent.

So no program talks to the sound card. Every program hands its sound to one program in the middle, which mixes all of it and passes the mix on.

```term PipeWire
the program that carries all sound on this PC between the programs that make it and the devices that play it. It also carries screen sharing.
```

```term stream
the sound of one program on its way through PipeWire. A program that plays has one; a program that stops gives it up.
```

```term sink
an end where sound can leave: the speaker socket, the monitor's speakers, a pair of headphones. A microphone is the opposite, a source.
```

```term default sink
the sink that new streams are sent to. The volume keys change the volume of this one.
```

PipeWire only carries. Deciding which stream goes to which sink is the job of a helper that runs beside it, WirePlumber, which also remembers your choices from one day to the next.

Two tools show and change all this. `wpctl` is the command: `wpctl status` lists devices, sinks, sources and streams, each with a number, and marks the defaults with `*`. `wpctl set-default` and a number makes another sink the default. The numbers are handed out anew at every start, so read the list before you use one.

wiremix is the mixer on the screen: `Super+M` opens it in a pop-up, and the same key closes it. The launcher has it as Sound.

```keys
Tab, Shift+Tab   the next tab, the one before
j, k             down and up the list (the arrow keys work too)
l, h             volume up and down by one step (also Right and Left)
m                mute or unmute
d                make the chosen device the default
Enter            a list: send this program's sound to another device
?                all keys
q                quit
```

Its tabs are playback (programs that play), recording (programs that listen), output (sinks), input (sources) and configuration (what each sound card is used for).

## example
Start something that plays: a video in Firefox, or music. Then ask PipeWire what it sees. The answer is long; this is the part under Audio.

```bash
wpctl status
```

```output
Audio
 ├─ Devices:
 │      49. HDA ATI HDMI                        [alsa]
 │      50. HD-Audio Generic                    [alsa]
 │      51. Family 17h/19h HD Audio Controller  [alsa]
 │
 ├─ Sinks:
 │  *   58. Family 17h/19h HD Audio Controller Analog Stereo [vol: 0.45]
 │      61. HDA ATI HDMI Digital Stereo (HDMI 3) [vol: 0.40]
 │
 ├─ Sources:
 │  *   59. Family 17h/19h HD Audio Controller Analog Stereo [vol: 1.00]
 │
 ├─ Filters:
 │
 └─ Streams:
        69. Firefox
             72. output_FR       > ALC897 Analog:playback_FR [init]
             73. output_FL       > ALC897 Analog:playback_FL [init]
```

Your names and numbers differ. Devices are pieces of hardware: here the sound chip on the board and the sound part of the graphics card, which feeds the monitor's cable. Sinks are the ends they offer. The `*` marks the default sink, at 45 % volume. Under Streams stands the one program that plays, Firefox, with two lines: its right and its left channel, each joined by `>` to the same channel of the sink. `[init]` means joined but silent, because this video was paused; while sound runs it reads `[active]`.

Now the case that surprises. Leave the sound running and open the mixer.

```keys
Super+M        wiremix opens on the playback tab; Firefox is in the list
j, k           move to Firefox, if another program is the chosen row
`              the key left of 1: Firefox's volume goes to 0 %
Super+=        the pop-up shows the PC's volume going up; still no sound
0              Firefox's volume is 100 % again: the sound is back
Super+M        the mixer closes
```

The volume keys could not bring the sound back, because there are two volumes in a row. The keys turn the sink's. The mixer's playback tab turns the stream's, one for each program. A sample of sound is multiplied by both, and anything times zero is silence.

## deeper
The road of a sound, from the program to the air:

```picture
 Firefox --stream--(its volume)--+
 mpv -----stream--(its volume)--+--> sink --(its volume)--> driver
 mpd -----stream--(its volume)--+     ^                    in the kernel
                                      |                        |
     WirePlumber joins streams to sinks                   sound card
     and remembers the default                                 |
                                                           speakers
```

Sound in a computer is numbers. For each channel, left and right, 48,000 numbers a second say where the speaker's cone should be. PipeWire does not pass them one at a time. It collects a block, mixes the same block of every stream by adding the numbers, and hands the block on.

```bash
pw-metadata -n settings | rg "clock.rate|clock.quantum'"
```

```output
update: id:0 key:'clock.rate' value:'48000' type:''
update: id:0 key:'clock.quantum' value:'1024' type:''
```

A block of 1024 numbers at 48,000 a second lasts about 21 thousandths of a second. Two things follow. Sound is always that little bit late, which nobody notices in a film. And the blocks must arrive on time, every time: when the PC is so busy that one comes late, you hear a click or a gap. That is what crackling sound under heavy load is.

PipeWire is a process like any other, three of them in fact: `pipewire`, `wireplumber`, and a second `pipewire` that speaks an older sound language for programs written before PipeWire. `ps -e -o pid,comm | rg 'pipewire|wireplumber'` lists them. Programs reach PipeWire through a socket in `/run/user/1000` (1000 is your user's number), the same kind of door that `play` used to steer mpv.

Because all sound passes this one point, it is also the one place to look when all sound stops. PipeWire runs as a service of your own, which means that a supervisor started it when you logged in, and starts it again if it dies. A later lesson is about services; two commands are enough here, and neither needs `sudo`, since the service belongs to you:

```bash
sv status ~/.config/service/pipewire
sv restart ~/.config/service/pipewire
```

The first answers with `run:` and the number of seconds it has been up. The second ends PipeWire and lets it start afresh: every stream is cut for a moment, and programs join again.

A limit of the simple picture: the sink's volume is not the last one. Speakers and monitors have a volume of their own, after the cable, which no key on this PC can see.

## exercise
Sound plays from the speakers. Send it to the other sink, the monitor's cable, and back.

1. Predict first: when you make another sink the default while a video plays, does the running video move, or only programs started afterwards?
2. Do it with `wpctl`: find the number of the other sink and make it the default. Run `wpctl status` again and say what changed in two places.
3. Put it back with wiremix this time.
4. Change one thing: before step 2, note the sink's number. After the next restart of the PC, would you type the same number? Why not?

```hint
The number to use stands in front of the sink's name, in the Sinks part, not the Devices part. In wiremix, sinks are on the output tab, and one key makes the chosen one the default.
```

```answer
1. The running video moves too. Its stream was never tied to one
   sink; it follows the default, and WirePlumber joins it to the new
   one at once. Only a stream you sent somewhere by hand, with Enter
   in wiremix, stays where you put it.

2. wpctl status          read the number of the other sink: 61 above
   wpctl set-default 61
   wpctl status

   The * now stands before sink 61, and the > of both Firefox lines
   points at that sink's channels. If the monitor has no speakers,
   the sound is gone until you switch back.

3. Super+M, Tab until the output tab, j or k to the first sink, then
   d. The mark of the default moves back. q, or Super+M, closes it.

4. No. The numbers are given out as things appear, anew at every
   start, so 61 may be something else tomorrow. Run wpctl status and
   read the number each time. What WirePlumber remembers is the sink
   itself, not its number, so your choice of default survives the
   restart.
```

## quiz
```quiz
q: Firefox and a music player both play sound at the same time on a PC with one sound card. What makes that possible on a system with PipeWire?
a: Neither program writes to the sound card. Each hands its sound to PipeWire as a stream; PipeWire adds the streams together block by block and sends one mix to the sink. Only PipeWire talks to the card.
```

```quiz
q: On this PC the volume pop-up shows 60 %, music is audible, but one program stays silent. Explain with the two volumes on the sound's road, and say where to look.
a: Each program's stream has a volume of its own, before the sink's volume that the keys change. The two are multiplied, so a stream at zero is silent whatever the keys do. Look at the playback tab of wiremix (Super+M) and raise or unmute that program.
```

```quiz
q: Yesterday `wpctl set-default 61` sent sound to the monitor. Today the same line does something else or fails. Why, and what do you do first?
a: The numbers in wpctl are handed out anew each time PipeWire starts and as devices appear, so 61 can name another thing today. Run `wpctl status` and read the sink's current number before using it.
```

```quiz
q: Sound stops in every program at once on this PC. Why does that point at one place, and how do you restart it without sudo?
a: All sound passes through PipeWire, so when everything is silent together, the common point is the suspect. It runs as a service of your own user: `sv restart ~/.config/service/pipewire`. No sudo, because the service belongs to you, not to the system.
```

```quiz
q: PipeWire passes sound on in blocks of 1024 numbers at 48,000 numbers a second. What does that mean for delay, and what do you hear when the PC is too busy to deliver a block in time?
a: A block lasts about 21 thousandths of a second, so sound is always that much behind. A block that comes late leaves a hole in the sound: a click, a crackle or a short gap.
```

```quiz
q: In the output of `wpctl status`, what marks the default sink, and what do the lines under Streams show?
a: A `*` in front of its number marks the default. Under Streams stands each program that is playing now, with one line for each channel and a `>` pointing at the sink it is joined to.
```

## mistakes
- Using a sink's number from memory. Numbers change between starts, and the old number may now belong to a microphone. Read `wpctl status` first.
- Restarting PipeWire with `sudo`. Root looks among the system's services and finds none of that name. It is your service: give `sv` its path under `~/.config/service`.
- Turning one program down in wiremix and forgetting it. The volume keys act on the sink, so they cannot undo it. Check the playback tab when one program is quiet.
- Raising the PC's volume to the top because the monitor's own volume is low. The sink at 100 % cannot repair a quiet speaker; use the buttons on the speaker or monitor.
- Looking for a stream of a program that is paused or closed. A stream exists only while the program holds it; start the sound, then look.

## recap
- Programs never touch the sound card: each sends a stream to PipeWire, which mixes them and feeds a sink.
- WirePlumber joins streams to sinks; new streams go to the default sink, marked `*` in `wpctl status`.
- Two volumes multiply: the stream's, set per program in wiremix, and the sink's, set by the volume keys.
- Sound moves in blocks of about a fiftieth of a second, so a PC that is too busy crackles.
- PipeWire is your own service: `sv restart ~/.config/service/pipewire` brings sound back when all of it stops.

## next
Next: Bluetooth. Headphones without a cable become one more sink, once this PC and the device have agreed on a shared secret.
