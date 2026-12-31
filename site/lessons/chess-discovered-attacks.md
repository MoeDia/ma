---
id: chess-discovered-attacks
title: Discovered attacks
part: chess
order: 70
minutes: 25
needs: [chess-skewers]
---

## idea

In a pin and a skewer the line holds one of your pieces and two of theirs. Now put two of your own on it. Your slider aims at an enemy piece, but one of your own pieces stands in between, so there is no attack yet. Move the piece in between and the attack appears, without the slider moving at all.

```term discovered attack
a piece moves off a line and so opens an attack by a slider of its own side that stood behind it.
```

A fork is one piece making two threats. This is two pieces making one threat each, in a single move: the slider attacks along the opened line, and the piece that stepped aside is free to attack something from its new square. The defender, as always, has one move.

```term discovered check
a discovered attack on the king. The piece that moved gives no check itself; the slider behind it does.
```

A discovered check gives the moving piece a freedom no other move has. The check must be answered at once, and capturing the piece that moved does not answer it, because that piece is not the one giving check. So it may land on a square attacked by pawns and pieces and take what it likes. Only the king itself could capture it, if it lands next to the king unguarded.

```term double check
the piece that moves off the line gives check too, so two pieces check the king at once.
```

The lesson on check showed what follows: a capture removes one checker, a block closes one line, and the other check remains. A double check can only be answered by a king move. If the king has no square, it is mate, even when both checking pieces could be captured.

Three things have to be right. The line behind the front piece must really reach the target once it is open. The front piece must have a move that does something: a check, a capture, or an attack on something big. And the two threats must not have one answer.

## example

White to move on all three boards.

```picture
8  . q . . k . . .       8  r . b . k b n r       8  r n b k . b . r
7  p p p . . p p p       7  p p . . . p p p       7  p p . . . p p p
6  . . . . . . . .       6  . . . . p . . .       6  . . p . . . . .
5  . . . . N . . .       5  . . . p P . . .       5  . . . . q . . .
4  . . . . . . . .       4  . . . q . . . .       4  . . . . n . . .
3  . . . . . . . .       3  . . . B . . . .       3  . . . . . . . .
2  P P . . . P P P       2  P P . . . P P P       2  P P P B . P P P
1  . . . . R . K .       1  R N B Q K . . R       1  . . K R . B N R
   a b c d e f g h          a b c d e f g h          a b c d e f g h

1q2k3/ppp2ppp/8/4N3/8/8/PP3PPP/4R1K1 w - - 0 1
r1b1kbnr/pp3ppp/4p3/3pP3/3q4/3B4/PP3PPP/RNBQK2R w KQkq - 0 9
rnbk1b1r/pp3ppp/2p5/4q3/4n3/8/PPPB1PPP/2KR1BNR w - - 0 10
```

Left: the slider checks, the front piece takes. The rook on e1 aims up the e-file at the king on e8, and only White's own knight is in the way. Every one of the knight's eight moves is a check. The question is which one also does something. `1. Nc6+` attacks the queen on b8. Look at c6: the pawn on b7 attacks it. It does not matter. `bxc6` would leave the king in check from the rook, so it is not a legal move. Black has two legal moves, `Kf8` and `Kd7`, and after either the knight takes the queen. Compare `1. Nd7+`, which also attacks the queen: d7 is next to the king, and `1... Kxd7` answers the check by taking the knight.

Middle: the front piece checks, the slider takes. This position comes from the opening moves `1. e4 e6 2. d4 d5 3. e5 c5 4. c3 Nc6 5. Nf3 Qb6 6. Bd3 cxd4 7. cxd4 Nxd4 8. Nxd4 Qxd4`. Black has won a pawn, and the queen on d4 seems safe because the bishop on d3 stands between her and White's queen. `9. Bb5+`. The bishop leaves the d-file with a check, and the queen on d1 now attacks the queen on d4. Black has three legal moves, `Bd7`, `Kd8` and `Ke7`. All three deal with the check and none with the queen: `10. Qxd4`. Here the roles are the other way round, and the result is the same: two threats, one move.

Right: both check. The rook on d1 aims at the king on d8 through its own bishop on d2. `10. Bg5+` opens the file, and the bishop itself checks along g5, f6, e7, d8. Black's knight on e4 attacks the bishop, and so does the queen on e5. Neither capture is legal, because the rook's check would remain. No block is legal either, for the same reason on the other line. Black has two legal moves, both with the king, and each walks into mate: `10... Kc7 11. Bd8#` or `10... Ke8 11. Rd8#`. Black is a queen and a knight ahead and cannot use either.

## deeper

Compare the drawings of the last three lessons.

```picture
pin, skewer:   your slider --> their piece --> their piece

discovered:    your slider --> YOUR piece  --> their piece
                               (moves away,
                                with a threat of its own)
```

The front piece is the difference. In a pin it is theirs and it is stuck. Here it is yours, and it is the freest piece on the board, because its move is the one that fires the slider.

Why can only the king capture the piece that moved in a discovered check? The lesson on check gave three ways out: capture the checker, block its line, move the king. The piece that moved is not the checker, and the square it landed on is not on the checker's line, since it has just left that line. So capturing it is none of the three, unless the capture is itself a king move to a safe square. That is the whole proof, and it is the legal-move filter again: any other capture is a move that leaves the king attacked, and is thrown away.

Double check is the same argument used twice. Two checkers stand on two different lines. One move can capture one piece or put one piece on one line. Only moving the target ends both attacks.

Without a check the freedom is smaller, and here the simple story ends. If the slider's target is a queen and not a king, the defender may answer however it likes, and one move sometimes does both jobs: the attacked queen captures the piece that moved, or she moves away with a check, or a single move blocks the line and guards the second target. So the questions are the fork's. Is each target real? Is the front piece safe where it lands, or is the slider's threat big enough that capturing it costs more? Does one reply answer both?

To find these moves, look at your own sliders first. Follow each line through your own piece to what lies beyond. If a king or queen is there, or a piece nothing defends, ask what the piece in between could do with a free move.

## exercise

Work on paper or in your head. Predict before the hint and the answer.

1. On the left board of the example, how many of the knight's moves give check? Predict before you count. Which of them lose the knight at once?
2. Change one thing: Black's king stands on f8, not e8 (the board below). White plays `1. Nc6`. What happens?
3. On the right board of the example, after `10. Bg5+`, say for each of these moves why it is not legal: `Nxg5`, `Qxg5`, `Qd5`, `Nd6`.
4. On the middle board White could also open the d-file with `9. Bxh7`, taking a pawn. Predict Black's reply, and say why this is worse than `9. Bb5+`.

```picture
8  . q . . . k . .
7  p p p . . p p p
6  . . . . . . . .
5  . . . . N . . .
4  . . . . . . . .
3  . . . . . . . .
2  P P . . . P P P
1  . . . . R . K .
   a b c d e f g h

1q3k2/ppp2ppp/8/4N3/8/8/PP3PPP/4R1K1 w - - 0 1
```

```hint
Step 1: the check comes from the rook, so what matters is whether
the knight leaves the e-file, not where it goes. Step 3: for each
move, name the check that would still be there afterwards. Step 4:
an open line between two queens works in both directions. Whose
move is it after 9. Bxh7?
```

```answer
1. All eight. A knight move always leaves the file it stands on, so
   every one opens the rook's line. Two lose the knight at once:
   Nd7+ and Nxf7+, because d7 and f7 are next to the king and
   unguarded, and the king takes. Only Nc6+ wins the queen.

2. 1. Nc6 bxc6. Nothing stands at the end of the rook's line now,
   so there is no check, the pawn's capture is legal, and White has
   lost a knight. The move was strong only because of what the line
   behind the knight aimed at.

3. Nxg5 and Qxg5 capture the bishop: the rook on d1 still checks
   along the d-file. Qd5 and Nd6 block the d-file: the bishop on g5
   still checks along the diagonal. Each move ends one check of the
   two. Only Kc7 and Ke8 end both.

4. 9. Bxh7 Qxd1+ 10. Kxd1 Rxh7. Once the bishop has left, the two
   queens attack each other, and it is Black's move. Bxh7 gave no
   check, so Black was free to capture first, with check. White has
   traded queens and given a bishop for a pawn. 9. Bb5+ works
   because the check takes Black's move away before the queens
   meet.
```

## quiz

```quiz
q: In a chess discovered check, a knight moves off a file and lands on a square that an enemy pawn attacks. Why can the pawn not capture it?
a: The check comes from the slider behind, not from the knight. Capturing the knight would leave the king attacked by that slider, and a move that leaves your own king attacked is not legal. Only the king itself could capture the knight, by stepping onto its square if nothing guards it.
```

```quiz
q: Why is a king move the only answer to a double check in chess?
a: Two pieces attack the king along two different lines. One move can capture one of them or block one line, and the other check would remain. Moving the king off both lines is the only move that ends both attacks, so if the king has no safe square it is mate.
```

```quiz
q: Your rook stands behind your own knight on a file, and at the far end of the file stands an enemy pawn that is defended. Is moving the knight a discovered attack worth playing for its own sake?
a: No. A discovered attack needs a real target at the end of the line: the king, a queen, or a piece nothing defends. A rook that opens onto a defended pawn threatens nothing, so the knight's move has to be good on its own merits.
```

```quiz
q: How does a discovered attack differ from a fork in chess, if both make two threats with one move?
a: In a fork one piece attacks two targets. In a discovered attack two pieces attack one target each: the slider whose line was opened, and the piece that moved off the line. Because two attackers are involved, the piece that moves can be captured without ending the other threat.
```

```quiz
q: A chess bishop moves away with check and uncovers an attack by its own queen on the enemy queen. The enemy answers the check by blocking. What happens next, and why could the enemy not prevent it?
a: The queen behind captures the enemy queen. The check had to be answered with the one move available, and the block did nothing for the queen at the end of the other line. One move cannot meet a check and save a second piece unless it happens to do both.
```

## mistakes

- Looking only at the piece you move. Before every move, look at what stands behind that piece on each line, yours and theirs.
- Moving the front piece to a quiet square. The slider's attack is then the only threat and one move answers it. Give the front piece a check, a capture or an attack of its own.
- Putting the front piece next to the enemy king unguarded in a discovered check. The king is the one piece that may capture it.
- Opening a line that aims at nothing. Without a king, a queen or a loose piece at the end of the line, the front piece is an ordinary piece and can be captured like one.
- Standing in front of a loaded line. If an enemy slider is aimed at your king or queen through another enemy piece, move off that line before the piece in between moves.

## recap

- A discovered attack is a line of your own: a slider behind, your own piece in front, a target beyond. Moving the front piece makes two threats with two pieces.
- In a discovered check only the king can capture the piece that moved, so it may land on attacked squares.
- A double check can only be answered by a king move, however many pieces attack the two checkers.
- The line must aim at a real target and the front piece must do something with its move.
- Look for the pattern from behind: follow each of your sliders through your own piece to what lies beyond.

## next

Next: removing the guard. When a piece or a square is defended exactly as often as it is attacked, capturing, luring away or overloading the defender wins what it was guarding.
