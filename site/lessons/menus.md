---
id: menus
title: Menus for power, keys and time
part: system
order: 90
minutes: 12
needs: [launcher]
---

## idea
Every menu on this PC is drawn by rofi, the same program as the launcher. Each is a square box with a short list. The chosen row has green text. `Up` and `Down` move, `Enter` does the chosen row, and `Esc` closes the menu without doing anything. Typing narrows only the launcher and the key list; in the other menus it picks nothing.

Four menus are worth knowing now:

- **Power**, `Super+Shift+E`: Lock, Sleep, Restart, Power off. The first row is chosen when it opens, so `Enter` right away locks the screen.
- **Keys**, `Super+/`, or Keys in the launcher: every key of the desktop, read from Sway's own settings. Type a word to narrow it. It only shows; `Enter` and `Esc` both close it.
- **Timer**, a click on the clock, or Timer in the launcher: 5, 10, 15, 30 or 60 minutes, or type any number of minutes and press `Enter`. What is left shows beside the clock, and goes when the time is up. While a timer runs, the menu's first row stops it. Start stopwatch starts it, and Stop stopwatch stops it; while it runs, its time shows beside the clock too.
- **Screen sharing**: when a program, such as Firefox in a video call, asks to share your screen, a menu asks which screen. Pick it with `Enter`, or refuse with `Esc`.

The timer also takes a number you type: type `7` and press `Enter` for a 7-minute timer. What you type is never matched to a row, so `3` gives 3 minutes, not 30.

## example
Set a short timer:

```keys
Super+D        the launcher
tim  Enter     the timer menu: 5, 10, 15, 30, 60 min, Start stopwatch
Down  Enter    10 minutes are set; the menu closes
```
```output
10:00, counting down, beside the clock; at the end it goes
```

## exercise
Open the power menu and move the chosen row to Power off without pressing `Enter`. Close it with `Esc`. Then open the key list and find which key opens Bluetooth.

```hint
In the key list, type blue.
```

```answer
Super+Shift+E, then Down three times reaches Power off; Esc closes the menu and nothing happens. In the key list, typing blue leaves the line for Super+Shift+B, which opens bluetui.
```

## quiz
```quiz
q: Which row is chosen when the power menu opens?
a: Lock, the first row.
```
```quiz
q: Where do you find the timer?
a: Click the clock, or start Timer from the launcher.
```
```quiz
q: How do you stop the stopwatch?
a: Open Timer again and pick Stop stopwatch; its time leaves the bar.
```

## mistakes
- Pressing `Enter` in the power menu just to look: the screen locks. Use `Esc` to leave.
- Typing a word in the power menu to find a row: typing does nothing there. Use `Up` and `Down`.
- Choosing Restart or Power off with unsaved work: programs close without asking. Save first.

## next
Next: why every list on this PC works the same way, and the keys they share.
