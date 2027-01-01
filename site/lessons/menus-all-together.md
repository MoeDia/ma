---
id: menus-all-together
title: One kind of menu
part: system
order: 100
minutes: 16
needs: [menus]
---

## idea
By now you have met several menus, and more are coming: the clipboard history, the wallpaper picker, the list of choices a notice offers. Nine menus could mean nine sets of habits. They do not, because all of them are made the same way: one program, rofi, draws every one, and one small helper opens every one. What you learned for one holds for all.

The keys are few. `Up` and `Down` move the coloured row. `Enter` does what the coloured row says. `Esc` closes the menu and changes nothing.

The accent, the one colour taken from your wallpaper, marks the row that `Enter` will act on. It means "here" everywhere on this desktop: the focused window, the desk you are on, the chosen row. So a chosen row is never boxed or shaded. Its text takes the colour.

```term narrow
to type letters so that only the rows holding them stay in the list
```

Three menus narrow as you type: the launcher, the key list and the games. The timer takes a typed number as minutes. The others ignore typing, so a stray key can never choose a row.

The helper gives every menu the same manners:

- One at a time. Opening a menu closes the one that was open.
- The chord or click that opened a menu closes it again.
- `Esc` and `Super+Shift+Q` close it too.
- While it is open, the menu is the thing in front: its frame is coloured, and the frames of the windows behind it turn grey.
- The mouse works in all of them: the row under the pointer is the chosen one, and one click takes it.

Learn this once, and every menu you meet later is already known. If a menu opened by mistake, `Esc` is always the way out.

## example
Open three menus, one after another, and leave each with the same key:

```keys
Super+/          the key list opens: every key, under headings
lock             the list narrows to one row
Esc              the list closes; nothing was done
Super+Shift+E    the power menu: Lock, Sleep, Restart, Power off
Down             the coloured row moves to Sleep
Esc              the menu closes; nothing was done
Super+V          the clipboard history, perhaps still empty
Esc              it closes; nothing was changed
```

Three different lists, and the same hands. The clipboard history belongs to a later lesson, yet you could already open it, read it and leave it, because it is the same kind of box.

Now the case that surprises. Open one menu, and then another without closing the first:

```keys
Super+D          the launcher opens
Super+Shift+E    the launcher is gone; the power menu is open
Super+Shift+E    the power menu closes
```

Two menus never stand on the screen together. The second chord closed the launcher and opened the power menu in its place. The third press was the power menu's own chord, so it closed the power menu and opened nothing.

## deeper
Every menu is opened through one small helper, called `front`, and the manners above are its doing. Before it lets rofi draw anything, it asks one question:

```picture
 a menu's chord or click
          |
          v
 is a menu open already?
          |
          +-- no:   go on
          |
          +-- yes:  close it. Was it this same menu?
          |            yes: stop here; nothing is open now
          |            no:  go on
          v
 the windows' frames turn grey; rofi draws the list
          |
          v  Enter or Esc
 rofi ends; the focused frame is coloured again
```

That one check gives two manners at once. Another menu's chord closes the open menu and opens its own: one at a time. The same menu's chord closes it and stops: the chord that opens also closes.

While rofi draws a menu, it holds the keyboard. This is the rule from the lesson on keys, seen from the other side: a key that is not in Sway's list goes to what is in front, and an open menu is in front of every window. So letters typed while a menu is open never land in the window behind it. Chords in Sway's list still work, which is how a second chord can replace the menu.

The grey frames are only paint. The helper asks Sway to draw the focused window's frame in grey while the menu is open, and in the accent colour again when it closes. The window keeps its place and its content, its program runs on, and it has the keyboard back the moment the menu closes.

What differs from menu to menu is small enough to fit in a list:

```picture
 menu              opened by           typing
 launcher          Super+D             narrows; else a sum
 key list          Super+/             narrows
 games             Super+G             narrows
 timer             click the clock     a number is minutes
 power             Super+Shift+E       does nothing
 clipboard         Super+V             does nothing
 wallpapers        Super+Shift+W       does nothing
 notice choices    a command           does nothing
 screen sharing    by itself           does nothing
```

Two things look like menus and are not rofi's: the calendar and the USB panel beside the bar. The bar's program draws them. They are opened through the same helper, so they have the same manners: one at a time, and closed by the same click, by `Esc` or by `Super+Shift+Q`. The level pop-up for volume and brightness is not a menu at all: it shows and goes, and nothing in it can be chosen.

## exercise
1. Open the launcher and narrow the list to Timer, but do not start it. Close the launcher.
2. Predict first: you open the key list with `Super+/` and, without closing it, press `Super+D`. How many boxes are on the screen, and which?
3. Predict: now you press `Super+D` once more. What is on the screen?
4. Change one thing: open the key list and move the mouse pointer onto a row, without clicking. Predict which row is coloured. Then predict what one click does, and click.

```hint
The helper closes an open menu before it does anything else, and
stops there if the menu was its own. The mouse chooses the row it
is on.
```

```answer
1. Super+D, then tim: one row, Timer, in colour. Esc closes the
   launcher, and no timer menu opens.

2. One box, the launcher. Its chord closed the key list first,
   and because that was a different menu, the launcher opened.

3. Nothing. The launcher was open and this is its own chord, so
   it closed and nothing else opened.

4. The row under the pointer takes the colour: the mouse chooses the
   row it is on. One click takes the row, as Enter would. The key
   list only shows keys, so taking a row closes the list.
```

## quiz
```quiz
q: On this PC the launcher is open and you press the chord of the power menu. What is on the screen afterwards, and what rule decides it?
a: Only the power menu. Every menu is opened through one helper that first closes any menu already open, so there is never more than one. The launcher is closed and the power menu takes its place.
```

```quiz
q: On this PC a menu is open and you type some letters. Why do they not appear in the window behind the menu?
a: Keys that are not in Sway's list of bindings go to what is in front, and an open menu is in front of every window. The menu holds the keyboard until it closes.
```

```quiz
q: While a menu is open on this PC, the frames of the windows behind it are grey. What happened to those windows?
a: Nothing but the colour of the frame. The helper asks Sway to paint the focused frame grey while a menu is in front, and in its colour again afterwards. The windows keep their place and content, and their programs keep running.
```

```quiz
q: This PC has many menus: launcher, key list, power, timer, clipboard, wallpapers. Why do they all take the same keys?
a: One program, rofi, draws all of them, and one helper opens all of them. They differ only in their rows and in whether typing is used, so Up, Down, Enter and Esc mean the same in each.
```

```quiz
q: In a menu on this PC you move to the second row with Down, and then the mouse pointer drifts onto the fourth row. Which row does Enter take, and why?
a: The fourth. The row under the pointer becomes the chosen one as soon as the pointer moves onto it, and Enter acts on the chosen row, whichever way it was chosen. Look for the coloured text before pressing Enter.
```

```quiz
q: On this PC a menu is open. Which three things close it without choosing a row?
a: Esc, the chord or click that opened it, and Super+Shift+Q. All three mean "close what is in front".
```

## mistakes
- Pressing `Enter` to look at a row. `Enter` does the row. Move with `Up` and `Down` to look, and press `Enter` only to choose.
- Typing in the power menu or the clipboard history to find a row. Typing does nothing there. Use `Up` and `Down`.
- Opening a second menu and expecting the first to wait behind it. The first is closed. Finish with one menu, then open the next.
- Bumping the mouse while choosing with the arrows. The row under the pointer becomes the chosen one. Read the coloured row again before `Enter`.
- Hunting through menus for a key you forgot. Open `Super+/` and type a word from what the key does.

## recap
- One program draws every menu and one helper opens every one, so the same keys work in all: `Up`, `Down`, `Enter`, `Esc`.
- Coloured text is the row `Enter` will take, whether the arrows or the mouse chose it.
- Only one menu is open at a time; its own chord, `Esc` or `Super+Shift+Q` closes it.
- An open menu holds the keyboard, and the grey frames behind it are only a sign that it is in front.

## next
Next, the power menu up close: four ways to leave the desktop, what each one keeps, and why none of them asks for a password.
