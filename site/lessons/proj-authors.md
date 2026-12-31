---
id: proj-authors
title: Project: the authors, live
part: programming
order: 1100
minutes: 30
needs: [htmx-fastapi, proj-shelfpage]
---
## idea
Your shelf page shows three cards that you typed by hand. The same books are rows in the `shelf` schema of your database. Two copies of one fact drift apart: add a book in psql, and the page knows nothing of it. This project gives the shelf page one part that cannot drift: a card that lists the authors, counted by the database every time the page opens.

No piece of it is new. The work is to join pieces from four earlier lessons into one chain, and to know which link to look at when the chain breaks.

1. The question, in SQL: every author with the number of their books and the pages of all of them, the most pages first.
2. The answer, in Python: a second function in `app.py`, `authors()`, for the path `/authors`. It returns one `li` for each row.
3. The place: the new function stands above the `app.mount` line.
4. The page: `shelf.html` loads htmx and gets a fourth card, with an empty list that asks for `/authors` as the page loads.

Piece 3 is the one that goes wrong most often, so here is its mechanism.

```term route
one entry in the app's list of paths: a path such as `/authors` and the function that answers it. `@app.get("/authors")` puts a new entry at the end of that list.
```

An app is a list of routes. For each request the server walks the list from the top and stops at the first entry that says "mine". An entry made with `@app.get("/authors")` says it for that one path.

```term mount
an entry in the list of routes that hands every path below its own to another app. `app.mount("/", StaticFiles(...))` hands every path there is to `StaticFiles`, which looks for a file of that name.
```

The mount at `/` says "mine" to everything. An entry that stands after it in the list is never asked.

Each layer does the work it is best at. The database joins, counts and sorts. Python turns each row into a line of HTML and escapes the name. htmx puts the lines into the page. The page itself stays plain HTML, with no script of yours.

## example
The list of routes can be printed. Work in the folder of your server, where uv keeps FastAPI. Save this as `order.py`:

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()


@app.get("/early")
def early():
    return "above the mount"


app.mount("/", StaticFiles(directory="../web", html=True))


@app.get("/late")
def late():
    return "under the mount"


for route in app.routes:
    print(type(route).__name__, repr(route.path))
```

```bash
cd ~/code/shelf-server
uv run python3 order.py
```

```output
Route '/openapi.json'
Route '/docs'
Route '/docs/oauth2-redirect'
Route '/redoc'
APIRoute '/early'
Mount ''
APIRoute '/late'
```

`app.routes` is a plain Python list, in the order the lines of the file ran. The first four entries are FastAPI's own: pages that describe the app. Then come yours. The mount shows an empty path: it is compared with the start of a path, and every path starts with nothing.

Predict what the two paths answer. Stop your own server with `Ctrl+C` if it runs, then start this app in one terminal and ask from a second:

```bash
uv run uvicorn order:app
```

```bash
curl -s localhost:8000/early
curl -s localhost:8000/late
```

```output
"above the mount"
{"detail":"Not Found"}
```

`/early` stands before the mount in the list and was reached. For `/late` the walk stopped at the mount. `StaticFiles` looked for a file called `late` in `../web`, found none, and answered 404. The function `late` exists and is in the list, and no request can ever get to it. No error says so, neither when the file is read nor when the server starts.

Stop the server with `Ctrl+C`. The file `order.py` can stay or go; nothing uses it.

## deeper
One opening of the finished shelf page, from left to right:

```picture
 Firefox                app.py under uvicorn        PostgreSQL
 -------                --------------------        ----------
 GET /shelf.html  --->  /books    not mine
                        /authors  not mine
                        mount     mine: the file
                  <---  200, the page
 four more GETs: two stylesheets, htmx.min.js, the seal.
 All four fall through to the mount.

 htmx meets hx-trigger="load"
 GET /authors     --->  /books    not mine
                        /authors  mine: authors()
                          by_author   --------->   join, group, sort
                                      <---------   three rows
                          escape, one li a row
                  <---  200, text/html, three lines
 htmx puts the lines
 inside ul#authors
```

Six requests, two programs that answer, and two kinds of socket: Firefox to uvicorn over TCP, and `authors()` to PostgreSQL over the socket file in `/tmp`. Firefox may add a seventh request, for `/favicon.ico`, the small picture of a tab. There is no such file, so the mount answers 404. The page arrives complete except for one list, and the list arrives a moment later. On this PC you cannot see the gap. On a slow line the card stands empty first.

When the card stays empty, test the links one at a time, from the far end, as you did when you bisected a bug. Does the query give rows in psql? Does `curl -s localhost:8000/authors` give `li` lines? Does the server's terminal show a `GET /authors` when the page loads, and with which status? The first link that fails is the one to repair. htmx does not put a 404 or a 500 into the page, so a broken route looks the same as an empty table until you ask with curl.

Where data crosses into another language, it must be made safe for that language. A name goes into SQL through a placeholder, and into HTML through `escape`. Both are the same rule: text from outside must stay text.

A change to the data needs no restart: `authors()` asks the database again on every request. A change to `app.py` does, because uvicorn read the file once, when it started.

The limit of this project: `authors()` opens a new connection for every request and closes it again. For one reader that costs nothing you can feel. A busy site keeps a few connections open and lends them out, the same idea as the pool of threads you met before.

## exercise
Work in `~/code/shelf-server`. If psql cannot connect, start the database first with `sudo sv up postgresql18`.

1. Piece 1, the question. Predict the rows first: the shelf holds three authors with one book each. In `app.py`, under `query`, write a second string, `by_author`. Select `a.name`, `count(b.id)` and `sum(b.pages)` from `shelf.authors a` with a LEFT JOIN to `shelf.books b`. Group by `a.id`. Order by the sum, the largest first and NULLs last, then by name. Paste the query into psql to see its rows.
2. Pieces 2 and 3, the answer and its place. Above the `app.mount` line, write `authors()` under `@app.get("/authors", response_class=HTMLResponse)`. It connects as `books()` does and loops over the rows. A line reads `<li>Natsume Soseki: 1 book, 248 pages</li>`. Write `books` for more than one, and `no books yet` for none. Escape the name. Start the server with `uv run uvicorn app:app` and ask `curl -s localhost:8000/authors`.
3. Piece 4, the page. In `~/code/web/shelf.html`, copy the htmx `script` line from the head of `index.html` into the head. After the third card add a fourth `article`: an `h2` that says Authors, and `<ul id="authors" hx-get="/authors" hx-trigger="load"></ul>`. Open `http://localhost:8000/shelf.html` in Firefox.
4. Change the data and predict. In psql, add the book Botchan, 176 pages, by Natsume Soseki, with the author's id found by a subquery. Reload the page without touching the server. Which card changes, and what does it say? What does the row of cards above it show?
5. Predict the new line, then run `INSERT INTO shelf.authors (name) VALUES ('Sei Shonagon');` and reload. What would the line say with `count(*)`? Would there be a line at all with a plain JOIN?
6. Break it on purpose. Predict what `/authors` answers and what the card shows when the whole function, with its `@app.get` line, stands under the `app.mount` line. Move it there, restart the server, look, and move it back.
7. Run `psql -q -f ~/code/sql/bookshelf.sql`: the shelf is back to its three books.

```hint
A LEFT JOIN keeps an author with no book, as one row whose book
columns are NULL. count(b.id) counts only the rows where b.id is
not NULL, and sum over nothing is NULL, which Python reads as
None. For step 6, think of the list of routes and where the walk
stops.
```

```answer
The new parts of app.py. The imports, query, books() and the
mount line stay as they are, and the mount stays last.

by_author = """
SELECT a.name, count(b.id), sum(b.pages)
FROM shelf.authors a
LEFT JOIN shelf.books b ON b.author_id = a.id
GROUP BY a.id
ORDER BY sum(b.pages) DESC NULLS LAST, a.name
"""


@app.get("/authors", response_class=HTMLResponse)
def authors():
    items = []
    with psycopg.connect("host=/tmp") as conn:
        for name, count, pages in conn.execute(by_author):
            if count == 0:
                line = "no books yet"
            elif count == 1:
                line = f"1 book, {pages} pages"
            else:
                line = f"{count} books, {pages} pages"
            items.append(f"<li>{escape(name)}: {line}</li>")
    return "\n".join(items)

2. curl prints:
   <li>Murasaki Shikibu: 1 book, 970 pages</li>
   <li>Natsume Soseki: 1 book, 248 pages</li>
   <li>Yukio Mishima: 1 book, 175 pages</li>

3. In the head of shelf.html, the script line of index.html,
   with its integrity hash. In main, after the third card:

    <article>
      <h2>Authors</h2>
      <ul id="authors" hx-get="/authors" hx-trigger="load"></ul>
    </article>

   The card takes the free fourth place in the grid.

4. INSERT INTO shelf.books (title, author_id, pages)
   VALUES ('Botchan',
           (SELECT id FROM shelf.authors
            WHERE name = 'Natsume Soseki'),
           176);

   The Authors card changes: Natsume Soseki: 2 books, 424 pages,
   still second, because 424 is less than 970. No restart was
   needed: the function asks the database on every request. The
   three cards above do not change. They are text in shelf.html,
   a copy made by hand, and no query fills them.

5. A last line: Sei Shonagon: no books yet. The LEFT JOIN keeps
   the author as one row of NULLs, count(b.id) is 0, the sum is NULL and
   sorts last. With count(*) that one row would be counted and
   the line would read "1 book, None pages". With a plain JOIN
   the author would have no row and no line.

6. curl -s localhost:8000/authors prints {"detail":"Not Found"},
   and the card shows its heading and an empty list. The walk
   through the routes stops at the mount, StaticFiles finds no
   file named authors, and htmx puts no 404 into a page. To see
   the order of your routes:
   grep -n -e '@app' -e 'app.mount' app.py
```

## quiz
```quiz
q: A FastAPI app has `app.mount("/", StaticFiles(directory="../web"))` on line 20 and a function under `@app.get("/authors")` on line 25. What does a request for `/authors` get, and why?
a: A 404. The app keeps its routes in a list, in the order the lines ran, and walks it from the top for each request. The mount at `/` takes every path, so the walk stops there. StaticFiles looks for a file called `authors`, finds none and answers 404. The function below is never reached. Put every route above the mount.
```

```quiz
q: A page fills a list with htmx from a route that reads a PostgreSQL table. You add a row in psql. Must you restart the web server before the page shows it? And after you edit the Python file of the route?
a: No restart for the row: the function runs its query again on every request, so a reload of the page shows the new row. A restart is needed after editing the Python file, because the server read the file once, when it started, and runs the functions it made then.
```

```quiz
q: An author has no books. A query joins `authors a` to `books b` with a LEFT JOIN, groups by `a.id`, and selects `count(b.id)` and `sum(b.pages)`. What does Python receive for the two values, and what would it receive with `count(*)`?
a: 0 and None. The LEFT JOIN keeps the author as one row whose book columns are NULL. `count(b.id)` counts only rows where `b.id` is not NULL, so 0. A sum over no values is NULL, which psycopg hands over as None. `count(*)` counts rows, and there is one row, so it would say 1.
```

```quiz
q: A card on a page is filled by htmx with `hx-get="/authors"`, and it stays empty. Name three checks, in an order that finds the broken part fastest.
a: Start at the far end and come nearer. Run the query in psql: are there rows? Ask the route by itself with `curl -s localhost:8000/authors`: does it print the lines, or a 404 or 500? Then watch the server's terminal while the page loads: is there a GET for the path, and with which status? The first check that fails names the broken link: the query, the route, or the page's attributes.
```

```quiz
q: A Python function builds `f"<li>{name}</li>"` from a name read out of a database and returns it as HTML. Why is that unsafe even though the name came from your own database, and what is the repair?
a: The browser reads the answer as HTML, so a name that holds `<` becomes an element, and a name with a script in it runs in the page. Where the text was stored does not matter; somebody typed it once. `escape(name)` from Python's `html` module turns `<`, `>`, `&` and quotes into text. It is the same rule as a placeholder in SQL: data must stay data when it crosses into another language.
```

## mistakes
- Writing the new route under `app.mount`. `/authors` answers 404, the card stays empty, and nothing reports an error. Routes are tried in the order they were made, so the mount goes last.
- Editing `app.py` and reloading the page without restarting uvicorn. The old functions still run. Stop the server with `Ctrl+C` and start it again.
- Using `count(*)` with the LEFT JOIN. An author without books shows as 1 book. Count a column of the joined table, `count(b.id)`.
- Putting the name into the f-string without `escape`. A name that holds `<` breaks the list, and could run a script. Escape everything that comes from outside the program.
- Forgetting the htmx `script` line in `shelf.html`. The attributes are then plain text that no program reads, and the list stays empty with no request in the server's terminal. Every page that uses `hx-` attributes loads htmx itself.

## recap
- An app is a list of routes walked from the top; a mount at `/` takes every path, so it stands last.
- The database counts and sorts, Python makes HTML from rows and escapes it, htmx puts it in the page.
- A route that queries on every request shows new data at once; new code needs a restart.
- Test a chain link by link from the far end: psql, then curl, then the server's terminal.
- Text typed into a page by hand is a copy and goes stale; text asked from the database does not.

## next
Next, you measure the site: what the browser must fetch before it can draw, how many bytes that is, and what a screen reader is given in place of the picture.
