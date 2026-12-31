---
id: chess-analyse-games
title: Analyse your own games
part: chess
order: 110
minutes: 30
needs: [chess-endgame-basics]
---

## idea

A lost game feels like one bad move at the end. It is almost never that. The last blunder was made in a position that was already hard, and the position became hard earlier, at a move that looked fine. Playing more games does not find that move. Looking back does, and the way to look back is one this course has already taught: a lost game is a bug, and a bug is found by method.

The programming part gave the method in four pieces. Say what you expected. Repeat the failure. Halve the stretch where it can be. Change one thing. Each has its twin at the board.

```term game record
the moves of a game written down in notation, in order. It is the log of the game: with it the game can be replayed exactly, and without it there is nothing to examine.
```

1. **Keep the record, and add what you expected.** Right after the game, before the feeling fades, write beside the moves where you thought you were better, where you were unsure, and what you planned. In debugging, the number worked out by hand is what the wrong answer is measured against. Here it is your opinion at the time.
2. **Halve.** Replay the game and judge positions, not moves. Find a late position you would not want to have and an early one you were happy with. Somewhere between them the game turned. Look at the middle and ask which half it belongs to.

```term turning point
a move after which the judgement of the position changes: from equal to worse, or from worse to lost. A game has few of them, and the first one matters most.
```

3. **Name the cause in your thinking, not on the board.** The move is the symptom. The bug is the step of the method you skipped. There are only a few: you did not ask for the opponent's checks, captures and threats; you stopped looking before the position was quiet; you counted guards that were busy; you had no plan and pushed a pawn; you did not know an ending.
4. **Change one thing.** Put a better move in place of the bad one and play the line forward to see that the trouble is gone. A fix that is not tested is a guess.
5. **Keep one line.** End with a single sentence to use in the next game.

This PC has no chess program that judges positions, and the method does not need one. Where you play against a program elsewhere, let it speak last, after your own notes, and treat its verdict as a second opinion to explain, not an answer to copy.

## example

You had Black in this game and were mated on move 7.

```text
1. e4 e5 2. Nf3 d6 3. Bc4 Bg4 4. Nc3 g6 5. Nxe5 Bxd1
6. Bxf7+ Ke7 7. Nd5#
```

What you expected, from your notes: "Move 3, I pinned his knight. Move 4, getting my bishop to g7. Move 5, he blundered his queen."

Halve. After move 3 you were content, and the position is in fact fine. After move 6 you are in check with one legal move, and it leads to mate. So the game turned on move 4 or move 5. Look at the position in the middle, after `5. Nxe5`:

```picture
8  r n . q k b n r
7  p p p . . p . p
6  . . . p . . p .
5  . . . . N . . .
4  . . B . P . b .
3  . . N . . . . .
2  P P P P . P P P
1  R . B Q K . . R
   a b c d e f g h

rn1qkbnr/ppp2p1p/3p2p1/4N3/2B1P1b1/2N5/PPPP1PPP/R1BQK2R b KQkq - 0 5
```

Is this already bad? List Black's captures, as the lesson on looking ahead did. `5... Bxd1` is mated. `5... dxe5 6. Qxg4` leaves White a pawn ahead. There is no third way to keep the pawn. So the position was already worse before `5... Bxd1`, and that move only turned worse into lost. Two turning points, and the first is one move earlier: `4... g6`.

Change one thing to prove it. Replace `4... g6` with the developing move `4... Nf6` and try White's trick again: `5. Nxe5 Bxd1 6. Bxf7+ Ke7 7. Nd5+ Nxd5`. The knight on f6 guards d5, the check is answered by a capture, and White has given the queen and has no mate. With `4... Nf6` on the board the trick fails, so `4... g6` was the move that let it in.

Name the causes. On move 4 you followed your own plan and did not ask what White's last move changed. `4. Nc3` added a piece that can jump to d5. On move 5 you took the largest thing on offer and stopped looking in the middle of a forcing line, with checks still to come.

The line to keep: "When a piece is offered, find the opponent's checks before taking it."

## deeper

Halving works here for the reason it worked on a program: the positions of a game come in order, and each can be called right or wrong on its own. The promise of the lesson on halving holds too. Before the window you were fine, at its end you were not, so the turn is inside. A game of forty moves needs five or six looks, not forty.

```picture
move       3         4          5          6         7
state    fine  │  worse   │   lost   │   lost   │  mated
               │          │
          first turn    second turn
          4... g6       5... Bxd1
```

Judging a position as right or wrong, with no program to ask, uses the lessons in order. Count the points. Ask for both sides' checks, captures and threats and follow them to a quiet position. If that settles nothing, compare the kings' cover, the worst piece on each side, and the pawns. You will sometimes judge wrongly. A wrong judgement that you wrote down and later corrected teaches more than a number you were handed.

Why the cause must be named in the thinking: the same move is never played twice, but the same skipped step is. "I should have played the knight to f6" helps in no other game. "I did not ask what his last move changed" helps in all of them. This is the difference between patching one line and fixing the function that every caller uses.

Keep the lines. A plain text file with one line per game, the kind of cause first, is enough. After twenty games, count the kinds. If twelve say "missed the opponent's threat", that is where the next month of practice goes, and no amount of opening study would have found it. It is the same reason a programmer keeps a log: one failure is an accident, and the count is the information.

The limit: a game you won also has turning points, where the opponent let you off. They are harder to see because nothing hurt. Look at wins the same way when you can.

## exercise

You had Black again.

```text
1. e4 e5 2. Nf3 Nf6 3. Nxe5 Nxe4 4. Qe2 Nf6 5. Nc6+
```

Your notes say: "Move 3, he took my pawn so I took his. Move 4, he attacked my knight so I moved it back."

```picture
8  r n b q k b . r
7  p p p p . p p p
6  . . . . . n . .
5  . . . . N . . .
4  . . . . . . . .
3  . . . . . . . .
2  P P P P Q P P P
1  R N B . K B . R
   a b c d e f g h

rnbqkb1r/pppp1ppp/5n2/4N3/8/8/PPPPQPPP/RNB1KB1R w KQkq - 2 5
```

1. Predict before analysing: which move lost the game?
2. The board shows the position before White's fifth move. Why is `5. Nc6+` check, when the knight does not attack the king? What does Black lose?
3. Halve: go back to the position after `4. Qe2`. Is it already bad for Black? Try `4... Qe7` and `4... d5` and count.
4. Name the cause of each turning point as a skipped step of the method.
5. Change one thing: replace `3... Nxe4` with `3... d6`. What happens to White's knight, and can Black take on e4 afterwards?

```hint
White's queen and Black's king stand on the same file, with only
White's own knight between them. For step 3, the knight on e4 is
attacked by the queen and guarded by nothing, and moving it away
opens the same file again.
```

```answer
1. Most people say 4... Nf6. It is the second turning point,
   not the first.

2. It is a discovered check. The knight leaves the e-file and
   the queen on e2 checks the king on e8. The knight on c6 also
   attacks the queen on d8. Black must answer the check, with
   5... Qe7 or 5... Be7, and the knight takes the queen:
   5... Qe7 6. Nxe7, or 5... Be7 6. Nxd8. Black has lost a
   queen for a knight.

3. Yes, it is already worse. The knight on e4 is attacked, and
   if it moves away White's knight gives a discovered check as
   in the game. 4... Qe7 5. Qxe4 d6 6. d4 dxe5
   7. dxe5 leaves White a pawn ahead. 4... d5 guards the knight,
   and 5. d3 then attacks it with a pawn. It still cannot move
   away, and Black again ends at least a pawn down. So 3... Nxe4 was the first turning point, from
   equal to a pawn down, and 4... Nf6 the second, from a pawn
   down to lost.

4. Move 3: copied the opponent's move and did not ask for his
   checks, captures and threats after it. 4. Qe2 was the one
   move to look at, a threat to the knight along the file of the
   king. Move 4: moved the attacked piece without asking what
   line that opens. Both are the same skipped step.

5. 3... d6 attacks the knight first. It goes back, 4. Nf3, and
   now 4... Nxe4 is safe: after 5. Qe2 Qe7 the knight is guarded
   and no white knight stands on the e-file to give a discovered
   check. Material is equal.

   The line to keep: "Before I copy or recapture, what does his
   best reply attack?"
```

## quiz

```quiz
q: After a lost chess game, why look for the first turning point and not the last blunder?
a: The last blunder is usually made in a position that was already worse, where good moves were hard to find. The first turning point is where the position went from fine to worse, and it shows the mistake in thinking that caused everything after it. Fixing the last blunder leaves the cause in place.
```

```quiz
q: How does the debugging idea of halving apply to a chess game you lost?
a: The positions of a game come in order, and each can be judged fine or bad on its own. Take a position you were happy with and a later one that is clearly bad, look at the middle, and decide which side of the turn it is on. Each look halves the stretch, so a long game needs only a few looks.
```

```quiz
q: When you analyse your own chess game, why name the mistake as a skipped step in your thinking and not as a wrong move?
a: The same position will not come again, so "I should have played this move" helps in no other game. The skipped step, such as not asking for the opponent's checks, captures and threats, comes back in every game. Naming it gives a rule that can be used next time.
```

```quiz
q: Why write down what you thought during a chess game before you analyse it?
a: A mistake is a gap between what you expected and what happened, and the expectation is forgotten within minutes or replaced by what you learn afterwards. Without it you can see that a move was bad but not why you chose it, and the why is the thing to fix.
```

```quiz
q: You have found a move in your game that you believe was the mistake. How do you test that belief?
a: Change only that move. Put a better one in its place and play the line forward, with the opponent's best replies, to a quiet position. If the trouble is gone, the move was the turning point. If the position is still bad, the real turn was earlier.
```

## mistakes

- Looking only at the move that lost. The cause is usually one or two moves before it. Halve back to the last position you would be glad to have.
- Analysing from memory. Without the record you replay the game you remember, not the one you played. Write the moves down during or right after the game.
- Writing "blunder" and nothing else. It names the symptom. Write which question you did not ask.
- Asking a program first, where you have one. You get its moves and lose your own reasons. Write your notes and your verdict first, then compare.
- Taking five lessons from one game. One line is used in the next game. Five are forgotten.

## recap

- A lost game is examined like a bug: a record, what you expected, halving to the turning point, one change to test it.
- The first turning point matters more than the last blunder.
- The cause is the step of the method you skipped, and it is named so that it applies to other games.
- A better move is a guess until you have played its line forward.
- One line per game, kept in a file and counted now and then, shows what to practise.

## next

Next: the daily puzzle on this site, how it works inside, and how to solve one so that it trains the looking ahead these lessons describe.
