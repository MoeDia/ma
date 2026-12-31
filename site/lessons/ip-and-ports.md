---
id: ip-and-ports
title: Addresses and ports: who talks to whom
part: system
order: 462
minutes: 26
needs: [the-network]
---
## idea
The last lesson gave this PC an address. Three problems remain. Data does not flow down a cable like water: many devices share the same cables, so each piece must say where it is going. One address is shared by many programs at once: Firefox, the music, an update. When something arrives for 192.168.1.20, which program is it for? And 192.168.1.20 is used in millions of homes. How can a server on the other side of the world answer yours?

```term packet
a small piece of data with a label: the address it comes from and the address it goes to. Everything sent over a network is cut into packets, about 1500 bytes each, and put together again at the other end.
```

```term port
a number from 1 to 65535 that names one conversation partner on a device. An address with a port, like `127.0.0.1:6600`, names one program.
```

A program that waits for others listens on a port that is known in advance: 443 for HTTPS, 80 for HTTP, 53 for DNS. The program that starts a conversation is given a free port by the kernel for that one conversation, on this PC a number between 32768 and 60999. So every connection is four numbers: from address and port, to address and port. That is how the answers for ten browser tabs find the right tab.

```term localhost
the address 127.0.0.1, which on every device means "this same device". Packets sent there never leave the PC.
```

Programs meant only for you listen on 127.0.0.1: the music service on port 6600, and this course itself, which a small program serves to Firefox on port 8417. A program that listens on `0.0.0.0` listens on every address the device has, and other devices can reach it.

```term private address
an address from a range that anybody may use at home and that is never sent across the internet: 10.x.x.x, 172.16.x.x to 172.31.x.x, and 192.168.x.x.
```

```term NAT
network address translation: the router puts its own public address on every packet that leaves the house, and puts yours back on the answer.
```

Your address is unique only inside your home. The router holds the one public address that the provider gave it. It follows that you can start a conversation with the outside, and nobody outside can start one with you: an arriving packet that answers nothing is dropped.

## example
See the doors that are open now. `ss` lists connections: `-t` for the usual kind (TCP), `-l` only those that listen, `-n` numbers as they are.

```bash
ss -tln
```

```output
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port
LISTEN 0      5          127.0.0.1:6600       0.0.0.0:*
LISTEN 0      5          127.0.0.1:8417       0.0.0.0:*
```

Two programs wait, both on 127.0.0.1: mpd, and the server of this course. No door is open to other devices.

Now open one of your own. Python brings a small web server that hands out the files of the folder it starts in. It keeps its terminal, so open a second terminal for the other commands.

```bash
mkdir -p ~/try/net && cd ~/try/net
echo "Meet at the north gate" > note.txt
python3 -m http.server 8000 --bind 127.0.0.1
```

In the second terminal, predict what is new in `ss -tln`, then ask for the file. `curl` fetches an address and prints what comes back; `-v` also prints what it does on the way.

```bash
ss -tln
curl -v http://127.0.0.1:8000/note.txt
```

```output
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port
LISTEN 0      5          127.0.0.1:6600       0.0.0.0:*
LISTEN 0      5          127.0.0.1:8000       0.0.0.0:*
LISTEN 0      5          127.0.0.1:8417       0.0.0.0:*
*   Trying 127.0.0.1:8000...
* Established connection to 127.0.0.1 (127.0.0.1 port 8000) from
  127.0.0.1 port 47806
...
Meet at the north gate
```

The line that begins `* Established` is one line on the screen, and it holds the four numbers: to 127.0.0.1 port 8000, from 127.0.0.1 port 47806. Your program chose 8000. The kernel chose 47806 for curl, for this one conversation, and your number will differ. The first terminal shows a line for the request.

Now the case that surprises. Leave the server running and start a second one on the same port. It ends by itself. Then stop the first with `Ctrl+C` and ask for the file again.

```bash
python3 -m http.server 8000 --bind 127.0.0.1
curl http://127.0.0.1:8000/note.txt
```

```output
OSError: [Errno 98] Address already in use
curl: (7) Failed to connect to 127.0.0.1:8000 after 0 ms: Could not
connect to server
```

The second server ends with a long complaint whose last line is the first one here. An address with a port names one program, so the kernel refuses to give the same pair to two. And with nobody listening, curl fails after 0 ms: the kernel itself answers "nobody here" at once. A wait of many seconds would mean something else: the packets got no answer at all.

## deeper
An address is 32 bits: four bytes, each written as a number from 0 to 255. In `192.168.1.20/24` the `/24` says that the first 24 bits, three of the four numbers, name the network, and the last names the device on it. That is how the route table of the last lesson tells a neighbour from a stranger.

```picture
 this PC               router                     far server
 192.168.1.20          inside:  192.168.1.1       185.199.109.153
                       outside: 203.0.113.7

 from 192.168.1.20:47806 ---> from 203.0.113.7:47806 ---> to :443
                              (the router notes the swap)
 to   192.168.1.20:47806 <--- to   203.0.113.7:47806 <--- from :443
```

The far server never sees 192.168.1.20. It sees the router's public address, which this PC never sees in turn: no command here can print it. 203.0.113.7 stands in for it in the picture.

Between the router and the far server are more routers, each passing the packet one step on. You can count them. Every packet carries a counter, the `ttl`. Each router takes one off, and a packet that reaches zero is thrown away, so that a lost packet cannot circle for ever. Most systems start the counter at 64.

```bash
ping -4 -n -c 1 voidlinux.org
```

```output
PING voidlinux.org (185.199.109.153) 56(84) bytes of data.
64 bytes from 185.199.109.153: icmp_seq=1 ttl=59 time=6.80 ms
```

The answer arrived with 59 left: five routers stood between. `-4` asks for the four-number kind of address and `-n` for numbers without names. `traceroute -4 -n voidlinux.org` uses the counter as a tool. It sends packets that start at 1, then 2, then 3. Each one dies a router further away, and the router that throws it away sends a note back, which names it. A line of stars is a router that sends no note; it still passes packets on.

The long addresses with colons that `ip -br addr` also shows are IPv6, the newer kind: 128 bits, enough for every device to have a public one. Whether your provider hands them out differs from home to home.

## exercise
Use two terminals and the folder `~/try/net` from the example.

1. Start the server again, this time on port 8001: `python3 -m http.server 8001 --bind 127.0.0.1`. Predict the exact line that `ss -tln` gains, then look.
2. Fetch the note through the new port with `curl`.
3. Change one thing and predict: fetch it with `curl http://192.168.1.20:8001/note.txt`, with your own address from `ip -br addr` in place of 192.168.1.20. The PC is the same. Does it work?
4. Stop the server with `Ctrl+C`. Then read the counter: run `ping -c 1 127.0.0.1` and `ping -c 1` to your router. What `ttl` do you expect from each, and why?

```hint
In step 3, look at the Local Address column of ss -tln: on which address is the program listening? In step 4, ask how many routers a packet passes on the way to this same PC, and on the way to the router itself.
```

```answer
1. LISTEN 0      5          127.0.0.1:8001       0.0.0.0:*

2. curl http://127.0.0.1:8001/note.txt
   Meet at the north gate

3. curl http://192.168.1.20:8001/note.txt
   curl: (7) Failed to connect to 192.168.1.20:8001 after 0 ms: Could
   not connect to server

   No. The program listens on 127.0.0.1 only, and 192.168.1.20 is
   another address, though it belongs to the same PC. A door is an
   address and a port together. This is what keeps mpd and the
   course's server away from other devices.

4. ping -c 1 127.0.0.1
   64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.012 ms
   ping -c 1 192.168.1.1
   64 bytes from 192.168.1.1: icmp_seq=1 ttl=64 time=0.179 ms

   Both 64: no router stands between this PC and itself, or between
   it and the router. Only the times differ. (A router that starts
   its counter at another number shows that number.)
```

## quiz
```quiz
q: One PC has one IP address, and a browser with ten tabs open to the same website. How does each answer from the site find the right tab?
a: Each connection has four numbers: the two addresses and two ports. The site's port is the same for all, but the kernel gave each of the browser's connections a different port on its own side, and each answer is addressed to that port.
```

```quiz
q: A program listens on `127.0.0.1:6600`. Can a phone on the same home network connect to it? Why?
a: No. 127.0.0.1 means "this same device" on every device, and packets sent there never leave it. To be reachable from other devices a program must listen on the PC's network address or on `0.0.0.0`.
```

```quiz
q: At home, `curl` to an address and port fails at once with "could not connect". Another time it waits many seconds and then gives up. What is the difference between the two cases?
a: Failing at once means the device was reached and its kernel answered that no program listens on that port. A long wait means no answer came back at all: no device at the address, or something on the way dropped the packets.
```

```quiz
q: Your PC's address is 192.168.1.20, and so is a PC's in another home. Why do the answers from a website not get mixed up between the two homes?
a: 192.168.x.x addresses are private and never cross the internet. Each home's router puts its own public address on packets that leave and reverses the swap for the answers (NAT). The website sees two different public addresses.
```

```quiz
q: A second program is started on a port where another already listens on the same address. What happens, and what rule explains it?
a: The second fails with "Address already in use". An address with a port must name exactly one program, or the kernel could not know which of the two an arriving packet is for.
```

```quiz
q: `ping` to a far server shows `ttl=59`, and `ping` to your own router shows `ttl=64`. What does the difference tell you?
a: Every router on the way takes one off the counter. If both started at 64, the far answer passed five routers and the router's answer passed none.
```

## mistakes
- Reading `0.0.0.0` in the Local Address column as "nowhere". It means every address of the device: that door is open to other devices too. `127.0.0.1` is the one that is closed to them.
- Trying to reach a program on another device with `127.0.0.1`. That address is always the device you are sitting at. Use the other device's own address.
- Looking for your public address in `ip -br addr`. It shows the private one. The public address lives on the router.
- Reading stars in `traceroute` as "the network is broken there". A router may pass packets on and still send no note back. If `ping` to the far end answers, the path works.
- Closing the terminal of a server and wondering why its port is still taken. A program started with `&` or in another window may still run. `ss -tlnp` adds the name and PID of your own programs.

## recap
- Everything travels as packets, each labelled with a from and a to address.
- A port names one program on an address; a connection is four numbers, two addresses and two ports.
- 127.0.0.1 is this device alone; what listens there cannot be reached from outside.
- Home addresses are private; the router swaps in its public address on the way out and back, so conversations can only start from inside.
- `ss -tln` shows what listens, `ping` whether packets go there and back, `traceroute` the routers on the way.

## next
Next: you type names, but packets need numbers. How a name becomes an address before any page loads.
