---
id: chess-puzzles
title: How to use the puzzles
part: chess
order: 120
minutes: 25
needs: [chess-analyse-games]
---

## idea

Every day on this site has ended with one chess puzzle, long before these lessons explained what was in them. A puzzle is a position from a real game in which one side can win something by force. The lessons since the fork have given the names for what is won and the method for finding it. This last lesson opens the puzzle page itself, because knowing how it works changes how to use it.

The site holds 600 puzzles, taken from a public collection of positions from games people played. Each one is stored as four things.

```term rating
a number that says how hard a puzzle is. It comes from the collection, where it was worked out from how many solvers found the answer. On this site the lowest is 643 and the highest 2354.
```

- A starting position, as FEN.
- A line of moves. The first move belongs to your opponent, and the page plays it for you. The second is yours, the third theirs, and so on.
- The rating.
- Themes: the collection's names for the ideas in the line, such as `fork`, `pin`, `deflection` or `mateIn2`.

The 600 are sorted from easiest to hardest, 100 in each band of 300 rating points, and you get them in that order, one a day. The page shows only the number of the puzzle. It keeps the rating and the themes to itself, so that you look at the board and not at a label.

The page checks one thing: is your move the stored move? One exception is made for the last move of a puzzle, where any move that gives checkmate counts. If yes, it says `Good.` and plays the reply. If no, the move is taken back and it says `Not this move. Try again.` From your third miss in a puzzle onwards it names the move: `Not this move. Play` and the move in notation. After the last move it says `Solved.` and the finish button appears. Nothing is scored and no time is kept.

That design has a consequence. The page cannot tell a move you worked out from a move you guessed. Only you can make the puzzle train looking ahead: by finishing the whole line in your head before the first click.

## example

Puzzle 1. The stored start is a position with White to move, and the first stored move is White's `7. Nf3`. The page plays it, turns the board so your side is at the bottom, and draws your pieces in green. You are Black. The board is drawn here from White's side, as in every lesson.

```picture
8  r n b . k . . r
7  p p p p q p p p
6  . . . . . . . .
5  . . . . n . . .
4  . b P . . . . .
3  . P . . . N P .
2  P . . N P P . P
1  R . B Q K B . R
   a b c d e f g h

rnb1k2r/ppppqppp/8/4n3/1bP5/1P3NP1/P2NPP1P/R1BQKB1R b KQkq - 4 7
```

Do it by the method. First the opponent's move: what did `7. Nf3` change? It attacks your knight on e5, and it left g1.

Your checks: `7... Bxd2+`, `7... Nd3` and `7... Nxf3`. Look at the two knight moves. White's king on e1 has no free square: d1, f1, d2, e2 and f2 all hold White's own pieces. So any knight check that cannot be captured is mate. Who could capture on f3? The knight on d2 and the pawn on e2. The knight is pinned to the king by your bishop on b4, and the pawn is pinned by your queen on e7. Neither capture is legal. `7... Nxf3#`.

Click the knight and the page marks the squares it can go to. Click f3. The page says `Solved.`

Now the surprise. Run the same count for d3. Only the pawn on e2 attacks d3, and it is pinned. `7... Nd3` is mate as well, and it is not the stored move. Play it and the page still says `Solved.` This is the one place where the page looks at the board and not at its list: on the last move of a puzzle it asks whether the king is mated, and any mate counts. Of the 600 puzzles, 306 end in mate, and in 23 of those a second move mates on the last turn. Everywhere else, on an earlier move of a line or on a last move that wins without mating, only the stored move is taken.

## deeper

The page is a few lines of logic on top of the rules of chess, and reading them as a programmer explains everything it does.

```picture
start position ── opponent's move is played ── your turn
                                                  │
        ┌─────────────────────────────────────────┤
        │                                         │
  move = stored move, or                   any other move
  a mate on the last move                         │
        │                                         │
  last one? ── yes ── "Solved."            taken back, misses + 1
        │                                  misses < 3: "Try again."
        no                                 misses ≥ 3: "Play ..."
        │
  "Good.", the reply is played, your turn again
```

The comparison is exact equality of two moves, the same test as `==` on two strings. It knows nothing about chess worth. The one thing the page can judge by the rules alone is mate, a king in check with no legal move, and that is why a mate on the last move is accepted whichever mate it is. Anything short of mate would need a judgement of the position, and the page has none. So a different move that also wins a queen, or a different order of the same moves, is refused. When the page refuses a move you believe in, do not assume you were wrong. Follow your line to a quiet position, as the lesson on looking ahead taught, and decide for yourself. Then find the stored move as a second answer.

The misses are counted over the whole puzzle and never reset. So a long puzzle gives you three free misses in total, not three per move.

One rule is special. When your pawn reaches the last rank, the page makes a queen, unless the stored move asks for another piece, and then it makes that piece without asking. In 12 of the 41 puzzles where the solver promotes, the stored piece is not a queen. If a rook or a knight appears where you expected a queen, stop and work out why a queen would have been worse. The usual reasons are stalemate and a knight check.

The puzzles are data in a file, like the settings in the system part of this course. The file is `/usr/local/share/learn/chess/puzzles.js`. It is one line of JavaScript that gives a list a name, and the list itself is JSON. A few lines of Python read it. In `~/code/python`, write `puzzle.py`:

```python
import json
import sys

text = open("/usr/local/share/learn/chess/puzzles.js").read()
puzzles = json.loads(text[text.index("["):text.rindex("]") + 1])
p = puzzles[int(sys.argv[1]) - 1]
print("rating", p["rating"])
print("themes", " ".join(p["themes"]))
print("start ", p["fen"])
print("moves ", " ".join(p["moves"]))
```

```bash
python3 puzzle.py 1
```

```output
rating 643
themes mate mateIn1 oneMove opening pin smotheredMate
start  rnb1k2r/ppppqppp/8/4n3/1bP5/1P4P1/P2NPP1P/R1BQKBNR w KQkq - 3 7
moves  g1f3 e5f3
```

Each move is written as the square it leaves and the square it reaches. Use this after a puzzle, never before: it is how you learn the theme the page did not show, and how you get a missed position back to study it by the method of the last lesson.

## exercise

Puzzle 8, rating 702. The opponent has just played `15... a5`, and you are White. Work on paper or in your head.

```picture
8  r . . . k . . r
7  . p . q p p . p
6  . . . . . . p .
5  p . . P . . . .
4  . b . Q P . . .
3  . . . . . . . .
2  P . . . . P P P
1  . . R . . K N R
   a b c d e f g h

r3k2r/1p1qpp1p/6p1/p2P4/1b1QP3/8/P4PPP/2R2KNR w kq a6 0 16
```

1. Before any move: what did `15... a5` do, and what did it fail to do? Count the attackers and guards of each black piece your queen looks at.
2. List your checks and captures. Predict which one the page has stored.
3. Give the reason it is mate, square by square.
4. Change one thing: suppose Black had played `15... f6` in place of `15... a5`. Does your move still work?
5. Run `python3 puzzle.py 8` and read the themes. Which of them had you named yourself?

```hint
Your queen on d4 looks along the long diagonal to h8. The rook
there has one possible guard, and it stands on the far side of
its own king.
```

```answer
1. It moved a pawn on the edge and guarded nothing. The rook on
   h8 is attacked by the queen along d4, e5, f6, g7 and has no
   guard: the rook on a8 would guard it along the eighth rank,
   but the king on e8 stands between them.

2. Checks: 16. Rc8+ and 16. Qxh8+. Captures: 16. Qxh8 and
   16. Qxb4. The stored move is 16. Qxh8#.

3. The queen on h8 checks along the eighth rank. f8 is on that
   rank, and so is d8, behind the king. d7, e7 and f7 hold
   Black's own pieces. No black piece attacks h8, and nothing
   can step onto f8 or g8 to block. No way out of the three:
   mate.

4. No. With a pawn on f6 the diagonal is blocked and the queen
   does not attack h8 at all. One pawn move would have been a
   real defence. 15... a5 lost because it answered no threat,
   which is the first question of every move: what does the
   opponent's last move attack?

5. backRankMate hangingPiece mate mateIn1 middlegame oneMove.
   "hangingPiece" is the collection's word for a piece with no
   guard, the rook you counted in step 1.
```

## quiz

```quiz
q: On this site's puzzle page you play a move that wins the queen by force, and the page answers "Not this move. Try again." Does that prove the move was bad?
a: No. The page does not judge moves. It compares your move with the one move stored for the puzzle, and the only other thing it accepts is a checkmate on the last move, which it can test by the rules. A different winning move that is not mate is refused. Check your own line to a quiet position and trust it if it holds.
```

```quiz
q: Whose move is the first move stored with a puzzle on this site, and why does that matter for solving?
a: The opponent's. The page plays it, and your first move is the second in the line. It matters because that move is the newest fact in the position: asking what it attacked and what it stopped guarding is the fastest way to the idea of the puzzle.
```

```quiz
q: The puzzle page names the right move after three misses. Why is clicking likely moves until that happens a poor way to use it?
a: The page cannot tell a guessed move from a calculated one, so the only training is the looking ahead you do before the first click. Guessing practises guessing, and in a game nobody takes a wrong move back or names the right one.
```

```quiz
q: In a puzzle your pawn reaches the last rank and the page makes a knight, not a queen. What should you conclude?
a: The stored line needs that piece. The page promotes to a queen unless the stored move names another piece. So a queen would have been worse there, usually because it gives stalemate or because only a knight gives check on that square. Work out which before going on.
```

```quiz
q: The site's 600 puzzles are sorted by rating and given one a day in order. What does that mean for a puzzle that suddenly feels much harder than last week's?
a: It probably is harder: the ratings rise steadily, with 100 puzzles in each band of 300 points. The answer is more time on the method, checks, captures and threats for both sides and the whole line before moving, not faster guessing.
```

## mistakes

- Clicking the first move that looks right. Every later move of the line then has to be found one at a time with the page correcting you. See the whole line first, including the opponent's best replies.
- Ignoring the opponent's first move. It is played for you, and it is the clue. Ask what it attacked and what it left without a guard.
- Leaving a missed puzzle as soon as it says `Solved.` The miss is the part worth keeping. Look the puzzle up, name the theme, and write one line as after a lost game.
- Believing the page over your own line. A refused move is not always a bad move. Follow it to a quiet position and count.
- Looking up the answer first. The file is there to study a puzzle afterwards. Read before solving and nothing is trained.

## recap

- A puzzle is a start position, a stored line that begins with the opponent's move, a rating and themes; the page shows only the board.
- The page accepts the stored move, or any mate on the last move, takes back anything else, and names the move from the third miss on.
- Because the page cannot see how you chose, the training is to finish the line in your head before the first click.
- The 600 puzzles rise in difficulty, one a day, and after the last the first comes round again.
- The data is a file on this PC, and looking a puzzle up afterwards gives the theme and the position to study.

## next

This is the last lesson. After today's typing and puzzle the first page says `finished.` and offers nothing more to start: the course is done, and what you practise next is yours to choose.
