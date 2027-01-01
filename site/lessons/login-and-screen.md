---
id: login-and-screen
title: From power button to desktop
part: system
order: 20
minutes: 15
needs: [how-to-use-this-course]
---

## idea
A PC that is switched on has several jobs to do before you can work: start the system, find out who is using it, start the desktop, and keep out anyone who should not be there. On this PC most of that happens with nothing on the screen.

One person uses this PC. So nothing asks for your name. The PC starts quietly, logs you in by itself, and shows the lock screen: your wallpaper, or plain black until you choose one, and one box for your password. Type it, press `Enter`, and the desktop is there, already complete.

```term auto-login
the PC logs your user in by itself at every start, with no name and no password asked; on this PC the lock screen follows at once
```

```term lock screen
a screen that covers everything and lets nothing through until your password is typed
```

The order matters. You are logged in first, and the lock comes second. The password does not log you in. It opens a lock that stands in front of a desktop that is already yours and already running.

The desktop is drawn by one program, Sway.

```term Sway
the program that draws this desktop: it places every window on the screen and receives every key press first
```

The desktop is plain on purpose. There is a wallpaper (a picture behind everything, black until you choose one), the windows you open, and the bar down the left edge. There is no start button, no tray of small icons, and no title strip on top of a window. You reach things by keys, and the bar tells you what is going on. Nearly everything is black, white and grey. One colour stands out and marks where you are: it is taken from your wallpaper, and is green until you choose one.

```term window
a program's own rectangle on the screen; it stays until you close it
```

```term bar
a narrow black rail down the left edge of the screen, in a thin coloured frame: numbers at the top, the time in the middle, the date and the keyboard layout at the foot
```

At the foot of the bar a small key reads `EN` or `ع`.

```term keyboard layout
which letters the keys give: on this PC English (EN) or Arabic (ع); Alt+Shift switches between the two
```

You type your password in two places: on the lock screen, at every start too, and later when a command asks for the right to change the system. Keep it to yourself.

## example
First, what you saw when this PC started today. Watch for each step at the next start.

```keys
power button     the board's logo; no text scrolls by
(a few seconds)  the lock screen: the wallpaper and one square box
your password    a coloured star in the box for each character
Enter            the desktop: wallpaper, the bar on the left, no window
```

No step asked who you are, because auto-login had already answered that. The box asked only for the password, because the lock is the one thing between a passer-by and your desktop. A wrong password empties the box, and you type it again; there is no limit on tries.

Now something to do at once. Watch the foot of the bar.

```keys
Alt+Shift    the small key at the foot of the bar now reads ع
Super+D      the launcher opens, as it did in the last lesson
a            in the launcher's line: the Arabic letter ش, not a
Esc          the launcher closes; nothing was started
Alt+Shift    the key at the foot reads EN again
```

`Alt+Shift` changed which letters the keys give, and the bar showed it at once. The key marked `A` then gave `ش`, the letter that stands in that place on an Arabic keyboard.

The surprise is `Super+D`. The layout was Arabic, and the key marked `D` gives `ي` there, yet the launcher still opened. Keys held with Super are known to the desktop by their place on the keyboard, not by their letter. So every such key works the same in both layouts, and only the letters you type change.

## deeper
Between the power button and the password box, several things happen, each one started by the one before:

```picture
 power button
      |
      v
 firmware       the board's logo; finds the disk
      |
      v
 Void starts    background programs; nothing is printed
      |
      v
 auto-login     your user, on the first screen; nothing asked
      |
      v
 Sway           started by your login
      |
      v
 lock screen    Sway's first act: it covers everything
      |    \
      |     +-> behind it: the bar, the wallpaper, the helpers
      v
 your password
      |
      v
 the desktop    already complete
```

```term firmware
the small program built into the PC's main board; it runs first, shows the board's logo, finds the disk and hands over to the system on it
```

Void starts the programs the system needs in the background and prints nothing, so no text shows before the lock screen. Then it logs you in on its first screen, as if you had typed your name and password there. Your login starts Sway.

Sway's settings end with one line that starts the lock screen. That line has a second half: if the screen cannot be locked, Sway closes again. So an unlocked desktop is never shown at start.

Only when the lock covers the screen do the remaining parts start behind it: the bar, the wallpaper and a few small helpers. That takes a moment, and you spend that moment typing your password. This is why the desktop is complete the instant the lock opens. It is also why the launcher answered at once in the last lesson: it was ready long before you needed it.

Here the simple story ends. The lock is a program on the running PC. It guards the screen, not the disk. The files on this PC's disk are stored as they are, not scrambled, so the lock does not protect them from someone who takes the disk out and reads it elsewhere. A later lesson returns to that.

## exercise
1. Predict first: you press `Alt+Shift` once. What changes on the screen, and where? Try it.
2. Predict: with `ع` showing, you press `Super+D` and then the key marked `S`. Does the launcher open? Which kind of letter appears in it? Try it, then press `Esc`.
3. Change one thing: click the small key at the foot of the bar with the mouse instead of pressing `Alt+Shift`. Predict what the click does, then click until it reads `EN`.
4. For the next start of this PC: predict whether the bar is already on the screen at the instant the lock opens, or is drawn a moment later. Watch for it.

```hint
Keys held with Super go by their place on the keyboard. Plain
letters go by the layout. For step 4, think about what starts
while you are typing your password.
```

```answer
1. Only the small key at the foot of the bar changes: EN becomes ع.
   No window opens and nothing else moves.

2. The launcher opens: Super+D is known by the place of the key.
   The key marked S then gives the Arabic letter س, because plain
   letters follow the layout. Esc closes the launcher.

3. The click switches the layout, the same as Alt+Shift: one click
   from ع gives EN.

4. The bar is already there. It was started behind the lock as soon
   as the lock covered the screen, so nothing is drawn late when
   the lock opens.
```

## quiz
```quiz
q: This PC never asks for your name at start, yet a password box appears. Which step logs you in, and what does the password do?
a: Auto-login logs your user in, with nothing asked. The password only opens the lock screen that Sway puts in front of the desktop, so a passer-by cannot use a session that is already running.
```

```quiz
q: On this PC the lock screen is started first, and the bar and the other parts of the desktop start behind it. Why is that order better than starting the desktop and then locking it?
a: An unlocked desktop is never on the screen, not even for a moment. The parts load while you type your password, so the desktop is complete when the lock opens. If the lock cannot start, Sway closes.
```

```quiz
q: On this PC you type and Arabic letters appear where you wanted English ones. What happened, where do you see it, and how do you undo it?
a: The keyboard layout was switched, usually by a stray Alt+Shift. The small key at the foot of the bar reads ع in place of EN. Press Alt+Shift once, or click that key.
```

```quiz
q: This PC's keyboard is set to Arabic. Does Super+D still open the launcher? Why?
a: Yes. Keys held with Super are known by their place on the keyboard, not by the letter they give, so they work the same in both layouts. Only plain typing follows the layout.
```

```quiz
q: This PC's lock screen stops a passer-by from using the desktop. Does it also protect the files if someone removes the disk? Why?
a: No. The lock is a program running on the PC and guards only its screen. The disk is not scrambled, so its files can be read from another computer.
```

```quiz
q: Where on this PC's desktop is the start button or the tray of small icons?
a: There is none. Programs are opened with keys and the launcher, and the bar on the left edge shows what is going on.
```

## mistakes
- Typing and getting Arabic letters. A stray `Alt+Shift` switched the layout, and plain letters follow it. Look at the foot of the bar, then press `Alt+Shift` once.
- Typing the password with Caps Lock on. It is refused, and the lock screen shows no warning, so it looks as if the password were wrong. Turn Caps Lock off and type it again.
- Looking for a start button, a tray or a title strip to drag. There is none, because keys do those jobs here. The next lesson gives the six keys that matter first.
- Believing the password keeps the files safe from anyone holding the PC. It guards the running desktop only. Do not leave the PC where the disk could be taken if its files must stay private.

## recap
- The PC logs you in by itself; the password opens the lock that stands in front of a desktop already running.
- The lock is Sway's first act, and everything else starts behind it, so the desktop is complete when the lock opens.
- The desktop is a wallpaper, your windows and the bar on the left: no start button, no tray, no title strips.
- `Alt+Shift` switches plain typing between English and Arabic; keys held with Super work the same in both.

## next
Next come the six keys that open almost everything on this PC, and the rule that decides where every key press goes.
