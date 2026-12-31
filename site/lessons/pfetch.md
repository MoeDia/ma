---
id: pfetch
title: pfetch, the system at a glance
part: system
order: 430
minutes: 18
needs: [what-void-is]
---
## idea
"Which kernel are you on? How many packages? How long has it been running?" Each answer exists on this PC, and each lives in a different place: one in a file under `/etc`, one in the kernel, one in a counter under `/proc`, one in the package database. Asking four places every time is tedious.

pfetch asks them all and prints one card: Void's logo on the left, a few facts on the right. It is useful for yourself, and it is what you paste when someone who helps you asks what you are running.

Two things about it are worth more than the card.

First, pfetch is not a compiled program. It is a shell script, a text file at `/usr/bin/pfetch` that `less` can show. Every fact on the card is fetched by a few lines you can read, and each one uses a file or a command you could use yourself. Nothing on the card is secret knowledge.

Second, it has no settings file. It takes its settings from the environment, the list of variables every program receives from its parent. On this PC `~/.bashrc` exports three:

```text
export PF_INFO='ascii os kernel uptime pkgs memory' PF_COL1=2 PF_COL2=7
```

`PF_INFO` lists what to print, in order. `ascii` is the logo; each other word is one line. Besides the five used here, pfetch knows `title` (your user name and the PC's name), `host` (the model of the main board), `shell`, `editor`, `de` (the desktop) and `palette` (a strip of the terminal's colours).

`PF_COL1` is the colour of the names and `PF_COL2` the colour of the values: numbers 0 to 7 that pick from the terminal's own eight colours. 2 is green here, and 7 is the plain text colour.

Since the settings are variables, you can change them for a single run by writing them in front of the command, as with any program: `PF_COL1=4 pfetch`. The line in `~/.bashrc` is untouched, and the next plain `pfetch` looks as before.

```term uptime
the time since the kernel was started. It counts on through sleep and ends at a restart or power off.
```

## example
Print the card.

```bash
pfetch
```

```output
    _______      os     Void Linux
 _ \______ -     kernel 6.18.68_1
| \  ___  \ |    uptime 8d 23h 32m
| | /   \ | |    pkgs   930
| | \___/ | |    memory 3175M / 30997M
| \______ \_|
 -_______\
```

Your numbers differ. Now fetch four of the facts by hand, from the places pfetch reads.

```bash
rg PRETTY /etc/os-release
uname -r
cat /proc/uptime
xbps-query -l | wc -l
```

```output
PRETTY_NAME="Void Linux"
6.18.68_1
775944.18 3231689.54
930
```

The system's name is a line in a text file. The kernel reports its own version through `uname`. The first number in `/proc/uptime` is seconds since the start: 775,944 seconds are 8 days, 23 hours and 32 minutes. And `xbps-query -l` prints one line for each installed package, which `wc -l` counts.

Now the case that surprises. The card is seven rows high. Ask how many lines pfetch printed.

```bash
pfetch | wc -l
```

```output
15
```

Fifteen lines in seven rows. Look at the line that carries the first fact. `cat -A` shows the bytes a terminal would obey and not display: `␛` is the escape byte, `·` a space, `␊` the end of the line.

```bash
pfetch | cat -A | rg Void
```

```output
␛[m␛[7A␛[17C␛[32;1mos␛[m␛[2D␛[7C␛[37mVoid·Linux␛[m␊
```

pfetch first prints the seven lines of the logo. Then `␛[7A` tells the terminal to move the cursor seven rows up, and `␛[17C` seventeen columns to the right. There it writes `os` in colour 2 (`␛[32;1m`) and `Void Linux` in colour 7 (`␛[37m`). Five facts go beside the logo that way, and three empty lines bring the cursor back below it: 7 + 5 + 3 = 15.

## deeper
Where each line of the card comes from:

```picture
 /etc/os-release  --- PRETTY_NAME ----------+
 the kernel  -------- uname -r -------------+
 /proc/uptime  ------ seconds since start --+--> pfetch --> terminal
 xbps  -------------- xbps-query -l, counted+     ^
 /proc/meminfo  ----- six numbers, one sum -+     |
                                                  |
 the environment  --- PF_INFO  PF_COL1  PF_COL2 --+
 (from ~/.bashrc)     what to print, in which colours
```

The script is long because it knows many systems, but the part for each fact is short. Its sections are named after the words of `PF_INFO`:

```bash
rg -n '^get_' /usr/bin/pfetch
```

```output
101:get_title() {
118:get_os() {
285:get_kernel() {
298:get_host() {
367:get_uptime() {
441:get_pkgs() {
553:get_memory() {
756:get_wm() {
886:get_de() {
896:get_shell() {
901:get_editor() {
907:get_palette() {
922:get_ascii() {
```

`less +553 /usr/bin/pfetch` opens the script at the memory section. A comment there gives the sum it uses: the total, plus the memory-only files, minus what is free, minus the cache. That is a different sum from the one `free` uses, which is total minus available. The two programs read the same file, `/proc/meminfo`, at the same moment and print different numbers: above, pfetch said 3175M while `free -m` said 3307. Neither is wrong. "Used memory" has no single definition, and a number means something only when you know the sum behind it.

Two more limits of the card. The `editor` and `shell` lines are not looked up anywhere: pfetch prints what the environment variables `VISUAL` or `EDITOR`, and `SHELL`, hold, so they show what is set, not what is installed. And a word in `PF_INFO` that pfetch does not know is skipped without any message. A typo does not give an error; it gives a card with a line missing.

The environment explains one more thing. `~/.bashrc` is read when a terminal's shell starts, and its exports are copied into every program started from that shell. Edit the export line, and the terminal you are in still holds the old values; a new terminal has the new ones.

## exercise
Use the one-run form, with the variables in front of the command, so that `~/.bashrc` stays as it is.

1. Predict first: what does `PF_INFO='ascii os kernle uptime' pfetch` print? Look closely at the third word.
2. Print a card with the logo and three lines: the system, your shell and your editor.
3. Print the usual card with blue names. Blue is colour 4.
4. Change one thing: leave out the quotes, as in `PF_INFO=ascii os kernel pfetch`. Predict what happens before you press Enter.
5. Check the `pkgs` line by hand, and say what would make the two numbers differ for a moment.

```hint
An unknown word is skipped. A variable in front of a command ends at the first space, unless quotes hold the value together; what follows the space is taken as the command.
```

```answer
1. The logo with two lines beside it, os and uptime. "kernle" is not
   a word pfetch knows, so it is skipped. No error, exit code 0.

2. PF_INFO='ascii os shell editor' pfetch

       _______      os     Void Linux
    _ \______ -     shell  bash
   | \  ___  \ |    editor nvim
   ...

3. PF_COL1=4 pfetch
   The names os, kernel and the rest are blue; the values and the
   next plain pfetch are as before.

4. bash: os: command not found
   The value of PF_INFO ended at the first space, so PF_INFO=ascii
   was a variable for one command, and that command was "os", with
   the arguments kernel and pfetch. pfetch never ran.

5. xbps-query -l | wc -l
   It prints the same number as the pkgs line, because pfetch runs
   the same command. They differ only if a package was installed or
   removed between the two runs.
```

## quiz
```quiz
q: pfetch has no settings file. Where do its settings come from, and what does that make possible for a single run?
a: From environment variables such as PF_INFO, which it receives from the shell that starts it. On this PC they are exported in ~/.bashrc. Because they are ordinary variables, writing one in front of the command, as in `PF_COL1=4 pfetch`, changes it for that run only.
```

```quiz
q: pfetch's card is seven rows high on the screen, yet `pfetch | wc -l` counts fifteen lines. How can a program put fifteen lines into seven rows?
a: It prints the seven lines of the logo, then sends the terminal an order to move the cursor seven rows up and some columns right, and writes the facts beside the logo. A terminal obeys such byte sequences without displaying them. The lines are all there; several share a row.
```

```quiz
q: pfetch and `free` both read /proc/meminfo on the same PC at the same moment and print different amounts of used memory. Is one of them wrong? Explain.
a: Neither. "Used" is not one number in the kernel's file; each program works it out with its own sum. free takes total minus available. pfetch adds and subtracts six other entries. A memory number means something only together with the sum behind it.
```

```quiz
q: You change the PF_INFO line in ~/.bashrc, save, and run pfetch in the terminal you already had open. The card has not changed. Why, and what makes the change show?
a: The shell in that terminal read ~/.bashrc when it started and still holds the old value in its environment. A new terminal reads the file afresh. Running `. ~/.bashrc` in the old one also loads the new value.
```

```quiz
q: Name the place on a Void system where each of these comes from: the system's name, the kernel version, the time since start, the number of packages.
a: The name is the PRETTY_NAME line in /etc/os-release. The kernel version comes from the kernel itself, through `uname -r`. The time since start is the first number in /proc/uptime, in seconds. The packages are the lines of `xbps-query -l`, counted.
```

## mistakes
- Forgetting the quotes around the list. `PF_INFO=ascii os` sets only `ascii` and then tries to run `os` as a command. Quote the whole list.
- A typo in `PF_INFO` and a search for the bug elsewhere. An unknown word is skipped in silence. Compare the words with the list in this lesson.
- Editing `~/.bashrc` and expecting the open terminal to follow. It keeps the environment it was born with. Open a new one.
- Taking the `memory` line for the number that matters when memory is short. It is one sum among several. Use `available` in `free -m` for that question.
- Looking for a settings file under `~/.config`. There is none; the three variables are everything.

## recap
- pfetch is a shell script that gathers facts from `/etc/os-release`, `uname`, `/proc` and xbps and prints them beside Void's logo.
- Its settings are environment variables: `PF_INFO` for the lines, `PF_COL1` and `PF_COL2` for the colours, exported in `~/.bashrc`.
- A variable in front of the command changes one run; an unknown word in `PF_INFO` is skipped without a message.
- The card is drawn with cursor orders that the terminal obeys and does not show, which is how fifteen lines fit seven rows.

## next
Next: updates. The pkgs line counts what is installed; you learn how all of it is brought up to date, and why that happens only when you ask.
