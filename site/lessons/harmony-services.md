---
id: harmony-services
title: Harmony, programs as services
part: projects
order: 60
minutes: 30
needs: [harmony-memory]
---
## idea
Nearly every program you wrote in this course is a tool: you start it, it reads, it prints, it ends. Its mistakes end with it. A leak is given back at exit, a wrong guess about its output shows on your screen, and what it knew is gone, which is fine because it was done. The other kind of program does not end. The database server, mpd and Sway wait for others to ask, for days. The problem of this lesson: what changes when a program of yours has to be that kind?

You know the pieces. runit keeps a service running: `runsv` is the parent, it starts the file `run` in the service's folder, waits, and starts it again when it ends. Other programs find the service at a socket. This lesson joins them around one small program and looks at what the program itself must do.

```term service
a program that does not end by itself: it waits for requests, answers each, and waits again. A supervisor starts it without you and starts it again if it stops.
```

Five things are different for a service.

- **It has no terminal.** Nobody reads its place 1 on a screen. Under runit its output goes into a pipe to a second program, a logger, which writes it to a file.
- **It may be started again at any moment.** Whatever it kept only in its memory is gone after a restart. What must survive belongs in a file or a database.
- **It is found, not started.** Its callers need a fixed address and port. `127.0.0.1` keeps it reachable from this PC only.
- **It runs long.** A leak of a few bytes per request, harmless in a tool, grows without end.
- **It is stopped by a signal.** `sv down` sends TERM, and the process ends wherever it happens to be.

Under runit two more rules hold, from the lesson on services: the program stays in the foreground, and `run` starts it with `exec`, so that the supervisor's child is the program itself.

You have a second `runsvdir` of your own that watches `~/.config/service`. A folder or a link placed there becomes a service within five seconds, with no `sudo`.

## example
A service that counts its visitors. Make its folder with a place for the logger:

```bash
mkdir -p ~/code/harmony/visits/log
cd ~/code/harmony/visits
```

Save `visits.py` there. It is the server of the lesson on sockets, with an answer in the form a web client understands: a status line, an empty line, then the text:

```python
import socket

count = 0
door = socket.create_server(("127.0.0.1", 8765))
print("listening on port 8765")
while True:
    talk, caller = door.accept()
    talk.recv(1024)
    count += 1
    answer = f"HTTP/1.0 200 OK\r\n\r\nvisit {count}\n"
    talk.sendall(answer.encode())
    talk.close()
    print("visit", count)
```

Save `run`. The first `exec` sends place 2 where place 1 goes, so errors reach the log too. The second turns the shell into the program:

```bash
#!/bin/sh
exec 2>&1
exec python3 visits.py
```

And `log/run`, the logger. `svlogd -tt .` reads lines from its place 0, stamps each with the time in UTC, and writes them to the file `current` in its folder:

```bash
#!/bin/sh
exec svlogd -tt .
```

Make both files executable, hand the folder to your `runsvdir` with a link, wait, and ask:

```bash
chmod +x run log/run
ln -s ~/code/harmony/visits ~/.config/service/visits
sleep 7
sv status .
curl -s http://127.0.0.1:8765/
curl -s http://127.0.0.1:8765/
curl -s http://127.0.0.1:8765/
```

```output
run: .: (pid 2047) 6s; run: log: (pid 2046) 6s
visit 1
visit 2
visit 3
```

You started nothing, and a program of yours answers. `sv` takes the path of a service's folder, and `.` is this folder: the link in `~/.config/service` leads here. It shows two processes, the service and its logger. Your PIDs differ.

Now the case that surprises. The program printed four lines. Read the log:

```bash
cat log/current
```

The file is empty. Run by hand in a terminal, the same program shows each line at once. The reason is the buffer from the lesson on system calls, and Python follows the same rule as C: to a terminal a line is written when it ends, to a pipe only when the buffer is full. Place 1 is a pipe now. The four lines sit in the memory of `python3`, and if the service is stopped they are lost.

`python3 -u` turns the buffer off. Change the last line of `run` to `exec python3 -u visits.py`, then:

```bash
sv restart .
curl -s http://127.0.0.1:8765/
cat log/current
```

```output
ok: run: .: (pid 2163) 0s
visit 1
2026-12-31_17:07:57.33693 listening on port 8765
2026-12-31_17:07:58.75212 visit 1
```

The log works. And the count began at 1 again: the old process is gone, and its 3 went with it.

## deeper
```picture
 runsvdir ~/.config/service           looks every 5 s, runs as you
   |
   +- runsv visits                    fork, exec, wait, again
        |
        +- python3 -u visits.py       started by visits/run
        |    1, 2 --> pipe ====+      print() and errors
        |    3   the door      |      127.0.0.1:8765
        |    4   one caller <--|----- curl, Firefox, any client
        |                      v
        +- svlogd -tt .        0      started by visits/log/run
             writes log/current
```

Every part of this drawing is from an earlier track. `runsv` does what `tiny.c` did in the lesson on fork and exec: fork, exec, wait, in a loop. It made the pipe before it forked, as bash does for `|`, so neither child knows about the other. The door and the caller are the two sockets of the lesson on sockets. `curl` is a separate process, started much later by someone else, and the only thing it shares with the service is an address and a port.

The restart is why the count fell back to 1. A process's memory belongs to that process. When it ends, for any reason, the kernel takes all of it back, and the next process starts from the text of the program. This is the other side of what made leaks harmless in tools. A service that must remember writes each change to a file or sends it to a database, which is itself a service that solved this problem once for everyone.

It is also why the logger is a second process and not a few lines inside the program. If the service crashes, the logger is still running, has already received everything that was written, and is ready for the next start.

Where the simple story ends. This server handles one caller at a time: while it serves one, the next waits in the door's queue. That is enough here, and not for a caller that stays connected. TERM ends this program in the middle of whatever it does; a service that writes files should catch the signal and finish its write first. And a `run` file is started with few environment variables and none of your aliases: it gets what `runsvdir` had, not what your `.bashrc` sets.

## exercise
Work in `~/code/harmony/visits`, with the service running and `-u` in `run`.

1. Look at the service's places. Take the first PID from `sv status .` and run `ls -l /proc/PID/fd | grep -o '[123] -> .*'`. Predict the three lines.
2. Stop the program behind the supervisor's back with `kill PID`. Predict what `sv status .` shows two seconds later, and what the next `curl` prints.
3. Make the count survive. With `from pathlib import Path` at the top, replace `count = 0` by two lines: `store = Path("count.txt")` and `count = int(store.read_text()) if store.exists() else 0`. After `count += 1` add `store.write_text(str(count))`. Run `sv restart .`, visit twice, `kill` the new PID, wait two seconds and visit again. Predict the number.
4. Change the tool and predict: `sv down .`, then `curl -s http://127.0.0.1:8765/` and `echo $?`. Then `sv up .` and visit once more.
5. Take the service away: `rm ~/.config/service/visits`. Wait ten seconds and run the `curl` line again.

```hint
For step 1, the door is the first thing the program opened. For
step 3, a relative path is relative to the folder the program
runs in, and runsv starts run inside the service's folder. For
step 4, nobody listens at the port: what can curl still do?
```

```answer
1. 1 -> pipe:[1921261]
   2 -> pipe:[1921261]
   3 -> socket:[1921262]

   Places 1 and 2 are the same pipe, because of exec 2>&1. Its
   other end is place 0 of svlogd. 3 is the door. The numbers in
   brackets differ on your PC.

2. run: .: (pid 2091) 2s; run: log: (pid 2046) 8s

   A new PID with a small age, and the logger kept running. runsv saw its child end and started run again. curl
   prints visit 1.

3. visit 3. The two visits wrote 1 and then 2 into
   ~/code/harmony/visits/count.txt. The restarted process read 2
   from the file before it opened its door. The count now lives
   outside the process, so it outlives it.

4. curl prints nothing and echo $? prints 7: curl could not
   connect, because no process listens at the port. sv status .
   starts with  down: .: 1s, normally up  and the logger still
   runs. After sv up, curl prints visit 4:
   even a wanted stop did not lose the count.

5. curl ends with code 7 again. runsvdir saw the link go and
   stopped the supervisor, which stopped the service and its
   logger. The folder ~/code/harmony/visits is untouched, with
   your program, the log and count.txt. Its supervise folders
   are what runsv left behind; they can stay.
```

## quiz
```quiz
q: A Python program prints a line for every request. Run in a terminal, each line shows at once. Run as a runit service with a logger, the log file stays empty for a long time. Why, and what fixes it?
a: To a terminal, standard output is written at each newline; to a pipe, only when a buffer of several thousand bytes is full. Under runit place 1 is a pipe to the logger, so the lines wait in the program's memory. Start it with `python3 -u`, or print with `flush=True`.
```

```quiz
q: A service counts requests in a variable. Its supervisor restarts it after a crash, and the count is 0 again. Why can the new process not have the old value, and where must a value live to survive?
a: A process's memory belongs to that process, and the kernel takes it all back when the process ends. The new process starts from the program's text with fresh memory. A value that must survive has to be written outside the process: to a file or to a database.
```

```quiz
q: Under runit, why does a service's `run` file start the program with `exec`, as in `exec python3 -u visits.py`?
a: `exec` replaces the shell that reads `run` with the program, keeping the PID. The supervisor's child is then the program itself, so the signal that `sv down` sends reaches it. Without `exec` the child is a shell, and stopping the shell leaves the real program running unwatched.
```

```quiz
q: `curl http://127.0.0.1:8765/` ends with exit code 7 and prints nothing. What does that say about the service, as opposed to an answer with an error in it?
a: Code 7 means curl could not connect: no process is listening at that address and port, so the service is down or listens elsewhere. An error answer would mean the opposite: a process accepted the connection and replied, and the fault is inside the program.
```

```quiz
q: A tool that runs for one second and a service that runs for a month both lose 100 bytes per request to a leak. Why does it matter for only one of them?
a: When a process ends, the kernel takes back all its memory, leaked or not, so the tool's leak lasts a second. The service never ends: every request adds 100 bytes that are never returned, and over a month and millions of requests the process grows until memory runs short.
```

```quiz
q: Under runit, a service's output is written to a file by a second process, a logger, joined to it by a pipe. What is gained by not writing the log file from inside the service itself?
a: The service only prints, as any program does, and knows nothing about files or rotation. And the logger survives a crash of the service: it has already received every line that was written, and it is still there when the supervisor starts the service again.
```

## mistakes
- Letting a service print through a buffer. The log is empty when you need it, and the last lines are lost when the service is stopped. Use `python3 -u`, or flush each line.
- Keeping state only in variables. A restart, a crash or the next login starts the program from nothing. Write what matters to a file or a database when it changes.
- Binding to `0.0.0.0` when `127.0.0.1` is enough. The service then answers every device on the network. Bind to `127.0.0.1` for anything only this PC uses.
- Forgetting `exec` in `run`, or starting the program with `&`. The supervisor then watches a shell that ends at once or is not the program, and starts copy after copy.
- Leaving a trial service linked. It starts again at every login and holds its port, and the next program that wants the port reads "Address already in use". Remove the link when you are done.

## recap
- A service is an ordinary program in a loop that never ends: accept a request, answer it, wait again.
- runit supplies what a terminal and you supplied before: `runsv` starts it and starts it again, and a logger on the other end of a pipe keeps its output.
- Its memory does not survive a restart, so lasting state goes to a file or a database.
- Its place 1 is a pipe, so output is buffered unless you turn that off.
- Clients find it by address and port, and exit code 7 from curl means nobody is listening.

## next
Next, the last lesson of the series: which language for which job, argued from the numbers you measured.
