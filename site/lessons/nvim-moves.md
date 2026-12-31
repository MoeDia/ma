---
id: nvim-moves
title: The editor's moves
part: programming
order: 750
minutes: 25
needs: [nvim-his-config]
---
## idea
Your eyes are on the place you want to change long before the cursor is. So far the cursor has got there by `G`, the arrow keys, or a held `j`. Holding a key is slow and hard to aim: you overshoot, come back, and lose the thought you had. The problem is to say where to go, not how far to walk.

Normal mode solves it with a small set of keys that each answer the question "where to?" in a different unit of text: a character, a word, a line, a block, the file.

```term motion
a key, or two, that moves the cursor to a place named by the text itself: the next word, the end of the line, the matching bracket, the last line.
```

```keys
h j k l      left, down, up, right
w b e           next word, back a word, end of the word
0 ^ $           line start, first character that is not a space, line end
f(           forward on this line to the next ( ; any character works
;            the same f again
gg G            first line, last line
12G          line 12
{ }             back or forward to the next empty line
%            from a bracket to its partner
Ctrl+D       half a screen down; Ctrl+U goes up
Ctrl+O       back to where the last jump started
```

```term count
a number typed before a command. `3w` goes three words on, `5j` five lines down. Before `G` it is a line number.
```

The settings you read in the last lesson help you aim. With `relativenumber`, every line shows its distance from the cursor, so the number you read at the left is the number you type before `j` or `k`.

Whole lines have keys of their own, and you know one already. `dd` deletes a line, `yy` copies one without deleting, and `p` puts the line back below the cursor (`P` above it). A count works here too: `3dd` takes three lines.

```term register
a named place where Neovim keeps text that was deleted or copied, so that `p` can put it back.
```

A deleted line is not gone: `dd` moves it into a register. So `dd`, then a motion, then `p` is how a line travels.

Why these letters? `h j k l` lie under the right hand where it rests, so moving never takes a hand off the letters.

## example
Type this file. The next two lessons use it again:

```bash
cd ~/code/nvim
nvim trip.py
```

```python
def total(prices):
    return sum(prices)


nights = [80, 95, 80]
food = [30, 25, 40]
print("hotel", total(nights))
print("food", total(food))
```

Save with `:w`, press `gg` and then `0`: the cursor is on the `d` of `def`. Follow the keys and check each landing place before the next:

```keys
w        the t of total
w        the bracket (
w        the p of prices
3b       three words back: the d of def again
$        the end of the line, on the colon
j        one line down, and still at the end of the line
^        the r of return, past the four spaces
G        the last line
Ctrl+O   line 1 again, where the jump began
5G       line 5, the nights
f9       the 9 of 95
%        the [ that opens the list
%        its partner, the ]
```

`w` stopped at the bracket, and `j` kept to the end of the line. The deeper part gives the rule for both. Now whole lines. Press `5G` and follow:

```keys
dd       the nights line is gone; the cursor is on the food line
p        nights comes back below food: the two lines changed places
u        the p is undone
u        the dd is undone: the file is as you typed it
```

The case that surprises. The cursor is on line 5 again, the nights line. Copy it, then delete the line below, then put:

```keys
yy       copies the nights line; nothing on the screen changes
j        down to the food line
dd       the food line is gone
p        predict first: which line appears?
```

The food line appears, not the nights line you copied. `p` puts back whatever was deleted or copied last, and the `dd` came after the `yy`. Your copy is not lost. Ask for it by name, then look at the registers:

```keys
"0p             the nights line appears: register 0 keeps the last copy
:reg " 0 1      shows three registers and what each holds
Enter           the list goes away
:q!             leave without saving: the file stays as it was
```

```output
Type Name Content
  l  ""   food = [30, 25, 40]^J
  l  "0   nights = [80, 95, 80]^J
  l  "1   food = [30, 25, 40]^J
```

## deeper
A word, to `w`, is a run of letters, digits and underscores, or a run of other signs. In `total(prices):` that makes four words: `total`, `(`, `prices` and `):`. That is why `w` stopped at the bracket. The capital forms `W`, `B` and `E` use a wider unit, everything between two spaces, so one `W` crosses `total(prices):` whole.

`j` and `k` remember the column you asked for, not the one you are in. After `$` the wish is "the end", so each `j` lands at the end of the next line however long it is. After `0` or `w` the wish is a column number, and a shorter line shows the cursor as far right as it can.

Motions are of two kinds. Small ones (`w`, `j`, `f`) are steps. Long ones (`G`, `gg`, a line number, `%`, `{` and `}`) are jumps, and Neovim writes the place you left into a list before each jump. `Ctrl+O` walks back through that list. So a long look elsewhere costs one key to return from.

The registers after the surprise in the example:

```picture
 you press      ""  (what p puts)    "0  (last copy)    "1  (last
                                                         deleted line)
 yy on nights   nights line          nights line        -
 dd on food     food line            nights line        food line

 p    puts ""        "0p  puts register 0        "1p  puts register 1
```

Every copy and every delete writes the register `""`, which is the one `p` reads. A copy also writes `"0`. A deleted line also goes into `"1`, and the older ones move on to `"2` up to `"9`, so the last nine deleted lines can be put back. A register's name is typed before the command: a double quote, then the name.

One line of the config ties `""` to the desktop: `clipboard = "unnamedplus"`. With it, `yy` and `dd` also write the clipboard you know from the clipboard lesson, and `p` reads it. A line you copy in Neovim can be pasted into Firefox with `Ctrl+V`, and text copied in Firefox arrives with `p`.

The option `scrolloff = 6` explains one more thing you may have seen: in the middle of a file the cursor never reaches the top or bottom edge of the window. Six lines stay visible beyond it, and the text scrolls instead.

## exercise
1. In `trip.py`, start from `gg`, then `0`. For each target, write down the fewest keys you can think of, then try them: the 25 on line 6; the last character of the file; the first empty line; and from there, back to where you were before.
2. Make `nvim sort.txt` with three lines: `c`, `a`, `b`. Put them in order using only motions, `dd` and `p`. Save with `:wq` and check with `cat sort.txt`.
3. Predict, then try in a new file `five.txt` with the lines `one` to `five`: the cursor is on `one` and you press `3dd`, then `G`, then `p`. What is the order now?
4. Change one thing and predict again: undo everything with `u`, go to `one`, and press `yy`, then `3dd`, then `G`, then `p`. Then press `"0p`. Which lines are in the file, in which order? Leave with `:q!`.

```hint
For step 1: a count before j or G reaches the line, f and a
character reaches a place on it. For steps 3 and 4: after dd the
cursor is on the line that moved up, p puts lines below the
cursor's line, and p reads the register that the last copy or
delete wrote.
```

```answer
1. One way each; yours may differ and be as good.
   5j then f2, or 6G then f2: the 25. Six keys for a place that
   takes twenty presses of the arrows.
   G then $: the last character of the file.
   } : the first empty line, line 3, if you start above it.
   Ctrl+O: back to where the jump with } began.

2. gg goes to c. dd takes it, and the cursor is on a. j goes to b.
   p puts c below b. cat sort.txt shows a, b, c.

3. four, five, one, two, three. 3dd takes one, two and three, and
   the cursor is on four. G goes to five, and p puts the three
   lines below it.

4. After yy, 3dd, G and p the order is the same as in step 3:
   four, five, one, two, three. The 3dd came after the yy, so p
   put the three deleted lines. "0p then puts the copied line
   below the cursor's line, which is the line one that p just
   put: four, five, one, one, two, three. Register 0 still held
   the copy, because a delete does not write it.
```

## quiz
```quiz
q: In Neovim you copy a line with `yy`, delete another line with `dd`, and press `p`. The deleted line appears, not the copied one. Why, and how do you get the copy?
a: `p` reads the unnamed register, and every copy and every delete writes it; the delete was the last to do so. A copy is also kept in register 0, which deletes do not touch, so `"0p` puts the copied line.
```

```quiz
q: In Neovim's normal mode the cursor is on the `t` of `total(prices):`. How many times must `w` be pressed to leave this text, and why not once?
a: Four times. To `w`, a word is a run of letters, digits and underscores, or a run of other signs, so the text holds four words: `total`, `(`, `prices` and `):`. The capital `W` uses everything between spaces as its unit and leaves in one press.
```

```quiz
q: In Neovim you press `$` on a long line and then `j` three times, over lines of different lengths. Where is the cursor on each line, and what rule decides it?
a: At the end of each line. `j` and `k` keep the column that was asked for, and `$` asks for "the end", not for a column number. After a motion such as `0` or `w`, they keep that column instead.
```

```quiz
q: With relative line numbers on, a line shows 7 at the left. Which keys take the cursor there, and what is the number before a key called?
a: `7j` if the line is below the cursor, `7k` if it is above. The number is a count: it is typed before a command and repeats it. The relative numbers show the distance, which is the count to type.
```

```quiz
q: In Neovim you press `G` to read the end of a long file. Which key takes you back to the line you came from, and why does it not work the same after `10j`?
a: `Ctrl+O`. Before a jump such as `G`, `gg`, a line number or `%`, Neovim writes the place you left into its jump list, and `Ctrl+O` goes back through it. `10j` is a step, not a jump, so nothing was written; `10k` undoes it.
```

```quiz
q: On this PC a line copied in Neovim with `yy` can be pasted into Firefox with Ctrl+V. Which setting makes that happen?
a: `clipboard = "unnamedplus"` in the config. It ties the register that `p` reads to the desktop's clipboard, so every copy and delete in Neovim also writes the clipboard, and `p` puts what another program copied.
```

## mistakes
- Typing motions in insert mode. They land in the text as letters. Look at the left end of the status line, press Esc, and remove them with `u`.
- Holding `j` or `l` to travel. It is slow and overshoots. Read the relative number and type a count, or name the place with `f`, `w`, `G` or `}`.
- Mixing up `p` and `P`. `p` puts a line below the cursor's line, `P` above it. If it lands wrong, press `u` and use the other.
- Copying a line, deleting something on the way, and then wondering why `p` puts the wrong text. The delete wrote the register too. Use `"0p` for the last copy.
- Pressing `u` many times in a panic. Each `u` undoes one change, and `Ctrl+R` does one again, so nothing is lost: go one step at a time and watch the text.

## recap
- A motion names a place in units of the text: a word, a line end, a character on the line, a bracket's partner, a line number, an empty line.
- A count before a command repeats it, and the relative numbers at the left show the count to type.
- `dd`, `yy` and `p` move and copy whole lines through registers; `p` puts what was deleted or copied last, and `"0p` the last copy.
- Long motions are jumps, and `Ctrl+O` goes back to where a jump began.
- The unnamed register is tied to the desktop's clipboard on this PC.

## next
Next: the editor's grammar, where each motion you now know becomes something a command such as delete or change can act on.
