---
id: services-runit
title: Services start and stop with runit
part: system
order: 450
minutes: 25
needs: [what-void-is]
---
## idea
Some programs must run all the time, with no window and nobody to start them: the one that gets the network address, the one that keeps the clock right, the one that plays the music. The problem has three parts. Who starts them when the PC starts? Who notices when one of them crashes? And how do you stop one, or start it again, without a restart of the whole PC?

```term service
a program that runs in the background with no window, started without you, and started again if it stops.
```

You know that every process has a parent, and that a parent is told when its child ends. runit is built on that one fact.

```term supervise
to be a program's parent for one purpose: start it, wait until it ends, and start it again.
```

A service is a folder in `/etc/sv`, for example `/etc/sv/dhcpcd`. Inside is a small file called `run` that starts the program. A service runs only when its folder is linked into `/var/service`. A program called `runsvdir` looks at that folder every five seconds. For each link it finds, it starts one supervisor, `runsv`, which runs the `run` file and waits. When the program ends, `runsv` starts it again, and waits a second between tries if it ends at once. When a link goes away, `runsvdir` stops that supervisor and its program.

This PC links these at install: `dbus`, `seatd`, `turnstiled`, `socklog-unix`, `nanoklogd`, `dhcpcd`, `chronyd`, `bluetoothd`, `lights` and `agetty-autologin-tty1`. A few of Void's own, such as `udevd` and a second text console, sit beside them.

```term sv
runit's command to talk to a supervisor: `sv status` asks how its service is, `sv down` stops it, `sv up` starts it, `sv restart` does both.
```

System services belong to root, so `sv` needs `sudo` for them: `sudo sv restart dhcpcd`.

Some services belong to you. At login, turnstile starts a second `runsvdir` that runs as you and watches `~/.config/service`: `dbus` (the bus your programs talk over), `pipewire` (sound) and `mpd` (music). A fourth, `turnstile-ready`, does no work of its own: it waits until dbus is up, tells turnstile that the login may go on, and then only waits. Your services need no `sudo`. You name them by path, as in `sv status ~/.config/service/mpd`.

To keep a service linked but not started at boot, put an empty file named `down` in its folder.

## example
Ask your own services how they are, then look at who their parents are. `ps -C runsv` lists every process named `runsv`; `--ppid` lists the children of one PID.

```bash
sv status ~/.config/service/*
ps -o pid,ppid,args -C runsv
ps -o pid,ppid,args --ppid 790
```

```output
run: /home/you/.config/service/dbus: (pid 794) 764189s
run: /home/you/.config/service/mpd: (pid 791) 764189s
run: /home/you/.config/service/pipewire: (pid 792) 764189s
run: /home/you/.config/service/turnstile-ready: (pid 793) 764189s
  PID  PPID COMMAND
  723   717 runsv lights
  724   717 runsv bluetoothd
  725   717 runsv chronyd
  ...
  730   717 runsv dhcpcd
  ...
  787   770 runsv dbus
  788   770 runsv pipewire
  789   770 runsv turnstile-ready
  790   770 runsv mpd
  PID  PPID COMMAND
  791   790 mpd --no-daemon
```

In the first four lines `run` means the service is running, the number after `pid` is its process, and the seconds count from its last start. A service that keeps crashing shows a small number that never grows.

The second list shows one `runsv` for each service, in two families. Those with parent 717 belong to the system's `runsvdir`; those with parent 770 belong to yours. In the third command put the PID of your own `runsv mpd` in place of 790: its only child is mpd itself. Your numbers will differ.

Now the case that surprises. Ask about a system service as yourself, and about your own service as root:

```bash
sv status dhcpcd
sudo sv status mpd
```

```output
warning: dhcpcd: unable to open supervise/ok: access denied
fail: mpd: unable to change to service directory: file does not exist
```

Both fail, for different reasons. `sv` does not talk to the program. It talks to the supervisor, through files in a folder named `supervise` inside the service's folder, and only the user who runs that `runsv` may open it. So root's services need `sudo`. And a bare name such as `mpd` is looked up in `/var/service`, where no `mpd` is linked. Your services take a path and no `sudo`.

## deeper
```picture
 runit (PID 1)
   |
   +- runsvdir /var/service          looks every 5 s, as root
   |    +- runsv dhcpcd
   |    |    +- dhcpcd               started by /etc/sv/dhcpcd/run
   |    |    +- vlogger              its logger (next lesson)
   |    +- runsv chronyd
   |    |    +- chronyd ...
   |    +- runsv turnstiled
   |         +- turnstiled
   |              +- runsvdir ~/.config/service     runs as you
   |                   +- runsv mpd
   |                        +- mpd
```

The `run` file of your mpd service ends with the line that matters:

```bash
exec chpst -e "$TURNSTILE_ENV_DIR" mpd --no-daemon
```

`exec` makes the shell that reads the file turn into the program, with the same PID. So the supervisor's child is mpd itself, not a shell that started mpd. `chpst -e` only sets environment variables first. `--no-daemon` tells mpd to stay in the foreground. Many services would, left alone, start a copy of themselves in the background and end at once. A supervisor would see its child end and start another, for ever. Under runit every service runs in the foreground.

This explains what the commands do. `sv down` asks the supervisor to send its child the TERM signal and not to start it again. The supervisor remembers that wish, so the service stays down until `sv up`, or until the next start of the PC, when everything linked starts unless a `down` file says no. `sv restart` is TERM, wait, start. If you stop the program yourself with `kill`, nobody told the supervisor to keep it down, so it is back within a second.

The supervisor signals only its own child. If `run` forgets `exec`, the child is a shell, and the real program is the shell's child. `sv down` then stops the shell and leaves the program running with nobody watching it.

Order at boot is not arranged by runit: all services start at once. A service that needs another checks in its own `run` file and ends if the other is not there yet. One second later it is tried again.

## exercise
Make a service of your own, watch runit keep it alive, and remove it. `sleep 600` stands in for a real program: it does nothing for ten minutes.

1. Make the folder and its `run` file, then make the file executable:
   `mkdir ~/.config/service/nap` and `cd ~/.config/service/nap`, then `echo '#!/bin/sh' > run`, `echo 'exec sleep 600' >> run` and `chmod +x run`.
2. You started nothing. Predict: is `sleep 600` running ten seconds from now? Check with `sv status ~/.config/service/nap`.
3. Note the PID and stop the program with `kill PID`. Predict what `sv status` shows two seconds later, then look.
4. Now change one thing: stop it with `sv down ~/.config/service/nap`. Predict again, wait a few seconds and look.
5. Remove the service with `rm -r ~/.config/service/nap`, wait ten seconds and ask for its status once more.

```hint
Who started sleep in step 2, and who is its parent? In step 3 nobody told that parent to keep it down. In step 4 somebody did.
```

```answer
2. Yes. Your runsvdir found the new folder within five seconds and
   started a runsv for it, which ran the run file.

   sv status ~/.config/service/nap
   run: /home/you/.config/service/nap: (pid 14417) 6s

3. kill 14417
   sv status ~/.config/service/nap
   run: /home/you/.config/service/nap: (pid 14945) 2s

   A new PID and a small number: the supervisor saw its child end
   and started it again.

4. sv down ~/.config/service/nap
   sv status ~/.config/service/nap
   down: /home/you/.config/service/nap: 4s, normally up

   It stays down. The supervisor was asked to keep it so, and it
   remembers. "normally up" says there is no down file, so it would
   start again at the next login.

5. rm -r ~/.config/service/nap
   sv status ~/.config/service/nap
   fail: /home/you/.config/service/nap: unable to change to service
   directory: file does not exist

   (One line on the screen.) runsvdir saw the folder go and stopped
   its supervisor. Your PIDs and seconds will differ.
```

## quiz
```quiz
q: Under runit you stop a service's program with `kill`, and a second later it is running again with a new PID. Why, and how do you stop it so that it stays stopped?
a: Its supervisor, `runsv`, is its parent: it was told that the child ended and started it again. `sv down` asks the supervisor itself to stop the program and keep it down.
```

```quiz
q: On Void, what decides whether a service in `/etc/sv` runs at all?
a: A link to its folder in `/var/service`. `runsvdir` looks there every five seconds: a new link gets a supervisor and the service starts; when the link is removed, the service is stopped.
```

```quiz
q: Why must the `run` file of a runit service end with `exec PROGRAM`, and keep the program in the foreground?
a: `exec` turns the shell into the program, so the supervisor's child is the program itself: it can signal it and sees it end. A program that put itself in the background would look ended, and be started again and again.
```

```quiz
q: `sv status dhcpcd` fails for you with "access denied", but `sv status ~/.config/service/mpd` works. What is the difference?
a: `sv` talks to a supervisor through files in the service's `supervise` folder, which only the user running that supervisor may open. dhcpcd's supervisor runs as root, so it needs `sudo`; mpd's runs as you.
```

```quiz
q: `sv status` shows a service as `run` with 1s, and a moment later with 0s, then 1s again. What is happening, and where would you look next?
a: The program keeps ending, and the supervisor starts it again every second. Look at what the program says when it starts: its lines in the logs.
```

```quiz
q: A system service is linked in `/var/service`, but you want it not to start at boot, and to start it by hand when needed. What do you do?
a: Put an empty file named `down` in its folder: `sudo touch /etc/sv/NAME/down`. The supervisor then waits for `sudo sv up NAME`.
```

## mistakes
- Running `sudo sv restart mpd`. Root's `sv` looks in `/var/service`, where mpd is not linked, and fails. Your services take their path and no `sudo`: `sv restart ~/.config/service/mpd`.
- Stopping a service's program with `kill` and wondering why it is back. Its supervisor restarts it by design. Use `sv down`.
- Expecting `sv down` to last over a restart of the PC. It lasts until `sv up` or the next boot. For a lasting stop, add the `down` file, or remove the link from `/var/service`.
- Editing a `run` file in `/etc/sv` that came with a package. An update may replace it. Copy the folder under a new name in `/etc/sv`, change the copy, and link that one.
- Writing a `run` file without `exec`. The supervisor then watches a shell, and `sv down` leaves the real program running.

## recap
- A service is a folder with a `run` file. It runs when the folder is linked into `/var/service`, or sits in `~/.config/service` for your own.
- Each service has a supervisor, `runsv`, that is its parent: it starts the program and starts it again when it ends.
- `sv` talks to the supervisor, not to the program: `status`, `up`, `down`, `restart`. System services need `sudo`; yours take a path.
- The `run` file ends in `exec` and keeps the program in the foreground, so the supervisor's child is the program itself.

## next
Next: where services and the kernel write down what happened, and how to read it.
