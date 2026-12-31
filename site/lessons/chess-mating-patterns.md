---
id: chess-mating-patterns
title: Mating patterns: back rank, smothered, queen and helper
part: chess
order: 35
minutes: 28
needs: [chess-basic-mates]
---

## idea

The last lesson mated a king that was alone, and it took two pieces and many moves to take all its squares. In a real game the king is not alone, and that changes the count in a way that surprises: its own pieces take squares from it too. A square that holds a friend is as closed to the king as a square the enemy attacks.

So a mate is an account with one line for each square. The king's own square must be attacked. Each square around it must be off the board, held by one of its own pieces, or attacked. And the checking piece must be safe from capture, on a line that cannot be blocked.

```term mating pattern
a fixed way to fill that account: which squares the edge removes, which the king's own pieces hold, and which one or two attackers take the rest. Because the shape is fixed, it can be recognised in a position never seen before.
```

Three patterns cover most quick mates.

```term back-rank mate
a king on its first rank behind its own unmoved pawns, checked along that rank by a rook or queen. The pawns hold the three squares in front, the checker takes the rank.
```

```term smothered mate
a king whose every neighbouring square holds one of its own pieces, checked by a knight. A knight's check cannot be blocked, so if the knight cannot be captured it is mate by one piece alone.
```

The third is the queen and a helper: the queen lands next to the king, on a square that a second piece guards. Next to the king she attacks almost every square it has, and the helper's one job is to stop the king from capturing her.

```term luft
an escape square made for a castled king by moving one of the pawns in front of it one step, such as h2 to h3. The word means air.
```

Each pattern also has a number attached: how many pieces attack the square where the mate lands, and how many defend it. The pattern says where to look. The count says whether it works.

## example

**The back rank.** White to move on all three boards. Only the h-pawn and one bishop differ.

```picture
8  r . . r . . k .       8  r . . r . . k .       8  r . . r . . k .
7  . . . . . p p p       7  . . . . . p p .       7  . . . . . p p .
6  . . . . . . . .       6  . . . . . . . p       6  . . . . . . . p
5  . . . . . . . .       5  . . . . . . . .       5  . . . . . . . .
4  . . . . . . . .       4  . . . . . . . .       4  . . . . . . . .
3  . . . . . . . .       3  . . . . . . . .       3  . . . . . . . .
2  . . . R . P P P       2  . . . R . P P P       2  . . B R . P P P
1  . . . R . . K .       1  . . . R . . K .       1  . . . R . . K .
   a b c d e f g h          a b c d e f g h          a b c d e f g h

r2r2k1/5ppp/8/8/8/8/3R1PPP/3R2K1 w - - 0 1
r2r2k1/5pp1/7p/8/8/8/3R1PPP/3R2K1 w - - 0 1
r2r2k1/5pp1/7p/8/8/8/2BR1PPP/3R2K1 w - - 0 1
```

Left. The shape is there: king on g8, pawns on f7, g7, h7. The mate would land on d8. Count that square: White attacks it twice, with the rook on d2 and the rook on d1 behind it. Black defends it once, with the rook on a8. Two against one, so White can afford to lose one: `1. Rxd8+ Rxd8 2. Rxd8#`. The reply `1... Rxd8` was Black's only legal move, and after the second capture nothing attacks d8 any more.

Middle. Black has played the h-pawn one step: luft. The same captures end with `2. Rxd8+ Kh7`. The account has a hole at h7, and White has only traded rooks.

Right. The same luft, but White's bishop on c2 looks along the diagonal d3, e4, f5, g6 to h7. The hole is attacked, and `2. Rxd8#` is mate again. Luft is a square, and a square can be taken.

**The smothered king.** White to move.

```picture
8  . . . . . r . k       8  . . . . . . r k
7  . . . . . . p p       7  . . . . . N p p
6  . . . . . . . N       6  . . . . . . . .
5  . . . . . . . .       5  . . . . . . . .
4  . . . . . . . .       4  . . . . . . . .
3  . Q . . . . . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .
1  . . . . . . K .       1  . . . . . . K .
   a b c d e f g h          a b c d e f g h

5r1k/6pp/7N/8/8/1Q6/8/6K1 w - - 0 1
6rk/5Npp/8/8/8/8/8/6K1 b - - 0 2
```

The king on h8 has three squares: g8, g7 and h7. Pawns hold two. Only g8 is free, and the rook on f8 guards f7, the square a knight would check from. Try `1. Nf7+` at once and Black has `1... Rxf7` or `1... Kg8`. White solves both problems with one move: `1. Qg8+`. The king cannot take the queen, because the knight on h6 guards g8. The only legal move is `1... Rxg8`, and that puts a black piece on the last free square and takes the rook off the f-file. `2. Nf7#` (right board): every neighbour is Black's own, the check cannot be blocked, and nothing attacks f7. White gave a queen to fill in one line of the account.

**Queen and helper.** White to move on each board.

```picture
8  . . . . . . k .       8  . . . . . r k .       8  . . . . . r k .
7  . . . . . p . p       7  . . . . . p p p       7  . . . . . p p p
6  . . . . . P p Q       6  . . . . . . . .       6  . . . . . n . .
5  . . . . . . . .       5  . . . . . . N Q       5  . . . . . . N Q
4  . . . . . . . .       4  . . . . . . . .       4  . . . . . . . .
3  . . . . . . . .       3  . . . . . . . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .       2  . . . . . . . .
1  . . . . . . K .       1  . . . . . . K .       1  . . . . . . K .
   a b c d e f g h          a b c d e f g h          a b c d e f g h

6k1/5p1p/5PpQ/8/8/8/8/6K1 w - - 0 1
5rk1/5ppp/8/6NQ/8/8/8/6K1 w - - 0 1
5rk1/5ppp/5n2/6NQ/8/8/8/6K1 w - - 0 1
```

Left: `1. Qg7#`. The queen stands right in front of the king, guarded by the pawn on f6. From g7 she attacks f8 and h8, and Black's own pawns hold f7 and h7. Black made luft with the g-pawn here, and the pawn left f6 and h6 behind it unguarded: that is where the helper and the queen came in.

Middle: `1. Qxh7#`. The helper is the knight on g5. The queen attacks h8, and the other squares are held by Black: g7 and f7 by pawns, f8 by the rook. Count h7 before the move: attacked twice, by queen and knight, and defended once, by the king, who does not count as a defender against a guarded piece.

Right: one knight added on f6. Now h7 is defended by a piece that can capture: `1. Qxh7+ Nxh7` and White has lost the queen. Same shape, different count.

## deeper

Put the three accounts side by side. For each pattern the table says who takes each kind of square.

```picture
pattern        king's square     squares around the king
back rank      rook or queen     3 own pawns, 2 on the checker's rank
smothered      knight            all held by the king's own pieces
queen, helper  queen             the queen takes most, own pieces the
                                 rest; the helper only guards her
```

All three happen on the edge, for the reason the last lesson gave: there the board itself removes three of the eight squares. What is new is that the defender's own pieces do most of the remaining work. That is why these mates come suddenly, out of positions that look safe.

The count is the same sum in every pattern. Take the square where the mate lands. Count the pieces that attack it, and remember a slider behind another slider on the same line, as with the two rooks on the d-file: the back one attacks through the front one as soon as the front one has captured. Count the defenders. The attacker needs one more than the defender has, because the last piece to land must stay. The king is a special defender: it can capture only when nothing guards the piece.

Here the pattern stops being the whole story. A shape with the wrong count is nothing, and a shape that is one move short can often be finished by force: `Qg8+` filled the missing square, and two rooks made the count on d8. And luft has a price. A pawn that steps forward stops guarding the two squares it used to attack, as the pawn on g6 showed. The usual choice, the h-pawn one step, costs least because it gives up only one square on the edge of the board.

## exercise

Work on paper or in your head. Predict, then check with the hint and the answer.

1. The board shows a game after `1. e4 e5 2. Qh5 Nc6 3. Bc4`. It is Black's move. Which square is White aiming at? Count its attackers and its defenders.
2. Black plays `3... Nf6`, attacking the queen. Predict White's answer, and fill in the account: what takes each square around the king on e8?
3. Change Black's third move. Find one move that blocks an attacker's line, and one that adds a defender, and say what the count is after each.
4. Go back to the middle board of the queen and helper example and move Black's rook from f8 to e8: `4r1k1/5ppp/8/6NQ/8/8/8/6K1 w - - 0 1`. Is `1. Qxh7` still mate?

```picture
8  r . b q k b n r
7  p p p p . p p p
6  . . n . . . . .
5  . . . . p . . Q
4  . . B . P . . .
3  . . . . . . . .
2  P P P P . P P P
1  R N B . K . N R
   a b c d e f g h

r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3
```

```hint
Follow the queen's diagonal from h5 and the bishop's diagonal from
c4. They meet on a square next to the black king that only the king
defends. For step 4, ask which square the rook was holding.
```

```answer
1. f7. The queen attacks it along h5, g6, f7 and the bishop along
   c4, d5, e6, f7: two attackers. Only the king defends it: one
   defender, and a king cannot capture a guarded piece.

2. 4. Qxf7#. The queen, guarded by the bishop, stands next to the
   king. d8 holds Black's queen, f8 the bishop, d7 a pawn. e7 is
   empty, but the queen on f7 attacks it. The knight on f6 attacked
   the queen and defended nothing. 20 of the 28 moves Black has in
   this position allow the same mate.

3. Block: 3... g6. The pawn stands on the queen's line, so f7 is
   attacked once and defended once, and the pawn attacks the queen.
   Add a defender: 3... Qe7 (or 3... Qf6, or 3... Nh6). Now f7 is
   attacked twice and defended twice by pieces that can capture:
   4. Qxf7+ Qxf7 loses a queen for nothing.

4. No. 1. Qxh7+ Kf8. The rook on f8 was holding one line of the
   account: it filled the king's last square. With the rook on e8
   that square is empty and not attacked, and the king walks out.
```

## quiz

```quiz
q: In chess, why can a king's own pawns help the opponent to mate it?
a: A king cannot move onto a square that holds its own piece. For a mate every square around the king must be closed, and a square held by a friend is closed as surely as one that is attacked. Three pawns in front of a king on its first rank close three squares, and one check along the rank closes the rest.
```

```quiz
q: White has two rooks, one behind the other on an open file, aimed at a square on Black's back rank that one black rook defends. Black's king sits behind three unmoved pawns. What happens, and why does the count decide it?
a: White captures on that square with check, Black's rook captures back, and White's second rook captures again: mate. The square was attacked twice and defended once, so the last piece to land there is White's and nothing can take it.
```

```quiz
q: A chess king is in the corner with its own pawns on two of its three neighbouring squares, and the third is empty. Why might the attacker give up a queen on that empty square?
a: To make the defender capture there with a piece. That fills the last free square with one of the king's own pieces, so the king has no move at all. A knight's check then cannot be blocked, and if nothing can capture the knight it is a smothered mate.
```

```quiz
q: A castled chess king has made luft by moving its h-pawn one step. When is a check on the back rank still mate?
a: When the escape square is attacked, for example by a bishop on its diagonal. Luft only helps if the king can really step there, so the attacker's question is whether one more piece can take that single square.
```

```quiz
q: In a chess game a queen can land next to the enemy king on a square that a knight of her own side guards. The king's remaining squares are held by its own pieces. One enemy knight also guards the landing square. Is it mate?
a: No. The king cannot capture a guarded queen, but the enemy knight can. The square is attacked twice and defended once by a piece that is able to capture, so the queen is lost. The pattern needs the count: more attackers than defenders that can take.
```

```quiz
q: Why is moving the h-pawn one step the usual way to make luft in chess, and not the g-pawn?
a: A pawn that moves stops guarding the squares it attacked. The g-pawn guards two squares in front of the king, and after it moves both are open to enemy pieces. The h-pawn guards one square that matters, so its step gives the king air at the lowest cost.
```

## mistakes

- Seeing the shape and not counting. A back-rank check into a defended square, or a queen sacrifice on a square a knight guards, loses the piece. Count attackers and defenders on the landing square first.
- Forgetting the back rank when ahead. Many won games are lost to one rook check. When there is a quiet move to spare, make luft, or keep a rook on the first rank.
- Thinking luft ends the danger. The escape square can be attacked too. Look at which enemy pieces aim at it.
- Making luft with the wrong pawn. Moving the g-pawn opens two squares next to the king. Use the h-pawn unless there is a reason.
- Attacking the queen in the opening without looking at f7 (or f2 for White). That square starts the game defended only by the king, and a queen with a bishop behind her mates there.

## recap

- A mate is an account: the king's square attacked, every square around it off the board, held by its own pieces or attacked, and a checker that cannot be captured or blocked.
- A king's own pieces close squares. The back-rank and smothered mates are built almost entirely from them.
- Next to the king a guarded queen takes nearly everything, so one helper is enough.
- The pattern says where to look and the count says whether it works: one more attacker on the landing square than defenders that can capture.
- Luft gives the king one square, and it has a price: the squares the pawn stops guarding.

## next

Next comes the fork, the first of the tactics that win pieces and not kings: one move that attacks two things at once.
