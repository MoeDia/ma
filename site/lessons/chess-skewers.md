---
id: chess-skewers
title: Skewers
part: chess
order: 60
minutes: 22
needs: [chess-pins]
---

## idea

A pin lines up three pieces: your slider, a front piece, and something worth more behind it. The front piece stays, because moving would give up the piece behind. Turn the two enemy pieces round and the same line works the other way.

```term skewer
a slider attacks a valuable enemy piece, and behind it on the same line stands a second enemy piece. The front piece has to move out of the attack, and the slider then captures the piece behind.
```

In a pin the front piece cannot afford to move. In a skewer it cannot afford to stay. Staying loses the more valuable piece, so it steps off the line, and the attack that was aimed at it goes on to the next piece.

The strongest skewer has the king in front. An attack on the king is a check, and a check must be answered at once. The king cannot solve it the way another piece might, by letting itself be defended: it has to leave the line, or the line has to be blocked, or the slider captured. If neither of the last two is possible, the king steps aside and the piece behind is lost. This is the line trick with the fork's best feature, a check that takes the defender's one move.

As with every tactic so far, a skewer wins only if the sum comes out, and there are three questions:

1. **Must the front piece move?** Yes if it is the king, or if it is worth more than your slider. A defended rook attacked by your queen can stay where it is.
2. **Is the back piece a real target?** It must be undefended, or worth more than your slider.
3. **Can the front piece do anything useful as it leaves?** It might step to a square from which it defends the back piece, or leave with a check and win a move.

Skewers belong to open boards. They need long empty lines, so they appear most when many pieces have been exchanged and the kings walk out into the open.

## example

White to move on all three boards.

```picture
8  . . . . . . q .       8  . . . r . . . .       8  . . . . . . . .
7  p . . . . . . p       7  . . . . . . . .       7  . . . . . . . .
6  . . . . . . . .       6  . . . . . . . .       6  . . . r . . . .
5  . . . k . . . .       5  . . . . . . . .       5  . . . k . . . .
4  . . . . . . . .       4  . . . k . . . .       4  . . . . . . . .
3  . . . . . . . .       3  . . . . . . . .       3  . . . . . . . .
2  P . . . . . P P       2  . . . . . . K .       2  . . . . . . K .
1  . . . B K . . .       1  . . . . . . . R       1  . . . . . . . R
   a b c d e f g h          a b c d e f g h          a b c d e f g h

6q1/p6p/8/3k4/8/8/P5PP/3BK3 w - - 0 1
3r4/8/8/8/3k4/8/6K1/7R w - - 0 1
8/8/3r4/3k4/8/8/6K1/7R w - - 0 1
```

Left. Black has a queen against a bishop. But the king on d5 and the queen on g8 stand on one diagonal, d5, e6, f7, g8, with nothing between. `1. Bb3+` puts the bishop on that diagonal from the other end. Go through the ways out of check. Capture: nothing attacks b3. The queen aims at it, but her own king is in the way. Block: the only square between is c4, and no black piece can reach it. So the king moves, and it has six squares, all off the diagonal. Whichever it picks, `2. Bxg8`. One check has won a queen.

Middle. King and rook share the d-file. `1. Rd1+`, the king has six squares, none of them near d8, and `2. Rxd8`. With rook against a bare king, the earlier lesson finishes the game.

Right. The same idea with the black rook two squares closer. `1. Rd1+` is still a check through the king at the rook. But now the king can step to c6, c5, e6 or e5, squares next to d6, and from there it defends its rook. If White takes the rook, the king takes back: the rooks are traded and nothing is won. The third question failed: the front piece left the line and guarded the back piece in one move.

## deeper

Put the pin and the skewer on one drawing. The geometry is identical. Only the order of values differs, and with it which enemy piece is in trouble.

```picture
   your slider  ----->  front piece  ----->  back piece

   pin:     front worth less      front must stay, and is the target
   skewer:  front worth more      front must go, back is the target
```

The same picture explains why both need a slider: the attack has to carry on through the square the front piece leaves. Some players call that carried-on attack an x-ray.

The sum for the back piece is the fork's sum. If nothing defends it, you win its full value. If something defends it, you win its value minus your slider's, which is a gain only when your slider is the cheaper piece. A bishop that skewers a queen and a defended rook wins 5 - 3. A queen doing the same wins nothing.

What is new is the front piece's choice of square. A forked piece leaves, and any safe square will do. A skewered piece leaves in a direction, and the right board showed that the direction can matter: a king is a short-range defender, so it can guard a back piece that stands within one square of where it lands, and nothing further away. Measure that distance before you count on the capture.

Skewers are usually prepared, not found. The pieces rarely stand on one line by chance, but a move can force them there. A threat that must be answered by a capture on a certain square, or a check that leaves the king only one line to walk on, puts the front piece in place. The last step of the exercise is of that kind: White's first move threatens something else entirely, and the reply that stops it sets the king and the rook on one rank.

The limit is the same as for the fork: the three questions look one move ahead, and a line that is open now can be shut by a single pawn move.

## exercise

Work on paper or in your head. Predict before the hint and the answer.

1. White to move. A white bishop attacks a black rook, and behind the rook on the same diagonal stands Black's queen. Pin or skewer? Now swap the rook and the queen. Which is it, and which black piece does White expect to capture in each case?
2. On the right board of the example, name the king moves after `1. Rd1+` that do not save the rook.
3. The board below, White to move. White's pawn is one step from becoming a queen, but its own rook stands in the way, and Black's rook attacks the pawn from behind. Predict what happens after `1. Rb8`. Then find the rook move that wins.

```picture
8  R . . . . . . .
7  P . . . . k . .
6  . . . . . . . .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . . . . P K .
1  r . . . . . . .
   a b c d e f g h

R7/P4k2/8/8/8/8/5PK1/r7 w - - 0 1
```

```hint
Step 3: when White's rook leaves a8, the pawn threatens to promote,
so Black has to capture it. After that capture, look at the 7th
rank: which two black pieces stand on it? White's rook needs a
square from which its next move is a check along that rank.
```

```answer
1. Rook in front, queen behind: a pin. The rook is the target,
   because it cannot move without giving up the queen. Queen in
   front, rook behind: a skewer. The queen must move, and White
   expects to capture the rook, if the queen cannot guard it from
   her new square.

2. Kc4 and Ke4. Both are two squares from d6, too far for a king to
   defend it, so 2. Rxd6 wins the rook. The other four king moves,
   to c6, c5, e6 and e5, all guard d6.

3. 1. Rb8 Rxa7 and the pawn is gone for nothing. Rc8 and Rd8 end
   the same way, and on e8, f8 or g8 the king takes the rook.
   1. Rh8 wins. The threat is 2. a8=Q. So 1... Rxa7, and now
   Black's king on f7 and rook on a7 stand on the 7th rank with
   nothing between: 2. Rh7+. The king has six moves and none of
   them reaches a7. 3. Rxa7. White gave a pawn and won a rook,
   5 - 1 = 4 points, and is left with rook and pawn against a bare
   king. The first move did not skewer anything. It made a threat
   whose only answer built the skewer.
```

## quiz

```quiz
q: In chess, a pin and a skewer both put a slider and two enemy pieces on one line. What is the difference, and which enemy piece is lost in each?
a: The order of the two pieces. In a pin the less valuable one is in front: it cannot move without giving up the piece behind, so it is the target. In a skewer the more valuable one is in front: it has to move out of the attack, and the piece behind it is captured.
```

```quiz
q: Why is a chess skewer with the king as the front piece the hardest kind to answer?
a: The attack on the king is a check, and a check must be answered with the next move. If the slider cannot be captured and the line cannot be blocked, the king has to leave the line. That uses up the defender's one move, so nothing can be done for the piece behind.
```

```quiz
q: A rook gives check to a king along a file, and behind the king on that file, one square beyond it, stands the king's own rook. Why does this skewer probably win nothing?
a: The king can step to a square that is still next to its rook and defends it. Then capturing the rook loses the capturing rook to the king: an even trade. A skewer wins the back piece only if the front piece cannot guard it from the square it moves to.
```

```quiz
q: Your queen attacks an enemy queen, and behind her on the same line stands an enemy rook that a pawn defends. The enemy queen moves away. What do you win by taking the rook?
a: You lose points. Queen takes rook, pawn takes queen: 5 won, 9 lost. A defended back piece is a real target only for a slider worth less than it, such as a bishop taking a rook, which wins 5 - 3.
```

```quiz
q: In a chess endgame, why should a player avoid leaving the king and a rook on the same open rank, file or diagonal?
a: One check along that line by an enemy rook, bishop or queen is a skewer: the king must step off the line and the rook behind it is taken. With few pieces left the lines are long and empty, so nothing is there to block the check.
```

## mistakes

- Skewering with a piece worth more than what stands behind, when that piece is defended. The front piece moves, and your capture loses points. Do the sum for the back piece.
- Forgetting the king's reach. A king that steps one square can guard a piece next to its new square. Count the distance from the king's escape squares to the back piece.
- Leaving your own king and a piece on one open line. In the endgame every such line is an invitation. Move one of them off it before the check comes.
- Looking only for skewers that already exist. Ask which move would force two pieces onto one line: a threat of promotion, or a check with one answer.
- Treating a pin as a skewer. Against a pin the answer is to block or to move the back piece; against a skewer it is to move the front piece somewhere useful. Look at which piece is in front first.

## recap

- A skewer is a pin with the pieces in the other order: the valuable piece is in front, it must move, and the piece behind is taken.
- With the king in front the skewer is a check, and the check takes the defender's one move.
- The back piece must be a real target: undefended, or worth more than the slider.
- The front piece chooses where it goes, so check whether it can guard the back piece from there or leave with a check.
- Skewers come from open lines and are often set up by a threat that forces two pieces onto one line.

## next

Next comes the discovered attack, where the line belongs to your own two pieces: one steps aside and the one behind it attacks.
