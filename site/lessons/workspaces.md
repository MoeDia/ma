---
id: workspaces
title: Several desks, one screen
part: system
order: 50
minutes: 18
needs: [tiling-windows]
---

## idea
Tiling has a cost: every new window takes half of the one you were in. Open five in a row, each from the last, and the fifth has a quarter of the screen's width and a quarter of its height. The answer is not to pile windows on top of each other again. It is to have more than one screen's worth of room.

```term workspace
a desk: a whole screen of its own that holds windows; the screen shows one desk at a time, and Sway calls a desk a workspace
```

```term send
to move the focused window to another desk without going there yourself
```

Each desk has a tree of windows of its own, like the one in the last lesson, and the screen draws one tree at a time. The other desks are not closed and not paused. Their programs keep running; only their pictures are not drawn.

`Super+1` to `Super+9` go to a desk. `Super+Shift+1` to `Super+Shift+9` send the focused window to a desk, and you stay where you are.

A desk is not a fixed place that waits empty. Sway makes a desk at the moment you go to it or send a window to it, and removes it when you leave it with no window on it. So at any moment the desks that exist are the one on the screen and those that hold a window.

The top of the bar shows exactly those, under the small word `DESK`, as numbers one under another. The coloured number, in the colour of the window frame, is the desk you are on, and the others are grey. A red number means a window on that desk asks for your attention. A click on a number takes you to that desk.

Give each kind of work the same desk every day, for example 1 for the browser, 2 for terminals, 3 for games. Games from Steam open on desk 3 by themselves, whichever desk you are on. Your hands soon know the way.

## example
Start on desk 1 with this lesson. If the lesson is on another desk, read "1" as that number.

```keys
Super+2        desk 2: empty; a coloured 2 appears in the bar
Super+Enter    a terminal fills desk 2
Super+1        desk 1 and this lesson; the 2 is grey now
Super+2        back to the terminal, exactly as it was
```

`Super+2` made desk 2 and drew it. It had no window, so the screen showed only the wallpaper. The terminal went into the tree of desk 2, alone, so it took the whole desk. `Super+1` drew the tree of desk 1 again. Desk 2 stayed in existence because it holds a window, and the bar showed it in grey.

Now the case that surprises. Go to a desk that has nothing on it, and leave again:

```keys
Super+5    desk 5: empty; a coloured 5 appears in the bar
Super+2    back to the terminal; the 5 is gone from the bar
```

Desk 5 existed only while you were on it. You left it without a window, so Sway removed it, and the bar shows only desks that exist. Nothing was lost: `Super+5` makes it again whenever you want it.

Close the terminal with `Super+Shift+Q` and go back with `Super+1`. The 2 leaves the bar for the same reason.

## deeper
The tree of the last lesson has one more level. Above the containers stand the desks, and above the desks the screen:

```picture
 screen
  |
  |--- desk 1          drawn now
  |      |--- Firefox
  |      +--- terminal
  |
  |--- desk 2          kept, not drawn
  |      +--- terminal
  |
  +--- desk 3          kept, not drawn
         +--- a game
```

Going to a desk tells Sway which tree to draw. Nothing in the other trees changes, which is why a desk is exactly as you left it. Sending a window takes it out of one tree and puts it into another, by the usual rule: after the window that last had the focus there. The desk it left shares its space out again among the windows that remain.

A program does not know whether its desk is on the screen. A download on desk 2 goes on while you read on desk 1, and music keeps playing. Only the drawing stops.

The numbers in the bar are not a second record that could go stale. A small helper listens to Sway, and Sway announces every change the moment it happens: a desk made, a desk removed, a switch, a window asking for attention. The helper hands the new list to the bar at once. It is the idea of the key list again: one true source, shown as it is.

The rule that puts games on desk 3 is one line in the settings file that also holds the bindings. It says that a window belonging to a Steam game goes to desk 3, and Sway checks each new window against such rules before it places it.

The simple story has limits. The chords reach desks 1 to 9 and no further. And desks live only as long as your windows do: after a restart every window is closed, so every desk is gone, and you begin on desk 1.

## exercise
Start on desk 1 with this lesson. Go to desk 2 and open one terminal.

1. Predict first: you press `Super+Shift+3`. Where are you, where is the terminal, and which numbers does the bar show? Write your guess down, then try it.
2. Predict: you press `Super+3`, and then `Super+Shift+2`. Which numbers does the bar show now, and which one is coloured?
3. Change one thing, and predict again: you press `Super+2`. What happened to the 3 in the bar?
4. Close the terminal and return to desk 1. What does the bar show at the end?

```hint
Sending moves the window, not you. A desk exists while it is on
the screen or holds a window, and at no other time.
```

```answer
1. You stay on desk 2, which is now empty. The terminal is on
   desk 3. The bar shows 1 (grey), 2 (coloured), 3 (grey).

2. Super+3 takes you to the terminal on desk 3. Desk 2 was left
   empty, so it is removed. Super+Shift+2 then sends the terminal
   to desk 2, which is made again, and you stay on desk 3, now
   empty. The bar shows 1 (grey), 2 (grey), 3 (coloured).

3. Super+2 takes you to the terminal. Desk 3 was left empty, so
   the 3 is gone. The bar shows 1 (grey), 2 (coloured).

4. Super+Shift+Q closes the terminal: 2 stays coloured, because you
   are still on it. Super+1 goes back to the lesson, desk 2 is
   removed, and the bar shows only a coloured 1.
```

## quiz
```quiz
q: On this PC you are on desk 2 with a terminal focused, and you press Super+Shift+4. Where is the terminal, where are you, and why are the two not the same?
a: The terminal is on desk 4 and you are still on desk 2. Super+Shift+number sends the window: it moves it from one desk's tree to another's and leaves the screen on the desk it was showing. Super+4 follows it.
```

```quiz
q: This PC's bar shows the desk numbers 1 and 3. You press Super+5, look at the bar, and press Super+1. What did the bar show in between, and why is the 5 gone afterwards?
a: In between it showed 1, 3 and a coloured 5: Sway makes a desk when you go to it. Afterwards the 5 is gone, because a desk you leave with no window on it is removed, and the bar shows only desks that exist.
```

```quiz
q: On this PC a program on desk 2 is downloading a large file, and you switch to desk 1. Does the download go on? Why?
a: Yes. Switching desks only changes which tree of windows Sway draws. Programs on the other desks keep running; they are not paused or closed.
```

```quiz
q: A window has disappeared from this PC's screen, but you did not close it. Where is it most likely, and how do you find it?
a: On another desk, sent there by a Super+Shift+number chord. The bar shows a grey number for every desk that holds a window; go there with Super and that number, or click the number.
```

```quiz
q: The desk numbers on this PC's bar change the instant you switch desks. How does the bar learn of the change?
a: A small helper listens to Sway, which announces every change of desks as it happens, and passes the new list to the bar. The bar keeps no record of its own that could be late or wrong.
```

```quiz
q: On this PC, which chord goes to desk 4, and which sends the focused window there?
a: Super+4 goes there. Super+Shift+4 sends the focused window there while you stay where you are.
```

## mistakes
- Pressing `Super+Shift+2` and expecting to follow the window. Sending moves the window only, so you are left looking at the desk it came from. Press `Super+2` to go after it.
- Believing a window was closed because it is no longer on the screen. It is on another desk and still running. Look for a grey number in the bar and go there.
- Looking in the bar for a desk that is empty. Only desks that exist are shown, and an empty desk you are not on does not exist. `Super+5` still takes you to desk 5.
- Sending the wrong window. `Super+Shift+number` acts on the focused window, the one with the coloured frame. Check the frame first.
- Expecting the desks to be as you left them after a restart. A restart closes every window, and desks exist only while windows or you are on them. Open your programs again on the desks you like.

## recap
- A desk is a whole screen with its own tree of windows; the screen draws one desk at a time and the rest keep running.
- `Super+number` goes to a desk; `Super+Shift+number` sends the focused window and leaves you where you are.
- A desk exists only while it is on the screen or holds a window, and the bar shows exactly the desks that exist.
- The accent colour marks the desk you are on, grey a desk with windows, red a window asking for attention.

## next
Next: the bar itself, read from top to bottom, and how each part of it stays up to date.
