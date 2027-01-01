---
id: tiling-windows
title: Windows share the screen
part: system
order: 40
minutes: 30
needs: [six-keys]
---

## idea
On many desktops a second window opens on top of the first, and you then drag and resize by hand to see both. This desktop does that work itself: no tile lies over another, and no space is left unused.

```term tiling
placing windows side by side like tiles, each with its own share of the screen and none on top of another
```

```term focus
the one window that receives your typing; a thin coloured frame marks it (the colour comes from your wallpaper), and the other windows have grey frames
```

The first window fills the screen. A new window then takes half of the window that has the focus, and the others keep their size. Which half? The focused window is cut across its longer side. If it is wider than tall, the new one stands beside it. If it is taller than wide, the new one goes below it. So windows never become a row of thin columns.

```term container
a box in Sway's bookkeeping that holds windows, or other containers, in a row or in a column, and divides its own space among them
```

Two programs share this work. Sway keeps the boxes, puts each new window right after the focused one in the same box, and shares out the space. It does not look at shapes. A small helper, `autotiling`, runs in the background and does only that: it looks at the focused window and tells Sway "row" or "column" for the next split. It never moves or opens a window.

You move the focus with Super and `H`, `J`, `K`, `L`: left, down, up, right. The mouse does it too: the window the pointer moves onto takes the focus. With `Shift` added, the window changes places with its neighbour on that side, and keeps the focus.

Most days this is all you need. Four chords are for the times you want something else:

- `Super+B`: the next window opens beside this one, even if this one is tall.
- `Super+W`: this tile becomes tabs, so several windows share one place.
- `Super+E`: a row becomes a column, a column a row, and tabs become tiles again.
- `Super+Shift+R`: change sizes.

`Super+F` lets the focused window fill the whole screen, and undoes it.

## example
Start with this lesson's window alone on the screen. Before each line, look at the window with the coloured frame and ask: wider, or taller?

```keys
Super+Enter    terminal 1 takes the right half, beside the lesson
Super+Enter    terminal 2 opens below terminal 1
Super+Enter    terminal 3 opens beside terminal 2
```

```picture
 +---------------------+---------------------+
 |                     |                     |
 |                     |     terminal 1      |
 |                     |                     |
 |       lesson        +----------+----------+
 |                     |          |          |
 |                     | terminal | terminal |
 |                     |    2     |    3     |
 +---------------------+----------+----------+
```

On this screen the lesson alone is 1856 pixels wide and 1064 high, so the cut makes a left and a right half. Terminal 1 is 924 by 1064, taller than wide: it is cut into upper and lower. Terminal 2 is 924 by 528, wide again: left and right. Between tiles there is a gap of 8 pixels.

Now the case that surprises. Move the focus, and open one more:

```keys
Super+H        the coloured frame moves left, to terminal 2
Super+H        left again: the frame is on the lesson
Super+Enter    a terminal opens below the lesson, not at the right
```

The newest window is not what gets cut. The focused one is, wherever it is.

Close terminals with `Super+Shift+Q` until only the lesson and one terminal are left, side by side. Look at the coloured frame before each press. The parts below begin like that, with the frame on the terminal, unless they say otherwise.

**Super+B: the next one beside this one.** Use it for two long things to compare line by line, such as two files, where height matters more than width.

```keys
Super+B          nothing to see yet: it is an order for the next window
Super+Enter      the terminal is cut into two tall, narrow halves
Super+Shift+Q    the new one closes; the first has its half back
```

Without `Super+B` the new terminal would have opened below. Press it directly before you open the window: the helper decides again when the focus moves, and your order is then gone. On a window that is wider than tall, `Super+B` changes nothing, because "beside" is set already.

**Super+W: tabs.** Use it when you want several windows at hand but need to see only one at a time, each as large as the whole tile.

```keys
Super+W        a strip with a title appears above the terminal
Super+Enter    the new terminal covers the first; two titles in the strip
Super+H        the first tab shows again
Super+L        the second tab
```

Only this tile changed: the lesson stays where it is. What you open while a tab has the focus becomes another tab. A click on a title shows that tab.

**Super+E: turn it.** Use it to leave tabs, or when a pair stands one above the other and you want it side by side. Go on from the two tabs:

```keys
Super+E        the strip goes; the two terminals stand in a column
Super+E        the same two, now in a row
Super+H        the frame moves to the left one of the two
Super+A        the focus goes from the window to the box around it
Super+E        the two stand in a column again
Super+J        the focus is on a window again, the lower one
```

Why was `Super+A` needed the second time? `Super+E` turns the box that holds what has the focus. When the focus moves to a window whose box has the wrong direction for it, the helper puts that window into a small box of its own, ready for the next split. Turning a box with one window in it shows nothing. `Super+A` steps up one box, so `Super+E` then turns the one that holds the pair.

Close one of the two terminals.

**Super+Shift+H J K L: change places.** Use it when a window stands on the wrong side, or when a small one deserves the large place.

```keys
Super+Shift+H    the terminal is on the left, the lesson on the right
Super+Shift+H    nothing: the terminal is at the edge
Super+Shift+L    both are back where they were
```

The coloured frame stays on the terminal all the time.

**Super+Shift+R: sizes.** Use it when one window needs more room than its half.

```keys
Super+Shift+R    SIZE appears in the bar: resize mode is on
L                the terminal is 10 pixels wider, the lesson narrower
L L L L          40 more; you can also hold the key
H                10 pixels narrower
Enter            the mode ends, SIZE goes, the new sizes stay
```

`L` always means wider and `H` narrower, on whichever side the window stands. `J` makes a window taller and `K` shorter; here they do nothing, as no window is above or below the terminal. The arrow keys work too, and `Esc` ends the mode like `Enter`.

## deeper
Sway's bookkeeping is a tree: a container holds windows, and may hold other containers. Every key of this lesson changes the tree, and the screen is drawn from it. This is the tree of the first picture:

```picture
 the screen, a row
  |--- lesson
  +--- a column
        |--- terminal 1
        +--- a row
              |--- terminal 2
              +--- terminal 3
```

Each new window made the tree one level deeper, because the helper asked for a new box in the other direction. (Boxes that hold a single window are left out here.) Without the helper all four would sit in the first row, as four thin columns.

When does the helper act? Sway announces each change to a window: opened, focused, moved, a new title. Each time the helper compares the width and height of the focused window and sets the direction. So an order from `Super+B` lasts only until the next such change. Tabs, floating windows and a window that fills the screen it leaves alone.

`Super+Shift` with `H`, `J`, `K` or `L` leaves the tree's shape alone. Two windows exchange their places in it, and a size belongs to the place, not to the window. If several windows stand on that side, the exchange is with the one that `Super` and the same letter would go to.

A window gains size only from a neighbour. Sway climbs the tree from the focused window to the first box that has one in that direction, and moves that border. So making terminal 3 taller also makes terminal 2 taller: the whole lower row grows, and terminal 1 pays.

Resize mode is the binding list of the last lesson, used a second time. `Super+Shift+R` swaps Sway's list for a short one with only the resize keys, `Enter` and `Esc`. So `Super+D` opens nothing until you leave.

Two things stand outside the tiles. Small pop-up windows, like the Bluetooth one, float over them; `Super+Shift+Space` makes any window float, or tile again. And a window under `Super+F` covers everything, the bar too.

## exercise
Start with this lesson's window alone on the screen.

1. Open two terminals with `Super+Enter`, twice. Predict first: where does each one appear, and which window has the coloured frame at the end?
2. Predict: you press `Super+H` and then `Super+Enter`. Where does the third terminal appear, and what does the screen look like?
3. Change one thing: press `Super+E`, and then `Super+Enter`. The third terminal is wider than tall. Predict where the fourth one goes now.
4. Press `Super+Shift+R`, then `L` three times, then `Super+D`. Predict what each does, and which windows change size. Press `Esc`, and try `Super+D` again.
5. Close the four terminals, and only them.

```hint
The focused window is cut across its longer side, unless you gave
an order in between. Super+E turns the box of the focused window,
even when that window is alone in it. In resize mode Sway uses a
different, shorter list of keys.
```

```answer
1. Terminal 1 takes the right half, because the lesson was wider
   than tall. Terminal 2 opens below it, because terminal 1 was
   taller than wide. The frame is on terminal 2, the newest.

2. Super+H moves the frame to the lesson, which is now a tall
   half. So terminal 3 opens below it, and the screen is four
   equal quarters.

3. Below terminal 3. The helper had set "beside", as terminal 3 is
   wide. Super+E turned its box into a column. Nothing was to be
   seen, because the box held one window, but the next window
   followed the new direction: two low, wide strips.

4. SIZE appears in the bar. Each L makes the whole left half 10
   pixels wider: the lesson, terminal 3 and terminal 4. Terminals
   1 and 2 give up that space. Super+D does nothing: it is not in
   the short list. Esc ends the mode and SIZE goes; now Super+D
   opens the launcher, and Esc closes it.

5. Super+Shift+Q closes the focused window, so look at the coloured
   frame before each press. After a window closes, the focus goes
   to another one, which may be the lesson. Move the frame onto a
   terminal with Super and H, J, K or L, then close it.
```

## quiz
```quiz
q: On this PC a window fills the left half of the screen and is taller than wide. It has the focus and you open a new window. Where does it appear, and what decides that?
a: Below it, in the lower part of the left half. The focused window is the one that is cut, and it is cut across its longer side. The windows in the right half keep their place and size.
```

```quiz
q: On this PC two programs decide together where a new window goes: Sway and the helper autotiling. What does each one do?
a: The helper only compares the width and height of the focused window and tells Sway "row" or "column". Sway does the rest: it puts the new window right after the focused one in that box and shares the space out.
```

```quiz
q: On this PC you press Super+B on a tall window, then look at another window, come back and open a terminal. It opens below, not beside. Why?
a: Super+B sets the direction for the next split, and the helper sets it again each time the focus changes. Coming back to the tall window made it "below" again. Press Super+B directly before opening the window.
```

```quiz
q: On this PC you want three terminals in the right half of the screen, each as large as that half, seen one at a time. Which chord do you press, and when?
a: Open the first terminal in the right half, press Super+W while it has the focus, and then open the other two. Super+W turns that tile into tabs, and windows opened from a tab become tabs in the same strip.
```

```quiz
q: On this PC a window is alone on the screen and you try to make it narrower in resize mode. Nothing changes. Why?
a: A tile changes size only by trading space with a neighbour. Alone, it has none to give the space to, so it keeps the whole screen.
```

```quiz
q: In Sway on this PC you press Super+E and nothing seems to happen. What did it turn, and how do you turn the pair of windows you see?
a: It turned the box that holds the focused window, and that window was alone in its box, so nothing could be seen. Super+A moves the focus to that box; Super+E then turns the box around it, which holds the pair.
```

## mistakes
- Typing into the wrong window. Keys go to the focused window, not to the one you are looking at. Find the coloured frame before you type or press `Super+Shift+Q`. A nudge of the mouse can move it.
- Waiting for `Super+B` to move something, or for `Super+W` to gather every window. The first is only an order for the next window; the second changes only the box of the focused one. Press the chord first, then open the windows.
- Typing after `Super+A`. A box has the focus, so no window gets the letters, and `Super+Shift+Q` would close every window in the box. Give the focus back to a window with `Super+H J K L` or the mouse.
- Expecting a window to keep its size when it changes places. It takes the size of the place it moves into. And at the edge of the screen `Super+Shift` with a direction does nothing, because there is no neighbour to exchange with.
- Wondering why letters are not typed and chords do nothing. Resize mode is still on, and `SIZE` shows in the bar. Press `Esc`.

## recap
- A new window cuts the focused window in two, across its longer side; the other windows keep their size.
- Sway keeps windows in a tree of boxes, each a row, a column or tabs; the helper only chooses row or column for the next split.
- `Super+B` then a new window: beside. `Super+W` then new windows: tabs in this tile. `Super+E`: turn the box, or leave tabs; `Super+A` first, if nothing is seen to turn.
- `Super+Shift+R`, then `H` and `L` for width, `K` and `J` for height, then `Enter`. A tile grows only at a neighbour's cost.
- The coloured frame is the focus; `Super+H J K L` moves it, and with `Shift` the window changes places with its neighbour.

## next
Next: more than one screen's worth of windows, kept on separate desks, each with a tree of its own.
