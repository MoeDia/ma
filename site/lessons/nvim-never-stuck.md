---
id: nvim-never-stuck
title: Never stuck in the editor
part: programming
order: 80
minutes: 22
needs: [git-remote]
---
## idea
You have opened Neovim a few times by now, and followed the same spell each time: `i`, type, Esc, `:wq`. Without the spell the editor seems broken. Letters do not appear, lines vanish, and it will not close. Nothing is broken. Neovim makes two choices that other editors do not make, and once you know both, you can always tell where you are and how to get out.

The first choice is modes. Most of the time spent in an editor goes on moving about and changing text, not on typing new text. So Neovim gives the plain keys to that work, and typing gets a mode of its own.

The second choice is that you never edit the file itself.

```term normal mode
Neovim's resting mode: every key is a command, such as move, delete or undo. Nothing you press is typed into the text.
```

```term insert mode
the mode where keys type text. `i` enters it at the cursor, `a` after the cursor, `o` on a new line below. Esc leaves it.
```

```term buffer
Neovim's copy of a file, kept in memory. You edit the buffer; the file on the disk changes only when you write the buffer to it.
```

A colon in normal mode opens a command line at the bottom of the window, and Enter runs it. `:w` writes the buffer to the file. `:q` closes Neovim, but only if the buffer and the file are the same. `:wq` does both. `:q!` closes and throws the buffer away. `:e!` stays, throws your edits away, and loads the file into the buffer again.

In normal mode, `u` undoes the last change and `Ctrl+R` does it again. `x` deletes the character under the cursor and `dd` the whole line.

The status line at the bottom names the mode at its left end: Normal, Insert, Command. In a narrow window that shrinks to N, I, C. After the file's name, `[+]` means the buffer holds changes that are not in the file.

So being stuck comes down to two questions. Which mode am I in? Press Esc twice and the answer is normal mode, whatever it was before. Do I want the buffer kept? Then `:wq`. If not, `:q!`.

## example
Open a new file and follow the keys. Watch the left end of the status line, and the `[+]`:

```bash
mkdir -p ~/code/nvim && cd ~/code/nvim
nvim notes.txt
```

```keys
i                the status line says Insert: keys type text now
one Enter two    two lines of text; [+] appears after the name
Esc              the status line says Normal: keys are commands again
:w Enter         the bottom line reports 2L, 8B written; [+] is gone
o                a new line opens below, in insert mode
three            a third line; [+] is back
Esc              normal mode
```

A small list of words may appear while you type. It offers to finish the word; keep typing and it goes away. Now the case that surprises. The buffer has three lines and the file has two. Predict what `:q` does:

```keys
:q Enter         Neovim stays open and prints two red lines and a third
Enter            the message goes away; the three lines are still there
:q! Enter        Neovim closes
```

The message was:

```output
E37: No write since last change
E162: No write since last change for buffer "notes.txt"
Press ENTER or type command to continue
```

`:q` refused because closing would have lost the third line without asking. The last line of the message is Neovim waiting for you to have read it: Enter goes on. Then `:q!` said: yes, lose it. Check what reached the disk:

```bash
cat notes.txt
```

```output
one
two
```

Only what `:w` wrote. The third line lived in the buffer alone, and the buffer went with Neovim.

## deeper
Three things hold your text while you edit, and each command moves it between two of them:

```picture
 file on the disk            buffer in memory          the window
 notes.txt                   Neovim's copy             what you see

      ---- nvim notes.txt ---->   keys in insert mode,
      <-------- :w -----------    x, dd, u change only this
      --------- :e! --------->

      :q    closes if file and buffer are equal, refuses if not
      :q!   closes and drops the buffer
                                    |
                                    v  every few moments
                             swap file: unsaved changes, kept
                             in ~/.local/state/nvim/swap
```

The buffer is the reason `cat notes.txt` in another terminal shows the old text while you edit: the file has not changed yet. It is the same split as the working tree and the commits in git. Your work is in one place, the record in another, and one command copies between them.

The swap file is Neovim's protection against losing the buffer. While you type, Neovim keeps writing your unsaved changes to it. When Neovim closes in the normal way, the swap file is removed. If the terminal window is closed with Neovim still in it, or the power fails, the swap file stays. The next time you open that file, Neovim shows a full screen that starts with `E325: ATTENTION` and ends with a row of choices. `R` recovers the unsaved text into the buffer; write it with `:w`. The old swap file is still there, so the screen comes once more at the next opening: then `D` deletes it.

If the same file is already open in another Neovim, the second one prints a short warning that it is ignoring the other's swap file, and opens anyway. Two buffers of one file then exist, and whichever writes last wins. Close one of them.

`Ctrl+Z` is not undo here. As in the lesson on jobs, it pauses the program in front and gives you the prompt back. Neovim is still there, paused, buffer and all. `fg` brings it back.

Two more places look like being stuck, and both are normal mode with something extra open. `:help` splits the window in two: `:q` closes the half you are in. `q:`, typed by accident for `:q`, opens a list of your past commands: `:q` closes that too. When several things are open at once, `:qa` closes all of them, and `:qa!` closes all and drops every buffer.

When `:w` fails because the file is not yours to write, the buffer is still yours. `:w ~/copy.txt` writes it under another name, and nothing is lost.

## exercise
1. Predict first: in insert mode you type `:q`. Does Neovim close? Open the file with `nvim notes.txt`, press `G` to go to the last line and `o` to open a new one, and type `three:q`.
2. Repair it without leaving: press Esc, then `x` twice, and look at the line. Then save and leave with `:wq`, and check with `cat notes.txt`.
3. Predict, then try: open the file again and press `dd` twice. What does the status line show after the name? Now type `:e!` and Enter. What is in the buffer, and what will `:q` do now?
4. Predict, then try: open the file, press `G`, then `o`, type `four`, press Esc, and press `Ctrl+Z`. Where are you? Run `cat notes.txt`. Is `four` in it? Come back with `fg` and leave with `:q!`.
5. Change one thing and predict again: do step 4 up to Esc, but then close the terminal window with `Super+Shift+Q`. Is the line `four` lost for good? Open a terminal, `cd ~/code/nvim`, and open the file. Recover the line, save it, leave, and open the file once more to delete the swap file.

```hint
In insert mode every key types, the colon too. A command line starts
with a colon typed in normal mode. For step 4, the file changes only
at :w. For step 5, read the row of choices at the bottom of the
screen: R recovers, D deletes the swap file.
```

```answer
1. No. In insert mode the colon and the q are text: the line
   reads three:q.

2. Esc leaves the cursor on the q. The first x deletes the q and
   the cursor lands on the colon; the second x deletes that.
   After :wq the file holds one, two, three.

3. After the two dd, the buffer has one line and the status line
   shows [+]. :e! loads the file again: three lines, and no [+].
   :q closes without complaint, because buffer and file are equal.

4. Ctrl+Z pauses Neovim and the prompt returns, with a line that
   says Stopped. cat notes.txt shows one, two, three: four is in
   the buffer of the paused Neovim, not in the file. fg brings
   Neovim back with four still on the screen, and :q! drops it.

5. Not lost. Neovim was told that its terminal had gone, kept the
   swap file, and ended. Opening the file shows E325: ATTENTION
   and the choices:

   [O]pen Read-Only, (E)dit anyway, (R)ecover, (D)elete it, ...

   R, then Enter, and the buffer holds one, two, three, four, with
   [+]. :wq writes it. Open the file again: the same screen comes,
   because the old swap file is still there. D deletes it, and
   the file opens as usual. Leave with :q.
```

## quiz
```quiz
q: In Neovim you make changes, type `:q` and press Enter, and get "E37: No write since last change". What is Neovim telling you, and what are your two choices?
a: The buffer, Neovim's copy in memory, differs from the file on the disk, and closing would lose the difference. `:wq` writes the buffer to the file and closes; `:q!` closes and throws the changes away.
```

```quiz
q: You edit a file in Neovim for ten minutes without saving. In another terminal, `cat` shows the file's old content. Why?
a: Neovim edits a buffer, a copy of the file kept in memory. The file on the disk is changed only by `:w`. Until then every other program still reads the old file.
```

```quiz
q: In Neovim, keys you press are not typed into the text, and some make lines vanish. Which mode are you in, and how do you get to a known state?
a: Normal mode, where every key is a command. Press Esc twice to be sure you are in normal mode and nothing is half typed, then `u` to undo what the stray keys changed, and `i` when you want to type.
```

```quiz
q: The terminal window is closed by accident while Neovim holds unsaved text. Is the text gone? What happens when the file is opened again?
a: Usually not. Neovim keeps writing unsaved changes to a swap file, and that file stays when Neovim does not close in the normal way. Opening the file again shows the E325 screen; `R` recovers the text into the buffer, and `:w` saves it.
```

```quiz
q: In Neovim you press `Ctrl+Z` hoping to undo, and find yourself at the shell prompt. What happened, and how do you get back?
a: `Ctrl+Z` pauses the program in front and returns to the shell; Neovim is stopped, not closed, and still holds its buffer. `fg` brings it back. Undo is `u` in normal mode.
```

```quiz
q: What is the difference between `:q!` and `:e!` in Neovim?
a: Both throw away the changes in the buffer. `:q!` then closes Neovim. `:e!` stays open and loads the file from the disk into the buffer again, so you can start over from the last saved state.
```

## mistakes
- Typing `:q` or `:wq` in insert mode. It goes into the text. Press Esc first, and look at the left end of the status line when in doubt.
- `:q!` when you meant `:wq`. The changes are gone with no question, because the `!` is the answer to the question. Read the command line before Enter.
- `Ctrl+Z` for undo. Neovim is paused behind the prompt and looks closed. Type `fg`; undo is `u`.
- Closing the terminal window to get out. Unsaved text then lives only in a swap file, and the next opening greets you with the E325 screen. Leave with `:wq` or `:q!`.
- Opening a second terminal and the same file again because the first Neovim seemed stuck. Two buffers of one file overwrite each other. Go back to the first, press Esc twice, and leave it properly.

## recap
- Neovim has modes: in normal mode keys are commands, in insert mode they type. Esc always leads back to normal mode.
- You edit a buffer in memory. `:w` writes it to the file, `:q` closes only if the two are equal, `:q!` drops the buffer, `:e!` loads the file again.
- The status line shows the mode on the left and `[+]` when the buffer has unsaved changes.
- Unsaved changes are also kept in a swap file, so a closed window or a power cut need not lose them.
- `Ctrl+Z` pauses Neovim and `fg` brings it back; undo is `u`.

## next
Next: your first print, the first thing a Python program says, written in this editor.
