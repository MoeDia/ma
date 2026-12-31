---
id: html-links-images
title: Links and pictures
part: programming
order: 990
minutes: 28
needs: [html-structure]
---
## idea
A page alone is a sheet of paper. Two things make it part of a web: it can point at other pages, and it can show things that are not in its own file. Both need a way to name another file from inside this one, and the name must still be right when the whole site moves to another folder or another machine.

```term URL
the address of one thing on the web or on the disk: a scheme such as `https` or `file`, then a host, then a path. `https://voidlinux.org/download/` is one.
```

```term attribute
a name and a value inside an opening tag, like `href="log.html"`: a fact about that element.
```

`<a>` makes a link. Its words are what you click, and its `href` attribute is the URL it leads to.

```term relative URL
a URL with its front left out, like `log.html`. The browser completes it from the address of the page it stands in.
```

`href="log.html"` means "the file `log.html` in the folder of this page". Wherever the folder goes, the link stays right. A full URL such as `https://voidlinux.org/` leads to the same place from every page.

`<img>` shows a picture. The picture is not in the page: the HTML holds only its address, in `src`, and the browser fetches it with a request of its own. The element cannot hold anything, so it has no closing tag. Three more attributes matter. `alt` says the picture in words, for anyone who cannot see it and for the case that it does not arrive. `width` and `height` give its size in pixels, so the browser keeps the place free before the picture has come and the text below does not jump.

```term SVG
a picture written as text: shapes with places, sizes and colours. It stays sharp at any size, and its text is a tree of elements, like HTML.
```

Your site's first picture will be one: a small green seal.

## example
In `~/code/web`, write the seal by hand into `seal.svg`. The `viewBox` says that the drawing is 8 units wide and 8 high; the two `rect` elements are a filled square and a thin pale frame inside it.

```html
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8"
     width="64" height="64">
  <rect width="8" height="8" fill="#478061"/>
  <rect x="1" y="1" width="6" height="6" fill="none"
        stroke="#f5f5f5" stroke-width="0.5"/>
</svg>
```

`firefox seal.svg` shows a green square, 64 pixels wide, with a pale line inside its edge. Now a page with two links and three pictures, of which only the first exists. Save it as `links.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Links</title>
</head>
<body>
  <p>Back <a href="index.html">home</a>, or on to
  <a href="https://voidlinux.org/">the site of Void</a>.</p>
  <p><img src="seal.svg" alt="My green seal"
          width="64" height="64"></p>
  <p><img src="stamp.svg" alt="A stamp that is not there"
          width="64" height="64"></p>
  <p><img src="stamp.svg" width="64" height="64"></p>
  <p>The end.</p>
</body>
</html>
```

Serve the folder, so that you can watch the requests, and open `http://127.0.0.1:8000/links.html` in Firefox:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

```output
"GET /links.html HTTP/1.1" 200 -
"GET /seal.svg HTTP/1.1" 200 -
code 404, message File not found
"GET /stamp.svg HTTP/1.1" 404 -
```

These are the ends of the log's lines. One page made three requests. Firefox read the HTML, built the tree, found two different `src` addresses in it, completed each from the page's own address, and asked for both.

The page shows both links blue and underlined, and then the seal. Where the second picture should be stands its `alt` text, as plain words in the line. Where the third should be is an empty box of 64 by 64 with a small mark for a broken picture: with no `alt` there is nothing to say. Stop the server with `Ctrl+C`.

Now the case that surprises. A relative URL is completed by fixed rules, and Python's `urljoin` follows the same rules. Predict each line, then run this as `join.py`:

```python
from urllib.parse import urljoin

base = "file:///home/you/code/web/index.html"
for href in ["log.html", "notes/one.html", "../python/hello.txt",
             "/log.html", "#day-2", "https://voidlinux.org/"]:
    print(href.ljust(24), urljoin(base, href))
```

```output
log.html                 file:///home/you/code/web/log.html
notes/one.html           file:///home/you/code/web/notes/one.html
../python/hello.txt      file:///home/you/code/python/hello.txt
/log.html                file:///log.html
#day-2                   file:///home/you/code/web/index.html#day-2
https://voidlinux.org/   https://voidlinux.org/
```

The fourth line is the surprise. A URL that begins with `/` keeps only the scheme and the host of the page and starts again at the top. On a server the top is the site's folder, and `/log.html` works. In a page opened from the disk the top is the top of the disk, where no `log.html` is.

## deeper
A URL has up to four parts, and a relative URL leaves out parts from the front:

```picture
 http://127.0.0.1:8000/notes/one.html#day-2
 |      |             |              |
 scheme host and port path           fragment

 what you write     what is kept from the page's own address
 one.html           scheme, host, and the path up to the last /
 ../index.html      the same, then one folder up
 /index.html        scheme and host
 #day-2             everything but the fragment
```

These are the rules of paths in the shell: a name alone is looked up in the current folder, `..` is one folder up, and a leading `/` starts at the top. The "current folder" of a page is the folder in its own address.

The fragment never reaches the server. It names an element of the page by its `id` attribute, and the browser scrolls there after the page has arrived. The request for `log.html#day-2` is `GET /log.html`.

File names in a URL are compared letter by letter. `Log.html` and `log.html` are two names on this PC, as everywhere in its file tree. A space or a letter outside ASCII in a name has to be written as its bytes in hex, `my%20log.html`, so plain lower-case names with a dash save trouble.

A picture is fetched while the page is already being drawn. Without `width` and `height` the browser does not know its size until the first bytes arrive, draws the text without it, and moves everything down a moment later. With them, the box is kept free from the start.

`alt` is the picture for everyone who has no picture: a screen reader speaks it, and Firefox shows it when the file is missing. For a picture that is only decoration, an empty `alt=""` says "skip this". With no `alt` at all, a screen reader can only read out the file's name.

## exercise
In `~/code/web`, with the seal from the example.

1. In `index.html`, put `<img src="seal.svg" alt="My green seal" width="64" height="64">` in the header, above the `h1`. In the nav, after Home's `</a>`, type one space and `<a href="log.html">Log</a>`.
2. Copy the page: `cp index.html log.html`. In `log.html`, change the title to `Log` and delete the two paragraphs, keeping the article. Under it, still inside main, add a second article: `<h2>Day 2</h2>` and `<p>Two pages now, linked both ways, and a seal in SVG.</p>`. In `index.html`, delete the article.
3. Open `index.html` in Firefox with `firefox index.html` and click both ways.
4. Predict, then try: rename the seal with `mv seal.svg seal-old.svg` and reload. What stands where the seal was, and how much room does it take? Rename it back.
5. Change one thing and predict. In `index.html` make the link `href="/log.html"` and click it. Then serve the folder as in the example, open `http://127.0.0.1:8000/index.html` and click again. Put `log.html` back and stop the server.
6. A friend's link says `href="Log.html"`, and their file is `log.html`. It worked on their old laptop; here the server answers 404. Why?

```hint
For step 4, look at the second picture of the example: what did Firefox show in its place? For step 5, read the fourth line of join.py's output, once with a file address as the base and once with http://127.0.0.1:8000/index.html.
```

```answer
1 and 2. In both pages the header is now:

  <header>
    <img src="seal.svg" alt="My green seal" width="64" height="64">
    <h1>My site</h1>
    <nav><a href="index.html">Home</a> <a href="log.html">Log</a></nav>
  </header>

log.html has the title Log and, in main, the two articles Day 1
and Day 2. index.html keeps its two paragraphs and no article.

4. The words "My green seal" stand there as plain text, one line
   high. Firefox shows the alt text in place of a picture that
   did not arrive, and the box of 64 by 64 is given up.

5. Opened from the disk, the link leads to file:///log.html and
   Firefox says that the file is not found: / is the top of the
   disk. Through the server the same link works, because there
   / is the folder that the server hands out.

6. Log.html and log.html are two different names on Linux. Some
   systems treat capital and small letters in file names as the
   same, so the link worked there. Write links exactly as ls
   shows the files.
```

## quiz
```quiz
q: An HTML page at `http://127.0.0.1:8000/notes/one.html` has a link with `href="two.html"` and another with `href="/two.html"`. Which address does each lead to, and why?
a: The first leads to `http://127.0.0.1:8000/notes/two.html`: a bare name is completed with the page's own folder. The second leads to `http://127.0.0.1:8000/two.html`: a leading `/` keeps only scheme and host and starts at the top of the site.
```

```quiz
q: A web page shows two pictures with `<img>`. How many requests does the browser make for the page, and where are the pictures' bytes?
a: Three: one for the HTML and one for each picture. The HTML holds only the pictures' addresses in `src`. The browser builds the tree, completes each address from the page's own, and fetches each file with a separate request.
```

```quiz
q: Why should an `<img>` element carry `width` and `height` attributes, when the browser can read the size from the picture file?
a: The file arrives after the page is first drawn. Without the two attributes the browser does not know how much room to keep, draws the text, and then pushes it down when the picture comes. With them the place is kept free from the start and nothing jumps.
```

```quiz
q: What is the `alt` attribute of `<img>` for, and what should it hold for a picture that is only decoration?
a: It says the picture in words. A screen reader speaks it, and the browser shows it when the picture cannot be loaded. For pure decoration it should be empty, `alt=""`, which tells a screen reader to skip the picture. Leaving it out makes the reader fall back on the file name.
```

```quiz
q: A link's address ends in `#day-2`. What does that part do, and does the server see it?
a: It is the fragment: it names an element of the page by its `id`, and the browser scrolls to that element. The browser keeps it to itself. The request line holds only the path before the `#`.
```

```quiz
q: A site works when its pages are opened from the disk, with links like `href="/home/you/code/web/log.html"`. What happens when the folder is copied to a web server, and how should the links be written?
a: The links break. They name a path from the top of the first PC's disk, which does not exist under the server's top folder. Written as relative URLs, `log.html`, they are completed from each page's own address and work in any place.
```

## mistakes
- A full path from the disk in a link, such as `/home/you/code/web/log.html`. It breaks on the day the site leaves this PC. Use `log.html`.
- An `alt` that repeats the file name, `alt="seal.svg"`, or says "picture". Say what the picture shows.
- A space in a file name. `my log.html` must be written `my%20log.html` in every address. Name the file `my-log.html`.
- Different capitals in the link and the file name. It is another name, and the answer is 404. Compare with what `ls` shows.
- `</img>`. An `img` cannot hold anything, so it has no closing tag, and the parser ignores one.

## recap
- A link and a picture both name another file by a URL; the page holds the address, never the thing.
- A relative URL is completed from the page's own address by the rules of paths: a bare name, `..`, a leading `/`.
- The browser fetches each picture with its own request after it has read the page.
- `alt` is the picture in words; `width` and `height` keep its place free.
- An SVG is a picture written as text, and a tree of elements like the page itself.

## next
Next: forms, where the page sends something back to the server.
