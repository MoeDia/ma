---
id: chess-opening-principles
title: Opening principles
part: chess
order: 80
minutes: 25
needs: [chess-discovered-attacks]
---

## idea

The last lesson looked ahead along forcing lines. At the start of a game there are none: no piece attacks anything, and the method of checks, captures and threats returns an empty list. Something else has to choose the first ten moves.

The lesson on the pieces gave the fact to start from. In the starting position White has 20 moves, and the rooks, bishops, queen and king have none, because their own pawns and pieces stand in front of them. Both sides begin with armies that reach nothing. The opening is a race to change that, and three facts about the race give all the usual advice.

**Time.** Each side makes one move per turn, and one move brings out one piece.

```term development
moving a piece from its starting square to a square where it attacks useful squares and takes part in the game.
```

```term tempo
one move, counted as a unit of time. A move that does nothing for your position loses a tempo. A move that develops a piece and also forces the opponent to answer gains one.
```

**The centre.** The four squares d4, d5, e4 and e5 are where pieces reach the most, and every short path from one side of the board to the other crosses them. A pawn there takes squares away from the enemy pieces and opens lines for your own.

**The king.** Pawns in the centre get exchanged first, so the files in the middle open first, and the king starts on one of them.

From these three, the advice follows as consequences:

1. Start with a centre pawn. It claims the centre and opens a bishop and the queen.
2. Then bring out knights and bishops, a new piece with every move.
3. Do not move one piece twice while others wait at home. That is a tempo spent on nothing.
4. Keep the queen back. Cheaper pieces attack her as they develop, and every step she runs is a tempo for them.
5. Castle. One move takes the king off the opening files and brings a rook towards them.
6. Empty the back rank, so the rooks guard each other and can go to any open file.

None of this is a law. It is what time and the centre usually demand. When looking ahead finds a move that wins material or a threat that must be stopped, that move comes first.

## example

Count the moves each side would have if it were its turn. At the start: 20 each. Predict which first move adds the most, then read the numbers.

```picture
after      White's moves      why
start           20
1. a4           21            one rook step is free
1. Nf3          22            the knight reaches more
1. d4           28            a bishop and the queen are open
1. e4           30            a bishop and the queen, on longer lines
1. h3           19            nothing opened, one pawn move used up
```

Now a whole opening, played by the advice:

```text
1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. O-O Nf6 5. d3 d6
```

```picture
8  r . b q k . . r
7  p p p . . p p p
6  . . n p . n . .
5  . . b . p . . .
4  . . B . P . . .
3  . . . P . N . .
2  P P P . . P P P
1  R N B Q . R K .
   a b c d e f g h

r1bqk2r/ppp2ppp/2np1n2/2b1p3/2B1P3/3P1N2/PPP2PPP/RNBQ1RK1 w kq - 0 6
```

Each move did a job. `1. e4 e5`: a centre pawn each. `2. Nf3` develops and attacks the pawn on e5, so it gains a tempo, and `2... Nc6` develops and guards the pawn. `3. Bc4 Bc5`: the bishops go to their longest free diagonals, each aimed at the pawn in front of the enemy king's bishop. `4. O-O`: the king leaves the centre. `5. d3 d6`: a small pawn move that guards the centre pawn and opens the second bishop. After five moves White would have 35 moves and Black 40. Nobody has moved a piece twice.

The case that surprises is the queen. After `1. e4 e5 2. Qh5` she attacks e5 and looks at f7, and it feels like an attack.

```text
1. e4 e5 2. Qh5 Nc6 3. Bc4 g6 4. Qf3 Nf6
```

Black's second move guarded e5 with a developing move. White's third made a real threat, `4. Qxf7#`, and Black's `3... g6` stopped it by attacking the queen. She moved again, threatened f7 again, and `4... Nf6` blocked her line by developing. Count the tempos. White has made four moves and has two pieces out, one of which has moved twice. Black has two knights out and the bishop on f8 can go to g7 at once. The queen's threats were each answered by a move Black wanted to play anyway.

## deeper

The centre is worth what it adds to reach. The lesson on the pieces counted a knight's squares from a1 and d4. Here is every square:

```picture
 8   2  3  4  4  4  4  3  2
 7   3  4  6  6  6  6  4  3
 6   4  6  8  8  8  8  6  4
 5   4  6  8  8  8  8  6  4
 4   4  6  8  8  8  8  6  4
 3   4  6  8  8  8  8  6  4
 2   3  4  6  6  6  6  4  3
 1   2  3  4  4  4  4  3  2
     a  b  c  d  e  f  g  h
```

A knight on the edge has half the reach of a knight in the middle, which is the whole content of the saying that knights belong in the centre. A rook reaches 14 squares from anywhere on an empty board, so a rook has no need of the centre. It needs a file with no pawns on it, and those appear later. That is why knights and bishops come out first and rooks last.

Why is f7 the square the queen and bishop aimed at? Count the guards of Black's second rank at the start, with the counting of the lesson on removing the guard:

```picture
square    a7   b7   c7   d7   e7   f7   g7   h7
guards     1    1    1    4    4    1    1    1
           R    B    Q              K    B    R
```

d7 and e7 are each guarded by four pieces. f7 is guarded by the king alone, and a king cannot capture a piece that is guarded. Two attackers on f7 can be enough for mate, and the mirror square f2 is White's weak point. Castling changes the count: the rook arrives on f8 as a second guard.

The simple story ends in two places. First, a lead in development only pays when lines are open. If the centre is locked by pawns, pieces cannot get at each other and a lost tempo costs little. Second, the advice is an average and looking ahead is exact. `3... g6` above moved a pawn in the opening, which the advice dislikes, and it was right, because the threat of mate was real. The method of the last lesson overrules this one every time they disagree.

## exercise

A game begins:

```text
1. e4 e5 2. Nf3 Nc6 3. Bc4 h6 4. Nc3 a6 5. d4 exd4 6. Nxd4
```

```picture
8  r . b q k b n r
7  . p p p . p p .
6  p . n . . . . p
5  . . . . . . . .
4  . . B N P . . .
3  . . N . . . . .
2  P P P . . P P P
1  R . B Q K . . R
   a b c d e f g h

r1bqkbnr/1ppp1pp1/p1n4p/8/2BNP3/2N5/PPP2PPP/R1BQK2R b KQkq - 0 6
```

1. Predict before counting: how many pieces has each side developed, and which side would have more moves if it were its turn?
2. Count the developed pieces. Which two black moves cost a tempo each, and what did they do?
3. Go back to `1. e4 e5 2. Qh5 Nc6 3. Bc4`. Black wants to develop with `3... Nf6`, attacking the queen. Use the last question of the lesson on looking ahead: what are White's checks and captures after it?
4. Change one thing in step 3: Black plays `3... Qe7` in place of `3... g6`. Does it stop the threat? Count the guards of f7. What does it cost Black?

```hint
For step 3, count the attackers and the guards of f7 after
3. Bc4. A knight on f6 does not stand between the queen on h5 and
the square f7.
```

```answer
1. and 2. White has three pieces out (both knights and a
   bishop), a pawn exchanged in the centre, and open lines for the
   queen and the other bishop. Black has one knight out. If it
   were its turn, White would have 50 moves and Black 32.
   3... h6 and 4... a6 each spent a tempo on a pawn move at the
   edge that opened no line and developed nothing. White used the
   same two turns for a knight and a centre pawn.

3. After 3... Nf6 White has the capture 4. Qxf7, and it is
   mate. f7 is attacked by the queen and the bishop and guarded
   by the king only. The king cannot take the queen because the
   bishop guards her, and it has no free square. A developing
   move that ignores a threat of mate is a blunder. The advice
   never outranks the threat.

4. Yes. After 3... Qe7 the square f7 has two guards, the king
   and the queen, against two attackers, and 4. Qxf7+ Qxf7
   5. Bxf7+ Kxf7 gives White a queen and a bishop for a queen
   and a pawn. The cost is small but real: the queen stands in
   front of the bishop on f8, which now has no move, so Black's
   own development is slower. 3... g6 stopped the threat and
   opened a square for that bishop in one move.
```

## quiz

```quiz
q: In a chess opening, why is moving the same piece twice usually a mistake?
a: Each turn is one unit of time, a tempo, and the opening is a race to bring pieces out. A second move by a piece that is already out develops nothing, so the opponent gets a new piece into play for free. It is right only when the move wins something or stops a threat.
```

```quiz
q: Why do chess players bring knights and bishops out before rooks?
a: A knight reaches up to eight squares in the centre and only two to four on the edge, and a bishop needs its diagonal opened by a pawn move, so both gain from the first moves. A rook reaches the same 14 squares from anywhere but only along lines with no pawns, and open files appear later, after pawns are exchanged.
```

```quiz
q: At the start of a chess game, why is f7 the weakest square in Black's position?
a: It is guarded by the king alone, while the squares d7 and e7 have four guards each. A king cannot capture a piece that is itself guarded, so two attackers on f7, such as a queen and a bishop, can give mate there.
```

```quiz
q: Your opponent brings the queen out on move two and attacks a pawn. How do you gain time from it?
a: Guard the pawn with a developing move, then attack the queen with pieces and pawns that you wanted to move anyway. Each time she has to step away, you have developed a piece and she has only changed squares. But first check her threats: a real threat must be stopped before anything else.
```

```quiz
q: The opening advice says not to make extra pawn moves, yet after 1. e4 e5 2. Qh5 Nc6 3. Bc4 the pawn move 3... g6 is right. Why?
a: White threatens mate on f7 with queen and bishop. The advice is an average about time and the centre, and a concrete threat found by looking ahead outranks it. The pawn move blocks the queen's line, attacks her so she must move again, and opens g7 for the bishop.
```

## mistakes

- Making pawn moves at the edge while pieces wait. Each one is a tempo that opens no line. After one or two centre pawns, every move should bring out a new piece unless a threat forbids it.
- Sending the queen out to win a pawn. She wins it and then loses three moves running from knights and bishops that develop as they chase her. Count the tempos, not only the pawn.
- Leaving the king in the middle. The centre files open first, and a rook or queen on an open file with the king at its end is the start of most short games. Castle before the centre opens.
- Following the advice against a threat. Developing a knight while mate is threatened on f7 loses at once. Ask for the other side's checks, captures and threats before every move, in the opening too.

## recap

- The opening is a race: both sides start with pieces that reach nothing, and each move can bring out one.
- A tempo is one move; gain them by developing with threats, lose them by moving a piece twice or pushing edge pawns.
- The centre matters because pieces reach more from it and paths cross it, most of all for knights.
- The king leaves the middle because the centre files open first; f7 and f2 have only the king as guard.
- The advice is an average, and a move that wins material or stops a threat overrules it.

## next

Next: the pawns, which are the one part of a position that can never go back, and what their shape tells the pieces to do.
