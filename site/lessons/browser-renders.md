---
id: browser-renders
title: From text to pixels: how the browser draws a page
part: programming
order: 1052
minutes: 26
needs: [css-container-has]
---
## idea
You know the two halves of a page. The HTML text becomes a tree, the DOM. The CSS becomes rules, and the browser matches them against the tree. What lies between those and the picture has been one phrase so far: "then it draws". The problem: a page stays empty for a second, or its text jumps while it loads, or it stops answering, and "then it draws" explains none of it. The steps do.

There are four, always in this order.

```term parser
the part of the browser that reads text and builds a tree from it. The HTML parser works from the top of the file down, and adds each element to the DOM as soon as it has read its opening tag.
```

```term computed value
the one value an element ends up with for a property, after the cascade and inheriting are worked out. Every element has a computed value for every property.
```

```term layout
working out the size and the place of every box, in pixels, from the tree and the computed values. The place of a box depends on the boxes before it and around it.
```

```term paint
filling in the pixels of each box: its background, its border, its letters, its picture.
```

So: parse the text into the tree, work out the values, lay out the boxes, paint. When something changes later, the browser does not start again. It repeats the steps the change touches, from the first one touched to the last.

```term reflow
layout done again, because a size or a place changed. A new font size moves everything below it. A new colour moves nothing and needs only paint.
```

A page can also hold a program.

```term script
a program inside a page, written in JavaScript, the language of the next lesson. It stands in a `<script>` element, or in a file that the element names with `src`.
```

A script can read the tree and change it. So the parser treats it unlike everything else. When it meets a `<script>`, it stops building, fetches the file if one is named, runs the program to its end, and only then reads on. A script sees the tree as far as it is built, and everything below the script waits.

## example
In `~/code/web`, save this page as `when.html`. It holds the same line of program three times. Read the line as: count every element that is in the tree now, and print the number. `document` is the tree, the selector `*` picks every element, and `console.log` prints.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>When</title>
  <script>
    console.log("head", document.querySelectorAll("*").length);
  </script>
</head>
<body>
  <h1>When does a script run?</h1>
  <script>
    console.log("middle", document.querySelectorAll("*").length);
  </script>
  <p>First paragraph.</p>
  <p>Last paragraph.</p>
  <script>
    console.log("end", document.querySelectorAll("*").length);
  </script>
</body>
</html>
```

The whole tree has eleven elements. Predict the three numbers. Then run `firefox when.html` and press `Ctrl+Shift+K`: the Web Console opens and shows what the page printed.

```output
head 5
middle 8
end 11
```

One file, three moments. The first script ran when the tree held `html`, `head`, `meta`, `title` and the script itself. The body did not exist yet. The second ran after `body`, `h1` and itself were added. Only the last one saw everything.

Now look at the other steps through the Inspector. Open your `index.html` in Firefox, press `Ctrl+Shift+C` and click the title, My site. The tree on the left is the result of step one. The rules beside it are the ones that matched. Your `h1` rule says `font-size: clamp(1.75rem, 1.25rem + 1.5vw, 2.25rem)`. Click the tab Computed: it lists the result of step two, and there the size is plain `36px` in a wide window. Click the tab Layout and find Box Model: the result of step three, the box in pixels, about 130 wide and 43 high at that size.

Now the case that surprises: a script that arrives late. In `~/code/python`, write `late.py`. It is `tiny.py` with a nap: it reads a request, prints its first line, sleeps three seconds, and answers with an empty file.

```python
import socket
import time

door = socket.create_server(("127.0.0.1", 8001))
while True:
    talk, caller = door.accept()
    reader = talk.makefile("rb")
    first = reader.readline().decode()
    while reader.readline() not in (b"\r\n", b""):
        pass
    print(first, end="")
    time.sleep(3)
    kind = "text/css" if ".css" in first else "text/javascript"
    head = "HTTP/1.0 200 OK\r\n"
    head += f"Content-Type: {kind}\r\n"
    head += "Content-Length: 0\r\n\r\n"
    talk.sendall(head.encode())
    talk.close()
```

Run `python3 late.py` and leave it running. In `~/code/web`, save `late.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Late</title>
</head>
<body>
  <h1>Late</h1>
  <p>First paragraph.</p>
  <script src="http://127.0.0.1:8001/late.js"></script>
  <p>Last paragraph.</p>
</body>
</html>
```

Predict what the window shows during the three seconds, then run `firefox late.html`. The heading and the first paragraph are there at once. The last paragraph appears three seconds later. The parser stopped at the script and waited for the file. What it had built went through values, layout and paint. The last paragraph was still text that nobody had read.

## deeper
The steps, and how far back each kind of change reaches:

```picture
 HTML text --parse--> DOM tree --+
                                 +--> values --> layout --> paint
 CSS text ---parse--> rules -----+

 what changes                   what is done again
 a new element in the tree      values, layout, paint
 a font size, a width           values, layout, paint
 a colour, an underline         values, paint
 rotate, opacity                values; the painted box is turned
```

The last row is why the seal of your site turns smoothly. For a few properties the browser keeps the painted box as a picture of its own and turns or fades that picture. Nothing is laid out and nothing is painted again, so no other box moves.

Three kinds of file hold up three different things. A script holds up the parser, as you saw. A stylesheet does not: the parser reads on and the tree is whole in a moment, but the browser paints nothing until the rules have arrived, because a page drawn without them would be drawn twice. A picture holds up nothing. The page is painted without it, and when it arrives its box gets its size and everything below moves down: a reflow, which `width` and `height` in the tag prevent. Measured on this PC with a server that holds one file back for two seconds, the first paint came after 0.02 seconds for a late picture and after 2.03 seconds for a late stylesheet.

All four steps and every script of a page run in one thread, the line of execution you met with Python's threads. A page has one. While a script runs, nothing is parsed, laid out or painted, and no click is answered. Waiting for a file is different: the thread is free then, so the top of `late.html` could be painted.

`<script defer src="...">` changes the order: the parser fetches the file while it builds and runs it when the tree is whole.

Not everything in the tree gets a box. `head` and its children have none, and neither has an element with `display: none`. And the tree is not the file: `Ctrl+U` shows the text that arrived, the Inspector shows the tree as it is now, after every repair and every script.

Where the simple story ends: the browser does not run the steps after each small change. It collects the changes a script makes and does values, layout and paint once, before the screen's next picture.

## exercise
Work in `~/code/web`, with `late.py` running in `~/code/python`.

1. In `when.html`, move the middle script down, between the two paragraphs. Predict its number, then reload and read the console.
2. In `late.html`, write `defer` into the tag: `<script defer src=...>`. Predict what the window shows during the three seconds. Reload.
3. Change one thing and predict. Delete the script line from `late.html`, and put `<link rel="stylesheet" href="http://127.0.0.1:8001/late.css">` under the title. What shows during the three seconds now?
4. Delete the `link` line. As the last line of the body, add the script below. It is a loop that does nothing for three seconds. It stands under every paragraph, so predict: are the paragraphs on the screen while it runs?
5. Open `index.html`. Three things can change while the page lives. For each, name the first step that is done again. You make the window narrower and the lines break in new places. The pointer moves on to Log and the underline goes away. The seal turns.
6. Stop `late.py` with `Ctrl+C`.

```html
<script>
  const end = Date.now() + 3000;
  while (Date.now() < end) {}
</script>
```

```hint
For step 1, count the elements above the script and add the script itself. For steps 2 to 4, ask each time what is held up: the parser, the paint, or the one thread. For step 5, the title's font size is worked out from the window's width.
```

```answer
1. middle 9. Above it are html, head, meta, title, the first
   script, body, h1 and one p; the script itself is the ninth.

2. Everything at once: the heading and both paragraphs. The
   parser did not stop. The tab still shows that the page is
   loading for three seconds, because the script has not run.

3. Nothing: the tab stays empty for three seconds, and then the
   whole page appears. The tree was whole at once, but the
   browser paints nothing before the stylesheet has arrived.
   late.py printed GET /late.css HTTP/1.1.

4. No. The window stays empty for three seconds, though every
   paragraph was in the tree before the loop began. Painting
   needs the thread, and the script had it. Where a script
   stands decides what it can see. It does not make a long
   script harmless.

5. The window: values first, because the title's size comes
   from the width; then layout of every box, then paint. The
   text was not parsed again: the tree is the same.
   The underline: values, since a :hover rule now matches, and
   paint. An underline takes no room, so no reflow.
   The seal: values, and then the painted picture of the seal is
   turned. No layout and no paint: the name beside it stays
   where it is.
```

## quiz
```quiz
q: A browser turns HTML and CSS into a picture in four steps. Name them in order, and say what each one produces.
a: Parse: the text becomes the tree of elements, and the CSS becomes rules. Values: every element gets one computed value for every property. Layout: every box gets a size and a place in pixels. Paint: the pixels of each box are filled in.
```

```quiz
q: A page has `<script src="big.js"></script>` as the first line of its body, and the file takes two seconds to arrive. What does the visitor see during those two seconds, and why?
a: An empty page. The parser stops at a script tag until the file has arrived and run, because the script may change the tree. Nothing below the tag is in the tree yet, so there is nothing to lay out or paint.
```

```quiz
q: A script in the `head` of a page asks the tree for the first paragraph and gets nothing, though the page has ten paragraphs. Why?
a: The script runs at the moment the parser reaches it. Then the tree holds only what stands above the script: `html`, `head` and what `head` holds so far. The body and its paragraphs are added afterwards. A script at the end of the body, or one with `defer`, sees the whole tree.
```

```quiz
q: On a living page the colour of a heading changes, and later its font size changes. Which steps does the browser repeat for each change, and why do they differ?
a: For the colour: the values and paint. A colour changes no size and no place, so the layout stands. For the font size: values, layout and paint. The heading's box grows, and every box below it gets a new place. That second layout is a reflow.
```

```quiz
q: A page shows its text at once. A moment later a picture appears above the text and pushes it down. Which step ran twice, and what prevents it?
a: Layout. The page was laid out and painted before the picture's size was known. When the picture arrived, its box grew and everything below was laid out again. `width` and `height` in the `img` tag keep the box free from the start.
```

```quiz
q: A script at the very end of a page's body runs a loop for three seconds. Every element stands above it. Is the page visible during those three seconds? Explain.
a: No. Parsing, layout, paint and every script of a page share one thread. While the loop runs, the thread cannot paint, so the window stays empty, and it answers no click either. The place of a script decides what it sees, not whether it blocks.
```

## mistakes
- Putting a script that needs the page's elements into the `head` as a plain `<script>`. It runs before the body exists and finds nothing. Put it at the end of the body, or give it `defer`, or make it a module, which a coming lesson does.
- Reading `Ctrl+U` to see what a page holds now. That is the text as it arrived. The tree after repairs and scripts is in the Inspector.
- Blaming the network when a page freezes. If the page is drawn and does not answer, a script is running: the one thread is busy. If part of the page is missing, the parser waits for a file.
- Leaving `width` and `height` off a picture. The text is laid out twice and jumps when the picture arrives.
- Thinking that `display: none` removes an element. It stays in the tree, and scripts and selectors still find it. It only gets no box.

## recap
- A page is drawn in four steps: parse into the tree, work out the values, lay out the boxes, paint the pixels.
- A change repeats only the steps it touches: a size means layout again, a colour only paint.
- The parser stops at a script until it has run, so a script sees only the tree above it.
- A stylesheet holds up the paint, a script holds up the parser, a picture holds up nothing and causes a reflow when it comes.
- One thread does all of it: while a script runs, the page neither draws nor answers.

## next
Next: JavaScript, the language those scripts are written in, learned in the terminal by comparing it with the Python you know.
