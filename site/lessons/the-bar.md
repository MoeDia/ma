---
id: the-bar
title: The bar and what it tells you
part: system
order: 60
minutes: 10
needs: [workspaces]
---

## idea
The bar is a narrow black rail down the left edge of the screen, framed in green and as tall as the windows beside it. It is drawn by a program called eww. It looks like a window but is not one: it never takes the focus, and it is always there. Read it from top to bottom; each word stands in the middle of the rail, and longer ones are stacked a line at a time.

```term eww
the program that draws the bar and its small panels, and keeps each part up to date
```

At the top, under the small word DESK, the number of each desk in use, one under another; the green one is the desk you are on. Click a number to go there.

The middle of the rail is a ruler of the day: a short grey tick every 10 minutes and a longer one every hour, from midnight at the top to midnight at the foot, with a faint number at 6, 12 and 18. The time rides on it, 12-hour, stacked: the hour in white, the minutes in green, then the seconds and AM or PM small, and moves slowly down through the day: in the morning it stands high, at noon in the middle, at night near the foot. Click it for the timer, which opens beside it; while a timer or the stopwatch runs, its time shows under the clock: `↓` for the timer, counting down, `↑` for the stopwatch, counting up. Click again and the menu closes.

At the foot:

- A red square over a running time, only while the screen is being recorded.
- `USB`, only while a USB drive is plugged in (with a number under it when there are more). Click it to open or eject them.
- The date, stacked as weekday, day and month, like `WED`, `16`, `DEC`, the day large. Click it and a month calendar appears beside it, today in green; click again and it goes.
- The keyboard layout you are typing in, last, in a small key: `EN` or `ع`. A click switches, like `Alt+Shift`.

There is no tray of icons. Volume and brightness are not on the bar either: their keys show a small pop-up with the level when you change them. Each thing you need has a part of the bar or a key.

## example
Ask the bar two things with the mouse:

```keys
click the date        a calendar of this month appears; today is green
click it again        the calendar goes
click EN              the layout switches: ع shows instead
click ع               back to EN
```
```output
the bar answers the mouse without opening a window
```

## exercise
Without the mouse: find which desk you are on, which keyboard layout is active, and switch the layout and back.

```hint
The green number marks the desk. The layout key is `Alt+Shift`.
```

```answer
The desk is the green number at the top. The layout is the last word at the foot: EN or ع. Alt+Shift switches it, and Alt+Shift again brings it back.
```

## quiz
```quiz
q: Where do you look to see today's date in a calendar?
a: Click the date near the foot of the bar.
```
```quiz
q: The time stands a little above the middle of the rail. Is it morning or afternoon?
a: Morning: noon is the middle, and the time moves down the rail through the day.
```
```quiz
q: Where do you see the volume?
a: Not on the bar: change it with its keys and a small pop-up shows the level, like 40%.
```
```quiz
q: A red square with a time appears near the foot of the bar. What is happening?
a: The screen is being recorded.
```

## mistakes
- Looking for a tray of small icons: there is none. Each program has a part of the bar or a key.
- Resting the mouse on the date and waiting: nothing shows. Click it.
- Looking for the volume on the bar: there is none. Press `Super+-` or `Super+=` and its pop-up shows the level.

## next
Next: the launcher, the quickest way to start any program.
