---
id: launcher
title: One key to any program
part: system
order: 70
minutes: 18
needs: [six-keys]
---

## idea
`Super+D` opens the launcher: a small box in the middle of the screen with one empty line. This lesson is about what stands behind that line. With no start button and no icons, the launcher has to know every program on the PC, also one installed tomorrow, and nobody keeps such a list by hand.

The answer is a convention. Every program that is meant to be started from a menu comes with a small text file whose name ends in `.desktop`. Each time the launcher opens, it reads these files and collects the names. When you type, it keeps the names that match. `Enter` starts the coloured row by running the command from that row's file. `Down` and `Up` choose another row, and `Esc` closes the box and starts nothing.

```term rofi
the program that draws the launcher's box, and every other menu on this PC
```

```term desktop file
a small text file ending in .desktop that describes one program to menus: its name, and the command that starts it
```

```term match
a name matches when it holds every word you typed, anywhere in it, in capitals or small letters alike
```

No list shows until you type. At most four rows show at a time, the likeliest first, and `Down` reaches the rest.

A few small tools of this PC have desktop files of their own, so they stand in the launcher beside the installed programs:

- **Learn**: this course.
- **Wallpapers**: pick the picture behind your windows.
- **Timer**: a timer or the stopwatch.
- **Keys**: every key, the same list as `Super+/`.
- **Read text**: copy the text in a part of the screen.

The box does two more things. When no name matches what you typed, `Enter` works the line out as a sum, which is the next lesson. And it keeps notes: type `n:` and the note, such as `n:call the bank at 9`, and press `Enter`. The note is added to the end of a file called `notes.md` in your home folder, and the box closes.

## example
Start a program by a word from the middle of its name:

```keys
Super+D          the launcher opens: one empty line, no list
file             one row shows, in colour: Thunar File Manager
Enter            Thunar opens
Super+Shift+Q    Thunar closes again
```

In an earlier lesson `thun` found the same program by the start of its name. `file` finds it too, because a match may stand anywhere in the name. `Enter` did not start "file": it started the row that was coloured, by running the command in that row's desktop file.

Now the case that surprises. Look for the browser by what it is:

```keys
Super+D    the launcher opens
browser    no row shows
Esc        the box closes
Super+D    the launcher opens again, empty
fox        one row shows: Firefox
Esc        the box closes; nothing was started
```

Firefox is a browser, and the launcher still showed nothing for `browser`. It matches your letters against the names in the desktop files and against nothing else. It does not know what a program is for. So think of the name, or a piece of it. Each opening starts empty, too: the box keeps nothing from the last time.

## deeper
Here is a whole desktop file, the one behind the entry Learn:

```text
[Desktop Entry]
Type=Application
Name=Learn
Comment=the daily lessons, typing and chess
Exec=learn
Icon=accessories-dictionary
Terminal=false
Categories=Utility;
```

Each line is a word, an `=`, and a value. The launcher needs three of them. `Type=Application` says that the file describes a program. `Name` is the text you see and match against. `Exec` is the command that is run when you press `Enter` on that row.

```picture
 desktop files                         the launcher         you

 +----------------------------------+
 | Name=Firefox                     |  reads the names,
 | Exec=/usr/lib/firefox/firefox %u |  keeps those that     type:
 +----------------------------------+  hold "fox"     <---- fox
 | Name=Learn                       |        |
 | Exec=learn                       |        |  Enter
 +----------------------------------+        v
 | ...                              |  runs the Exec line
 +----------------------------------+  of the coloured row
```

The launcher looks in three folders, in this order: one in your home, `.local/share/applications`, then `/usr/local/share/applications`, then `/usr/share/applications`, where installed programs put theirs. When two folders hold a file with the same file name, the first one found wins.

This PC uses that order in two ways. A file in your home with the line `Hidden=true` removes an entry; several helper programs that nobody starts by hand are hidden like this. And a file in your home can give a program a plainer name: the entry Sound starts a program whose own name is wiremix.

This is the idea of the key list again. That list is read from Sway's settings each time it opens, and the launcher's list is read from the desktop files each time it opens. A program installed a minute ago is there at the next `Super+D`, and a removed one is gone, with nothing to update.

The simple story has a limit. Only programs with a desktop file are listed. Most commands that are typed in a terminal have none, so the launcher does not know them, however well they are installed.

## exercise
1. Predict first: you open the launcher and type `t`. About ten names on this PC hold a `t`. How many rows show? Try it, and press `Down` a few times.
2. Add one letter, so the line reads `ti`. Predict which rows stay. Press `Esc`.
3. Change one thing: type `office`. Predict how many rows show. Then type a space and `w`, so the line reads `office w`, and predict again. Press `Esc`.
4. Keep a note: open the launcher, type `n:water the plants` and press `Enter`. Predict first: does a program start?

```hint
The box shows four rows at most. Every word you type must be
somewhere in the name. A line that begins with n: is never
looked up as a program.
```

```answer
1. Four rows, the most the box shows. The other names are still
   in the list: Down moves the coloured row through them.

2. One row: Timer. No other name holds the letters t and i side
   by side in that order. Esc closes the box and starts nothing.

3. office leaves three rows: LibreOffice Calc, LibreOffice Impress
   and LibreOffice Writer. office w leaves one, LibreOffice Writer:
   each word must be in the name, and only that name holds both
   "office" and a "w".

4. No program starts. The box closes, and the line
   water the plants
   is added to the end of notes.md in your home folder. A second
   note lands under the first, with a line of dashes between them.
```

## quiz
```quiz
q: On this PC, how does the launcher know which programs are installed?
a: Each program meant for menus comes with a small .desktop file that holds its name and the command that starts it. The launcher reads those files every time it opens, so it needs no list of its own.
```

```quiz
q: In this PC's launcher you type `browser` and no row shows, although Firefox is installed. Why?
a: The launcher matches the typed letters against the Name line of each desktop file and nothing else. Firefox's name does not hold "browser". Typing part of the name, such as `fox`, finds it.
```

```quiz
q: A new program is installed on this PC and it comes with a desktop file. What must be done before it appears in the launcher?
a: Nothing. The launcher reads the desktop files afresh each time it opens, so the new program is there at the next Super+D.
```

```quiz
q: In this PC's launcher you type `office w`. Which entries stay, and what is the rule?
a: Only LibreOffice Writer. Every word typed must be found somewhere in the name; Calc and Impress hold "office" but no "w".
```

```quiz
q: This PC's launcher has an entry called Sound, which starts a program whose own name is wiremix. Where does the word Sound come from?
a: From the Name line of a desktop file in the user's home. The launcher shows whatever the Name line says, and a file in the home folder is found before the system's file of the same file name.
```

```quiz
q: What do you type in this PC's launcher to keep a note, and where does the note go?
a: `n:` followed by the note, then Enter. It is added to the end of the file notes.md in the home folder.
```

## mistakes
- Typing what a program does, such as `browser` or `music player`. Only names are matched, so no row shows. Type a piece of the name: `fox`, `mpv`.
- Typing the whole name. Two or three letters are usually enough. Read the coloured row, then press `Enter`.
- Pressing `Enter` when no row shows. The line is then worked out as a sum, and a misspelt name turns into a strange number. Press `Backspace` to make it ordinary text again and correct it, or `Esc`.
- Expecting the box to remember what you typed last time. Every opening starts empty.
- Looking in the launcher for a command you have seen typed in a terminal. Most of those have no desktop file, so they are not listed.

## recap
- The launcher reads the desktop files each time it opens: one small text file per program, with its name and its command.
- Typing keeps the names that hold every word you typed; `Enter` runs the command of the coloured row.
- Names are matched, not purposes: type a piece of the program's name.
- A file in your home folder wins over the system's file of the same name, which is how entries are hidden or renamed.
- With no match, `Enter` works out a sum; a line starting with `n:` becomes a note in `notes.md`.

## next
Next: sums in the same box, and what decides whether `Enter` starts a program or works something out.
