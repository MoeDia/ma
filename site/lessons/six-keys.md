---
id: six-keys
title: Six keys that carry you a long way
part: system
order: 30
minutes: 18
needs: [login-and-screen]
---

## idea
The desktop has no start button and no icons to click, so something else must carry your orders. On this PC it is the keyboard: Super, the key with a logo on it between `Ctrl` and `Alt`, held down with another key.

```term chord
keys held down together, written with a + between them, like Super+D: hold the first, tap the last
```

The rule behind every chord is short. Every key press goes to Sway first. Sway keeps a list of chords, each with the command it stands for. When the chord you pressed is in the list, Sway carries out the command and the key goes no further. When it is not, Sway passes the key on to the window you are working in.

```term binding
one line of Sway's list: a chord, and the command Sway carries out when that chord is pressed
```

That is why `Super+D` opens the launcher whatever program you are in, and why a plain letter lands in that program: `d` alone is not in the list.

Six chords open most of what you need on the first day:

- `Super+D` opens the launcher. Type a few letters of a program's name, then `Enter`.
- `Super+Enter` opens a terminal, a window where you type commands. Later lessons live in it.
- `Super+/` lists every key. Type a word and the list narrows.
- `Super+Shift+Q` closes what is in front: the window you are in, or a menu if one is open.
- `Super+Escape` locks the screen.
- `Super+Shift+E` opens the power menu: lock, sleep, restart, power off.

```term launcher
a small box where you type part of a program's name and press Enter to start it
```

Some chords open a window, which stays until you close it with `Super+Shift+Q`. Others open a menu.

```term menu
a short list in a box over the windows; the arrows move to a row, Enter does that row, Esc closes the menu
```

While a menu is open its frame is coloured, and the frames of the windows behind it turn grey. Three things close it without choosing anything: `Esc`, the chord that opened it, and `Super+Shift+Q`.

The key list is made from Sway's own list each time you open it. So it is never out of date: if a chord is not in it, the desktop does nothing with that chord. The six above are in it, beside every other key of the desktop.

## example
Start the file manager and close it, without the mouse:

```keys
Super+D          the launcher opens: one empty line
thun             one row shows, in colour: Thunar File Manager
Enter            Thunar opens, showing your home folder
Super+Shift+Q    Thunar closes again
```

`Super+D` is in Sway's list, so Sway started the launcher and no `d` reached Firefox. The letters `thun` are not chords. Sway passed them on, and they went to the launcher, because an open menu is in front of every window. `Enter` went to the launcher too, and the launcher started Thunar. `Super+Shift+Q` is in the list: Sway closed what was in front, and that was Thunar.

Now the case that surprises. Open the key list, and press its chord again:

```keys
Super+/    the key list opens: every key, under grey headings
Super+/    the key list closes
Super+/    it opens again
Esc        it closes
```

The same chord opened the list and closed it. Sway did the same thing both times: it found `Super+/` in its list and started the small program behind it. That program looks first whether its menu is already open. If it is, the program closes the menu and stops. Every menu on this PC is opened that way, so every menu closes with its own chord.

`Esc` closed the list for a different reason. `Esc` is not in Sway's list, so it was passed on to what was in front, and a menu treats `Esc` as "close". Press `Esc` in an ordinary window and it is passed on in the same way, but most programs do nothing with it. That is why `Esc` closes menus and not windows.

## deeper
Sway's list is a plain file of settings in your home, read when Sway starts. Three of its lines, exactly as they stand:

```text
bindsym --to-code --no-repeat $mod+Return exec $term
bindsym --to-code --no-repeat $mod+d exec $bin/launcher
bindsym --to-code --no-repeat $mod+Shift+q exec $bin/front close
```

`bindsym` means "bind a key". `$mod` is Super, and `Return` is the `Enter` key. After the chord comes the command: `exec` starts a program, and the rest of the line names it. A later lesson opens this file; for now, see that each chord you learned is one line of it.

```picture
 you press a key
        |
        v
 Sway looks in its list of bindings
        |
        +-- found:      Sway carries out the command;
        |               the key goes no further
        |
        +-- not found:  the key goes to what is in front:
                        an open menu, else the window you are in
```

The two words in the middle of each line explain two things you may have noticed.

`--to-code` binds the chord to the key's place on the keyboard, not to its letter. That is the reason `Super+D` opened the launcher in the last lesson while the layout was Arabic.

`--no-repeat` means one press is one action. Hold `Super+Enter` down and one terminal opens, not twenty. The volume and brightness keys lack that word on purpose, so the level keeps moving while you hold them.

The key list is built from this same file. The small program behind `Super+/` reads every `bindsym` line, puts the keys on the left and plain words on the right, and shows the result. Nothing is written twice, so nothing can disagree.

The simple story has limits. Programs keep keys of their own, such as `Ctrl+C`; those are not in Sway's list, so Sway passes them on. `Alt+Shift` is not in the list either: switching the layout is a setting of the keyboard itself. And while the screen is locked, Sway does not look in the list at all, which a later lesson uses.

## exercise
1. Predict first: you press `Super+D`, and then `Super+D` again. What is on the screen after the second press? Try it.
2. Predict: you open the launcher with `Super+D` and, without closing it, press `Super+Shift+E`. How many boxes are on the screen? Try it, then press `Esc`. Do not press `Enter` in the power menu.
3. Open the key list with `Super+/` and type `lock`. Which line is left? Press `Esc`.
4. Change one thing: switch the layout to Arabic with `Alt+Shift`, then press `Super+Enter`. Predict whether a terminal opens. Close it with `Super+Shift+Q` and switch the layout back.

```hint
Every menu is opened by a small program that first looks whether
a menu is already open. For step 4, remember what a chord is
bound to: the letter, or the key's place?
```

```answer
1. Nothing: the launcher opened and closed. The chord that opens
   a menu also closes it.

2. One box, the power menu. Opening a menu closes the one that
   was open, so there is only ever one. Esc closes it and nothing
   happens.

3. One line:

   Super+Escape   lock

   The key list narrows to the rows that hold what you typed.

4. A terminal opens. Super+Enter is bound to the place of the
   keys, so the Arabic layout changes nothing for it. Typing in
   the terminal would give Arabic letters until Alt+Shift is
   pressed again. Super+Shift+Q closes the terminal.
```

## quiz
```quiz
q: On this PC you press Super+D while typing in a program. The launcher opens and no letter appears in the program. Why does the program never see the key?
a: Every key press goes to Sway first. Super+D is in Sway's list of bindings, so Sway carries out its command and passes nothing on. Only keys that are not in the list reach the window.
```

```quiz
q: On this PC, Esc closes an open menu but does nothing to most windows. What one rule explains both?
a: Esc is not in Sway's list, so Sway passes it to whatever is in front. A menu treats Esc as "close". An ordinary program receives it too and usually does nothing with it.
```

```quiz
q: On this PC the same chord opens a menu and, pressed again, closes it. Sway does the same thing both times. What is that, and where is the difference made?
a: Both times Sway finds the chord in its list and starts the menu's small program. The program looks first whether its menu is already open; if so it closes the menu and stops.
```

```quiz
q: Why can the key list that Super+/ opens on this PC never be out of date?
a: It is not a separate text. Each time it opens, a small program reads the bindings from Sway's own settings file and shows them, so the list and the real keys come from the same lines.
```

```quiz
q: On this PC you hold Super+Enter down for two seconds. How many terminals open, and why?
a: One. The binding is marked so that one press is one action, however long the key is held. Keys that should follow a held key, such as volume and brightness, are left without that mark.
```

```quiz
q: On this PC a menu is open. Name three ways to close it without choosing a row.
a: Esc, the chord that opened it, and Super+Shift+Q. Each one closes what is in front, and an open menu is always in front.
```

## mistakes
- Pressing the letter first and Super after. The letter alone is not in Sway's list, so it is typed into the window. Hold Super down first, then tap the letter.
- Pressing `Esc` to close a window. `Esc` is passed to the program, which ignores it. A window closes with `Super+Shift+Q`.
- Pressing `Super+Shift+Q` twice to close a menu. The first press closes the menu; the second closes the window behind it, which may be the one you were working in. Press it once.
- Pressing `Enter` in the power menu to see what it does. The first row is Lock, so the screen locks. Leave a menu with `Esc`.
- Searching a program's own menus for a desktop key. The desktop's keys are all in one place: `Super+/`, then type a word.

## recap
- Every key press goes to Sway first; a chord in its list is carried out, and any other key is passed to what is in front.
- Six chords cover the first day: `Super+D`, `Super+Enter`, `Super+/`, `Super+Shift+Q`, `Super+Escape`, `Super+Shift+E`.
- A window stays until `Super+Shift+Q`; a menu closes with `Esc`, with its own chord, or with `Super+Shift+Q`.
- The key list is read from Sway's own settings each time, so it is always right.

## next
Next: what Sway does when several windows are open at once, and why a new window takes half the space of the one you were in.
