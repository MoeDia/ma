---
id: bash-moves
title: Move around the line you type
part: system
order: 260
minutes: 22
needs: [tab-history-ctrl-r]
---
## idea
A command brought back from the history is rarely right as it stands: one word must change, often near the start of a long line. The arrow keys move one letter at a time. The problem is to move and to change by larger pieces, a word or half a line, without retyping.

Until you press `Enter`, the line is not a command. It is a row of characters in the memory of bash, with a cursor. Every key you press is an order to a small editor that keeps that row.

```term readline
the line editor inside bash. It receives each key while you type a command and decides what the key does: add a character, move the cursor, cut, paste, or hand the finished line to bash.
```

```term kill
to cut text out of the line and keep it in readline's own store, so that it can be pasted back.
```

Moving:

- `Ctrl+A` jumps to the start of the line, `Ctrl+E` to the end.
- `Alt+B` jumps back one word, `Alt+F` forward one word.

Cutting and pasting:

- `Ctrl+W` kills back to the space before the cursor.
- `Alt+Backspace` kills back one word; `Alt+D` kills the word ahead.
- `Ctrl+U` kills everything before the cursor, `Ctrl+K` everything after it.
- `Ctrl+Y` pastes the last thing killed.

Fixing:

- `Ctrl+_` (Ctrl, Shift and the minus key) undoes the last change.
- `Ctrl+L` clears the screen and keeps the line you are typing.

The store of killed text lives inside bash. It is not the clipboard of the desktop: `Ctrl+Y` pastes from the store, `Ctrl+Shift+V` pastes from the clipboard, and neither knows the other.

Two keys look like editing keys and are not. `Ctrl+C` throws the line away and gives you a fresh prompt. `Ctrl+D` on an empty line means "no more input": bash ends, and the terminal closes with it.

## example
A long line, changed with five keys. `|` marks the cursor.

```keys
Ctrl+A     the cursor jumps to the start of the line
Ctrl+K     everything after the cursor is killed
Ctrl+Y     the killed text comes back, and the cursor is at its end
Ctrl+W     the last piece, back to the space, is killed
Ctrl+Y     it comes back again
```

```output
typed    cp notes.txt Documents/notes-2026.txt|
Ctrl+A   |cp notes.txt Documents/notes-2026.txt
Ctrl+K   |
Ctrl+Y   cp notes.txt Documents/notes-2026.txt|
Ctrl+W   cp notes.txt |
Ctrl+Y   cp notes.txt Documents/notes-2026.txt|
```

Nothing ran: no `Enter` was pressed. Press `Ctrl+C` to drop the line.

Now the case that surprises. Two keys both kill "a word" backwards, and they do not agree on what a word is. Type the same line twice and try each.

```output
typed           cp notes.txt Documents/notes-2026.txt|
Ctrl+W          cp notes.txt |

typed           cp notes.txt Documents/notes-2026.txt|
Alt+Backspace   cp notes.txt Documents/notes-2026.|
Alt+Backspace   cp notes.txt Documents/notes-|
```

For `Ctrl+W` a word is everything back to a space, so a whole path goes at once. For the `Alt` keys a word is a run of letters and digits, and every `/`, `.` and `-` is a border. `Alt+B` and `Alt+F` use the same borders, which makes them good for walking along a path.

## deeper
A key reaches bash as bytes, and you know what bytes are. A letter key sends its ASCII number. `Ctrl` with a letter sends that letter's place in the alphabet: `Ctrl+A` is the byte 1, `Ctrl+E` is 5, `Ctrl+W` is 23. Those are the numbers below 32 that ASCII keeps for orders. `Alt` with a key sends two bytes: 27, the byte of `Esc`, then the key. So pressing `Esc` and then `b` does the same as `Alt+B`.

```picture
 key         bytes     at the prompt, readline ...
 a           61        puts an a on the line
 Ctrl+A      01        moves the cursor to the start
 Alt+B       1b 62     moves back one word
 Tab         09        completes       (Ctrl+I is the same byte)
 Enter       0d        hands the line to bash   (so is Ctrl+M)

 while a program runs, readline is not reading:
 Ctrl+A      01        the program gets the byte; the screen shows ^A
 Ctrl+C      03        the kernel turns it into the signal INT
```

You can see a key's bytes: `Ctrl+V` makes readline put the next key on the line as it is, without obeying it. `Ctrl+V` then `Ctrl+A` shows `^A`.

The table explains what `Ctrl+C` does in two places. While `sleep` runs, the kernel makes the byte 3 into INT for the foreground job, as in the lesson on signals. At the prompt, bash is the foreground and has prepared an answer of its own: drop the line. And `Ctrl+D` is no signal at all. It is the byte 4, which means "end of input" to whatever is reading the keyboard; with text on the line, readline uses it to delete the character under the cursor.

The store keeps more than one piece. Kills made one after another are joined into a single piece: two presses of `Ctrl+W` and one `Ctrl+Y` bring back both words. A kill made after you moved or typed starts a new piece. `Ctrl+Y` pastes the newest, and `Alt+Y` straight after it swaps in the one before.

One key belongs to neither readline nor bash. `Ctrl+S` tells the kernel to stop showing output on this terminal. Keys you type are still received, but nothing appears, and the terminal looks frozen. `Ctrl+Q` lets the output through again.

readline is a shared piece: other programs that ask you for a line use it too, among them `python3` and `psql`, so these keys work at their prompts.

## exercise
Use only keys of this lesson: no arrows, no mouse.

1. Type `echo hello world` and do not press `Enter`. Change the line to `echo world hello`, then run it. Write down the keys you used.
2. Type `ls /usr/share/void-artwork` without `Enter`. Predict what is left after one `Ctrl+W`. Bring the text back, then predict what is left after one `Alt+Backspace`.
3. Type `echo one two three`. Press `Ctrl+W` twice, then `Ctrl+A`, then `Ctrl+Y`. Predict the line before you look.
4. Change one thing: type `echo one two three` again, press `Ctrl+W`, then `Ctrl+A`, then `Ctrl+E`, then `Ctrl+W`. Now what does `Ctrl+Y` paste, and what does `Alt+Y` do next?

```hint
Ctrl+W keeps what it cuts, and Ctrl+Y pastes where the cursor stands. For steps 3 and 4: kills that follow each other directly are joined; a move between them starts a new piece.
```

```answer
1. Ctrl+W     kills world:              echo hello |
   Alt+B      back one word:            echo |hello
   Ctrl+Y     pastes before hello:      echo world|hello
   Space      then Enter prints:        world hello
   Other orders work. readline also has Alt+T, which swaps the two
   words around the cursor in one press.

2. Ctrl+W leaves   ls |          the whole path, back to the space.
   Ctrl+Y brings it back.
   Alt+Backspace leaves   ls /usr/share/void-|
   only artwork goes: the - is a border for the Alt keys.

3. two three echo one
   The two kills followed each other, so they were joined, and Ctrl+Y
   pasted both words at the start. Press Ctrl+C to drop the line.

4. Ctrl+Y pastes two, the newest kill: moving between the kills kept
   them apart. Alt+Y then replaces it with three, the older one.
```

## quiz
```quiz
q: In bash the line is `cp a.txt Documents/b-2026.txt` with the cursor at the end. What is left after Ctrl+W, and what after Alt+Backspace? Why do they differ?
a: Ctrl+W leaves `cp a.txt `: it kills back to the nearest space. Alt+Backspace leaves `cp a.txt Documents/b-2026.`: for it a word is a run of letters and digits, and `.`, `-` and `/` are borders.
```

```quiz
q: You have typed a long command in bash and notice that another command must run first. How do you set the line aside and get it back without retyping it?
a: Ctrl+U at the end of the line kills all of it into readline's store. Run the other command, then press Ctrl+Y: the killed line is pasted back.
```

```quiz
q: In a terminal, Ctrl+C at a bash prompt only clears the line, but Ctrl+C while `sleep 300` runs ends the program. Why are the results different?
a: Ctrl+C becomes the signal INT for whatever is in the foreground. `sleep` has no answer prepared, so the usual effect applies and it ends. bash at its prompt catches INT and answers by dropping the line.
```

```quiz
q: Text killed with Ctrl+K in bash does not appear when you paste in Firefox. Why not?
a: Killed text is kept in a store inside the bash process, which only Ctrl+Y reads. The desktop's clipboard is a separate thing; in the terminal it is reached with Ctrl+Shift+C and Ctrl+Shift+V.
```

```quiz
q: In a terminal you press Ctrl+S by habit, and afterwards nothing you type shows. What happened, and how do you undo it?
a: Ctrl+S told the kernel to stop output to this terminal. The keys are still received and commands still run, unseen. Ctrl+Q lets the output through again.
```

```quiz
q: What does Ctrl+D do in bash on an empty line, and what on a line with text?
a: On an empty line it means "end of input": bash ends and the terminal closes. With text on the line it deletes the character under the cursor.
```

## mistakes
- Pressing `Ctrl+U` when you meant `Ctrl+W`. The whole start of the line goes, not one word. `Ctrl+Y` brings it back.
- Thinking a second kill destroyed the first. It did not: `Ctrl+Y` pastes the newest piece, and `Alt+Y` right after it reaches the older ones.
- Expecting `Ctrl+Y` to paste what you copied in Firefox. That is the desktop's clipboard: paste it with `Ctrl+Shift+V`.
- Pressing `Ctrl+S` to save, out of habit. The terminal stops showing output and looks dead. Press `Ctrl+Q`.
- Trying these keys while a program runs. readline is not reading then, and the screen shows marks such as `^A`. Wait for the prompt.

## recap
- Before `Enter`, the line is text in bash's memory, and readline's keys change it by words and by halves of the line.
- `Ctrl+A` and `Ctrl+E` jump to the ends, `Alt+B` and `Alt+F` move by words.
- `Ctrl+W`, `Ctrl+U`, `Ctrl+K` and the `Alt` keys kill into a store inside bash; `Ctrl+Y` pastes from it.
- `Ctrl+W` stops at spaces; the `Alt` keys stop at every sign that is not a letter or digit.
- Keys are bytes: `Ctrl` keys are the numbers below 32, and `Ctrl+C`, `Ctrl+D` and `Ctrl+S` are handled outside the editor.

## next
Next: three tools that find things for you: `fd` for file names, `rg` for words inside files, and `fzf` to pick from a list.
