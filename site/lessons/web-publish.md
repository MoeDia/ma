---
id: web-publish
title: Your site as plain files
part: programming
order: 1120
minutes: 30
needs: [web-speed-a11y]
---
## idea
Your site runs on three programs: uvicorn, your `app.py` and PostgreSQL. To put it where others can read it, all three would have to run day and night on a machine that anyone may send requests to, and each would have to be kept safe. Yet most of the site never changes between two requests. It is files.

```term static site
a site that is only a folder of files. A server hands out each file as it is and runs no code of yours.
```

Handing out files is the simplest work a web server has. It takes the path of the request, finds the file of that name in its folder, and sends the bytes with a few headers. `python3 -m http.server` does it, and so does every other web server. That is the whole promise of this lesson: a folder that needs nothing but that.

Two parts of your site are not files: the reading list and the authors. htmx asks `/books` and `/authors`, and a function answers. A file server has no such files, so both are a 404 there.

```term build
the step that makes the folder you publish from the folder you work in. A program does it, the same way every time.
```

So you publish a built copy. A script copies the files into `~/code/public` and writes the two lists into the pages, as they are on the day it runs. The database is asked once, at the build, and never by a visitor.

Three rules make such a folder safe to hand over.

It must not care where it lives. A server may hand it out at `/`, or under `/you/`. A relative URL such as `style.css` is completed from the address of the page, so it follows the folder. A URL that starts with `/` is completed from the name of the host alone, and under `/you/` it points outside your folder.

It holds only what is meant to be read. A file server hands out every file whose name it is asked for, whether or not any page links to it. A note, a backup, a key: once the folder is public, so are they. So the script names each file it copies.

A file that did not change should look unchanged. A browser keeps copies and asks the server whether its copy is still good. The server answers by the date of the file, not by its bytes.

Where the folder goes afterwards is your decision. This lesson uploads nothing.

## example
A folder with four small files, served from one level above it. The two pages are stubs, enough for a server:

```bash
mkdir -p ~/code/try/shop && cd ~/code/try/shop
echo '<link rel="stylesheet" href="look.css">' > index.html
echo '<p><a href="hours.html">Hours</a></p>' >> index.html
echo '<p>Open 9 to 5.</p>' > hours.html
echo 'p { color: green; }' > look.css
echo 'door code 4321' > notes.txt
cd ..
python3 -m http.server 8001 --bind 127.0.0.1
```

The server hands out `~/code/try`, so the shop lives under `/shop/`. In a second terminal, ask for the stylesheet where the page's relative link leads, and where a link `/look.css` would lead. `-o /dev/null` throws the body away, and `-w '%{http_code}\n'` prints the status code alone. Predict the two codes:

```bash
cd ~/code/try
curl -s -o /dev/null -w '%{http_code}\n' localhost:8001/shop/look.css
curl -s -o /dev/null -w '%{http_code}\n' localhost:8001/look.css
```

```output
200
404
```

The page's address is `/shop/index.html`. `look.css` is completed to `/shop/look.css`, wherever the shop is put. `/look.css` leaves the folder.

No page links to `notes.txt`. Predict what the server says:

```bash
curl -s localhost:8001/shop/notes.txt
```

```output
door code 4321
```

A link is only a way to learn a name. The server never asks how you learned it.

Now the question a browser asks about a copy it holds. `-I` asks for the head only:

```bash
curl -sI localhost:8001/shop/look.css
```

```output
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.14.10
Date: Thu, 31 Dec 2026 12:35:55 GMT
Content-type: text/css
Content-Length: 20
Last-Modified: Thu, 31 Dec 2026 12:35:54 GMT
```

Your dates differ. `Last-Modified` is the date of the file on the disk, the one `ls -l` shows. Make a copy, as a browser would, and ask again with `-z mine.css`: "send it only if yours is newer than this file of mine". Then touch the server's file, which changes its date and not one byte. Wait a second between the lines, because these dates count whole seconds. Predict both codes:

```bash
cp shop/look.css mine.css
curl -s -o /dev/null -w '%{http_code}\n' -z mine.css \
  localhost:8001/shop/look.css
touch shop/look.css
curl -s -o /dev/null -w '%{http_code}\n' -z mine.css \
  localhost:8001/shop/look.css
```

```output
304
200
```

curl sent the date of `mine.css` in the header `If-Modified-Since`. The first answer is 304, "use the copy you have", with no body. After `touch` the server sent all the bytes again, though they are the same bytes: it compares dates and reads nothing. Stop the server with `Ctrl+C`.

## deeper
The build, and who asks whom:

```picture
 ~/code/web             publish.py               ~/code/public
 you edit here          runs when you say        never edited by hand

 index.html    ----->   copy, put books() in     index.html
 shelf.html    ----->   copy, put authors() in   shelf.html
 six more      ----->   copy, date kept          six more
 todo.txt               not in the list

 ~/code/shelf-server                             any file server
 app.py, PostgreSQL:                             reads the folder,
 asked once, at the build                        runs nothing of yours
```

The public folder is output. The script deletes it and makes it again, so a change made there by hand is lost at the next build, and a file that left the list leaves the folder. Edit in `~/code/web` and build.

`publish.py` imports `books` and `authors` from `app.py` and calls them. The line `@app.get(...)` above a function adds it to the list of routes and leaves the function as it was, so any Python code may call it without a request.

Why does a server answer `/public` with a 301 to `/public/`? A relative URL is completed from the address of the page with its last part cut off. From `/public/` the link `style.css` becomes `/public/style.css`. From `/public` the last part is `public` itself, and the link would become `/style.css`. The redirect makes the address end in a slash before the browser reads one link.

The date rule decides how the script copies. `shutil.copy` gives the copy the date of now, so after every build each file looks new and every returning visitor fetches everything again. `shutil.copy2` copies the date too, and an unchanged file goes on answering 304. The two pages that get a list written in are new at every build, whatever you do.

A 304 saves the bytes and not the request. A server can also send a header that lets a browser use its copy for a set time without asking at all. The price is that a changed file under the same name is not seen until the time is up. `http.server` sends no such header.

What is given up: the lists are as old as the last build, and a form that sends a POST has nothing to answer it. The stamp button still counts, because it runs in the browser. What is gained: the machine that serves the folder holds no program of yours and no database, so there is nothing of yours to break into. It is the least privilege a site can have.

## exercise
1. Predict what a file server answers for `/books`. Then serve your working folder as files, `python3 -m http.server 8001 --bind 127.0.0.1 -d ~/code/web`, and ask with `curl -s -o /dev/null -w '%{http_code}\n' localhost:8001/books`. Stop the server.
2. In `~/code/shelf-server`, write `publish.py`. Import `re`, `shutil`, `sys`, `date` from `datetime`, `Path` from `pathlib`, and `authors` and `books` from `app`. Name the folders `../web` and `../public`, and the eight files of the site in a list. Remove `../public` with `shutil.rmtree(public, ignore_errors=True)`, make it again, and copy each named file with `shutil.copy2`. Write a function `fill(page, name, items)`: it reads the copied page, finds the empty `ul` with the id `name` by a regular expression, puts a `ul` that holds `items` in its place, and writes the page back. If the empty list is not found, it stops with `sys.exit` and a message. Call it for `index.html` with `books()` and for `shelf.html` with `authors()`. Last, print the number of files, the folder and the day. Start PostgreSQL if it is down, and run `uv run python3 publish.py`.
3. Serve the folder above it: `python3 -m http.server 8001 --bind 127.0.0.1 -d ~/code`. Predict whether the style, the seal and the three links work at `http://localhost:8001/public/`, then open it in Firefox. Is there a request for `/books` in the server's terminal?
4. Change one thing and predict. In `~/code/web/log.html`, write the stylesheet link as `href="/style.css"`. Build, and reload `http://localhost:8001/public/log.html`. Put it back and build again.
5. Predict the code: `curl -s -o /dev/null -w '%{http_code}\n' -z ~/code/web/style.css localhost:8001/public/style.css`. Then change `copy2` to `copy` in `publish.py`, build, and ask again. Put `copy2` back and build.
6. Predict, then try: `echo "call the bank" > ~/code/web/todo.txt`, build, and ask for `localhost:8001/public/todo.txt` and for `localhost:8001/web/todo.txt`. Remove the file with `rm ~/code/web/todo.txt`.

```hint
The empty list in index.html reads
<ul id="books" hx-get="/books" hx-trigger="load"></ul>
and the one in shelf.html is the same with authors. The pattern
<ul id="books"[^>]*></ul> finds it however its attributes are
written. re.search gives a match with start() and end(), the
places in the text where it begins and ends: keep what stands
before and after, and put the full list between. For step 5:
which date does the copy in ~/code/public have after copy2, and
which after copy?
```

```answer
1. 404. A file server looks for a file named books and finds
   none. Served this way, the reading list stays empty.

2. publish.py:

import re
import shutil
import sys
from datetime import date
from pathlib import Path

from app import authors, books

web = Path("../web")
public = Path("../public")
names = ["index.html", "log.html", "shelf.html", "style.css",
         "shelf.css", "main.js", "seal.svg", "htmx.min.js"]


def fill(page, name, items):
    path = public / page
    text = path.read_text()
    found = re.search(f'<ul id="{name}"[^>]*></ul>', text)
    if found is None:
        sys.exit(f"{page}: no empty list with the id {name}")
    full = f'<ul id="{name}">\n{items}\n</ul>'
    path.write_text(text[:found.start()] + full + text[found.end():])


shutil.rmtree(public, ignore_errors=True)
public.mkdir()
for name in names:
    shutil.copy2(web / name, public / name)

fill("index.html", "books", books())
fill("shelf.html", "authors", authors())
print(f"{len(names)} files in {public.resolve()}, {date.today()}")

   It prints, with your own day:
   8 files in /home/you/code/public, 2026-12-31

3. Everything works: every link in your pages is relative, so
   each is completed from /public/. The list is in the page as
   plain li lines, and the terminal shows no request for /books.
   The Log link still swaps the main part: its hx-get is the
   relative log.html, a file. One line is a 404: /favicon.ico,
   which Firefox asks for at the root of the host by itself.

4. The log page loses its style and the terminal shows
   "GET /style.css" with 404. The link left the folder. On the
   server of the last lessons the same link worked, because the
   site stood at / there. A fault of this kind shows only when
   the folder moves.

5. 304 with copy2: the copy has the date of the file in
   ~/code/web, so it is not newer. 200 with copy: the copy got
   the date of the build, and every visitor fetches all eight
   files again after every build, changed or not.

6. /public/todo.txt is a 404, because the script copies only
   the names in its list. /web/todo.txt prints "call the bank":
   the working folder hands out whatever lies in it. That is why
   the working folder is never the one you publish.
```

## quiz
```quiz
q: A site's pages link to their stylesheet with `href="/style.css"`. On the author's PC, served at `http://localhost:8000/`, everything works. A host then serves the same folder at `https://example.org/you/`. What happens to the style, and what is the repair?
a: The style is lost. A URL that starts with `/` is completed from the host's name alone, so the browser asks for `https://example.org/style.css`, outside the folder, and gets a 404 or someone else's file. Write `href="style.css"`: a relative URL is completed from the address of the page, so it follows the folder wherever it is served.
```

```quiz
q: A folder served by a web server holds `index.html` and a file `notes.txt` that no page links to. Can a visitor read `notes.txt`? Why?
a: Yes, by asking for its path. A file server maps the path of a request to a file in its folder and sends it. It does not know or care which pages link where; a link is only one way to learn a name. Anything that lies in a served folder is public, so the folder must hold only what is meant to be read.
```

```quiz
q: A build script copies a site's files into the published folder with a copy that gives each file the date of now. No file's content changed since the last build. What do returning visitors' browsers download after the build, and why?
a: Everything again. A browser asks about its stored copy with `If-Modified-Since` and the date it has. The server compares that date with the date of its file and reads no bytes. The new date makes every file look changed, so it answers 200 with the full body where it could have answered 304. A copy that keeps the date, `shutil.copy2` in Python, avoids it.
```

```quiz
q: A page on a static site shows a list that was written into it by a build script from a database. A row is added to the database. When does a visitor see it, and what would have to exist for them to see it at once?
a: After the next build and upload: the list is text in a file, a copy made when the script ran. To show it at once, a program would have to answer each request by asking the database, which means running that program and the database on the public machine and keeping both safe. The static copy trades freshness for having no code of yours on the server.
```

```quiz
q: A server is asked for `/shop` where `shop` is a folder, and answers 301 with `Location: /shop/`. Why does it not send the folder's `index.html` right away?
a: Because of relative links. A browser completes `look.css` from the address of the page with its last part cut off. From `/shop/` that gives `/shop/look.css`. From `/shop` the last part is `shop` itself, and the link would become `/look.css`, outside the folder. The redirect makes the address end in a slash first.
```

## mistakes
- Publishing the working folder itself. The lists stay empty, because `/books` is a 404 on a file server, and every note or backup in the folder is public. Publish the built copy.
- Copying the whole folder in the build, with a star or a whole-tree copy. What you forgot was there goes along: a `todo.txt`, an editor's leftover, the `.git` folder with every old version of every file. Name the files.
- Editing a file in `~/code/public`. The next build deletes the folder and the change is gone. Edit the source and build.
- A link that starts with `/`. It works while the site stands at the root of a host and breaks when the folder is served under a longer path. Write relative links and test the folder one level down.
- Keeping `app.py`, a database dump or a key beside the pages. A file server runs nothing: it would send `app.py` as text to anyone who asks.

## recap
- A static site is a folder of files; any web server can hand it out, and none of your code runs there.
- A build script makes that folder: it names each file and writes in, once, what a program used to answer.
- Relative links follow the folder; a link that starts with `/` breaks when the folder moves.
- A server hands out every file in its folder by name, linked or not.
- Browsers ask "changed since?" by date; keep the dates of unchanged files, and they answer 304.

## next
Next, you leave the browser for the terminal: Textual draws an app there, with an event loop and a tree of widgets that work like the ones you know.
