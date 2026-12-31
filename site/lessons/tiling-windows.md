---
id: tiling-windows
title: Windows share the screen
part: system
order: 40
minutes: 20
needs: [six-keys]
---

## idea
On many desktops a second window opens on top of the first, and you then drag and resize by hand to see both. This desktop does that work itself: no window lies over another, and no space is left unused.

The first window fills the screen. A second takes half of it, beside the first. A third makes three equal columns. Between windows there is a gap of 8 pixels.

```term tiling
placing windows side by side like tiles, each with its own share of the screen and none on top of another
```

```term container
a box in Sway's bookkeeping that holds windows, or other containers, in a row or in a column, and divides its own space among them
```

```term focus
the one window that receives your typing; a thin green frame marks it, and the other windows have grey frames
```

Sway keeps the windows of the screen in a container, in a row, and one window always has the focus. The rule for a new window follows from that: it is put into the container of the focused window, right after it, and the container shares its space out again. That is all "splitting" is.

You move the focus with Super and `H`, `J`, `K`, `L`: left, down, up, right. The mouse does it too: the window the pointer moves onto takes the focus. Add `Shift`, and the focused window itself moves that way.

A container can change shape:

- `Super+E` turns the row into a column, one window above the other, and back.
- `Super+W` shows the windows as tabs: one is visible, under a strip of titles. `Super+E` returns to tiles.
- `Super+B` makes the next window open beside the focused one, in a small row of their own.
- `Super+F` lets the focused window fill the whole screen. Press it again to undo.

Small pop-up windows, like the Bluetooth one, float in the middle instead of taking a tile. `Super+Shift+Space` makes any window float, or tile again.

To change sizes, press `Super+Shift+R`. The word `SIZE` appears in the bar. Now `H` and `L` shrink and grow the width, `K` and `J` the height, 10 pixels a press. `Enter` or `Esc` ends it.

## example
Start with this lesson's window alone on the screen. Predict each line before you press it.

```keys
Super+Enter    a terminal opens beside the lesson: two halves
Super+Enter    a second terminal: three equal columns
Super+E        the three become rows, one above the other
Super+E        back to three columns
```

At each `Super+Enter` the focus was on the newest window, so the new one was put after it, at the right end, and the row shared its width again: halves, then thirds. `Super+E` changed the direction of the container. The windows, their order and the focus stayed as they were.

Now the case that surprises. Move the focus to the left, and open one more:

```keys
Super+H        the green frame moves left, to the first terminal
Super+H        left again: the frame is on the lesson's window
Super+Enter    a terminal opens right after the lesson, not at the end
```

A new window does not go to the end of the row. It goes after the focused window, wherever that is. The first three landed at the end only because the focus was there each time.

Close the terminals one at a time. Before each `Super+Shift+Q`, look where the green frame is, and move it onto a terminal with `Super+H` or `Super+L` if it is on the lesson.

## deeper
Sway's bookkeeping is a tree: the screen holds a container, the container holds windows, and a container may hold another container. Every key of this lesson changes the tree, and the screen is drawn from it.

```picture
 the screen                      the tree

 +-----------------------+       screen (a column)
 |           A           |        |--- A
 +-----------------------+        |--- B
 |           B           |        +--- C
 +-----------------------+
 |           C           |
 +-----------------------+

 focus on C, Super+B, then a new window D:

 +-----------------------+       screen (a column)
 |           A           |        |--- A
 +-----------------------+        |--- B
 |           B           |        +--- a row
 +-----------+-----------+              |--- C
 |     C     |     D     |              +--- D
 +-----------+-----------+
```

`Super+B` wrapped C in a small row of its own. The new window D then followed the usual rule: into the container of the focused window, after it. That container was the small row, so C and D share the bottom strip, and A and B were not touched.

The same reading tells you what `Super+E` does here. It changes the container that holds the focused window. With the focus on C or D, only the small row turns into a column.

Resize mode is the binding list of the last lesson, used a second time. Sway looks every key up in a list; `Super+Shift+R` swaps that list for a short one that holds only `H`, `J`, `K`, `L`, the arrow keys, `Enter` and `Esc`. So in resize mode `H` is not typed into the window, and `Super+D` opens nothing, because it is not in the short list. `Enter` or `Esc` swaps the usual list back.

The simple story has two limits. A window grows only by taking space from a neighbour in its container, so a window alone on the screen cannot be resized. And two things stand outside the tiles: a floating window lies over them, and a window that fills the screen with `Super+F` covers everything, the bar and the gaps too, until `Super+F` is pressed again.

## exercise
Start with this lesson's window alone on the screen.

1. Open two terminals with `Super+Enter`, twice. Predict first: which window has the green frame after the second one opens?
2. Predict: you press `Super+H` twice, then `Super+Shift+L` twice. What is the order of the three windows, from left to right?
3. Predict: now you press `Super+H` once and then `Super+Enter`. Where does the new terminal appear?
4. Change one thing: press `Super+Shift+R`, then `L` three times, then `Super+D`. Predict what each does. Press `Esc`, and try `Super+D` again.
5. Close the three terminals, and only them.

```hint
A new window goes after the focused one. Moving a window with
Shift does not move the focus off it. In resize mode Sway uses
a different, shorter list of keys.
```

```answer
1. The second terminal, the newest window. The order is:
   lesson, terminal 1, terminal 2.

2. Super+H twice puts the frame on the lesson. Super+Shift+L
   twice carries that window right, one place a press:
   terminal 1, terminal 2, lesson. The frame is still on it.

3. Super+H moves the frame to terminal 2. The new terminal opens
   after it: terminal 1, terminal 2, new terminal, lesson.

4. SIZE appears in the bar. Each L makes the focused terminal
   10 pixels wider, and its neighbours give up that space.
   Super+D does nothing: it is not in the short list of resize
   mode. Esc ends the mode and SIZE goes; now Super+D opens the
   launcher, and Esc closes it.

5. Super+Shift+Q closes the focused window, so look at the green
   frame before each press. After a window closes, the focus goes
   back to the window that had it before, which may be the lesson.
   Move the frame onto a terminal with Super+H or Super+L, then
   press Super+Shift+Q.
```

## quiz
```quiz
q: On this PC three windows stand side by side and the focus is on the leftmost one. You open a new window. Where does it appear, and what rule decides that?
a: Directly to the right of the leftmost window, second in the row. Sway puts a new window into the container of the focused window, right after it, not at the end.
```

```quiz
q: On this PC one window fills the screen. You open a second, and the first shrinks to half. What does Sway do that causes this?
a: Both windows are in one container, and a container divides its space among what it holds. With two windows each gets half, so nothing overlaps and nothing is left empty.
```

```quiz
q: On this PC you press Super+Shift+R to resize, and then Super+D does not open the launcher. Why?
a: Resize mode swaps Sway's list of bindings for a short one that holds only the resize keys, Enter and Esc. Super+D is not in that list. Enter or Esc brings the usual list back.
```

```quiz
q: On this PC a window is alone on the screen and you try to make it narrower in resize mode. Nothing changes. Why?
a: A tiled window changes size only by trading space with a neighbour in its container. Alone, it has no neighbour to give the space to, so it keeps the whole screen.
```

```quiz
q: On this PC three windows are stacked in a column. With the focus on the lowest one you press Super+B and open a new window. What does the screen look like, and why?
a: The two upper windows are unchanged, and the bottom strip is split in two, the new window beside the old one. Super+B wrapped the focused window in a small row, and the new window went into that row.
```

```quiz
q: What does the thin green frame around one window mean on this PC?
a: That window has the focus: it receives your typing, and keys such as Super+Shift+Q act on it. All other windows have grey frames.
```

## mistakes
- Typing into the wrong window. Keys go to the focused window, not to the one you are looking at. Find the green frame before you type.
- Pressing `Super+Shift+Q` without looking. It closes the focused window, and after a close the focus may have gone to a window you wanted to keep. Check the frame before every press.
- Moving the mouse by accident. The window the pointer moves onto takes the focus, so the frame jumps. Move the pointer back, or use `Super+H` and `Super+L`.
- Wondering why letters are not typed and chords do nothing. Resize mode is still on, and `SIZE` shows in the bar. Press `Esc`.
- Looking for a button that makes a window large. There is none. `Super+F` fills the screen with the focused window, and `Super+F` again puts it back.

## recap
- Windows are tiles: Sway keeps them in containers, and a container divides its space among what it holds.
- A new window goes into the container of the focused window, right after it.
- The green frame is the focus; `Super+H J K L` moves it, and with `Shift` moves the window.
- `Super+E` turns a row into a column and back, `Super+B` starts a small row inside, `Super+F` fills the screen.
- `Super+Shift+R` swaps the key list for a resize list until `Enter` or `Esc`.

## next
Next: more than one screen's worth of windows, kept on separate desks, each with a tree of its own.
