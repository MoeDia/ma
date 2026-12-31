---
id: typing-daily
title: Practise a little every day
part: typing
order: 30
minutes: 18
needs: [typing-speed-accuracy]
---
## idea
The course gives typing five minutes a day and no more. That can look too small to build anything. The problem this lesson answers is how a skill of the hands is built at all, and why the page is arranged the way it is: short sessions, fixed stages, and a rule for moving on that you have met without having it explained.

A movement skill is not stored by understanding it. It is stored by repetition, and the storing goes on after the practice has ended. A movement practised today is steadier tomorrow than it was at the end of today's session. Two things follow.

First, the gaps do work. Ten sessions of five minutes, with nights between them, build more than one session of fifty minutes, as the course's first lesson said of memories of facts. Second, tired practice does harm. Late in a long session the errors rise, and the last lesson showed that errors are practised too. Five minutes ends before that point.

```term stage
one step of the typing practice: a title, a goal, and about twenty lines to type. There are 32, from the eight home keys to sentences about this course. A stage is done when its last line is typed, and then the next one opens.
```

```term session
one day's typing. Its clock starts at your first key press, not when the page opens. Five minutes later the **finish** button appears.
```

The rules of the page are few, and worth knowing exactly.

- The five minutes run from the first key. A reload of the page on the same day does not reset them.
- **finish** appears at 5:00. `Enter` presses it and leads to the chess puzzle. Before 5:00, `Enter` does nothing on this page.
- You may type on after 5:00. The clock goes on counting, and the button waits.
- A line counts when it is exactly right. The page then saves your place: the stage, and the number of the line.
- A stage is done when its last line is right, on whatever day that is.

The saved place is what lets five minutes be enough, and the example shows it, together with what is not saved.

## example
Say you are on the stage called sentences. The page shows its title, a label, its goal, the line to type, and the row of numbers:

```output
sentences
typing · stage 8 of 32
Type whole sentences with capitals, commas and full stops at an even pace.
```

You place your hands and type calmly. At five minutes the row reads:

```output
[##########----------] 10/20   19 wpm   96 %   5:00 of 5:00
```

Ten lines of twenty in five minutes. **finish** is on the page. You press `Enter`, do the chess puzzle, and the day is finished.

Now the case that surprises. The next day, after the lesson, the typing page opens:

```output
[##########----------] 10/20   0 wpm   100 %   0:00 of 5:00
```

The count stands where you stopped, and the eleventh line waits. The page kept the stage and the line. Speed and accuracy did not come along: they are back at 0 and 100. Those two belong to one sitting. They are counted from the first key you press after the page opens, so yesterday's slips and yesterday's pace are gone from them.

One more thing is not kept: a line you had begun. Had you pressed `Enter` on **finish** half-way through the eleventh line, it would start again at its first character today. The page saves a line only when it is finished.

So a stage needs no single sitting. This stage has about 950 characters. At 19 words per minute that is ten minutes of typing: two days. When the last line is right, a box in the corner says `stage done`, and the next stage opens at once, with its count at 0.

## deeper
```picture
 stages   what they train
  1 - 6   the keys: home keys, home row with G and H, E I R U,
          the top row, the bottom row, capital letters
  7 - 12  text: common words, sentences, punctuation, numbers,
          symbols, full text
 13 - 27  code: Bash, Python, mixed code, git, this system's
          commands, the shell's signs, more Python, Lua, Neovim's
          command line, SQL, HTML, CSS, JavaScript, C, Rust
 28 - 32  sentences that state facts from the course: the desktop,
          the terminal, the machine, writing programs, chess

 after stage 32 the practice starts again at stage 7
```

The order is the order of the skill. First each key gets its finger. Then letters join into words, which is where speed comes from. Then the signs, which prose hardly uses and code is full of. The last five stages are whole sentences again, and each sentence is a true statement from the course, so the typing doubles as recall. After the last stage the page goes back to common words, not to single keys: the keys are known by then, and fluency is never finished.

How long does a stage hold you? Most stages have between 800 and 1050 characters. A few stages of commands are shorter, and the five stages of facts are longer, up to about 1350. All 32 together have about 31 000.

```picture
 your pace    in five minutes     a stage of 900     all 32 stages
              you type            characters lasts   last
 10 wpm       250 characters      about 4 days       about 124 days
 20 wpm       500 characters      about 2 days       about 62 days
 30 wpm       750 characters      a little over 1    about 41 days
 40 wpm       1000 characters     under a day        about 31 days
```

The page asks one thing of a line: that it ends exactly right. It does not ask how fast it was typed or how many repairs it took. So the page never holds you back, and it never sends you back. Each line comes once in a round, and a line that took six repairs counts the same as a clean one. Judging the line is left to you.

That leaves two honest choices when a line went badly, and each gives something up. Type its last character and move on: you cover more ground, but the movement that failed gets no second try until the round comes back to it, weeks or months later. Or, before the last character, take the line back with `Backspace` and type it again: the weak movement gets its repetitions now, at the price of fewer new lines today.

A sound way to use both: move on from a line with one or two slips, and type a line again when it needed more. At 5:00, finish the line you are in before you press `Enter`, since a half-typed line is not kept.

Where the simple story ends. Five minutes a day is the course's floor, not a ceiling for typing as a whole. Everything you type elsewhere with your eyes on the screen and each finger on its own keys is practice too. And everything typed the old way is practice of the old way.

## exercise
Steps 1 and 2 are worked out first, steps 3 and 4 belong to the typing part of today and tomorrow.

1. A stage has 20 lines of 46 characters each. You begin it today, and your pace on it is 23 words per minute. Predict: which count stands in the row at 5:00?
2. You press `Enter` at that moment. Predict the whole row the next day when the typing page opens, and say what became of the line you were in.
3. Today, before your first key, read the stage's label and goal. When a line needs more than two repairs, stop before its last character, take it back with `Backspace` and type it again. At 5:00 finish your line first. Say what the second go at a line gave up.
4. Change one thing tomorrow and predict its effect: start one second after the page opens, with no settling of the hands. Then on the day after, settle first: feel the ridges, drop the shoulders, read the first line through. Compare the accuracy after the first three lines.

```hint
For step 1, turn words per minute into characters per minute by
multiplying by five, then into characters in five minutes. For
step 2, remember what the page keeps and what it does not:
the place, the numbers, a line that was begun. For
step 4, ask when the clock starts.
```

```answer
1. 23 wpm is 115 right presses a minute, 575 in five minutes.
   575 / 46 is 12.5, so the row shows 12/20, with the thirteenth
   line half typed.

2. [############--------] 12/20   0 wpm   100 %   0:00 of 5:00

   The same stage, at the line where you stopped. Speed and
   accuracy start fresh with each sitting, and the clock starts
   at the first key. The thirteenth line was half typed and is
   not kept: it begins again at its first character. Finishing
   it before Enter would have cost about ten seconds.

3. The second go gives up ground: a line typed twice is a line
   not reached further on, and the stage lasts a little longer.
   It buys repetitions of the movement that failed, on the day
   it failed. Nothing else on the page will give it those.

4. Most people find the settled start more accurate. The clock
   starts at the first key, so the settling costs no part of the
   five minutes, and the first lines set the pace and the care
   of all that follow.
```

## quiz
```quiz
q: The course's typing page gives five minutes a day. Why does a short session every day build a typing skill better than one long session a week of the same total length?
a: A movement is made steady by repetition, and the steadying continues between sessions, so each gap adds to what was practised. A long session also runs into tiredness, where errors rise, and errors made in practice are learnt too. Short daily sessions get the gaps and avoid the tired part.
```

```quiz
q: On this course's typing page, you stop for the day in the middle of a stage, with 11 of its 20 lines typed and the twelfth half done. What does the page show the next day?
a: The same stage with the count at 11 of 20, and the twelfth line from its first character. The page saves the stage and the number of each finished line, but not a line that was only begun. Speed and accuracy start again at 0 and 100, because they are counted for one sitting.
```

```quiz
q: When does the five-minute clock of the typing page start, and what does that allow you to do first?
a: At the first key press, not when the page opens. So you can settle before it starts: find the ridges on F and J, sit properly, and read the first line, at no cost to the five minutes.
```

```quiz
q: A typing stage has about 900 characters, and a person types it at 20 words per minute, five minutes a day. How many days does the stage take, and does anything have to be typed twice?
a: About two days. 20 words per minute is 100 presses a minute, so 500 characters fit in five minutes and 900 need nine. The page keeps the place, so the second day goes on at the next unfinished line. Only a line left half typed is begun again.
```

```quiz
q: After the last of the 32 typing stages, the practice starts again at the stage of common words, not at the home keys. What is the reasoning?
a: The first six stages teach which finger owns which key, and that is settled once learnt. What goes on improving is fluency: letters joined into words, signs, and code. So the round that repeats is the round of whole text.
```

## mistakes
- Opening the page and typing at once. The first lines are then typed cold and set a hurried pace. The clock waits for your first key: settle first.
- Pressing `Enter` at the end of a line out of habit, or in the middle of one. Before 5:00 nothing happens; after 5:00 it presses **finish**, the session ends, and a line you had begun is not kept. A line needs no `Enter`: it is done when its last character is right.
- Letting a line full of repairs pass because the page accepted it. The page checks that a line ends right, not how it got there, and it will not show you that line again for a long time. Take such a line back and type it once more.
- Staying an hour to push through several stages. The late part of such a session is tired practice, and the gaps that do the work are missing. Keep it short, and come back tomorrow.
- Typing when the letters will not go in and a box says to switch the keyboard. The Arabic layout is on, and the page takes no key from it. `Alt+Shift` switches back.

## recap
- A movement skill is built by repetition and settles between sessions, so short daily practice beats long rare practice.
- The session's five minutes run from your first key; **finish** appears at 5:00, and you may type on.
- The page keeps your stage and the line you reached, so a stage can take several days; speed and accuracy start fresh each sitting, and a half-typed line is not kept.
- The 32 stages go from keys to text to code to sentences of facts, and then repeat from common words.
- The page accepts any line that ends right; whether to type a poor line again is your choice, and it trades ground for repetitions.

## next
Next, typing code: why the code stages feel different from sentences, and what changes in the hands and in the habits.
