---
id: jobs-and-signals
title: Stopping, pausing and sending to the back
part: system
order: 244
minutes: 26
needs: [processes]
---
## idea
A process has its own memory, and no other process can reach into it. That protection creates a problem: how do you tell a running program to stop, to pause or to finish up, when nothing from outside can touch it? You cannot. You ask the kernel, and the kernel delivers a signal.

```term signal
a small numbered message that the kernel delivers to a process. It carries no text, only its number. A program can prepare its own answer to a signal, which is called catching it, or ignore it. If it does neither, the kernel applies that signal's usual effect, and for most signals the effect is to end the process.
```

Six signals do nearly all the work:

- INT, number 2: "interrupt". `Ctrl+C` sends it. The usual effect is to end.
- TERM, 15: "please end". The command `kill` sends it. A careful program catches it, saves its work and then ends.
- KILL, 9: the kernel removes the process at once. The program is never told, so it cannot catch or ignore this one.
- TSTP, 20: "pause". `Ctrl+Z` sends it. STOP, 19, is the same pause in a form that cannot be caught.
- CONT, 18: "carry on" for a paused process.
- HUP, 1: "hang up". It is sent when the terminal goes away. The usual effect is to end.

Signals also solve a smaller problem. While a program runs, bash waits and you cannot type the next command.

```term job
a command that this shell started and that has not ended. bash numbers its jobs `[1]`, `[2]` and so on.
```

```term foreground
the one job that owns the terminal: your keys go to it, and bash waits for it.
```

```term background
a job that runs while bash takes new commands. It gets no keys.
```

`&` at the end of a line starts the command in the background. `jobs` lists the jobs of this shell. `fg` brings one to the foreground, and `bg` lets a paused one run on in the background. `kill` and a PID sends TERM to that process; `kill %1` means job 1. A signal's name after a `-` picks another signal: `kill -KILL 4120`.

## example
Start a job in the background, bring it forward, pause it with `Ctrl+Z`, let it run on, and end it. `sleep 300` does nothing for 300 seconds, which makes it safe to practise on.

```keys
sleep 300 & Enter    starts in the background; bash prints the job number and the PID
jobs Enter           lists it as Running
fg Enter             brings it to the foreground; the prompt is gone
Ctrl+Z               pauses it; the prompt is back
bg Enter             it runs again, in the background
kill %1 Enter        sends TERM; it ends
```

```output
~ $ sleep 300 &
[1] 30318
~ $ jobs
[1]+  Running                    sleep 300 &
~ $ fg
sleep 300
^Z
[1]+  Stopped                    sleep 300
~ $ bg
[1]+ sleep 300 &
~ $ kill %1
[1]+  Terminated                 sleep 300
```

Your PID differs. `Stopped` means paused, not ended: the process keeps its memory and its place, and does nothing until CONT arrives. `fg` and `bg` both send CONT. `Terminated` is how bash reports an end by TERM.

A signal leaves a trace in the exit code. Run `sleep 300`, press `Ctrl+C`, and ask for the code.

```bash
sleep 300
echo $?
```

```output
^C
130
```

A process ended by a signal gets the exit code 128 plus the signal's number: 128 + 2 for INT. An end by TERM gives 143, and by KILL 137.

Now the case that surprises. `$$` is the PID of your shell. Send it TERM.

```bash
kill $$
echo still here
```

```output
still here
```

Nothing happened. TERM is a request, and a program may refuse it: bash at a prompt ignores TERM, so that a stray `kill` cannot close your terminal. KILL is not a request. `kill -KILL $$` would end the shell at once, and the window with it.

## deeper
`Ctrl+C` never reaches the program as a key. The road is this:

```picture
 you press Ctrl+C
      |
 foot writes one byte, 03, to the terminal
      |
 kernel: "03 on a terminal means interrupt"
      |    signal INT to the foreground job, and only to it
      v
 sleep 300    has no answer prepared: the usual effect, it ends
      |
 bash         wakes up: its child was ended by signal 2
              $? = 128 + 2 = 130, new prompt
```

The kernel keeps, for each terminal, a note of which job is in the foreground. Keys and the signals from `Ctrl+C` and `Ctrl+Z` go to that job alone. That is the whole difference between the two words: a background job is not on the note. `fg` puts a job on it.

Why can KILL and STOP not be caught? For every other signal the kernel makes the process run its prepared answer, so the program decides. For these two the kernel acts by itself and the program runs no instruction more. That is the guarantee that any process of yours can be ended, even one gone wrong. The price is that the program cannot save anything. So the order is: TERM first, wait a few seconds, KILL only if it is still there.

In the process list, a paused process has the state T, beside the R and S you know.

What happens to jobs when the terminal goes away? When you close the window, the kernel sends HUP to the shell. bash passes HUP on to each of its jobs, running or paused, and they end. Leaving with `exit` is different. bash sends nothing to a running background job; the job lives on, and since its parent is gone, PID 1 becomes its parent, as the last lesson said. With paused jobs, bash refuses the first `exit` and says `There are stopped jobs.`

You may signal only your own processes. For one that belongs to another user, `kill` answers `Operation not permitted`.

## exercise
Use two terminals, A and B.

1. In A, run `sleep 600 &` and then `sleep 700 &`. Look at `jobs`. Predict which one `fg` brings forward. Run `fg`, press `Ctrl+C`, and look at `jobs` again.
2. In A, run `sleep 500` and press `Ctrl+Z`. Predict the state letter of each `sleep` in `ps -o pid,stat,args`. Then run `bg` and predict again.
3. End both with one `kill`, by PID. `jobs -l` shows the PIDs.
4. Now the terminal itself. In A, run `sleep 800 &` and close the window with `Super+Shift+Q`. In B, run `ps -C sleep -o pid,ppid,stat,args`. Is `sleep 800` there?
5. Change one thing: open a terminal, run `sleep 800 &` again, and leave by typing `exit`. Predict what B shows now, and the PPID. End it from B with `kill` and its PID.

```hint
In the jobs list a + marks the job that fg and bg take when you name none. For steps 4 and 5, think about which signal the shell receives in each case, and what it does with its jobs. The list in B also shows the short sleep of the rail's clock; leave that one alone.
```

```answer
1. jobs
   [1]-  Running                    sleep 600 &
   [2]+  Running                    sleep 700 &
   fg takes the one marked +, the newest: sleep 700. Ctrl+C sends INT
   to the foreground job only, so sleep 600 is still listed as Running.

2. ps -o pid,stat,args shows sleep 600 with S and sleep 500 with T:
   one waits for the clock, the other is paused. After bg both show S,
   because bg sent CONT.

3. jobs -l
   [1]- 31569 Running                    sleep 600 &
   [2]+ 31667 Running                    sleep 500 &
   kill 31569 31667
   [1]-  Terminated                 sleep 600
   [2]+  Terminated                 sleep 500

4. No. Closing the window sent HUP to bash, bash passed it to its job,
   and sleep ended.

5. sleep 800 is still there, and its PPID is now 1:
     PID  PPID STAT COMMAND
   31363     1 S    sleep 800
   exit sent no signal to the running job. Its parent ended, so PID 1
   took it over. kill 31363 ends it. Your PIDs differ.
```

## quiz
```quiz
q: On Linux, a program is sent the signal TERM and keeps running, but the signal KILL ends it at once. What is the difference between the two?
a: TERM is delivered to the program, which may catch it, to save its work first, or ignore it. KILL is never delivered: the kernel removes the process itself, so the program cannot refuse and cannot save anything.
```

```quiz
q: In a terminal you press Ctrl+Z while a program runs, and the prompt comes back. Has the program ended? How do you get it back?
a: No. Ctrl+Z pauses it: the process stays in memory, stopped. `fg` continues it in the foreground, and `bg` continues it in the background.
```

```quiz
q: A command ends and `echo $?` prints 130. What happened to it?
a: It was ended by a signal. The exit code is 128 plus the signal's number, and 130 - 128 is 2, the signal INT, which Ctrl+C sends.
```

```quiz
q: Two jobs run in the background of a shell and a third runs in the foreground. You press Ctrl+C. Which of them end, and why?
a: Only the foreground job. The kernel sends the signal from Ctrl+C to the job that owns the terminal, and background jobs do not own it.
```

```quiz
q: A long download runs as a background job in a terminal. What happens to it when you close the terminal window, and what if you type `exit` in its place?
a: Closing the window sends HUP to the shell, which passes it to its jobs, so the download ends. After `exit` the shell sends nothing to a running background job: it keeps running, with PID 1 as its new parent.
```

```quiz
q: Why is it better to send TERM first and KILL only when a program does not react?
a: A program can catch TERM and finish cleanly: save files, remove what it left half done. With KILL it runs no instruction more, so work in memory is lost and half-written files stay as they are.
```

## mistakes
- Pressing `Ctrl+Z` to get rid of a program. It is only paused and still holds its memory and its files. Bring it back with `fg` and end it properly, or `kill` it.
- Reaching for `kill -KILL` first. The program gets no chance to save. Send plain `kill`, wait, and use KILL only if the process is still there.
- Pressing `Ctrl+C` to end a background job. The signal goes to the foreground only. Use `fg` and then `Ctrl+C`, or `kill %1`.
- Closing the terminal while a job you still need runs in it. HUP ends it. Start such a command with `nohup` in front, which makes it ignore HUP.
- Typing a PID from memory. PIDs are reused. Look with `jobs -l` or `ps` right before you `kill`.

## recap
- A signal is a numbered message the kernel delivers to a process; it is the only way to stop or pause a program from outside.
- `Ctrl+C` sends INT and `Ctrl+Z` pauses, both to the foreground job only; `kill` sends TERM to the PID you name.
- TERM asks and can be caught or refused; KILL and STOP are done by the kernel and cannot be.
- `&`, `jobs`, `fg` and `bg` move jobs between the foreground and the background of one shell.
- Closing a terminal sends HUP to its jobs; an exit code above 128 means "ended by a signal".

## next
Next: the environment, the list of named values that every process is handed by its parent when it starts.
