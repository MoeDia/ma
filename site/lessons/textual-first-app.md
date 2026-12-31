---
id: textual-first-app
title: A first Textual app
part: programming
order: 1130
minutes: 30
needs: [web-publish]
---
## idea
Every Python program you wrote for the terminal runs from its first line to its last, and it decides when you may type: at each `input()`. An app is the other way round. It shows a screen and waits, and you decide what comes next: this key, that key, in any order. A browser page already works like that, and you know its three parts: a tree of elements, a loop that hands events to your functions, and a stylesheet.

```term Textual
a Python library that runs apps of that kind in the terminal: it draws a screen of text in colour, reads the keys and the mouse, and calls your methods.
```

Textual has the same three parts, with the same shapes.

```term widget
one part of a Textual screen: a line of text, a button, an input, a footer. Widgets form a tree, as elements do in the DOM. The app is the root, a screen is its child, and your widgets are children of the screen.
```

You say which widgets there are in a method called `compose`. It is a generator: each `yield` hands one widget to Textual, which puts them on the screen in that order, top to bottom. Later, `self.query_one("#count")` finds a widget by a CSS selector, as `querySelector` does in a page.

```term message
an object that says something happened: a key was pressed, a button was clicked, the tree is ready. Messages wait in a queue. The app takes one at a time and calls the method whose name fits: `on_key` for a key, `on_mount` when the tree is ready.
```

```term binding
an entry in the class's `BINDINGS` list: a key, the name of an action, and a few words for the footer. `("s", "stamp", "Stamp the day")` makes the key `s` call the method `action_stamp`.
```

Nothing in your class is called by your own code. You write methods with the right names, and the loop inside `run()` calls them when their message comes up. Between messages the app waits and uses almost no processor time.

`run()` takes the terminal over. It switches to a second screen that the terminal keeps for such programs, reads the keys itself, and gives everything back when the app ends. `Ctrl+Q` ends a Textual app.

Textual is not part of Python. `uv run --with textual file.py` brings it for the run, as it did psycopg. The first run downloads it and needs the network once.

## example
The stamp counter of your home page, as a terminal app. Save it as `stamp_tui.py` in `~/code/python`:

```python
from textual.app import App
from textual.widgets import Footer, Static


class Stamp(App):
    BINDINGS = [("s", "stamp", "Stamp the day")]

    def compose(self):
        yield Static("Not stamped yet.", id="count")
        yield Footer()

    def on_mount(self):
        self.stamps = 0

    def action_stamp(self):
        self.stamps = self.stamps + 1
        self.query_one("#count").update(f"Stamps: {self.stamps}")


if __name__ == "__main__":
    Stamp().run()
```

Neovim may mark the two imports as unknown. Its checker looks at the Python of this PC, where Textual is not installed, and the app runs all the same.

```bash
cd ~/code/python
uv run --with textual stamp_tui.py
```

The terminal clears. Press `s` twice, and the screen reads as below. The empty lines between are left out, and the gap in the last line depends on the width of the window:

```output
Stamps: 2

 s Stamp the day                                ▏^p palette
```

Press `Ctrl+Q`. The app is gone and the lines that stood in the terminal before are back.

- `class Stamp(App)` inherits a whole app and adds four things to it.
- `compose` yields a `Static`, a widget that shows text, and a `Footer`, which lists the bindings by itself. It also lists `^p`, which is `Ctrl+P`: a palette of commands that every app has.
- `on_mount` runs once, when the widgets are in the tree. It gives the app a counter.
- `action_stamp` runs for each `s`. It changes the counter and then tells the widget its new text with `update`.

An app can also be run with no terminal at all, and driven by a program. Textual calls that program a pilot. It is how the outputs in these lessons are made, and how an app is tested.

```term async def
a function that can wait in the middle and let others run meanwhile. Calling it does not run it: `asyncio.run(main())` runs it, and inside one, `await` waits for another. They are the same two words as in JavaScript, with the same meaning.
```

Save this as `stamp_pilot.py` beside the app:

```python
import asyncio

from stamp_tui import Stamp


def show(widget, depth=0):
    print("  " * depth + type(widget).__name__, widget.id or "")
    for child in widget.children:
        show(child, depth + 1)


async def main():
    app = Stamp()
    async with app.run_test() as pilot:
        show(app)
        print(app.query_one("#count").content)
        await pilot.press("s", "s", "x", "s")
        print(app.query_one("#count").content)


asyncio.run(main())
```

`app.run_test()` starts the app without a screen, and `async with` is a `with` block whose start and end may wait. `pilot.press` sends keys and waits until the app has handled them. Predict the last line: four keys are pressed.

```bash
uv run --with textual stamp_pilot.py
```

```output
Stamp
  Screen _default
    Static count
    Footer
Not stamped yet.
Stamps: 3
```

The first four lines are the tree, printed by the recursive `show`: the app, the one screen every app gets, and your two widgets. Three stamps, not four: `x` has no binding, so its message found no method and was dropped. Importing `stamp_tui` did not start the app, because `run()` stands under `if __name__ == "__main__":`.

## deeper
What happens between your finger and the new text:

```picture
 terminal              inside run()                    your class
 --------              ------------                    ----------
 you press s   --->    bytes arrive
                       they become a message: Key s
                       the message joins the queue
                       the loop takes the next one
                       a binding for s?    yes   --->  action_stamp()
                                                         stamps = 1
                                                         update(...)
                       the Static is marked as
                       changed                   <---  returns
                       draw what changed
 new text      <---    write it to the terminal
                       wait for the next message
```

It is the event loop of a browser page: one queue, one message at a time, and a handler that must return before anything else can happen. A handler that sleeps for five seconds freezes the app for five seconds. Keys pressed meanwhile wait in the queue and are all handled afterwards.

The screen changes only after your method returns, and only where a widget said it changed. That is why the counter needs two steps. `self.stamps` is a plain attribute of an object. Setting it changes a number in memory, and nothing watches it. The widget is a node of the tree, and `update` both stores the new text and marks the node for drawing. It is the same pair as a variable and `textContent` in a page.

The tree does not exist while the class is being read, nor inside `compose` before the widgets are handed over. A query made too early finds nothing. `on_mount` is the first moment at which every widget of `compose` can be found, as a module script runs when the page's tree is complete.

While the app runs, the terminal is its canvas. Textual takes `print` away for that time, so a `print` in a handler shows nothing. To see a value, put it into a widget. An error in a handler ends the app: Textual gives the terminal back first and then prints the traceback in a frame, with the error's name on the last line.

The keys also come to Textual as they are. `Ctrl+C` does not end the app, as it would end a plain program. It arrives as a key like any other, and Textual answers it with a note that names `Ctrl+Q`.

## exercise
Write a tally: a number that keys move up and down.

1. In `~/code/python`, write `tally_tui.py`. The class `Tally` has three bindings: `u` for the action `up`, `d` for `down`, `r` for `reset`. `compose` yields a `Static("0", id="count")`, a `Static("no key yet", id="last")` and a `Footer`. `on_mount` sets `self.count = 0`. A method `show` puts `str(self.count)` into `#count`. The three actions change `self.count` and call `show`.
2. Run it with `uv run --with textual tally_tui.py`. Press `u`, `u`, `d`, then `Ctrl+Q`.
3. Predict first. Add a method `on_key(self, event)` that puts `f"last key: {event.key}"` into `#last`. When you press `u`, which runs: the action, `on_key`, or both?
4. Write `tally_pilot.py`: it presses `u`, `u`, `d`, `x`, `u` and prints the content of both Statics. Predict the two lines, then run it.
5. Predict the name Textual gives the space bar, `Enter`, and `Ctrl+A`. Make the pilot press `"space"`, `"enter"` and `"ctrl+a"`, one at a time, printing `#last` after each, or press them yourself in the running app.
6. Break it and predict. In `show`, change `"#count"` to `"#total"`. Run the app and press `u`. What happens to the app, and to the terminal? Put it back.

```hint
A binding and on_key are two different ways to hear of the same
key. For step 4: count only the keys that have a binding, and
ask which key was the last one pressed. For step 6: query_one
must find exactly one widget, and an error in a handler ends
the app.
```

```answer
tally_tui.py:

from textual.app import App
from textual.widgets import Footer, Static


class Tally(App):
    BINDINGS = [("u", "up", "Up"), ("d", "down", "Down"),
                ("r", "reset", "Reset")]

    def compose(self):
        yield Static("0", id="count")
        yield Static("no key yet", id="last")
        yield Footer()

    def on_mount(self):
        self.count = 0

    def show(self):
        self.query_one("#count").update(str(self.count))

    def action_up(self):
        self.count = self.count + 1
        self.show()

    def action_down(self):
        self.count = self.count - 1
        self.show()

    def action_reset(self):
        self.count = 0
        self.show()

    def on_key(self, event):
        self.query_one("#last").update(f"last key: {event.key}")


if __name__ == "__main__":
    Tally().run()

3. Both. The key is one message. on_key hears every key, and
   the binding then runs its action. After u, u, d the screen
   says 1 and "last key: d".

4. tally_pilot.py:

import asyncio

from tally_tui import Tally


async def main():
    app = Tally()
    async with app.run_test() as pilot:
        await pilot.press("u", "u", "d", "x", "u")
        print(app.query_one("#count").content)
        print(app.query_one("#last").content)


asyncio.run(main())

   It prints 2 and "last key: u". Up, up, down, up is 2. The x
   moved nothing, but on_key heard it: for a moment the second
   line said "last key: x".

5. space, enter and ctrl+a. A key that prints a letter has that
   letter as its name; the others have a word. In the app,
   Ctrl+A shows "last key: ctrl+a" and changes nothing else.

6. The app ends at the first u. The terminal comes back, and a
   framed traceback points at the line in show. Its last line:
   NoMatches: No nodes match '#total' on Screen(id='_default')
   Where a page's querySelector would give null, query_one
   raises an error, and an error in a handler ends the app.
```

## quiz
```quiz
q: In a Textual app, a method changes `self.stamps` from 2 to 3 and does nothing else. The screen still says "Stamps: 2". Why, and what is missing?
a: `self.stamps` is a plain attribute: setting it changes a number in memory, and nothing watches it. The screen is drawn from the tree of widgets, and only a widget that was told its new content is drawn again. The method must also call something like `self.query_one("#count").update(f"Stamps: {self.stamps}")`. It is the same as changing a variable in a web page without setting `textContent`.
```

```quiz
q: A handler in a Textual app calls `time.sleep(5)`. During those five seconds the user presses three keys. What do they see, and when are the keys handled?
a: Nothing changes for five seconds: the app is frozen. It has one loop that takes one message at a time, and the next message waits until the running handler returns. The three keys are in the queue. When the sleep ends, the screen is drawn and the three keys are handled one after another. A browser page behaves the same way while a function runs.
```

```quiz
q: In Textual, `compose` yields three widgets. Why can code in `on_mount` find them with `query_one`, while code that runs when the app object is made cannot?
a: The tree is built after the app has started: Textual calls `compose`, takes each yielded widget and puts it under the screen. Before that there is no screen and no widget to find. `on_mount` is called when the widgets are in the tree, so it is the first safe place for a query, as a module script in a page runs once the DOM is complete.
```

```quiz
q: A Textual app has the binding `("s", "stamp", "Stamp")` and also a method `on_key`. The user presses `x`, then `s`. Which methods run for each key?
a: For `x`: only `on_key`, since no binding names that key. For `s`: `on_key`, and `action_stamp` through the binding. A key press is one message; `on_key` hears every key, and a binding adds an action for one key. A key with neither is dropped without an error.
```

```quiz
q: You add `print(self.count)` to a handler of a Textual app to see a value. Nothing appears while the app runs in the terminal. Why, and how do you see the value?
a: While it runs, the app owns the terminal: the whole window is its picture, drawn by Textual, and Textual takes `print` away so stray text cannot spoil the picture. Put the value into a widget, for example a Static that you update, or check it from a test that drives the app with `run_test()`.
```

## mistakes
- Leaving out `self` in `def compose(self):`. The app stops with "compose() takes 0 positional arguments but 1 was given". Every method starts with `self`.
- Writing `return` where `yield` belongs in `compose`. With a `yield` further down, the generator ends at the `return` and the screen stays empty. With none, the app stops with "'Static' object is not iterable". Use one `yield` for each widget.
- Running the file with plain `python3`. It stops with "No module named 'textual'". Run it with `uv run --with textual`.
- Changing an attribute and expecting the screen to follow. Tell the widget: `update` for a Static.
- Pressing `Ctrl+C` again and again, or closing the window, to get out. The app only shows a note. `Ctrl+Q` ends it and gives the terminal back clean.

## recap
- A Textual app is a tree of widgets and a loop: messages wait in a queue, and the loop calls your methods one at a time.
- `compose` yields the widgets; `on_mount` is the first place where they can be found with `query_one`.
- A binding ties a key to an `action_` method; `on_key` hears every key.
- The screen follows the widgets, not your variables: change a widget to change the screen.
- `run_test()` runs an app without a terminal, and its pilot presses the keys.

## next
Next, the third part: a stylesheet for the widgets in the desktop's colours, messages that climb the tree, and values the screen follows by itself.
