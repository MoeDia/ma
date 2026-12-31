---
id: when-a-notice-asks
title: Notices, and the ones that ask
part: system
order: 130
minutes: 18
needs: [six-keys]
---
## idea
Programs often have something to tell you while you look at another window: a download finished, a drive is safe to pull out. The problem is where to say it. A program may draw only inside its own window, and a new window would push your work aside.

So no program draws its own notice. Each one sends a short message to one program, fnott, and fnott draws them all in one place and one look.

```term notice
a short message from a program, shown in a small box in the top-right corner of the screen
```

```term fnott
the program that receives every notice on this PC and draws it
```

The message travels on the session bus.

```term session bus
a program that carries messages between the programs of your desktop; a program claims a name on it, and the others send to that name
```

Three things in a notice decide how it behaves: its words, its urgency, and the actions it may carry.

```term urgency
how much a notice matters: low, normal or critical; the sender chooses it
```

On this PC a low or normal notice stays six seconds and goes. A critical one has a red frame and stays until you close it, because red means something is live or wrong. A click on a notice closes it.

```term action
a choice a notice offers, such as Open or Eject; picking one sends its name back to the program that asked
```

fnott draws no buttons. Its small control command, `fnottctl`, reaches the notices from a terminal:

```keys
fnottctl list           the notices on screen, each with a number and its title
fnottctl actions        the actions of the first notice in that list, as a menu
fnottctl dismiss        close the first notice in that list
fnottctl dismiss all    close every notice on screen
```

The list is in order of weight, not of time: critical first, then normal, then low, and the oldest first inside each. The menu is the same kind as every other menu: the arrows choose, `Enter` takes, `Esc` closes.

No key is bound to these commands. You type them in a terminal (`Super+Enter`). You can also send a notice yourself, with `notify-send`. The small scripts of this PC do that, and it is how this lesson lets you practise.

## example
Send a critical notice that asks a question. Type this in a terminal and press `Enter`:

```bash
notify-send -u critical -A yes=Yes -A no=No "Tea" "Put the kettle on?"
```

A notice with a red frame appears in the top-right corner: Tea, and under it the question. The terminal shows no new prompt. It waits.

Open a second terminal with `Super+Enter` and type:

```bash
fnottctl list
```

```output
1: Tea
```

The number counts the notices since fnott started, so yours may differ. Now answer it:

```keys
fnottctl actions    a menu opens with two rows: Yes, No
Enter               Yes is taken; the menu and the notice close
```

Look at the first terminal. It has printed one word and its prompt is back:

```output
yes
```

Each part did one job. `-u critical` set the urgency, so the notice had the red frame and would have stayed all day. Each `-A` added one action: the word before `=` is its name, the word after is what the menu shows. An action makes `notify-send` wait for the answer, which is why the prompt stayed away. `fnottctl actions` asked fnott for the choices, fnott showed them as a menu, and the name of the chosen one, `yes`, went back to the sender, which printed it and ended.

Now the case that surprises. Send three notices, one line at a time:

```bash
notify-send -u critical "one"
notify-send "two"
notify-send -u critical "three"
fnottctl list
```

```output
2: one
4: three
3: two
```

The numbers go on from the notice before. `two` is not second, though it was sent second. The list goes by urgency first, and `two` is only normal. If you were slow, `two` is missing: its six seconds ran out. Type `fnottctl dismiss` and it is `one` that closes: the oldest of the most urgent, not the newest notice. `fnottctl dismiss all` clears the rest.

## deeper
Follow one notice from the sender to the screen:

```picture
 notify-send                 session bus                    fnott
 (or any program)

  "show this" ------------>  who holds the name
                             for notices?  ------------>  draws the box
                                                          starts its clock
  prints yes  <------------  passes it back  <----------  "yes was chosen"
  and ends                                                (or "it closed")
```

The sender never speaks to fnott by name. It sends to the name for notices on the bus, and the bus passes the message to whoever holds that name. This is why every program can send a notice without knowing which program draws them.

It also explains something odd: right after you log in, fnott is not running at all. When the first notice arrives, the bus finds that nobody holds the name. It looks in a list of programs it may start, finds fnott there, starts it, and hands it the message. From then on fnott stays.

The times are fnott's own settings, in `~/.config/fnott/fnott.ini`. `default-timeout=6` is the six seconds. Under `[critical]` the same line says `0`, which means no clock at all. These are only defaults: a sender may name its own time, and then that one counts.

A notice is not a window. Like the bar, it never takes the focus, so no key you press goes to it. That is the reason its actions are reached by a command and a menu: the menu is the thing that can take your keys.

Two limits. A click closes a notice without showing its choices. And fnott keeps no history: when a notice has gone, there is nowhere to read it again. A sender that waited for an answer is told only that the notice closed.

## exercise
Use two terminals side by side.

1. Predict: how long does `notify-send "Break" "stretch your legs"` stay? Send it and count.
2. Send the same notice with `-u critical`. Close it from the terminal, not with the mouse.
3. Predict, then try: send `notify-send -u critical -A go=Go "Walk" "Now?"` in the first terminal. In the second, close it with `fnottctl dismiss` and never answer. What does the first terminal print, and does its prompt come back?
4. Change one thing: send it again and answer with `fnottctl actions`. What is printed now?

```hint
The urgency decides the time. In step 3 nothing was chosen, so there is no name to print; think about what the sender is still waiting for, and whether it is told when the notice closes.
```

```answer
1. About six seconds: the notice is normal, and default-timeout is 6.

2. notify-send -u critical "Break" "stretch your legs"
   It has a red frame and stays. In the terminal:
   fnottctl dismiss

3. The first terminal prints nothing, and its prompt comes back.
   fnott tells the sender that the notice closed. No action was
   chosen, so there is no name to print. A notice that asks never
   acts by itself: closing it means "no answer".

4. fnottctl actions shows one row, Go. Enter takes it, and the first
   terminal prints
   go
   the name before the = sign, not the word the menu showed.
```

## quiz
```quiz
q: On this PC a notice with a red frame has been on the screen for a minute, while others went after a few seconds. Why is it still there?
a: Its urgency is critical. Low and normal notices get six seconds; for critical ones fnott's settings name no time at all, so it stays until you click it or type `fnottctl dismiss`.
```

```quiz
q: Why does no program on this PC draw its own notice box, and what does it do instead?
a: A program can draw only inside its own window, and a new window would push your work aside. So it sends a short message over the session bus, and one program, fnott, draws every notice in the same corner and the same look.
```

```quiz
q: Three notices are on the screen: a normal one sent first, a critical one sent second and a normal one sent third. Which one does `fnottctl dismiss` close, and why?
a: The critical one. Without a number, `fnottctl` acts on the first notice of its list, and the list goes by urgency first and age second: the oldest of the most urgent.
```

```quiz
q: You run `notify-send -A yes=Yes -A no=No "Tea" "Now?"` and the terminal shows no prompt. What is it waiting for, and what are the two ways it ends?
a: An action makes `notify-send` wait for the answer. If an action is chosen, it prints that action's name (`yes` or `no`) and ends. If the notice is closed without a choice, it prints nothing and ends.
```

```quiz
q: Right after login, fnott is not running. What happens when a program sends the first notice?
a: The message goes to the name for notices on the session bus. Nobody holds that name yet, so the bus starts fnott, which is on its list of programs it may start, and hands it the message. The notice shows a moment later.
```

```quiz
q: Which command shows the choices of a notice that asks, on this PC?
a: `fnottctl actions`. It opens the actions as a menu, because fnott draws no buttons and a notice never takes the keyboard.
```

## mistakes
- Looking for buttons on a notice. fnott draws none: a notice is only words in a box. Type `fnottctl actions` to see its choices.
- Clicking a notice that asks, to answer it. A click closes it and the choices never show; the sender is told only that it closed. Use `fnottctl actions` first.
- Waiting for a critical notice to go away. It has no clock, so it never will. Click it or type `fnottctl dismiss`.
- Expecting `fnottctl dismiss` to close the newest notice. It closes the first of the list: the most urgent, and the oldest of those. Give a number from `fnottctl list` to close another one, as in `fnottctl dismiss 3`.
- Running `fnottctl actions` after the notice has gone. Nothing is left to answer, and fnott keeps no history. Ask the program again.

## recap
- A program does not draw its notice. It sends a message on the session bus, and fnott draws every notice in the top-right corner.
- Urgency decides the time: low and normal stay six seconds, critical stays until you close it.
- An action sends its name back to the program that asked; closing the notice without choosing means no answer.
- `fnottctl` works on the most urgent, oldest notice unless you give a number from `fnottctl list`.

## next
Next, the clipboard: where a copy really waits until you paste it, and how this PC keeps every copy in a history that `Super+V` opens.
