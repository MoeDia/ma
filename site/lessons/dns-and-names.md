---
id: dns-and-names
title: How a name becomes an address: DNS
part: system
order: 464
minutes: 24
needs: [ip-and-ports]
---
## idea
Packets carry numbers, and people remember names. A name is also steadier than a number: a site can move to another machine with another address, and its name stays. So before the first packet to `voidlinux.org` can be sent, something must turn the name into an address. The problem is size. There are hundreds of millions of names, and they change every minute. No single list could be kept right, and no single keeper could be trusted with it.

DNS solves it by splitting the list along the dots. Read a name from right to left: `docs.voidlinux.org` is `docs` inside `voidlinux` inside `org`. Each part is kept by whoever owns it, and each keeper knows only who keeps the next part down:

- a root server knows which servers keep `org`;
- a server for `org` knows which servers keep `voidlinux.org`;
- the server of `voidlinux.org` knows the address of `docs.voidlinux.org`.

```term name server
a program that answers questions about names: either with an address, or with "ask that server over there".
```

```term resolver
a name server that does the walking for you: it asks from the root down until it has the address, and gives you only the result.
```

Your PC does none of the walking. A program hands the name to a small part of the C library. That part looks first in a file, `/etc/hosts`, a short list of names and addresses kept on the PC itself. If the name is not there, it sends one question to the name server written in `/etc/resolv.conf`, the file dhcpcd filled in. At home that is the router, which passes the question on to a resolver at the provider.

```term cache
answers kept for a while so that they need not be asked for again. Every DNS answer says how many seconds it may be kept.
```

Caches make it fast. The provider's resolver has been asked for the well-known names thousands of times today, and answers from memory. The price is that a change takes time to be seen everywhere: until the old answer's seconds run out, some resolvers still give it.

`getent hosts NAME` asks for a name in exactly the way programs do, and prints the address.

## example
Ask for four names. The last one cannot exist: no real name ends in `.test`. Predict what a lookup that fails prints.

```bash
getent hosts voidlinux.org
getent ahostsv4 voidlinux.org
getent hosts docs.voidlinux.org
getent hosts no-such-name.test
```

```output
2606:50c0:8000::153 voidlinux.org
185.199.109.153 STREAM voidlinux.org
185.199.109.153 DGRAM  
185.199.109.153 RAW    
2a01:4f9:3a:17d7::2 omniproxy.voidlinux.org docs.voidlinux.org
2a00:f48:2000:1031::3 omniproxy.voidlinux.org docs.voidlinux.org
```

The first answer is an address of the long kind, IPv6: `getent hosts` prefers it when a name has one. `ahostsv4` asks for the four-number kind; it prints the address once for each of three ways of sending, and the address is what matters. The name `docs.voidlinux.org` shows two more things. It has two addresses, on two machines that do the same work. And it is a second name for `omniproxy.voidlinux.org`: a name may point at another name. The last command prints nothing: that is what "no such name" looks like. The addresses may have changed since this was written; that is the point of having names.

Now watch the question leave. `strace` prints the system calls a program makes; `-e connect` keeps only those that open a connection. `2>&1 |` passes strace's report to `grep`, which counts the lines that name port 53, the port of DNS. Predict the second number before you run it.

```bash
strace -e connect getent hosts voidlinux.org 2>&1 | grep -c "htons(53)"
strace -e connect getent hosts localhost 2>&1 | grep -c "htons(53)"
```

```output
1
0
```

For `voidlinux.org` one connection went to port 53 of the name server. For `localhost` none did: the answer stood in `/etc/hosts`, and the file is asked first. That is why `localhost` works with the cable out.

## deeper
```picture
 a program: "docs.voidlinux.org?"
    |
    v
 the C library on this PC
    1. /etc/hosts               no line for it
    2. /etc/resolv.conf  ---->  the router, port 53
                                    |
                                    v
                          the provider's resolver asks:
                            a root server    "who keeps org?"
                            an org server    "who keeps voidlinux.org?"
                            voidlinux.org's  "where is docs?"
    <---- the address, and the seconds it may be kept ----
```

The order of the two steps is itself a setting: the line `hosts: files mdns dns` in `/etc/nsswitch.conf`. `files` is `/etc/hosts`, `dns` is the name server, and the middle word is a method that is not installed here and is skipped. How does a resolver find a root server in the first place? Their addresses are few and fixed, and every resolver carries the list.

This PC keeps no cache of its own for programs in general: each `getent` above asked the router again. Firefox keeps one inside itself, for the names of the pages you visit. On this PC it is also set not to look up the names of links before you click them.

Three limits of the simple story. An answer is believed as it comes: the question and the answer travel as plain packets, with no proof of who sent them. Whoever runs the name server you ask can see every name you ask for, and could answer with a wrong address. The lessons after this one show what catches a wrong address: the server there cannot prove that it is the name you typed. Second, the file wins even against the real DNS. A line in `/etc/hosts` is handy for giving a name to a machine at home, and a wrong line there makes a real site unreachable from this PC alone. Third, a name is not a place: the same name can give different addresses to people in different countries, so that each is sent to a machine near them.

## exercise
Give a name of your own to this PC, use it, and take it away again. This changes `/etc/hosts`; step 5 undoes it.

1. Start the small server of the last lesson in a second terminal: `cd ~/try/net`, then `python3 -m http.server 8000 --bind 127.0.0.1`.
2. Predict what `curl http://shelf.test:8000/note.txt` says, then run it.
3. Open the file with `sudo nvim /etc/hosts`. Go to the last line, press `o`, type `127.0.0.1 shelf.test`, press `Esc`, and save with `:wq`.
4. Predict the output of `getent hosts shelf.test`, then run it, and run the `curl` line again.
5. Undo it: `sudo nvim /etc/hosts`, put the cursor on your line, press `dd`, save with `:wq`. Check with `getent hosts shelf.test`, and stop the server with `Ctrl+C`.

```hint
curl needs an address before it can send anything. Where does the C library look for one, and in which order?
```

```answer
2. curl http://shelf.test:8000/note.txt
   curl: (6) Could not resolve host: shelf.test

   The server is running, but curl never got as far as a
   connection: no file and no name server knows the name.

4. getent hosts shelf.test
   127.0.0.1       shelf.test

   curl http://shelf.test:8000/note.txt
   Meet at the north gate

   The file answered. The name became 127.0.0.1, and from there on
   everything is as in the last lesson: address, port 8000, the
   program that listens there. Only this PC knows the name.

5. After the line is removed, getent hosts shelf.test prints
   nothing again.
```

## quiz
```quiz
q: You type a site's name into a browser. What must happen before the first packet can be sent to that site, and which two places does a PC running Void look in, in order?
a: The name must be turned into an address. The C library looks first in the file `/etc/hosts`, then asks the name server listed in `/etc/resolv.conf`, which at home is usually the router.
```

```quiz
q: A website moves to a new machine with a new address. For some hours, some people still reach the old machine. Why?
a: DNS answers are cached. Each answer says how many seconds it may be kept, and until that time runs out, resolvers and programs go on using the old address without asking again.
```

```quiz
q: `ping` to a numeric address on the internet works, but every name fails, in the browser and in `ping`. Is the internet connection down? What would you look at?
a: No: packets travel, so the cable, the address and the route are fine. Only names are broken. Look at `/etc/resolv.conf` for the name server, and test with `getent hosts` and a known name.
```

```quiz
q: Why is there no single list of all the names on the internet, and how does a resolver find `docs.voidlinux.org` without one?
a: One list could not be kept right or trusted. The names are split along the dots, each part kept by its owner. The resolver asks from the right: a root server for who keeps `org`, that server for who keeps `voidlinux.org`, and that one for the address.
```

```quiz
q: The file `/etc/hosts` on a PC holds a line that gives a real website's name a wrong address. What happens on that PC, and on other PCs?
a: On that PC programs get the wrong address, because the file is asked before DNS, and the site cannot be reached. Other PCs are not touched: the file is local.
```

```quiz
q: You load a page over an encrypted connection. Who could still learn the name of the site from the DNS lookup?
a: Whoever runs the name server that was asked, and anyone who can read the packets on the way: an ordinary DNS question travels as plain packets.
```

## mistakes
- Reading "could not resolve host" as "the site is down". It means no address was found for the name. The site may be fine: check the spelling, then `getent hosts NAME`.
- Leaving a test line in `/etc/hosts`. Months later a name behaves oddly on this PC only, and nothing in the network explains it. Remove test lines when you are done.
- Expecting a changed address to be seen at once. Caches go on giving the old answer until its time runs out. Waiting is the cure.
- Looking up a name with `ping` and trusting that "no answer" means "no such name". ping needs the lookup and the packets to work. `getent hosts` tests the name alone.

## recap
- A name must become an address before anything can be sent. The C library asks `/etc/hosts` first, then the name server in `/etc/resolv.conf`.
- DNS is a list split along the dots: each keeper knows only who keeps the next part, and a resolver walks from the root down.
- Answers are cached for a stated time: fast, and slow to change.
- A plain DNS answer carries no proof; a later check must catch a wrong address.
- `getent hosts NAME` asks the way programs ask.

## next
Next: the tools that give such proof, and keep secrets on the way: hashes, keys and signatures.
