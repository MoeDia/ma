---
id: logs
title: Where the system writes what happened: logs
part: system
order: 452
minutes: 24
needs: [services-runit]
---
## idea
A program you start in a terminal tells you what it is doing: it prints. A service has no terminal. When dhcpcd is given an address, or fails to get one, in the middle of the night, where does it say so? And when it is not one program but twenty, and the kernel too, who keeps their lines in order, marks the time, and stops the pile from filling the disk?

```term log
a file that grows by one line for each thing that happened, with the time. Lines are only ever added at the end.
```

On this PC one service collects every line. A program hands its line to the system log with two labels. The facility says what kind of sender it is: `daemon` for services, `auth` for logins and sudo, `kern` for the kernel, `user` for ordinary programs. The priority says how serious the line is: `debug`, `info`, `notice`, `warn`, `err`. The service `socklog-unix` receives the lines, and its partner `svlogd` writes each one, with the time, into folders under `/var/log/socklog`:

- `daemon`: what the services say.
- `kernel`: what the kernel says.
- `secure`: logins and every use of sudo.
- `xbps`: every package installed, updated or removed.
- `errors`: lines of priority `err` or worse, from any sender.
- `everything`: all of it in one place.

One line can land in several folders. In each folder the file `current` holds the newest lines.

The kernel is a special case, because it speaks before any disk is ready.

```term ring buffer
a store of fixed size in memory, in which each new line takes the place of the oldest. The kernel keeps its messages in one, and `sudo dmesg` prints it.
```

A small service, `nanoklogd`, copies the kernel's lines into the system log, so they reach the `kernel` folder and are still there after a restart.

The folders are closed to other users and open to the group `socklog`. You were put in that group at install, so you read the logs without `sudo`. Four tools are enough:

- `tail -n 20 FILE` prints the last 20 lines. A log is in time order, so the news is at the end.
- `tail -f FILE` stays, and prints new lines as they arrive, until `Ctrl+C`.
- `grep WORD FILE` prints only the lines that hold the word. `-i` ignores capitals, `-c` counts the lines.
- `less FILE` lets you scroll. `G` jumps to the end, `q` quits.

`svlogtail daemon` joins two of them: it prints the whole `daemon` log, then follows it.

## example
Write a line of your own into the system log, then find it. `logger` hands a line to the log, and `-t` sets the tag, the name in front of the text. Unless told otherwise it uses the facility `user` and the priority `notice`. Predict first: which folder will hold the line?

```bash
logger -t course "it works"
tail -n 1 /var/log/socklog/user/current
```

```output
2026-12-31T04:14:35.64616 user.notice: Dec 31 08:14:35 course: it works
```

```picture
 2026-12-31T04:14:35.64616 user.notice: Dec 31 08:14:35 course: it works
 |                         |    |       |               |       |
 when svlogd wrote it,     |    |       when the sender |       the text
 in UTC                    |    |       sent it, by     the tag:
                           |    |       this PC's clock who says it
                    facility    priority
```

Look at the two times. They are four hours apart, and both are right. The first is stamped by `svlogd` in UTC, the one time that is the same everywhere. The second was written by the sender in this PC's own time, which is four hours ahead. The next lesson explains both. Your line stays in the log; it does no harm, and nothing needs undoing.

Now a real question: what has dhcpcd said? Its lines are in `daemon`, among those of every other service. `grep` picks them out. The `|` passes them on to `tail`, which keeps the last two, and `cut -c 40-` drops the first 39 characters of each line, the first stamp and the labels, so that the lines fit this page.

```bash
grep -c dhcpcd /var/log/socklog/daemon/current
grep leased /var/log/socklog/daemon/current | tail -n 2 | cut -c 40-
```

```output
189
Dec 23 15:47:00 dhcpcd[745]: enp8s0: leased 192.168.1.20 for 86400 seconds
Dec 31 07:25:55 dhcpcd[745]: enp8s0: leased 192.168.1.20 for 86400 seconds
```

dhcpcd has written 189 lines since this log file began, and twice it was given this PC's network address. The number in square brackets is its PID. Your lines will differ; the lesson on the network reads them in full.

## deeper
```picture
 dhcpcd  --prints--> vlogger --+
 chronyd --prints--> vlogger --+
 sudo, xbps, logger -----------+--> /dev/log --> socklog --> svlogd
 kernel --> ring buffer --> nanoklogd --+                      |
                                                               v
      /var/log/socklog/   daemon/current      each folder's config
                          kernel/current      file says which lines
                          secure/current      it takes
                          everything/current
```

A service does not know about any of this. It prints to its standard output, as any program does. Its folder in `/etc/sv` holds a second, smaller service in a folder named `log`, and runit joins the output of the first to the input of the second with a pipe, the same channel that `|` makes at the prompt. For dhcpcd the logger is `vlogger -t dhcpcd -p daemon`: it tags each line and hands it to the system log. This is the second process that `sudo sv status dhcpcd` shows as `log`.

`/dev/log` is not a file on the disk. It is a meeting point that the kernel keeps, where any program can leave a line for `socklog` to pick up.

The logs cannot fill the disk. When a `current` file reaches about a million bytes, `svlogd` puts it aside under a name that starts with `@` and begins a new one. It keeps ten old files for each folder and removes the oldest. So a log holds the recent past, not all of it.

Three limits. Kernel lines carry no date of their own: `[ 9289.666746]` counts seconds since the kernel started, and that count stands still while the PC sleeps. To find them by time, search for the first stamp, the one in UTC. Second, the priority is the sender's own opinion. Some programs call harmless things errors, and a PC that works well still has lines in `errors`. Third, the desktop keeps a log apart from these: what Sway and the programs it starts complain about goes to `~/.local/state/sway.log`, which is written new at every login.

## exercise
1. Predict first: the line `logger -p user.err -t course "something failed"` has the facility `user` and the priority `err`. In which of these folders will it appear: `user`, `daemon`, `errors`, `everything`? Send it, then ask with `grep -l "something failed" /var/log/socklog/*/current`. `-l` prints only the names of the files that hold the words.
2. Change one thing and predict again: the same with `-p user.info` and the text `"all is well"`.
3. Which package was the last one that xbps changed on this PC? Find its line.
4. If you have a USB stick: plug it in, wait five seconds, and read the last three lines the kernel wrote.

```hint
Each folder takes lines by their labels: user takes the facility user, errors takes the priority err from any facility, everything takes all. For step 3 there is a folder for xbps alone, and the news is at the end of a log.
```

```answer
1. logger -p user.err -t course "something failed"
   grep -l "something failed" /var/log/socklog/*/current

   /var/log/socklog/errors/current
   /var/log/socklog/everything/current
   /var/log/socklog/user/current

   Not daemon: that folder takes only the facility daemon.

2. logger -p user.info -t course "all is well"
   grep -l "all is well" /var/log/socklog/*/current

   /var/log/socklog/everything/current
   /var/log/socklog/messages/current
   /var/log/socklog/user/current

   Not errors now: info is below err. The folder messages takes
   info, notice and warn, so the line is there in its place.

3. tail -n 1 /var/log/socklog/xbps/current
   The line ends like this (yours names another package):
   xbps-install: Installed `gthumb-3.12.8.2_2' successfully (rootdir: /).

4. tail -n 3 /var/log/socklog/kernel/current
   Among the lines, after the first stamp:
  kern.info: [ 9289.666685]  sda: sda1 sda2
  kern.notice: [ 9289.666746] sd 6:0:0:0: [sda] Attached SCSI removable disk

   The kernel found a disk, named it sda, and found two parts on it.
   Your names and numbers will differ.
```

## quiz
```quiz
q: On this PC a service has no window. It started and stopped again at once, and you want to know why. Where did its words go, and how do you see only its lines?
a: Its output is passed to the system log with the facility `daemon`, so it is in `/var/log/socklog/daemon/current`. `grep NAME` on that file keeps only its lines, and `tail` shows the newest.
```

```quiz
q: A line in this PC's system log begins with `2026-12-31T04:14:35` and also holds `Dec 31 08:14:35`. Why are there two times, and why do they differ?
a: The first is stamped by `svlogd` in UTC when it writes the line. The second was put there by the sender in the PC's local time, which is four hours ahead of UTC here. Both name the same moment.
```

```quiz
q: Services on this PC write log lines for years. Why can the logs under `/var/log/socklog` never fill the disk?
a: `svlogd` starts a new `current` file when the old one reaches about a million bytes, and keeps only ten old files for each folder, removing the oldest. The price is that very old lines are gone.
```

```quiz
q: The kernel keeps its messages in a ring buffer. What does that mean for a message from early in the day on a busy PC, and why can this PC still show it?
a: The buffer has a fixed size, so new lines push the oldest out, and `dmesg` no longer shows them. Here `nanoklogd` copied every line into the system log as it appeared, so it is still in `/var/log/socklog/kernel`.
```

```quiz
q: You read `/var/log/socklog/secure/current` without `sudo`. A second user account made on the same PC could not. What decides it?
a: The folder belongs to root and to the group `socklog`, with read access for the group and none for others. You are a member of that group; a new account is not, until it is added.
```

```quiz
q: A line in the log has the priority `err`. Does that prove something is broken?
a: No. The priority is the sender's own judgement, and some programs call harmless things errors. Compare with the lines the log holds on a day when all is well.
```

## mistakes
- Reading a log from the top. The oldest lines come first, thousands of them. Start at the end: `tail`, or `G` in `less`.
- Looking only when something has broken. Then every odd line looks like the cause. Read the logs once on a good day, so that you know what is normal.
- Searching the kernel's lines for the time on the wall clock. They carry only the first stamp, in UTC, four hours behind this PC's clock. Search for that one.
- Thinking the terminal is stuck after `tail -f` or `svlogtail`. They wait for new lines for ever. `Ctrl+C` ends them.
- Opening a log in an editor to tidy it. A log is a record: lines are added at the end and never changed. Read it with `less`.

## recap
- Services and the kernel have no window; their lines go to `/var/log/socklog`, sorted into folders by sender and by priority.
- The newest lines are at the end of each folder's `current`: `tail` shows them, `grep` picks out a service or a word.
- Every line starts with a stamp in UTC; the sender's own time, where there is one, is local.
- Old lines are removed by design, so the logs stay small.
- You may read them because you are in the group `socklog`.

## next
Next: the two times in every line: what UTC is, and how this PC knows what time it is.
