---
id: ratatui-first-app
title: A first ratatui app
part: programming
order: 1440
minutes: 35
needs: [rust-small-tool]
---
## idea
The snake game had a loop of input, update and draw around one struct, and two limits. You had to press Enter after every key, and each board was printed under the last one. Both limits come from the way a terminal normally works: it collects a line before it hands anything to the program, and it treats output as lines that scroll. The problem of this lesson is a program that owns the whole window: every key arrives at once, and the picture is drawn in place.

The terminal can do both. It has two switches and a small language.

```term raw mode
a state of the terminal in which every key goes to the program at once, with no waiting for Enter, and typed letters are not shown by the terminal itself.
```

```term alternate screen
a second, empty screen that a terminal can switch to. A full-window program draws there. When it leaves, the terminal switches back, and the prompt and the old lines are as they were.
```

The language is the one the colour codes of the lesson on headers belong to: a few bytes that start with the escape character mean "go to row 2, column 8" or "switch to the other screen" in place of letters to show.

Nobody writes those bytes by hand.

```term ratatui
a Rust crate for terminal interfaces. Your code describes the whole screen as a frame, and ratatui works out which bytes to send.
```

```term frame
one complete picture of the screen: a grid of cells, each holding one character and its colours. Rows and columns are counted from the top left.
```

With ratatui you draw the whole frame on every round of the loop, from the state, as `game_draw` did. That sounds wasteful, and it is not: ratatui keeps the last frame, compares the new one with it cell by cell, and sends only the cells that changed.

`ratatui::run` does the switching. It turns on raw mode and the alternate screen, runs your loop, and turns both off again, also when the loop ends with an error.

Compare Textual, from the Python lessons. There you describe widgets once and Textual keeps them and calls you back. Here nothing is kept for you: the loop is yours, and the screen is whatever your draw function says this round.

## example
The comparing step, with no crate at all. Two frames are built from a number, and the program lists the cells that differ. Three iterator methods are used: `chars()` walks the characters of a text, `zip` walks two iterators side by side and gives pairs, and `enumerate()` numbers what passes, from 0.

```bash
cd ~/code/rust
cargo new cells
cd cells
nvim src/main.rs
```

```rust
fn frame(count: u32) -> Vec<String> {
    vec![
        String::from("+----------+"),
        format!("|count {count:<4}|"),
        String::from("+----------+"),
    ]
}

fn main() {
    let old = frame(9);
    let new = frame(10);
    for row in &new {
        println!("{row}");
    }
    let mut sent = 0;
    for (y, (a, b)) in old.iter().zip(&new).enumerate() {
        for (x, (c, d)) in a.chars().zip(b.chars()).enumerate() {
            if c != d {
                println!("row {} column {}: {d:?}", y + 1, x + 1);
                sent += 1;
            }
        }
    }
    println!("{sent} cells sent of {}", new.len() * new[0].len());
}
```

`{count:<4}` puts the number to the left in a field four wide, so every row has twelve characters. Predict how many cells differ between the frame for 9 and the frame for 10, then run it:

```bash
cargo run -q
```

```output
+----------+
|count 10  |
+----------+
row 2 column 8: '1'
row 2 column 9: '0'
2 cells sent of 36
```

The frame has 36 cells and two of them changed: where `9` stood there is now `1`, and the space after it became `0`. A terminal that already shows the old frame needs only those two. That is the whole trick, and it is why drawing everything on every round costs so little.

Now the case that surprises. Change `frame(10)` to `frame(9)`, so that both frames are equal, and predict the last line.

```output
0 cells sent of 36
```

Drawing a frame that equals the last one sends nothing. So the loop may draw as often as it likes. What reaches the terminal is decided by what changed in the state.

## deeper
Here is what the app of the exercise really sent, recorded on this PC by running it under `script`, which keeps every byte a program writes to its terminal. The window was 6 rows by 30 columns. `ESC` stands for the escape character, byte 27.

```picture
 the program starts     ESC [ ? 1 0 4 9 h    switch to the other screen
                        ESC [ 1 ; 1 H ...    go to row 1, column 1, and
                                             draw every cell once
 the key + is pressed   ESC [ 2 ; 8 H 1      go to row 2, column 8,
                                             write "1"
 the key + is pressed   ESC [ 2 ; 8 H 2      the same cell again
 the key q is pressed   ESC [ ? 1 0 4 9 l    back to the first screen
```

The first frame cost a few hundred bytes. Each key press after it cost a handful: one move and one character, with a few bytes around them that reset the colours. The border, the title and the word `count` were never sent again, though the draw function describes them on every round.

Raw mode explains the keys. The lesson on the snake said that a terminal hands over input line by line. That is the work of the kernel's terminal code: it collects what you type, lets you correct it, shows it, and passes the line on at Enter. Raw mode turns all of that off. The price is that the terminal's own services are gone too: `Ctrl+C` arrives as an ordinary key and stops nothing. A raw-mode program must offer its own way out, and it must switch the mode back before it ends, or the shell is left with a terminal that shows nothing you type.

That is the reason to let `ratatui::run` do it. It also arranges that a panic switches the terminal back first, so the panic message appears on the normal screen and the prompt works.

The shape of the program is the snake's. `event::read()` waits for the next event and is the input step. A function that changes the struct is the update. A function that takes `&App` and fills the frame is the draw: a shared borrow, which the compiler will not let it write through, as `const` did in C.

Where the simple story ends. `event::read()` blocks until something happens, so this app does nothing between keys. A game that moves by itself asks `event::poll` with a time limit first and updates when the time runs out. And events are more than keys: a changed window size is one, and ratatui then draws the whole frame afresh.

## exercise
Build a counter: a box with a number in it, `+` adds one, `q` leaves.

```bash
cd ~/code/rust
cargo new tui
cd tui
cargo add ratatui
```

`cargo add` writes the crate into `Cargo.toml`. It needs the internet once, and the first build compiles well over a hundred crates that ratatui stands on. Build `src/main.rs` in four pieces, and run `cargo check` after each.

1. The state. A struct `App` with a `count: u32` and an `over: bool`.
2. Update. `fn update(app: &mut App, key: KeyCode)` with a `match`: `KeyCode::Char('+')` adds one, `KeyCode::Char('q')` sets `over`, and `_` does nothing. `KeyCode` comes from `ratatui::crossterm::event`.
3. Draw. `fn draw(app: &App, frame: &mut Frame)` builds the text `count 0` with `format!`, makes a `Paragraph` of it inside `Block::bordered()` with a title that names the keys, and hands it to `frame.render_widget` with `frame.area()`, the whole window. `Frame` comes from `ratatui`, the two widgets from `ratatui::widgets`.
4. The loop. `main` returns `std::io::Result<()>`, so that `?` can pass a failure of the terminal up and out of the program. It makes the `App` and gives `ratatui::run` a closure that takes `terminal`. Inside: while the app is not over, call `terminal.draw` with a closure that calls your `draw`, then read an event. If it is `Event::Key(key)` and `key.is_press()`, call `update` with `key.code`. After the loop the closure ends with `Ok(())`.
5. Predict before you run it: your terminal shows the lines of `cargo add` and `cargo check`. Where are they while the app runs, and after `q`? Then `cargo run`, press `+` a few times, and `q`.
6. Predict, then change one thing. Add a key `-` that subtracts one, with `app.count -= 1`. Run it and press `-` first. What happens to the app, and in what state is the terminal afterwards?
7. Cure it with `app.count.saturating_sub(1)`, which stops at 0 where the plain subtraction would go below it.
8. In thought: the draw function runs once for every key. You hold `x`, a key the app ignores, and it repeats thirty times a second. How many bytes does the terminal receive for each repeat?

```hint
The imports are
use ratatui::crossterm::event::{self, Event, KeyCode};
use ratatui::widgets::{Block, Paragraph};
use ratatui::Frame;
and event::read()? gives the next event. if let Event::Key(key)
= ... picks out the key events. The draw closure is
|frame| draw(&app, frame). For step 6, remember what a u32
cannot hold and what the debug build does then.
```

```answer
src/main.rs, after step 7:

   use ratatui::crossterm::event::{self, Event, KeyCode};
   use ratatui::widgets::{Block, Paragraph};
   use ratatui::Frame;

   struct App {
       count: u32,
       over: bool,
   }

   fn update(app: &mut App, key: KeyCode) {
       match key {
           KeyCode::Char('+') => app.count += 1,
           KeyCode::Char('-') => app.count = app.count.saturating_sub(1),
           KeyCode::Char('q') => app.over = true,
           _ => {}
       }
   }

   fn draw(app: &App, frame: &mut Frame) {
       let text = format!("count {}", app.count);
       let block = Block::bordered().title("+ adds one, q leaves");
       frame.render_widget(Paragraph::new(text).block(block), frame.area());
   }

   fn main() -> std::io::Result<()> {
       let mut app = App {
           count: 0,
           over: false,
       };
       ratatui::run(|terminal| {
           while !app.over {
               terminal.draw(|frame| draw(&app, frame))?;
               if let Event::Key(key) = event::read()? {
                   if key.is_press() {
                       update(&mut app, key.code);
                   }
               }
           }
           Ok(())
       })
   }

5. The window is cleared and shows a box as large as the
   terminal, with the title in its top line and count 0 inside.
   Each + changes the number. After q, the lines of cargo add
   and cargo check are back exactly as they were, with a fresh
   prompt under them. The app drew on the alternate screen, and
   the first screen was never touched.

6. The app ends at once, and the normal screen shows:

   thread 'main' (12071) panicked at src/main.rs:13:31:
   attempt to subtract with overflow

   The number in brackets differs on every run.

   A u32 cannot hold a number below 0, and the debug build
   panics, as it did for an addition in the lesson on variables.
   The terminal is in good order: the message is on the normal
   screen and the prompt shows what you type, because
   ratatui::run arranged for a panic to switch back first. The
   exit code is 101.

7. KeyCode::Char('-') => app.count = app.count.saturating_sub(1),

8. None. update changes nothing for x, so the new frame equals
   the last one, and no cell is sent. The draw function still
   runs thirty times a second, which costs a little processor
   time and no output.
```

## quiz
```quiz
q: A terminal program built with ratatui describes its whole screen again on every round of its loop. Why does the terminal not receive the whole screen every time?
a: ratatui keeps the last frame and compares the new one with it cell by cell. It sends only the cells that differ, each with a short code that moves the cursor there. A round in which nothing changed sends nothing.
```

```quiz
q: What does raw mode change about the way a terminal hands keys to a program, and what service of the terminal is lost with it?
a: Every key goes to the program at once, with no waiting for Enter and no echo. The terminal's own handling is off too, so keys such as Ctrl+C arrive as ordinary keys and stop nothing: the program must offer its own way out.
```

```quiz
q: You leave a full-window terminal program, and the lines that were on the screen before you started it are back unchanged. How is that possible when the program drew over the whole window?
a: It drew on the alternate screen, a second screen the terminal switches to on request. On leaving, the program asks the terminal to switch back, and the first screen was never drawn on.
```

```quiz
q: A Rust terminal app has a function `draw(app: &App, frame: &mut Frame)` and a function `update(app: &mut App, key: KeyCode)`. What do the two kinds of borrow guarantee about the program?
a: `draw` has a shared borrow of the state, so the compiler refuses any line in it that changes the app: drawing cannot alter what happens. Only `update` can write the state. Each fact lives in one struct with one function that changes it.
```

```quiz
q: A program switches the terminal to raw mode and then crashes without switching back. What does the user find at the shell prompt, and how does a ratatui app avoid it?
a: The terminal is still raw: typed letters are not shown and the line handling is off. `ratatui::run` switches the terminal back when the loop ends, with or without an error, and arranges that a panic restores it before the message is printed.
```

```quiz
q: A ratatui app waits for keys with `event::read()`. Why can it not move a snake forward twice a second while the player presses nothing, and what would it need?
a: `event::read()` blocks until an event arrives, so between keys the loop stands still. A game that moves by itself must first ask whether an event is there, with a time limit, and run its update when the time is up.
```

## mistakes
- Keeping a second copy of the state for the screen, such as a text that is edited when a key comes. It drifts away from the truth. Build the frame from the struct on every round.
- Changing the state inside the draw function. The picture then depends on how often it was drawn. Take `&App` in draw and `&mut App` in update only.
- No way out of the loop. In raw mode `Ctrl+C` is an ordinary key, so only closing the window ends the app. Give one key the job of leaving.
- Leaving out the `?` after `terminal.draw` or `event::read`. rustc warns of an unused `Result`, and a failure of the terminal goes unseen. Pass it up with `?`.
- Writing `use ratatui` in a project without `cargo add ratatui`. rustc cannot find the crate. Add it first, in the project's folder.

## recap
- A terminal is a grid of cells that a program changes by sending short codes; raw mode gives it every key at once, and the alternate screen gives it a window of its own.
- With ratatui you draw the whole frame from the state on every round, and only the cells that changed are sent.
- The program is the game loop again: read an event, update one struct, draw from it.
- `ratatui::run` switches the terminal on entry and back on exit, also after an error or a panic.
- A loop that waits for keys does nothing between them; movement without keys needs a wait with a time limit.

## next
Next begins the part on working with an agent, with what a language model is: a program that predicts the next piece of a text.
