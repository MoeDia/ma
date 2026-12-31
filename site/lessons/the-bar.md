---
id: the-bar
title: The bar and what it tells you
part: system
order: 60
minutes: 18
needs: [workspaces]
---

## idea
A desktop driven by keys still has things to tell you all the time: which desk you are on, what time it is, whether the screen is being recorded. On this PC all of that stands in one place, the bar: a narrow black rail down the left edge of the screen, framed in green, as tall as the windows beside it.

```term eww
the program that draws the bar and the small panels that open beside it, and keeps each part up to date
```

```term panel
a small framed box that opens beside the bar when you click a part of it, such as the calendar; the same click closes it
```

The bar looks like a window but is not one. It never takes the focus, it is in no desk's tree, and Sway keeps the windows 8 pixels clear of it. Read it from top to bottom.

At the top, under the small word `DESK`, stands the number of each desk in use; the green one is where you are. While resize mode is on, `SIZE` stands under them.

The middle is a ruler of the day: a short tick every 10 minutes and a longer one every hour, midnight at the top and midnight again at the foot, with a faint number at 6, 12 and 18. The time rides on it: the hour in white, the minutes in green, then the seconds and AM or PM, small. It moves down the ruler through the day, so where it stands tells the time of day before you read a digit. Click the time for the timer. While a timer or the stopwatch runs, its time shows under the clock: `↓` counts down, `↑` counts up.

At the foot:

- A red square over a running time, only while the screen is being recorded.
- `USB`, only while a USB drive is plugged in, with a number under it when there are several. Click it to open or eject them.
- The date, stacked as weekday, day and month, like `THU`, `31`, `DEC`. Click it for a calendar.
- The keyboard layout in a small key: `EN` or `ع`. A click switches it, like `Alt+Shift`.

Volume and brightness are not on the bar. Their keys show a small pop-up with the level at the moment you change it.

## example
Ask the bar two things with the mouse:

```keys
click the date    a calendar opens beside it; today is green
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
Esc               the calendar closes; one frame is green again
```

An earlier lesson said that `Esc` is not in Sway's list of bindings, so it goes to whatever has the focus. But a panel never has the focus, and your window did not receive the `Esc` either. The `deeper` section explains how the key found the calendar.

## deeper
Each part of the bar is fed by a small helper, and the helpers work in one of two ways.

Some listen. Sway announces a change of desk or of keyboard layout the moment it happens, and the system announces a drive being plugged in or pulled out. The helpers for the desks, the layout and `USB` wait for those announcements. So these parts change at once, and cost nothing while nothing happens. The time's helper sleeps, and wakes at the start of each second.

Others ask. The date is asked for once a minute, and the recording sign once a second. Asking is simpler, and its price is delay: right after midnight the bar can show yesterday's date for up to a minute.

```picture
 +-------+
 | DESK  |   the desks in use; green is where you are
 |   1   |
 |   2   |
 |       |
 | -     |   the ruler of the day: a tick every 10 minutes,
 | --    |   a longer one each hour, 36 pixels apart;
 | -   6 |   midnight at the top, noon in the middle
 |       |
 |   9   |   the time rides on the ruler:
 |  41   |   hour, minutes, seconds, AM or PM;
 |  07   |   its middle marks the present moment
 |  AM   |
 | ↓4:12 |   a running timer (↓) or stopwatch (↑)
 |       |
 |  USB  |   only while a drive is plugged in
 |  THU  |
 |  31   |   the date; a click opens the calendar
 |  DEC  |
 | [EN]  |   the keyboard layout; a click switches it
 +-------+
```

The ruler is plain arithmetic. An hour is 36 pixels of rail and ten minutes are 6, so the 24 hours take 864 pixels, and noon falls in the middle of the rail. The picture stops being exact at both ends: the time never covers the desks or the foot, so around midnight it halts short of them and stands a little off its true place. A number on the ruler hides while the time passes over it.

The panels use the binding list of an earlier lesson. A panel never takes the focus, so keys still go to your window. To let `Esc` close a panel, one line is added to Sway's list while the panel is open: `Esc` closes what is in front. When the panel closes, the line is taken out again, and `Esc` goes to your programs as before.

## exercise
1. Predict before you look: from the hour it is now, does the time stand above the middle of the rail, at it, or below it? Then look.
2. Click the date. Predict what a click on the `>` beside the year does, then click it. Predict what a click on the month's name does now, then click it.
3. Change one thing: with the calendar open, press `Super+Shift+Q` once. Predict first: does the calendar close, or this lesson's window?
4. Without the mouse: which desk are you on, and which keyboard layout is active? Switch the layout and switch it back.

```hint
Noon is the middle of the rail. Super+Shift+Q closes what is in
front, and an open panel counts as in front. The layout has a key
as well as a click.
```

```answer
1. Before noon the time is above the middle, after noon below it.
   Each hour is 36 pixels, so at 6 in the morning it stands about
   half-way between the top of the ruler and the middle.

2. The > beside the year goes forward twelve months: the same
   month, next year. The month's name goes back to this month of
   this year, with today in green.

3. The calendar closes and the lesson stays. Super+Shift+Q closes
   a menu if one is open, else an open panel, else the focused
   window. A second press would close the lesson's window.

4. The desk is the green number at the top. The layout is the
   small key at the foot: EN or ع. Alt+Shift switches it, and
   Alt+Shift again switches it back.
```

## quiz
```quiz
q: On this PC's bar the time stands a little above the middle of the rail. Is it morning or afternoon, and how can you tell without reading the digits?
a: Morning, shortly before noon. The middle of the bar is a ruler of the day with midnight at the top and noon in the middle, and the time moves down it at 36 pixels an hour.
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
- The bar is a rail on the left edge, read from top to bottom: desks, the time on a ruler of the day, then recording, USB, the date and the layout.
- Where the time stands on the ruler tells the time of day: noon is the middle.
- Parts fed by a listening helper change at once; parts that are asked for can be a little late.
- A click on the time, the date, USB or the layout does something; an open panel closes with the same click, `Esc` or `Super+Shift+Q`.

## next
Next: the launcher, and how it knows which programs this PC has.
