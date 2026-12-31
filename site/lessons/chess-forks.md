---
id: chess-forks
title: Forks
part: chess
order: 40
minutes: 25
needs: [chess-check-mate]
---

## idea

Attack one enemy piece and the answer is easy: it moves away, or something defends it. The trouble for the attacker is that the other side gets a move in between. A tactic is any way round that trouble, and the simplest one is to make two threats with one move. The other side still has only one move.

```term fork
one piece attacks two or more enemy pieces at the same time. If one move cannot answer both attacks, one of the targets is lost.
```

Every piece can fork, because every piece attacks more than one square. Three things have to be true for a fork to win something, and each of them is a question to ask before playing it.

1. **Both targets are real.** A target is real when taking it wins points: it is the king, or it is undefended, or it is worth more than the forking piece. A queen that attacks two defended knights threatens nothing, since she would be captured back.
2. **The forking square is safe.** If the forking piece can be captured, both threats are gone with it.
3. **No single reply answers both threats.** The defender looks for a move that saves one target and also defends the other, or saves one target with a check, so that the second gets its move afterwards.

A fork with check is the strongest kind. A check has to be answered at once, so the third question is almost always settled: the king is one of the targets, it must use the one move, and the other target stays where it is.

The knight is the best forker for a reason that follows from how it moves. It attacks squares that no queen, rook, bishop or king standing on them can attack back from, so the forked pieces cannot capture it. And it is cheap: almost everything it attacks is worth more than its own 3 points, which makes almost every target real.

## example

White to move. Black is a queen for a rook and knight ahead, 9 points against 8.

```picture
8  . . . . . . k .
7  p p . q . p . p
6  . . . . . * p .
5  . . . . . . . .
4  . . . . N . . .
3  . . . . . . . .
2  P P . . . P P P
1  . . . . R . K .
   a b c d e f g h

6k1/pp1q1p1p/6p1/8/4N3/8/PP3PPP/4R1K1 w - - 0 1
```

How would you find the star? A knight's jump works both ways: if a knight on f6 attacks g8, then a knight on g8 would attack f6. So jump backwards from each target. From the king on g8 the knight squares are e7, f6 and h6. From the queen on d7 they are b6, b8, c5, e5, f6 and f8. One square is on both lists.

`1. Nf6+`. Now the three questions. Both targets are real: a king and a queen. The square is safe: no black piece attacks f6, since the pawn has left g7 and the queen does not look at f6. And Black has exactly three legal moves, `Kg7`, `Kh8` and `Kf8`, all with the king. None of them saves the queen: `2. Nxd7`. White has won a queen for nothing.

The second pair of boards shows the same fork winning in one position and failing in the other. White to move. Look for the knight's fork, then find what is different.

```picture
8  r . . . r . k .       8  r . . . r . k .
7  . . . . . p p p       7  . . . . . p p p
6  . . . . . . . .       6  . . . . . . . .
5  . N . . . . . .       5  . N . . . . . .
4  . . . . . . . .       4  . . . . . . . .
3  . . . . . Q . P       3  . . . . . Q . P
2  . . . . . P P K       2  . . . . . P P .
1  . . . . . . . .       1  . . . . . . K .
   a b c d e f g h          a b c d e f g h

r3r1k1/5ppp/8/1N6/8/5Q1P/5PPK/8 w - - 0 1
r3r1k1/5ppp/8/1N6/8/5Q1P/5PP1/6K1 w - - 0 1
```

`1. Nc7` attacks both rooks. The rooks defend each other along the 8th rank, but a rook is worth 5 and the knight 3, so both targets are real. Left: Black can do no better than `1... Rac8 2. Nxe8 Rxe8`. White gave a knight and got a rook, a gain of 2 points.

Right: only White's king stands elsewhere, on g1. Now Black has `1... Re1+`. One rook leaves the fork with a check. White must answer it, `2. Kh2`, and Black uses the move that the check bought to attack the knight, `2... Rc8`. The knight goes home with nothing. The third question failed.

On both boards the queen can fork the same rooks with `1. Qc6`, and it wins nothing on either: the rooks defend each other, and the queen is worth more than a rook. The first question failed.

## deeper

The fork is the plainest case of an idea that the next lessons repeat in other shapes: one move, two threats. A turn is worth one move, like one step of a loop. The defender can spend it on one threat only. A fork gets two for the price of one; a check on top takes the defender's turn away altogether.

Whether a target is real is a small sum, and it is worth doing the same way every time. Take the forker's value F and the target's value T.

```picture
target is          forker captures, then          result for you
the king           (it must move)                 the other target falls
undefended         nothing captures back          + T
defended           the forker is captured         + T - F
```

The last line is positive only when the target is worth more than the forker. That is the whole reason cheap pieces fork best: a pawn that attacks two knights wins 3 - 1 even if both are defended. It is also why the queen, the piece with the longest reach, wins less with forks than her reach suggests: against her, only undefended pieces and the king are real targets.

The knight's geometry gives a quick test. The first chess lesson showed that a knight changes the colour of its square with every move. So from where it stands now, it will next attack squares of the colour it stands on. Two pieces can be forked by your knight on its next move only if both stand on squares of your knight's present colour. In the first example the knight, the king and the queen were all on light squares.

The limit of all this: the three questions look one move ahead. A fork can be prepared by a move that forces a piece onto the right square, and it can be refuted by a quiet reply two moves deep. Counting further ahead has its own lesson later.

## exercise

Work on paper or in your head. For each board, answer the three questions before you decide.

1. Left board, White to move. Find the move that forks the king and the rook, and say what Black's best reply changes.
2. Middle board, White to move. Find the fork. Black answers by moving one knight to defend the other. How many points has White won at the end?
3. Right board. It is the first example with one change: Black's pawn stands on g7, not g6. Predict what happens after `1. Nf6+`.
4. A white knight stands on a dark square. Black's queen is on a light square and Black's rook on a dark square. Can the knight fork them on its next move?

```picture
8  r . . . . . k .       8  . . . . k . . .       8  . . . . . . k .
7  . . . . . . . .       7  . . . . . . . .       7  p p . q . p p p
6  . . . . . . . .       6  . . . . . . . .       6  . . . . . . . .
5  . . . . . . . .       5  . . n . n . . .       5  . . . . . . . .
4  . . . . . . . .       4  . . . . . . . .       4  . . . . N . . .
3  . . . . . . . .       3  . . . P . . . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .       2  P P . . . P P P
1  . . . Q K . . .       1  . . . . . . . K       1  . . . . R . K .
   a b c d e f g h          a b c d e f g h          a b c d e f g h

r5k1/8/8/8/8/8/8/3QK3 w - - 0 1
4k3/8/8/2n1n3/8/3P4/8/7K w - - 0 1
6k1/pp1q1ppp/8/8/4N3/8/PP3PPP/4R1K1 w - - 0 1
```

```hint
Left: a queen attacks along diagonals too. Look for a square with one
diagonal to g8 and another to a8. Middle: which piece attacks two
squares on one rank with one square between them? Right: ask the
second question, is the forking square safe?
```

```answer
1. 1. Qd5+. From d5 one diagonal runs e6, f7, g8 to the king and the
   other c6, b7, a8 to the rook. The rook is undefended and the king
   must move: Kh8, Kh7, Kg7 or Kf8. Then 2. Qxa8. No reply changes
   it, because the check takes Black's one move. With queen against
   a bare king, the mate of the earlier lesson finishes the game.

2. 1. d4. The pawn attacks c5 and e5. Nothing attacks d4. Black's
   best is to keep one knight defended, 1... Ned3 2. dxc5 Nxc5.
   White lost the pawn and won a knight: 3 - 1 = 2 points, the
   "defended" line of the table.

3. 1. Nf6+ gxf6. The pawn on g7 attacks f6, so the forking square
   is not safe, and White has lost a knight for nothing. One pawn
   one square further back turned a winning move into a losing one.

4. No. From a dark square the knight jumps to a light square, and
   from there it attacks only dark squares. The queen on a light
   square cannot be one of them. Both targets must stand on the
   colour the knight stands on now.
```

## quiz

```quiz
q: In chess, why is a fork that gives check so hard to answer?
a: A fork works because the defender has one move for two threats. A check must be answered with that move, so the defender cannot use it to save the other piece, to defend it, or to make a new threat. After the king has dealt with the check, the second target is taken.
```

```quiz
q: A chess queen attacks two enemy knights at once, and each knight is defended by a pawn. What does the fork win, and why?
a: Nothing. If the queen takes a knight, a pawn takes the queen: 3 points won, 9 lost. A defended piece is a real target only for an attacker worth less than it. Against a queen only undefended pieces and the king are real targets.
```

```quiz
q: Your knight forks two enemy rooks. One of the rooks can move away and give check to your king as it goes. Why may the fork win nothing?
a: The check has to be answered, and that costs your move. Then the opponent has a free move for the second rook, or to attack your knight. A target that can leave with a check takes both targets out of the fork.
```

```quiz
q: A chess knight stands on a light square. An enemy king and an enemy rook both stand on dark squares. Can the knight fork them with its next move, and how do you know without trying squares?
a: No. A knight changes the colour of its square each move, so after one move it stands on a dark square and attacks only light squares. It can fork next move only pieces that stand on the colour it is on now.
```

```quiz
q: A pawn moves forward and attacks an enemy bishop and an enemy rook at once. Both are defended. Why does this fork still win material?
a: The pawn is worth 1 point. Whichever piece it takes, even if the pawn is captured back, the trade is 3 or 5 points for 1. Every piece is worth more than a pawn, so defending the targets does not make them safe from it.
```

## mistakes

- Forking defended pieces with a more valuable piece. Nothing is threatened, and the forker may be chased away with gain of time. Do the sum for each target first.
- Jumping onto a square that a pawn attacks. The fork lasts until the pawn captures. Check the forking square before the targets.
- Stopping the count when the fork lands. Ask what the reply is: a check, a capture, or a move that saves one piece and guards the other.
- Leaving pieces undefended. An undefended piece is a real target for everything, the queen included. Two of them, or one and the king, are half of a fork already.
- Watching only for knights. Queens fork along two lines at once, and a pawn forks any two pieces that stand on one rank with one square between them.

## recap

- A fork is one move with two threats, and it wins because the other side has one move.
- A target is real if it is the king, undefended, or worth more than the forker; do the sum before you play.
- The forking square must be safe, and no single reply may answer both threats. A check by a fleeing target is the reply to fear.
- Cheap pieces fork best: the pawn and the knight attack pieces worth more than themselves.
- A knight can fork next move only pieces that stand on the colour of its present square; find the square by jumping backwards from the targets.

## next

Next comes the pin, where the two targets stand in one line and the front one cannot move without giving up the one behind.
