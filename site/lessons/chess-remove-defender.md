---
id: chess-remove-defender
title: Remove the guard: deflection and overload
part: chess
order: 75
minutes: 25
needs: [chess-discovered-attacks]
---

## idea

A fork, a pin, a skewer and a discovered attack all make two threats with one move. This lesson is about the opposite side of the board: the piece that answers a threat. Most things in a position are safe for one reason only. Something guards them. Take that something away and the thing falls, with no double attack at all.

```term guard
a piece that attacks a square where a friend stands, or a square the enemy wants to use. If the enemy captures there, the guard captures back. A guard has a job, and it does the job only while it stays where it is.
```

To see whether a capture works, count. On the square you want, count your pieces that attack it and the enemy pieces that guard it. With more attackers than guards, the last capture is yours. So there are two ways to win a square: bring one more attacker, or take one guard away. The second is often faster, and there are three ways to do it.

1. **Capture the guard.** Take it, even at a price. After the trade the count on the square has changed.
2. **Deflect it.** Force it to leave: attack it, or give a check or make a capture that only the guard can answer.

```term deflection
a move that forces a guard away from the square or line it was guarding.
```

3. **Overload it.** Find a guard with two jobs. Make it do the first, and the second is left undone.

```term overloaded piece
a piece that guards two things at once. It can only capture back once, so it counts as a full guard for one of them and as nothing for the other.
```

A fourth trick is the mirror of deflection. A deflection pulls a piece away from a good square. A decoy pulls a piece onto a bad one.

```term decoy
a move, usually a sacrifice, that forces an enemy piece onto a square where a tactic then works against it.
```

The method is one question asked twice. What guards the thing I want? And what else is that guard busy with?

## example

Boards are drawn as in the lesson on the pieces: capital letters are White, small letters are Black, and the line under each board is the same position in FEN. In all three boards it is White's move.

First, capture the guard.

```picture
8  . . . q . r k .
7  p p . . b p p p
6  . . . p . n . .
5  . . . . . . B .
4  . . . P . . . .
3  . . . Q . . . .
2  P P B . . P P P
1  . . . . . R K .
   a b c d e f g h

3q1rk1/pp2bppp/3p1n2/6B1/3P4/3Q4/PPB2PPP/5RK1 w - - 0 1
```

White's queen looks along d3, e4, f5, g6 to h7, and the bishop on c2 stands behind her on the same diagonal. Count h7: one attacker with a second behind it, and two guards, the king and the knight on f6. `1. Qxh7+` at once fails: `1... Nxh7`. The king could not have taken, because the bishop would then attack h7. The knight is the only guard that matters, so White takes it: `1. Bxf6`. If Black takes back, with `1... Bxf6` or `1... gxf6`, then `2. Qxh7#`. Black's best is `1... g6`, which blocks the diagonal, and after `2. Bxe7 Qxe7` White has won a knight for nothing.

Second, a deflection.

```picture
8  . . . r . . k .
7  . . . . . p p .
6  . . . . . . . p
5  . . . q . . . .
4  . . . . . . . .
3  . . . Q . . . P
2  . . . . . P P .
1  . . . . R . K .
   a b c d e f g h

3r2k1/5pp1/7p/3q4/8/3Q3P/5PP1/4R1K1 w - - 0 1
```

The queens attack each other. Black's queen has one guard, the rook on d8, so `1. Qxd5 Rxd5` is an even trade. Look for a move the rook must answer. `1. Re8+` is check, and Black has exactly one legal move: `1... Rxe8`. The king cannot step to h7, which White's queen attacks along d3 to h7, and nothing else can take or block. The rook has left the d-file, and `2. Qxd5` wins a queen for a rook.

Third, the overloaded piece. Predict before you read: the count on d7 is one attacker and one guard. Is `1. Qxd7` an even trade?

```picture
8  . . . r . . k .
7  . . . q . p p p
6  . . . . . . . .
5  . . . . . . . .
4  . . . . . . Q .
3  . . . . . . . .
2  . . . . . P P P
1  . . . . R . K .
   a b c d e f g h

3r2k1/3q1ppp/8/8/6Q1/8/5PPP/4R1K1 w - - 0 1
```

It is not. The rook on d8 has two jobs. It guards the queen on d7, and it guards e8, the square where White's rook would give mate on the back rank. `1. Qxd7 Rxd7` does the first job and `2. Re8#` punishes the second. If Black does not take back, Black is a queen down. The count said one guard, and the guard was already spent.

## deeper

Counting attackers and guards gives a true answer only when every guard is free to do its job. Three kinds of guard are not, and each ties back to a rule from an earlier lesson.

```picture
the guard is ...      it counts as      why
overloaded            one job only      it can capture back once
pinned to its king    nothing           its capture is not a legal move
the king itself       nothing, if a     a king may not move onto an
                      second attacker   attacked square
                      stands behind
```

The first board showed the last row: the king guarded h7 and still could not take the queen there. The lesson on pins gave the second row, and the third board gave the first.

A guard's shape decides how it can be chased. A rook or bishop that guards along a line can sometimes step along that line and keep guarding. A knight cannot. Every knight move goes from a light square to a dark one or back, and all the squares that attack one square have the same colour. So a knight that is made to move always drops everything it was guarding. Chasing a guarding knight with a pawn is the cheapest deflection there is.

A check is the strongest deflecting move for the reason the lesson on check gave: there are only three answers to it. When the only capture or block belongs to the guard, the guard has no choice. That is what `1. Re8+` did.

The simple story has a limit. Winning the count is not always winning material. If your first attacker is a queen and the thing on the square is a guarded pawn, the first capture already loses more than the whole exchange can win back. The next lesson counts exchanges with the points of the pieces.

## exercise

White is to move. White has a rook and a knight against a queen.

```picture
8  . . . q . . k .
7  p p . . . p p .
6  . . . . . . . .
5  . . . . N . . .
4  . . . . . . . .
3  . . . . . . . .
2  P P . . . P P .
1  . . . . . . K R
   a b c d e f g h

3q2k1/pp3pp1/8/4N3/8/8/PP3PP1/6KR w - - 0 1
```

1. Before looking for moves, list what guards the pawn on f7 and what guards the queen on d8.
2. From which square would the knight attack the king and the queen at once, if the king stood on h8? Predict how the king can be made to go there.
3. Find White's first move and follow the line to the end. Count what each side has lost.
4. Change one thing: put a black rook on f8. Predict whether the same idea still works, then follow the line.

```hint
A knight on f7 attacks d8 and h8. The king guards f7 only while it
stands next to it, on g8. Which white move is a check that the
king can answer in one way only?
```

```answer
1. f7 is guarded by the king alone. The queen on d8 is guarded
   by nothing.

2. From f7. A check on h8 that the king must capture puts it
   there.

3. 1. Rh8+ Kxh8 (the only legal move: f8 is on the rook's rank,
   and nothing else can take on h8)
   2. Nxf7+ (the king no longer stands next to f7, so the pawn
   has lost its guard, and the knight checks h8 and attacks d8)
   2... Kg8 or Kh7
   3. Nxd8

   White gave a rook (5) and took a pawn and a queen (10). White
   is left with a knight against nothing. The rook move was a
   decoy and a deflection in one: it pulled the king onto the
   fork square and away from f7.

4. With a black rook on f8 it fails. 1. Rh8+ Kxh8 2. Nxf7+ Rxf7
   and White has lost a rook and a knight for a pawn. The pawn
   on f7 now has a second guard that the check does not move.
   Count the guards again whenever one piece changes.
```

## quiz

```quiz
q: In chess, a square is attacked by one of your pieces and guarded by one enemy piece, yet capturing there wins material. Name two reasons the guard may not really be guarding.
a: It may be overloaded, with a second job that it has to give up if it captures back. Or it may be pinned to its king, so that capturing back is not a legal move. In both cases the count says one guard and the true number is none.
```

```quiz
q: In chess, what is the difference between a deflection and a decoy?
a: A deflection forces a piece away from a square or line where it is needed, so that what it guarded falls. A decoy forces a piece onto a square where it is hit by a tactic, such as a fork. One move can be both.
```

```quiz
q: In chess, why does a knight that is chased away always stop guarding the square it guarded, while a rook sometimes keeps guarding?
a: A knight move always changes the colour of the knight's square, and all squares from which a knight attacks one square have the same colour. After any move it attacks a different set of squares. A rook can slide along the line it guards on and still attack the same square.
```

```quiz
q: Your queen and the enemy queen attack each other. The enemy queen is guarded by a rook, and that rook is also the only piece that stops your rook from giving mate on the back rank. What do you play, and why does it work?
a: Take the queen. If the rook takes back it leaves the back rank and your rook mates. If it stays, you have won a queen. The rook is overloaded: it can do one of its two jobs, not both.
```

```quiz
q: Why is a check so often the move that deflects a guard?
a: A check has only three answers: capture the checker, block, or move the king. When the only capture or block belongs to the guard, it must leave its post, and no other move is legal.
```

## mistakes

- Counting guards without asking what else each one does. An overloaded guard is counted twice. For every guard, name its other jobs before you trust the count.
- Taking at once when the guard should go first. `1. Qxh7+` in the first board loses the queen, and `1. Bxf6` first wins. When a capture fails by one guard, look at that guard.
- Looking only at your own targets. Your pieces have guards too. Before each move, find your own piece with two jobs and give one of the jobs to something else.
- Deflecting with a move that can be ignored. A threat that the guard may answer in two ways, or not at all, deflects nothing. Use checks and captures, which leave the fewest answers.

## recap

- A thing is safe only while its guards outnumber or match its attackers, so removing a guard is as good as adding an attacker.
- A guard can be captured, deflected by a move it must answer, or overloaded with a second job.
- An overloaded guard, a pinned guard, and a king facing a backed-up attacker count for less than they look.
- A decoy pulls a piece onto a bad square, a deflection pulls it off a good one.
- Ask of every guard: what else is it busy with?

## next

Next: looking ahead as a method, with the moves to try in a fixed order and the exchange on one square counted in points.
