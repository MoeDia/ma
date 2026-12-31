---
id: chess-calculation
title: Looking ahead: checks, captures, threats
part: chess
order: 77
minutes: 30
needs: [chess-remove-defender]
---

## idea

The lessons so far showed patterns: the fork, the pin, the guard that can be removed. Each came with a board where the pattern was known to be there. In a game nobody says so. A middlegame position has thirty or forty legal moves, each has thirty or forty answers, and looking at all of them is impossible. Looking ahead is a way to pick the few moves worth following and to know when to stop.

```term candidate move
a move you have decided to look at before choosing. Looking ahead starts with a short list of candidates, written in your head before any of them is followed.
```

```term forcing move
a move that leaves the opponent few sensible answers: a check, a capture, or a threat to win something on the next move.
```

The method has four steps.

1. **List the candidates in a fixed order: checks, then captures, then threats.** The order is not a ranking of how good the moves are. It is the order of how cheap they are to look at. A check has a handful of legal answers, so its line is short to follow. A quiet move has every answer.
2. **For each candidate, find the opponent's best answer.** Use the same order for them: their checks, their captures, their threats. Assume they find the move you hope they miss.
3. **Stop when the position is quiet.**

```term quiet position
a position where neither side has a check or a capture that changes the count. Only there is it safe to stop looking and count the pieces.
```

4. **Count, in points.** A pawn is 1, a knight or a bishop 3, a rook 5, a queen 9. Compare what each side has lost along the line.

One more step comes before your hand moves. Take the move you have chosen and ask the three questions for the other side once more: after it, what are their checks, captures and threats? Most lost pieces are lost in the answer to that question, and it was never asked.

## example

The game began `1. e4 d6 2. Nf3 Bg4 3. Bc4 Nd7`. White is to move and has 33 legal moves.

```picture
8  r . . q k b n r
7  p p p n p p p p
6  . . . p . . . .
5  . . . . . . . .
4  . . B . P . b .
3  . . . . . N . .
2  P P P P . P P P
1  R N B Q K . . R
   a b c d e f g h

r2qkbnr/pppnpppp/3p4/8/2B1P1b1/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4
```

Step 1. Checks: one, `4. Bxf7+`. Captures: one, the same move. So the first candidate costs almost nothing to find. Before reading on, follow it yourself as far as you can.

Step 2. After `4. Bxf7+` Black has exactly one legal move, `4... Kxf7`: the king's other squares hold its own pieces. White has given a bishop for a pawn and needs more. Checks again: `5. Ng5+`. The knight leaves f3, and that opens the line of the queen on d1 to the bishop on g4. It is the discovered attack of an earlier lesson, made with a check. Black's answers: the king can go to e8, f6 or g6, and nothing can take the knight, because the pawn on e7 blocks the queen's way from d8 to g5. After any of the three, `6. Qxg4`.

Step 3. Is it quiet? Black has no check and no capture. Stop.

Step 4. White lost a bishop, 3. White took a pawn and a bishop, 4. White is one pawn ahead, and Black's king has moved and can never castle.

The whole look, drawn:

```picture
4. Bxf7+ ── Kxf7 (only move) ── 5. Ng5+ ─┬─ Ke8 ── 6. Qxg4   +1
                                         ├─ Kf6 ── 6. Qxg4   +1
                                         └─ Kg6 ── 6. Qxg4   +1
```

Now the case that surprises. Another game began `1. e4 e5 2. Nf3 d6 3. Bc4 Bg4`. The bishops and the knight stand as before.

```picture
8  r n . q k b n r
7  p p p . . p p p
6  . . . p . . . .
5  . . . . p . . .
4  . . B . P . b .
3  . . . . . N . .
2  P P P P . P P P
1  R N B Q K . . R
   a b c d e f g h

rn1qkbnr/ppp2ppp/3p4/4p3/2B1P1b1/5N2/PPPP1PPP/RNBQK2R w KQkq - 2 4
```

The same idea: `4. Bxf7+ Kxf7 5. Ng5+`. Step 2 again, Black's captures first: `5... Qxg5`. The pawn that blocked the queen in the first game has gone from e7 to e5, and the queen takes the knight. White has lost a bishop and a knight for one pawn. The pattern was the same in both boards. Only the answer to "what is their best reply?" was different, and only looking found it.

## deeper

Why forcing moves first? Count the tree. From the starting position there are 20 first moves, 400 ways to play one move each, 8,902 ways to play the first three moves, and 197,281 ways to play two moves each. Nobody looks at that. After `4. Bxf7+` the tree had one branch, and after `5. Ng5+` three. A forcing line is narrow, so it can be followed many moves deep. This is the tree a recursive function walks in the programming lessons, and the quiet position is its base case: the place where the function stops calling itself and returns a number.

Stopping too early is the usual error. A position with a capture still to come has not returned its number yet.

Counting an exchange on one square is the smallest tree, and it has rules of its own. White is to move here:

```picture
8  r . . . . . k .
7  p p . . . p p p
6  . . . . b n . .
5  . . . p . . . .
4  . . . . . . . .
3  . B N . . . . .
2  P P . . . P P P
1  . . . R . . K .
   a b c d e f g h

r5k1/pp3ppp/4bn2/3p4/8/1BN5/PP3PPP/3R2K1 w - - 0 1
```

The pawn on d5 is attacked by the knight, the bishop and the rook, and guarded by the knight on f6 and the bishop on e6.

```picture
move          takes     White's balance
1. Nxd5       pawn          +1
1... Nxd5     knight        -2
2. Bxd5       knight        +1
2... Bxd5     bishop        -2
3. Rxd5       bishop        +1
```

Three attackers against two guards: the last capture is White's, and White wins a pawn. Two rules sit behind the table. Each side captures with its cheapest piece first, because the piece that captures is the next one to be lost. And either side may stop: nobody is forced to make the next capture, so each side takes the best balance it can reach.

That is where "one more attacker than guards" stops being true. Put Black's bishop on e7 and a black pawn on e6, so the guards of d5 are a pawn and a knight. Still three against two. But `1. Nxd5 exd5 2. Bxd5 Nxd5 3. Rxd5` gives +1, -2, -1, -4, -1. White loses a point, because the cheap pawn captured first and White's pieces paid for it. The count of attackers says who captures last. The points say whether it was worth starting.

## exercise

Use the second board of the example, after `1. e4 e5 2. Nf3 d6 3. Bc4 Bg4`, with White to move. Besides the check on f7 there is one capture, `4. Nxe5`.

1. Predict: `4. Nxe5` takes a pawn that is attacked once and guarded once. What do you expect Black to answer, and what would White then play?
2. Now do step 2 properly. List Black's captures after `4. Nxe5`. There are two. Follow each to a quiet position and count.
3. Decide: is `4. Nxe5` a good move?
4. Change one thing. In a third game White first played `4. Nc3` and Black answered `4... g6`. Predict whether `5. Nxe5` is good now, then follow both of Black's captures again.

```picture
8  r n . q k b n r
7  p p p . . p . p
6  . . . p . . p .
5  . . . . p . . .
4  . . B . P . b .
3  . . N . . N . .
2  P P P P . P P P
1  R . B Q K . . R
   a b c d e f g h

rn1qkbnr/ppp2p1p/3p2p1/4p3/2B1P1b1/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 5
```

```hint
The knight on f3 stands between Black's bishop and White's queen.
When it moves, two lines open at once: the queen's line to g4, and
the bishop's line to d1. In step 4, look for a check after the
check: which square can the knight on c3 jump to?
```

```answer
1. The expected line is 4... dxe5 5. Qxg4. White gave a knight
   (3) and took a pawn and a bishop (4): one pawn ahead.

2. Black's two captures are 4... dxe5 and 4... Bxd1.
   4... dxe5 5. Qxg4: quiet, White +1, as above.
   4... Bxd1: Black takes the queen. White's checks: 5. Bxf7+
   Ke7 (the only move), and there is no further check that leads
   anywhere. White has lost a queen (9) and taken two pawns, and
   can still take the bishop on d1: 9 against 5. Black is far
   ahead.

3. No. A move is as good as the opponent's best answer to it,
   and the best answer is 4... Bxd1.

4. Now it works. 5. Nxe5 Bxd1 6. Bxf7+ Ke7 7. Nd5#. The king on
   e7 is attacked by the knight on d5, and every square around it
   is held by a white piece or filled by a black one. The knight
   on c3 added one check to the end of the line, and that check
   is mate. And 5... dxe5 6. Qxg4 is the pawn again. So Black's
   best is to lose a pawn, and 5. Nxe5 is good.

   The two boards differ by one white piece and one wasted black
   move. The capture is the same. The tree under it is not.
```

## quiz

```quiz
q: In chess, players are told to look at checks first, then captures, then threats. Why that order, when a check is often a bad move?
a: The order is about cost, not quality. A check leaves the opponent only a few legal answers, so its line is short and can be followed deep. A quiet move allows every answer. Looking at the cheap lines first finds forced wins quickly and loses little time when they fail.
```

```quiz
q: A pawn is attacked by a knight, a bishop and a rook, and guarded by a pawn and a knight. There are more attackers than guards. Why does capturing it still lose material?
a: The first capture is answered by the cheap pawn, so the attacker gives a piece worth 3 for a pawn before anything else happens. The count of attackers only says who makes the last capture. The points of the pieces lost on the way decide whether the exchange pays.
```

```quiz
q: When you look ahead in chess, at what kind of position may you stop and count material, and what goes wrong if you stop earlier?
a: At a quiet position, where neither side has a check or capture that changes the count. If you stop while a capture or check is still there, the count is wrong, because the line has not finished: the opponent may take back or give a check that wins something.
```

```quiz
q: You have found a move that wins a pawn if the opponent recaptures. What must you check before playing it?
a: The opponent's other answers, in the same order: their checks, their captures, their threats. A move is only as good as the best reply to it. If one reply wins more than your pawn, the move is bad, however natural the recapture looks.
```

```quiz
q: In an exchange of several captures on one square, why does each side capture with its cheapest piece first?
a: The piece that captures now stands on the square and is the next one to be taken. Putting the cheapest piece there loses the least if the exchange goes on, and either side may also stop capturing when going on would lose points.
```

## mistakes

- Following only the answer you hope for. `4. Nxe5` looks fine against `4... dxe5`. List all the opponent's captures and checks before you follow any one of them.
- Trusting a pattern without looking. `Bxf7+` and `Ng5+` won a pawn in one position and lost two pieces in its twin. A known pattern is a candidate, not a result.
- Stopping the look in the middle of an exchange. Count only when no check or capture is left.
- Counting attackers and guards without the points. More attackers than guards means the last capture is yours, not that the exchange wins.
- Looking ahead on your own moves only. The last question before every move belongs to the other side: what are their checks, captures and threats now?

## recap

- List candidates in the order checks, captures, threats, because forcing lines are narrow and can be followed to the end.
- For every candidate, find the opponent's best answer with the same three questions.
- Stop only at a quiet position, then count in points: 1, 3, 3, 5, 9.
- In an exchange on one square the cheapest piece captures first, and either side may stop.
- Before you move, ask what the other side's checks, captures and threats will be.

## next

Next: the first moves of a game, where no tactic exists yet, and why the usual opening advice follows from time and the centre.
