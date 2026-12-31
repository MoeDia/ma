---
id: chess-check-mate
title: Check, checkmate and stalemate
part: chess
order: 20
minutes: 25
needs: [chess-pieces]
---

## idea

The last lesson ended with attacks: the squares a piece could capture on. One rule turns attacks into a game.

```term legal move
a move the rules allow: the piece moves as its kind moves, and after the move the mover's own king is not attacked. A move that leaves your own king under attack, or puts it there, does not exist.
```

```term check
a king is in check when an enemy piece attacks it. The side in check has to end the attack with its very next move, because any other move would not be legal.
```

An attack has three parts: the piece that attacks, the line it attacks along, and the square it aims at. So there are exactly three ways out of a check, one for each part:

1. **Capture** the checking piece.
2. **Block** the line, by putting a piece between the checker and the king.
3. **Move** the king to a square that is not attacked.

A knight, a pawn, and any piece that stands right next to the king have no square between themselves and the king, so their checks cannot be blocked. When two pieces give check at once, one capture or one block ends only one of the two attacks, so only a king move is left.

Now ask two questions about the side whose turn it is. Is its king attacked? Does it have any legal move? The second question has a special name for each answer to the first.

```term checkmate
the side to move is in check and has no legal move. The game is over and that side has lost. The king is never really captured: the game stops one move before.
```

```term stalemate
the side to move is not in check and has no legal move. The game is over and it is a draw.
```

The two differ in one fact only: whether the king is attacked at this moment. That is why the player who is far ahead has to be the careful one. Taking the last free square from a king that is not in check ends the game as a draw.

## example

Black's king stands behind its own three pawns. It is White's move.

```picture
8  . . . . . . k .
7  . . . . . p p p
6  . . . . . . . .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . . . . . . .
1  R . . . . . K .
   a b c d e f g h

6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1
```

White plays `1. Ra8`. The rook now attacks every square of the 8th rank up to the king, so it is check. Go through the three ways out. Capture: no black piece attacks a8. Block: Black has nothing that can reach a square between a8 and g8. Move: f8 and h8 are on the rook's rank, and f7, g7 and h7 hold Black's own pawns. Nothing works, so the move is written `1. Ra8#`: checkmate.

Now three boards, each with one thing changed. Before you read on, say for each whether `1. Ra8` is still mate, and which of the three ways has opened.

```picture
8  . . . . . . k .       8  . . . . . . k .       8  . . . . . . k .
7  . . . . . p p .       7  . . . . b p p p       7  . . . . . p p p
6  . . . . . . . p       6  . . . . . . . .       6  . . . . . . . .
5  . . . . . . . .       5  . . . . . . . .       5  . . . . . . . .
4  . . . . . . . .       4  . . . . . . . .       4  . . . . b . . .
3  . . . . . . . .       3  . . . . . . . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .       2  . . . . . . . .
1  R . . . . . K .       1  R . . . . . K .       1  R . . . . . K .
   a b c d e f g h          a b c d e f g h          a b c d e f g h

6k1/5pp1/7p/8/8/8/8/R5K1 w - - 0 1
6k1/4bppp/8/8/8/8/8/R5K1 w - - 0 1
6k1/5ppp/8/8/4b3/8/8/R5K1 w - - 0 1
```

Left: the pawn stands on h6, so h7 is empty and not attacked. `1. Ra8+ Kh7` is Black's one legal move, and the king has moved out. Middle: a bishop on e7 can step between, `1... Bf8` or `1... Bd8`. Those two blocks are Black's only legal moves. Right: the bishop on e4 looks along the diagonal d5, c6, b7 to a8, and `1... Bxa8` captures the checker. In each board exactly one of the three ways exists, and one is enough.

The case that surprises is a king with no move and no check. It is Black's move:

```picture
8  . . . . . . . k
7  . . . . . Q . .
6  . . . . . . K .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . . . . . . .
1  . . . . . . . .
   a b c d e f g h

7k/5Q2/6K1/8/8/8/8/8 b - - 0 1
```

The queen attacks g8 and g7, the queen and the king both attack h7, and nothing attacks h8 itself. Black is not in check and has no legal move: stalemate, a draw, with White a whole queen ahead.

## deeper

The rules of a chess program decide all of this in a few lines, and the board in the daily puzzle works this way. It first lists every move the pieces of the side to move could make by their kind. Then it tries each one on a copy of the board and asks one question: is the mover's own king attacked now? If so, the move is thrown away. What is left is the list of legal moves. That is a filter over a list, the same shape as a comprehension with a condition. The four cases are then a table of two yes-or-no questions:

```picture
                        a legal move exists     no legal move
king attacked           check: answer it        checkmate: lost
king not attacked       an ordinary turn        stalemate: draw
```

Two things follow from the fact that an attack is about squares, not about what a piece is allowed to do.

A king can never capture a defended piece, and the two kings can never stand next to each other: in both cases the king would step onto an attacked square.

A piece that may not move still attacks. Below, White's rook shields its king from the bishop on b7, so it has no legal move at all. Black's king still may not step to g8 or g7. The rule asks whether the square is attacked, and the rook attacks its file whatever else holds it.

```picture
8  . . . . . k . .
7  . b . . . . . .
6  . . . . . . . .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . . . . . R .
1  . . . . . . . K
   a b c d e f g h

5k2/1b6/8/8/8/8/6R1/7K b - - 0 1
```

Stalemate is not the only draw. A game is also drawn when both players agree, when the same position comes up three times with the same side to move, when fifty moves by each side pass with no capture and no pawn move, and when neither side has the pieces to give mate at all, as with king against king, or king and one bishop or one knight against king.

## exercise

Work on paper or in your head. Predict before each hint and answer.

1. After `1. f3 e5 2. g4` it is Black's move (left board). Find a move that gives check. Then go through capture, block and move for White.
2. Change one thing: White played `2. Nc3` and not `2. g4` (right board). Black plays the same checking move. Predict how many legal moves White has, and name them.
3. Take the stalemate board of the example and give White the move: `7k/5Q2/6K1/8/8/8/8/8 w - - 0 1`. Find the four moves that mate. Then find a queen move that gives check without mate, and a move that would stalemate.

```picture
8  r n b q k b n r       8  r n b q k b n r
7  p p p p . p p p       7  p p p p . p p p
6  . . . . . . . .       6  . . . . . . . .
5  . . . . p . . .       5  . . . . p . . .
4  . . . . . . P .       4  . . . . . . . .
3  . . . . . P . .       3  . . N . . P . .
2  P P P P P . . P       2  P P P P P . P P
1  R N B Q K B N R       1  R . B Q K B N R
   a b c d e f g h          a b c d e f g h

rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq g3 0 2
rnbqkbnr/pppp1ppp/8/4p3/8/2N2P2/PPPPP1PP/R1BQKBNR b KQkq - 1 2
```

```hint
Black's e-pawn has moved, so the queen on d8 has a diagonal. Follow
it to the edge of the board, then look from that square towards the
white king. For step 3, the king on g6 already attacks g7 and h7:
a queen that lands there cannot be captured.
```

```answer
1. 2... Qh4. The queen attacks along h4, g3, f2 to the king on e1.
   Capture: no white piece attacks h4. Block: the squares between
   are g3 and f2, and no white piece can move to either (the g-pawn
   has passed g3, and a pawn does not move sideways). Move: d1, d2,
   e2 and f1 hold White's own pieces, and f2 is on the queen's line.
   No way out: 2... Qh4# is checkmate, the shortest game there is.

2. One legal move: 3. g3. The g-pawn still stands on g2 and can
   step onto the line. One changed move left one of the three ways
   open, so 2... Qh4+ is only a check, and after 3. g3 the queen is
   attacked by the pawn and has to leave.

3. Mates: Qg7#, Qh7#, Qf8# and Qe8#. On g7 and h7 the queen stands
   next to the king, guarded by her own king, and attacks every
   square it has. On f8 and e8 she checks along the 8th rank while
   the white king attacks g7 and h7.
   Check without mate: Qg8+ loses the queen to Kxg8, because nothing
   guards g8. Qf6+ lets the king out to g8, which the queen has
   stopped attacking.
   Stalemate: any king move, and Qe6, Qd5, Qc4, Qb3 or Qa2. After
   each of them g8, g7 and h7 are still attacked and h8 still is
   not. Ten of White's 26 moves throw the win away, four end the
   game at once.
```

## quiz

```quiz
q: In chess, what are the three ways out of a check, and why does a check from a knight leave only two of them?
a: Capture the checking piece, block its line, or move the king. A block needs a square between the checker and the king. A knight lands directly on its target and has no squares between, so only capturing the knight or moving the king remains.
```

```quiz
q: Black to move: king on h8. White: queen on f7, king on g6. Black is not in check. What is the result of this chess game, and why?
a: A draw by stalemate. g8 and g7 are attacked by the queen and h7 by the queen and the king, so the black king has no square, and Black has no other piece to move. No legal move without check is stalemate, however far ahead White is.
```

```quiz
q: A chess king is in check from a bishop that stands right next to it, and a pawn defends that bishop. May the king capture the bishop?
a: No. After the capture the king would stand on a square the pawn attacks, and a move that leaves your own king attacked is not legal. A king can only capture a piece nothing defends.
```

```quiz
q: In a chess position, two enemy pieces give check to the same king at once. Which of the three ways out of check can still work, and why?
a: Only a king move. A capture removes one checker and a block closes one line, and the other piece still attacks the king. Moving the king off both lines is the one move that ends both attacks.
```

```quiz
q: A white rook stands between its own king and an enemy bishop, so the rook may not move. The black king stands on the rook's file with nothing between. Is the black king in check?
a: Yes. Check means the king's square is attacked, and a piece attacks along its lines whether or not it is allowed to move. The rook could not legally go anywhere, and it still gives check.
```

```quiz
q: What single fact separates checkmate from stalemate in chess, and which player has to watch for it?
a: In both, the side to move has no legal move. In checkmate its king is attacked, in stalemate it is not. The side that is winning has to watch: taking a king's last square without giving check turns a won game into a draw.
```

## mistakes

- Looking only at king moves when in check. A block or a capture is often the better answer, and sometimes the only one. Go through all three ways every time.
- Giving check because it is possible. A check that can be blocked or captured gains nothing and may lose the piece that gave it, as `Qg8+` does in the exercise. Ask what the three answers are before you check.
- Taking the last square from a bare king. With a queen against a king alone, many natural moves are stalemate. Before each move ask: after this, does the other side have a legal move?
- Capturing a defended piece with the king, or stepping next to the enemy king. Both put the king on an attacked square, so neither is legal.
- Leaving the king behind three unmoved pawns with no piece guarding the last rank. One check there has no answer.

## recap

- A legal move never leaves the mover's own king attacked. Check is an attack on the king, and it has to be ended at once.
- A check has three answers, one for each part of an attack: capture the checker, block the line, move the king. A knight's check cannot be blocked, and a double check needs a king move.
- No legal move with the king attacked is checkmate and a loss. No legal move with the king not attacked is stalemate and a draw.
- An attack is about squares: a piece that may not move still attacks, and a king can never capture a defended piece.

## next

Next, the two mates every game can come down to: king and queen, and king and rook, against a king alone, each as a method with a reason for every step.
