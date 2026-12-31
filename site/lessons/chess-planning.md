---
id: chess-planning
title: When there is no tactic: a plan
part: chess
order: 95
minutes: 25
needs: [chess-pawn-structure]
---

## idea

In most positions the method of checks, captures and threats finds nothing to win. Every capture loses the count and every check runs out. A move still has to be made, and a move chosen by nothing is usually a pawn push that gives away squares, or a piece going to and fro. What chooses the move when force does not?

```term plan
a few moves, usually two or three, that serve one aim you can say in a sentence. It lasts until the aim is reached or the opponent's move changes the position, and then you make a new one.
```

A plan is the answer to two questions.

**What is the target?** The last lesson listed where targets come from, because they are all read off the pawns: a pawn that no pawn can guard, a hole a piece can stand on, an open file, or the squares around a king whose pawns have moved. A target is something that will still be there in five moves, which is why it is read from the part of the position that cannot go back.

**Which of my pieces is worst?** The lesson on the pieces said a piece is worth what it reaches in the position on the board. So count: the piece with the fewest moves, or the one whose moves touch nothing that matters, is the worst. Each kind of piece wants something different:

- A rook wants an open or half-open file, because pawns are the only thing that stops it.
- A bishop wants diagonals that its own pawns do not block.
- A knight wants a square near the enemy where no pawn can chase it.

```term outpost
a hole in the enemy's half of the board that one of your pawns guards. A piece there cannot be driven off by a pawn, and if it is exchanged, your pawn takes back.
```

- The king wants pawns in front of it in the middlegame and wants the centre in the endgame.

Put the two answers together: the plan is to bring the worst piece to bear on the target. Then check it the usual way, by asking what the opponent's checks, captures and threats are after each move of it.

One more plan is always available when you are ahead in material: exchange pieces. The reason is arithmetic, shown below.

## example

White to move. This is the structure from the end of the last lesson, with the pieces back on.

```picture
8  r . . q . r k .
7  p p . . b p p p
6  . . . p . n . .
5  . . . . p . B .
4  . . . . P . . .
3  . . N Q . . . .
2  P P P . . P P P
1  R . . . . R K .
   a b c d e f g h

r2q1rk1/pp2bppp/3p1n2/4p1B1/4P3/2NQ4/PPP2PPP/R4RK1 w - - 0 1
```

First the forcing moves. `1. Bxf6 Bxf6` is an even trade, and `1. Qxd6` loses the queen for a pawn, since d6 is guarded twice. No tactic.

The target. The pawns say d5 is a hole and d6 is backward on a file half-open for White. The square d5 is guarded by White's pawn on e4, so it is an outpost. Count the pieces that fight for it: White's knight, queen and pawn attack d5, and one black piece guards it, the knight on f6.

The worst piece. Count the moves each piece would have:

```picture
White    queen d3   13      Black    queen d8    7
         bishop g5   7               knight f6   6
         knight c3   6               rook a8     2
         rook a1     4               rook f8     1
         rook f1     4               bishop e7   0
```

Before reading on, say what White's three moves should be, and what one aim they share.

The plan: own d5 with a knight that can never be removed. It is the lesson on removing the guard, played slowly. `1. Bxf6` takes the only guard of d5, and after `1... Bxf6` comes `2. Nd5`. Then a rook comes behind it: `3. Rad1`.

```picture
8  r . . q . r k .
7  p p . . . p p p
6  . . . p . b . .
5  . . . N p . . .
4  . . . . P . . .
3  . . . Q . . . .
2  P P P . . P P P
1  R . . . . R K .
   a b c d e f g h

r2q1rk1/pp3ppp/3p1b2/3Np3/4P3/3Q4/PPP2PPP/R4RK1 b - - 1 2
```

Look at what is left. The knight has 8 moves, the most a knight can have. No black pawn can ever attack it. Black's last minor piece is a bishop that runs on dark squares, and d5 is a light square, so the bishop can never attack it either. That bishop has 3 moves, because Black's own pawns on d6 and e5 stand on its colour. Material is equal, and the count of points says nothing is wrong. The count of reach says White's knight is worth more than Black's bishop for the rest of the game.

## deeper

Why does exchanging help the side that is ahead? Take the points of everything except kings. With all pieces on, each side has 39. Win a pawn and it is 39 against 38, a difference of one part in 39. Exchange queens, rooks and minor pieces evenly until one side has a knight and four pawns and the other a knight and three: 7 against 6. Exchange the knights: 4 pawns against 3. The difference is still one pawn, but it has grown from a fortieth of the army to a quarter, and nothing is left that can stop the extra pawn except the king. The lead did not grow. Everything that hid it was removed.

```picture
on the board                    points      the extra pawn is
everything                      39 : 38     1 part in 39
a knight and pawns each          7 : 6      1 part in 7
pawns only                       4 : 3      1 part in 4
```

Two limits. Exchange pieces, not pawns: the lesson on check said a king and a bishop cannot mate a lone king, so a side that is a piece ahead with no pawns left may have nothing to win with. And the side that is behind wants the opposite on both counts.

The worst-piece count is rough, and it is honest to say where. Moves are counted, not their worth: a rook with four moves along its own back rank does less than a knight with four moves into the enemy camp. Use the count to find the piece to ask about, then ask what its moves touch.

A plan is also not a promise. In the example Black is not forced to take back on f6 with the bishop, and a black knight that reaches b6 or f6 later could challenge d5 again. A plan is the same thing as the line in the lesson on looking ahead, with a weaker word in place of "forced": this is what I do if nothing changes. After every move of the opponent, the first question is still theirs. What does that move threaten?

## exercise

White to move.

```picture
8  r . b . . r k .
7  p p . . . p p p
6  . . . . p n . .
5  . . . p . . . .
4  . . . P . . . .
3  . . . B P N . .
2  P P . . . P P P
1  R . . . . R K .
   a b c d e f g h

r1b2rk1/pp3ppp/4pn2/3p4/3P4/3BPN2/PP3PPP/R4RK1 w - - 0 1
```

1. Predict, then check on the board: which files are open? Is there a forcing move that wins something?
2. Count the moves of each white piece and each black piece, kings left out. Which white pieces are worst, and which black ones?
3. Write a plan for White: three moves and one aim. Say what Black needs to do about it and how many moves that takes.
4. Change one thing: take Black's pawn off a7, so White is a pawn ahead. Black offers to exchange all four rooks on the open file. Should White accept, and why?

```hint
Only one file has no pawns at all. A rook on a file wants to go
down it to the rank where the enemy pawns stand side by side, the
seventh, and attack them from the side.
```

```answer
1. The c-file is the only open file. White has one capture, and
   it is also the one check: 1. Bxh7+. After 1... Kxh7 or
   1... Nxh7 it has lost a bishop for a pawn. Nothing is won by
   force.

2. White: bishop d3 has 10 moves, knight f3 has 5, each rook has
   4. Black: knight f6 has 5, rook f8 has 2, rook a8 has 1,
   bishop c8 has 1. White's worst pieces are the rooks. Black's
   are the bishop on c8, shut in by its own pawns on e6 and d5,
   and the rook behind it.

3. Aim: own the only open file. 1. Rac1, 2. Rc2, 3. Rfc1, with
   both rooks on it. If Black lets the first rook in, it goes
   further: after 1. Rac1 Bd7 2. Rc7 the rook has 9 moves and
   attacks the bishop on d7 and the pawn on b7 from the side.
   Black has to put a rook on c8 to oppose, and needs two moves
   for it, the bishop out of the way and then the rook across.
   White needs one. That is the tempo of the opening lesson,
   still counting in the middlegame.

4. Yes. A pawn ahead, White wants pieces off: with the rooks
   gone, each side has a bishop, a knight and pawns, and the
   extra pawn is a larger share of what is left. White's two
   pawns on the a- and b-files face one black pawn, and a
   majority can make a passed pawn. Black, a pawn behind,
   should not have offered.
```

## quiz

```quiz
q: In a chess position where no capture or check wins anything, what two questions lead to a plan?
a: What is the target, and which of my pieces is worst? The target is read from the pawns: a weak pawn, a hole, an open file, a king without cover. The worst piece is the one that reaches least. The plan is the few moves that bring that piece to bear on that target.
```

```quiz
q: What makes a square an outpost in chess, and why is a knight on one so strong?
a: It is a square in the enemy's half that no enemy pawn can ever attack and that one of your own pawns guards. A pawn is the only cheap way to drive a piece off, so the knight can stay. If a piece captures it, your pawn takes back.
```

```quiz
q: You are one pawn ahead with all the pieces still on the board. Why is exchanging pieces a sound plan, and what should you avoid exchanging?
a: The lead stays one pawn while the armies shrink, so it becomes a larger share of what is left, and fewer enemy pieces remain to stop the pawn from promoting. Avoid exchanging pawns: they are what you win with, and with none left even an extra bishop or knight cannot mate.
```

```quiz
q: A bishop and a knight are each worth 3 points. Give a position type where the knight is clearly worth more, and say why.
a: A knight on an outpost against a bishop whose own pawns stand on the bishop's colour. The knight reaches eight squares and cannot be chased. The bishop is blocked by its own pawns and, if the outpost is on the other colour, can never attack the knight. Points are an average; reach in the position is the real worth.
```

```quiz
q: Why does a rook need a plan more than a knight does in the first twenty moves of a chess game?
a: A rook only works along files and ranks, and at the start every file has pawns on it. It has nothing to do until a file opens, and then it has to be moved there. A knight can reach a useful square in one or two moves from the start.
```

## mistakes

- Playing a plan without checking it. A plan is not forcing, so the opponent has a free move at every step. Ask for their checks, captures and threats before each move of it.
- Making a move with no aim because nothing is attacked. Such moves are usually pawn pushes, and pawn pushes give squares away for good. Improve the worst piece when you see nothing else.
- Counting points and stopping there. Equal points can hide a knight that rules the board and a bishop that reaches three squares. Count moves as well.
- Exchanging pawns when a piece ahead. Each pawn gone is one fewer that can promote. Exchange pieces and keep pawns.
- Holding on to a plan after the position has changed. When a capture or a pawn move changes the structure, the target may be gone. Ask the two questions again.

## recap

- When nothing can be won by force, choose a target from the pawn structure and bring your worst piece to it.
- Rooks want open files, bishops want clear diagonals, knights want outposts, and the count of moves shows which piece has none of these.
- A plan is two or three moves with one aim, checked at every step against the opponent's replies.
- Ahead in material, exchange pieces and keep pawns: the same lead becomes a larger share of a smaller board.

## next

Next: the endgame, where so few pieces are left that results are known exactly, starting with a king and one pawn against a king.
