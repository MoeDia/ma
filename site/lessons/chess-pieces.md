---
id: chess-pieces
title: How the pieces move
part: chess
order: 10
minutes: 30
needs: []
---

## idea

Every day of this course ends with a chess puzzle. The lessons from here on explain the game under it, starting from nothing.

Two players, White and Black, move in turn on a board of 8 × 8 squares. White moves first. A square is named like a cell in a table: a letter for its column, then a number for its row.

```term file
a column of the board. The files are named a to h, from White's left to White's right.
```

```term rank
a row of the board. The ranks are numbered 1 to 8, starting on White's side. A square's name is its file and then its rank: e4.
```

Each side has sixteen pieces of six kinds. A piece moves to an empty square, or onto a square that holds an enemy piece, which is taken off the board: a capture. It never moves onto a piece of its own side. Three kinds slide along straight lines, as far as they like, until something stands in the way:

- The **rook (R)** slides along its rank or its file.
- The **bishop (B)** slides along a diagonal.
- The **queen (Q)** does both.

Two kinds take one step:

- The **king (K)** steps to any of the eight squares that touch its own.
- The **knight (N)** goes two squares along a rank or file and then one square to the side. It lands there directly, so pieces in between do not stop it.

The **pawn** is the only piece that moves one way and captures another. It moves one square straight forward, or two from its starting square, and only onto empty squares. It captures one square diagonally forward. It never goes back.

```term attack
a piece attacks a square when it could capture an enemy piece that stood there. A slider attacks along its lines up to and including the first piece it meets, and no further. When that first piece is a friend, the slider defends it: whatever captures the friend can be captured back.
```

Everything later in chess, from check to the last trick, is counted in attacks. So the useful question about a piece is not only how it moves but which squares it attacks from where it stands. The number of those squares is its reach, and a piece is worth about as much as it can reach.

## example

The starting position. Capital letters are White's pieces, small letters are Black's, `P` and `p` are pawns, and a dot is an empty square.

```picture
8  r n b q k b n r
7  p p p p p p p p
6  . . . . . . . .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  P P P P P P P P
1  R N B Q K B N R
   a b c d e f g h

rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

The last line is the same position as one line of text, in the form chess programs read, called FEN. It lists the ranks from 8 down to 1 with `/` between them, and a digit counts empty squares. Then come the side to move (`w` or `b`), the castling still allowed (explained below), the en passant square (also below, `-` for none) and two move counters. Every board in these lessons has its FEN line under it.

Now the reach. Each board has one piece alone on d4, and a star on every square it attacks. Count the stars before you read on.

```picture
8  . . . * . . . .       8  . . . . . . . *       8  . . . . . . . .
7  . . . * . . . .       7  * . . . . . * .       7  . . . . . . . .
6  . . . * . . . .       6  . * . . . * . .       6  . . * . * . . .
5  . . . * . . . .       5  . . * . * . . .       5  . * . . . * . .
4  * * * R * * * *       4  . . . B . . . .       4  . . . N . . . .
3  . . . * . . . .       3  . . * . * . . .       3  . * . . . * . .
2  . . . * . . . .       2  . * . . . * . .       2  . . * . * . . .
1  . . . * . . . .       1  * . . . . . * .       1  . . . . . . . .
   a b c d e f g h          a b c d e f g h          a b c d e f g h
```

The rook attacks 14 squares, the bishop 13, the knight 8. Put the same pieces in the corner a1 and the numbers change, except one:

```picture
piece     from a1   from d4   mean of all 64 squares   points
knight       2         8              5.25                3
bishop       7        13              8.75                3
rook        14        14             14                   5
queen       21        27             22.75                9
king         3         8              6.56
```

A rook has seven other squares on its rank and seven on its file wherever it stands, so it always reaches 14. Diagonals get shorter near the edge, so the bishop loses almost half its reach in the corner. The knight loses three quarters. The points are the values players count with when pieces are exchanged, with a pawn as 1. They follow the reach. The king has no points because it cannot be exchanged.

Moves are written in a short form.

```term algebraic notation
the way to write a move: the letter of the piece (none for a pawn), then the square it goes to. `x` marks a capture, `+` a check, `#` checkmate. A pawn capture names the file the pawn came from: `exd5`. When two pieces of one kind could go to the square, the file or rank of the one that moves is added: `Nbd2`. Moves are numbered in pairs, White's then Black's.
```

A common start is `1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5`. Both sides push the pawn in front of the king two squares, then bring out a knight and a bishop. The left board is the position after those moves.

```picture
8  r . b q k . n r       8  r . b q k . n r
7  p p p p . p p p       7  p p p p . p p p
6  . . n . . . . .       6  . . n . . . . .
5  . . b . p . . .       5  . . b . p . . .
4  . . B . P . . .       4  . . B . P . . .
3  . . . . . N . .       3  . . . . . N . .
2  P P P P . P P P       2  P P P P . P P P
1  R N B Q K . . R       1  R N B Q . R K .
   a b c d e f g h          a b c d e f g h

r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4
r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQ1RK1 b kq - 5 4
```

The right board shows the first of three special moves.

1. **Castling**, written `O-O` towards the h-file and `O-O-O` towards the a-file. The king moves two squares towards a rook, and that rook jumps to the square the king crossed. It is the only move of two pieces at once. It is allowed when neither that king nor that rook has moved in the game, the squares between them are empty, and the king is not attacked on the square it leaves, the square it crosses or the square it reaches. The letters `KQkq` in the FEN say which castlings each side still has: after White castles, `KQ` is gone.
2. **En passant.** A pawn that moves two squares and lands beside an enemy pawn may be captured by that pawn as if it had moved only one. The right exists for one move only. Below, Black plays `1... d5`, the FEN names d6 as the en passant square, and White captures with `2. exd6`: the white pawn goes to d6 and the black pawn on d5 is removed.
3. **Promotion.** A pawn that reaches the last rank becomes a queen, rook, bishop or knight of its own colour, by choice, on that move: `e8=Q`.

```picture
8  . . . . k . . .       8  . . . . k . . .       8  . . . . k . . .
7  . . . p . . . .       7  . . . . . . . .       7  . . . . . . . .
6  . . . . . . . .       6  . . . . . . . .       6  . . . P . . . .
5  . . . . P . . .       5  . . . p P . . .       5  . . . . . . . .
4  . . . . . . . .       4  . . . . . . . .       4  . . . . . . . .
3  . . . . . . . .       3  . . . . . . . .       3  . . . . . . . .
2  . . . . . . . .       2  . . . . . . . .       2  . . . . . . . .
1  . . . . K . . .       1  . . . . K . . .       1  . . . . K . . .
   a b c d e f g h          a b c d e f g h          a b c d e f g h

4k3/3p4/8/4P3/8/8/8/4K3 b - - 0 1
4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2
4k3/8/3P4/8/8/8/8/4K3 b - - 0 2
```

One case surprises. Castling asks about the king's three squares only. In the position `4k2r/8/8/8/8/8/8/4K2R w K - 0 1` Black's rook on h8 attacks White's rook on h1 along the empty h-file, and White may still castle.

## deeper

The points follow the reach, but not as plain arithmetic, and the differences show what reach means.

A bishop reaches 8.75 squares on average and a knight 5.25, yet both count 3. A bishop never leaves the colour of the square it starts on, so half the board does not exist for it. A knight changes colour with every move and can visit all 64 squares, but slowly: from a1 it needs four moves to reach b2, the square that touches its own, and six to cross to h8. A long reach on half the board and a short reach on all of it come out about equal.

A queen on a square reaches what a rook and a bishop would reach from there: 14 + 8.75 = 22.75. She counts 9, more than 5 + 3, because one piece does both jobs in one move and her bishop half is not tied to a colour.

Here the simple story ends. The table is measured on an empty board, and real boards are full. In the starting position White has exactly 20 moves: 16 pawn moves and 4 knight moves. The rooks, bishops, queen and king reach nothing, because a slider stops at the first piece it meets and their own pawns stand in front of them. A piece is worth what it reaches in the position on the board, and the points are only the average to expect. Opening lines for your pieces is most of what the first moves of a game are for.

A square's name is a pair of coordinates, the same idea as a row and a column in a table. FEN is a text format for one position, as JSON was a text format for a list of books: the board in memory becomes one line that any program can read back.

## exercise

Work on paper or in your head. Predict each answer before you open the hint.

1. A white knight stands alone on d4. Name its squares. Then put it on a1 and name them again.
2. On the board below, list every move of the white rook on d4. Which one is a capture, and which squares on its lines can it not reach?
3. Change one thing: the piece on d4 is a white bishop. How many moves does it have now, and why do the two pawns not matter?
4. A knight stands on a1. Without trying moves, say whether it can reach b2 in an odd number of moves.
5. In today's puzzle, before your first move, choose one of your pieces (yours are at the bottom, in green). Name the squares it can go to. Then click it: the board marks its squares in green. Compare.

```picture
8  . . . . k . . .
7  . . . . . . . .
6  . . . P . . . .
5  . . . . . . . .
4  . . . R . p . .
3  . . . . . . . .
2  . . . . . . . .
1  . . . . K . . .
   a b c d e f g h

4k3/8/3P4/8/3R1p2/8/8/4K3 w - - 0 1
```

```hint
For a slider, walk outwards from its square along each line and stop
at the first piece: a friend's square is not yours, an enemy's is.
For step 4, look at the colour of a1 and of b2, and at what one
knight move does to the colour of the knight's square.
```

```answer
1. From d4: b3, b5, c2, c6, e2, e6, f3, f5, eight squares.
   From a1: b3 and c2 only. The other six jumps leave the board.

2. Nine moves: a4, b4, c4 to the left; e4 and f4 to the right;
   d5 upwards; d3, d2, d1 downwards. Rxf4 is the capture, and the
   rook stops there, so g4 and h4 are out of reach. Upwards its own
   pawn on d6 stops it: d6 itself, d7 and d8 are out of reach.

3. Thirteen moves, the same as on an empty board. The pawns stand on
   the bishop's file and rank. Its lines are the four diagonals
   through d4, and neither pawn is on one of them.

4. No. a1 and b2 are both dark squares. Every knight move changes the
   colour of the knight's square, so an odd number of moves ends on a
   light square. The shortest way takes four moves, for example
   Nc2, Ne3, Nd1, Nb2.

5. The marks are the moves the rules allow. If a square you named is
   not marked, look for a piece in the way first. If the line is
   free and the square is still not marked, moving there would leave
   your own king attacked. The next lesson explains that rule.
```

## quiz

```quiz
q: In chess, a rook and a bishop both slide as far as their line is free. Why is the rook counted as 5 points and the bishop as 3?
a: Reach. A rook attacks 14 squares from any square of an empty board and can get to all 64. A bishop attacks between 7 and 13 depending on how near the edge it stands, and it can never leave the 32 squares of its own colour.
```

```quiz
q: In chess, a king moves one square and later moves back to where it started. May that side still castle, and why?
a: No. Castling is allowed only when the king and the rook have not moved at any time in the game. Standing on the starting square again does not undo the move.
```

```quiz
q: In chess, Black's pawn moves from d7 to d5 and lands beside a white pawn on e5. What may White do, and for how long?
a: Capture it en passant: `exd6`. The white pawn goes to d6 and the black pawn on d5 is removed, as if it had moved one square only. The right lasts for this one move. If White plays something else, it is gone.
```

```quiz
q: At the start of a chess game, how many squares can the rook on a1 move to, and what does that say about the points given to pieces?
a: None. Its own pawn on a2 and its own knight on b1 are the first pieces on its two lines, and a slider stops before a friend. The points are an average for open boards. In a real position a piece is worth what it reaches there.
```

```quiz
q: A chess knight starts on a dark square. On which colour does it stand after seven moves, and why?
a: On a light square. Each knight move goes two squares one way and one the other, three steps in all, and every step changes the colour. So the colour flips with each move, and an odd number of moves ends on the other colour.
```

```quiz
q: In chess, White's rook on h1 is attacked by a black rook. Nothing else stops castling on that side. Is `O-O` allowed?
a: Yes. The rule asks only that the king is not attacked on the square it leaves, the square it crosses and the square it reaches. An attack on the rook, or on a square only the rook crosses, does not matter.
```

## mistakes

- Capturing straight ahead with a pawn. A pawn captures only one square diagonally forward. A piece right in front of it blocks it: it cannot go forward and it cannot take that piece.
- Letting a slider pass through a piece. Only the knight ignores what stands between. A rook, bishop or queen stops before a friend and on an enemy.
- Castling out of check or across an attacked square. The move is not allowed. Answer the check first; the right to castle stays as long as the king and rook have not moved.
- Trying en passant a move late. The capture exists only as the direct answer to the two-square pawn move.
- Counting points without looking at the board. A bishop shut in behind its own pawns is not worth 3 in that position. Count what each piece reaches.

## recap

- A square is a file letter and a rank number. Rook, bishop and queen slide until something stands in the way; king and knight take one step; a pawn moves forward and captures diagonally.
- A piece attacks the squares it could capture on. Sliders attack up to and including the first piece on each line.
- The points (pawn 1, knight 3, bishop 3, rook 5, queen 9) follow the average reach on an open board, and the real worth of a piece is its reach in the position.
- Castling, en passant and promotion are the three special moves, each with exact conditions.
- Notation names the piece and the target square, and FEN writes a whole position as one line.

## next

Next comes check: what it means that a king is attacked, the three ways out, and the exact conditions for checkmate and stalemate.
