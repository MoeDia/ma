---
id: menus
title: Menus for power, keys and time
part: system
order: 90
minutes: 18
needs: [launcher]
---

## idea
The launcher starts programs. Some things you ask of the desktop are not programs to start but choices to make: sleep or restart, how many minutes, which screen to share. For those there are menus. rofi draws them all, so each is a framed box with a short list, and the chosen row is in the accent colour. `Up` and `Down` move, `Enter` does the chosen row, and `Esc` closes the menu and does nothing.

Four menus are worth knowing now:

- **Power**, `Super+Shift+E`: Lock, Sleep, Restart, Power off. The first row is chosen when it opens, so `Enter` at once locks the screen.
- **Keys**, `Super+/`, or Keys in the launcher: every key of the desktop, under headings. Type a word to narrow it. It only shows: `Enter` and `Esc` both close it.
- **Timer**, a click on the clock, or Timer in the launcher: 5, 10, 15, 30 or 60 minutes, and the stopwatch.
- **Screen sharing**: it opens by itself when a program, such as Firefox in a video call, asks to share your screen. Pick the screen with `Enter`, or refuse with `Esc`.

```term timer
counts down from a number of minutes to zero; what is left shows under the clock, after a ↓
```

```term stopwatch
counts up from zero until you stop it; its time shows under the clock, after a ↑
```

The menus differ in what typing does, and each choice has a reason. In the launcher and the key list, typing narrows a long list. In the power menu typing does nothing at all: the rows answer only to the arrows, so a stray key can never choose Power off. In the timer the rows stay as they are while you type, and a typed number is taken as minutes: type `7` and press `Enter` for a 7-minute timer.

While a timer runs, the menu's first row is Stop timer. The last row starts the stopwatch, or stops it while it runs. Neither makes a sound or shows a notice at the end: the timer's line leaves the bar when the time is up.

## example
Set a timer and stop it again:

```keys
Super+D            the launcher opens
tim                one row shows: Timer
Enter              the timer menu opens beside the clock
Down               the coloured row moves from 5 min to 10 min
Enter              the menu closes; ↓10:00 shows under the clock
click the clock    the menu opens; its first row is now Stop timer
Enter              the menu closes; the ↓ line is gone
```

The menu opened beside the clock both times, whether the launcher or a click asked for it. The first `Enter` took the coloured row, 10 min. While the timer ran, the menu had one row more, on top, and because the first row is the chosen one when a menu opens, `Enter` alone stopped the timer.

Now the case that surprises. Open the menu and type a number:

```keys
click the clock    the timer menu opens; 5 min is coloured
3                  a 3 shows in the line; every row is still there
Enter              ↓3:00 shows under the clock
```

In the launcher, typing `3` would have narrowed the list to the rows that hold a 3, and `Enter` would have taken `30 min`. Here the rows did not narrow, and the timer runs for 3 minutes. In this menu what you type is never matched against the rows. It is read as a number of minutes, and it wins over the coloured row. Stop the timer as before.

## deeper
The timer looks like a program that counts down. No program counts.

When you choose 10 minutes, the menu writes down one thing and ends: the moment at which the timer is over. The clock on the bar wakes every second in any case, to show the time. Each time, it also looks for that note. If the note is there, the clock subtracts the present moment from it and shows the difference.

```picture
 the timer menu                    the clock on the bar
 "10 min", Enter                   (wakes every second)
        |                                   |
        v                                   v
 writes one note:                  reads the note:
 "over at 2:32:05 PM"  --------->  2:32:05 PM - now = 9:59
 and ends                          shows  ↓9:59
```

From that one fact you can predict what the timer does in cases this lesson has not shown. It costs nothing while it runs, because nothing runs. It does not care which windows are open, or whether any are. A new timer replaces the old one, because there is one note. And time asleep counts: set 30 minutes, let the PC sleep for 40, and on waking the clock finds a moment that has passed, and shows nothing. The note is kept in memory, not on the disk, so a restart or a power off clears it.

The stopwatch is the same idea turned round. Its note holds the moment it was started, and the clock shows the present moment minus that one.

This is the pattern of the key list and of the launcher's list once more: one small true record, read by whatever needs it, at the moment it is needed.

The screen sharing menu shows who is in charge of the screen. Firefox cannot take your screen for a call. It asks the desktop, and the desktop asks you, with a menu that Firefox does not draw and cannot answer. `Esc` there is a refusal that the program has to accept.

## exercise
1. Open the power menu with `Super+Shift+E`. Predict first: which row is coloured? Press the keys `p` and `r`, and predict what they do. Move to Power off with `Down`, but do not press `Enter`. Press `Esc`.
2. Open the key list and find the key that opens Bluetooth.
3. Click the clock, type `2` and press `Enter`. Then open the menu again and start the stopwatch. Predict first: what stands under the clock now?
4. Change one thing: open the menu, type `0` and press `Enter`. Predict what happens. Then stop the timer and the stopwatch.

```hint
In the key list, type blue. The timer reads what you type as
minutes, from 1 upwards. Start stopwatch is the last row; Up
from the first row goes round to it.
```

```answer
1. Lock is coloured: the first row is always the chosen one. The
   letters do nothing, because this menu answers only to the
   arrows. Down three times reaches Power off. Esc closes the
   menu and nothing happens.

2. Super+/, then type blue. One row is left:

   Super+Shift+B   bluetooth

   Esc closes the list.

3. A 2-minute timer, then the stopwatch. Under the clock stand
   two lines, such as

   ↓1:41
   ↑0:07

   The numbers differ with how fast you were.

4. Nothing changes: 0 is not a number of minutes, so the menu
   closes and the timer goes on. To stop both: click the clock
   and press Enter on Stop timer, the first row; click it again,
   move to Stop stopwatch, the last row, and press Enter.
```

## quiz
```quiz
q: In this PC's power menu typing a letter does nothing, while in the launcher typing narrows the list. Why was the power menu made to ignore typing?
a: Its rows end the session or turn the PC off. If typing could choose a row, a stray key followed by Enter could pick Power off. With the arrows alone, a row is only ever chosen on purpose.
```

```quiz
q: On this PC a 30-minute timer is set, and then the PC sleeps for 40 minutes. What does the bar show after waking, and why?
a: No timer line. The timer is one stored moment at which it is over, and the clock shows that moment minus the present. After 40 minutes the moment has passed, so there is nothing left to show.
```

```quiz
q: In this PC's timer menu you type 3 and press Enter while the row `30 min` is on the screen. How long does the timer run, and why?
a: Three minutes. In the timer menu typing is never matched against the rows; it is read as a number of minutes and wins over the chosen row.
```

```quiz
q: This PC's timer shows what is left under the clock, second by second, yet no program is counting down. How is that possible?
a: The menu stores the moment the timer ends. The clock, which wakes every second anyway, subtracts the present moment from the stored one and shows the difference.
```

```quiz
q: A video call in Firefox asks to share this PC's screen, and a menu appears. What happens if you press Esc, and who drew the menu?
a: Nothing is shared. The desktop drew the menu, not Firefox: a program must ask the desktop for the screen, and the desktop asks you. Esc is a refusal.
```

```quiz
q: Which row is chosen when this PC's power menu opens, and what does Enter do at that moment?
a: Lock, the first row, so Enter locks the screen. The mildest choice is first, and Power off is last.
```

## mistakes
- Pressing `Enter` in the power menu to see what happens. The first row is Lock, so the screen locks. Leave with `Esc`.
- Typing a word in the power menu to find a row. Typing does nothing there, by design. Use `Up` and `Down`.
- Waiting for a sound when the timer ends. There is none, and no notice: its line leaves the bar. Glance at the bar, or keep the timer for things where a glance is enough.
- Setting a second timer and expecting two. There is one stored moment, so the new timer replaces the old. The stopwatch is separate and can run beside it.
- Choosing Restart or Power off with unsaved work. Programs are closed without asking. Save first.

## recap
- A menu is a short list drawn by rofi: arrows move, `Enter` does the coloured row, `Esc` leaves.
- The power menu answers only to the arrows, so no stray key can choose a row.
- The timer menu reads a typed number as minutes; the rows are 5, 10, 15, 30 and 60 minutes and the stopwatch.
- A timer is one stored moment that the clock subtracts from: nothing runs, sleep counts, and a restart clears it.
- A program must ask the desktop to share the screen, and the desktop asks you.

## next
Next: what all the menus have in common, and the one small rule set that makes them close and replace each other in the same way.
