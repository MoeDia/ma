---
id: typing-code
title: Typing code
part: typing
order: 40
minutes: 20
needs: [typing-daily]
---
## idea
Stages 13 to 27 of the typing practice are code: Bash, Python, git, this system's commands, the shell's signs, Lua, Neovim's command line, SQL, HTML, CSS, JavaScript, C and Rust. People who type sentences well often find that these stages cut their speed in half, and take it for a step back. The problem of this lesson is why code is a different job for the hands, and what to practise so that it stops being one.

Three things differ.

**The signs.** Sentences are letters and spaces with a comma now and then. Code is full of brackets, quotes, colons and dollars. Counted over the page's own lines, about 4 characters in every 100 are signs in the stages of sentences, and about 20 in every 100 in the stages of code.

**Shift.** Most signs sit on the upper half of a key. In the sentences about 3 characters in 100 need `Shift`. In the code it is about 16.

```term shifted character
a character that needs `Shift` held while its key is pressed: a capital letter, or the upper sign on a key, such as `(` on the key `9` or `"` on the key `'`. It takes two fingers, one on each hand.
```

**Exactness.** In a sentence a wrong letter is a wrong letter, and the reader still understands. In code one sign can change what the line means. You have seen it: `>` empties a file where `>>` adds to it, and `"$HOME"` is your folder where `'$HOME'` is six characters. The goal of the stage on the shell's signs says it: "one wrong sign changes the meaning."

So the order from the lesson on speed holds even more strongly here. Accuracy first, and expect a lower number: a line of code holds more finger movements than the page counts, since `Shift` is not counted as a press.

Two habits carry most of the weight. Hold `Shift` with the little finger of the hand that does not type the character. And treat the pairs and idioms of code as units, the way common words became units: `()`, `""`, `{}`, `==`, `->`, and whole commands such as `git status`.

## example
Two lines from the page, nearly the same length. The first is from the stage called sentences, the second from the Python stage. Under each, a `^` marks every character that needs `Shift`:

```text
Sit up straight and let your shoulders drop.
^

    print(f"{i:>3}: {word}")  # right-aligned
         ^ ^^ ^^ ^^ ^    ^^^  ^
```

The sentence has 44 characters: one needs `Shift`, and one, the full stop, is a sign. The line of Python has 45 characters: 12 need `Shift`, 13 are signs, and it begins with four spaces. On the page those four spaces are four presses of the space bar. `Tab` is not accepted there, and neither is `Enter`: a line is done when its last character is right.

Look at where the marks fall. `(`, `"`, `{`, `:`, `>`, `}` and `)` are all typed by the right hand, so the left little finger holds `Shift` for each of them. Only `#`, on the key `3`, belongs to the left hand and takes the right `Shift`.

Now the case that surprises. Which finger types the signs of code? By the map of the first typing lesson, the right little finger owns `0`, `-`, `=`, `P`, `[`, `]`, `\`, `;`, `'` and `/`, and with `Shift` that is `)`, `_`, `+`, `{`, `}`, `|`, `:`, `"` and `?`. Counted over all the lines of the code stages, 63 in every 100 signs belong to that one finger, and 78 in every 100 shifted characters are on the right hand.

So typing code is, for the most part, the work of two little fingers: the right one reaching for the sign, the left one holding `Shift`. They are the weakest and least practised fingers of the hand, and sentences hardly train them. That, and no lack of talent, is why the code stages feel slow.

## deeper
```picture
 sign                key        finger          Shift held by
 ( )                 9 0        right ring,     left little
                                right little
 [ ] { }             [ ]        right little    left, for { }
 - _ = +             - =        right little    left, for _ +
 ; : ' "             ; '        right little    left, for : "
 / ? \ |             / \        right little    left, for ? |
 , < . >             , .        right middle,   left, for < >
                                right ring
 ! @ # $ %           1 to 5     left hand       right little
 ^ & *               6 7 8      right hand      left little
 ` ~                 `          left little     right, for ~
```

The second habit is about units. In a sentence your hands know `the` as one movement. Code has few common words, and its names are new each time, so they are typed letter by letter. But code has its own runs that never change: `():` at the end of a Python `def`, `-m ""` after `git commit`, `);` at the end of a line of C, `=>` and `->`. Practised with care, each becomes one movement, as the goal of the git stage puts it: "until each is one movement." Type a pair as a pair. When you open a bracket, the closing one is already owed, and a hand that has learnt `()` as a unit does not forget it.

The page and your real tools differ here, and it helps to know how. The page makes you type every character, so that every sign gets its finger. In real work the tools type much of it for you. In bash, `Tab` completes the name of a file or a command, and `Ctrl+R` brings back a whole earlier command. In Neovim on this PC, typing `(` puts `()` and leaves the cursor between them, and a new line starts at the indentation of the last. Every character a tool types is one you cannot mistype. So the habits stack: know the signs by touch from the page, and in real work type as few of them as the tools allow.

Reading changes too. In a sentence the eyes run a few words ahead of the hands. In code they cannot, because the next sign cannot be guessed from the last. Read a line of code through once before the first key, and say its pairs to yourself: which bracket opens, and where it closes.

Where the simple story ends. For a run of capitals, as in `$USER`, nobody changes hands for every letter: hold one `Shift` and type the run. And the page's lines are short and fixed, while real code is mostly thinking and reading. How fast you type matters less there than that typing takes none of your attention.

## exercise
Use a terminal for steps 2 and 3, and do not press `Enter`: `Ctrl+U` clears the line.

1. Predict, for the line `echo "Hello, $USER" > greeting.txt`: how many of its 34 characters need `Shift`, and for which of them is it the right `Shift`?
2. Type that line with your eyes on the screen, slowly enough that every sign is right the first time. Then clear it.
3. Type `cd /usr/sha` and press `Tab`. Predict what the line becomes. Clear it.
4. Change the tool and predict: open `nvim ~/code/harmony/pairs.txt`, press `i`, and type `print(`. What is on the line? Type `"hi"` and then `)`. Leave with `Esc` and `:q!`.
5. In today's typing part, if you are on a code stage, read each line through before its first key and name its pairs. If you are on a stage of sentences, notice how many characters of a line need `Shift`.

```hint
For step 1, mark the capitals and the upper signs: a quote, a
dollar, an angle. The key 4 belongs to the left index finger,
and S, E and R to the left hand. For step 4, remember what the
pairs helper of this PC's Neovim does with an opening bracket.
```

```answer
1. Nine: " H $ U S E R " and >. The quote, H, U and > belong to
   the right hand, so the left little finger holds Shift. The
   dollar, S, E and R belong to the left hand and by the rule
   take the right Shift. In practice USER is typed as one run
   under one held Shift.

2. The line stands at the prompt as typed. Nothing ran, because
   Enter was never pressed, and Ctrl+U removed it.

3. cd /usr/share/

   Only one name in /usr begins with sha, so bash typed the
   rest, with the slash. Eleven keys and Tab made fourteen
   characters, none of them mistyped.

4. After print( the line reads print() with the cursor between
   the brackets: the pairs helper typed the closing one. The
   quotes do the same. Typing ) at the end does not add a second
   bracket: the cursor steps over the one that is there. The
   line reads print("hi").

5. A line read first is typed with fewer red letters, because
   the hands know which closing sign is owed before they start.
```

## quiz
```quiz
q: Someone types sentences at 40 words per minute and drops to 20 on lines of program code of the same length. Name two measurable reasons that have to do with the text, not with the person.
a: Code holds far more signs, about one character in five against one in twenty-five for sentences, and far more characters that need Shift, which take two fingers each while the speed counts one press. Code also has few common words, so less of it is typed as practised whole movements.
```

```quiz
q: On the usual keyboard layout, which finger types most of the signs of program code, such as brackets, quotes, colons and slashes, and which finger usually helps it?
a: The right little finger: it owns the keys for `- = [ ] \ ; ' /` and their shifted signs, and `0` with `)`. Since those are on the right hand, the left little finger holds Shift for them. Code is mostly work for the two weakest fingers, which sentences hardly train.
```

```quiz
q: When typing a shifted character, why hold Shift with the hand that does not type the character?
a: The finger that owns the key can then make its usual movement from the home row, and the hand stays in place. Shift held by the same hand twists it away from its starting place, and the next keys are reached from somewhere new.
```

```quiz
q: Why does a typing mistake matter more in a shell command than in a sentence of a letter?
a: A reader repairs a wrong letter in a sentence without noticing. A shell does what the signs say: `>` in place of `>>` empties a file, and single quotes in place of double quotes stop a variable from being filled in. One sign can turn a line into a different command.
```

```quiz
q: In a terminal, bash completes names with Tab and recalls old commands with Ctrl+R; in an editor a helper may type the closing bracket. What do these have to do with typing accurately?
a: Every character a tool types is one the hands cannot get wrong. Completion writes the rest of a name exactly as it exists, and a recalled command is the one that already worked. Typing fewer characters is the surest way to mistype fewer.
```

## mistakes
- Bringing the speed of sentences to a stage of code. The signs come out wrong and every repair costs three presses. Start a code stage at half your usual pace.
- Reaching for a sign with the index finger because the little finger feels weak. The hand leaves the home row and the sign never gets a finger of its own. Use the little finger, slowly, until it is no longer weak.
- Holding `Shift` with the hand that types the sign. It works for one character and pulls the hand off its place for the next.
- Pressing `Tab` for the spaces at the start of a line on the typing page. The page takes no `Tab`: type the spaces. In Neovim the indentation comes by itself.
- Typing a long path or an old command again by hand. Each letter is a chance to slip. Use `Tab` and `Ctrl+R`.

## recap
- Code has about five times the signs of sentences and five times the shifted characters, so a lower speed on the code stages is expected.
- Most signs of code belong to the right little finger, with `Shift` held by the left little finger.
- Hold `Shift` with the other hand, and learn the fixed runs of code, such as `()` and `-m ""`, as single movements.
- One sign can change a command's meaning, so in code exactness comes before speed.
- The page trains every character by hand; in real work let `Tab`, the history and the editor type what they can.

## next
This ends the lessons on typing; the daily five minutes go on. Next comes the last part of the course, chess, which starts with how each piece moves.
