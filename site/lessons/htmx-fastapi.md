---
id: htmx-fastapi
title: Your server answers htmx
part: programming
order: 1090
minutes: 32
needs: [htmx-first, sql-bookshelf]
---
## idea
`http.server` hands out files. It ignored the `HX-Request` header and refused a POST. Your books are not in a file: they are rows in PostgreSQL, and a list of them has to be made at the moment someone asks. The problem: a server that runs your code for a path, and answers htmx with a piece of HTML made from the database.

You wrote such a server by hand. `tiny.py` read a request from a socket and wrote a status line, headers and a body. Two programs take that work over now.

```term uvicorn
a web server for Python programs. It listens on a port, reads each HTTP request from the socket, hands it to your app, and writes the app's answer back with a correct head. `uvicorn app:app` means: the file `app.py`, and the name `app` in it.
```

```term FastAPI
a Python library for the app itself. `app = FastAPI()` makes the app, and a decorator ties a function to a method and a path: `@app.get("/books")` above a function says that a GET for `/books` is answered with what the function returns.
```

The function returns a string, and `response_class=HTMLResponse` sends it with `Content-Type: text/html`. Left out, FastAPI would send the value as JSON. The string is a piece of a page, made for htmx to swap in.

That string is built from data, and an old danger returns in a third form: a title pasted into HTML is parsed as HTML.

```term escape
`escape` from Python's `html` module replaces the signs that mean something in HTML: `<` becomes `&lt;` and `&` becomes `&amp;`. The browser then shows the sign and builds no element.
```

The same app hands out the files of your site. `app.mount("/", StaticFiles(directory="../web", html=True))` answers every path that no function took with the file of that name, and `/` with `index.html`. Pages and pieces then come from one origin. The app lives in a folder of its own beside the site, because a folder that is handed out file by file is no place for code.

A request that changes something is a POST, and htmx sends one with `hx-post`. A GET only reads, and a browser may repeat it without asking.

Both libraries come with uv, as a project. `uv add` fetches a package and notes it in the folder's `pyproject.toml`, and `uv run` starts a program with those packages at hand.

## example
Make the project. The last command needs the internet once:

```bash
mkdir -p ~/code/shelf-server && cd ~/code/shelf-server
uv init --bare
uv add fastapi uvicorn "psycopg[binary]"
```

A first app, with no database yet. It keeps one number. Save it as `stamps.py`:

```python
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
state = {"stamps": 0}


@app.get("/stamps", response_class=HTMLResponse)
def show():
    return f"Stamps: {state['stamps']}"


@app.post("/stamps", response_class=HTMLResponse)
def stamp():
    state["stamps"] += 1
    return f"Stamps: {state['stamps']}"


app.mount("/", StaticFiles(directory="../web", html=True))
```

One path, two functions: the method decides. In `~/code/web`, save the page that uses them as `stamps.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Stamps</title>
  <script src="htmx.min.js"></script>
</head>
<body>
  <h1>Stamps</h1>
  <p><button hx-post="/stamps" hx-target="#total">Stamp</button>
     <output id="total" hx-get="/stamps" hx-trigger="load"></output></p>
</body>
</html>
```

Stop any `http.server` that still holds port 8000 with `Ctrl+C`. Start the app in one terminal, and ask it from a second:

```bash
cd ~/code/shelf-server
uv run uvicorn stamps:app
```

```bash
curl -i http://127.0.0.1:8000/stamps
curl -X POST http://127.0.0.1:8000/stamps
```

```output
HTTP/1.1 200 OK
date: Thu, 31 Dec 2026 12:59:14 GMT
server: uvicorn
content-length: 9
content-type: text/html; charset=utf-8

Stamps: 0
Stamps: 1
```

`curl -i` shows the head of the answer. Your function returned nine characters, with no newline at the end, so your prompt follows them on the same line. Everything above them was written by uvicorn and FastAPI: the status line, the length, the type. The POST ran the other function, and the number went up.

Now the case that surprises. Open `http://127.0.0.1:8000/stamps.html` in Firefox. Predict what the page says before you touch it. It says `Stamps: 1`: the stamp that curl made. Press the button three times, and reload: `Stamps: 4`. In the lesson on modules a reload set the count to zero, because the number lived in a variable of the page. This number lives in a variable of the server, one for everybody. Firefox, curl and a second tab all see and change the same count. Stop the server with `Ctrl+C` and start it again: `Stamps: 0`. A variable of the server lives as long as the server's process, and no longer.

## deeper
One press of the button, through the three layers:

```picture
 Firefox                    uvicorn               stamps.py

 POST /stamps HTTP/1.1  ->  reads the request ->  POST and /stamps:
 HX-Request: true           from the socket       stamp() is called
                                                  and returns
                                                  "Stamps: 2"
 HTTP/1.1 200 OK        <-  writes the head   <-  HTMLResponse sets
 content-type: text/html    and the body          type and length
 content-length: 9

 Stamps: 2
 htmx puts it inside #total
```

The app is a list of entries, each a method, a path and a function, in the order the file made them. For a request the list is walked from the top, and the first entry that fits answers. A path that no function has falls through to the mount, which fits everything. That is why the mount stands last: a function written under it is never reached. A path with a function but the wrong method gets `405 Method Not Allowed`, and a path that is neither a function nor a file gets a 404.

Where does state belong? You have now seen three places. A variable of the page dies with a reload. A variable of the server is shared by everyone and dies with a restart. A row in the database survives both, which is why `app.py` in the exercise keeps nothing in memory and asks PostgreSQL at every request.

The variable has a second fault. uvicorn can take a new request while an older one is still being answered, and FastAPI runs each plain `def` in a thread of a pool. Two requests then run `state["stamps"] += 1` side by side: the race of the lesson on threads. A database was built for many writers at once, with transactions.

`escape` is to HTML what the placeholder is to SQL and `textContent` to the DOM. In all three, text from outside is about to be put into a language that would parse it. A title of `<b>Kokoro` shows what happens without it: the parser opens a `b`, never finds its end, and by the repair rule you know it opens the `b` again for every item that follows.

A path can hold a value. `@app.get("/books/{book_id}")` above `def one(book_id: int)` hands the function that part of the path as an int. For `/books/abc` the function is not called at all, and FastAPI answers `422` with a note that says which value was wrong. The type hint is checked here, by the library.

When a function raises an exception, the answer is `500 Internal Server Error` and the traceback is in uvicorn's terminal. htmx swaps nothing for a 4 or a 5, so the page shows an empty list and the terminal shows why.

## exercise
Work in `~/code/shelf-server`. If psql cannot connect, start the database first with `sudo sv up postgresql18`.

1. Write `app.py`. Import `escape`, `psycopg`, `FastAPI`, `HTMLResponse` and `StaticFiles`, and make the app. Put the query of `progress.py` from `~/code/sql` into a string named `query`. Write `books()` for a GET of `/books`: it connects with `psycopg.connect("host=/tmp")`, and returns one line for each row, like `<li>Kokoro, Natsume Soseki: 50 %</li>`, or `not started` when the percent is None, joined by `"\n"`. Escape the title and the author. End with the mount line of the example.
2. Stop the stamps server and start yours: `uv run uvicorn app:app`. Predict the three lines, then run `curl -s http://127.0.0.1:8000/books`.
3. Make the site ask. In `~/code/web/index.html`, give the list two attributes: `<ul id="books" hx-get="/books" hx-trigger="load"></ul>`. In `main.js`, delete everything from the line `function line(book) {` to the end, and delete the file `books.json`: the database is the one place of truth now. Open `http://127.0.0.1:8000` and read the server's terminal. Which request came last?
4. Change the data and predict. In psql, run the statement below, and reload the page. What does Kokoro's line say? Did the server need a restart?
5. Attack your page. In psql: `UPDATE shelf.books SET title = '<b>Kokoro' WHERE title = 'Kokoro';`. Predict, then reload. Then take both `escape` calls out of `app.py`, restart the server, and reload. What is bold? Put them back and restart.
6. Predict the status, then run `curl -si -X POST http://127.0.0.1:8000/books | head -n 1`.
7. Run `psql -q -f ~/code/sql/bookshelf.sql`: the shelf is back to its three books.

```sql
INSERT INTO shelf.reads (book_id, page)
VALUES ((SELECT id FROM shelf.books WHERE title = 'Kokoro'), 150);
```

```hint
The loop of progress.py is the loop you need, with append in place of print. For step 3, the page has to arrive and be parsed before htmx can see the attribute. For step 5, the b is never closed: think of the repair rule for an em that is still open when its paragraph ends.
```

```answer
1. app.py:

from html import escape

import psycopg
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

query = """
SELECT b.title, a.name, max(r.page) * 100 / b.pages
FROM shelf.books b
JOIN shelf.authors a ON a.id = b.author_id
LEFT JOIN shelf.reads r ON r.book_id = b.id
GROUP BY b.id, a.id
ORDER BY b.title
"""


@app.get("/books", response_class=HTMLResponse)
def books():
    items = []
    with psycopg.connect("host=/tmp") as conn:
        for title, author, percent in conn.execute(query):
            if percent is None:
                done = "not started"
            else:
                done = f"{percent} %"
            line = f"{escape(title)}, {escape(author)}: {done}"
            items.append(f"<li>{line}</li>")
    return "\n".join(items)


app.mount("/", StaticFiles(directory="../web", html=True))

2. <li>Kokoro, Natsume Soseki: 50 %</li>
   <li>The Sound of Waves, Yukio Mishima: not started</li>
   <li>The Tale of Genji, Murasaki Shikibu: 10 %</li>

3. main.js is back to its first eight lines, the stamp. On a
   first load the terminal shows GET / and then the stylesheet,
   htmx.min.js, main.js and the seal. Later loads show fewer of
   these, some with a 304, because Firefox keeps copies. GET
   /books comes after them every time, with a 200: it is never
   kept, and the page had to be parsed and htmx had to run
   before anything could ask for the list. The files fell
   through to the mount, and one request reached your function.

4. Kokoro, Natsume Soseki: 60 %. No restart: books() asks the
   database at every request. A change to app.py is different:
   uvicorn read the file once, when it started.

5. With escape the line reads <b>Kokoro, Natsume Soseki: 60 %
   with the signs shown, and nothing is bold: the server sent
   &lt;b&gt;Kokoro. Without escape the whole list is bold. The
   parser opened a b in the first item and, since it was never
   closed, opened it again for the two items after it. A title
   could as well hold a script.

6. HTTP/1.1 405 Method Not Allowed. The path has a function,
   but only for GET.
```

## quiz
```quiz
q: A FastAPI function for `/books` returns a string of `li` lines, and the page's list has `hx-get="/books" hx-trigger="load"`. Follow one opening of the page: which requests are made, in which order, and who answers each?
a: First the browser asks for the page and then for its stylesheet, scripts and pictures. No function has those paths, so the mounted static files answer them. When htmx has loaded it finds the attribute and sends a GET for `/books`. That path has a function, which asks the database and returns the lines, and htmx puts them inside the list.
```

```quiz
q: A server keeps a counter in a Python variable and a page shows it. A reload of the page keeps the count, but a restart of the server resets it. Explain both, and name the place for a count that must survive.
a: The variable belongs to the server's process, not to the page: a reload builds a new page and asks the same process again. A restart starts a new process with fresh variables. A value that must survive goes into the database, which keeps it on the disk.
```

```quiz
q: A Python web function builds `f"<li>{title}</li>"` from a database row, and one title is `<b>Kokoro`. What does the browser do with the list, and which function prevents it?
a: It parses the title as HTML: a `b` element opens and is never closed, so that item and the items after it are bold. A title could hold a script in the same way. `html.escape(title)` turns `<` into `&lt;`, and the browser shows the signs as text.
```

```quiz
q: In a FastAPI app, why does the line `app.mount("/", StaticFiles(...))` stand at the end of the file, after every function with a path of its own?
a: The app tries its entries in the order they were made and stops at the first that fits. A mount at `/` fits every path. Placed first, it would answer every request by looking for a file, and no function below it would ever be called.
```

```quiz
q: A page should let a visitor change something on the server, such as adding a stamp. Why is that request a POST and not a GET?
a: A GET means "give me" and must change nothing, because browsers repeat GETs freely: on a reload, from the history, or to fetch a page ahead of time. A POST means "take this". The browser does not repeat it without asking, and a server ties the changing function to that method only.
```

```quiz
q: A server function that worked yesterday now gives an empty list on the page, and nothing on the page says why. Where do you look, and why does the page stay silent?
a: In the terminal of the server and with `curl -i` on the path. An exception in the function gives a 500, and the traceback is printed where the server runs. htmx swaps nothing into the page for a status of class 4 or 5, so the list stays as it was: empty.
```

## mistakes
- The mount line above a function. The static files answer first, with a 404, and the function is never called. The mount is the last line.
- "address already in use" at the start. Another server still holds port 8000, often `python3 -m http.server`. Stop it with `Ctrl+C` in its terminal.
- Changing `app.py` and reloading the page. uvicorn read the file when it started. Stop it and start it again.
- Running `uvicorn` without `uv run`. The shell does not find it, because uv keeps it inside the project. Start it with `uv run`, in the project's folder.
- A value put into HTML without `escape`. Every value that comes from outside is escaped, the ones you typed yourself included.

## recap
- uvicorn speaks HTTP on the socket, and FastAPI calls the function that fits the method and the path. Your function only returns the body.
- For htmx the body is a piece of HTML, built on the server and escaped value by value.
- Paths with no function fall through to the mounted folder, so the mount comes last.
- State lives in the page, in the server's process or in the database, and only the database survives a reload and a restart.
- A GET reads and may be repeated. A POST changes.

## next
Next: the server's counter was one for everybody, so cookies show how a server tells one browser from the next.
