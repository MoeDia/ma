---
id: lock-screen
title: Locking the screen
part: system
order: 120
minutes: 17
needs: [power-and-session]
---

## idea
When you walk away from the PC, the session should stay, but the screen should be of no use to whoever passes. Closing every program would be a high price for that. The lock does it and closes nothing: `Super+Escape`, or Lock in the power menu, covers the screen until your password is typed. The PC also starts locked, as an earlier lesson showed.

The lock screen shows your wallpaper and one square box. It shows no clock, no name and no hint, so a passer-by learns nothing from it. Type your password and press `Enter`. A wrong password empties the box at once, and you try again, as often as you need.

```term gtklock
the program that draws the lock screen on this PC and has your password checked
```

```term swayidle
a helper that runs one command after a set time with no key and no mouse movement, and another command when you come back
```

A lock is only as good as what stands behind it. gtklock does not cover the screen by being a large window on top of the others. It asks Sway to lock the session, and from that moment Sway itself shows nothing but the lock and gives the keyboard to nothing else. While the lock is active, Sway does not even look in its list of bindings, so no chord can open a window behind it.

`Super+Escape` runs a small program of this PC, and that program starts swayidle beside gtklock. Eight seconds after the last key or mouse movement, the helper turns the monitor off, and the PC's lights with it. A key or a mouse movement turns them back on. Each key starts the eight seconds again, so the screen stays on while you type. When you unlock, the monitor and the lights come on, and the helper stops.

The helper runs only while the screen is locked. Once you are in, nothing on this PC locks or darkens the screen by itself. If you walk away without pressing `Super+Escape`, the desktop stays on and open. Locking is always your choice.

## example
Lock, watch the monitor go dark, and come back:

```keys
Super+Escape       the lock screen: the wallpaper and one box
(wait 8 s)         the monitor goes dark, and the lights with it
Shift              the monitor and the lights are back; still locked
(your password)    a coloured star in the box for each character
Enter              the desktop is back, every window as you left it
```

`Shift` woke the monitor and typed nothing, which makes it a good key for that. The dark monitor was never a second lock, and waking it opened nothing: the box was still waiting. Only the password, checked and found right, ended the lock.

Now the case that surprises. Lock again, and try the chords you know:

```keys
Super+Escape       the lock screen
Super+Enter        no terminal opens
Super+D            no launcher opens
(wrong password)   then Enter: the box empties; the lock stays
(your password)    then Enter: the desktop, with no new window on it
```

On the desktop, `Super+Enter` reaches Sway, Sway finds it in its list and starts a terminal. On the lock screen the same press starts nothing, not even out of sight: when you unlock, no terminal is waiting. While a lock is active, Sway does not look keys up in its list.

## deeper
A program that drew one big window over the desktop would be a weak lock. Anything that got in front of it, or made it stop, would uncover the desktop. So locking is a job of Sway itself. gtklock asks Sway to lock the session, and from then on Sway draws only what the lock program gives it, and sends every key there:

```picture
 unlocked                             locked

 key                                  key
  |                                    |
  v                                    v
 Sway: is it in the list?             Sway: the list is not used
  |             |                      |
 yes            no                     v
  |             |                     the lock screen, and
  v             v                     nothing else
 the command   the window in front
```

This is the binding list of the lesson on keys, with its last limit filled in. And if gtklock should ever stop by itself, without your password, Sway does not fall back to the desktop. The screen stays covered, and the small program behind `Super+Escape` starts gtklock again.

gtklock does not judge the password itself. It hands what you typed to the system's own password check. The system does not keep your password. It keeps a scrambled form of it, from which the password cannot be worked back; it scrambles what you typed in the same way and compares the two. A wrong password is refused at once, with no pause and no limit on tries, so the strength of the password is the whole defence against someone guessing at the keyboard.

Two things pass through the lock that you might not expect. The keyboard layout stays as it was. If it was Arabic, your password comes out in Arabic letters and is refused, and nothing on the lock screen shows the layout. `Alt+Shift` still works there, because it is a setting of the keyboard and not one of Sway's bindings. And the lock guards the running desktop, not the disk, as the lesson on starting the PC said.

The eight seconds are counted by swayidle, which the lock starts and the unlock stops. That is the whole reason the screen never goes dark while you work: outside the lock, nothing is counting.

## exercise
1. Start the stopwatch from the timer menu, then lock the screen. On the lock screen press `Super+D` and then `Super+Enter`. Predict first what will be on the desktop when you unlock.
2. Type a wrong password on purpose and press `Enter`. Predict first what the lock screen does. Then type the right password, and look at the desktop and at the stopwatch.
3. Change one thing: lock again and touch nothing for ten seconds. Then press `Shift`. Predict first: is the desktop open, or is the lock still there?
4. Unlock, and stop the stopwatch.

```hint
While a lock is active, Sway does not use its list of bindings.
A dark monitor is not a lock, and waking it is not unlocking.
```

```answer
1. No launcher and no terminal: the two chords start nothing,
   because Sway does not look keys up while a lock is active.
   The lock screen may take the D as typing and show a star.

2. The box empties at once and the lock stays, with no pause and
   no count of tries; a stray star goes with it. After the right
   password every window is as you left it, and nothing new is
   open. The stopwatch shows the whole time, the time locked
   included: locking closes nothing and stops nothing.

3. After eight seconds the monitor and the lights went dark.
   Shift brings them back, and the lock screen is still there.
   The password is needed as before.

4. Type your password and press Enter. Click the clock, move to
   Stop stopwatch, the last row, and press Enter.
```

## quiz
```quiz
q: On this PC's lock screen you press Super+Enter and Super+D, and then unlock. No terminal and no launcher are open. Why did the chords do nothing?
a: While a lock is active, Sway does not look keys up in its list of bindings. Every key goes to the lock screen only, so no chord can start anything behind it.
```

```quiz
q: The program that draws this PC's lock screen stops by itself while the screen is locked. Is the desktop now open to whoever is there? Why?
a: No. Locking is done by Sway at the lock program's request, and Sway keeps the screen covered until a lock program reports the right password. The small program behind the lock key starts the lock screen again.
```

```quiz
q: On this PC the monitor goes dark eight seconds after you lock. You leave the desktop unlocked for an hour instead. Does the monitor go dark? Why?
a: No. The helper that counts idle seconds is started by the lock and stopped when you unlock. Outside the lock nothing counts, so the desktop stays on and open until you lock it yourself.
```

```quiz
q: Your password is refused on this PC's lock screen although you are sure of it, and Caps Lock is off. What else can be wrong, and what do you press?
a: The keyboard layout may be Arabic. It stays as it was when you locked, and the lock screen does not show it. Press Alt+Shift once and type the password again.
```

```quiz
q: How can this PC check the password you type at the lock screen without keeping your password anywhere?
a: The system keeps only a scrambled form of the password, which cannot be turned back into it. It scrambles what you typed in the same way and compares the two results.
```

```quiz
q: Which chord locks this PC's screen, and what happens to the programs that are running?
a: Super+Escape. Nothing happens to them: the lock hides the desktop and closes nothing, so every program keeps running.
```

## mistakes
- Trusting the lock to protect the files. It guards the running desktop. Someone who takes the disk out can read it, because the disk is not scrambled.
- Thinking a dark monitor means the PC is off or asleep. It is only the monitor, behind the lock. Press `Shift`.
- Typing the password with Caps Lock on. It is wrong, and the lock screen gives no warning. Check Caps Lock and type again.
- Typing the password in the Arabic layout. It is refused, and nothing on the lock screen shows the layout. Press `Alt+Shift` once and type again.
- Walking away without locking because "it will lock soon". It never will. Press `Super+Escape` before you leave.

## recap
- `Super+Escape` covers the screen until your password is typed; every program keeps running behind it.
- Sway itself holds the lock: while it is active no binding is looked up, and a lock program that stops does not uncover the desktop.
- The monitor and lights go dark eight seconds after the last key, only while locked; a key wakes them and unlocks nothing.
- Nothing on this PC locks by itself, and the lock guards the screen, not the disk.

## next
Next, notices: the small boxes that appear in the top-right corner, and how to answer one that asks you something.
