---
id: chess-rook-endings
title: Rook endings: the active rook
part: chess
order: 105
minutes: 30
needs: [chess-endgame-basics]
---

## idea

Rooks are developed last and exchanged last, so the ending that comes up most is a rook and pawns on each side. The last lesson's results do not carry over. With kings alone, a king in front of its pawn on a key square wins. Add a rook to each side and the same king is checked from far away, again and again, and cannot hide. Rook endings have their own knowledge, and nearly all of it follows from one fact about the piece.

A rook reaches 14 squares from anywhere, and it attacks from any distance. So its strength is not where it stands but how free it is. A rook that attacks is worth far more than a rook that guards.

```term active rook
a rook that attacks pawns, gives checks or cuts off the king, and is free to move. A passive rook is tied to guarding a pawn or a square and cannot leave. In rook endings an active rook is often worth more than a pawn.
```

Four habits follow.

1. **Rooks belong behind passed pawns**, your own and the enemy's. A rook behind a pawn gains a square each time the pawn advances. A rook in front of the pawn loses one, and on the last square it cannot move off the file at all without letting the pawn through.
2. **Cut off the king.** A rook on a file is the fence of the basic mates. The enemy king cannot cross it, so one rook move can keep a king away from the pawn for the whole ending.
3. **Take the seventh rank.** The enemy pawns start there side by side, and pawns cannot guard each other sideways. A rook on that rank attacks them all and holds the king on the edge behind them.
4. **Check from far away.** A rook that checks from the next square is attacked by the king it checks.

```term checking distance
the room a rook needs to keep giving checks: at least three squares between rook and king. From there the king cannot come near enough to attack the rook without walking away from what it guards.
```

With a rook and one pawn against a rook, two positions decide almost every game. In one the pawn has reached the seventh rank and its king stands in front of it. In the other the defending king stands in front of the pawn. Learn both and you know what to aim for from far away.

## example

The first position, the one that wins. White's pawn is one step from promoting, White's king stands on the promotion square, and Black's king is cut off: White's rook holds the f-file and the king cannot cross it.

```picture
8  . . . K . . . .
7  . . . P . . k .
6  . . . . . . . .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . r . . . . .
1  . . . . . R . .
   a b c d e f g h

3K4/3P2k1/8/8/8/8/2r5/5R2 w - - 0 1
```

White's king has to step out so the pawn can move. Predict what happens after `1. Ke7`.

The rook checks from far away: `1... Re2+ 2. Kd6 Rd2+ 3. Kc6 Rc2+ 4. Kb5 Rd2`. The checks stopped only when the king had walked away from the pawn, and now the rook attacks it and nothing guards it. The king needs a shelter from checks that is still near the pawn. There is none, so White builds one out of the rook.

`1. Rf4`. The rook goes to the fourth rank and waits. `1... Rc1 2. Ke7 Re1+ 3. Kd6 Rd1+ 4. Ke6 Re1+ 5. Kd5 Rd1+ 6. Rd4`. The rook steps between. The checks are over, the pawn is guarded by nothing but needs nothing, and it promotes next move. If Black exchanges, `6... Rxd4+ 7. Kxd4 Kf7 8. d8=Q`. Players call the rook on the fourth rank a bridge: the king walks down towards the checking rook, and when it reaches the fifth rank the rook covers it. This is the main line. Black can vary on the way, for example with `4... Kg6`, and White wins there too.

The second position, the one that draws. Now the defender's king has got in front of the pawn. White is to move.

```picture
8  . . . . k . . .
7  R . . . . . . .
6  . r . . . . . .
5  . . . K P . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . . . . . . .
1  . . . . . . . .
   a b c d e f g h

4k3/R7/1r6/3KP3/8/8/8/8 w - - 0 1
```

Black's rook stands on the sixth rank, the third rank counted from Black's side, and it is a fence: White's king cannot step to c6, d6 or e6. Without the king in front, the pawn cannot be supported. So White pushes: `1. e6`. Now the fence is broken, because the pawn blocks the rank. Black's rook leaves at once for the far end of the board: `1... Rb1`. After `2. Kd6` come checks from behind: `2... Rd1+ 3. Ke5 Re1+ 4. Kf6 Rf1+ 5. Ke5 Re1+`. The king has no shelter. The square that would have hidden it, e6, is where its own pawn now stands. The checks go on until White gives up, and the game is drawn. This too is the main line.

The order matters. The rook waits on its third rank while the pawn is behind it, and runs to the far end the moment the pawn steps onto that rank.

## deeper

Both positions are the same idea seen from two sides: checks from a distance, and whether the king has a shelter. In the first, the attacker makes a shelter with the bridge. In the second, the defender waits until the attacker's own pawn has filled the only shelter, and only then starts checking. Checking distance explains both rook moves that look odd. `1. Rf4` goes to the fourth rank and not the fifth, because the king has to come down to the fifth to meet it while the checking rook stays far enough off. And `1... Rb1` goes all the way to the first rank, because from b3 or b4 the king would attack the rook while stepping forward.

Why the rook belongs behind the pawn, counted. Put a white pawn on the a-file with White's rook on a1 behind it and Black's rook on a8 in front.

```picture
pawn on    free squares on the file      free squares on the file
           for the rook behind (a1)      for the rook in front (a8)
a5              3                             2
a6              4                             1
a7              5                             0
```

With the pawn on a7 the rook in front can never leave a8, or the pawn promotes. It has become the most passive piece possible, and the rook behind is free to go anywhere along the first rank and come back. The same holds for the defender: a rook behind the enemy pawn attacks it from a distance and stays active.

The passive defence is the trap of this ending. A defender who keeps the rook on its own back rank, guarding against mate, loses to a pawn on the c-, d-, e- or f-file, because the attacking rook can swing to the other side of the king. The exercise shows it. This is the lesson on removing the guard again: the passive rook has one job it cannot leave, and a piece with a job is not counted as free.

The limit of this lesson: the two positions are exact, and the roads to them are not always. With the defending king cut off on the far side, or with a pawn on the a- or h-file, there are more cases than these two.

## exercise

White to move. Black's rook stands on the back rank to guard against mate.

```picture
8  r . . . . k . .
7  . R . . . . . .
6  . . . . . P K .
5  . . . . . . . .
4  . . . . . . . .
3  . . . . . . . .
2  . . . . . . . .
1  . . . . . . . .
   a b c d e f g h

r4k2/1R6/5PK1/8/8/8/8/8 w - - 0 1
```

1. Imagine it is Black's move. Predict: can the rook leave the back rank to give checks from behind? Try `1... Ra1` and find White's answer.
2. Back to White's move. White's rook wants to reach the eighth rank with check from the other side of the king. Find the first move and Black's only way to stop the mate.
3. Follow the line until White wins the rook.
4. Change one thing: go back to the second board of the example and compare. There the rook stood on its third rank and the game was drawn. What can that rook do that the rook on a8 cannot?

```hint
The king on f8 has no square: e7 and g7 are attacked by the pawn,
f7 and g7 by the king. Any check on the eighth rank that cannot be
taken is mate. Which file is free for White's rook on the far side
of the kings?
```

```answer
1. No. After 1... Ra1 White plays 2. Rb8#. The rook checks along
   the eighth rank, the pawn takes e7 and g7 from the king, and
   White's king takes f7 and g7. The same mate follows any move
   of the black rook off the back rank. The rook is tied.

2. 1. Rh7. The threat is 2. Rh8#. The black rook cannot help,
   because its own king stands between it and h8. 1... Ke8 runs
   into 2. Rh8+ Kd7 3. Rxa8, so the only defence is 1... Kg8,
   which covers h8.

3. 1. Rh7 Kg8 2. f7+ Kf8 3. Rh8+ Ke7 4. Rxa8. The pawn check
   drove the king back to f8, and the rook check is a skewer:
   the king must step off the eighth rank, and the rook behind
   it is lost.

4. The rook on its third rank was free. It kept the king out,
   and when the pawn advanced it went behind and checked from a
   distance. The rook on a8 can do neither: it cannot leave the
   back rank, so White had time to bring the king to g6 and the
   pawn to f6. The defender lost because the rook was passive
   from the start, not because of the last few moves.
```

## quiz

```quiz
q: In a rook ending, why does a rook belong behind a passed pawn and not in front of it?
a: Behind the pawn, the rook gains a free square on the file each time the pawn advances and keeps guarding it from any distance. In front, it loses a square each time, and once the pawn is on the seventh rank it cannot move away without letting the pawn promote.
```

```quiz
q: White has a king, a rook and a pawn on the seventh rank, with the king in front of the pawn on the promotion square. Black's rook checks whenever the king steps out. How does White stop the checks?
a: By building a bridge. The rook goes to the fourth rank first. The king then steps out and walks down the board through the checks, and when it reaches the fifth rank the rook moves in between king and checking rook. The checks end and the pawn promotes.
```

```quiz
q: Defending a rook ending with your king in front of the enemy pawn, you keep your rook on your third rank. When must the rook leave that rank, and where does it go?
a: The moment the pawn advances onto that rank. The pawn now blocks the rank, so the rook no longer keeps the king out, but the pawn also stands on the square where the king would have sheltered. The rook goes to the far end of the board and checks the king from behind, at a distance.
```

```quiz
q: Why does a rook give its checks from as far away as possible?
a: A king that is checked can step towards the rook. If the rook is close, the king attacks it and the rook must stop checking to move away. With three or more squares between them, the king cannot reach the rook without leaving the pawn it is guarding.
```

```quiz
q: In a rook ending you can either guard a weak pawn with your rook or give the pawn up and put the rook on the enemy's seventh rank. What does the idea of the active rook say?
a: Prefer the active rook, if looking ahead does not refute it. A rook tied to a pawn does one job and cannot leave. A rook on the seventh rank attacks pawns from the side, where pawns cannot guard each other, and holds the king on the back rank. That is often worth more than the pawn.
```

## mistakes

- Putting the rook in front of your own passed pawn. Every step of the pawn takes a square from the rook. Put it behind, where every step gives it one.
- Checking from close by. The king steps up to the rook and gains a move. Go to the far end first, then check.
- Leaving the third rank too early or too late in the drawn position. While the pawn is behind that rank, the rook stays and keeps the king out. When the pawn arrives on it, the rook goes behind at once.
- Guarding everything with the rook. A passive rook loses slowly and surely, as in the exercise. Look for the active defence first, even at the price of a pawn.
- Stepping out with the king before the bridge is ready. The checks drive it away from the pawn. Rook to the fourth rank first.

## recap

- A rook's worth in the ending is its freedom: an active rook attacks, checks and cuts off, and a passive one only guards.
- Rooks go behind passed pawns, cut the enemy king off with a file, and take the seventh rank.
- With the pawn on the seventh and the king in front of it, the bridge on the fourth rank shelters the king and wins.
- With the defending king in front of the pawn, the rook waits on its third rank and checks from behind once the pawn reaches that rank, and draws.
- Checks need distance, and the passive back-rank defence loses to a pawn in the middle files.

## next

Next: how to look back at a game you have played and find where it turned, with the method the programming part uses on a bug.
