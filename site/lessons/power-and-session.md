---
id: power-and-session
title: Ways to leave the desktop
part: system
order: 110
minutes: 18
needs: [menus]
---

## idea
Sooner or later you stop working. What you want then differs: to step away for a minute, to stop for the night, or to start afresh. The four rows of the power menu, `Super+Shift+E`, are four answers, and they differ in one thing above all: what happens to the programs you have open.

```term session
everything that has been running since you were logged in: Sway, the bar, and every window you opened
```

```term sleep
the PC nearly off, with only its memory kept powered, so that everything is back within seconds
```

- **Lock** hides the desktop behind your password. Every program keeps running: a download goes on, music plays.
- **Sleep** locks the screen and then stops the PC, all but its memory. Nothing runs and almost no power is used. A key or the power button brings everything back as it was, behind the lock.
- **Restart** ends the session and starts the PC again from the beginning.
- **Power off** ends the session and turns the PC off.

Lock and Sleep keep your session. Restart and Power off end it: every program is closed at once, and none is given the chance to ask whether you want to save. Save your work before you choose them.

Sleeping, restarting and powering off are jobs of the system, not of an ordinary program, and such jobs normally need your password. The power menu asks for none. One short rule on this PC allows your user exactly three commands without a password: the one that sleeps, the one that restarts and the one that powers off. Nothing else is allowed that way.

One more key belongs here, because it is often mistaken for a way out. `Super+Shift+C` makes Sway read its settings again. Every window stays open.

## example
Open the power menu, look, and leave without doing anything:

```keys
Super+Shift+E    the power menu opens; Lock is coloured
Down             the coloured row moves to Sleep
Esc              the menu closes; nothing happened
```

Now put the PC to sleep for a minute, with the stopwatch running so that there is something to read afterwards. Predict each line first.

```keys
click the clock    the timer menu: choose Start stopwatch, the last row
Super+Shift+E      the power menu
Down               Sleep is coloured
Enter              the lock screen shows at once
(about 3 s)        the screen and the PC's lights go dark
(a minute)         nothing: the PC is asleep
any key            the lock screen is back
your password      then Enter: the desktop, every window as it was
```

The lock came first, so the PC woke locked. The three seconds are for the lights and the small display on the cooler, which need that long to go dark. Then the PC stopped. On waking, every program went on from the exact point where it had stopped. None of them was closed, so none had to be opened again.

Read the stopwatch under the clock. It shows the whole time, the minute asleep included. That is the rule from the lesson on menus: the stopwatch is one stored moment, and the clock subtracts it from the present. No counting was interrupted, because nothing was counting. Stop the stopwatch from the timer menu.

## deeper
The four rows differ in two things: whether programs keep running, and whether the PC's memory keeps what it holds.

```picture
             programs        memory     to come back
 Lock        keep running    kept       your password
 Sleep       stopped         kept       a key, then your password
 Restart     ended           emptied    wait; then your password
 Power off   ended           emptied    the power button
```

Everything you have open lives in the PC's memory: each program, the content of each window, the text you typed and did not save. Memory holds its contents only while it has power. That one fact explains the table. Sleep stops the processor and nearly every other part and keeps the memory powered, so nothing is lost and nothing has to be loaded again. Restart and Power off let the memory go, so afterwards only what was saved to the disk is still there.

Before the memory goes, the system ends the session in order. It tells every program to stop, waits a moment, and stops by force whatever is still running. No program gets time to put a question on the screen, which is why none asks about unsaved work.

After Restart, the chain from the lesson on starting the PC runs again: firmware, Void, auto-login, Sway, lock screen. That is why a restart ends at the password box. The same chain explains a case the menu does not offer. If Sway alone is ended, the session ends with it, because every window was started inside it. Auto-login then logs you in again, and a fresh desktop appears behind the lock, with no restart of the PC.

The rule that spares you the password is one line in a file of the system. It names the group your user belongs to and three commands, `zzz`, `reboot` and `poweroff`, and there the list ends. The menu runs those commands for you. A later lesson reads the file.

## exercise
1. Predict first: you have typed half a letter in a program and not saved it. After which of the four rows is the text still there?
2. Start the stopwatch, choose Sleep, wait a minute and wake the PC. Predict first: what is on the screen when it wakes, and does the stopwatch show only the time awake, or all of it?
3. Change one thing, in thought: a large file is being downloaded in Firefox. For each of the four rows, predict whether the download goes on while you are away.
4. Stop the stopwatch.

```hint
Ask two questions of each row: do programs keep running, and
does the memory keep its contents?
```

```answer
1. After Lock and after Sleep: both keep the memory, and the
   unsaved text is in the memory. After Restart and Power off it
   is gone.

2. The lock screen is on the screen, because Sleep locks before
   it sleeps. After the password every window is as it was. The
   stopwatch shows all of the time, the minute asleep included:
   the clock subtracts the stored starting moment from now.

3. Lock: yes, programs keep running. Sleep: no, nothing runs
   while the PC sleeps; the download stops and may fail.
   Restart and Power off: no, Firefox is closed.

4. Click the clock, move to Stop stopwatch, the last row, and
   press Enter.
```

## quiz
```quiz
q: On this PC a long download is running and you must leave the room. Which lets it finish, Lock or Sleep, and why?
a: Lock. It only hides the desktop behind the password, and every program keeps running. Sleep stops the processor, so nothing runs until the PC is woken.
```

```quiz
q: On this PC, why do Restart and Power off lose unsaved work, while Sleep does not?
a: Unsaved work exists only in the PC's memory, and memory keeps its contents only while powered. Sleep keeps the memory powered. Restart and Power off end every program and let the memory go, so only what is on the disk remains.
```

```quiz
q: This PC's power menu sleeps, restarts and powers off without asking for a password, although those are jobs of the system. What allows it, and how far does that reach?
a: One rule in a system file allows the user's group exactly three commands without a password: the ones that sleep, restart and power off. It covers nothing else; every other system job still asks for the password.
```

```quiz
q: On this PC you choose Sleep. The lock screen appears at once, and only about three seconds later does the PC go dark. Why is the lock put first?
a: So that the PC wakes locked: the lock is already in place when the memory is frozen, and it is the first thing on the screen afterwards. The seconds give the lights and the cooler display time to go dark.
```

```quiz
q: On this PC you choose Restart with three windows open. After the PC is back and you have typed your password, what do you see, and why?
a: An empty desktop on desk 1. Restart ended the session, so every program was closed and the memory emptied. The start chain then ran again, up to the lock screen, and nothing opens programs by itself.
```

```quiz
q: What does Super+Shift+C do to the open windows on this PC?
a: Nothing. It makes Sway read its settings again, so a changed setting takes effect, and every window stays open. It is not a way to leave.
```

## mistakes
- Choosing Restart or Power off with unsaved work. Every program is ended without a question, and what was only in memory is gone. Save first.
- Holding the power button down to turn the PC off. That cuts the power in the middle of whatever was being written. Use Power off in the menu, which ends everything in order.
- Choosing Sleep to let something finish. Nothing runs during sleep. Use Lock when a download or a long job must go on.
- Expecting other system jobs, such as installing a program, to work without a password because the power menu does. The rule names three commands and no more.
- Pressing `Super+Shift+C` to "restart the desktop" when something looks wrong. It reads the settings again and closes nothing. To begin afresh, save your work and choose Restart.

## recap
- Lock and Sleep keep the session; Restart and Power off end it and lose whatever was not saved.
- Under Lock programs keep running; under Sleep nothing runs, and the memory is kept powered.
- Sleep locks first, so the PC always wakes at the lock screen.
- The power menu needs no password because one rule allows three commands, and only those.

## next
Next, Lock up close: which program covers the screen, how it checks your password, and why the monitor goes dark after eight seconds.
