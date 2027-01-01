---
id: the-bar
title: The bar and what it tells you
part: system
order: 60
minutes: 20
needs: [workspaces]
---

## idea
A desktop driven by keys still has things to tell you all the time: which desk you are on, what time it is, whether the screen is being recorded. On this PC all of that stands in one place, the bar: a narrow black rail down the left edge of the screen, framed in one colour that is taken from your wallpaper, as tall as the windows beside it.

```term eww
the program that draws the bar and the small panels that open beside it, and keeps each part up to date
```

```term panel
a small framed box that opens beside the bar when you click a part of it, such as the calendar; the same click closes it
```

The bar looks like a window but is not one. It never takes the focus, it is in no desk's tree, and Sway keeps the windows 8 pixels clear of it. It holds three groups, each centred across its 40 pixels: one at the top, one in the very middle, one at the foot. Between them the rail is plain black. Read it from top to bottom.

At the top, under the small word `DESK`, stands the number of each desk in use; the coloured one is where you are. While resize mode is on, `SIZE` stands under them.

In the middle stands the time, and it never moves: the hour in white, the minutes in that colour, then the seconds and AM or PM, small and grey. Its middle is the middle of the screen's height. A thing with a fixed place is read faster than a thing that moves, because the eye goes straight to a place it knows and has nothing to search for. That is also why the desks always start at the top and the date always ends at the foot. Click the time for the timer's menu, which opens beside it. While a timer or the stopwatch runs, its time shows under the clock: `↓` counts down, `↑` counts up. The clock stays where it is.

At the foot:

- A red square over a running time, only while the screen is being recorded.
- `USB`, only while a USB drive is plugged in, with a number under it when there are several. Click it to open or eject them.
- The date, stacked as weekday, day and month, like `THU`, `31`, `DEC`. Click it for a calendar.
- The keyboard layout in a small key: `EN` or `ع`. A click switches it, like `Alt+Shift`.

Volume and brightness are not on the bar. Their keys show a small pop-up with the level at the moment you change it.

## example
Ask the bar two things with the mouse:

```keys
click the date    a calendar opens beside it; today is coloured
click >           the one beside the month's name: next month
click the name    the month's name: back to this month
click the date    the calendar closes
click EN          the small key reads ع: the layout is Arabic
click ع           back to EN
```

Each part of the bar that answers a click runs one small command. The date's click opens a panel. The arrows change which month the panel shows, and the month's name brings it back to today. The click on the layout gives Sway the same order that `Alt+Shift` gives, which is why the two can be mixed freely.

Now the case that surprises. Open the calendar again and close it from the keyboard:

```keys
click the date    the calendar opens; the windows' frames turn grey
Esc               the calendar closes; one frame is coloured again
```

An earlier lesson said that `Esc` is not in Sway's list of bindings, so it goes to whatever has the focus. But a panel never has the focus, and your window did not receive the `Esc` either. The `deeper` section explains how the key found the calendar.

## deeper
Each part of the bar is fed by a small helper, and the helpers work in one of two ways.

Some listen. Sway announces a change of desk or of keyboard layout the moment it happens, and the system announces a drive being plugged in or pulled out. The helpers for the desks, the layout and `USB` wait for those announcements. These parts change at once, and cost nothing while nothing happens. The time's helper sleeps, and wakes at the start of each second to send the time and what a timer and the stopwatch show.

Others ask. The date is asked for once a minute, and the recording sign once a second. Asking is simpler, and its price is delay: right after midnight the bar can show yesterday's date for up to a minute.

```picture
 +-------+
 | DESK  |   the top group: the desks in use;
 |   1   |   coloured: where you are
 |   2   |
 |       |
 |       |   plain black
 |       |
 |   9   |   the middle group: the time, which never
 |  41   |   moves: hour, minutes, seconds, AM or PM;
 |  07   |   its middle is the middle of the screen
 |  AM   |
 | ↓4:12 |   a running timer (↓) or stopwatch (↑)
 |       |
 |       |   plain black
 |       |
 |  USB  |   the foot group: only while a drive is in
 |  THU  |
 |  31   |   the date; a click opens the calendar
 |  DEC  |
 | [EN]  |   the keyboard layout; a click switches it
 +-------+
```

Putting the time in the middle is plain arithmetic. This PC's screen is 1080 pixels tall, its rows counted from 0 at the top. The rail starts at row 8 and its frame is 1 pixel thick, so the inside starts at row 9. The time's four lines make a block 80 pixels tall, placed 491 pixels inside the frame. It starts at row 9 + 491 = 500 and ends at row 580, so its middle is row 540: half of 1080. A running timer is drawn under the block, so the clock does not shift when one starts.

Across the rail the same sum has a catch. The rail is 40 pixels wide, and the frame takes 1 pixel on each side, which leaves 38: an even space. Centring a word splits the space left over into two halves. An odd width in an even space leaves an odd number of pixels, which cannot be halved: one side gets a pixel more. This happens to one sign standing alone, such as the desk number `1` or the hour `9`. So a sign alone is given 1 pixel on its left, and its middle lands on the rail's middle.

The panels use the binding list of an earlier lesson. A panel never takes the focus, so keys still go to your window. To let `Esc` close a panel, one line is added to Sway's list while the panel is open: `Esc` closes what is in front. When the panel closes, the line is taken out again, and `Esc` goes to your programs as before.

## exercise
1. Click the date. Predict what a click on the `>` beside the year does, then click it. Predict what a click on the month's name does now, then click it.
2. Change one thing: with the calendar open, press `Super+Shift+Q` once. Predict first: does the calendar close, or this lesson's window?
3. Without the mouse: which desk are you on, and which keyboard layout is active? Switch the layout and switch it back.
4. Open a terminal with `Super+Enter`. The line `eww get clock` asks eww what the time's helper sent last. Predict: how many values does it print, and which are empty now? Type it, press `Enter`, and compare the answer with the rail. Do the same with `eww get desks`.
5. Change one thing: click the time and choose `Start stopwatch`. Predict which value of `eww get clock` is no longer empty, then run it again. Click the time and choose `Stop stopwatch`, then close the terminal with `Super+Shift+Q`.

```hint
Super+Shift+Q closes what is in front, and an open panel counts
as in front. The layout has a key as well as a click. The time's
helper sends six values each second; two of them belong to the
timer and the stopwatch.
```

```answer
1. The > beside the year goes forward twelve months: the same
   month, next year. The month's name goes back to this month of
   this year, with today in colour.

2. The calendar closes and the lesson stays. Super+Shift+Q closes
   a menu if one is open, else an open panel, else the focused
   window. A second press would close the lesson's window.

3. The desk is the coloured number at the top. The layout is the
   small key at the foot: EN or ع. Alt+Shift switches it, and
   Alt+Shift again switches it back.

4. Six values, each a name and what it holds. The time and the
   desks differ from PC to PC and from moment to moment:

   {"h":"9","m":"26","s":"39","p":"PM","down":"","up":""}
   {"mode":"","desks":[{"n":"1","c":"focused"},{"n":"2","c":""}]}

   h, m, s and p are the four lines of the time on the rail.
   down and up are empty: no timer and no stopwatch runs, so
   nothing is drawn under the clock. The desks line names each
   desk in use and marks the one you are on, the coloured one.
   mode is empty because resize mode is off.

5. up fills, and counts on each second:

   {"h":"9","m":"27","s":"28","p":"PM","down":"","up":"↑0:07"}

   The same ↑0:07 stands under the clock, and the clock has not
   moved. The helper sends the whole line again every second,
   and eww draws what the line says. After Stop stopwatch, up
   is empty again and the line under the clock is gone.
```

## quiz
```quiz
q: This PC's screen is 1080 pixels tall. The bar on its left edge starts at row 8 and has a frame 1 pixel thick. The time is a block 80 pixels tall, placed 491 pixels inside the frame. On which row of the screen is the middle of the time, and why was that row chosen?
a: Row 540. The inside starts at row 9, so the block starts at 9 + 491 = 500, and half of 80 further is 540: half of the screen's height. The time never moves from there, so the eye finds it without searching.
```

```quiz
q: On this PC, Esc closes the calendar beside the bar, although the calendar never takes the focus. How does the key reach it?
a: While a panel is open, one binding is added to Sway's list: Esc closes what is in front. Sway finds Esc in the list and acts on it. When the panel closes, the binding is removed and Esc goes to programs again.
```

```quiz
q: On this PC's bar the desk numbers change at the instant you switch desks, but the date can be up to a minute late after midnight. What is the difference between the two parts?
a: The desks' helper listens: Sway announces each change and the bar is told at once. The date is asked for once a minute, so a change can wait up to a minute to be noticed.
```

```quiz
q: On this PC a window fills the screen after Super+F, and the bar is no longer visible. Has the bar stopped working?
a: No. A window that fills the screen covers everything, the bar included. The bar is still running behind it and is there again when Super+F is pressed a second time.
```

```quiz
q: This PC's bar shows no volume level. Where do you see the volume, and when?
a: In a small pop-up that the volume keys show at the moment the level changes. The bar holds what is true all the time or needs watching; a level matters only while you change it.
```

```quiz
q: A red square with a running time appears near the foot of this PC's bar. What is happening?
a: The screen is being recorded. Red means live or wrong on this desktop, and the time is how long the recording has run.
```

## mistakes
- Looking for a tray of small icons. There is none: each thing worth showing has its own part of the bar, and everything else has a key.
- Resting the pointer on the date and waiting for something to appear. Nothing opens on its own. Click the date.
- Looking for the volume or the brightness on the bar. They are not there. Press `Super+-` or `Super+=` and the pop-up shows the level.
- Trying to move the focus onto the bar with `Super+H`. The bar is not a window and takes no focus. Its parts answer the mouse, and the same things have keys.
- Reading the small `↓` or `↑` line under the clock as the time of day. It is what is left of a timer, or the stopwatch's count.

## recap
- The bar is a rail on the left edge with three groups, each centred across it: the desks at the top, the time in the middle, and at the foot recording, USB, the date and the layout.
- The time never moves: its middle is the middle of the screen's height, and a timer or the stopwatch shows under it without shifting it. A fixed place is read faster than a moving one.
- Parts fed by a listening helper change at once; parts that are asked for can be a little late.
- A click on the time, the date, USB or the layout does something; an open panel closes with the same click, `Esc` or `Super+Shift+Q`.

## next
Next: the launcher, and how it knows which programs this PC has.
