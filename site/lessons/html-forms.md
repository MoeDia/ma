---
id: html-forms
title: Forms: the page sends something back
part: programming
order: 992
minutes: 30
needs: [html-links-images]
---
## idea
Every request so far only asked: give me this path. A link can do no more. But a search needs your words, a shop needs your address, and your shelf needs the title of a new book. The problem: how does the person in front of a page hand data to the server, in a shape the server can take apart again?

```term form
an element that holds fields to fill in. When it is submitted, the browser makes a request that carries the fields' values to the address in the form's `action` attribute.
```

```term input
one field of a form. Its `type` says what it takes (text when left out, `number`, `password` and more), and its `name` is the key under which its value is sent.
```

```term label
the words that belong to one field. `<label for="title">` is tied to the field with `id="title"`: a click on the words puts the cursor in the field, and a screen reader speaks them when the field is reached.
```

A `<button>` inside the form submits it. The browser then walks the tree under the form, takes every field that has a `name`, and writes the pairs in one line: `title=Kokoro&pages=248`. Signs that would break this shape are swapped for safe ones, so a space becomes `+`.

The form's `method` says where the line goes. With `get` it is put behind a `?` at the end of the path, in the first line of the request, and so it shows in the address bar. With `post` it goes into the body of the request, the place where a response carries its file, and the address stays bare.

```term POST
the HTTP method that sends a body to the server: "take this", where GET says "give me".
```

A field can carry rules, such as `required` or `min="1"`. The browser checks them before it sends and refuses to submit when one fails. Keep the limit of that in mind from the start: the check runs in the sender's own program, and a server never knows which program wrote the bytes it receives.

## example
In `~/code/web`, save this page as `add.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Add a book</title>
</head>
<body>
  <h1>Add a book</h1>
  <form action="add.html" method="get">
    <p><label for="title">Title</label>
       <input id="title" name="title" required></p>
    <p><label for="pages">Pages</label>
       <input id="pages" name="pages" type="number" min="1"></p>
    <p><button>Add</button></p>
  </form>
</body>
</html>
```

Serve the folder, and open `http://127.0.0.1:8000/add.html` in Firefox:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

The page shows the heading, the word Title with a box to type in, the word Pages with a box that has two small arrows, and a button. Type `Kokoro` and `248`, and press the button. The page seems to load again, and the address bar now ends with `add.html?title=Kokoro&pages=248`. The server's terminal shows the request:

```output
"GET /add.html?title=Kokoro&pages=248 HTTP/1.1" 200 -
```

The form was told to send to `add.html` with `get`, so the browser asked for that page with the pairs behind a `?`. This small server ignores them and hands out the file. Now submit `The Tale of Genji` with `970`:

```output
"GET /add.html?title=The+Tale+of+Genji&pages=970 HTTP/1.1" 200 -
```

Each space became a `+`, because a space would end the path in the request line.

Now the case that surprises. In the file, change `method="get"` to `method="post"`, reload the page, and submit Kokoro again.

```output
code 501, message Unsupported method ('POST')
"POST /add.html HTTP/1.1" 501 -
```

Firefox shows an error page from the server. The request arrived and was understood, and the class 5 says that the server cannot do it: `http.server` only hands out files and has no idea what to do with a body. The address bar shows `add.html` and nothing more. The pairs travelled all the same. Press `Ctrl+Shift+E` for the Network panel, submit again, click the line of the POST and open the Request tab: there are `title` and `pages`. Put `method="get"` back.

## deeper
This is the request that Firefox wrote for the POST, with most of its header lines left out:

```picture
 POST /add.html HTTP/1.1
 Host: 127.0.0.1:8000
 Content-Type: application/x-www-form-urlencoded
 Content-Length: 22
 Origin: http://127.0.0.1:8000
                                    <- the empty line
 title=Kokoro&pages=248             <- the body, 22 bytes
```

It has the shape of a response: a first line, headers, an empty line, a body. `Content-Type` names the format of the body, pairs joined by `&`, and `Content-Length` says where it ends, for the same reason as before: the stream has no borders.

The encoding follows from that format. `&` and `=` are its own signs, and a line of the head may hold only plain ASCII. So every byte that could be misread is written as `%` and two hex digits. A title `Tea & rice, café` is sent as `Tea+%26+rice%2C+caf%C3%A9`: 26 is the byte of `&`, and C3 A9 are the two bytes of é in UTF-8. Python's `urllib.parse.parse_qs` takes such a line apart again and gives a dictionary from each name to a list of values, a list because a name may come more than once.

Which method, then? GET is for asking. Its pairs are part of the URL, so they can be kept as a bookmark and sent as a link, and they end up in the history and in the server's log. POST is for handing over: something to store, or something secret. A reload of a page that came from a POST makes Firefox ask first, because sending twice might store twice. Neither is hidden on the way. Only HTTPS encrypts the request, and `type="password"` only shows dots on your own screen.

Everything that arrives is text, and it comes from a stranger. `required`, `type="number"` and `min` are a help for an honest person, checked by that person's browser. Anybody can write the same request with another program and put anything in it: no title, minus five pages, a field your form never had. So the server checks every value again and trusts none.

## exercise
Work in `~/code/web` and `~/code/python`, with the server of the example running on port 8000.

1. Predict the end of the address, then submit the title `Tea & rice` with 12 pages.
2. Press the button with an empty title. What does Firefox do, and does the server's terminal gain a line? Then type `abc` into Pages.
3. Change one thing and predict. Delete `name="pages"` from the second field, reload, and submit Kokoro with 248. What is sent? Put it back.
4. In `~/code/python`, copy `tiny.py` to `form_server.py` and change it by the plan below. Run it. In `add.html`, set `action="http://127.0.0.1:8001/add"` and `method="post"`, reload, and submit The Tale of Genji with 970. Read the server's terminal.
5. Now send what the form would never let through, with another client. `curl -d` makes a POST with the text as its body: `curl -d "title=&pages=-5" http://127.0.0.1:8001/add`. Predict what the server prints for `pairs`.
6. Make the server distrust. Write a function `complaint(pairs)` that returns a sentence when the title is missing or empty, or when pages is not a whole number of 1 or more, and `""` when all is well. Answer a complaint with the status `400 Bad Request` and the sentence as the body. Try both curl lines again.

The plan for step 4: import `parse_qs` from `urllib.parse`. In the loop over the head, decode each line and print it, and when its name is `content-length` in any mix of capitals, keep the number as `size`. After the empty line, read exactly `size` bytes with `reader.read(size)`, decode them, and print them, then print what `parse_qs` makes of them. Answer `got it`.

```hint
& has a meaning in the pairs, so it cannot travel as itself. A field without a name has no key to be sent under. In the server, line.partition(":") splits a header into its name and its value. For step 6, pairs.get("title", [""])[0] is the first title, or "" when there is none.
```

```answer
1. add.html?title=Tea+%26+rice&pages=12
   The & became %26, its byte in hex, so that it cannot be taken
   for the & between two pairs.

2. A small note at the field says "Please fill out this field."
   No line appears in the terminal: the browser did not send
   anything. Pages takes no letters: Firefox ignores them, or
   refuses to submit with a note at the field. Either way
   nothing is sent.

3. Only title=Kokoro. A field without a name is left out, though
   it is on the page and filled in.

4. form_server.py:

   import socket
   from urllib.parse import parse_qs

   door = socket.create_server(("127.0.0.1", 8001))
   while True:
       talk, caller = door.accept()
       reader = talk.makefile("rb")
       size = 0
       while True:
           line = reader.readline().decode()
           if line in ("\r\n", ""):
               break
           print(line, end="")
           name, colon, value = line.partition(":")
           if name.lower() == "content-length":
               size = int(value)
       sent = reader.read(size).decode()
       print("body:", sent)
       print("pairs:", parse_qs(sent))
       body = "got it\n".encode()
       head = "HTTP/1.0 200 OK\r\n"
       head += "Content-Type: text/plain\r\n"
       head += f"Content-Length: {len(body)}\r\n\r\n"
       talk.sendall(head.encode() + body)
       talk.close()

   Firefox shows got it, and the terminal shows the request line
   POST /add HTTP/1.1, about fifteen headers, and then:

   body: title=The+Tale+of+Genji&pages=970
   pairs: {'title': ['The Tale of Genji'], 'pages': ['970']}

   The page came from port 8000 and its form sent to port 8001.
   A form may send to any address. 970 arrived as the string
   '970': everything in a request is text.

5. curl prints got it, and the server prints:

   body: title=&pages=-5
   pairs: {'pages': ['-5']}

   No browser check ran, because no browser was there. parse_qs
   drops a pair with an empty value, so title is missing.

6. Above the line that makes the door:

   def complaint(pairs):
       title = pairs.get("title", [""])[0].strip()
       pages = pairs.get("pages", [""])[0]
       if title == "":
           return "a book needs a title"
       if not pages.isdigit() or int(pages) < 1:
           return "pages must be a whole number, 1 or more"
       return ""

   And in place of the lines that set body and start head:

       wrong = complaint(parse_qs(sent))
       if wrong:
           status, body = "400 Bad Request", (wrong + "\n").encode()
       else:
           status, body = "200 OK", "got it\n".encode()
       head = f"HTTP/1.0 {status}\r\n"

   The bad line now gets  a book needs a title  and the good one
   got it. The check in the page stays: it tells an honest
   person at once what is missing. The check in the server is
   the one that counts.
```

## quiz
```quiz
q: An HTML form has `method="get"` and another has `method="post"`. Where in the HTTP request do the form's values travel in each case?
a: With GET they are added to the path behind a `?`, in the first line of the request, so they show in the address bar. With POST they travel in the body of the request, after the empty line, and the address shows only the path.
```

```quiz
q: A web form has a field with `required` and a number field with `min="1"`. Why must the server still check that the title is present and the number is at least 1?
a: Those rules are checked by the sender's browser before it sends. The server receives only bytes and cannot know which program wrote them. Anybody can write the same request with another program, such as curl, and put any values in it.
```

```quiz
q: A form field is filled in on the page, but its value never reaches the server. The field has an `id` and no `name`. Why is the value missing?
a: The browser sends pairs of name and value, and the key of each pair is the field's `name` attribute. A field without a name has no key and is left out. The `id` is only for the page itself: for a label, a link or a stylesheet.
```

```quiz
q: A user types `Salt & pepper` into a form field named `title`. The request carries `title=Salt+%26+pepper`. Why were the space and the `&` changed?
a: In the format of form data `&` separates two pairs and a space cannot stand in a request line. So a space is sent as `+`, and any byte that could be misread is sent as `%` with its two hex digits: `%26` is the byte of `&`. The server decodes them back.
```

```quiz
q: A login form sends the password with `method="post"` over plain HTTP, and the field has `type="password"`. Who can read the password on the way, and what would hide it?
a: Anyone who can see the packets. POST only moves the value from the address into the body, and `type="password"` only shows dots on the user's own screen. The request is still plain text. Only HTTPS, which encrypts the whole request, hides it.
```

```quiz
q: A server reads the value of a form's number field and gets `'970'`. Why is it a string, and what follows for the program?
a: An HTTP request is text, and form data is pairs of text. The type of the field only limits what the browser lets a person type. The program must turn the text into a number itself, and must expect that the text is not a number at all.
```

## mistakes
- Trusting the page's checks. `required` and `min` stop honest mistakes only. Check every value again in the server.
- A field without `name`. It looks right on the page and nothing is sent for it. Give every field that matters a name.
- A label that is only text beside the field. Without `for` and a matching `id` a click on the words does nothing, and a screen reader reaches a field with no words. Tie them together.
- A secret in a GET form. The pairs are in the URL, so they land in the history and in the server's log. Use POST, and HTTPS.
- Calling `int()` on what arrived without a test. Text such as `lots` raises a ValueError, and a stranger has stopped your server. Test first, and answer 400.

## recap
- A form sends its fields as pairs of name and value, joined by `&`, to the address in `action`.
- With GET the pairs travel in the URL behind a `?`; with POST they travel in the body of the request.
- Signs with a meaning in that format travel as `+` or as `%` and two hex digits.
- Everything arrives as text, from a sender the server cannot see.
- Checks in the page help the honest; only checks in the server protect.

## next
Next: a first stylesheet, the rules that say how the elements of the tree look.
