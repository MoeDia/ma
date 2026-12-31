---
id: chess-basic-mates
title: Mate with king and queen, king and rook
part: chess
order: 30
minutes: 30
needs: [chess-check-mate]
---

## idea

Checkmate needs the king attacked and every square around it taken. A king in the middle of the board has eight squares around it, a king on the edge five, a king in the corner three. With only a king and a rook, or a king and a queen, there is never enough to take eight: every mate with these pieces happens on the edge. So the work is to drive a king that does not want to go there, and both mates use the same three steps.

```term fence
a rank or file that a rook or queen holds from end to end. The enemy king cannot step onto it, because every square of it is attacked, so it cannot cross it.
```

1. **Fence.** Put the rook or queen on a line between the two kings. The enemy king now lives in the part of the board on its side of the fence.
2. **Bring your king.** The piece alone can hold the fence but cannot move it past a king that stands next to it. Your king has to come and take squares away.
3. **Push.** When the enemy king has no square left on its line except backwards, give check along that line. It steps back, and the fence moves one line forward. On the last line there is no backwards, and the same check is mate.

Two ideas make the push work.

```term facing kings
the two kings stand on one file with exactly one square between them. Each king takes from the other the three squares between them. Players call this the opposition.
```

```term waiting move
a move that changes nothing important, played because the other side must move and every move it has makes its position worse. Chess has no passing, so a waiting move is how you hand the turn over.
```

The rook needs the full method. The queen is quicker: she can fence a king in without help, from a square the king cannot attack. In both mates, one question comes before every move: after this, does their king have a legal move? If not, and it is not check, it is stalemate.

## example

**King and rook.** White to move. The rook holds the 5th rank, Black's king lives on ranks 6 to 8.

```picture
8  . . . . . . . .       8  . . . . . . . .
7  . . . . k . . .       7  . . . . . . k .
6  . . . . . . . .       6  . R . . . . . .
5  R . . . . . . .       5  . . . . . . K .
4  . . . K . . . .       4  . . . . . . . .
3  . . . . . . . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .
1  . . . . . . . .       1  . . . . . . . .
   a b c d e f g h          a b c d e f g h

8/4k3/8/R7/3K4/8/8/8 w - - 0 1
8/6k1/1R6/6K1/8/8/8/8 w - - 12 7
```

Before each move White asks four questions, in this order:

1. Is there a mate? Play it.
2. Is their king next to the rook? Move the rook to the far end of its line.
3. Is their king not touching the fence? Move the fence up to the line right in front of it. If the rook is within one file of their king, move it to the far end first.
4. Their king touches the fence. Get your king onto the line right behind the fence. Once there: if the kings face each other, push, which means the rook steps one line forward and gives check. If they are one file apart, play a waiting move with the rook, one square along the fence at its far end. If they are further apart, step the king one file towards theirs.

Here is the whole game, with Black defending as stubbornly as it can:

```text
1. Ra6 Kd7   2. Kd5 Ke7   3. Rb6 Kf7   4. Ke5 Kg7   5. Kf5 Kh7
6. Kg5 Kg7   7. Rb7+ Kh8  8. Kh6 Kg8   9. Ra7 Kf8  10. Kg6 Ke8
11. Kf6 Kd8  12. Ke6 Kc8  13. Kd6 Kb8  14. Rh7 Kc8  15. Rg7 Kb8
16. Kc6 Ka8  17. Kb6 Kb8  18. Rg8#
```

`1. Ra6` is question 3: the king on e7 does not touch the 5th rank, so the fence goes to the 6th. `2. Kd5` is question 4, and the kings face each other, but it is Black's turn, so Black steps aside. After `2... Ke7` the kings are one file apart and it is White's turn: `3. Rb6` waits. Now Black must move. Stepping back in front of White's king allows the push, so the king runs, `3... Kf7`, and White's king follows one file behind. On h7 the board ends. After `6. Kg5` Black's only moves are back to g7 or g8 or into the corner. It chose g7: the right board. The kings face each other and it is White's move: `7. Rb7+`. The three squares in front of Black's king belong to White's king, the squares beside it are on the rook's rank, so it must step back. The fence is on the 7th rank.

Moves 8 to 18 are the same round again, one line further. `14. Rh7` is question 2, the king had come next to the rook. `15. Rg7` is the waiting move. At the end `17... Kb8` is the only move Black has, the kings face each other, and the push `18. Rg8#` is mate because there is no line behind.

**King and queen.** The queen fences on her own, from a knight's jump away.

```picture
8  . . . . . . . .       8  . . . . . k . .
7  . . . . . . . .       7  . . Q . . . . .
6  . . . . * * . .       6  . . . . . . . .
5  . . . . k . . .       5  . . . . . . . .
4  . . . . . * . .       4  . . . . . . . .
3  . . . Q . . . .       3  . K . . . . . .
2  . . . . . . . .       2  . . . . . . . .
1  K . . . . . . .       1  . . . . . . . .
   a b c d e f g h          a b c d e f g h

8/8/8/4k3/8/3Q4/8/K7 b - - 1 1
5k2/2Q5/8/8/8/1K6/8/8 b - - 13 7
```

On the left White has just played `1. Qd3` from b1. A queen attacks along lines and a knight's jump is on none of her lines, so from there she gives no check, the king cannot attack her, and she takes five of its eight squares. The three stars are all it has, and all three lead away from her. When the king steps, the queen makes the same step and is a knight's jump away again. If she still is one without moving, the turn is free for White's king.

```text
1. Qd3 Ke6   2. Qd4 Ke7   3. Qd5 Kf6   4. Kb2 Kg6   5. Qe5 Kf7
6. Kb3 Kf8   7. Qc7 Kg8   8. Kc4 Kh8   9. Kd5 Kg8  10. Ke6 Kh8
11. Kf6 Kg8  12. Qg7#
```

After `6... Kf8` the king is on the edge, and the queen stops following. `7. Qc7` puts the fence on the line next to the edge (right board) and she stays there. The king can only walk along the 8th rank. White's king walks to the 6th rank, the line behind the fence, and towards the other king. As soon as it is within one file, the queen steps to the square in front of the enemy king, guarded by her own king: `12. Qg7#`.

## deeper

Why can the push not fail? Take the right-hand rook board. The king on g7 has eight squares around it. f6, g6 and h6 are attacked by White's king, because the kings face each other. After `Rb7+` f7 and h7 are on the rook's rank. That leaves f8, g8 and h8: only backwards. The rook cannot be captured, because it checks from at least two files away. Nothing in this depends on where on the board it happens, so it works on every line, and on the last line the three squares behind do not exist.

Why does the king have to walk into it? Running sideways ends at the edge of the board, and there it must turn back. The waiting move makes sure the turn is Black's at that moment.

A program that plays the four questions against every possible defence, from every position with the rook between the kings, confirms it: the rook is never lost, there is never a stalemate, and every game ends in mate. It also shows the cost. One round takes up to eleven moves:

```picture
lines left to their king     1    2    3    4    5    6
moves to mate, at most      17   27   36   47   58   69
```

The draw by fifty moves from the last lesson applies here, since nothing is captured and no pawn moves. With four lines or fewer the method stays inside the limit. With five or six it can fail on the clock, so set the first fence on the side where their king has the fewest lines. The method is the safe way, not the short one: with perfect play the rook mates in at most 16 moves from any position, and the queen in at most 10.

The queen's one trap is the corner. A queen a knight's jump from a king in the corner takes all three of its squares without check: stalemate. That is the reason she stops following once the king is on the edge. With the queen on the line next to the edge and not a knight's jump from a cornered king, the king always has a square along the edge.

## exercise

Work on paper or in your head.

1. White: king b6, queen c2. Black: king a8. White to move: `k7/8/1K6/8/8/8/2Q5/8 w - - 0 1`. Predict which queen moves mate, and which stalemate. Use the three ways out of check for each.
2. Change one thing: the queen is a rook on c2. Which move mates now? Does any rook move stalemate?
3. White: king e6, rook a7. Black: king d8. White to move: `3k4/R7/4K3/8/8/8/8/8 w - - 0 1`. Go through the four questions and name White's move. Then answer each of Black's two replies.

```hint
In step 1 the white king already takes a7 and b7. Black's only free
square is b8, so ask of each queen move: does it attack a8, and does
it attack b8? In step 3 the kings are one file apart and it is
White's turn.
```

```answer
1. Mates: Qc8# and Qa2#, and also Qa4#. Each attacks a8 along a
   line that also covers b8 or leaves b8 to the queen: on c8 the
   queen checks along the 8th rank, through b8. On a2 or a4 she
   checks along the a-file, and b8 ... is free. So look again:
   after Qa4+ the king goes to b8. Only Qc8# is mate.
   Stalemates: Qc7 and Qh2. Both attack b8 and not a8, and a7 and b7
   were already taken, so Black has no move and is not in check.

2. Rc8#. The rook checks along the 8th rank and takes b8, the king
   takes a7 and b7. No rook move stalemates: a rook on the c-file
   or the 2nd rank never attacks b8 without also attacking a8, so
   Black always has Kb8 or is in check.

3. No mate, the rook is not attacked, the king on d8 touches the
   fence, White's king is on the line behind it, and the kings are
   one file apart: a waiting move at the far end, Rb7 is too near,
   so Rh7 (the far end) or, with the rook already there, Rg7.
   Then 1... Ke8 steps in front of the king: 2. Rh8#.
   And 1... Kc8 runs: 2. Kd6 follows. After 2... Kb8 3. Kc6 Ka8
   4. Kb6 Kb8 the kings face each other: 5. Rh8#. If Black turns
   back with 2... Kd8, that is facing at once: 3. Rh8#.
```

## quiz

```quiz
q: Why can king and rook only checkmate a lone king on the edge of the chess board?
a: Mate needs every square around the king taken. In the middle there are eight, and a rook and a king cannot attack all eight and the king's own square at once. On the edge three of them do not exist: the rook's check takes the edge line, and the facing king takes the three squares in front.
```

```quiz
q: In the chess ending king and queen against king, why is the queen placed a knight's jump from the enemy king?
a: A knight's jump is on none of the queen's lines, so she gives no check and the king cannot attack her, and from there she takes five of its eight squares. The three left all lead away from her, so the king is driven towards the edge without the help of her own king.
```

```quiz
q: In king and rook against king, the two kings face each other with one square between and it is your move with the rook's side. What do you play, and why can the lone king only go backwards?
a: Check with the rook along the king's line, from far away. Your king attacks the three squares between the kings, the rook attacks the squares beside the king, and the rook is too far to be captured. Only the three squares behind are left.
```

```quiz
q: In king and rook against king, your king stands one file to the side of facing the enemy king, and it is your move. Stepping in front lets their king step aside again. What solves it?
a: A waiting move: the rook moves one square along its own line, far from their king. Nothing changes except whose turn it is. Now their king must move, and stepping in front of your king allows the check that pushes it back.
```

```quiz
q: A lone black king stands on a8. White's queen moves to c7 and White's king is far away. What has happened in this chess game?
a: Stalemate. From c7, a knight's jump from the corner, the queen attacks a7, b7 and b8, all three squares the king has, and does not attack a8. Black is not in check and has no legal move, so the game is a draw.
```

```quiz
q: A chess player with king and rook starts the fence six lines from the edge, and the defender plays as well as possible. The method of pushing one line at a time can take 69 moves. Why does that matter?
a: A game is drawn when fifty moves by each side pass with no capture and no pawn move, and this ending has neither. The fence should be set on the side where the enemy king has the fewest lines, so that the mate comes inside the limit.
```

## mistakes

- Checking again and again. A check that does not take squares away lets the king walk back to the middle. Only the push is a useful check: kings facing, check along the king's line.
- Leaving the rook near their king. A king next to the rook attacks it, and the rook has to spend a move running. Keep it at the far end of its line.
- Following a king into the corner with the queen. A knight's jump from a cornered king is stalemate. Once the king is on the edge, park the queen on the next line and bring the king.
- Stepping your king in front of theirs when it is their turn. They step aside and nothing is gained. Come to one file apart and let the waiting move give them the turn.
- Forgetting the question before every move: will their king have a legal move after this?

## recap

- A king and a rook, or a king and a queen, can only mate on the edge, so the whole method is driving the king there.
- Fence, bring the king, push: a rook or queen on a line cannot be crossed, and a check along the king's own line with the kings facing forces it back one line.
- A waiting move passes the turn when the kings are one file from facing.
- The queen fences alone from a knight's jump away, except against a king in the corner, where that square is stalemate.
- The method always works but is slow, so start the fence where their king has the fewest lines.

## next

Next come the mates that happen in the middle of a game: the back rank, the smothered king, and the queen with one helper, each as a shape to recognise.
