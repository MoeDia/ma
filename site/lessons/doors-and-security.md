---
id: doors-and-security
title: Doors, and who may knock
part: system
order: 520
minutes: 24
needs: [the-network]
---
## idea
Backups guard against accidents. This lesson is about other people. This PC is joined to a network that reaches every other machine in the world, and you already know the pieces: a program waits for connections at a port, and `127.0.0.1` is this PC talking to itself. The problem is to know every way in, and who can use each one.

```term attack surface
everything through which someone other than you could make this PC do something: ports where programs listen, programs that read what strangers send, and accounts that can be logged in to. The smaller it is, the less there is to watch.
```

Start with the network. A connection from outside succeeds only if three things are all true:

1. a process is listening on that port;
2. it listens at an address the outside can reach;
3. nothing on the way drops the connection first.

The address a program listens at decides the second point.

- `127.0.0.1` (or `[::1]`) means this PC alone. No other machine can reach it.
- `0.0.0.0` (or `[::]`, or `*`) means every address this PC has, so other machines can knock.

`ss -tulpn` lists every listening port with its address. On this PC the list is short. mpd waits at `127.0.0.1:6600`, so only programs on this PC, such as rmpc, can control the music. chronyd keeps a small control door at `127.0.0.1` too. Some programs open a door to the network only while they run: Transmission for other people's torrent programs, LocalSend for your phone.

```term firewall
rules in the kernel that pass or drop network packets by address and port, before any program sees them.
```

This PC runs no firewall, and that is a decision, not an oversight. A port where nothing listens is not a door: the kernel answers "refused" and that is the end of it. A firewall adds safety when many programs listen. Here the short list is the protection, and the home router stands in front of it.

Two more ways in are not on the network. One is `sudo`, the door to root, which you know. The other is you: every program you start, and every page Firefox opens, runs with your rights and can read your files.

## example
List the doors. `-t` and `-u` choose the two kinds of traffic, `-l` only listening ports, `-p` the program, `-n` numbers in place of names.

```bash
ss -tulpn
```

```output
Netid State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess
udp   UNCONN 0      0            0.0.0.0:68         0.0.0.0:*
udp   UNCONN 0      0          127.0.0.1:323        0.0.0.0:*
udp   UNCONN 0      0              [::1]:323           [::]:*
udp   UNCONN 0      0                  *:546              *:*
tcp   LISTEN 0      5          127.0.0.1:6600       0.0.0.0:*
```

Read the `Local Address:Port` column. Port 6600 is mpd and port 323 is chronyd, both at this PC's own address. No program names are shown: `ss` can name a program only where it is allowed to look inside the process, and with `sudo` in front it names them all. While this course is open, one more line shows `127.0.0.1:8417` with `python3`: the small server that hands these pages to Firefox, and to nobody else. Your list may differ a little.

Now the surprise. Two lines, ports 68 and 546, listen on every address, on a PC that offers nothing to the network. They belong to dhcpcd. The router's answer about this PC's address arrives at those ports, and it must be heard before the PC has any address to listen at. So they cannot be tied to one. A door on `0.0.0.0` is not always a mistake; the question to ask is which program holds it and what it does with what arrives.

## deeper
Follow a knock from far away to a program:

```picture
 a machine on            the router              this PC's kernel
 the internet ------->   passes in only   --->   is a process
                         answers to what         listening on this
 a device at home ---------------------------->  port, at this
                                                 address?
                              no               |  yes
                    "connection refused" <-----+-----> the program
                                                       reads it
```

The router is the first wall: with the usual home setup it lets in only answers to connections that began inside. A device in your home is already past it. So "open to the network" means, first of all, open to every phone, television and guest laptop at home.

Whether a firewall is active can be checked, not assumed. Its rules are kept by kernel modules, and you know how to look for those: `lsmod` on this PC shows none whose name starts with `nf_tables` or `ip_tables`.

The doors that open while a program runs: Transmission listens on its peer port, 51413 unless you change it in its Preferences, and LocalSend on 53317. Close the program and the line is gone from `ss`.

Three decisions on this PC trade safety for something else, on purpose.

- The kernel starts with `mitigations=off`. Modern processors guess ahead to be fast, and a family of attacks reads another program's memory out of the traces those guesses leave. The mitigations block that and cost speed. Without them, the code to worry about is code you did not choose, and the largest source of that is web pages. Keep Firefox updated; it carries guards of its own.
- The disk is not encrypted. The lock screen guards the running desktop. Someone who carries the disk away can read it from another system, with no password at all.
- Three commands need no password with `sudo`: `zzz`, `reboot` and `poweroff`, for the power menu. `sudo -l` lists exactly what you may run.

Firefox is the widest door, because its whole job is to run what strangers send. Its rules are set for everyone in `/etc/firefox/policies/policies.json`: pages load over HTTPS only, tracking protection is on, and nothing is reported back. `about:policies` lists them.

## exercise
You will open a door yourself, look at it, and close it. Python comes with a tiny web server that hands out the files of the folder it is started in.

1. In a terminal, type `mkdir -p ~/try/doors && cd ~/try/doors`, then `echo hello > page.txt`, then `python3 -m http.server --bind 127.0.0.1 8000`. It keeps running.
2. In a second terminal, predict the `Local Address:Port` of the new line, then run `ss -tlnp`. Fetch the file with `curl http://127.0.0.1:8000/page.txt`.
3. Predict: could a phone in your home fetch that file?
4. Change one thing. Stop the server with `Ctrl+C` and start it again without `--bind 127.0.0.1`. Predict the new address in `ss -tlnp`, and answer step 3 again.
5. Stop the server with `Ctrl+C`. Predict what `curl` says now, and what `ss -tlnp` shows. Then remove the folder: `cd` and `rm -r ~/try/doors`.

```hint
The address in front of the port says who can knock. With no --bind the server listens at every address. With no server at all, who is there to answer?
```

```answer
1. The server prints

   Serving HTTP on 127.0.0.1 port 8000 (http://127.0.0.1:8000/) ...

2. ss -tlnp

   LISTEN 0 5  127.0.0.1:8000  0.0.0.0:*  users:(("python3",pid=14969,fd=3))

   curl http://127.0.0.1:8000/page.txt

   hello

   The program is named, because the process is yours. Your pid
   will differ.

3. No. 127.0.0.1 exists only inside this PC. A phone that asks for
   port 8000 at this PC's home address finds nothing listening there.

4. python3 -m http.server 8000
   ss -tlnp

   LISTEN 0 5  0.0.0.0:8000    0.0.0.0:*  users:(("python3",pid=14982,fd=3))

   Now every device at home can fetch page.txt, and every other file
   in the folder the server was started in. One missing option
   changed who may knock. The router still keeps the internet out.

5. curl http://127.0.0.1:8000/page.txt

   curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms:
   Could not connect to server

   ss -tlnp has no line for port 8000. The door was the running
   program. With no listener, the kernel refuses the connection.
```

## quiz
```quiz
q: On a Linux PC, `ss` shows a music service listening at 127.0.0.1:6600. Can a phone on the same home network connect to it? Why?
a: No. 127.0.0.1 is the address a machine uses to talk to itself; it exists only inside that PC. A phone would have to connect to the PC's home address, and nothing listens there on port 6600.
```

```quiz
q: A small server you started shows in `ss` as 0.0.0.0:8000 where yesterday it showed 127.0.0.1:8000. What changed, and for whom?
a: It now listens at every address the PC has, not only its own inner one. Every device on the same network can connect and read what the server offers; yesterday only programs on the PC itself could.
```

```quiz
q: This PC runs no firewall. Why is a port on which no program listens still not a way in?
a: A connection needs a process to receive it. When nothing listens on a port, the kernel answers "connection refused" and no program ever sees the data. A firewall matters for ports where something does listen.
```

```quiz
q: The kernel option `mitigations=off` makes this PC faster. What exactly is given up, and which habit limits the risk?
a: The guards against attacks in which one program reads another's memory through the traces of the processor's guessing ahead. The risk comes from code you did not choose, mostly web pages, so keeping the browser updated is the habit that matters.
```

```quiz
q: This PC is switched off and its disk is taken out and connected to another computer. Do the lock screen and the account password protect the files on it?
a: No. The lock screen guards the running desktop, and the password is checked by this system when someone logs in. The disk is not encrypted, so another system reads the files without asking for it.
```

```quiz
q: On this PC `ss -tulpn` shows UDP port 68 open at 0.0.0.0, although the PC offers no service to the network. Which program holds it, and why can it not listen at one address only?
a: dhcpcd. The router's answer that gives the PC its address arrives at that port, and it must be heard before the PC has an address of its own to listen at.
```

## mistakes
- Reading `0.0.0.0` as "nothing". It means every address: that door is open to the network.
- Assuming a firewall is running because another PC had one. Check with `ss` and `lsmod`. A port is closed only when nothing listens on it or a rule drops its packets.
- Starting a test server without `--bind 127.0.0.1` in a folder with private files. Everything in that folder can be fetched by every device at home until you stop it.
- Leaving LocalSend or Transmission open all day without need. Its door stays open while it runs. Close it when the files have arrived.
- Trusting the lock screen to protect a PC that can be carried away. It protects the desktop from a passer-by, not the disk from a thief.

## recap
- A way in from the network needs a listening process, at a reachable address, with nothing dropping the connection on the way.
- `127.0.0.1` is this PC alone; `0.0.0.0`, `[::]` and `*` are every address. `ss -tulpn` shows which is which.
- Almost nothing listens on this PC, which is why it runs no firewall; doors open only while Transmission or LocalSend run.
- Every program you start acts with your rights, so what you run and what Firefox opens is part of the surface.
- Speed was chosen over the processor mitigations, and the disk is not encrypted: both are known trades.

## next
Next: the password that guards the doors inside, how it is kept on the disk, and how passwords are broken.
