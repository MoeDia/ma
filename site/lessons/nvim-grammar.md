---
id: nvim-grammar
title: Verbs and things: the editor's grammar
part: programming
order: 752
minutes: 28
needs: [nvim-moves]
---
## idea
The last lesson gave you about twenty ways to name a place. Now you want to do things to text: delete it, replace it, copy it, indent it. An editor could have one command for each job: delete a word, delete to the end of the line, copy a paragraph, replace what is inside the quotes. Twenty places and a handful of jobs make more than a hundred commands to learn, and each new job adds twenty more.

Neovim does not work that way. It has a few verbs and many things, and any verb joins with any thing. You already know one sentence of this language: `dd`.

```term operator
a key that says what to do to a piece of text, and then waits to be told which piece: `d` deletes, `c` changes (deletes, then enters insert mode), `y` copies.
```

After an operator comes the thing it acts on. The first kind of thing you know already: every motion. `dw` deletes from the cursor to where `w` would go. `d$` deletes to the end of the line, `dG` to the end of the file, `dt,` up to the next comma.

The second kind does not depend on where in it the cursor is.

```term text object
a piece of text named by its shape: a word, a quoted string, the inside of a pair of brackets, a paragraph. It is written with `i` (inner: the content only) or `a` (around: the content and what wraps it), then a sign for the shape.
```

The verbs:

```keys
d c y           delete, change, copy
> <             indent more, indent less
gU gu           to capitals, to small letters
gc              turn into a comment, or back
```

The things a verb can take:

```keys
w $ G t,        a motion: from the cursor to that place
iw aw           the word under the cursor; aw takes a space with it
i" a"           inside the quotes; a" takes the quotes too
i( a(           inside the brackets; the same with [ and {
ip ap           the paragraph: the lines up to the next empty line
it at           inside a pair of tags, for the web lessons later
```

Three more rules complete the language. An operator typed twice acts on the cursor's line: `dd`, `cc`, `yy`, `>>`. A count multiplies: `d3w` deletes three words, `3dd` three lines. And `.` repeats the last change, whole, at the place where the cursor is now.

## example
Work on a copy, so `trip.py` stays as it is:

```bash
cd ~/code/nvim
cp trip.py verbs.py
nvim verbs.py
```

First, a verb with a text object. The object is found around the cursor, so any place inside it will do:

```keys
5G             line 5
f9             the cursor is on the 9 of 95
ciw            the 95 is gone and the status line says Insert
90 Esc         the list reads [80, 90, 80]
7G             line 7
0              the start of the line
ci"            hotel is gone; the cursor is between the quotes
rooms Esc      the line reads print("rooms", total(nights))
f(             the bracket after total
di(            total() : the inside is deleted
u              back
da(            total : the brackets went too
u              back
```

`ci"` worked from the start of the line: when the cursor is not inside quotes, it takes the next pair on the line. Now the dot. Change a name once, then repeat the change somewhere else:

```keys
5G             line 5
0              the cursor is on nights
ciw            nights is gone
rooms Esc      rooms = [80, 90, 80]
7G             line 7
$              the last bracket
2h             the s of nights
.              total(rooms) : the same change, here
```

The dot did not move the cursor to line 5 and it did not type `ciw`. It replayed "change the word under the cursor to rooms". Bigger things work the same way:

```keys
5G             line 5
gcip           all four lines of this paragraph become comments
u              back
gg             line 1
dap            the function and the empty lines after it are gone
u              back
```

The case that surprises. Put the cursor inside a word, not at its start, and predict what `dw` leaves behind:

```keys
6G             line 6
0              the f of food
l              the first o
dw             the line reads f= [30, 25, 40]
u              back
diw            only the word went: a space, then = [30, 25, 40]
u              back
```

`dw` is a verb with a motion: it deleted from the cursor to where `w` lands, the start of the next word, so the `f` stayed and the space went. `diw` is a verb with a text object: the whole word, wherever the cursor is in it, and nothing else. Save with `:wq` and run the result:

```bash
python3 verbs.py
```

```output
rooms 250
food 95
```

## deeper
Why this is worth more than a list of commands:

```picture
  count     verb        thing
 --------  ---------   --------------------------------------------
            d           w  b  e  $  0  ^      motions: from the
   2        c           j  k  G  gg  }  {     cursor to that place
   3        y           f,  t)  %
   ...      >  <
            gU  gu      iw  aw  i"  a"  i(    text objects: the
            gc          a(  i[  i{  ip  ap    whole thing around
                                              the cursor
            (twice)     the cursor's line

  8 verbs x 25 things = 200 commands from 33 pieces
```

A new verb costs one key to learn and works with every thing at once. That holds for verbs a plugin adds. The surround keys of a later lesson are such a verb, and they take `iw` or `ip` without having been told about either.

After an operator, Neovim is in a state of its own: it waits for a thing, and keys mean something else there. `i` does not start insert mode and `a` does not append. They begin a text object. Esc cancels a half-typed command.

Motions are of two kinds for an operator. `w`, `$` and `f` work by characters. `j`, `k`, `G` and `gg` work by lines: `dj` deletes the cursor's line and the one below, both whole, wherever the cursor stands in the line. That is also why `yy` and `p` put a whole line below, and `yiw` and `p` put a word after the cursor: the register remembers which kind it holds, the `l` in the list that `:reg` showed.

The dot stores three parts: the verb, the thing, and any text you typed before Esc. It stores no position. `ciw`, a new name, Esc, and then a dot on each other use of the name is a rename by hand, with your eyes on every place it happens.

```term visual mode
a mode that marks text first and takes the verb second. `v` starts it by characters and `V` by lines; motions and text objects grow the marked area; then one operator acts on it. Esc leaves it.
```

Visual mode is the same language in the other order: `vi(` then `d` does what `di(` does. Use it to see what a thing covers before you act, or for a piece that no single thing names.

One form is irregular. `cw` changes to the end of the word and leaves the space, as `ce` does, although `dw` takes the space.

## exercise
Open `verbs.py` again. After each try in step 1, press `u`.

1. Go to line 8 with `8G`, then `0`, then `8l`: the cursor is on the first `o` of the first `food`. Predict what the line looks like after each of these, then try: `dw`, `diw`, `da"`, `dt,`, and `D`, which is short for `d$`.
2. Rename `food` to `meals` in all three places with one `ciw` and two dots.
3. Replace the three numbers of that list by `35, 20` with one command and the typing.
4. Predict, then try on line 5: how many lines does `d2j` delete? Undo it.
5. Change one thing and predict again: put the cursor inside `total(meals)` on line 8 and compare `ci(` with `ca(`. Press Esc and `u` after each.
6. Predict, then try: press `gcc` on line 5, then `j`, then the dot. Undo both. Then run `python3 verbs.py` after `:wq`.

```hint
A motion deletes from the cursor to the place; an object deletes
the whole thing. Inner leaves the wrapping, around takes it. For
step 2, the dot needs the cursor anywhere inside the next food.
For step 4, j is a motion by lines, and the count belongs to it.
```

```answer
1. dw     print("f", total(food))     from the cursor to the next
                                      word, which starts at the "
   diw    print("", total(food))      the whole word
   da"    print(, total(food))        the string with its quotes
   dt,    print("f, total(food))      up to the comma, not past it
   D      print("f                    to the end of the line

2. 6G, 0, ciw, meals, Esc changes line 6. Then 8G, 0, f" and l
   put the cursor in the first food of line 8: press the dot.
   Then $ and 2h reach the second: press the dot again.

3. 6G, 0, f3, then ci[ and 35, 20 and Esc. The line reads
   meals = [35, 20]. Any place inside the brackets will do.

4. Three: the cursor's line and two below. j works by lines, so
   d takes whole lines, and the count 2 makes j go two lines.

5. ci( leaves total() with the cursor between the brackets, in
   insert mode. ca( leaves total, with the brackets gone too.

6. gcc turns line 5 into  # rooms = [80, 90, 80]. The dot does
   the same to line 6: the last change was "comment this line".
   After the undo, python3 verbs.py prints:

   rooms 250
   meals 55
```

## quiz
```quiz
q: In Neovim's normal mode the cursor is on the `r` of `price` in the text `price = 40`. What is left after `dw`, and what after `diw`? Why do they differ?
a: After `dw` the line is `p= 40`: `d` with a motion deletes from the cursor to where the motion lands, here the start of the next word. After `diw` it is ` = 40`: `iw` is a text object, the whole word under the cursor wherever the cursor is in it.
```

```quiz
q: Neovim has operators such as `d`, `c` and `y`, and things such as `w`, `i"` and `ap`. You learn a new operator, `gU`, which makes capitals. Without being told, how do you make a whole paragraph capitals, and why can you know?
a: `gUap` or `gUip`. Every operator takes every motion and every text object; the operator only says what to do, and the thing says to which text. A new operator therefore works with all the things already known.
```

```quiz
q: In Neovim you type `ciw`, then `total`, then Esc. You move to another word and press `.`. What happens, and what exactly did the dot remember?
a: The word under the cursor is replaced by `total`. The dot remembers the last change as a whole: the operator `c`, the text object `iw`, and the text typed before Esc. It remembers no position, so it acts where the cursor is now.
```

```quiz
q: In Neovim the cursor is in the middle of a line and you press `dj`. Two whole lines vanish, not the text from the cursor to the place below it. What rule explains that?
a: `j` is a motion that works by lines, as `k`, `G` and `gg` are. An operator with such a motion takes every line from the cursor's line to the target line, whole. Motions such as `w`, `$` and `f` work by characters instead.
```

```quiz
q: In Neovim, what is the difference between `ci(` and `ca(` with the cursor inside `sum(a, b)`?
a: `ci(` deletes `a, b` and leaves `sum()` with the cursor between the brackets in insert mode: `i` means inner, the content only. `ca(` deletes the brackets too and leaves `sum`: `a` means around, the content with its wrapping.
```

```quiz
q: In Neovim, how is `vi"` followed by `d` related to `di"`, and when is the first form the better one?
a: They delete the same text. Visual mode takes the thing first and the operator second, and marks the text on the screen in between. It is better when you want to see what will be affected before acting, or when the piece is not one that a single motion or object names.
```

## mistakes
- Using `dw` in the middle of a word to delete the word. The start of the word stays, because a motion begins at the cursor. Use `diw`, or `daw` to take a space with it.
- Pressing `i` or `a` after an operator and expecting insert mode. After `d`, `c` or `y` those keys begin a text object. If a command is half typed and you are unsure, press Esc and start it again.
- Repeating with the dot after only moving. The dot repeats the last change, not the last motion. Make the change once with a text object, so it fits the next place too.
- Changing text with `d` and then `i`. It works, but the dot then repeats only the typing. `c` does both in one change, and one dot repeats both.
- Counting characters for `d5l` or holding `x`. Name the thing instead: `dt)`, `diw`, `di"`. The command then says what you mean, and the dot can reuse it on a longer or shorter piece.

## recap
- Neovim's commands are sentences: an operator (`d`, `c`, `y`, `>`, `gU`, `gc`), then a thing, which is a motion or a text object.
- A motion acts from the cursor to a place; a text object (`iw`, `i"`, `a(`, `ip`) acts on the whole thing around the cursor.
- An operator typed twice takes the line, a count multiplies, and `.` repeats the last change where the cursor is.
- Motions by lines make the operator take whole lines.
- Visual mode is the same language with the thing first, so you see it before you act.

## next
Next: finding and changing text across a whole file, where a search becomes one more motion and one command edits every line that matches.
