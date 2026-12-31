---
id: cookies-sessions
title: How a site remembers you: cookies
part: programming
order: 1092
minutes: 30
needs: [htmx-fastapi]
---
## idea
The stamp counter of your server was one number for everybody. To count for each visitor, the server must know, when a request arrives, whether it has met this visitor before. Nothing in HTTP says so. Each request stands alone: a method, a path, some headers. Two requests from one browser and two requests from two browsers look alike. The address they come from is no help, since a whole household shares one. The problem: how does a server recognise the next request of the same browser?

It hands the browser a note and asks to get it back.

```term cookie
a small text of the form `name=value` that a server gives a browser in a response header, `Set-Cookie: name=value`. The browser stores it under the server's host name and sends it back in a request header, `Cookie: name=value`, with every later request to that host.
```

That is all a cookie is: two headers, and a browser that carries the text. The server remembers nothing. The browser reminds it each time.

A note that travels through the visitor's hands can be read and rewritten by the visitor. So a careful server writes nothing on it that matters.

```term session
what a server remembers about one visitor between requests. It is kept on the server, under a long random number, the session id, and the cookie carries only that id.
```

The id is the key to a drawer. Whoever shows the key gets the drawer, so the id must be impossible to guess and hard to steal. Three attributes, written after the value in `Set-Cookie`, each close one way of stealing or misusing it. `HttpOnly` hides the cookie from scripts. `Secure` keeps it off plain HTTP. `SameSite` keeps it out of requests that a page of another site makes.

A login works the same way. The server checks the password once, and notes in the session who you are.

## example
In `~/code/python`, write `cookie_server.py`. It is `tiny.py` with three changes: it collects the cookies of the request into a dictionary, it counts in a cookie named `stamps`, and it answers only the path `/`.

```python
import socket


def cookies(value):
    pairs = {}
    for part in value.split(";"):
        name, sign, text = part.strip().partition("=")
        pairs[name] = text
    return pairs


door = socket.create_server(("127.0.0.1", 8001))
while True:
    talk, caller = door.accept()
    reader = talk.makefile("rb")
    first = reader.readline().decode()
    found = {}
    while True:
        line = reader.readline().decode()
        if line in ("\r\n", ""):
            break
        name, colon, value = line.partition(":")
        if name.lower() == "cookie":
            found = cookies(value)
    print(first.strip(), found)
    head = "HTTP/1.0 404 Not Found\r\n"
    body = b"no such path\n"
    if first.split()[1:2] == ["/"]:
        stamps = int(found.get("stamps", "0")) + 1
        body = f"Stamps: {stamps}\n".encode()
        head = "HTTP/1.0 200 OK\r\n"
        head += f"Set-Cookie: stamps={stamps}\r\n"
    head += "Content-Type: text/plain\r\n"
    head += f"Content-Length: {len(body)}\r\n\r\n"
    talk.sendall(head.encode() + body)
    talk.close()
```

Run `python3 cookie_server.py`, and ask from a second terminal:

```bash
curl -v http://127.0.0.1:8001/
```

Among curl's own lines:

```output
> GET / HTTP/1.1
> Host: 127.0.0.1:8001
> User-Agent: curl/8.24.0
> Accept: */*
>
< HTTP/1.0 200 OK
< Set-Cookie: stamps=1
< Content-Type: text/plain
< Content-Length: 10
<
Stamps: 1
```

The server handed over a note. Run the same command again: `Stamps: 1` again, and no `Cookie` line in the request. curl carries nothing back unless it is given a file to keep cookies in. `-c` names the file to write them to, and `-b` the file to send them from. Run the first line three times:

```bash
curl -s -c jar.txt -b jar.txt http://127.0.0.1:8001/
tail -n 1 jar.txt
curl -v -b jar.txt http://127.0.0.1:8001/
```

```output
Stamps: 1
Stamps: 2
Stamps: 3
127.0.0.1	FALSE	/	FALSE	0	stamps	3
> Cookie: stamps=3
< Set-Cookie: stamps=4
Stamps: 4
```

The last three lines are picked from what `curl -v` prints. The jar holds the host, the name and the value. Now the server counts for each client that carries its note back, and it keeps no list of anyone.

Now the case that surprises. `-b` also takes the cookie itself. Predict the answer:

```bash
curl -s -b "stamps=1000" http://127.0.0.1:8001/
```

```output
Stamps: 1001
```

The server believed a note that the visitor wrote. A cookie is a header of the request, and like every part of a request it is text from a stranger. Had the note said `admin=yes`, the result would be the same.

## deeper
A session puts only a key on the note:

```picture
 browser                              server
 GET /                         --->   no cookie: a stranger
                               <---   Set-Cookie: sid=a3c47b11...
 stores, for 127.0.0.1:               sessions = {"a3c47b11...": 1}
   sid=a3c47b11...
 GET /
 Cookie: sid=a3c47b11...       --->   a key it knows: the same
                                      browser, drawer found
 GET /
 Cookie: sid=1000              --->   no such key: a stranger again
```

The id comes from `secrets.token_hex(16)`: 32 hex digits from the kernel's source of random numbers. Guessing one is hopeless, so the ways left are stealing it and misusing it. Each attribute closes one.

`HttpOnly`: the cookie is sent with requests but `document.cookie`, with which a script reads the page's cookies, does not show it. A script that got into the page by XSS cannot carry the id away.

`Secure`: the browser sends the cookie only over HTTPS, so nobody on the network between reads the id. Firefox counts `127.0.0.1` as safe, so on this PC you cannot see the difference.

`SameSite=Lax`: the cookie is left out when a page of another site makes the request, by a form, a script or a picture. It is still sent when you follow a link to the site. `Strict` leaves it out then as well. Without the attribute, Firefox on this PC sends the cookie along with a form posted from another site. Then a stranger's page can make your browser act in your session.

The browser files cookies by host name and ignores the port. Two servers on `127.0.0.1` share one set and can overwrite each other's `sid`. A cookie with no `Max-Age` is dropped when the browser closes. `Max-Age=3600` keeps it for an hour.

A cookie belongs to the host that set it, not to the page you are reading. That is how a tracker works. Sites A and B both hold a small picture from host T. Your browser asks T for it from both pages, and without a guard it sends T the same cookie each time, with a header that names the page. T can list the pages one browser read. On this PC, Firefox keeps a separate set of cookies for an embedded host under each site that embeds it, so T meets two strangers, and uBlock Origin drops requests to trackers it knows.

Where the simple story ends: the sessions of this lesson live in a dictionary and die with the server. A real site keeps them in a database. With FastAPI, `response.set_cookie(...)` and `request.cookies` write and read the same two headers.

## exercise
Work in `~/code/python`, with `cookie_server.py` running at first.

1. Predict what happens to the server, then run `curl -s -b "stamps=abc" http://127.0.0.1:8001/`. Who can no longer reach the site?
2. Copy the file to `session_server.py` and change it by the plan below. Run it. Predict each answer: three requests with the jar, then one with `-b "sid=1000"`, then one more with the jar.
3. Open `http://127.0.0.1:8001/` in Firefox and reload twice. Open the same address in a second tab. Predict the number there, and say why it differs from the stamp button of your site.
4. In the console (`Ctrl+Shift+K`) type `document.cookie`. Predict the answer. Then press `Shift+F9`, the Storage panel, and find the cookie under Cookies.
5. In `~/code/web`, save the page below as `trick.html`. Serve the folder with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://localhost:8000/trick.html`: by its host name this is another site. Predict the number, then press the button.
6. Change one thing and predict. Take `; SameSite=Lax` out of the server, restart it, load `http://127.0.0.1:8001/` twice, and press the button of the trick page again. Put the attribute back.
7. Predict: you restart the server and reload its page. Which number shows? Then stop both servers.

The plan for step 2: import `secrets`. Above the door, make `sessions = {}`. For the path `/`: take `sid` from the cookies, or `""`. If it is not a key of `sessions`, make a new one with `secrets.token_hex(16)` and store 0 under it. Add 1 to the session's number and answer with it. Send `Set-Cookie: sid=...; HttpOnly; SameSite=Lax`.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>A prize</title>
</head>
<body>
  <h1>You won</h1>
  <form action="http://127.0.0.1:8001/" method="post">
    <button>Collect the prize</button>
  </form>
</body>
</html>
```

```hint
For step 1, read the line with int(). For step 3, ask where the count lives and where the key to it lives: in the page, or in the browser? For steps 5 and 6, the form is on a page of the site localhost and posts to the site 127.0.0.1.
```

```answer
1. curl prints nothing, and the server's terminal shows a
   traceback that ends ValueError: invalid literal for int()
   with base 10: 'abc'. The server is gone, for everybody. One
   request from anyone stopped it, because it trusted a cookie.
   Start it again.

2. The changed lines of session_server.py:

   import secrets
   import socket

   sessions = {}

       if first.split()[1:2] == ["/"]:
           sid = found.get("sid", "")
           if sid not in sessions:
               sid = secrets.token_hex(16)
               sessions[sid] = 0
           sessions[sid] += 1
           body = f"Stamps: {sessions[sid]}\n".encode()
           head = "HTTP/1.0 200 OK\r\n"
           head += f"Set-Cookie: sid={sid}; HttpOnly; SameSite=Lax\r\n"

   Delete the old jar.txt first. With the jar: 1, 2, 3. With
   sid=1000: Stamps: 1, a stranger with a new drawer. With the
   jar again: 4. The forged note opened nothing, and a value
   like abc is only a key that is not there.

3. 1, 2, 3 in the first tab, and 4 in the second. The count
   lives on the server and the key in the browser's store of
   cookies, which all tabs share. The stamp button counted in
   a variable of one page.

4. An empty string. HttpOnly hides the cookie from scripts. The
   Storage panel shows it: the name sid, the value, the host
   127.0.0.1, HttpOnly true, SameSite Lax, and Session where an
   expiry date would be.

5. Stamps: 1. The POST arrived without your cookie, as the
   server's terminal shows, so the server saw a stranger. The
   other site's page could not act in your session. (The answer
   carried a new cookie, which replaced yours: this small
   server greets every stranger with one.)

6. After two loads the page says 2, and the trick's button
   shows Stamps: 3. Without SameSite, Firefox sent your cookie
   with a form that another site's page posted. That page made
   a request in your session without knowing your id. On a
   real site the request could be "send money".

7. Stamps: 1. The browser still sends its sid, but the new
   process has an empty dictionary and knows no such key.
```

## quiz
```quiz
q: A browser makes two requests to the same web server, one after the other. Without cookies, what in the second request tells the server that it comes from the same browser as the first?
a: Nothing. Every HTTP request stands alone, and its address can be shared by many people. Only when the server gave the browser a cookie in its first answer, and the browser sends it back in a `Cookie` header, can the server connect the two.
```

```quiz
q: Which two HTTP headers make a cookie work, who sends each, and what does the browser do between them?
a: The server sends `Set-Cookie: name=value` in a response. The browser stores the text under the server's host name. With every later request to that host it sends `Cookie: name=value`. The server keeps nothing: the browser reminds it.
```

```quiz
q: A shop's server stores `discount=10` in a cookie and reads the discount from the cookie at checkout. What is wrong, and what is the safe design?
a: The cookie is part of the request, so the visitor can send any value, `discount=100` included. The safe design is a session: the cookie holds only a long random id, and the discount is kept on the server under that id, where the visitor cannot write.
```

```quiz
q: What does the cookie attribute `HttpOnly` do, and which attack does it blunt?
a: The browser still sends the cookie with requests, but scripts in the page cannot read it through `document.cookie`. If foreign code gets to run in the page by XSS, it cannot read the session id and send it to its maker.
```

```quiz
q: A page on another site holds a form that posts to your bank. You are logged in at the bank. What decides whether the bank sees your session cookie with that request?
a: The cookie's `SameSite` attribute. With `Lax` or `Strict` the browser leaves the cookie out of a request that a page of another site makes, so the bank sees a stranger. Without it the cookie may be sent, and the foreign page acts in your session.
```

```quiz
q: Two unrelated websites both show a small picture from the same third host. How can that host learn that one person read both sites, and what stops it on this PC?
a: The host sets a cookie with the first picture. The browser would send the same cookie with the request from the second site, with a header naming the page, so the host sees one id on both. Firefox here keeps separate cookies for an embedded host under each site, and uBlock Origin drops requests to known trackers.
```

## mistakes
- Keeping facts in the cookie: a count, a name, `admin=yes`. The visitor can rewrite them. Keep an id there and the facts on the server.
- Making the id from something guessable, like a counter or the time. Whoever guesses an id owns that session. Use `secrets`.
- Leaving out `HttpOnly` and `SameSite` because the site works without them. They cost nothing and each closes a door.
- Using a GET for something that changes data. A link or a picture on any page can make a GET, and `SameSite=Lax` lets a followed link through.
- Running two test servers on `127.0.0.1` with the same cookie name. The browser ignores the port, and each overwrites the other's cookie.

## recap
- HTTP forgets. A cookie is a text the server hands out with `Set-Cookie` and the browser brings back with `Cookie`.
- A cookie is written by the client as far as the server can tell, so it carries only a random session id, and the facts stay on the server.
- `HttpOnly` keeps the id from scripts, `Secure` from plain HTTP, `SameSite` from requests made by other sites' pages.
- Cookies belong to a host and are shared by all tabs, and a third host seen from many sites can use one to follow a browser.

## next
Next: a project that puts the authors of your shelf on the page, counted live by the database.
