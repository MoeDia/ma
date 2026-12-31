---
id: htmx-first
title: htmx swaps a part
part: programming
order: 1080
minutes: 28
needs: [js-fetch]
---
## idea
Your reading list took twenty lines of JavaScript: fetch, check, parse, make elements, append. Most of what a page asks of a server follows the same three steps: on some event, make a request, and put the answer into the tree. The problem: writing those lines again for every link, button and list, with the same mistakes to make each time. The pattern can be written once, as a script, and steered from the HTML.

```term htmx
a script, one file, that reads attributes whose names begin with `hx-`. They say which request to make, on which event, and where the answer goes. The answer is HTML, and htmx puts it into the tree.
```

`hx-get="today.html"` on an element means: on this element's event, GET that address. The event is the natural one, a click for a button or a link, a submit for a form. `hx-trigger` names another, and `hx-trigger="load"` means: as soon as the element is in the page.

```term target
the element that receives the answer. Without `hx-target` it is the element that made the request. `hx-target="#day"` names another one with a CSS selector.
```

```term swap
putting the answer into the tree. `hx-swap="innerHTML"`, the usual way, replaces what is inside the target. `hx-swap="outerHTML"` replaces the target itself.
```

`hx-select` keeps one part of the answer, picked by a selector. With it a link can fetch a whole page and take only its `main`.

The server's part changes as well. `books.json` was data, and your script had to know its shape to build the elements. Now the server sends the elements ready made, and the page only says where they go.

htmx is not part of the browser. The page loads it, and here it does so from a copy in your own folder. A copy works without the internet and changes only when you change it. One question is left: is the copy the file its makers published?

```term integrity
`integrity="sha384-..."` in a `script` tag holds a hash of the file. The browser works out the hash of the bytes it received and runs the script only when the two are equal.
```

## example
In `~/code/web`, fetch htmx 2.0.11 once, from the address its makers name on htmx.org, and print the hash of what arrived:

```bash
cd ~/code/web
curl -sS -L -o htmx.min.js \
  https://cdn.jsdelivr.net/npm/htmx.org@2.0.11/dist/htmx.min.js
cksum -a sha384 --base64 --untagged < htmx.min.js
```

```output
2OatzQy1H+Zd/IIrjr1TcuDGqLXeHhbooAyJY1KdQMKnr4LZ22k31GBLdYKHmVjg  -
```

`cksum` read the file from its stdin, so it prints `-` where the name would be. htmx.org gives the same 64 characters for this version. Compare them, all of them. Now three files. A page, `part.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>A part</title>
  <script src="htmx.min.js"></script>
</head>
<body>
  <h1>A part</h1>
  <p><button hx-get="today.html" hx-target="#day">Show today</button></p>
  <section id="day">Not here yet.</section>
</body>
</html>
```

And two files that are no pages, only pieces of one. `today.html`:

```html
<p>Day 3: one part of the page, swapped.</p>
<p><button hx-get="yesterday.html" hx-target="#day">Yesterday</button></p>
```

`yesterday.html`:

```html
<p>Day 2: two pages, linked both ways.</p>
```

Serve the folder with `python3 -m http.server 8000 --bind 127.0.0.1`, open `http://127.0.0.1:8000/part.html` and press the button. The words Not here yet. give way to the Day 3 line and a second button. The server's terminal shows one new request:

```output
"GET /today.html HTTP/1.1" 200 -
```

You wrote no script. htmx found the `hx-get` attribute when the page loaded and gave the button a click listener. On the click it made the request, parsed the answer as HTML, and replaced the inside of `#day` with it. The address bar still says `part.html`, the heading was never touched, and `Ctrl+U` still shows Not here yet., because the file is as it was. Only the tree changed.

Now the case that surprises. The Yesterday button was not in the page when htmx looked for attributes. In the lesson on events, an item that was added later had no listener. Predict what this button does, then press it. It works: the Day 2 line replaces both paragraphs. htmx looks through every piece it swaps in, as it looked through the page at the start, and sets up what it finds.

## deeper
What htmx does with one click, step by step:

```picture
 1  click on <button hx-get="today.html" hx-target="#day">
 2  the listener htmx added runs, and sends:
        GET /today.html HTTP/1.1
        HX-Request: true
 3  the answer arrives:  <p>Day 3 ...</p> <p><button ...></p>
 4  hx-select, if there is one, keeps a part of it
 5  the target is found:  section#day
 6  swap:  section#day                section#day
           └── "Not here yet."   =>   ├── p
                                      └── p
                                          └── button
 7  htmx reads the new part for hx- attributes
```

Every step is something you have done by hand: a listener, a fetch, a parse, a change of the tree. The browser itself knows nothing of `hx-get`. An attribute it does not know is kept in the tree and ignored, which is why these attributes can stand in plain HTML. Without the script, or before it has loaded, a link with `hx-get` and `href` is still a link and opens its page whole. With the script, htmx cancels that default action and swaps instead.

Each request of htmx carries the header `HX-Request: true`. A server can read it and answer with a piece where it would otherwise send a page. `http.server` ignores it and sends the file.

A swap is not a page load, and three things follow. The address stays, so a reload shows the page of the address, without the swap. With `hx-push-url="true"` htmx writes the new address into the bar, and Back works. Modules do not run again: `main.js` ran once, when the page loaded. And elements that were replaced are gone with their listeners, while the new ones look the same and have none. What a module did to the old part, nobody does to the new one. htmx takes one thing from a whole-page answer besides the selected part: its `title`.

`integrity` closes a real hole. A script runs with every right your own module has: it can read the page and fetch from your origin. If the file is changed on the server it comes from, the change runs in every visitor's browser. With the hash in the tag, a changed file does not run at all. The hash in your page and the file in your folder now vouch for each other.

Where the simple story ends: the parser does not run `script` elements inside swapped HTML as it does while a page loads. htmx handles those itself.

## exercise
Work in `~/code/web`, with the server running.

1. In `index.html`, in the head above the `main.js` line, add `<script src="htmx.min.js" integrity="sha384-HASH"></script>`, with your 64 characters in place of `HASH` and no space among them.
2. Give the Log link in the nav four attributes beside its `href`: `hx-get="log.html"`, `hx-select="main"`, `hx-target="main"`, `hx-swap="outerHTML"`. Predict three things before you click Log: the address bar, the words on the tab, and the lines in the server's terminal.
3. Change one character of the hash, reload, and read the console. Click Log. What happens now? Put the hash right.
4. Change one thing and predict. Delete `hx-select` and `hx-swap` from the link, reload, click Log, and count the `header` elements in the Inspector. Put both back.
5. Give Home the same four attributes, with `index.html`. Reload, stamp once, click Log, then Home. Predict: does the stamp count now, and is the reading list there? Then take the four attributes off Home again.
6. Press `Ctrl+Shift+E`, click Log, and click the line of `log.html`. Find `HX-Request` among the request headers. Then run `curl -s -H "HX-Request: true" http://127.0.0.1:8000/log.html | head -n 3`. Did the header change the answer?

```hint
For step 2, a swap is not a page load, but one thing is taken from the answer's head. For step 4, without hx-select the whole answer goes inside main. For step 5, think of the lesson on events: the new main holds new elements, and main.js ran once.
```

```answer
1 and 2. The head and the nav of index.html:

<script src="htmx.min.js"
integrity="sha384-2OatzQy1H+Zd/IIrjr1TcuDGqLXeHhbooAyJY1KdQMKnr4LZ22k31GBLdYKHmVjg"
></script>
<script type="module" src="main.js"></script>

(The hash cannot be broken over two lines, so this one line is long.)

    <nav><a href="index.html">Home</a>
      <a href="log.html" hx-get="log.html" hx-select="main"
         hx-target="main" hx-swap="outerHTML">Log</a>
      <a href="shelf.html">Shelf</a></nav>

   The address bar does not change: no page was loaded. The
   tab says Log, because htmx takes the title from the answer.
   The terminal shows one line, GET /log.html, and no request
   for style.css or the seal: the page kept its head, its
   header and its footer, and only main was replaced.

3. The console says that none of the "sha384" hashes in the
   integrity attribute match the content, and names the hash it
   computed. htmx did not run. The click on Log opens log.html
   as a plain link: the address changes and the whole page
   loads.

4. Two headers, two mains, two footers. The whole body of
   log.html went inside your main: its header with a second
   seal, its main, its footer.

5. The stamp is dead and the list is empty. The main that came
   back from the server holds a new button and a new, empty ul.
   The click listener belonged to the old button, and main.js,
   which added it and filled the list, ran only once, when the
   page loaded. A plain Home link loads the page anew, and both
   work again.

6. The panel shows HX-Request: true. curl prints the first
   lines of the whole page, <!doctype html> and so on: this
   server hands out files and does not read the header.
```

## quiz
```quiz
q: A button has the attributes `hx-get="today.html"` and `hx-target="#day"`, and the page loads the htmx script. Describe what happens from the click to the changed page.
a: A click listener that htmx added runs. It sends a GET for `today.html` with the header `HX-Request: true`, parses the answer as HTML, finds the element with the id `day`, and replaces what is inside it with the answer. No page is loaded and the address stays.
```

```quiz
q: With htmx, a link fetches a whole page with `hx-get` and `hx-target="main"`, but without `hx-select`. What does the page look like after the click, and why?
a: The whole body of the fetched page sits inside `main`: a second header, a second main, a second footer. The target receives the complete answer unless `hx-select` picks one part of it, such as `hx-select="main"`.
```

```quiz
q: A page's own script adds a click listener to a button when the page loads. Later htmx replaces the part of the page that holds the button with fresh HTML from the server, with the same button in it. Why is the button dead?
a: The fresh HTML made a new button element. The listener belonged to the old element, which is gone, and the script that added it ran once at page load and does not run again for a swap. A listener on an element that is not replaced, further up the tree, would still work.
```

```quiz
q: A `script` tag carries `integrity="sha384-..."`, and the file on the server is changed by one byte. What does the browser do, and what does that protect?
a: It computes the hash of the bytes it received, sees that it differs from the one in the tag, and does not run the script. A script runs with all the rights of the page, so this keeps a changed or swapped file from running in the visitor's browser.
```

```quiz
q: A link has both `href="log.html"` and `hx-get="log.html"`. What does a click do when the htmx script failed to load, and why is that useful?
a: The browser ignores attributes it does not know, so the link is a plain link and opens `log.html` as a whole page. The page still works without the script, only less smoothly. With the script, htmx cancels the link's default action and swaps a part.
```

```quiz
q: After an htmx swap replaced the main part of a page, the visitor presses reload. What do they see, and why?
a: The page of the address in the bar, as it is in the file, without the swap. A swap changes the tree of the living page. It does not change the address, unless `hx-push-url` is set, and a reload builds the tree anew from what the server sends for that address.
```

## mistakes
- `hx-target="main"` without `hx-select` for an answer that is a whole page. A page ends up inside the page. Select the part, or let the server send only the part.
- A space or a line break inside the hash. It never matches, and htmx never runs. The console names the integrity check.
- Opening the page as a file. The request for the part is refused, as for `fetch`, and nothing swaps. Use the server's address.
- Expecting your own module to take care of swapped parts. It ran once. Let htmx set up what it swaps, or put your listener on an element that stays.
- Taking away the `href` because `hx-get` is there. Then the link is nothing without the script, and the keyboard and other programs no longer see a link.

## recap
- htmx turns three attributes into the pattern you wrote by hand: on an event, make a request, swap the answer into a target.
- The answer is HTML. `hx-select` takes a part of it, and `hx-swap` says whether the target's inside or the target itself is replaced.
- A swap changes the living tree only: the address, the modules and the listeners of the page are not renewed.
- htmx sets up every part it swaps in, and it marks its requests with `HX-Request: true`.
- A script from elsewhere gets a hash in its tag, and the browser runs it only when the bytes match.

## next
Next: a server of your own that answers htmx with pieces of HTML, made from the bookshelf database.
