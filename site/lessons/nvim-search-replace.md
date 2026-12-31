---
id: nvim-search-replace
title: Find and change across a file
part: programming
order: 756
minutes: 28
needs: [nvim-grammar]
---
## idea
A name is used in forty places of a file and must change in all of them. With what you have, you can change it once and press the dot at each other place, but you must still reach every place, and you must not miss one. Two things are lacking: a way to jump to the next place where some text occurs, and a way to change every such place in one go.

The first is the search.

```term search
`/` and a pattern, then Enter, moves the cursor to the next place the pattern matches. The pattern stays set until you search for another.
```

```keys
/train Enter    forward to the next train
?train Enter    the same, backwards
n               the next match, in the same direction
N               the next match the other way
*               search for the word under the cursor
Ctrl+L          take the marking of the matches off the screen
```

A search is a motion. It can be used alone, with an operator in front, and together with the dot: `n` goes to the next place, `.` repeats the change there.

The second is a command you have met outside the editor. In the lesson on sed, `sed '2,4s/hotel/room/g'` changed text on lines 2 to 4 of a stream. Neovim's command line understands the same sentence, and runs it on the buffer.

```term substitute
the command `:s/pattern/new/`: on the cursor's line, replace the first match of the pattern with the new text. The flag `g` after the last slash replaces every match on a line, and `c` asks at each one.
```

```term range
the lines a command line command works on, written in front of it: `5` is line 5, `2,4` lines 2 to 4, `.` the cursor's line, `$` the last line, `%` every line.
```

So `:%s/hotel/room/g` changes every `hotel` in the file. Leaving parts out narrows it: without `%`, only the cursor's line; without `g`, only the first match on each line.

The pattern in both is a regular expression, as in the lesson on them. This is its weak point as well: a pattern matches a shape, not a meaning. The example shows where that bites.

## example
Type this file in `~/code/nvim` as `plan.txt`, and save it with `:w`:

```text
Trip plan
day 1: train to Kyoto, hotel 80
day 2: Kyoto temples, hotel 95
day 3: train to Osaka, hotel 80
Total: three nights
packing: passport, charger, train pass
```

Press `gg` and search. Watch the right end of the bottom line:

```keys
/train Enter   line 2, on train; the bottom line shows [1/3]
n              line 4: [2/3]
n              line 6: [3/3]
n              line 2 again: a W before the count says it went round
```

Now a change at some of the matches, with the dot from the last lesson. The cursor is on `train` in line 2:

```keys
ciw            train is gone
bus Esc        day 1: bus to Kyoto, hotel 80
n              the next train, in line 4
n              skip that one: line 6
.              packing: passport, charger, bus pass
u              undo the last change
u              undo the first: the file is as you typed it
```

Search, look, decide, dot. That is the careful way. The fast way changes all at once. While you type the next command, the text on the screen already shows what it will do:

```keys
:%s/hotel/room/g Enter   three lines change
u                        one u takes the whole command back
:2,3s/hotel/room/ Enter  only lines 2 and 3 change
u                        back
```

After the first command the bottom line reported:

```output
3 substitutions on 3 lines
```

The case that surprises. The `pass` in line 6 should be called a ticket. Predict what this does to the line before you press Enter:

```keys
:%s/pass/ticket/g Enter   look at line 6
```

```output
packing: ticketport, charger, train ticket
```

The passport became a `ticketport`. The pattern `pass` is four letters, and those four letters also begin `passport`. Press `u`. To match the word only, say where it must begin and end: `\<` is the start of a word and `\>` its end.

```keys
:%s/\<pass\>/ticket/g Enter   packing: passport, charger, train ticket
u                             back
```

When you are not sure of a pattern, let Neovim ask at each match. The bottom line then shows a question, and `y` or `n` answers it:

```keys
:%s/train/bus/gc Enter   the first train is marked
y                        changed; the second is marked
n                        left alone; the third is marked
y                        changed, and the command is done
:q!                      leave without saving
```

## deeper
The two command lines side by side:

```picture
 sed   '2,4  s/hotel/room/g'  plan.txt
 nvim  :2,4  s/hotel/room/g

        |    |   |     |   |
      range  |  pattern | flags
          command      new text

 sed    reads a file, prints a changed copy, has no undo
 nvim   changes the buffer; u undoes; the file changes at :w
```

One difference matters. In sed, an address may be a pattern: `/train/d` deletes every line that holds `train`. In Neovim that needs a command of its own:

```term global command
`:g/pattern/command` runs a command line command on every line the pattern matches. `:v/pattern/command` runs it on every line it does not match.
```

`:g/train/d` deletes the lines with `train`. `:g/hotel/` with no command prints them, which is `grep` inside the editor. The command may be `normal` followed by keys, so every sentence of the last lesson can run on many lines: `:g/^day/normal A euros` appends to each line that starts with `day`.

Patterns are the regular expressions you know, with one change in how they are written. As typed, only `.`, `*`, `[ ]`, `^`, `$` and classes such as `\d` and `\w` have their special meaning. `+`, `?`, `( )`, `{ }` and `|` are plain characters unless a backslash stands in front: one or more digits is `\d\+`. Starting a pattern with `\v` turns this round, and it then reads as in Python: `\v(\d+)$`. In the new text, `&` stands for the whole match and `\1` for the first group.

This PC's config sets `ignorecase` and `smartcase`. A pattern in small letters matches capitals too: `/total` finds `Total`. A pattern with a capital in it matches exactly as written. The rule guesses what you mean from how carefully you typed.

Marked lines give a range without numbers. Select lines with `V` and a motion, then press `:`. Neovim writes `:'<,'>` for you, the range "from the first marked line to the last", and you type the `s` command after it.

Two things the search has in common with what you know. `n` is a jump, so `Ctrl+O` goes back. And a search is a motion, so `d/Total` and Enter deletes from the cursor up to the match.

## exercise
Open `plan.txt` again. After each step, undo with `u` unless told otherwise.

1. Predict the count at the right of the bottom line for each search, started from `gg`: `/to`, then `/To`, then `/\<to\>`. Then try them.
2. The prices are the numbers at the end of lines 2 to 4. With one command, write ` euros` after each. Which pattern means "digits at the end of a line"? Keep this change.
3. With one command, change `hotel` to `hostel` on lines 3 and 4 only. Keep it.
4. Predict, then run: `:v/day/d`. Which lines are left? Undo it.
5. Change one thing and predict again: `:g/day/d`. Which lines are left now? Undo it.
6. Without changing anything, show all lines that hold a number. Then leave with `:q!`.

```hint
For step 1, think of smartcase, and of the to inside Kyoto. For
step 2, \d\+ is one or more digits, $ is the end of the line, and
& in the new text stands for what was matched. For step 6, :g
with no command after the pattern prints the lines.
```

```answer
1. /to shows [1/5]: the two words to, the end of Kyoto twice, and
   the start of Total, because a pattern in small letters matches
   capitals too. /To shows [1/1]: with a capital in the pattern
   the match must be exact, and only Total has To. /\<to\> shows
   [1/2]: only the whole word to.

2. :%s/\d\+$/& euros/   reports 3 substitutions on 3 lines:

   day 1: train to Kyoto, hotel 80 euros
   day 2: Kyoto temples, hotel 95 euros
   day 3: train to Osaka, hotel 80 euros

   The 1, 2 and 3 after day are digits too, but they are not at
   the end of a line, so $ kept them out. With \v it is written
   :%s/\v\d+$/& euros/

3. :3,4s/hotel/hostel/   Lines 3 and 4 say hostel, line 2 still
   says hotel. No g is needed with one match on a line.

4. Only the three lines that start with day. :v runs the command
   on every line that does not match.

5. Trip plan, Total: three nights, and the packing line. :g runs
   d on every line that does match day.

6. :g/\d/   prints lines 2, 3 and 4 below the text. Enter closes
   the list. Nothing changed, so :q would leave as well.
```

## quiz
```quiz
q: In Neovim, `:%s/in/on/g` is meant to change the word `in` to `on`, but afterwards `print` reads `pront`. Why, and how is the command written so that only the word changes?
a: The pattern is the two letters `in`, and they also occur inside other words; a pattern matches a shape, not a meaning. `:%s/\<in\>/on/g` matches only where a word begins and ends around them. The flag `c` would ask at each match instead.
```

```quiz
q: What do the `%` and the `g` do in Neovim's `:%s/old/new/g`, and what happens when each is left out?
a: `%` is the range "every line"; without it the command works on the cursor's line only. `g` is the flag "every match on a line"; without it only the first match on each line is replaced.
```

```quiz
q: In Neovim you search with `/day`, change the word with `ciw` and new text, and want the same change at some of the other matches but not all. Which two keys do the rest, and why does that work?
a: `n` and `.`. `n` jumps to the next match of the pattern, which stays set. The dot repeats the last change, the `ciw` with its text, where the cursor is. Pressing `n` without the dot skips a match.
```

```quiz
q: With Neovim's options `ignorecase` and `smartcase` both on, what does `/total` find, and what does `/Total` find?
a: `/total` finds `total`, `Total` and `TOTAL`: a pattern in small letters ignores case. `/Total` finds only `Total`: one capital in the pattern makes the search exact. The options take the capital as a sign that you care about case.
```

```quiz
q: `sed '/draft/d' notes.txt` prints the file without the lines that hold `draft`. Which Neovim command does that to the buffer, and what does the buffer have that sed's output lacks?
a: `:g/draft/d`. The global command runs `d` on every line the pattern matches. The change is made in the buffer, so `u` undoes all of it at once, and the file on the disk is untouched until `:w`.
```

```quiz
q: In a Neovim pattern, `\d+` does not match `42`, but `\d\+` and `\v\d+` do. What is the rule?
a: As typed, `+` is a plain plus sign in Neovim's patterns; it means "one or more" only with a backslash in front. `\v` at the start of a pattern turns that round for the signs `+ ? ( ) { } |`, so the pattern reads as in Python.
```

## mistakes
- Forgetting the `%`. `:s/old/new/g` changes the cursor's line only, and the rest of the file stays. Undo with `u` and type the range.
- Replacing a short pattern everywhere without looking. It also matches inside longer words. Search for it first with `/` and read the count, or add `\<` and `\>`, or use the flag `c`.
- Writing `+`, `(` or `|` as in Python and getting no match. In Neovim they need a backslash, or a `\v` at the start of the pattern.
- Typing `/` and a pattern in insert mode. It lands in the text. Press Esc first; a search starts from normal mode.
- Trusting "3 substitutions" without reading the three lines. The count says how many, not whether they were the right ones. Look, and remember that one `u` takes the whole command back.

## recap
- `/pattern` jumps to the next match, `n` and `N` go on, and `*` searches for the word under the cursor.
- `:range s/pattern/new/flags` is sed's command run on the buffer: `%` for every line, `g` for every match on a line, `c` to be asked.
- A pattern matches letters, not meanings: `\<` and `\>` hold it to whole words.
- `:g/pattern/command` runs a command on every matching line, and the command may be normal-mode keys.
- Everything happens in the buffer: one `u` undoes a whole command, and the file changes only at `:w`.

## next
Next: a project that keeps a diary in git, one branch a day, where the edits are made with the moves, verbs and searches of these lessons.
