---
id: proj-snake
title: The snake game and make test
part: programming
order: 1420
minutes: 45
needs: [proj-habits]
---
## idea
Every program you wrote so far ran once: it read, worked, printed and ended. A game does not end after one answer. It goes round: it takes a key, changes its world, shows the world, and waits for the next key. The problem is that such a program tangles easily. When the code that reads a key also moves the snake and prints the board, nothing in it can be checked without playing the game by hand.

The way out has two parts. The first is the shape of the loop.

```term game loop
the loop at the centre of an interactive program. Each round has three steps, always in this order: input (read what the player did), update (change the game by its rules), draw (show the result).
```

The second is where the game lives.

```term state
everything a program must remember to go on from here. In this game: where the snake is, which way it moves, where the food is, the score, and whether the game is over.
```

The whole state goes into one struct, and the three steps differ in what they may do with it. Input and update write to it. Draw only reads it: its parameter is a `const struct game *`, so the compiler refuses a draw that changes the game. Update prints nothing, so a test can call it with no screen at all.

That makes testing plain. C has the twin of Python's `assert`: after `#include <assert.h>`, the line `assert(g.len == 5);` does nothing when the condition is true. When it is false, it prints the file, the line and the condition, and ends the program with a failure.

```term unit test
a test of one small piece alone, such as one function. When it fails, you know where to look.
```

```term integration test
a test of the pieces together: the whole program, run the way a player runs it. It says less about where a fault is and more about whether the thing works.
```

One command runs both kinds: `make test`. make stops at the first command that fails, so nobody has to remember the steps, and everybody runs them.

This snake moves one cell for each line you type: `w`, `a`, `s` or `d` and Enter, or Enter alone to go straight on.

## example
The loop first, on the smallest game there is: one `O` that walks along a row of ten places. In `~/code/c`, write `walk.c`. `putchar` writes one character.

```c
#include <stdio.h>

struct game {
    int x;
    bool over;
};

static void update(struct game *g, char key)
{
    if (key == 'a') {
        g->x--;
    } else if (key == 'd') {
        g->x++;
    }
    if (g->x < 0 || g->x > 9) {
        g->over = true;
    }
}

static void draw(const struct game *g)
{
    for (int x = 0; x < 10; x++) {
        putchar(x == g->x ? 'O' : '.');
    }
    putchar('\n');
}

int main(void)
{
    struct game g = {4, false};
    char line[16];
    draw(&g);
    while (!g.over && fgets(line, sizeof line, stdin) != nullptr) {
        update(&g, line[0]);
        draw(&g);
    }
    puts(g.over ? "over" : "bye");
    return 0;
}
```

Build it and let a pipe play: three keys, each with its line end.

```bash
gcc -std=c23 -Wall -Wextra -Werror -o walk walk.c
printf 'd\nd\na\n' | ./walk
```

```output
....O.....
.....O....
......O...
.....O....
bye
```

The first row is the start, drawn before the loop. Then each round took a key, changed `x`, and drew. When the pipe had no more lines, `fgets` gave `nullptr` and the loop ended. The program read standard input, so the same game is played by your hands or by `printf`: that is what will let `make` play the snake.

Now the case that surprises. In the loop, swap the two lines, so that `draw(&g);` comes before `update(&g, line[0]);`. Build and run the same keys. Predict the four rows.

```output
....O.....
....O.....
.....O....
......O...
bye
```

The game is the same as before: `x` ends at 5, and a test of `update` would pass. The screen is wrong. It shows each move one key late, and the last move never appears. Because draw only reads the state, a mistake in the order can spoil what you see and can never spoil the game itself. Put the two lines back.

## deeper
The snake has the same loop around a larger struct:

```picture
       +--> input ------> update ------> draw ----+
       |    fgets         game_turn      game_draw
       |    one line      game_step        |      |
       |                     |             |      |
       |                   writes        reads    |
       |                     v             v      |
       |               +-----------------------+  |
       |               | struct game           |  |
       |               | body len dx dy food   |  |
       |               | score over            |  |
       |               +-----------------------+  |
       +------------------------------------------+
              while not over and a line arrives
```

Keeping the state in one place buys three things.

A test can build any situation. To check the wall, the test writes the head's `x` into the struct by hand, calls one step, and reads `over`. No keys are needed to steer there, and no screen.

The screen cannot disagree with the game. Draw has no memory: the same struct always gives the same picture. If `main` kept a score of its own beside the one in the struct, the two would be the same only as long as every line of code remembered to change both. The log project made the same point about its struct: a copy is a second owner with its own idea of the numbers.

The game can be repeated. Update uses no clock and no chance. The food moves by a fixed rule, so the same keys always give the same game, and the integration test can name the score in advance. A game with random food would keep the seed of its random numbers in the struct for the same reason.

In the Makefile the unit tests run first. They are fast and name the line that is wrong. If one fails, make stops, and the slower, vaguer test never runs. The second recipe line is a pipe, and the exit code of a pipe is that of its last command, here `grep -x`, which succeeds only when a whole line equals `score 1`.

Where this simple game stops. You must press Enter, because a terminal hands a program its input line by line. Each board is printed under the last one, so the game scrolls. A game that moves by itself needs each key at once, a clock, and a way to draw over the old picture. The terminal can do all three, with modes and with codes like the colour codes of the lesson on headers. The lesson after next uses them. The loop and the struct stay as they are here.

## exercise
Make the project. The `.gitignore` comes first, with the files that make builds again:

```bash
mkdir -p ~/code/projects/snake && cd ~/code/projects/snake
git init -q
printf 'snake\ntest-run\n*.o\n' > .gitignore
git add .gitignore && git commit -q -m "keep built files out of git"
```

Two files are given. `game.h` is the design: the state, and the four functions that may touch it.

```c
#ifndef GAME_H
#define GAME_H

#define WIDTH 12
#define HEIGHT 6
#define MAX_LEN (WIDTH * HEIGHT)

struct cell {
    int x;
    int y;
};

struct game {
    struct cell body[MAX_LEN];
    int len;
    int dx;
    int dy;
    struct cell food;
    int score;
    bool over;
};

void game_init(struct game *g);
void game_turn(struct game *g, char key);
void game_step(struct game *g);
void game_draw(const struct game *g);

#endif
```

`body[0]` is the head. And the `Makefile`, each recipe line starting with a Tab:

```text
CC = gcc
CFLAGS = -std=c23 -Wall -Wextra -Werror -g

snake: main.o game.o
	$(CC) $(CFLAGS) -o snake main.o game.o

test-run: test.o game.o
	$(CC) $(CFLAGS) -o test-run test.o game.o

main.o: main.c game.h
	$(CC) $(CFLAGS) -c main.c

game.o: game.c game.h
	$(CC) $(CFLAGS) -c game.c

test.o: test.c game.h
	$(CC) $(CFLAGS) -c test.c

test: snake test-run
	./test-run
	printf '\n\n\n\ns\na\n' | ./snake | tail -n 1 | grep -x "score 1"

clean:
	rm -f snake test-run *.o

.PHONY: test clean
```

1. Predict from the header alone: which of the four functions can change the game, and how does the compiler know?
2. Piece 1, a snake that moves. In `game.c`, write `game_init`: a snake of 5 cells in row 2, its head at x 4 and the rest to the left of it, moving right (`dx` 1, `dy` 0); the food at x 8, y 2; score 0, not over. Write `game_step` so that every cell takes the place of the one before it, from the tail forwards, and the head moves one cell on. Write `game_draw`: a top line, the rows between two `|`, a bottom line, with `O` for the head, `o` for the body and `*` for the food. For now `game_turn` only ends the game when the key is `q`. In `main.c`, write the loop of `walk.c` with turn, step and draw, and print `score` and the number after it. Run `make`, then `./snake < /dev/null`.
3. Piece 2, the tests, before the rules. In `test.c`, write a helper `press(g, key)` that calls `game_turn` and `game_step`: one round with no input and no screen. Claim, each after a fresh `game_init`: the start is as step 2 says, and one press of `'\n'` moves the head to x 5 and the tail to x 1; with the head put at x `WIDTH - 1`, one press ends the game; the presses `s`, `a`, `w` end it, and not before the third; a press of `a` leaves `dx` at 1; four presses of `'\n'` give score 1, length 6, and the food at x 1, y 5. End with `puts("ok");`. Run `make test` and read which claim fails first.
4. Piece 3, the rules, one at a time until `./test-run` prints `ok`. A step that would leave the board, or land on a cell of the snake, sets `over` and moves nothing. A step onto the food adds one to `len` and to the score, then moves the food: 5 to the right and 3 down, wrapping round at the edges, again until it is not on the snake. `game_turn` sets the direction for `w`, `a`, `s`, `d`, ends the game for `q`, and refuses a turn straight back.
5. Run `make test` again. Before you do, work out the score for the keys in the Makefile's last test line. Then play: `./snake`. Commit.
6. Predict, then break it. In the wall rule, change `>= WIDTH` to `> WIDTH`. Which test fails: the unit tests, the integration test, or both? Run `make test`, then change it back.
7. Change one thing and predict again. Take the refusal out of `game_turn`, so that every turn is accepted. What happens to a snake moving right when the player presses `a`? Which line of `make test` tells you? Put the refusal back.

```hint
The loop that moves the body runs from i = len - 1 down to 1 and
copies body[i - 1] into body[i]; then the head is written into
body[0]. Work out the new head first and test it before anything
moves. A helper on_snake(g, cell) serves the hit test, the food
rule and the drawing; static in front of a function keeps it
private to its file, as it does for a variable outside every
function. A turn straight back has dx equal to -g->dx and dy
equal to -g->dy. x % WIDTH wraps a number round to the range 0
to WIDTH - 1.
```

```answer
1. Three: game_init, game_turn and game_step take a
   struct game *. game_draw takes a const struct game *, and the
   compiler refuses any line in it that writes through g.

2. ./snake < /dev/null prints the first board and the score:

   +------------+
   |            |
   |            |
   |ooooO   *   |
   |            |
   |            |
   |            |
   +------------+
   score 0

3. test.c:

   #include <assert.h>
   #include <stdio.h>
   #include "game.h"

   static void press(struct game *g, char key)
   {
       game_turn(g, key);
       game_step(g);
   }

   int main(void)
   {
       struct game g;

       game_init(&g);
       assert(g.len == 5);
       assert(g.body[0].x == 4 && g.body[0].y == 2);
       press(&g, '\n');
       assert(g.body[0].x == 5 && g.body[0].y == 2);
       assert(g.body[4].x == 1);

       game_init(&g);
       g.body[0].x = WIDTH - 1;
       press(&g, '\n');
       assert(g.over);

       game_init(&g);
       press(&g, 's');
       press(&g, 'a');
       assert(!g.over);
       press(&g, 'w');
       assert(g.over);

       game_init(&g);
       press(&g, 'a');
       assert(g.dx == 1 && !g.over);

       game_init(&g);
       for (int i = 0; i < 4; i++) {
           press(&g, '\n');
       }
       assert(g.score == 1 && g.len == 6);
       assert(g.food.x == 1 && g.food.y == 5);

       puts("ok");
       return 0;
   }

   With piece 1 alone, the first claim to fail is the wall:

   test-run: test.c:25: main: Assertion `g.over' failed.
   make: *** [Makefile:20: test] Aborted

4. game.c:

   #include <stdio.h>
   #include "game.h"

   static bool on_snake(const struct game *g, struct cell c)
   {
       for (int i = 0; i < g->len; i++) {
           if (g->body[i].x == c.x && g->body[i].y == c.y) {
               return true;
           }
       }
       return false;
   }

   static bool outside(struct cell c)
   {
       return c.x < 0 || c.x >= WIDTH || c.y < 0 || c.y >= HEIGHT;
   }

   void game_init(struct game *g)
   {
       g->len = 5;
       for (int i = 0; i < g->len; i++) {
           g->body[i].x = 4 - i;
           g->body[i].y = 2;
       }
       g->dx = 1;
       g->dy = 0;
       g->food.x = 8;
       g->food.y = 2;
       g->score = 0;
       g->over = false;
   }

   void game_turn(struct game *g, char key)
   {
       int dx = g->dx;
       int dy = g->dy;
       if (key == 'w') {
           dx = 0;
           dy = -1;
       } else if (key == 's') {
           dx = 0;
           dy = 1;
       } else if (key == 'a') {
           dx = -1;
           dy = 0;
       } else if (key == 'd') {
           dx = 1;
           dy = 0;
       } else if (key == 'q') {
           g->over = true;
       }
       if (dx != -g->dx || dy != -g->dy) {
           g->dx = dx;
           g->dy = dy;
       }
   }

   void game_step(struct game *g)
   {
       if (g->over) {
           return;
       }
       struct cell head = g->body[0];
       head.x += g->dx;
       head.y += g->dy;
       if (outside(head) || on_snake(g, head)) {
           g->over = true;
           return;
       }
       bool eats = head.x == g->food.x && head.y == g->food.y;
       if (eats && g->len < MAX_LEN) {
           g->len++;
       }
       for (int i = g->len - 1; i > 0; i--) {
           g->body[i] = g->body[i - 1];
       }
       g->body[0] = head;
       if (eats) {
           g->score++;
           while (on_snake(g, g->food) && g->len < MAX_LEN) {
               g->food.x = (g->food.x + 5) % WIDTH;
               g->food.y = (g->food.y + 3) % HEIGHT;
           }
       }
   }

   void game_draw(const struct game *g)
   {
       puts("+------------+");
       for (int y = 0; y < HEIGHT; y++) {
           putchar('|');
           for (int x = 0; x < WIDTH; x++) {
               struct cell c = {x, y};
               if (g->body[0].x == x && g->body[0].y == y) {
                   putchar('O');
               } else if (on_snake(g, c)) {
                   putchar('o');
               } else if (g->food.x == x && g->food.y == y) {
                   putchar('*');
               } else {
                   putchar(' ');
               }
           }
           puts("|");
       }
       puts("+------------+");
   }

   main.c:

   #include <stdio.h>
   #include "game.h"

   int main(void)
   {
       struct game g;
       game_init(&g);
       game_draw(&g);
       char line[16];
       while (!g.over && fgets(line, sizeof line, stdin) != nullptr) {
           game_turn(&g, line[0]);
           game_step(&g);
           game_draw(&g);
       }
       printf("score %d\n", g.score);
       return 0;
   }

5. Four times Enter take the head from x 4 to x 8, the food:
   score 1. Then s and a turn the snake down and back to the
   left, and the pipe ends. make test prints the build, then:

   ./test-run
   ok
   printf '\n\n\n\ns\na\n' | ./snake | tail -n 1 | grep -x "score 1"
   score 1

   The last board of that game:

   +------------+
   |            |
   |            |
   |     oooo   |
   |       Oo   |
   |            |
   | *          |
   +------------+

6. Only the unit tests fail, at the wall claim, and make stops
   there:

   test-run: test.c:25: main: Assertion `g.over' failed.
   make: *** [Makefile:20: test] Aborted

   The integration test never runs. It would have passed: its
   six keys never come near a wall. A test of the whole proves
   only the path it walks.

7. The head turns round into its own neck, and the game is over
   at once. The unit test says so, and names the claim:

   test-run: test.c:36: main: Assertion `g.dx == 1 && !g.over'
   failed.

   printf 'a\n' | ./snake ends with score 0 after one key.
```

## quiz
```quiz
q: A game loop has three steps in each round: input, update, draw. A programmer puts draw before update by mistake. What does the player see, and is the state of the game wrong?
a: The screen shows every move one key late, and the last move is never shown. The state is right: draw only reads it, so the order of drawing can spoil the picture and cannot change the game.
```

```quiz
q: In a C game, the function that draws the board takes a `const struct game *`, and the functions that apply the rules take a `struct game *`. What does that difference buy?
a: The compiler refuses any line in the drawing function that writes to the game, so drawing can never change what happens. All changes come from the rule functions, which print nothing and can therefore be called by a test with no screen.
```

```quiz
q: A Makefile's `test` target first runs a program of asserts on single functions, then pipes keys into the whole game and checks its last line. A wall check is off by one. Why might only the first of the two tests notice?
a: The unit test puts the snake beside the wall on purpose and checks that one rule. The integration test follows a single path of keys, and if that path never reaches a wall, it passes. A test of the whole proves only the path it walks.
```

```quiz
q: Why does a snake game that places its food by a fixed rule, with no random numbers, suit an automatic test better than one with random food?
a: With no chance and no clock, the same keys always produce the same game, so a test can state the final score in advance and compare. With random food the outcome differs from run to run, unless the seed of the random numbers is kept in the state and set by the test.
```

```quiz
q: In C, what does `assert(count == 3);` do when `count` is 4, and why does a `make test` that runs this program stop there?
a: It prints the file, the line number and the failed condition, and ends the program with a failure instead of exit code 0. make stops a recipe at the first command whose exit code is not 0, so the commands after it are not run.
```

```quiz
q: A program keeps the player's score in a struct that its rules update, and also in a separate variable that the drawing code adds to. What can go wrong, and what is the cure?
a: The two can drift apart: any line that changes one and forgets the other makes the screen show a score the game does not have. Keep each fact in one place, the struct, and let the drawing code read it from there.
```

## mistakes
- Moving the snake inside the code that reads the key. The rule can then be tested only by typing. Let input set a direction, and let one update function apply the rules.
- Printing from the update function. A test that calls it fills the screen, and the rules can no longer be used without a terminal. Update changes the struct, and draw prints.
- Keeping a second copy of a fact, such as a score in `main` beside the one in the struct. The copies drift apart. One struct holds everything.
- Only an integration test. It fails, and you search the whole program for the fault; or it passes, because its path never met the bug. Add a unit test for each rule.
- A test program that prints `FAIL` and returns 0. make reads only the exit code and goes on as if all were well. Let a failed test end the way `assert` does.

## recap
- A game is a loop of three steps in a fixed order: input, update, draw.
- The whole state lives in one struct; input and update write it, and draw only reads it.
- Because update needs no keys and no screen, a test can set up any situation in the struct, call one step and check the result.
- `make test` runs the fast, exact unit tests first and the test of the whole program after them, and stops at the first failure.
- A program that reads standard input can be played by a pipe, which is how a whole game becomes a test.

## next
Next: the duplicate finder, where the question is not whether the program is right but where its time goes, and you measure before you change anything.
