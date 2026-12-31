---
id: chess-pins
title: Pins
part: chess
order: 50
minutes: 25
needs: [chess-forks]
---

## idea

A fork makes two threats in different directions. A slider can do something a knight cannot: aim at two pieces with one line, because its attack would go on if the first piece were not there. Three pieces stand on one rank, file or diagonal, with nothing else between them: your slider, an enemy piece in front, and a second enemy piece behind.

```term pin
a slider attacks an enemy piece, and behind that piece on the same line stands something worth more. The front piece is pinned: if it leaves the line, the slider captures what was behind it.
```

What stands behind decides how hard the pin holds.

```term absolute pin
the piece behind is the king. Moving the front piece off the line would leave its own king attacked, so that move is not legal. The rules themselves hold the piece.
```

```term relative pin
the piece behind is not the king. The front piece may legally move, at the price of the piece behind it.
```

A pin does not win anything by existing. It wins because of two things the pinned piece can no longer do.

It cannot run. A piece that is attacked normally steps away. A pinned piece that is attacked again has to stay and be taken, so the plan against a pin is to attack the pinned piece once more, best of all with a pawn, which is worth less than anything it takes.

It cannot defend. A defender works by capturing back, and a capture is a move. If the pinned piece may not leave its line, the pieces and squares it seems to guard off that line are not guarded.

Only rooks, bishops and queens can pin, because only they attack along a line through a piece. And only a piece that would leave the line is held: a pinned piece may still move along the line of the pin, and may capture the pinning piece if it moves that way.

## example

White to move on the first two boards.

```picture
8  . . . . k . . .       8  . . . . k . . .       8  . . . . k . . .
7  . . . . . . . .       7  . . . . . . . .       7  . . . . r . . .
6  . . n . . . . .       6  . . n . . . . .       6  . . . . . . . .
5  . B . . . . . .       5  . B . . p . . .       5  . . . . . . . .
4  . . . P . . . .       4  . . . . . . . .       4  . . . . . . . .
3  . . . . . . . .       3  . . . . . N . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .       2  . . . . R . . .
1  . . . . K . . .       1  . . . . K . . .       1  . . . . K . . .
   a b c d e f g h          a b c d e f g h          a b c d e f g h

4k3/8/2n5/1B6/3P4/8/8/4K3 w - - 0 1
4k3/8/2n5/1B2p3/8/5N2/8/4K3 w - - 0 1
4k3/4r3/8/8/8/8/4R3/4K3 b - - 0 1
```

Left: it cannot run. The bishop on b5, the knight on c6 and the king on e8 stand on one diagonal, with d7 empty: an absolute pin. `1. d5` attacks the knight with a pawn. To save the knight Black would need two moves, one to take the king off the diagonal and one to move the knight, and has one. Black's five legal moves are all king moves. After any of them White takes: `1... Ke7 2. dxc6`, or `1... Kd7 2. dxc6+`, where the king is still on the diagonal and the knight was still pinned.

Middle: it cannot defend. The pawn on e5 looks defended by the knight. Count again: the knight may not leave the diagonal, so the pawn has no defender. `1. Nxe5` wins it, and Black has three legal moves, none of them a capture on e5.

Right, Black to move: the line stays open to the pinned piece. The rook on e7 is pinned to its king by the rook on e2, yet it has five legal moves: e6, e5, e4, e3 and the capture `1... Rxe2+`. All of them stay on the e-file. A knight is the opposite case. Every knight move leaves every line the knight stands on, so a knight in an absolute pin has no move at all.

Now the case that surprises. White to move, after `1. e4 e5 2. Nf3 d6 3. Bc4 Bg4 4. Nc3 g6`.

```picture
8  r n . q k b n r       8  r n . q . b n r
7  p p p . . p . p       7  p p p . k B . p
6  . . . p . . p .       6  . . . p . . p .
5  . . . . p . . .       5  . . . N N . . .
4  . . B . P . b .       4  . . . . P . . .
3  . . N . . N . .       3  . . . . . . . .
2  P P P P . P P P       2  P P P P . P P P
1  R . B Q K . . R       1  R . B b K . . R
   a b c d e f g h          a b c d e f g h

rn1qkbnr/ppp2p1p/3p2p1/4p3/2B1P1b1/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 5
rn1q1bnr/ppp1kB1p/3p2p1/3NN3/4P3/8/PPPP1PPP/R1BbK2R b KQ - 2 7
```

Black's bishop on g4 pins the knight on f3 to the queen on d1. It is a relative pin, and White moves the knight anyway: `5. Nxe5`. If Black collects the price, `5... Bxd1`, then `6. Bxf7+ Ke7 7. Nd5#` (right board). The king's one legal move at move 6 was e7, and there three small pieces hold every square. If Black takes the knight instead, `5... dxe5`, then `6. Qxg4`, and White has won a pawn. The pin was a price, and White had something worth more than a queen to buy with it.

## deeper

Draw the pin as a line and the two kinds become one rule.

```picture
   your slider  ------>  front piece  ------>  back piece
                         (cannot leave         (what the pin
                          the line)             is really aimed at)

   back piece is the king:   leaving the line is not legal
   back piece is not:        leaving the line costs the back piece
```

The absolute pin is nothing new. It is the rule from the lesson on check, seen from the other side: a move is thrown away if it leaves the mover's own king attacked. The pinned piece is where that filter bites. And the same lesson showed the other half: a piece that may not move still attacks. A pinned knight still gives check, and the enemy king still may not step onto the squares it attacks. A pin takes away moves, not attacks.

A relative pin is a sum, like the fork's. Moving the front piece loses the back piece, so it is held as long as what the front piece can gain by moving is worth less than what stands behind. A check, a mate threat or a capture of something bigger can turn the sum round. Before trusting your own pin, ask what the pinned piece could take or threaten if it moved.

The pinned piece is attacked, so the counting of the last two lessons applies to it, with one change: the defender behind it on the line does not count if capturing with it is the very thing the pin forbids. When attackers outnumber defenders, or the attacker is a pawn, the pinned piece falls.

There are four ways out of a pin, and they are the three ways out of a check plus one. Move the back piece off the line. Block the line between the slider and the front piece, or between the front piece and the back one. Capture the pinning piece or drive it away. Or, in a relative pin, move the front piece with a threat big enough to pay for it.

## exercise

Work on paper or in your head. Predict before each hint and answer.

1. The board shows the position after `1. d4 Nf6 2. c4 e6 3. Nc3 Bb4`. White to move. Which white piece is pinned, by what, to what? Which knight moves does White have?
2. Change one thing: White's bishop stands on d2, not c1. Is the knight on c3 still pinned?
3. In the surprising case of the example, change Black's fourth move from `4... g6` to `4... Nc6`. Does `5. Nxe5` still work? Count it out.
4. A black bishop is pinned to its king along a diagonal by a white bishop. Can it move? Can it capture the white bishop?

```picture
8  r n b q k . . r
7  p p p p . p p p
6  . . . . p n . .
5  . . . . . . . .
4  . b P P . . . .
3  . . N . . . . .
2  P P . . P P P P
1  R . B Q K B N R
   a b c d e f g h

rnbqk2r/pppp1ppp/4pn2/8/1bPP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 2 4
```

```hint
Step 1: follow the diagonal from b4 towards White's first rank and
see which square the d-pawn has left empty. Step 3: after 5. Nxe5
Black does not have to take the queen. Which black piece now attacks
e5, and what did White's mate need on move 7?
```

```answer
1. The knight on c3, by the bishop on b4, to the king on e1. The
   diagonal runs b4, c3, d2, e1, and d2 is empty because the d-pawn
   went to d4. It is an absolute pin: the knight on c3 has no legal
   move. White's only knight moves are Nf3 and Nh3 with the other
   knight.

2. No. A piece on d2 blocks the line between the front piece and the
   king. The bishop on b4 now attacks a knight that the pawn on b2
   and the bishop on d2 both defend, and the knight has five moves.

3. No. 5. Nxe5 Nxe5. The knight from c6 takes the knight and now
   defends the bishop on g4, so 6. Qxg4 Nxg4 would lose the queen.
   White has given a knight for a pawn, 3 points for 1. In the
   example the knight on e5 survived to guard the mating squares.
   Here it is captured at once: the pinned piece had nothing big
   enough to buy with the queen.

4. It can move along the diagonal of the pin and nowhere else,
   because those squares keep it between the white bishop and its
   king. It can capture the white bishop: the pinning piece stands
   on that same diagonal. A pin holds a piece on a line, not on a
   square.
```

## quiz

```quiz
q: In chess, what is the difference between an absolute pin and a relative pin?
a: In an absolute pin the piece behind the pinned piece is the king, so moving off the line would leave the king attacked and is not legal. In a relative pin something else stands behind, so the move is legal and costs that piece. One is held by the rules, the other by a price.
```

```quiz
q: A chess knight is pinned to its king by a bishop, and a pawn now attacks the knight. Why can the knight usually not be saved?
a: Saving it takes two moves: one to end the pin, by moving the king or blocking the line, and one to move the knight away. The defender has one move before the pawn captures. A pinned piece cannot run, so a second attack on it wins it.
```

```quiz
q: A pawn is attacked once and seems to be defended once, by a knight. The knight is pinned to its own king. Is the pawn defended?
a: No. Defending means capturing back, and the knight's capture would take it off the line of the pin, which is not legal. The pawn can be taken for nothing. A piece in an absolute pin defends nothing that is off its line.
```

```quiz
q: Your bishop pins an enemy knight to the enemy queen. Why is it a mistake to treat that knight as unable to move?
a: It is a relative pin: the knight may legally move, and only the queen behind it is the price. If the knight can give mate, win something worth more, or start a forced attack on the king, the opponent pays the price gladly. Check what the knight could do before relying on the pin.
```

```quiz
q: A chess rook is pinned to its king along a file by an enemy rook. Which moves does the pinned rook still have?
a: Every move along that file, up to and including the capture of the pinning rook. Those moves keep it between the attacker and the king, or remove the attacker, so the king is never left attacked. Only moves off the file are illegal.
```

```quiz
q: Why can a knight, a king or a pawn never pin a piece in chess?
a: A pin needs an attack that would continue through the front piece to the piece behind it. Only rooks, bishops and queens attack along a line. A knight, king or pawn attacks single squares, so nothing stands behind its target.
```

## mistakes

- Counting a pinned piece as a defender. Its capture may be illegal or may cost the piece behind. When you count the defenders of a square, leave out the pinned ones.
- Waiting when you have a pin. The opponent will move the back piece or block the line. Attack the pinned piece again while it cannot run, with a pawn if one can reach.
- Trusting a relative pin. The pinned piece can move if it gains more than it gives up. Look at its checks and captures first.
- Capturing with your own pinned piece in a relative pin. You win what you took and lose what stood behind. Look along the line before you take.
- Breaking every pin at once. A pin that nothing can add to does no harm. Spend a move on it when a second attacker is coming.

## recap

- A pin is three pieces on one line: a slider, a front piece that cannot leave the line, and a more valuable piece behind.
- Behind the front piece the king makes the pin absolute and leaving the line illegal; anything else makes it relative and leaving the line a price.
- A pinned piece cannot run and cannot defend: attack it again, and do not count it as a guard.
- It can still move along the line, capture the pinner there, and attack squares as before.
- A relative pin breaks when the front piece can win more than the piece behind it is worth.

## next

Next comes the skewer, the same line with the two pieces in the other order: the valuable one in front.
