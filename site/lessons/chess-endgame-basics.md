---
id: chess-endgame-basics
title: Endgame basics: opposition and key squares
part: chess
order: 100
minutes: 30
needs: [chess-pawn-structure]
---

## idea

The last lesson ended with a pawn ahead and the pieces exchanged. What is left is a king and a pawn against a king, and the question is whether the pawn can be made a queen. In the middlegame such a question gets an opinion. Here it gets an answer: with so few pieces every position is known to be a win or a draw, and a few rules give the answer without looking ahead more than a move or two.

Two facts from the basic mates carry over. The king is now a strong piece, because nothing is left to attack it. And the lesson on mating with a rook used facing kings: two kings on one file with one square between them take from each other the three squares in between.

```term opposition
the kings face each other with one square between, and it is the other side's turn. Chess has no passing, so that side's king must step aside or back, and your king may advance. You have the opposition when the kings face and you have just moved.
```

```term zugzwang
a position where the side to move would be fine if it could pass, and every move it has makes things worse. The opposition is the simplest case.
```

The opposition is a means. The end is a square.

```term key square
a square for the attacking king from which the pawn promotes whatever the defender does and whoever is to move, as long as the pawn cannot simply be captured first. For a pawn on its second, third or fourth rank, and not on the a- or h-file, the key squares are the three squares two ranks in front of it.
```

A white pawn on e4 has the key squares d6, e6 and f6. So the play has a clear shape. The attacker's king walks in front of its pawn towards a key square. The defender's king stands in the way, and uses the opposition to keep the attacker out of all three. The pawn stays behind until the king has done its work.

The third rule is for a pawn that runs alone, with its own king too far away to help.

```term square of the pawn
the square on the board with the pawn at one corner and the promotion square at another. If the defending king is inside it, or can step inside on its move, it catches the pawn. If not, the pawn promotes.
```

## example

White's king stands in front of its pawn, and the kings face each other.

```picture
8  . . . . . . . .
7  . . . . k . . .
6  . . . . . . . .
5  . . . . K . . .
4  . . . . P . . .
3  . . . . . . . .
2  . . . . . . . .
1  . . . . . . . .
   a b c d e f g h

8/4k3/8/4K3/4P3/8/8/8 b - - 0 1
```

Black to move. White has the opposition. Before reading on: which squares does White's king want, and which of them can Black still guard after moving?

Black must step aside. After `1... Kd7` White goes the other way, `2. Kf6`, onto a key square. The rest is the main line: `2... Ke8 3. Ke6 Kd8 4. Kf7 Kd7 5. e5 Kd8 6. e6 Kc7 7. e7 Kd7 8. e8=Q+`. The king led, and the pawn followed only when the squares in front of it were held. After `1... Kf7` the same happens on the other side with `2. Kd6`.

Now the same board with White to move.

```picture
8  . . . . . . . .
7  . . . . k . . .
6  . . . . . . . .
5  . . . . K . . .
4  . . . . P . . .
3  . . . . . . . .
2  . . . . . . . .
1  . . . . . . . .
   a b c d e f g h

8/4k3/8/4K3/4P3/8/8/8 w - - 0 1
```

Black has the opposition and it is a draw. White's king cannot reach d6, e6 or f6: whichever way it steps, Black faces it again. The main line is `1. Kd5 Kd7 2. e5 Ke7 3. e6 Ke8 4. Kd6 Kd8 5. e7+ Ke8 6. Ke6`, and Black has no legal move and is not in check. Stalemate.

One move in that line is the only one. After `3. e6` Black has four king moves, and `3... Ke8` is the single one that draws. The king steps straight back, so that whichever side White's king comes to, Black can face it. `3... Kd8` loses to `4. Kd6`, when White has the opposition with the pawn on the sixth rank.

The pawn alone. White's king is too far away to matter.

```picture
  8  . . + + + + + .      the square of the pawn on g4:
  7  . . + + + + + .      from g4 up to g8, and as many
  6  . . + + + + + .      files to the side, c to g
  5  . k + + + + + .
  4  . . + + + + P .
  3  . . . . . . . .
  2  . . . . . . . .
  1  K . . . . . . .
     a b c d e f g h

  8/8/8/1k6/6P1/8/8/K7
```

Black's king on b5 is one step outside. If it is Black's move, `1... Kc5`, `1... Kc4` or `1... Kc6` steps inside and the pawn is caught: `1... Kc5 2. g5 Kd6 3. g6 Ke7 4. g7 Kf7 5. g8=Q+ Kxg8`. If it is White's move, `1. g5` makes the square smaller, from d5 to g8, the king is two files outside, and the pawn promotes.

## deeper

Why are the key squares two ranks ahead and not one? Take the first board and move the pawn back one square, to e3, with White to move. The kings face each other and White must move, which was a draw with the pawn on e4. Now White plays `1. e4`. The pawn has moved, the kings have not, and it is Black's turn: the first board, which White wins. A pawn behind its king is a waiting move held in reserve, the same idea the rook used in the basic mates. A king two ranks in front of its pawn always has that spare move, so the opposition can always be taken. A king one rank in front has none.

The rule changes as the pawn advances, because less room is left for the defender:

```picture
pawn on              key squares (pawn on the e-file)
2nd, 3rd, 4th rank   three squares two ranks ahead
5th rank             six: d6 e6 f6 and d7 e7 f7
6th rank             d7 e7 f7; from d6 or f6 it depends on the move
```

So a king on the sixth rank in front of its pawn on the fifth wins whoever is to move: it already stands on a key square.

The edge of the board breaks all of this. With an a-pawn or an h-pawn, a defending king that reaches the corner in front of the pawn cannot be driven out. There is no file on the far side for the attacker's king to go round, and pushing the pawn ends in stalemate: with White's king on b6, the pawn on a5 and Black's king on a8, `1. a6 Kb8 2. a7+ Ka8 3. Ka6` leaves Black no move. Every such position is a draw.

The square of the pawn is the big-O counting of the programming lessons: nobody plays the race out, they compare two distances. A king moves diagonally as fast as straight, so its distance to the promotion square is the larger of the files and the ranks between them. The pawn's distance is its ranks to go. One detail: a pawn on its second rank may jump two squares, so draw its square as if it stood on the third.

These results are exact, and they are the reason the middlegame advice to exchange pieces when ahead needs a second look before the last exchange: one pawn more is a win only if the king gets to a key square.

## exercise

White's king is in front of its pawn, and the pawn has not moved yet.

```picture
8  . . . . . . . .
7  . . . . . . . .
6  . . . . . . . .
5  . . . . k . . .
4  . . . . . . . .
3  . . . . K . . .
2  . . . . P . . .
1  . . . . . . . .
   a b c d e f g h

8/8/8/4k3/8/4K3/4P3/8 w - - 0 1
```

1. Name the key squares of the pawn on e2. Which of them does Black's king guard?
2. Predict the result with White to move, and with Black to move. Then give White's first two moves in the case that wins.
3. Change one thing: Black's king stands on e6, not e5, and White is to move. Which first moves win, and why does the opposition not matter here?
4. A new board: White's king on a1, a white pawn on h4, Black's king on c5. Draw the square of the pawn. What is the result with White to move, and with Black to move?

```hint
A pawn on e2 has its key squares on the fourth rank. A king
guards a square when it stands next to it. In step 4 the square
has corners h4, h8, d8 and d4.
```

```answer
1. d4, e4 and f4. Black's king on e5 stands next to all three.

2. White to move: a draw. White's king cannot step onto d4, e4
   or f4, and the spare pawn moves do not help because Black
   answers each by keeping the kings facing.
   Black to move: White wins. Black must give way, for example
   1... Kd5, and 2. Kf4 steps onto a key square on the other
   side. The main line goes on 2... Ke6 3. Ke4 Kd6 4. Kf5, with
   the king always in front of the pawn, and the pawn promotes
   on move 13.

3. 1. Kd4, 1. Ke4 and 1. Kf4 all win, and no other move does.
   Each puts the king on a key square, and from a key square
   the result no longer depends on whose move it is. That is
   what the word means. The opposition is only the way to get
   there when the defender is in the way.

4. The square runs from h4 to h8 and four files to the left, to
   d. The king on c5 is one file outside.
   White to move: 1. h5, the square shrinks to e5, and the king
   cannot catch the pawn. White wins.
   Black to move: 1... Kd4, Kd5 or Kd6 steps inside, and the
   pawn is caught. A draw.
```

## quiz

```quiz
q: In a chess endgame with king and pawn against king, the kings face each other with one square between. Why does it matter so much whose move it is?
a: Chess has no passing. The side that must move has to take its king off the facing square, and the other king may then advance past it. The side that does not have to move has the opposition, and it decides whether the attacker's king reaches a key square.
```

```quiz
q: A white pawn stands on c3 with the kings somewhere near. Which squares must White's king reach to be sure of promoting, and why is the pawn itself not pushed first?
a: b5, c5 or d5, the three squares two ranks in front of the pawn. A pawn pushed early runs ahead of its king, the defender blocks it, and the king can no longer get in front. Kept back, the pawn is also a spare move that hands the turn to the defender.
```

```quiz
q: White has a king and an h-pawn against a lone king that already stands on h8. Why can White not win, however close the white king is?
a: The defender shuttles in the corner and cannot be driven out, because there is no file beyond the h-file for the attacking king to go round. When the pawn reaches the seventh rank the defender has no legal move and is not in check, which is stalemate.
```

```quiz
q: A white pawn on b5 runs for promotion with no king near it except Black's on f6, and it is Black's move. Does the king catch it? Use the square of the pawn.
a: Yes. The pawn has three moves to b8, so its square runs from b5 to b8 and three files across, to the e-file. The king on f6 is one file outside and steps inside with its move, for example to e6 or e7, so it reaches the pawn or the promotion square in time.
```

```quiz
q: White's king stands on e6, a white pawn on e5, Black's king on e8. Why does White win whether or not it is White's move?
a: A pawn on the fifth rank has six key squares, the three in front of it on the sixth rank and the three on the seventh. White's king already stands on one of them, and from a key square the pawn promotes whoever is to move.
```

## mistakes

- Pushing the pawn first. The pawn gets ahead of its king, the defender stands in front of it, and the key squares can no longer be reached. King first, pawn after.
- Stepping to the side as the defender. `3... Kd8` in the example loses and `3... Ke8` draws. Go straight back, so you can face the attacking king on either side.
- Forgetting stalemate with the pawn on the seventh rank. If the pawn reaches the seventh with check, it is usually a draw. Arrange to reach it without check.
- Counting the race move by move. Draw the square of the pawn and see whether the king is in it. Remember a pawn on its second rank counts as on its third.
- Exchanging the last pieces without asking this lesson's question. A pawn ahead with the king unable to reach a key square is a draw.

## recap

- With king and pawn against king the result is known exactly, and it turns on whether the attacking king reaches a key square.
- Key squares are the three squares two ranks in front of a pawn on its second to fourth rank; a king on one wins whoever is to move.
- The opposition, kings facing with the other side to move, is how a king forces its way to a key square or keeps the other out.
- A pawn running alone is judged by its square: a king inside it, or able to step in, catches the pawn.
- An a-pawn or h-pawn does not win against a king in the corner.

## next

Next: the endings that come up most often, a rook and pawn against a rook, and the two positions that decide almost all of them.
