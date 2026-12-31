---
id: http-basics
title: HTTP, how a browser and a server talk
part: programming
order: 960
minutes: 30
needs: [sockets]
---
## idea
A socket carries bytes and gives them no meaning. A browser has to ask a server it has never met for a page. So both must know beforehand what to write into the socket, and where each message ends, because the stream has no borders.

```term protocol
an agreement on what two programs write to each other: which words, in which order, and how a message ends.
```

```term HTTP
the protocol of the web. The client writes a request, the server writes a response, and both begin as lines of plain text.
```

A request is a few lines. The first holds a method, a path and a version: `GET /hello.txt HTTP/1.0`. `GET` means "give me". Then come header lines, and then one empty line, which is the end mark.

```term header
a line of the form `Name: value` that says something about the message: its length, its kind, who sends it.
```

The response has the same shape: a status line such as `HTTP/1.0 200 OK`, header lines, an empty line. After that comes the body: the bytes of the file.

```term status code
the three digits in the first line of a response. The first digit is the class: 2 it worked, 3 look elsewhere or use the copy you have, 4 the request was wrong, 5 the server failed. 200 is "here it is" and 404 is "no such path".
```

Every line ends with two bytes, a carriage return and a newline, written `\r\n`. Two headers carry most of the weight. `Content-Length` says how many bytes the body has, so the reader knows where it ends. `Content-Type` says what the bytes are: `text/plain`, `text/html`, `image/png`. A browser decides by that header what to do with a body, not by the name of the file.

One request fetches one thing. For a page with a stylesheet and two pictures a browser makes four requests.

Python brings both halves: `python3 -m http.server` hands out the files of a folder, and `urllib.request` is a client. First you play the client by hand.

## example
In `~/code/python`, make a file and start the server. It keeps this terminal.

```bash
cd ~/code/python
echo "hello from the server" > hello.txt
python3 -m http.server 8000 --bind 127.0.0.1
```

In a second terminal, write `http1.py`. It is the client of the last lesson with two changes: it sends what you type, line by line with `\r\n`, until you type an empty line, and then it prints what arrives until the server closes.

```python
import socket

talk = socket.create_connection(("127.0.0.1", 8000))
while True:
    line = input()
    talk.sendall((line + "\r\n").encode())
    if line == "":
        break
while True:
    data = talk.recv(1024)
    if not data:
        break
    print(data.decode(), end="")
talk.close()
```

Run `python3 http1.py`. Nothing shows: the server waits for you. Type `GET /hello.txt HTTP/1.0`, press Enter, and press Enter once more for the empty line.

```output
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.14.10
Date: Thu, 31 Dec 2026 07:37:38 GMT
Content-type: text/plain
Content-Length: 22
Last-Modified: Thu, 31 Dec 2026 07:37:37 GMT

hello from the server
```

You spoke HTTP. The status line says 200. `Content-type` says that the body is plain text, and `Content-Length` counts it: 21 characters and a newline. `Date` is in GMT, another name for UTC, so it can differ from your clock by whole hours. The empty line ends the head, and the file follows. The server's terminal gained a line for the request: who asked, when, the first line you typed, and the status it gave.

Now the case that surprises. Run it again and ask for a file that is not there: `GET /nothing.txt HTTP/1.0`.

```output
HTTP/1.0 404 File not found
Server: SimpleHTTP/0.6 Python/3.14.10
Date: Thu, 31 Dec 2026 07:37:38 GMT
Connection: close
Content-Type: text/html;charset=utf-8
Content-Length: 460

<!DOCTYPE HTML>
<html lang="en">
```

Sixteen more lines follow. Nothing failed here. The connection was made, the request was understood, and the response is complete: a status, headers, and a body of 460 bytes. Only the status says no. The body is a small page in HTML, the language of the next lesson, which a browser would show to a person.

`curl -v` does the same and shows both directions: `>` marks what it sent, `<` what came back.

```bash
curl -v http://127.0.0.1:8000/hello.txt
```

```output
*   Trying 127.0.0.1:8000...
* Established connection to 127.0.0.1 (127.0.0.1 port 8000) from
  127.0.0.1 port 40612
> GET /hello.txt HTTP/1.1
> Host: 127.0.0.1:8000
> User-Agent: curl/8.24.0
> Accept: */*
>
* Request completely sent off
* HTTP 1.0, assume close after body
< HTTP/1.0 200 OK
< Server: SimpleHTTP/0.6 Python/3.14.10
< Date: Thu, 31 Dec 2026 07:37:38 GMT
< Content-type: text/plain
< Content-Length: 22
< Last-Modified: Thu, 31 Dec 2026 07:37:37 GMT
<
hello from the server
* shutting down connection #0
```

curl wrote your request line, with three headers that you left out. `Host` names the site that is wanted, because one address can serve many sites.

## deeper
On the wire the whole exchange is this, with the line ends shown:

```picture
 the client writes                 the server writes

 GET /hello.txt HTTP/1.0\r\n       HTTP/1.0 200 OK\r\n
 \r\n                              Content-type: text/plain\r\n
                                   Content-Length: 22\r\n
                                   \r\n
                                   hello from the server\n
```

The last lesson ended with a problem: a stream has no borders. HTTP answers it twice. The head ends at the first empty line, so a reader takes lines until it meets one. The body is not lines, it may be a picture, so the head states its length in bytes.

`http1.py` used a third end mark: this small server closes the socket after every response, and `recv` returned `b""`. Most servers keep the socket open, so that the next request needs no new connection and, with HTTPS, no new handshake. Then `Content-Length` is the only way to know where a body stops.

A path is not a file. It is a word in the first line, and the server decides what it means. `http.server` reads it as a file name in its folder. Another server may look the path up in a database, or answer every path alike.

A browser adds about ten headers of its own: which program it is, which kinds and languages it accepts. On a reload it adds `If-Modified-Since` with the date of its copy. If the file is not newer, the server answers `304 Not Modified` with no body, which means "use the copy you have".

HTTPS is the same text. The two programs write these lines into a TLS connection, and on the wire they are encrypted bytes.

`urllib.request.urlopen(address)` does all of the client's work: it connects, writes the request, reads the head, and reads the body by its length. It gives back an object with `.status`, `.headers` and `.read()`, which returns bytes.

## exercise
Work in `~/code/python`, with the server of the example running.

1. Run `mkdir notes` and `echo "buy rice" > notes/one.txt`. Predict the class of the status, then ask by hand with `http1.py`: `GET /notes HTTP/1.0`. Then ask for `/notes/`, with the slash.
2. Write `http2.py`: open `http://127.0.0.1:8000/hello.txt` with `urllib.request.urlopen`, print the status and the `Content-Type` header, then the decoded body. Predict what happens when you change the path to `/nothing.txt`, and try it.
3. Write `tiny.py`, a web server of your own on port 8001, from the plan below. Ask it with `curl -v http://127.0.0.1:8001/any/path` and read its terminal.
4. Open `http://127.0.0.1:8001/` in Firefox. How many header lines did Firefox send?
5. Change one thing and predict. Make the body `<h1>hello</h1>`, restart `tiny.py` (`Ctrl+C`, then run it again) and reload the page in Firefox with `F5`. Then change `text/plain` to `text/html`, restart, and reload.
6. Open `http://127.0.0.1:8000/hello.txt` in Firefox. Press `Ctrl+Shift+E` for the Network panel, press `F5`, and click the line for `hello.txt`. Find the status and the headers. Then stop both servers with `Ctrl+C`.

The plan for `tiny.py`: make the door with `socket.create_server(("127.0.0.1", 8001))`. For ever: accept a caller. `reader = talk.makefile("rb")` lets you read the socket like a file of bytes. Print `reader.readline()` again and again, and stop after a line that is `b"\r\n"` or `b""`. Then send a status line, a `Content-Type: text/plain` header, a `Content-Length` header and an empty line, followed by the body `hello from tiny` and a newline. Close the socket.

```hint
A folder without its slash is "elsewhere". For tiny.py, encode the body first, so that len() counts bytes, and build the head as one string that ends with two \r\n. In step 5, ask which header tells Firefox what the bytes are.
```

```answer
1. HTTP/1.0 301 Moved Permanently
   Location: /notes/
   Content-Length: 0

   Class 3, look elsewhere: the Location header says where. A
   browser follows it by itself. /notes/ gives 200 and a page of
   HTML that lists one.txt. No such file exists: the server made
   the page, because it decides what a path means.

2. http2.py:

   import urllib.request

   reply = urllib.request.urlopen("http://127.0.0.1:8000/hello.txt")
   print(reply.status, reply.headers["Content-Type"])
   print(reply.read().decode(), end="")

   200 text/plain
   hello from the server

   With /nothing.txt the program stops with a traceback that ends
   urllib.error.HTTPError: HTTP Error 404: File not found
   urlopen turns the classes 4 and 5 into an exception.

3. tiny.py:

   import socket

   door = socket.create_server(("127.0.0.1", 8001))
   while True:
       talk, caller = door.accept()
       reader = talk.makefile("rb")
       while True:
           line = reader.readline()
           print(line)
           if line in (b"\r\n", b""):
               break
       body = "hello from tiny\n".encode()
       head = "HTTP/1.0 200 OK\r\n"
       head += "Content-Type: text/plain\r\n"
       head += f"Content-Length: {len(body)}\r\n\r\n"
       talk.sendall(head.encode() + body)
       talk.close()

   curl prints hello from tiny, and the server's terminal shows
   the request as it arrived, with its line ends:

   b'GET /any/path HTTP/1.1\r\n'
   b'Host: 127.0.0.1:8001\r\n'
   b'User-Agent: curl/8.24.0\r\n'
   b'Accept: */*\r\n'
   b'\r\n'

   tiny.py never looks at the path, so every path gets the same
   answer.

4. About a dozen after the request line; count yours. They
   begin with Host, User-Agent, Accept, Accept-Language and
   Accept-Encoding. If the terminal shows a second request, for
   /favicon.ico, Firefox asked by itself for a small picture to
   put on the tab.

5. With text/plain the page shows the letters <h1>hello</h1>.
   With text/html it shows a big bold hello. The bytes of the
   body are the same. Content-Type told Firefox to read them as
   HTML, and it drew a heading.

6. The panel shows one line per request, with its status and
   its method, GET. A click on the line shows the headers of the
   request and of the response. The first load of a file is a
   200. A reload is usually a 304: Firefox sent
   If-Modified-Since, and the server's terminal shows 304 too.
```

## quiz
```quiz
q: In an HTTP response, how does the client know where the header lines end, and how does it know where the body ends?
a: The header lines end at the first empty line. The body is not made of lines, so the `Content-Length` header states its length in bytes. If that header is missing, the client can only read until the server closes the connection.
```

```quiz
q: A browser asks for a page and the server answers with status 404. Did the HTTP conversation fail? Explain.
a: No. The connection was made, the request was understood, and a complete response came back, with headers and usually a body that explains the error. The status code 404 is the server's answer: nothing exists at that path.
```

```quiz
q: A server sends the bytes `<h1>hello</h1>` with the header `Content-Type: text/plain`. What does the browser show, and why?
a: The letters themselves, tags and all. The browser decides what to do with a body by its `Content-Type`, not by its content or the file's name. With `text/html` the same bytes would be drawn as a heading.
```

```quiz
q: A web page has one stylesheet and three pictures. How many HTTP requests does the browser make to show it, and why?
a: Five. One request fetches one thing: first the page, and then, as the browser reads the page and finds their addresses, one for the stylesheet and one for each picture.
```

```quiz
q: You reload a page in Firefox and the server's log shows status 304 where the first load showed 200. What happened?
a: Firefox still had a copy, so it sent the request with an `If-Modified-Since` header that holds the copy's date. The file had not changed since then, so the server answered 304 Not Modified with no body, and Firefox used its copy.
```

```quiz
q: What does the first digit of an HTTP status code tell you? Give the meaning of 2, 3, 4 and 5.
a: The class of the answer. 2: it worked. 3: look elsewhere, or use the copy you have. 4: the request was wrong, for example a path that does not exist. 5: the server itself failed.
```

## mistakes
- Typing the request and forgetting the empty line. The server waits, because the head has not ended, and nothing comes back. Press Enter once more.
- Calling 404 a bug in the network or in your code. It is a complete, honest answer: that path is not there. Check the path, and the folder the server was started in.
- Counting characters for `Content-Length`. It counts bytes: `café` is four characters and five bytes. Encode first, then take `len`.
- Forgetting that a server runs until it is stopped. Starting it again then fails with "Address already in use". Stop it with `Ctrl+C` in its terminal.
- Expecting `urlopen(...).read()` to give a string. It gives the body's bytes; `decode()` makes text of them.

## recap
- HTTP is an agreement about text written into a socket: a request line, headers and an empty line; then a status line, headers, an empty line and a body.
- The status code's first digit is the class: 2 worked, 3 elsewhere or unchanged, 4 the request is wrong, 5 the server failed.
- The empty line ends the head, and `Content-Length` ends the body, because the stream itself has no borders.
- `Content-Type` decides what the browser does with the bytes.
- One request fetches one thing; a page is many requests.

## next
Next: HTML, the text a server sends with `Content-Type: text/html`, and the tree a browser builds from it.
