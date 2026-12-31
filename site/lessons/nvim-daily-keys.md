---
id: nvim-daily-keys
title: The daily keys, Space and a letter
part: programming
order: 780
minutes: 25
needs: [nvim-use-cases]
---
## idea
Count the keys of the last lessons: motions, verbs, three keys behind Space, `Ctrl+6`, and some that did their work unasked, such as the bracket that closed itself. Some are built into Neovim, some were made by a line of the config, some by a plugin. Two problems follow. Nobody can hold all of that as a list learnt by heart. And when a key does something you did not expect, you need a way to find out why.

One fact answers both: to Neovim, a key is an entry in a table.

```term keymap
an entry that binds a sequence of keys, in one mode, to an action. Each mode has a table of its own: `:nmap` lists the one for normal mode, `:imap` the one for insert mode.
```

When you press keys, Neovim looks in the table of the mode you are in. If an entry fits, its action runs. If none fits, the keys do what is built in. Because it is a table, it can be read and searched, and every entry can say in a few words what it does and which file made it.

The entries you will use most, sorted by where they come from. From the config, through the finder plugin:

```keys
Space f      find a file
Space g      find a line in all files
Space b      choose among the open buffers
```

Built into Neovim, for windows:

```term window
a view onto a buffer inside Neovim. The screen can be split into several, and two windows may show the same buffer. It is not a window of the desktop.
```

```keys
Ctrl+W v     split: a second window, to the right
Ctrl+W s     split: a second window, below
Ctrl+W h     go to the window on the left; j k l go down, up, right
Ctrl+W q     close this window
Ctrl+W o     close all windows but this one
```

From the completion plugin, in insert mode, while its list of proposals is open:

```keys
Ctrl+N       the next proposal; Ctrl+P the one before
Ctrl+Y       yes: take the marked proposal
Ctrl+E       close the list and keep what you typed
```

From the plugin for pairs and surroundings:

```keys
saiw)        put brackets around the word: sa is a verb, iw its thing
sd)          take the brackets away again
sr)]         replace the round brackets by square ones
```

Two helpers have no key at all. Brackets and quotes close themselves as you type them. And in a git repository, the column at the left edge marks each line that differs from the last commit.

## example
Ask the table about a key you know from the lesson on grammar. In `~/code/nvim`, open `trip.py` and type:

```keys
:verbose nmap gcc Enter    what gcc is bound to, and who bound it
Enter                      the answer goes away
```

```output
n  gcc         * <Lua 14>
                 Toggle comment line
	Last set from Lua (run Nvim with -V1 for more details)
```

`n` is the mode, `gcc` the keys, and `<Lua 14>` says the action is a Lua function; the number may differ. The second line is the entry's description. `Last set from Lua` without a file name means Neovim made it itself. Ask the same for `<Space>f` and the last line names `~/.config/nvim/init.lua`.

Searching the whole table is better than asking for one key. Predict what happens in a Neovim that was started a moment ago:

```keys
:FzfLua keymaps Enter    look at the bottom line
```

```output
E492: Not an editor command: FzfLua keymaps
```

The command does not exist yet. The lesson on the config explained it: the finder plugin is loaded by the first press of one of its three keys, and its commands come with it. So:

```keys
Space f                    the file list opens, and the plugin with it
Esc                        close the list
:FzfLua keymaps Enter      every entry: mode, keys, description
surround                   only the entries about surroundings are left
Esc                        close
```

Now let the completion list type for you. Add a line at the end of the file:

```keys
G              the last line
o              a new line, in insert mode
print(to       a list opens; total is marked, and a ) is there already
Ctrl+Y         the line reads print(total()) with the cursor inside
ni             the list offers nights first
Ctrl+Y         print(total(nights))
Esc            normal mode
dd             the practice line is gone again
```

Twenty characters, typed with twelve keys, and the two names cannot be misspelt. Last, two windows:

```keys
Ctrl+W v       the window splits; both halves show trip.py
Space f        choose plan.txt: it opens in the half you are in
Ctrl+W h       the cursor is in the left half, in trip.py
Ctrl+W l       and back in the right half
Ctrl+W q       the right half closes; plan.txt is still a buffer
:qa!           leave; the practice line was not meant to stay
```

## deeper
How a press is looked up:

```picture
 the table for normal mode (a few of its entries)

   keys        action                    made by
   <Space>f    open the file list        init.lua, for the finder
   <Space>g    open the line search      init.lua, for the finder
   gcc         comment the line          Neovim
   sa          add a surrounding         the mini plugin
   s           nothing                   the mini plugin

 you press Space    several entries begin with it, none is
                    Space alone: Neovim waits for the next key
 f within 1 second  <Space>f fits: its action runs
 no key in 1 second no entry fits: the built-in Space runs,
                    and the cursor moves one place right
```

The wait is the option `timeoutlen`, 1000 milliseconds. It exists because one entry's keys can be the beginning of another's, and Neovim cannot know which you mean until the next key comes or time runs out.

An entry hides the built-in key of the same name. Neovim has a built-in `s`, which deletes a character and enters insert mode. The plugin for surroundings needs `s` as the first key of `sa`, `sd` and `sr`, so it made an entry that binds `s` alone to nothing. On this PC `cl` does what `s` did: change one character to the right, in the grammar you know.

The tables are separate for each mode, which is how one key can mean two things. `:verbose imap (` shows an insert-mode entry made by the pairs helper: it types the bracket and its partner. In normal mode no entry exists for `(`, and the built-in motion runs.

The entry for `Space f` was made at start, by lazy.nvim, while the plugin behind it was not yet loaded. Its action is a small function that loads the plugin and then presses the key again. That is why the first use of the finder in a session takes a moment longer than the second.

The completion list is filled from several sources: the words in your buffers, file paths, and for code the language server, which is the subject of the next lesson. The first proposal is marked at once, so `Ctrl+Y` alone takes it.

One daily comfort has no key of its own: undo survives closing the file. The option `undofile` makes Neovim write each buffer's undo history into `~/.local/state/nvim/undo` when you save. On opening, Neovim checks that the file still has the content the history ends with. If another program changed the file in between, the history no longer fits and is dropped.

## exercise
1. Predict, then try in `trip.py`: press Space and wait two seconds. What moves, and why? Then press `s` and wait. Why does nothing happen?
2. Type `:verbose imap (`. Which file is named in the last line, although no line of that file mentions a bracket? Explain.
3. Put the cursor on `nights` in line 5. Make it `(nights)` with a surround key, then `[nights]`, then `nights` again, three commands in all. Leave with `:q!`.
4. In `~/code/nvim`, open `nvim undo.txt`, type the line `one`, and leave with `:wq`. Open it again, add the line `two` with `o`, and `:wq`. Open it a third time and press `u`. Predict what `cat undo.txt` shows after `:wq`.
5. Change one thing and predict again: add `two` once more in Neovim and save. Then, at the prompt, run `echo three >> undo.txt`. Open the file and press `u`. What does Neovim say, and why?
6. Open `plan.txt` and press `Ctrl+W v`. Predict: you delete a line in the left window with `dd`. What does the right window show? Try it, undo, and leave with `:qa`.

```hint
For step 1, look at the picture: which entry fits when only Space
came? For step 2, the line in init.lua loads a plugin, and the
plugin makes the entries. For step 5, the history describes how
to get from one content of the file to another. For step 6, ask
what a window is a view of.
```

```answer
1. After a second the cursor moves one place to the right. No
   entry is Space alone, so when the wait ended the built-in
   Space ran. s does nothing: there is an entry for s alone, and
   its action is nothing. Neovim waits a second first, because
   sa, sd and sr begin with s too.

2. The last line names ~/.config/nvim/init.lua. That file calls
   the setup function of the pairs helper, and the entry was
   made while that line ran. Neovim records the file that was
   running, not the plugin's own file.

3. saiw) gives (nights). sr)] gives [nights]. sd] gives nights.
   Each is a verb, then what it acts on: sa takes a thing and a
   sign, sr an old sign and a new one, sd a sign.

4. one. The u removed the line two, although Neovim had been
   closed in between: the history came from the undo file.

5. The file holds one, two, three. u does nothing and the bottom
   line says: Already at oldest change. The stored history ended
   with a file of two lines; the file now has three, so Neovim
   dropped the history instead of undoing into a wrong text.

6. The line vanishes in both. A window is a view onto a buffer,
   and both windows show the same buffer. There is one text, one
   [+] and one undo history; only the cursor and the scroll
   position belong to each window.
```

## quiz
```quiz
q: On this PC, pressing Space in Neovim's normal mode and then waiting moves the cursor one place right, about a second later. Pressing Space and quickly `f` opens a file list. What explains both?
a: Keys are looked up in a table. Several entries begin with Space, so after Space Neovim waits up to `timeoutlen`, one second, for the next key. With `f` the entry `<Space>f` fits and runs. With no key, nothing fits, and the built-in meaning of Space runs: one step right.
```

```quiz
q: In Neovim, how do you find out what a key combination is bound to and which file bound it, for example `gcc` in normal mode?
a: `:verbose nmap gcc`. The answer shows the mode, the keys, the action, the entry's description, and "Last set from" with the file that made it. `:verbose imap` asks the same for insert mode.
```

```quiz
q: In Neovim, `(` typed in insert mode inserts `()` on this PC, but `(` pressed in normal mode moves the cursor. How can one key do two things?
a: Each mode has a keymap table of its own. A plugin made an entry for `(` in the insert-mode table. The normal-mode table has no entry for it, so there the built-in motion runs.
```

```quiz
q: Two Neovim windows show the same file after `Ctrl+W v`. You type in one of them. What happens in the other, and why?
a: The same text appears there. A window is a view onto a buffer, and both show one buffer. The text, its unsaved state and its undo history exist once; each window has only its own cursor and scroll position.
```

```quiz
q: With Neovim's `undofile` option on, you close a file, change it with another program, and open it again. `u` says "Already at oldest change". Why was the undo history not used?
a: The stored history records steps back from the content the file had when Neovim wrote it. Another program changed the content, so those steps no longer fit the text. Neovim compares the two on opening and drops a history that does not match.
```

```quiz
q: In a freshly started Neovim on this PC, `:FzfLua keymaps` gives "Not an editor command", but after one press of Space f it works. Why?
a: The finder plugin is loaded lazily: at start only its three keys are made. The first press of one of them loads the plugin, and the plugin's own commands exist only from then on.
```

## mistakes
- Pressing Space and a letter in insert mode. It types a space and the letter. The entries are in the normal-mode table: press Esc first.
- Pausing between Space and the letter. After a second the wait ends, Space runs alone, and the letter then runs alone as well: `f` waits for a character to jump to. Press Esc and type the two keys together.
- Pressing Enter to take a proposal from the completion list. Enter starts a new line. `Ctrl+Y` takes the proposal, and `Ctrl+E` closes the list.
- Using `s` to replace a character, as other descriptions of the editor say. Here `s` begins the surround keys. Use `cl`.
- Closing a window with `:q!` to get rid of a split. If it was the last window on a changed buffer, the changes go with it. `Ctrl+W q` closes a window and refuses when work would be lost.

## recap
- A key is an entry in a table, one table for each mode; what has no entry does what is built in.
- `:verbose nmap keys` shows one entry and who made it, and `:FzfLua keymaps` searches all of them once the finder is loaded.
- After the first key of a longer entry, Neovim waits one second for the rest.
- Windows are views onto buffers: `Ctrl+W` and `v`, `s`, `h j k l`, `q`.
- In the completion list `Ctrl+Y` takes and `Ctrl+E` closes; `sa`, `sd`, `sr` are verbs for surroundings; undo outlives the session.

## next
Next: language servers, the separate programs that fill the completion list for code and mark mistakes before you run anything.
