---
id: launcher
title: One key to any program
part: system
order: 70
minutes: 10
needs: [six-keys]
---

## idea
The launcher is the quickest way to start anything. Press `Super+D`. A small box opens in the middle of the screen: one empty line, waiting for you to type.

```term rofi
the program that draws the launcher and every other menu on this PC
```

Type part of a name. The programs it may mean show below, the likeliest first. `Enter` starts the row that is chosen; its text is green. `Down` and `Up` choose another row. `Esc` closes the launcher without starting anything.

```term match
a list entry whose name holds the letters you typed
```

Besides the installed programs, a few small tools of this PC live in the launcher too:

- **Learn**: this course.
- **Wallpapers**: pick the picture behind your windows.
- **Timer**: a timer or a stopwatch.
- **Keys**: every key, the same list as `Super+/`.
- **Read text**: copy the text in a part of the screen.

Each program shows by its name, centred in the box. When nothing matches what you typed, `Enter` works it out as a sum instead: the next lesson.

The box also keeps notes. Type `n:` and the note, such as `n:call the bank at 9`, and press `Enter`. The note is added to the end of `notes.md` in your home folder, below a line of dashes that parts it from the note before, and the box closes. Open the file in any text editor to read them all.

## example
Start Firefox in four key presses:

```keys
Super+D        the launcher opens
fir            the list narrows to Firefox
Enter          Firefox opens
```
```output
a Firefox window on the current desk
```

## exercise
Open the launcher and type `t`. Count the rows. Then add letters one by one until only Timer is left. How many letters did you need? Press `Esc` instead of `Enter`.

```hint
Every name that holds the letters stays in the list, not only names that start with them.
```

```answer
After t many rows stay, because many names hold a t. ti is usually enough to put Timer on top. Esc closes the launcher and starts nothing.
```

## quiz
```quiz
q: Which chord opens the launcher?
a: Super+D
```
```quiz
q: How do you close the launcher without starting anything?
a: Press Esc.
```
```quiz
q: Which launcher entry opens this course?
a: Learn
```
```quiz
q: What do you type in the launcher to keep a note?
a: n: and the note, then Enter. It goes to ~/notes.md.
```

## mistakes
- Typing the whole name: two or three letters usually do. Look at the chosen row, then press `Enter`.
- Pressing `Enter` on a misspelt name: with no match, the box works it out as a sum instead. Delete a letter or two with `Backspace` and check the spelling.

## next
Next: sums, in the same box.
