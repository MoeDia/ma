---
id: sockets
title: Two programs talk: sockets
part: programming
order: 955
minutes: 28
needs: [proj-minutes]
---
## idea
A pipe joins two programs, but only when one shell starts both, on one PC, and the data flows one way. psql and the database server were started at different times, and each had things to say to the other: they met at a socket, named by the file `/tmp/.s.PGSQL.5432`. A file name only reaches programs on the same PC. Firefox and a web server are on different machines. The problem: how do two programs that never met find each other, on one PC or across the network, and talk in both directions?

```term socket
one end of a two-way connection between two programs. To its program it is a numbered place, like 0, 1 and 2, that can be both read from and written to.
```

The finding is done with what the system part taught: an address names a device, and a port names one program on it. The connection is made in three moves.

1. One program makes a socket, binds it to an address and a port, and listens. It is now a door with a number on it.
2. Another program makes a socket of its own and connects to that address and port.
3. The first program accepts. That hands it a new socket for this one caller. The door stays as it was, for the next caller.

```term server
the program that listens on a known port and waits for callers.
```

```term client
the program that starts the conversation by connecting to a server.
```

After the three moves the two are equal. What one sends, the other receives, in the same order.

In Python the moves are `socket.socket()`, `bind`, `listen` and `accept` for the server, and `socket.create_connection` for the client. Then `sendall(data)` writes, and `recv(n)` waits until something has arrived and hands over at most `n` bytes of it. When the other end has closed, `recv` returns nothing: `b""`.

Two rules explain most surprises. A socket carries bytes, not text: you encode a string before you send it and decode what you receive, as `open` does for a file. And a socket carries a stream: the bytes arrive in order, but nothing marks where one `sendall` ended and the next began.

```term stream
bytes that arrive in the order they were sent, with no borders between messages. A pipe is a stream too.
```

## example
The server changes what it hears to capitals and sends it back, so that you can tell the answer from an echo of your own typing. Save it as `echo_server.py` in `~/code/python`:

```python
import os
import socket

door = socket.socket()
door.bind(("127.0.0.1", 8001))
door.listen()
print("PID", os.getpid(), "waits at place", door.fileno())
while True:
    talk, caller = door.accept()
    print("caller", caller, "at place", talk.fileno())
    while True:
        data = talk.recv(1024)
        if not data:
            break
        print("got", data)
        talk.sendall(data.upper())
    talk.close()
    print("caller left")
```

And the client, `echo_client.py`:

```python
import socket

talk = socket.create_connection(("127.0.0.1", 8001))
talk.sendall("kyoto\n".encode())
print(talk.recv(1024))
talk.close()
```

Start the server. It prints one line and then seems to hang: it is asleep inside `accept`.

```bash
cd ~/code/python
python3 echo_server.py
```

```output
PID 16254 waits at place 3
```

In a second terminal, look for the door, then run the client:

```bash
ss -tln | grep 8001
python3 echo_client.py
```

```output
LISTEN 0      128        127.0.0.1:8001       0.0.0.0:*
b'KYOTO\n'
```

The first terminal now shows the server's side:

```output
caller ('127.0.0.1', 35324) at place 4
got b'kyoto\n'
caller left
```

The door is place 3, the first free number after 0, 1 and 2. `accept` returned a second socket, place 4, together with the caller's address and port. The kernel chose 35324 for the client; yours differs, like the PID. The `b'...'` form is how Python prints bytes: `encode` made six of them from the string, and the answer came back as six bytes, never as a string. When the client closed, the server's `recv` returned `b""`, the inner loop ended, and the server went back to `accept`.

Now the case that surprises. In the client, replace the `print` line with these two, and predict what they print:

```python
print(talk.recv(4))
print(talk.recv(4))
```

```output
b'KYOT'
b'O\n'
```

The server sent six bytes with one `sendall`, and the client received them in two pieces. `recv(4)` means "at most four". One send is not one receive. The other way happens too: two short sends can arrive as one piece. If a message must have an end, the two programs have to agree on a mark for it. Here the mark could be the newline.

## deeper
A socket sits in the same table as a file or a pipe. With a caller connected, `ls -l /proc/PID/fd` shows the server's table. These are the ends of its lines; step 3 of the exercise runs it:

```output
0 -> /dev/pts/1
1 -> /dev/pts/1
2 -> /dev/pts/1
3 -> socket:[1507330]
4 -> socket:[1507331]
```

Places 0, 1 and 2 are the terminal, as in the lesson on pipes, where a pipe showed as `pipe:[...]`. The program reads and writes all of them the same way; the kernel knows what is behind each number.

```picture
 server process                        client process
 0 1 2  the terminal                   0 1 2  the terminal
 3  the door   127.0.0.1:8001
 4  one talk   127.0.0.1:8001 <=====>  3  127.0.0.1:35324
```

A connection is the four numbers of the lesson on ports. (The database's socket is the same kind of thing with another kind of address: a file name, in place of an address and a port.) The door has only two, and no conversation: it holds a queue. The kernel itself completes each new connection and puts it in the queue; `accept` takes the oldest out. So a second client can connect while the server is busy with the first. Its bytes wait in a buffer in the kernel, as bytes wait in a pipe, until the server reads them.

`accept` and `recv` put the process to sleep until there is something to return. This server sleeps in `recv` for one caller at a time, which is why the second caller waits. A thread for each caller is one cure.

"Address already in use" has two causes. The plain one: another program listens on that address and port. The other one surprises: the server ended while a caller was connected. The kernel keeps the four numbers of that conversation for 60 seconds, so that a late packet of the old conversation cannot land in a new one. While it does, `bind` refuses the port, although nothing listens. `socket.create_server(("127.0.0.1", 8001))` does `socket`, `bind` and `listen` in one call and sets an option that permits the bind in that case.

## exercise
Work in `~/code/python` with three terminals. Put the client's single `print(talk.recv(1024))` line back first.

1. Predict: with `"café\n"` in place of `"kyoto\n"` in the client, how many bytes does the server say it got, and what comes back? Run it.
2. Write `chat.py`. It connects as the client does and prints `talk.getsockname()`, its own end. Then it loops: read a line with `input("> ")`; on an empty line leave the loop; else send the line with a newline, and print the decoded answer. After the loop it closes the socket. Run it and send two words. Leave it running.
3. In the third terminal, list the server's places with `ls -l /proc/PID/fd`, with the PID the server printed. Then start a second `chat.py` and send `osaka`. Predict what happens, then look at `ss -tln | grep 8001` and `ss -tn | grep 8001`. Now end the first chat with an empty line.
4. Change one thing and predict. Stop the server with `Ctrl+C` while the second chat is still connected, end that chat with an empty line, and start the server again at once. Then run `ss -tan | grep 8001`.
5. In the server, replace the three lines that make the door with `door = socket.create_server(("127.0.0.1", 8001))`. When the line of step 4 has gone from `ss`, repeat step 4.

```hint
The server never decodes: bytes.upper() changes only the bytes of the letters a to z. In step 3, ask where the server is asleep: in accept, or in recv for the first caller? In step 4, the old conversation's four numbers still hold port 8001.
```

```answer
1. got b'caf\xc3\xa9\n'  and the client prints  b'CAF\xc3\xa9\n'
   Six bytes for four letters and a newline: é is two bytes in
   UTF-8. Those two came back unchanged, because the server
   handled bytes and never knew they were a letter.

2. chat.py:

   import socket

   talk = socket.create_connection(("127.0.0.1", 8001))
   print("my end:", talk.getsockname())
   while True:
       line = input("> ")
       if line == "":
           break
       talk.sendall((line + "\n").encode())
       print(talk.recv(1024).decode(), end="")
   talk.close()

   my end: ('127.0.0.1', 40870)
   > nara
   NARA
   > kobe
   KOBE

3. The table is the one in "deeper": two sockets, the door and
   one talk. The second chat prints its end and takes your word,
   but no answer comes. ss shows why (some spaces taken out):

   LISTEN 1      128        127.0.0.1:8001       0.0.0.0:*
   ESTAB 6      0      127.0.0.1:8001      127.0.0.1:33068
   ESTAB 0      0      127.0.0.1:33068     127.0.0.1:8001
   ESTAB 0      0      127.0.0.1:35334     127.0.0.1:8001
   ESTAB 0      0      127.0.0.1:8001      127.0.0.1:35334

   The 1 after LISTEN is one caller in the door's queue. Its
   connection is ESTAB already, made by the kernel, and the 6 is
   the six bytes of osaka and its newline, waiting to be read.
   Each connection shows twice, because both ends are on this PC.
   When the first chat ends, the server accepts the second, and
   OSAKA appears there at once.

4. The server ends with a traceback whose last line is
   KeyboardInterrupt. The new one stops with
   OSError: [Errno 98] Address already in use
   and ss shows the reason, a line with 8001 on the left:

   TIME-WAIT 0      0      127.0.0.1:8001      127.0.0.1:33068

   Nothing listens, but the kernel keeps the ended conversation
   for 60 seconds. Lines with 8001 on the right are ended
   clients; they do not hold the port.

5. After the minute the server starts. This time the restart of
   step 4 works at once, though ss shows the same TIME-WAIT
   line. The option works only when the socket that left the
   line behind had it too, which is why you waited once more.
```

## quiz
```quiz
q: A Python server calls `accept()` on its listening socket and gets a second socket back. Why are there two sockets, and what is each for?
a: The listening socket is the door: it has an address and a port and holds the queue of new callers. `accept` takes one caller out and returns a socket for that one conversation, with four numbers. The door stays free to accept the next caller.
```

```quiz
q: A Python client sends `"hello\n".encode()` with one `sendall`, and the other side calls `recv(1024)`. Can the receiver rely on getting the whole line in that one call? Why?
a: No. A socket carries a stream of bytes without borders between messages. `recv(1024)` returns at most 1024 bytes of whatever has arrived: it may be part of the line, or this line and the start of the next. The receiver must read until it sees the agreed end mark, here the newline.
```

```quiz
q: In Python, `talk.recv(1024)` on a connected socket returns `b""`. What does that mean, and what should the program do?
a: The other end closed the connection: no more bytes will ever come. It is the socket's "end of file". The program should stop reading and close its own socket.
```

```quiz
q: A Python program calls `talk.sendall("hello")` on a socket and stops with a TypeError. What rule did it break, and what is the repair?
a: A socket carries bytes, not text. A string must be turned into bytes with a stated encoding first: `talk.sendall("hello".encode())`. The receiver turns the bytes back with `decode()`.
```

```quiz
q: A small server handles one caller at a time. While it serves the first caller, a second client connects and sends a line. The client's connect succeeds and its send succeeds, yet no answer comes. Where is the line?
a: In a buffer in the kernel. The kernel completed the connection itself and put it in the listening socket's queue, and the bytes wait there. The server is asleep in `recv` for the first caller and will accept the second only when the first has left.
```

```quiz
q: You stop a server with `Ctrl+C` while a client is connected and start it again at once. It fails with "Address already in use", but `ss -tln` shows nothing listening on the port. What holds the port?
a: The ended conversation. The kernel keeps its two addresses and two ports for about a minute (state TIME-WAIT in `ss -tan`), so that late packets cannot fall into a new conversation. A server that sets the reuse option, as `socket.create_server` does, may bind anyway.
```

## mistakes
- Sending a string. `sendall("hi")` stops with `TypeError: a bytes-like object is required, not 'str'`. Encode before sending and decode after receiving.
- Treating one `recv` as one message. It works for short lines on one PC and breaks with long messages or a slow network, because the stream has no borders. Read until the end mark.
- Forgetting the `b""` test. After the other end closes, `recv` returns `b""` at once, every time, so a loop without `if not data: break` spins for ever at full speed.
- Talking on the door. `door.recv(1024)` stops with `Transport endpoint is not connected`, because the listening socket has no conversation. Read and write on the socket that `accept` returned.
- Binding to `0.0.0.0` to "make it work". That opens the door to every device on the network. Practise on `127.0.0.1`.

## recap
- A socket is a numbered place like a file's, with an address and a port at each end, and it carries bytes both ways.
- The server binds, listens and accepts; the client connects. `accept` returns a new socket for each caller and the door stays.
- What travels is a stream of bytes: encode text before sending, and never expect one `recv` to match one `sendall`.
- `recv` sleeps until bytes arrive and returns `b""` when the other end has closed.
- "Address already in use" means a listener on that port, or a conversation that ended less than a minute ago.

## next
Next: HTTP, the agreement about what a browser and a server write into such a socket, which you type by hand.
