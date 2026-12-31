---
id: agents-session
title: Claude Code, one session from start to finish
part: agents
order: 10
minutes: 25
needs: [git-log-diff]
---
## idea
A language model only writes text. It cannot see your project and it cannot run anything. Claude Code is the program that closes this gap. It runs in your terminal, sends your words to a model called Claude, and does on this PC what the model asks for.

```term Claude Code
a program for the terminal that puts a language model in a loop with your files and your shell. You start it with `claude` in a project's folder.
```

```term tool
one thing Claude Code can do for the model: read a file, edit a file, search, run a shell command.
```

```term tool call
a part of the model's output that is meant for Claude Code and not for you: the name of a tool and what to use it on, such as "read hello.txt".
```

```term session
one conversation with Claude Code, with a context of its own. It belongs to the folder it was started in, and it is saved in a file on this PC.
```

One turn of a session is a loop.

1. Your words are added to the context, and the whole context is sent to the model.
2. The model answers with text for you, or with a tool call.
3. For a tool call, Claude Code decides whether it may run, which can mean asking you. Then it runs the tool on this PC.
4. The result is added to the context as text, and the context is sent again.

The loop ends when the model answers without a tool call. Then it is your turn.

Everything you will see follows from this loop. Claude knows what a file holds only after a tool call has read it. It knows that a test failed only because the output went into the context. And every step makes the context longer.

The model does not run on this PC. Each request goes over the network to the service you signed in to, so a session needs the network, and it spends some of the usage your account allows.

A few commands steer a session.

```keys
/help       list the commands
/context    show what fills the context
/clear      start a new conversation with an empty context
/exit       end the session
Esc         stop Claude in the middle of a turn
```

From the shell, `claude -c` continues the newest session of the folder you are in, and `claude -r` lists older ones to pick from.

Start `claude` in the project's folder, never in your home folder. The folder you start in is what it may read without asking.

Commands and flags change between versions. `claude --help` lists the flags of the version on this PC, and `/help` lists its commands.

## example
First a practice project that the rest of this part uses. It is a git repository, so every change an agent makes can be seen with `git diff` and undone.

```bash
mkdir -p ~/code/agents-demo && cd ~/code/agents-demo
git init -q
echo one > hello.txt
git add hello.txt && git commit -q -m one
git log --oneline
```

```output
940202a one
```

Your code differs. Now the loop itself, small enough to read. In `~/code/agents`, write `loop.py`. The function `model` is a stand-in with four fixed rules. In Claude Code, that one step is a request over the network to the real model.

```python
import subprocess


def model(context):
    """A stand-in: it reads the context and proposes one next step."""
    last = context[-1]
    if last.startswith("you: "):
        return "run", "ls"
    if last.startswith("ls gave: "):
        return "run", "cat " + last.split()[2]
    if last.endswith("refused"):
        return "say", "I was not allowed to look."
    return "say", "The file holds: " + last.split(": ")[1].strip()


context = ["rules: help with the files in this folder",
           "you: what is in the file here?"]
while True:
    kind, text = model(context)
    if kind == "say":
        print("answer:", text)
        break
    if input(f"run `{text}`? [y/n] ") == "y":
        done = subprocess.run(text.split(), capture_output=True, text=True)
        context.append(f"{text.split()[0]} gave: {done.stdout}")
    else:
        context.append(f"{text} was refused")
    size = sum(len(item) for item in context)
    print(f"   context: {len(context)} items, {size} characters")
```

Look at who does what. `model` gets the context and returns a proposal. It never touches the disk. Only the loop runs a command, and only after you agree. Predict how many times `model` is called if you answer `y` each time, and where the word `one` in the answer comes from.

```bash
cd ~/code/agents-demo
python3 ~/code/agents/loop.py
```

```output
run `ls`? [y/n] y
   context: 3 items, 90 characters
run `cat hello.txt`? [y/n] y
   context: 4 items, 104 characters
answer: The file holds: one
```

Three calls: two proposals and the answer. The second proposal names `hello.txt`, which `model` could know only from the result of `ls`. The answer holds `one`, which it could know only from the result of `cat`. Each step is built on what the step before put into the context.

Now the case that surprises. Run it again, and answer `y`, then `n`.

```output
run `ls`? [y/n] y
   context: 3 items, 90 characters
run `cat hello.txt`? [y/n] n
   context: 4 items, 115 characters
answer: I was not allowed to look.
```

A refusal does not stop the loop. It goes into the context as text, like any result, and the model decides what to do about it.

## deeper
The same loop in Claude Code:

```picture
        you type                       this PC: Claude Code
           |                           +----------------------------+
           v                           | may it run?  rules, mode,  |
 +-------------------+   tool call     | or it asks you             |
 | context           | --------------> | then: read, edit, search,  |
 |  instructions     |                 | or run a shell command     |
 |  your words       | <-------------- +----------------------------+
 |  results so far   |  result, as text
 +-------------------+
     |           ^
     | whole     | text for you,
     v context   | or a tool call
 +-------------------+
 | the model, on the |
 | service's servers |
 +-------------------+
```

The context is not empty when you type your first word. Claude Code has already put in its own instructions for the model, the list of tools, some facts about the folder such as the git branch, and the files of standing notes that the next lessons describe.

Two things are processes you know. Claude Code is a process that bash started, and each shell command it runs is a child of it. They all act as you, with your rights. The model is not a process on this PC at all.

A session is saved as it goes: the messages, the tool calls and the results are written to a file under `~/.claude/projects/`. This is how `claude -c` works. The model remembers nothing between two requests, and nothing between two days. Claude Code reads the file and puts the conversation back into the context, where the model sees it as if it had just happened. Old session files are removed after some weeks.

What the context holds of a file is a copy, taken at the moment of reading. If you edit the file in Neovim afterwards, the model still has the old text until the file is read again.

The stand-in differs from the real thing in one way that matters. Its four rules were written by hand, so it can only do this one job. The real model writes its proposals the way it writes everything: as likely next text. That lets it handle a project nobody planned for, and it is why a proposal can be wrong. The loop is the same, and so is your place in it: the tool results are facts from this PC, and everything else is the model's text.

## exercise
A first real session. The flag in step 1 makes Claude Code ask before every change; the lesson on permission modes explains it.

1. Press `Super+Enter` for a terminal. Run `cd ~/code/agents-demo`, then `claude --permission-mode manual`. The first start asks you to sign in, and a new folder asks whether you trust it. Read the line under the prompt box.
2. Predict: you ask `what is in hello.txt?`. Does the answer need a tool call? Will you be asked for permission? Type it and watch.
3. Predict what appears, then ask: `add a line saying two to hello.txt`. When you are asked, choose `No`. What does Claude do next?
4. Type `/context`. You typed two short lines. What else is listed?
5. Type `/exit`. Run `cat hello.txt` and `git status --short`. Then change one thing: start with `claude -c` and not with `claude`. What is on the screen, and where did it come from? Leave with `/exit`.

```hint
Go through the loop for each request: what must be in the context
before the model can answer, and which tool puts it there? Reading
inside the folder you started in needs no permission. A change
does.
```

```answer
1. The line under the prompt names the permission mode, here the
   manual one. The exact wording differs between versions.

2. Yes, a tool call: the model cannot know the file's content
   until a read puts it into the context. The screen shows a line
   for the read, then the answer: the file holds the line "one".
   You are not asked, because reading a file inside the folder
   you started in is allowed in every mode.

3. A question appears. It shows the change to hello.txt and
   offers to allow it or to refuse it. After "No" the turn stops
   and Claude waits for your next words. Nothing was written: the
   model only proposed, and Claude Code did not run the edit.

4. Besides your messages: the program's own instructions, the
   tools, and the results of the tool calls. The context was not
   empty when you started, and the file you asked about is in it
   now.

5. cat hello.txt prints "one" and git status --short prints
   nothing: the folder is as it was. claude -c shows the same
   conversation again, both questions included. The model did not
   remember it. Claude Code read the saved session from its file
   under ~/.claude/projects/ and put it back into the context.
   Plain claude would have started a new session with none of it.
```

## quiz
```quiz
q: In Claude Code, the model decides that a file must be edited. Which part actually writes the file, and why does that split matter to you?
a: Claude Code, the program on your PC, writes it. The model only outputs a tool call, a request in text. Because the program stands between the proposal and the action, it can ask you first or refuse, and nothing happens on your disk that did not pass through it.
```

```quiz
q: You ask Claude Code why a test fails, and it answers without running the test or reading any file. How much should you trust the answer, and why?
a: Little. The model knows of your project only what is in the context. With no tool call, nothing from the test or the files went in, so the answer is likely text about tests in general. Ask it to run the test, so that the real output is in the context.
```

```quiz
q: `claude -c` brings back yesterday's conversation in a folder. A language model keeps nothing between requests. How can both be true?
a: Claude Code saves every session in a file on the PC. `claude -c` reads the newest one for the current folder and puts its text back into the context. The model then sees the old conversation as part of its input; it did not remember anything.
```

```quiz
q: In a Claude Code session you refuse a command that Claude wanted to run. What does the model learn of your refusal, and what can happen next?
a: The refusal is added to the context as text, like the result of a tool. On its next request the model sees it and chooses what to do: stop, ask you, or propose something else. Refusing one step does not end the session.
```

```quiz
q: Why is it a bad idea to start `claude` in your home folder for a job in one project?
a: The folder a session starts in is the one it may read without asking. Started in the home folder, that covers all your projects and private files, far more than the job needs. Started in the project's folder, it covers only the project.
```

## mistakes
- Believing an answer that came with no tool call. The model then had only its training and your words. For a claim about your files, look for the read or the command that put the facts into the context.
- Starting `claude` in the home folder. It may then read everything you own without asking. `cd` into the project first.
- Thinking Claude remembers the last session. A new session starts with a new context. Continue the old one with `claude -c`, or give the new one what it needs.
- Editing a file yourself in the middle of a session and expecting Claude to know. The context holds the copy from the last read. Say that the file changed, so that it is read again.
- Running one long session for many jobs. Every result stays in the context and every request carries all of it. When the job changes, type `/clear`.

## recap
- Claude Code is a loop: the context goes to the model, the model proposes a tool call, Claude Code runs it on this PC, and the result goes back into the context.
- The model sees only the context. A file it has not read and a test it has not run are unknown to it.
- Tools run here, as you, and Claude Code can ask before each one. The model runs elsewhere and only writes text.
- A session is saved in a file. `claude -c` loads it again; the model itself keeps nothing.
- Start in the project's folder, and give one job to one session.

## next
Next: asking well. A request that names the goal, the place, the limits and the proof gets work you can check.
