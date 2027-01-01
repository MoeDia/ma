---
id: textual-widgets
title: Textual widgets in the desktop's colours
part: programming
order: 1140
minutes: 30
needs: [textual-first-app]
---
## idea
Your first app had two of the three parts of a page: a tree and a loop. It looked the way Textual chose, on a dark grey ground, and its screen followed the counter only because every action remembered to call `update`. This lesson adds the third part, a stylesheet, and removes the remembering.

```term Textual CSS
rules in a string named `CSS` inside the app's class. A rule is a selector and declarations in braces, as on the web. A widget is picked by the name of its class (`Button`), by `#id`, by `.class`, and by a state such as `:focus`.
```

The cascade works as you know it. Every widget brings rules of its own, as a browser has a stylesheet of its own, and your rules win over them. `color` is inherited down the tree; a background is not. Two things differ from the web. Sizes count character cells, not pixels: `width: 16` is sixteen letters. And Textual reads strictly: a property it does not know stops the app with the line marked, where a browser would skip it.

The desktop of this PC uses few colours, and an app that uses the same ones looks at home: the ground `#000000`, text `#cccccc`, quiet text `#8f8f8f`, an accent that means "here" (it follows the wallpaper; this app uses Void's green, `#62b086`), and a red `#f58e84` that means wrong.

```term focus
the one widget that gets the keys. `Tab` moves it to the next widget that can take keys, in the order of the tree, and `:focus` picks the widget that has it.
```

Widgets that do something tell you with messages of their own. A `Button` that is pressed sends `Button.Pressed`, and an `Input` in which you press `Enter` sends `Input.Submitted`. The handler's name is built from both words: `on_button_pressed`, `on_input_submitted`. Such a message starts at its widget and climbs the tree, parent by parent, to the app. So one method on the app hears every button, and `event.button` says which one it was.

```term reactive
an attribute made in the class with `reactive(0)`. When code assigns it a value that differs from the old one, Textual calls the method `watch_` plus the attribute's name, with the new value.
```

With a reactive value the screen follows the data by itself. The actions change the value, and one watcher puts it on the screen.

## example
The stamp counter again, with two buttons. Save it as `stamp2_tui.py` in `~/code/python`:

```python
from textual.app import App
from textual.reactive import reactive
from textual.widgets import Button, Static


class Stamp(App):
    CSS = """
    Screen { background: #000000; color: #cccccc; }
    Button { background: #000000; color: #cccccc; border: none; }
    Button:focus { color: #62b086; }
    #count { color: #8f8f8f; }
    """

    stamps = reactive(0)

    def compose(self):
        yield Button("Stamp the day", id="stamp")
        yield Button("Start again", id="again")
        yield Static(id="count")

    def on_button_pressed(self, event):
        if event.button.id == "stamp":
            self.stamps = self.stamps + 1
        else:
            self.stamps = 0

    def watch_stamps(self, stamps):
        self.query_one("#count").update(f"Stamps: {stamps}")


if __name__ == "__main__":
    Stamp().run()
```

Run it with `uv run --with textual stamp2_tui.py`. The first button has the keys and is green. Press `Enter`:

```output
 Stamp the day
  Start again
Stamps: 1
```

`Tab` moves the green to the second button, and `Enter` there sets the count to 0. Leave with `Ctrl+Q`.

- `Screen` is the widget under the app that holds all others, so its background is the ground of the whole window.
- `Button` picks both buttons. `Button:focus` picks the one that has the keys, and being later and more specific, its colour wins.
- Neither button has a handler of its own. `on_button_pressed` belongs to the app, and both messages climb to it.
- No line calls `watch_stamps`. The two assignments to `self.stamps` do, through `reactive`. It also ran once at the start, which is where `Stamps: 0` came from.

A pilot checks what a hand would do. Save it as `stamp2_pilot.py`, and predict the three counts and which button ends green:

```python
import asyncio

from stamp2_tui import Stamp


async def main():
    app = Stamp()
    async with app.run_test() as pilot:
        count = app.query_one("#count")
        print(count.content)
        await pilot.press("enter")
        await pilot.pause(0.5)
        await pilot.press("enter")
        print(count.content)
        await pilot.press("tab", "enter")
        print(count.content)
        for button in app.query("Button"):
            print(button.id, button.rich_style.color.name)


asyncio.run(main())
```

```output
Stamps: 0
Stamps: 2
Stamps: 0
stamp #cccccc
again #62b086
```

`app.query` gives every widget that matches, as `querySelectorAll` does, and `rich_style` is the style a widget is drawn with at this moment. The pause is there for a reason. A button shows for a moment that it was pressed, and it takes no second `Enter` during that moment. Without the half second the pilot is faster than any hand, and the second press is lost.

## deeper
The two paths of one press, up the tree and back to the screen:

```picture
 App  Stamp       on_button_pressed(event)      3. heard here
  |                 self.stamps = 1             4. an assignment
  |                 reactive: 0 is not 1,
  |                 so call watch_stamps(1)     5. the watcher
 Screen                                         2. no handler here
  |
  +-- Button #stamp   Enter: Button.Pressed     1. starts here
  +-- Button #again
  +-- Static #count   update("Stamps: 1")       6. marked, drawn
```

The climb is the bubbling you met in the DOM: an event starts at the element and visits each parent. It is why one listener on a parent serves many children. A handler anywhere on the path may call `event.stop()` to end the climb. A key press takes the same road. It starts at the widget with the focus, which is how an `Input` takes your letters and no binding of the app ever sees them.

`reactive` works through an idea from the lesson on special methods: Python can turn a piece of syntax into a call. `a == b` becomes a call of `__eq__`. In the same way, `self.stamps = 1` on a reactive attribute becomes a call into Textual. That call compares the old value with the new one. If they are equal, nothing more happens. If they differ, it stores the new one and calls the watcher.

Two cases follow from that rule. Assigning the value that is already there calls no watcher. And changing a list in place is no assignment at all: `self.notes.append("tea")` asks the list to change itself, the attribute still names the same list, and Textual is never told. The name and the object are two things, as in the lesson on names. To be seen, bind the name to a new list: `self.notes = self.notes + ["tea"]`.

Why do your rules beat Textual's own even where its selector is more specific? Its rule for a button is written for `Button` with a class added, which outranks your plain `Button`. The cascade compares where a rule comes from before it compares selectors: the app's stylesheet first, a widget's own rules after. A browser does the same with its own stylesheet and yours.

Inheritance has the same limit as on the web. A value comes down from the parent only where no rule sets one. `Static` sets no colour, so it takes the screen's. `Input` sets its own, so the screen's `color` never reaches the text you type.

## exercise
Write `notes_tui.py` in `~/code/python`: you type a note, `Enter` or a button keeps it, and the notes are listed below.

1. Write the class `Notes` without any CSS. Give it `notes = reactive(list)`: for a list, `reactive` takes the function that makes one, so every app starts with its own empty list. `compose` yields `Input(placeholder="a note")`, `Button("Keep")`, `Static(id="count")` and `Static(id="notes")`. A method `keep` takes the Input with `self.query_one(Input)`. If its `value` is not empty, it assigns `self.notes + [box.value]` to `self.notes` and sets the Input's `value` to `""`. `on_input_submitted` and `on_button_pressed` both call `keep`. `watch_notes(self, notes)` puts `f"{len(notes)} kept"` into `#count` and the notes, joined with `"\n"`, into `#notes`.
2. Run it. Type `tea`, press `Enter`, type `rice`, press `Tab` and `Enter`. Look at Textual's own colours, then leave.
3. Predict first: the rule `Screen { background: #000000; color: #cccccc; }` is added. Which of the four widgets draw their text in `#cccccc` now? Add a `CSS` string with that rule and with these: the Input on a black ground with `border: tall #8f8f8f`; the focused Input with a green border; the Button black with `#cccccc` letters and no border; the focused Button with green letters; `#count` in the quiet grey.
4. Write `notes_pilot.py`. It prints the type of `app.focused`, presses `t`, `e`, `a`, `enter`, then `r`, `i`, `c`, `e`, `tab`, prints the type of `app.focused` again, presses `enter`, and prints both Statics. Then it prints, for each widget in `app.screen.children`, the type and `widget.rich_style.color.name`. Predict every line.
5. Change one thing and predict. In `keep`, write `self.notes.append(box.value)` in place of the assignment. What does the pilot print for `#count`? Put the assignment back.
6. Predict, then try each alone and undo it: `colour` for `color` in one rule; `button` for `Button`; a rule for `#total`, an id that no widget has.

```hint
For step 3: color is inherited only by widgets whose own rules
set none, and an Input has a colour of its own. For step 5: the
watcher runs when the attribute is assigned a different value.
Does append assign anything? For step 6, remember which of the
three a browser would let pass.
```

```answer
notes_tui.py:

from textual.app import App
from textual.reactive import reactive
from textual.widgets import Button, Input, Static


class Notes(App):
    CSS = """
    Screen { background: #000000; color: #cccccc; }
    Input { background: #000000; color: #cccccc; border: tall #8f8f8f; }
    Input:focus { border: tall #62b086; }
    Button { background: #000000; color: #cccccc; border: none; }
    Button:focus { color: #62b086; }
    #count { color: #8f8f8f; }
    """

    notes = reactive(list)

    def compose(self):
        yield Input(placeholder="a note")
        yield Button("Keep")
        yield Static(id="count")
        yield Static(id="notes")

    def keep(self):
        box = self.query_one(Input)
        if box.value:
            self.notes = self.notes + [box.value]
            box.value = ""

    def on_input_submitted(self, event):
        self.keep()

    def on_button_pressed(self, event):
        self.keep()

    def watch_notes(self, notes):
        self.query_one("#count").update(f"{len(notes)} kept")
        self.query_one("#notes").update("\n".join(notes))


if __name__ == "__main__":
    Notes().run()

3. Only the two Statics. They set no colour and inherit the
   screen's. The Input and the Button have colours from their
   own rules and stay at #e0e0e0 until a rule of yours names
   them. That is why the Input rule above sets color too.

4. notes_pilot.py:

import asyncio

from notes_tui import Notes


async def main():
    app = Notes()
    async with app.run_test() as pilot:
        print(type(app.focused).__name__)
        await pilot.press("t", "e", "a", "enter")
        await pilot.press("r", "i", "c", "e", "tab")
        print(type(app.focused).__name__)
        await pilot.press("enter")
        print(app.query_one("#count").content)
        print(app.query_one("#notes").content)
        for widget in app.screen.children:
            print(type(widget).__name__, widget.rich_style.color.name)


asyncio.run(main())

   It prints:
   Input
   Button
   2 kept
   tea
   rice
   Input #cccccc
   Button #62b086
   Static #8f8f8f
   Static #cccccc

   The first widget that can take keys has the focus at the
   start. Tab moved it to the button, so the last Enter was a
   Button.Pressed, and the button is the green one at the end.

5. "0 kept", and an empty list on the screen, though app.notes
   holds both notes. append changed the list in place. Nothing
   was assigned, so the watcher never ran after the start.

6. colour: the app does not start. Textual shows the CSS with
   the line marked and "CSS parsing failed". A browser would
   skip the line.
   button: the same kind of stop, with "Expected selector or
   end of file". The names of widgets start with a capital.
   #total: no error. The rule matches nothing, as on the web.
```

## quiz
```quiz
q: A Textual app has `count = reactive(0)` and a method `watch_count`. One handler runs `self.count = self.count + 1`, another runs `self.count = self.count`. For which of them is `watch_count` called, and why?
a: Only for the first. An assignment to a reactive attribute is turned into a call that compares the old value with the new one, and the watcher is called only when they differ. Adding 1 gives a different value. Assigning the value that is already there changes nothing, so nothing is called.
```

```quiz
q: In a Textual app, `notes = reactive(list)` has a watcher that redraws a list on the screen. A handler runs `self.notes.append("tea")`, and the screen does not change. Why, and what is the repair?
a: The watcher runs when the attribute is assigned a different value. `append` assigns nothing: it asks the list object to change itself, and the attribute still names the same list, so Textual is never told. Bind the name to a new list, `self.notes = self.notes + ["tea"]`, and the watcher runs.
```

```quiz
q: A Textual screen holds five buttons, and the app class has one method `on_button_pressed`. None of the buttons has a handler. How does that one method hear all five, and how does it know which was pressed?
a: A `Button.Pressed` message starts at the button and climbs the tree, parent by parent, to the app, and any widget on the way with a handler of that name is called. The app is above every button, so its method hears all of them. The message carries its sender: `event.button`, and `event.button.id` tells them apart. It is the same bubbling as in the DOM, where one listener on a parent serves many children.
```

```quiz
q: A Textual app's stylesheet says `Screen { color: #cccccc; }`. The text of a `Static` turns to that colour, but the text typed into an `Input` does not. What rule explains the difference?
a: Inheritance fills in a value only where no rule sets one for the widget. `Static` has no colour of its own, so it takes its parent's. `Input` brings a rule of its own that sets a colour, and a rule that names the widget beats an inherited value. A rule for `Input` in the app's stylesheet changes it. The web works the same way.
```

```quiz
q: Textual's own rule for a button has a more specific selector than the `Button { background: #000000; }` in your app's `CSS`. Yours still wins. Why?
a: The cascade looks at where a rule comes from before it compares selectors. Rules in the app's stylesheet come before the rules a widget brings for itself, whatever their selectors. Specificity only decides between rules of the same origin. A browser treats its own stylesheet and a page's stylesheet the same way.
```

## mistakes
- Changing a reactive list or dictionary in place, with `append` or `d[key] = value`. The screen does not follow, because nothing was assigned. Assign a new list or dictionary.
- Writing `button` for `Button` in the CSS. The app stops with "Expected selector or end of file". A widget is picked by the name of its class, capital and all.
- A colour without its `#`, or a property Textual does not know. The app does not start, and the line is marked. Read the marked line: unlike a browser, Textual skips nothing.
- Setting `color` on `Screen` and expecting every widget to take it. Widgets with a colour in their own rules keep it. Name them in a rule.
- Pressing a button twice in a pilot with no pause. The second press falls into the moment in which the button shows that it was pressed, and is ignored. Pause half a second between them.

## recap
- An app's `CSS` string is a stylesheet: selectors by widget name, `#id`, `.class` and `:focus`, with the cascade and inheritance of the web.
- Your rules always beat a widget's own; sizes are character cells; unknown properties are errors.
- A widget's message climbs the tree to the app, so one `on_button_pressed` hears every button, and `event.button` names the sender.
- A reactive attribute calls its `watch_` method when it is assigned a different value; a change in place is not an assignment.
- `Tab` moves the focus in the order of the tree, and `:focus` styles the widget that has it.

## next
Next, a project puts these parts to work: a tool that checks your published folder, with tests, and a Textual screen for its findings.
