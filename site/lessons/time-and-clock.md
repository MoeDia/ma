---
id: time-and-clock
title: What time it is, and how the PC knows
part: system
order: 454
minutes: 24
needs: [logs]
---
## idea
Every log line carried two times for one moment. That is the problem in small: "what time is it" has no single answer. Ten in the morning here is six somewhere else, and in many places the clocks are moved an hour twice a year. If a computer stored "08:14" in its files and logs, two PCs could not agree on which of two things happened first. So a computer stores one number that is the same everywhere, and turns it into local time only when it shows it to a person.

```term UTC
the world's reference time, with no zones and no summer time. Every local time is UTC plus or minus a fixed amount.
```

```term epoch
the moment the count starts: the first second of 1 January 1970 in UTC. The kernel's clock is one number, the seconds since then, and file times and time stamps are stored as that number.
```

```term time zone
the rule that turns UTC into the local time of one place. On this PC `/etc/localtime` is a link to the file that holds the rule: `Asia/Dubai`, which is UTC plus four hours.
```

So the two times in a log line are one number shown twice: once as UTC, once through this PC's zone.

Where does the number come from? There are two clocks.

```term hardware clock
a small clock on the board with a battery of its own. It keeps running while the PC is off.
```

The other is the system clock: the kernel's count, held in memory and gone when the power goes. At every start the kernel reads the hardware clock once and counts on by itself from there. Neither clock is exact. This PC's would lose about half a second a day.

So a service keeps it right. `chronyd` asks time servers on the internet, measures how far this PC's clock is off, and corrects it. And the kernel copies the corrected time back to the hardware clock every eleven minutes, so that the next start begins close to right.

A clock that is right matters more than it seems. The certificates that make HTTPS safe are valid only between two dates, as a later lesson shows. A PC that believes it is the wrong year refuses every secure site, and `update` fails with it, because xbps fetches over HTTPS.

## example
Ask for the time in three forms, then ask what second zero looks like. `date -d @N` shows the moment N seconds after the epoch. Predict the last line before you run it.

```bash
date
date -u
date +%s
date -d @0
```

```output
Thu Dec 31 10:55:12 AM +04 2026
Thu Dec 31 06:55:12 AM UTC 2026
1798700112
Thu Jan  1 04:00:00 AM +04 1970
```

The first two lines are the same moment, shown in this PC's zone (`+04`) and in UTC (`-u`). The third is the number itself: what the kernel really holds. The last is the surprise: second zero is not midnight. It was midnight in UTC, and `date` shows it through this PC's zone, where it was already four in the morning.

A zone is only a way of showing. Writing `TZ=...` in front of a command sets that environment variable for the one command, and `date` obeys it:

```bash
TZ=Asia/Tokyo date -d @1798700112
TZ=UTC date -d @1798700112
readlink /etc/localtime
```

```output
Thu Dec 31 03:55:12 PM JST 2026
Thu Dec 31 06:55:12 AM UTC 2026
/usr/share/zoneinfo/Asia/Dubai
```

One number, three clock faces. Nothing about the PC changed: no clock was set. With no `TZ`, programs read the rule from the file that `/etc/localtime` points to. The zone names are the folders and files under `/usr/share/zoneinfo`.

## deeper
```picture
 time servers on the internet
        |   chronyd asks, measures the gap, corrects gently
        v
 system clock: 1798700112, counted by the kernel in memory
        |                      ^
        | copied every         | read once,
        v 11 minutes           | when the PC starts
 hardware clock on the board, on its battery, kept in UTC

 system clock --> zone rule (/etc/localtime) --> "10:55 AM +04"
```

You can read both ends. `cat /sys/class/rtc/rtc0/time` prints the hardware clock: it is in UTC, four hours behind the rail. `chronyc tracking` prints how chronyd is doing. Three of its lines matter:

```output
System time     : 0.000822719 seconds slow of NTP time
Frequency       : 6.291 ppm slow
Leap status     : Normal
```

`System time` is the gap right now: under a thousandth of a second. `Frequency` is how wrong the clock runs when left alone: 6.291 parts in a million slow, which over the 86400 seconds of a day is the half second from above. `Leap status: Normal` means chronyd has servers it trusts; `Not synchronised` means it has none, as when the cable is out. Your numbers will differ.

chronyd corrects gently on purpose. It makes the clock run a little faster or slower until the gap is closed, so the count never jumps back and no second happens twice. A program that measures how long something took must be able to trust that. Only in its first corrections after a start or a sleep, and only when the clock is more than a second off, does chronyd set it in one step (the `makestep 1.0 3` line in `/etc/chrony.conf`). This PC's log held such a line after a night asleep: `System clock wrong by -1.858378 seconds`.

The limit of "local time is UTC plus a fixed amount" is summer time. A zone's file also holds the dates on which its clocks move, so the amount changes during the year. In such a zone one second on can be an hour later by the wall clock, and one hour of every year happens twice. The count of seconds never does that, which is why stored times use it. This PC's zone has no summer time.

## exercise
Work in a new folder: `mkdir -p ~/try/time && cd ~/try/time`.

1. Make a file with `echo tea > note.txt`. `stat -c '%Y  %y' note.txt` prints the time it was last changed, as the stored number and as text. Predict: with `TZ=UTC` in front, which of the two changes? Try it.
2. A log line starts with `2026-12-31T04:14:35`, in UTC. What did this PC's clock show at that moment? Work it out, then check with `date -d '2026-12-31T04:14:35Z'`; the `Z` means UTC.
3. Summer time. Run `TZ=Europe/Paris date -d @1774745999`. Predict what the same command prints for one second later, `@1774746000`, then run it.
4. Change one letter: `TZ=Asia/Tokio date`. Predict: an error, or a time? Which time?

```hint
The file stores a count of seconds; text is made from it at the moment of showing. For step 4, think about what a program can do when the rule it was told to use does not exist.
```

```answer
1. stat -c '%Y  %y' note.txt
   1798700144  2026-12-31 10:55:44.570907846 +0400
   TZ=UTC stat -c '%Y  %y' note.txt
   1798700144  2026-12-31 06:55:44.570907846 +0000

   The number is the same: it is what the disk holds. Only the text
   changed, because the zone is applied when the time is shown.

2. 04:14:35 UTC plus four hours is 08:14:35 here.
   date -d '2026-12-31T04:14:35Z'
   Thu Dec 31 08:14:35 AM +04 2026

3. TZ=Europe/Paris date -d @1774745999
   Sun Mar 29 01:59:59 AM CET 2026
   TZ=Europe/Paris date -d @1774746000
   Sun Mar 29 03:00:00 AM CEST 2026

   One second later by the count, one hour and one second later by
   the wall clock: that zone's rule moves its clocks on that night.

4. TZ=Asia/Tokio date
   Thu Dec 31 06:55:12 AM Asia 2026

   No error. There is no rule file named Asia/Tokio, so the time is
   shown as UTC, under a made-up label. A wrong zone name is silent.
```

## quiz
```quiz
q: On this PC `date -d @0` prints 4:00 in the morning of 1 January 1970, not midnight. Why?
a: Second zero is midnight in UTC. `date` shows every moment through the PC's time zone, and this PC's zone is four hours ahead of UTC.
```

```quiz
q: A file is saved on a PC in one time zone and the disk is carried to a PC in another. Does the file's stored time change? What does a listing show?
a: The stored time does not change: it is a count of seconds since 1970 in UTC. Each PC turns that number into text with its own zone rule, so the listing shows a different hour for the same moment.
```

```quiz
q: A PC has a hardware clock on the board and a system clock in the kernel. Why does it need both?
a: The system clock is a count in memory, lost when the power goes. The hardware clock runs on a battery while the PC is off, and the kernel reads it once at the start to know where to begin counting.
```

```quiz
q: When the clock is a little wrong, chronyd makes it run slightly fast or slow for a while. Why not set the right time at once?
a: A sudden set could move the clock backwards or skip ahead, so a second could happen twice or a measured duration come out wrong. Changing the speed closes the gap while the count keeps going forward.
```

```quiz
q: A PC's clock is set ten years in the past. Why does `update` fail and every secure website show a warning?
a: The certificates that prove a site's identity are valid only between two dates. To a clock ten years behind, none is valid yet, so every HTTPS connection is refused, and xbps fetches packages over HTTPS.
```

```quiz
q: You run a command with `TZ=Europe/Pariss` in front and get a time with no error. Is it the local time of that city?
a: No. A zone name with no rule file is not an error: the time is shown as UTC. Check the name against the files under `/usr/share/zoneinfo`.
```

## mistakes
- Comparing log stamps with the clock on the rail and finding nothing. The first stamp of each log line is in UTC, four hours behind. Subtract four hours, or search for the UTC time.
- Working out "how long did it take" from two wall-clock times. Zones and summer time make that wrong. Subtract two counts of seconds, such as two `date +%s`.
- Mistyping a zone name in `TZ`. There is no error, and the answer is UTC with an odd label. Copy the name from `/usr/share/zoneinfo`.
- Setting the clock by hand because it looks a second off. chronyd is already closing the gap; `chronyc tracking` shows it.
- Blaming the network when secure sites fail after the PC was without power for a long time. Look at `date` first: a hardware clock whose battery is empty starts at a wrong year, and stays wrong until chronyd reaches its servers.

## recap
- The kernel's clock is one number: the seconds since the start of 1970 in UTC. Files and logs store that number.
- A time zone is a rule for showing the number as local time; `/etc/localtime` names this PC's rule, and `TZ` overrides it for one command.
- The hardware clock carries the time while the PC is off; the system clock counts while it runs; chronyd keeps it right from the network.
- A wrong clock breaks more than the display: certificates, and so HTTPS and updates, depend on the date.

## next
Next: the cable that chronyd and xbps reach the world through, and how this PC gets an address on the network.
