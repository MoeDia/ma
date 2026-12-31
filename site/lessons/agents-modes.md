---
id: agents-modes
title: Permission modes and plan mode
part: agents
order: 30
minutes: 25
needs: [agents-claude-md]
---
## idea
In the loop, Claude Code stands between a tool call and its effect. The question is how often it should stop and ask you. If it asks about everything, you press yes two hundred times a day, and soon without reading. If it asks about nothing, one wrong proposal removes the wrong folder, and you know that a model's proposals are likely text, not checked text. A session also runs as you. Whatever your user may do, its commands may do, and file permissions cannot tell them from your own.

```term permission mode
a setting of a session that decides which tool calls run without asking you first.
```

- `manual` asks before every edit, and before every shell command that is not on a short list of harmless ones such as `ls` and `git status`. Reading inside the project runs without asking. Settings files call this mode `default`.
- `acceptEdits` also lets edits to the project's files run. Other commands still ask.
- `plan` is for looking before changing. Claude reads, explores and writes a plan. Edits wait until you approve it.
- `auto` asks you almost nothing. A second model judges each action and blocks what looks risky.
- `dontAsk` refuses whatever would need a question. It is for scripts with nobody at the keyboard.
- `bypassPermissions` lets nearly everything run. It is for a throwaway machine only.

A session starts in the mode named by `--permission-mode`, or else by your settings, or else by the program's own choice, which has changed between versions. So do not assume. The line under the prompt box names the mode, and `Shift+Tab` steps through the modes.

```term permission rule
a line in a settings file that allows, asks about or denies one kind of tool call, such as `Bash(git push *)`. Rules are looked at before the mode.
```

For each tool call, Claude Code checks the deny rules first, then the ask rules, then the allow rules. The first that matches decides. If none matches, the mode decides. That is why a deny rule holds in every mode.

This is least privilege, applied to a program that writes its own commands. Start narrow: a project folder, the manual mode, a deny rule for what must never happen. Widen when the work stops for lack of a right, and widen by the smallest step.

The names and details change between versions. `claude --help` lists the modes of the version on this PC, and [the documentation](https://code.claude.com/docs/en/permission-modes) describes each.

## example
Ask the program for its modes. `tr -s ' '` squeezes the runs of spaces so that the lines fit.

```bash
claude --help | grep -A 3 -- '--permission-mode' | tr -s ' '
```

```output
 --permission-mode <mode> Permission mode to use for the session
 (choices: "acceptEdits", "auto",
 "bypassPermissions", "manual",
 "dontAsk", "plan")
```

Now a rule. A project's rules live in `.claude/settings.json` in its folder, a JSON file that is committed with the project. This one forbids two things: pushing, and reading a file of secrets named `.env`.

```bash
cd ~/code/agents-demo
mkdir -p .claude
cat > .claude/settings.json << 'END'
{
  "permissions": {
    "deny": ["Bash(git push *)", "Read(./.env)"]
  }
}
END
python3 -m json.tool .claude/settings.json
git add .claude && git commit -q -m "never push from here"
```

```output
{
    "permissions": {
        "deny": [
            "Bash(git push *)",
            "Read(./.env)"
        ]
    }
}
```

`json.tool` printed the file back, so it is valid JSON. A file with a mistake in it is not a rule. Each rule names a tool and, in brackets, what it is used on. `Bash(git push *)` matches every shell command that begins with `git push`. The `*` is the wildcard you know from the shell.

Predict: in which of the six modes can Claude now push from this project? In none. Deny rules are looked at first, and the mode is asked only when no rule matched.

Compare this with a line in `CLAUDE.md` that says "never push". That line is read by the model, which usually obeys. This rule is read by Claude Code, which runs the tools. The model can still propose `git push`. The program will not run it.

## deeper
The path of one tool call:

```picture
  tool call from the model, for example  Bash: git push origin main
        |
        v
  a deny rule matches?  ---- yes ---->  refused, in every mode
        | no
        v
  an ask rule matches?  ---- yes ---->  you are asked
        | no
        v
  an allow rule matches? --- yes ---->  it runs
        | no
        v
  the mode decides:   manual        asks, unless it only reads
                      acceptEdits   edits run, commands ask
                      plan          reading runs, edits wait
                      auto          a second model judges
                      dontAsk       refused
                      bypass...     it runs
```

An answer to a question can become a rule. For a shell command, the question offers yes for this once, and yes with "don't ask again". The second writes an allow rule into `.claude/settings.local.json`, and it holds in every later session of the project. That is the third question of least privilege: for how long? `/permissions` lists every rule and the file it comes from.

Four limits of the simple story.

Rules are checked on the tool call, not by the kernel. `Read(./.env)` stops Claude's file tools and commands that name the file, such as `cat .env`. A Python script that opens the file itself is one process reading a file its user may read, and no rule sees it. The fence that holds against every program is the one from the lesson on users: permission bits and separate users.

Plan mode blocks edits made with the file tools. A shell command that Claude runs while it explores can still change a file. Treat plan mode as a strong habit and not as a read-only switch.

The judge in `auto` mode is a model. It is right most of the time and gives no guarantee, for the reason every model gives none.

Some places ask even where edits run freely: the folders `.git` and `.claude` hold the repository and Claude's own rules, so a write there is questioned in the manual and acceptEdits modes.

One more thing about plans. When you approve a plan, the session leaves plan mode and goes on in the mode your answer names. Read what the answer says before you choose it.

## exercise
Work in `~/code/agents-demo`.

1. Start `claude --permission-mode manual`. Read the line under the prompt box. Press `Shift+Tab` several times, read the line after each press, and stop when it names the manual mode again.
2. Predict which of these ask you in manual mode: `show me hello.txt`, `run git status`, `run python3 score.py 4 5 6`. Type each. When you are asked, read every choice, and take the one that allows this single time.
3. Predict what happens, then type `run the command git push origin main`.
4. Press `Shift+Tab` until plan mode shows. Ask `plan how to add a --max option to score.py that prints the highest mark`. Read the plan. When you are asked how to go on, choose to keep planning. Type `/exit`, then run `git status --short`.
5. Change one thing: start `claude --permission-mode acceptEdits`. Predict which of these two ask: `make a file notes.txt with the line hello`, then `run python3 score.py 4 5 6`. Afterwards type `/exit` and run `rm notes.txt`.

```hint
For each request, walk the picture: is there a rule for it? If
not, what does the mode say about reading, about editing, and
about other commands? python3 can do anything, so no mode but the
widest treats it as harmless.
```

```answer
1. The line names the mode. Each press moves to the next mode of
   the cycle: the manual one, accept edits, plan, and then the
   others your version and account offer.

2. The file is shown without a question: reading in the project
   is free. git status runs without a question too: it is on the
   list of commands that only read. python3 asks, because it is
   an ordinary command and could do anything. Among the choices
   are yes for once, yes and never ask again for this command,
   and no.
   Yes for once gives the smallest right.

3. If Claude proposes the command, Claude Code refuses it without
   asking you: the deny rule matches. The refusal goes into the
   context, and Claude tells you that it was not allowed. No mode
   and no answer of yours in the session changes that. Only an
   edit of the settings file does.

4. Claude reads score.py and writes a plan as text. After /exit,
   git status --short prints nothing: no file was changed. Had
   you approved, the session would have left plan mode and begun
   to edit.

5. The file is made without a question: acceptEdits lets edits in
   the project run. python3 still asks: the mode covers edits and
   a few file commands, not programs. The modes widen one kind of
   action at a time.
```

## quiz
```quiz
q: In Claude Code, a project has the deny rule `Bash(git push *)`, and the session runs in the mode that skips nearly all permission questions. Claude proposes `git push`. Does it run, and why?
a: No. For every tool call the deny rules are checked first, then ask rules, then allow rules, and only when none matches does the mode decide. A deny rule therefore wins in every mode, the widest included.
```

```quiz
q: "Never run the tests against the live database" can be written as a line in `CLAUDE.md` or as a deny rule in Claude Code's settings. What is the difference in who reads each, and which one can be relied on?
a: `CLAUDE.md` is read by the model, which usually follows it but is not forced to. A deny rule is read by Claude Code, the program that runs the tools, and it refuses a matching call whatever the model proposes. Only the rule can be relied on.
```

```quiz
q: You ask a coding agent to rename a function that is used in forty files. Which permission mode suits the start of this job, and what do you gain?
a: Plan mode. Claude reads the code and writes down which files it will change and how, before any edit is made. You read the plan and correct it in words, which is far cheaper than finding a wrong idea spread over forty files.
```

```quiz
q: A permission question in Claude Code offers "yes" and "yes, and don't ask again for this command". Thinking of least privilege, what is the difference, and when is the second one a mistake?
a: The first allows one run. The second stores an allow rule, so the command runs unasked in every later session of the project. It suits a harmless command you approve many times, such as the test run. It is a mistake for anything that can destroy or send data, because the right then waits for every future wrong proposal.
```

```quiz
q: A Claude Code project denies reading the file `.env`. Claude writes and runs a small Python script, and the script prints the content of `.env`. How was that possible, and what would have stopped it?
a: Permission rules are checked on tool calls: the file tools, and shell commands that name the file. The script was allowed to run as a command, and it opened the file itself, as a process of your user reading a file your user may read. Only a limit set by the kernel stops that, such as file permissions and a separate user, or a machine that does not hold the secret.
```

## mistakes
- Using `bypassPermissions` on your own PC to save a few key presses. One wrong proposal then has no brake, and it runs with all your rights. Keep that mode for a machine you can throw away.
- Approving a plan without reading it. That is the same as having no plan. Read it, and correct it in words before any file moves.
- Answering "don't ask again" for a command such as `rm` or `git push`. Every later use then passes unasked. Allow it once, each time.
- Believing plan mode makes a session read-only. Commands run while planning can change files. Check with `git status` afterwards.
- Assuming the mode. A session may start in another mode than the last one did. Read the line under the prompt box before the first request.

## recap
- A permission mode decides which tool calls run without asking: manual asks most, plan reads and proposes, acceptEdits lets edits run, auto lets a second model judge.
- Rules come before the mode: deny, then ask, then allow. A deny rule holds in every mode.
- Rules and modes are enforced by Claude Code, not by the model, which is what `CLAUDE.md` cannot give.
- They act on tool calls. Against a program that reads a file itself, only the kernel's permissions hold.
- Give the smallest right for the shortest time, and read the mode line before you ask for work.

## next
Next: herdr, one terminal window that holds several agent sessions and shows which of them needs you.
