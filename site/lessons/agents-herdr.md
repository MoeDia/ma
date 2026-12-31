---
id: agents-herdr
title: herdr, a room for several agents
part: agents
order: 40
minutes: 25
needs: [agents-modes]
---
## idea
One job for one session keeps each context small. The consequence is several sessions: one fixes a bug, another writes the notes, a third waits for your answer. Spread over terminals on several workspaces they have two problems. You cannot see which one is waiting for you, and each lives inside its terminal, so closing a window ends its agent in the middle of its work.

```term herdr
a terminal program that holds several panes, runs one program in each, and shows for every agent whether it works, waits or has finished.
```

```term pane
one rectangle of herdr's screen with a terminal of its own inside: a shell, and whatever you start in it.
```

You start it by typing `herdr` in foot. In each pane you `cd` to a project and start `claude`. A sidebar lists the agents with a state for each.

- **working**: it is in the middle of a turn.
- **blocked**: it has asked you something, such as a permission question, and waits.
- **idle**: its turn has ended and it waits for your next words.
- **done**: idle, and you have not looked at it since it finished.

herdr's keys start with a prefix. Press `Ctrl+B`, let go, then press one more key.

```keys
Ctrl+B then ?    list every herdr key
Ctrl+B then v    split: a new pane to the right
Ctrl+B then -    split: a new pane below
Ctrl+B then h    move to the pane on the left; j, k, l: down, up, right
Ctrl+B then z    show one pane large, and back
Ctrl+B then x    close the pane
Ctrl+B then c    a new tab, with panes of its own
Ctrl+B then q    detach: the screen leaves, the agents keep working
```

The last key is the point of the program. herdr is two processes. A server in the background owns the panes and the programs in them. What you see in foot is a client that draws them and passes your keys on. Detaching ends the client only. Typing `herdr` again starts a new client, and everything is as you left it.

```term detach
to end herdr's client and leave its server running, with every pane and every program in it.
```

herdr adds no rule about files. Two agents in panes side by side are two sessions with two contexts, and neither knows the other exists. Give each its own job and its own files.

These are herdr's default keys. `Ctrl+B` then `?` shows the keys of the version on this PC, and `herdr --help` lists its commands.

## example
Ask herdr about itself. No window opens.

```bash
herdr --version
herdr status | grep -A 2 '^server'
```

```output
herdr 0.9.5
server:
  status: not running
  socket: /home/you/.config/herdr/herdr.sock
```

Your version may differ. No server runs, because herdr has not been started since the PC came up. The last line names the meeting point: a socket, the two-way channel from the lesson on sockets, here a file on this PC and not a port on the network. Every client talks to the server through it.

Now start it. Press `Super+Enter`, then:

```bash
cd ~/code/agents-demo
herdr
```

The first start shows a short set-up page about notices; answer it once. Then you see one pane with a shell in it and the sidebar. Press `Ctrl+B` then `v`: a second pane opens. Predict what the next two steps do to the server before you try them. Press `Ctrl+B` then `q`. You are back at the prompt of foot.

```bash
herdr status | grep -A 2 '^server'
```

```output
server:
  status: running
  version: 0.9.5
```

The screen is gone and the server runs. Type `herdr` again: both panes are there, with whatever was on them.

Now the case that surprises. Do not detach this time: close the foot window with `Super+Shift+Q`. Open a new terminal and ask for the status again. It still says `running`, and `herdr` brings both panes back. Closing a terminal sends its programs the HUP signal, and they end. The client ended. The server and the shells in the panes never belonged to that terminal.

## deeper
The processes, after two panes and one detach:

```picture
 runit (PID 1)
   |
   +-- ... sway -- foot -- bash          the terminal you typed in
   |                         \_ herdr    the client: ended at detach
   |
   +-- herdr server                      no terminal of its own
         |   ^
         |   +---- herdr.sock ----- a client connects here
         |
         +-- bash        pane 1, on a terminal the server made
         |     \_ claude
         +-- bash        pane 2, on another
               \_ claude
```

Each pane is a terminal that the server made, in the way foot makes one for its shell. The shells are children of the server, and the server's parent is PID 1. Nothing in that tree hangs below a window. This is why neither a detach nor a closed terminal stops the agents. A restart of the PC does, because it ends every process. Even then each conversation is in its session file, and `claude -c` in the project's folder continues it.

How does herdr know an agent's state? It reads the last lines on the pane's screen, as you would, and compares them with what it knows of each agent's screens: a permission question means blocked, a waiting prompt means idle. So the state is a reading of text, and it can be wrong. A question in a form herdr does not know can look idle. Look into a pane before you trust its label.

The states are the loop of a session seen from outside. Working is the loop turning. Blocked is the step where Claude Code asks you before it runs a tool. Idle is the end of a turn. How often an agent is blocked depends on its permission mode: in the manual mode it stops at every edit, which is the reason for a screen that shows several at once.

Two agents in one folder go wrong for a reason you know. The context of each holds copies of the files as it read them. When one agent renames a function, the other still has the old name in its context and edits against it. herdr cannot prevent that. Separate jobs do, and a later lesson gives each agent its own copy of the project with worktrees.

`herdr server stop` ends the server and, with it, every program in every pane. Use it when you are done. Type `/exit` in each session first.

## exercise
Two agents side by side.

1. In a terminal, run `cd ~/code/agents-demo` and `herdr`. If panes from the example are still there, use them. Otherwise press `Ctrl+B` then `v`. Press `Ctrl+B` then `?`, read the list, and leave it with `Esc`.
2. In the left pane type `claude --permission-mode manual`. Move to the right pane with `Ctrl+B` then `l` and start the same there. Predict the state of both in the sidebar.
3. In the left pane ask `explain score.py in three sentences`. In the right pane ask `make a file plan.txt that lists two ideas for score.py`, and do not answer its question yet. Predict both states, then read the sidebar.
4. Detach with `Ctrl+B` then `q`. Predict what `ps -e --forest -o pid,ppid,tty,comm | less` shows below the line of the herdr server; in `less`, type `/herdr` and `Enter` to jump there, and `q` to leave.
5. Change one thing: type `herdr` to come back, answer the question in the right pane with no, and type `/exit` in both panes. Then run `herdr server stop` in one of the shells. What happens to the screen, and what does `herdr status` say afterwards?

```hint
Go through the loop for each pane: is a turn running, has it
stopped to ask, or has it ended? For step 4, remember who started
the shells in the panes.
```

```answer
1. The list shows the keys of your version. Esc closes it.

2. Both should show idle: each session waits for your first
   words.

3. The left agent is working for a few seconds, then done, and
   idle once you have looked at it: reading needs no permission.
   The right agent is blocked: writing plan.txt needs your yes
   in the manual mode, and it waits at that question.

4. Numbers differ. The shape is:

     PID  PPID TT       COMMAND
    1457     1 ?        herdr
    1533  1457 pts/2     \_ bash
    1602  1533 pts/2     |   \_ claude
    1540  1457 pts/3     \_ bash
    1611  1540 pts/3         \_ claude

   The server has no terminal (?) and its parent is PID 1. The
   shells of the panes are its children, each on a terminal of
   its own, and each claude is a child of its shell. No client is
   in the list: it ended at the detach. The blocked agent is
   still blocked, and it will wait as long as the server lives.

5. After the no, the right agent's turn ends and nothing was
   written. herdr server stop ends the server, so the client has
   nothing left to draw and ends too. herdr status then says
   "status: not running". The two conversations are still saved:
   claude -c in the project's folder would continue the newest.
```

## quiz
```quiz
q: In herdr you start two coding agents, detach, and close the terminal window. Why are the agents still running?
a: herdr is a server and a client. The server, a background process whose parent is PID 1, owns the panes and started the shells and agents in them. The window only held the client, which draws the panes. Ending the client, or the terminal it ran in, does not touch the server's children.
```

```quiz
q: herdr's sidebar shows an agent as blocked. What has happened inside that agent's session, and what does it need?
a: The model proposed a tool call that may not run without you, such as an edit or a command, and Claude Code has stopped the loop to ask. Nothing more will happen in that session until you go to its pane and answer the question.
```

```quiz
q: Two coding agents work in the same folder at the same time. One renames a function; the other is editing a file that calls it. What goes wrong, and why can neither agent notice?
a: Each agent has its own context, with copies of the files as they were when it read them. The second still holds the old name and writes code against it, so the project breaks. Neither context contains the other's work, and nothing tells an agent that a file changed on the disk after it was read.
```

```quiz
q: herdr labels an agent's pane as idle, but the agent is in fact waiting at a question. How can the label be wrong?
a: herdr works out the state by reading the last lines on the pane's screen and comparing them with the screens it knows. A question in a form it does not recognise looks like a waiting prompt. The label is a reading of text, so check the pane itself before relying on it.
```

```quiz
q: After a restart of the PC, what is left of three agent sessions that were running in herdr, and how do you go on?
a: The processes are gone: a restart ends the herdr server and every program in its panes. The files the agents changed are on the disk, and each conversation is saved in its session file. Start `claude -c` in each project's folder to continue the newest conversation there.
```

## mistakes
- Running two agents on the same files. Each edits against its own old copy and they overwrite each other. Give each its own job and files, or its own worktree.
- Trusting the label without looking. A state is read from the screen and can be wrong. Glance into the pane before you move on.
- Thinking a closed window lost the work. The server kept everything. Type `herdr` to come back.
- Forgetting agents that run where nobody looks. A detached agent keeps spending usage until its turn ends, and a blocked one waits for ever. Type `herdr` and check before you stop for the day.
- Starting more agents than you can read. Every one of them produces work that has to be checked. Two that you read are worth more than six that you do not.

## recap
- herdr shows several agent sessions in panes and marks each as working, blocked, idle or done.
- It is a server that owns the panes and a client that draws them. Detaching, or closing the terminal, ends only the client.
- A state is herdr's reading of the pane's screen: blocked means a question is waiting for you.
- Agents in panes share nothing but the disk. One job and one set of files for each.
- `Ctrl+B` is the prefix: `v` splits, `q` detaches, `?` lists the keys.

## next
Next: subagents, helpers that Claude starts itself, each with a context of its own.
