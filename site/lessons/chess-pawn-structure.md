---
id: chess-pawn-structure
title: Pawn structure basics
part: chess
order: 90
minutes: 25
needs: [chess-opening-principles]
---

## idea

A knight that went to a bad square can come back next move. A pawn cannot. Pawns move only forwards, so every pawn move is final, and every pawn capture moves a pawn to another file for good. Pieces come and go around the pawns, and the pawns stay. That makes them the part of a position you can read and plan from.

```term pawn structure
the squares the pawns of both sides stand on. It changes only by a pawn move or a capture, and never back.
```

The reason structure matters is the counting from the lesson on removing the guard. A pawn is the cheapest guard there is: whatever a pawn guards cannot be taken by a piece without loss. But a pawn guards only the two squares diagonally in front of it. Each time it steps forward it stops guarding two squares, and it will never guard them again. The words of this lesson all describe what the pawns can and cannot guard.

```term pawn island
a group of pawns of one colour on files next to each other, with no pawn of that colour on the files beside the group. Pawns inside an island can guard each other. Islands cannot help each other.
```

```term isolated pawn
a pawn with no pawn of its colour on either neighbouring file. No pawn can ever guard it, so pieces must.
```

```term doubled pawns
two pawns of one colour on one file. They cannot guard each other, and the front one blocks the back one.
```

```term passed pawn
a pawn with no enemy pawn in front of it on its own file or on the two neighbouring files. No pawn can stop or capture it on its way, so a piece has to.
```

```term backward pawn
a pawn whose neighbours have all gone further forward, and which cannot follow because an enemy pawn attacks the square in front of it. Nothing can guard it from behind.
```

```term hole
a square that no pawn of yours can ever guard again, because the pawns on the two neighbouring files are gone or have passed it. An enemy piece on a hole cannot be driven off by a pawn.
```

None of these is good or bad in itself. Each is a fact about guards, and the pieces decide what the fact is worth.

## example

White to move. Only kings and pawns are shown, so that the structure is all there is.

```picture
8  . . . . k . . .
7  p p . . . p p p
6  . . . . . . . .
5  . . . P . . . .
4  . . . . . . . .
3  . . . . . . . .
2  P . . . . P P P
1  . . . . K . . .
   a b c d e f g h

4k3/pp3ppp/8/3P4/8/8/P4PPP/4K3 w - - 0 1
```

Read it file by file.

- Islands. White has three: a2, then d5, then f2, g2 and h2. Black has two: a7 and b7, then f7, g7 and h7.
- The pawn on d5 is isolated: White has no pawn on the c-file or the e-file.
- It is also passed: Black has no pawn on the c-, d- or e-file at all.
- The pawn on a2 is isolated too, and not passed: a7 stands in front of it.
- On the queenside Black has two pawns against one. If they advance together, one of them gets past: a majority can make a passed pawn.

So the same pawn on d5 is a weakness, because pieces must guard it, and a strength, because pieces must stop it. Which one counts depends on whose pieces are better placed around it.

Now watch one pawn move change a structure for ever. Black is to move, and plays the e-pawn two squares.

```picture
8  . . . . . . k .
7  p p . . p p p p
6  . . . p . . . .
5  . . . . . . . .
4  . . . . P . . .
3  . . . . . . . .
2  P P P . . P P P
1  . . . . . . K .
   a b c d e f g h

6k1/pp2pppp/3p4/8/4P3/8/PPP2PPP/6K1 b - - 0 1
```

Predict: after `1... e5`, which square has Black given up, and which black pawn has become weak?

```picture
8  . . . . . . k .
7  p p . . . p p p
6  . . . p . . . .
5  . . . . p . . .
4  . . . . P . . .
3  . . . . . . . .
2  P P P . . P P P
1  . . . . . . K .
   a b c d e f g h

6k1/pp3ppp/3p4/4p3/4P3/8/PPP2PPP/6K1 w - e6 0 2
```

Before the move, a black pawn on e6 could have guarded d5. Now the e-pawn has passed that rank and there is no black c-pawn, so d5 is a hole: no black pawn will ever attack a white piece that lands there. The pawn on d6 is backward. Its only neighbour stands ahead of it on e5, and if it steps to d5 the white pawn on e4 takes it. Black got something for this: the pawn on e5 guards d4 and f4 and takes those squares from White's pieces. The move is a trade of squares, and it cannot be taken back.

## deeper

Each word above is a test you could write as a loop, in the way the programming lessons write a rule. For a white pawn on file f and rank r:

```picture
passed      no black pawn on files f-1, f, f+1 on a rank above r
isolated    no white pawn on files f-1, f+1 on any rank
doubled     another white pawn on file f
hole at s   no pawn of the defender on the files beside s that is
            still behind s, seen from the defender's side
```

The tests explain the surprises. A pawn can be isolated and passed at once, as d5 was, because the two tests look at different colours. And "passed" looks at three files, not one: a pawn with a clear file in front of it is still not passed while an enemy pawn on a neighbouring file can capture it as it goes by.

The files tell the rooks where to go, and they are read off the pawns in the same way.

```term open file
a file with no pawn of either colour. A file with no pawn of yours but a pawn of the enemy is half-open for you: your rook on it looks straight at that pawn.
```

In the second example the d-file is half-open for White and the backward pawn on d6 stands at the end of it. A weak pawn on a half-open file is the usual target of a game, because a rook can attack it from the front and no pawn can guard it. The c-file is half-open for Black in the same way.

Captures explain how structures get damaged. A pawn that captures changes file, so it can leave one file empty and double the pawns on the next. That is the price to ask about before every pawn capture and before every exchange a pawn will have to take back.

The simple story stops here: a weak pawn is weak only if it can be attacked. An isolated pawn in the centre often gives its owner open files and good squares for the pieces while many pieces are on the board, and becomes a burden as they are exchanged. Structure says where to look. The counting of attackers and guards says what is really there.

## exercise

White to move.

```picture
8  . . . . k . . .
7  p . p . . p p p
6  . p . . . . . .
5  . . . . . . . .
4  . . P . . . . .
3  . . P . . . . .
2  P . . . . P P P
1  . . . . K . . .
   a b c d e f g h

4k3/p1p2ppp/1p6/8/2P5/2P5/P4PPP/4K3 w - - 0 1
```

1. Predict, then check with the tests: how many islands has each side, which pawns are doubled, which are isolated, and is any pawn passed?
2. White plays `1. c5` and Black takes, `1... bxc5`. Describe both structures again. Who gained?
3. Change one thing. Go back to the board, and let it be Black's move: Black plays `1... c5`. Name every square that could have been guarded by a black pawn before the move and never can be again.

```hint
For step 3, a black pawn guards the two squares diagonally below
it. Ask which squares the c-pawn could have guarded from c7 or
from c6, and whether any other black pawn can still reach a file
next to those squares.
```

```answer
1. White: three islands (a2; c3 and c4; f2, g2, h2). Black: two
   (a7, b6, c7; f7, g7, h7). Doubled: c3 and c4. Isolated: a2,
   c3 and c4, since White has no b-pawn and no d-pawn. Passed:
   none. Each white pawn has a black pawn in front on its own
   file or a neighbouring one, and the same holds for Black.

2. After 1. c5 bxc5 White has a2 and c3, both isolated, and is a
   pawn down. Black has a7, then c7 and c5, then the kingside:
   three islands, doubled and isolated c-pawns, an isolated
   a-pawn. No pawn is passed: c3 still faces c5 and c7. White
   gave a pawn to break Black's healthy group into the same
   kind of weaknesses White had. That is a real gain in
   structure at the price of a pawn, and whether it pays is a
   question for the pieces, which this board does not have.

3. d6 and d5. From c7 the pawn guarded d6, and from c6 it could
   have guarded d5. Black has no d-pawn and no e-pawn, so after
   1... c5 no black pawn can ever attack those two squares:
   both are holes. b6 and b5 lost the c-pawn as well, but the
   a-pawn can still guard b6 from a7 and b5 from a6. In return
   the pawn on c5 guards b4 and d4. One move, four squares
   changed hands, none of it can be undone.
```

## quiz

```quiz
q: In chess, why is the structure of the pawns treated as the lasting part of a position?
a: Pawns only move forwards, and a capture moves a pawn to another file for good. Every other piece can return to a square it left. So a square a pawn has stopped guarding stays unguarded by that pawn for the rest of the game.
```

```quiz
q: A white pawn stands on e5. The e-file in front of it is empty, but Black has a pawn on f7. Is the white pawn passed, and why?
a: No. A passed pawn has no enemy pawn in front of it on its own file or on either neighbouring file. The pawn on f7 can capture it when it reaches e6, or guard squares on its path, so a pawn can still stop it.
```

```quiz
q: Can one pawn be both isolated and passed? What does that mean for the player who owns it?
a: Yes. Isolated asks about pawns of its own colour on the neighbouring files, passed asks about enemy pawns in front. Such a pawn must be guarded by pieces because no pawn can guard it, and must be stopped by enemy pieces because no pawn can stop it. Its worth depends on whose pieces are better placed.
```

```quiz
q: In chess, what is a hole, and why does a knight like to stand on one?
a: A hole is a square that the defender's pawns can never guard again, because the pawns on the neighbouring files are gone or have moved past it. A pawn is the only cheap way to drive a piece off, so a knight on a hole in the enemy's half can stay for the rest of the game.
```

```quiz
q: Why is a backward pawn on a half-open file a typical target?
a: No pawn can guard it, because its neighbours are ahead of it, and it cannot advance because an enemy pawn attacks the square in front. On a half-open file the attacker has no pawn of its own in the way, so a rook attacks the pawn directly. Pieces must be tied to guarding it.
```

## mistakes

- Pushing a pawn because no other move comes to mind. The two squares it guarded are given up for ever. Before a pawn move, name the squares it stops guarding and who can use them.
- Capturing with a pawn without looking at the files. The capture can leave an isolated pawn or doubled pawns behind. Ask what the structure is after the pawn has changed file.
- Calling a pawn weak without counting. An isolated pawn that nothing can attack costs nothing. Count its attackers and guards before you spend moves on it.
- Leaving an enemy passed pawn free to walk. Only a piece can stop it, and the further it goes the more that piece is tied down. Put a piece on the square in front of it early.

## recap

- Pawns never go back, so the squares they stop guarding stay given up.
- Isolated, doubled and backward pawns are pawns that no pawn can guard; a passed pawn is one that no pawn can stop.
- A hole is a square the defender's pawns can never attack again, and a piece can live there.
- Open and half-open files are read off the pawns and tell the rooks where to stand.
- Structure shows where to look; counting attackers and guards shows what it is worth.

## next

Next: how to choose a move when nothing can be won by force, by asking which of your pieces is worst and what the pawns offer as a target.
