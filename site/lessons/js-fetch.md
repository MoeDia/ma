---
id: js-fetch
title: Fetch reads your books
part: programming
order: 1070
minutes: 28
needs: [js-first-module, json-and-csv]
---
## idea
Your pages carry their data inside them: a title in the HTML, a list in a module. Real data lives elsewhere, in a file or a database on the server, and it changes. A link can get it only by loading a whole new page. The problem: how does a script ask the server for more after the page is there, and put the answer into the tree?

```term fetch
the function with which a script makes an HTTP request. `fetch("books.json")` completes the relative URL from the page's address, sends a GET, and at once returns a promise for the response.
```

The request is the one you typed by hand: a request line, headers, an empty line. The answer takes time, hence the promise, and `await` steps aside until it is there.

```term response
the object that the promise of `fetch` is fulfilled with, as soon as the head of the answer has arrived. `response.status` is the status code, `response.headers` holds the header lines, and `response.ok` is true for a status from 200 to 299.
```

The body may still be on its way. `await response.json()` waits for the rest and reads it as JSON: an array for a list, an object for a dictionary, `null` for None. `await response.text()` gives the body as a string.

A 404 is an answer, complete and honest, so the promise is fulfilled all the same. `fetch` rejects only when no answer can be had: no server is listening, or the script may not read the answer. So a script checks `response.ok` itself. `throw new Error("...")` is JavaScript's `raise`.

```term same-origin policy
the browser's rule that a script may read answers only from the origin of its own page. A request to another origin is sent, but the answer is kept from the script unless that server allows it with a header.
```

The last step is to put the data into the tree, and it holds the trap of this lesson. Data is text from somewhere else. `textContent` puts it into the page as text. `innerHTML` hands it to the HTML parser, and every tag in it becomes an element.

```term XSS
cross-site scripting: text from someone else that ends up running as code in your page, with all the rights of your own script.
```

## example
In `~/code/web`, write `books.json`, the page you reached in each book:

```text
[
  {"title": "Kokoro", "author": "Natsume Soseki",
   "pages": 248, "read": 124},
  {"title": "The Tale of Genji", "author": "Murasaki Shikibu",
   "pages": 970, "read": 97},
  {"title": "The Sound of Waves", "author": "Yukio Mishima",
   "pages": 175, "read": null}
]
```

Serve the folder with `python3 -m http.server 8000 --bind 127.0.0.1`. `fetch` is part of node as well, so first watch it without a page. In `~/code/js`, save `fetch.mjs`:

```js
const response = await fetch("http://127.0.0.1:8000/books.json");
console.log(response.status, response.ok);
console.log(response.headers.get("content-type"));
const books = await response.json();
console.log(books.length, books[0].title);
```

```bash
node fetch.mjs
```

```output
200 true
application/json
3 Kokoro
```

Two awaits, two arrivals: first the head, with the status and the type that the server gave the file, then the body, turned into an array of three objects. The server's terminal shows the request like any other, `"GET /books.json HTTP/1.1" 200`.

Now the case that surprises. Change the path to `/nothing.json`. Predict: which line of the program fails?

```output
404 false
text/html;charset=utf-8
SyntaxError: Unexpected token '<', "<!DOCTYPE "... is not valid JSON
```

The last line stands among others about node. `fetch` did not fail. The server answered, and its answer was "no such path", with the small HTML page you saw when you asked by hand. The promise was fulfilled, the first two prints ran, and the error came from `response.json()`, which met a `<` where JSON begins with `[` or `{`. The message blames the JSON and says nothing of the 404. This is why the status is checked before the body is read.

## deeper
One fetch, and what crosses the socket:

```picture
 the script                       the server

 fetch("books.json") --------->   GET /books.json HTTP/1.1
   gives a pending promise        Host: 127.0.0.1:8000
   and the script steps aside     (empty line)

                     <---------   HTTP/1.0 200 OK
 await: the response is there     Content-type: application/json
   status, ok, headers            Content-Length: 270
                                  (empty line)
                     <---------   [ {"title": "Kokoro", ...
 await response.json()            270 bytes
   gives the array
```

The head ends at the empty line, and that is when the first promise is fulfilled. The body ends when `Content-Length` bytes have come, and that is the second. A body is a stream and can be read once: a second `response.json()` is an error. `json()` does not look at `Content-Type`. It parses whatever the bytes are.

The same-origin policy can be seen on this PC, because `localhost` and `127.0.0.1` are two host names for the same server, and so two origins. A page from `http://127.0.0.1:8000` that fetches `http://localhost:8000/books.json` gets a rejected promise. The server's terminal still shows the request with a 200. The browser asked, the server answered, and the browser kept the answer from the script. node has no page and no origin, and the same fetch works there.

The rule protects the person at the browser, not the server. Without it, any page you open could use your browser to read pages that only you can reach, a page inside your home network for one, and send what it read to its maker. A server gains nothing from the rule. As with forms, anybody can send it a request with another program.

`innerHTML` is the HTML parser, called by a script. Give it `<img src=x onerror=alert(1)>` and it builds an `img` element. The picture `x` cannot be loaded, and the `onerror` attribute holds JavaScript to run in that case. Data has become a program. It is SQL injection once more: text from outside, pasted into a language. `textContent` is the placeholder of this world, because it never parses.

`fetch` is not limited to GET. A second argument sets the rest of the request: `fetch("/add", { method: "POST", body: "title=Kokoro" })`.

## exercise
Work in `~/code/web`, with the server running. Your page gets a reading list.

1. In `index.html`, in `main` under the paragraph with the stamp, add `<h2>Reading</h2>` and `<ul id="books"></ul>`.
2. At the end of `main.js`, write a function `line(book)` that returns text like `Kokoro, Natsume Soseki: 50 %`, or `not started` in place of the percent when `book.read` is `null`. Then fetch `books.json`, throw an Error that names the status when the response is not ok, read the body, and append one `li` for each book to the list. Predict the third line, then reload.
3. Run `mv books.json books.txt` and reload. Read the console. Predict: does the stamp still count? Then delete the three lines of the check, reload, and compare the two messages. Put the check back and rename the file back.
4. Attack your own page. In `books.json`, make Kokoro's title `<img src=x onerror=alert(1)>`. Predict what the list shows, and reload. Then change `textContent` to `innerHTML` in `main.js` and reload. Whose code ran? Undo both.
5. Change one thing and predict. In the console, type `await fetch("http://localhost:8000/books.json")`. What does the console say, and what does the server's terminal say?
6. In `~/code/js`, copy `fetch.mjs` to `other.mjs`, put `localhost` in place of `127.0.0.1`, and run it. Why does node succeed where the page failed?
7. Start `form_server.py` in `~/code/python`. In `~/code/js`, write `post.mjs`: fetch `http://127.0.0.1:8001/add` with the method POST and the body `title=Kokoro&pages=248`, and print the status and `await response.text()`. Read the server's terminal, then stop that server.

```hint
The function is the one from progress.mjs, with the author added. For step 3, ask which lines of main.js had already run when the error was thrown. For step 5, the page's origin is http://127.0.0.1:8000: is localhost the same host name? For step 6, ask whom the rule protects.
```

```answer
1 and 2. In index.html:

    <h2>Reading</h2>
    <ul id="books"></ul>

The end of main.js:

function line(book) {
  if (book.read === null) {
    return `${book.title}, ${book.author}: not started`;
  }
  const percent = Math.floor(book.read * 100 / book.pages);
  return `${book.title}, ${book.author}: ${percent} %`;
}

const response = await fetch("books.json");
if (!response.ok) {
  throw new Error(`books.json: ${response.status}`);
}
const books = await response.json();
const list = document.querySelector("#books");
for (const book of books) {
  const item = document.createElement("li");
  item.textContent = line(book);
  list.append(item);
}

The page lists:
Kokoro, Natsume Soseki: 50 %
The Tale of Genji, Murasaki Shikibu: 10 %
The Sound of Waves, Yukio Mishima: not started

3. The list is empty, and the console says
   Uncaught Error: books.json: 404
   in your own words. The stamp still counts: its listener was
   added above the fetch, before the module stopped. Without
   the check the console says
   Uncaught SyntaxError: JSON.parse: unexpected character at
   line 1 column 1 of the JSON data
   which is true and points the wrong way: the JSON is fine,
   the file is missing.

4. With textContent the first line of the list reads
   <img src=x onerror=alert(1)>, Natsume Soseki: 50 %
   with every sign shown as text. With innerHTML a box appears
   that says 1. Code from a data file ran in your page. It
   could have read everything on the page and fetched anything
   your page may fetch.

5. Uncaught TypeError: NetworkError when attempting to fetch
   resource. A second line says that the same origin policy
   disallows reading the resource, and ends with Status code:
   200. The server's terminal shows the request with a 200. It
   was sent and answered. Only the reading was refused, because
   localhost is another host name than 127.0.0.1 and so another
   origin.

6. 200 true, and the rest as before. The rule belongs to the
   browser and guards the person who uses it. node is a program
   you run yourself, like curl, and has no page whose origin
   could differ.

7. post.mjs:

   const response = await fetch("http://127.0.0.1:8001/add", {
     method: "POST",
     body: "title=Kokoro&pages=248",
   });
   console.log(response.status, await response.text());

   It prints 200 got it. The server's terminal shows the request
   line POST /add HTTP/1.1, the headers that node added, and
   body: title=Kokoro&pages=248
   A script wrote the request that the form wrote before.
```

## quiz
```quiz
q: A script runs `const response = await fetch("list.json")` and the file does not exist on the server. Does the `await` throw an error? Explain, and say how the script should notice.
a: No. The server answered with a 404, which is a complete response, so the promise is fulfilled. `fetch` rejects only when no readable answer came at all. The script notices through `response.ok`, which is false for a 404, or through `response.status`.
```

```quiz
q: Reading data with `fetch` in JavaScript takes two awaits: `await fetch(url)` and then `await response.json()`. What arrives at each?
a: The first is fulfilled when the head of the HTTP response has arrived: the status line and the headers. The body may still be on its way. The second waits for the whole body and parses it as JSON into arrays, objects and values.
```

```quiz
q: A page writes a book title from a JSON file into a list with `item.innerHTML = title`. One title is `<img src=x onerror=alert(1)>`. What happens, and what is the safe way?
a: `innerHTML` parses the text as HTML, so an `img` element is made, its picture fails to load, and the script in `onerror` runs inside the page: data became code, which is XSS. `item.textContent = title` puts the same characters into the page as text and never parses them.
```

```quiz
q: A page from `http://127.0.0.1:8000` fetches a file from `http://localhost:8000`, the same server, and the promise is rejected. The server's log shows the request, answered with 200. What happened?
a: The two addresses differ in the host name, so they are two origins. The browser sent the request and received the answer, but the same-origin policy keeps an answer from another origin away from the script, unless that server allows it with a header.
```

```quiz
q: The same-origin policy stops a page's script from reading answers from other origins. A command-line program such as curl or node can fetch the same address freely. Why is that no hole in the rule?
a: The rule protects the person using the browser: a page from a stranger must not use their browser, with its place in their network, to read things for the stranger. A program you run yourself acts for you, and a server must check every request anyway, whatever program sent it.
```

```quiz
q: A script calls `response.json()` on the answer to a failed request and gets a SyntaxError about an unexpected `<`. Where does the `<` come from?
a: From the server's error page. The answer to a missing path is a 404 with a small HTML document as its body, and `json()` parses whatever the body is. HTML begins with `<`, which is no JSON. Check `response.ok` before reading the body.
```

## mistakes
- Believing that a fulfilled `fetch` means success. It means an answer came. Check `response.ok`.
- `response.json` without the brackets, or without `await`. The first names the method and never calls it, the second gives a promise. Write `await response.json()`.
- `innerHTML` for data. Any tag in the data becomes an element, and can run code. Use `textContent`.
- Single quotes in a JSON file, or a comma after the last item. `json()` fails with a SyntaxError: JSON wants double quotes and no comma at the end.
- Opening the page as `localhost:8000` in one place and `127.0.0.1:8000` in another. They are two origins, and a fetch from one to the other is refused. Use one of them throughout.

## recap
- `fetch` makes an HTTP request from a script and gives a promise for the response.
- The promise is fulfilled for every answer, a 404 included: check `response.ok`, then read the body with a second `await`.
- A script may read answers only from its own page's origin, a rule of the browser that guards its user.
- Data goes into the tree with `textContent`. `innerHTML` parses it, and parsed data can run.

## next
Next: htmx, a script that makes such requests for you, told what to do by attributes in the HTML.
