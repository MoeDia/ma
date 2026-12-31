---
id: js-first-module
title: Your first module, one click
part: programming
order: 1060
minutes: 28
needs: [css-first-rules, http-basics]
---
## idea
You can write JavaScript, and you know when a plain script runs: where the parser meets it, often before the elements it needs exist. A program for a page has three more wishes. It should run when the tree is whole. It should be able to live in several files. And its names should not collide with those of another program on the same page. A module grants all three.

```term module
a JavaScript file that keeps its names to itself and says what it shares. `export` in front of a declaration shares it. `import { name } from "./file.js"` in another module takes it. A page loads a module with `<script type="module" src="main.js">`.
```

A module script does not stop the parser. The browser fetches the file while it builds the tree, fetches every module that file imports, and runs them when the tree is whole. So the tag can stand in the head, and the program still finds every element.

```term querySelector
`document.querySelector("#count")` gives the first element of the tree that the CSS selector picks, or `null` when none does. `#count` picks the element with `id="count"`.
```

An element is an object. Its `textContent` is its text. Assign to it, and the tree changes, and the browser lays out and paints what changed.

```term event
something that happens to an element: a click, a key, a form being sent. Each kind has a name, such as `click`.
```

```term listener
a function that you hand to the browser for one element and one kind of event: `button.addEventListener("click", stamp)`. The browser keeps it and calls it each time the event happens.
```

Here a page's program parts from every program you wrote so far. Those ran from top to bottom and ended. A module runs from top to bottom too, once, and that only sets things up. After that none of your lines runs until the browser calls a listener.

```term origin
where a page comes from: the scheme, host and port of its address together, such as `http://127.0.0.1:8000`. A page opened from the disk has no origin that counts.
```

Firefox loads a module file only for a page that has an origin. From here on your pages are served by `python3 -m http.server`, which also shows you every request.

## example
In `~/code/web`, write three files. The page, `count.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Count</title>
  <script type="module" src="count.js"></script>
</head>
<body>
  <h1>My shelf</h1>
  <p id="count">No script ran.</p>
</body>
</html>
```

A module that shares one name, `titles.js`:

```js
export const titles = ["Kokoro", "The Tale of Genji", "The Sound of Waves"];
```

And the module the page names, `count.js`:

```js
import { titles } from "./titles.js";

const line = document.querySelector("#count");
line.textContent = `${titles.length} books on the shelf.`;
console.log(document.querySelectorAll("*").length);
```

Serve the folder in a second terminal, and open `http://127.0.0.1:8000/count.html` in Firefox:

```bash
cd ~/code/web
python3 -m http.server 8000 --bind 127.0.0.1
```

The page shows the heading and `3 books on the shelf.` The ends of the server's lines:

```output
"GET /count.html HTTP/1.1" 200 -
"GET /count.js HTTP/1.1" 200 -
"GET /titles.js HTTP/1.1" 200 -
```

Three requests. The page named `count.js`, and the `import` line in it named `titles.js`, so the browser asked again, as it does for a stylesheet or a picture. The console (`Ctrl+Shift+K`) shows 8: the script stands in the head and still saw the whole tree, the paragraph included.

Now two cases that surprise. Delete `type="module"` from the tag, save, and reload with `Ctrl+R`. The page says `No script ran.`, and the console explains:

```output
Uncaught SyntaxError: import declarations may only appear at top
level of a module
```

Without the attribute the file is read as a plain script, and a plain script may not import. Put the attribute back. Then open the page from the disk, with `firefox count.html`. Again `No script ran.`, and the console says, folded here:

```output
Cross-Origin Request Blocked: The Same Origin Policy disallows
reading the remote resource at file:///home/you/code/web/count.js.
(Reason: CORS request not http).
Module source URI is not allowed in this document:
"file:///home/you/code/web/count.js".
```

A page from the disk has no origin, so Firefox refuses its module files. Last, run the module where there is no page at all:

```bash
node count.js
```

```output
ReferenceError: document is not defined
```

The line stands among others that name the file. JavaScript, the language, is the same in node and in Firefox. `document` is not part of the language. It is the tree, and only a browser has one.

## deeper
What happens when, for `count.html`:

```picture
 the parser    head ... <script type="module"> ... body h1 p   done
                              |
 the network                  fetch count.js --> fetch titles.js
                                                               |
 the thread                                   run titles.js, then
                                              count.js, then wait
                                              for events
```

The imports run first: a module can count on everything it imported being ready. Each module runs once for a page, however many others import it, and all of them get the same values.

A module's names are its own. Two modules may each have a `line` without knowing of each other. The price shows in the console: type `titles` there and you get `ReferenceError: titles is not defined`, because the console stands outside every module. What a module shares, it shares only through `export`.

The path in an `import` is a relative URL, completed from the address of the importing file, like `href` and `src`. It must begin with `./`, `../` or `/`. A bare `"titles.js"` is refused.

A listener is a closure, the same thing you built with `makeCounter`. It uses variables of the module, and they stay alive as long as the page lives. That is the whole memory of a page. A reload throws the page away and builds a new one: the module runs again from its first line, and every variable starts anew. Two tabs with the same address are two pages, each with its own run of the module and its own variables.

When a listener throws an error, the console shows it and that one call ends. The page lives on, and the next click calls the listener again.

A reload asks the server for every file again, and a file that has not changed is answered with 304. Opening the address anew is different: Firefox may use the copy it kept without asking. After you change a file, reload with `Ctrl+R`.

Where the simple story ends: node decides by the file's name or its content whether a file is a module, and a browser decides only by `type="module"` in the tag.

## exercise
Work in `~/code/web`, with the server running. Your site gets a button that counts.

1. In `index.html`, in the head under the stylesheet line, add `<script type="module" src="main.js"></script>`. In `main`, under the two paragraphs, add a third: `<p><button type="button" id="stamp">Stamp the day</button> <output id="count">Not stamped yet.</output></p>`. An `output` element is for a result that a program writes. `type="button"` says that this button sends no form.
2. Write `main.js`. Find both elements with `querySelector` and name them `button` and `note`. Add `let stamps = 0;`. Add a click listener to `button` that adds 1 to `stamps` and sets the text of `note` to `Stamps: 3`, with the real number.
3. Open `http://127.0.0.1:8000` and click three times. Predict: what does the page say after a reload?
4. Click twice. Open the same address in a second tab and click once there. Predict what each tab says.
5. Click on the page beside the text, press Tab until the button is marked, then press Space, then Enter. Does it count? Would a `<span>` with the same listener?
6. Change one thing and predict. Make it `const stamps = 0;`, reload, and click. What does the page say, and the console? Put `let` back.
7. Predict, then type `stamps` into the console and press Enter.

```hint
For steps 3 and 4, ask where the number is kept and how long that place lives. For step 6, the error is thrown inside the listener, at the first of its two lines. For step 7, ask whose name stamps is.
```

```answer
1 and 2. The head of index.html now ends:

  <link rel="stylesheet" href="style.css">
  <script type="module" src="main.js"></script>
</head>

main.js:

const button = document.querySelector("#stamp");
const note = document.querySelector("#count");
let stamps = 0;

button.addEventListener("click", () => {
  stamps = stamps + 1;
  note.textContent = `Stamps: ${stamps}`;
});

3. "Not stamped yet." The number lived in the variable stamps
   of the page that the reload threw away. The new page ran
   main.js from its first line, and its stamps is 0. The words
   come from the HTML, which is the same as before.

4. The first tab says Stamps: 2 and the second Stamps: 1. Two
   pages, two runs of the module, two variables.

5. It counts on Space and on Enter. A button takes the keys by
   itself: Tab stops on it, and both keys make a click event.
   A span is only text. A click with the pointer would call its
   listener, but Tab never stops on it, and a screen reader
   would not call it a button.

6. The page still says "Not stamped yet.", at every click. The
   console says, once for each click:
   Uncaught TypeError: invalid assignment to const 'stamps'
   The listener stopped at its first line, so the second never
   changed the text. The page itself lives on.

7. Uncaught ReferenceError: stamps is not defined
   stamps belongs to the module main.js. The console is outside
   it and cannot see its names.
```

## quiz
```quiz
q: A page has `<script type="module" src="main.js"></script>` in its `head`, and the script finds an element that stands in the `body`. A plain script at the same place would find nothing. Why the difference?
a: A plain script runs at the moment the parser reaches it, when the body is not built yet. A module script does not stop the parser: it is fetched while the tree is built and runs when the tree is whole.
```

```quiz
q: A web page counts clicks in a JavaScript variable and shows the number. After a reload the count is back at zero. Why, and where did the number live?
a: The number lived in a variable of the page's script, kept alive by the listener that uses it. A reload throws the page away and builds a new one from the same files. The script runs again from its first line, so the variable starts at its first value.
```

```quiz
q: A page's module has the line `import { titles } from "./titles.js";`. What does the browser do with that line before any of the module's code runs?
a: It completes the relative URL from the module's own address, makes an HTTP request for that file, and runs it first. Only when every imported module has run does the importing module start, so it can rely on the imported names.
```

```quiz
q: In a page's module, `const line = ...` is declared at the top. In the browser's console, typing `line` gives a ReferenceError. Why?
a: The names of a module belong to that module alone. The console stands outside every module and sees only global names. A module shares a name only by `export`, and only with a module that imports it.
```

```quiz
q: A JavaScript program for a page consists of ten lines that find two elements and add one click listener. When do the lines inside the listener run, compared with the other lines?
a: The other lines run once, top to bottom, when the page has loaded: they only set things up. The lines inside the listener run later, each time the browser sees a click on that element and calls the function. Between events none of the program runs.
```

```quiz
q: You open a page straight from the disk with `firefox page.html`, and the module file it names never runs. Served by a local web server, the same files work. Why?
a: A page opened from the disk has no origin, and Firefox refuses to load module files for it. Served over HTTP the page has one, such as `http://127.0.0.1:8000`, and its modules are fetched with ordinary requests.
```

## mistakes
- Leaving out `type="module"`. The file is then a plain script: `import` is a SyntaxError, and in the head it runs before the body exists, so `querySelector` gives `null`.
- `querySelector("stamp")` without the `#`. That asks for a `<stamp>` element, finds none and gives `null`. The next line fails with "button is null".
- `import { titles } from "titles.js"`. A path in an import must begin with `./`, `../` or `/`.
- Opening the page as a file. The module never runs, and the page looks as if the program did nothing. Use the server's address.
- A `div` or a `span` with a click listener in place of a `button`. It works with the pointer and for nobody else: the keys do not reach it.

## recap
- A module runs when the tree is whole, keeps its names to itself, and shares them with `export` and `import`.
- Each import is a request for a file, so a page with modules needs an origin: serve it.
- `querySelector` finds an element with a CSS selector, and assigning to `textContent` changes the tree.
- A listener is a function the browser calls at each event. Between events your program does not run.
- A page's variables live as long as the page: a reload starts them anew, and each tab has its own.

## next
Next: the tree as objects, with elements found, made and removed by your program, and what an event tells the function it calls.
