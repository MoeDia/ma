---
id: clipboard
title: What you copy is kept
part: system
order: 140
minutes: 20
needs: [launcher]
---
## idea
Copy and paste carry things between programs that know nothing of each other: a line from the terminal into Firefox, a picture into a letter. The problem is where the copy waits in between.

The answer on this PC is surprising: it does not move at all. When you copy, the program tells Sway one thing: "I hold a copy, and I can give it as text." The words themselves stay inside that program. Only when you paste does Sway ask the holder to send them, straight to the program that pastes.

```term clipboard
the one copy that is ready to paste; it stays inside the program you copied from, and a new copy takes its place
```

Two things follow. There is only one copy at a time. And when the program that holds it closes, the copy is gone.

So this PC also keeps a history. A small watcher starts with the desktop. Sway tells it about every new copy, it fetches the copy at once, and it hands it to cliphist, which writes it into a file in your home.

```term clipboard history
every copy you made, newest first, kept in a file by cliphist; Super+V opens it
```

The history holds text and pictures, the newest 750, and it is still there after a restart.

`Super+V` opens it as a menu. Text shows as its first line, a picture with a small thumbnail. There is nothing to type:

```keys
Up, Down     choose a row
Enter        put that copy back on the clipboard, and close
D            forget the chosen copy
Shift+D      forget all of them
Esc          close and change nothing
```

`Enter` does not paste. It makes the old copy the one that is ready, and you paste it as usual.

Copy and paste are `Ctrl+C` and `Ctrl+V` in most programs. In the terminal they are `Ctrl+Shift+C` and `Ctrl+Shift+V`, because `Ctrl+C` there stops the running program.

## example
Copy two words, then bring back the older one.

```keys
Super+Enter      a terminal opens
echo moon sun    type it and press Enter: the line "moon sun" appears
(select moon)    double-click moon, then Ctrl+Shift+C: moon is copied
(select sun)     double-click sun, then Ctrl+Shift+C: sun replaces moon
Super+V          the history: sun on top, moon under it
Down             moon is the chosen row
Enter            moon is ready again; the menu closes
Ctrl+Shift+V     moon is pasted at the prompt
```

The second copy took the place of the first on the clipboard, but the watcher had already stored `moon`. `Enter` in the menu made `moon` the ready copy again, and the paste key did the pasting. Open `Super+V` once more: `moon` is now on top, because putting it back counts as the newest copy. cliphist moved the entry it had; it did not store `moon` twice.

Now the case that surprises.

```keys
(select sun)     double-click sun, then Ctrl+Shift+C
Super+Enter      a second terminal opens
(first one)      move the pointer to the first terminal: Super+Shift+Q
Ctrl+Shift+V     in the terminal that is left: nothing is pasted
Super+V, Enter   sun is on top of the history; Enter makes it ready
Ctrl+Shift+V     sun is pasted
```

The first terminal held `sun`. When it closed, the copy went with it, and the paste had nobody to ask. The history still had it, because the watcher fetched it the moment you copied. After `Enter` in the menu the copy is held by a small helper with no window, so the same thing cannot happen to it.

## deeper
Here is one copy and one paste, with the watcher at work:

```picture
 you copy in foot

   foot --"I hold text"--> Sway --"a new copy"--> watcher
   (the words stay                                fetches the words
    inside foot)                                  from foot
                                                      |
                                                      v
                                                  cliphist
                                                  ~/.cache/cliphist/db
 you paste in Firefox

   Firefox --"paste"--> Sway --"send it"--> foot
   Firefox <============ the words =======  foot
```

Sway keeps only a note of who holds the copy and in which forms it is offered. You can ask from a terminal. `wl-paste` prints what is ready, and `cliphist list` prints the history. Right after the first example above they print:

```bash
wl-paste
cliphist list
```

```output
moon
3       moon
2       sun
```

The number in front is cliphist's own count for each entry, so yours will differ.

A holder offers its copy in one or more forms: a word as text, a screenshot as a picture. The program that pastes picks a form it understands. That explains a paste that does nothing: put a picture on the clipboard and press `Ctrl+Shift+V` in the terminal. The terminal asks for text, the holder offers only a picture, and nothing arrives.

The menu is one of the small scripts of this PC, `~/.local/bin/clipboard`. On `Enter` it asks cliphist for the stored copy and gives it to `wl-copy`, the helper that holds it from then on. `D` and `Shift+D` remove entries from the file.

Two limits. The history is a plain file, and it takes everything you copy, a password too. Press `D` on such an entry. And selecting text with the mouse is not a copy. A selection in the terminal goes to a second, separate clipboard that a click on the mouse's middle button pastes. The watcher does not watch that one, so a selection never reaches the history until you press `Ctrl+Shift+C`.

## exercise
1. Predict: you copy a word in a terminal, close that terminal, and paste in another one. What arrives? Try it. Then get the word back.
2. In a terminal, type `cliphist list`. Find the word. Is it at the top?
3. Predict, then try: double-click a word you have not copied before and do not press `Ctrl+Shift+C`. Open `Super+V`. Is the word there? Close the menu and click the middle mouse button in the terminal. What is pasted?
4. Change one thing: press `Ctrl+Shift+C` on that selection, open `Super+V`, choose the word and press `D`. Run `cliphist list` again.

```hint
Ask each time: who holds the copy now, and did the watcher see it? A selection alone is not seen. For step 1 the history is the way back.
```

```answer
1. Nothing arrives. The terminal you closed was holding the copy.
   Super+V shows the word on top, because the watcher stored it when
   you copied. Enter makes it ready again, and Ctrl+Shift+V pastes it.

2. cliphist list prints one line for each entry, a number and the
   text. The word is on the first line: putting it back in step 1
   made it the newest copy.

3. The word is not in the history. A selection goes to the second
   clipboard, which the watcher does not watch. The middle button
   pastes the selected word all the same, from that second clipboard.

4. After Ctrl+Shift+C the word is in the history, on top. D removes
   it from the menu, and cliphist list no longer prints it: the entry
   is gone from the file.
```

## quiz
```quiz
q: On this PC you copy a line in a terminal, close that terminal, and press paste in another window. Nothing appears. Why, and how do you get the line back?
a: A copy stays inside the program you copied from until it is pasted. The terminal closed, so the copy went with it. The clipboard history still has it: press `Super+V`, choose it, press `Enter`, then paste.
```

```quiz
q: In the clipboard history (Super+V) you press Enter on an old copy. Is it pasted into the window you were in?
a: No. `Enter` only makes that copy the one that is ready. You paste it with `Ctrl+V`, or `Ctrl+Shift+V` in the terminal.
```

```quiz
q: You select a word in the terminal with the mouse and never press Ctrl+Shift+C. Why is the word missing from the clipboard history on this PC?
a: A selection is not a copy. It goes to a second, separate clipboard, pasted with the middle mouse button. The watcher that feeds the history sees only real copies.
```

```quiz
q: A screenshot is on the clipboard. You press Ctrl+Shift+V in the terminal and nothing is pasted. Why?
a: The holder offers that copy only as a picture. The terminal asks for text, finds no such form, and receives nothing. A program that takes pictures could paste it.
```

```quiz
q: Where does this PC keep the clipboard history, and what follows for a password you copied?
a: In a file in your home, `~/.cache/cliphist/db`, which survives a restart. The password stays readable there until you open `Super+V`, choose it and press `D`.
```

```quiz
q: In the clipboard history on this PC, which key forgets one copy, and which forgets all of them?
a: `D` forgets the chosen one, `Shift+D` forgets all.
```

## mistakes
- Pressing `Ctrl+C` in the terminal to copy. It stops the program running there. Use `Ctrl+Shift+C`.
- Expecting `Enter` in the history to paste. It only makes the old copy ready. Paste is the next key.
- Closing a program and then pasting what you copied in it. The copy lived in that program. Paste first, or take it from `Super+V`.
- Selecting text and expecting it in the history. A selection goes to the second clipboard. Press `Ctrl+Shift+C` after selecting.
- Copying a password and leaving it. It stays in the history file across restarts. Press `Super+V`, choose it and press `D`.

## recap
- A copy does not move when you copy. It stays in the program you copied from, and Sway only notes who holds it.
- Close that program and the copy is gone, unless something stored it.
- On this PC a watcher stores every copy in the history, `Super+V`, where `Enter` makes an old copy ready again.
- A copy comes in forms, such as text or picture, and a paste works only if the pasting program takes one of them.
- A selection is not a copy, and the history keeps everything, passwords too, until you press `D`.

## next
Next, screenshots and recordings: how a picture of the screen is made, and why it lands on this same clipboard.
