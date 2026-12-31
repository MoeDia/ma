---
id: agents-subagents
title: Subagents, a helper with its own room
part: agents
order: 50
minutes: 25
needs: [agents-herdr]
---
## idea
Some jobs read a great deal to answer very little. Finding every use of a function means opening forty files. A test run prints pages to say which two tests failed. In one session, all of that reading lands in the context and stays there, crowding the work you care about. The problem is to get the answer without keeping the reading.

```term subagent
a helper that Claude starts for one job inside a session. It runs the same loop with a context of its own, and when it has finished, only its last message goes back.
```

The mechanism has three steps. Claude writes a task in words. Claude Code starts a second loop with a new, empty context that holds that task. The helper reads, searches and runs what it needs, and its final message is put into the main context as the result of one tool call. Everything else it read is thrown away with its context.

Two things follow, and they are the two sides of the same wall. The reading stays out of your context. And your conversation stays out of the helper's: it does not know what you decided, what was tried, or why. It knows the task text, and nothing else of the session.

Some subagents come with Claude Code. One is made for exploring: it can read and search but has no tool to edit files. Another does general work. You can ask for one in plain words, such as "use a subagent to find every place that calls `average`".

You can also write your own, as a Markdown file in `.claude/agents/` of a project, or in `~/.claude/agents/` for every project.

```term frontmatter
the lines between two `---` lines at the top of a file, each a field name, a colon and a value. Here they describe the subagent.
```

Two fields are needed. `name` is what you call it. `description` tells Claude when to use it, so write it as "use this to ...". A third, `tools`, lists the tools it may use. Left out, it gets them all. The text below the frontmatter is the helper's standing instruction, the first thing in its context.

A subagent is not free. It sends its own requests, and they count against the same usage as your session. It saves room in the context, not usage.

Use one when the job is self-contained, reads much and answers short. Stay in the main session when the job needs your back and forth, or is a small change you can see.

## example
A model of the wall between the two contexts. In `~/code/agents`, write `helper.py`. The helper's job is to find which files of Python's own `json` package define a function whose name starts with `load`.

```python
import json
from pathlib import Path


def size(context):
    return sum(len(text) for text in context)


def helper(task):
    """A new, empty context: it gets the task and nothing else."""
    context = [task]
    found = []
    for path in sorted(Path(json.__file__).parent.glob("*.py")):
        text = path.read_text()
        context.append(text)
        if "def load" in text:
            found.append(path.name)
    print("   helper's context:", size(context), "characters")
    return "def load is in: " + ", ".join(found)


main = ["notes from CLAUDE.md",
        "you: it is decided that average() stays as it is",
        "you: where does Python's json package define load?"]
print("main before:", size(main))
task = "Find the files of Python's json package that define a function " \
       "whose name starts with load. Answer with the file names only."
main.append(helper(task))
print("main after: ", size(main))
print(main[-1])
```

`helper` never receives `main`. It gets one string. Predict the three sizes roughly: the main context before, the helper's, and the main context after.

```bash
cd ~/code/agents
python3 helper.py
```

```output
main before: 118
   helper's context: 51596 characters
main after:  145
def load is in: __init__.py
```

The helper's number differs with the version of Python. It read some fifty thousand characters. The main context grew by twenty-seven. And look at what the helper could not have known: the decision about `average` is in `main`, and `main` was never passed. A real subagent is in the same position.

A subagent of your own is one small file. This one reviews changes, and its `tools` line gives it nothing that edits.

```bash
cd ~/code/agents-demo
mkdir -p .claude/agents
cat > .claude/agents/reviewer.md << 'END'
---
name: reviewer
description: Use this to review a diff for mistakes before a commit.
tools: Read, Grep, Glob, Bash
---
You review changes in this project. Run git diff to see them.
List real mistakes only, the worst first, each with its file and line.
If the check in CLAUDE.md was not run, run it and show its output.
Change no file.
END
head -n 5 .claude/agents/reviewer.md
git add .claude/agents && git commit -q -m "a reviewer subagent"
```

```output
---
name: reviewer
description: Use this to review a diff for mistakes before a commit.
tools: Read, Grep, Glob, Bash
---
```

`Read`, `Grep` and `Glob` read and search files, and `Bash` runs commands, which the review needs for `git diff`. The tools that edit files are not in the list.

## deeper
One session with a helper:

```picture
 main context                            helper's context
 +----------------------------+          +---------------------------+
 | instructions, CLAUDE.md    |          | its own instructions      |
 | your words, your decisions |   task   | the task, as Claude wrote |
 | files read so far          | -------> |                           |
 |                            |          | file, file, file, file,   |
 | tool call: start a helper  |          | search output, test run,  |
 | result: the helper's last  | <------- | ...                       |
 |         message            | summary  | its last message          |
 +----------------------------+          +---------------------------+
   grows by a few lines                    thrown away at the end
```

The task is written by the model, not by you. Your request goes to Claude, and Claude composes the helper's prompt from it. Everything from the lesson on asking well applies one level down: a helper told "review it" does not know what the change is for and will guess. When something must reach the helper, a limit or a decision, say it in your request so that it is put into the task.

What a helper starts with depends on its kind. One you wrote gets its own instruction and the project's `CLAUDE.md` files. The built-in explorer starts without them, to stay small. None gets your conversation.

A helper is the same kind of model in the same kind of loop. Its summary is likely text about what it read, and it can be wrong in the same sure tone. You see even less of its work than of the main session's, so ask for evidence in the summary: file names, line numbers, the command and its output.

There is one honest use of this wall as a check. A reviewer that has not seen your conversation reads the diff without your reasons for it, which is how a stranger would read it. That is worth more than asking the session that wrote the code whether the code is good. It is still a model's opinion, and the proof command still decides.

Permissions pass through the wall. A helper works under the session's permission rules, and a deny rule holds for it too. Its `tools` line can only narrow what it may do. That is least privilege again: a reviewer has no reason to hold a tool that edits.

The simple story has limits. Several helpers can run at once, and each summary lands in the main context, so ten detailed reports fill it as surely as ten files. And a helper cannot ask you a question about its job. A permission question of its own does reach you, but what it does not know at the start, it works without.

## exercise
1. In `~/code/agents`, change one thing in `helper.py`: make `helper` return everything it read, with `return "\n".join(context)`. Predict the line `main after`, run it, and put the old `return` back.
2. Predict which of these jobs suit a subagent: find every use of one function in a large project; fix a typing mistake you can see on the screen; review a long diff; decide together with you how a new option should behave.
3. In `~/code/agents-demo`, start `claude`. Type `/context` and note how much is in use. Ask `use a subagent to count the lines of every file in this project, hidden folders included, and report only the three longest`. Watch for the line that shows a helper at work. Type `/context` again. What grew, and by how much, compared with what the helper must have read?
4. Make a change to review: type `! echo "print('debug')" >> score.py`. Then ask `use the reviewer subagent to review my uncommitted change`. Read its report. Did it name the file and the line? Did it run the check?
5. Type `/exit`, undo the change with `git restore score.py`, and run `git status --short`.

```hint
The helper's context is thrown away; only what it returns is
added to the main context. A job suits a helper when its answer
is far shorter than its reading and it needs nothing from you on
the way.
```

```answer
1. main after:  51720
   The whole reading came back, so the main context holds all of
   it. A helper that reports everything saves nothing. Ask for a
   short answer in the task, as the example's last sentence does.

2. The search and the review suit a helper: much reading, a short
   answer, nothing to ask on the way. The typing mistake is
   faster in the main session or by hand; starting a helper costs
   more than the job. The decision needs your back and forth,
   and a helper cannot put questions to you.

3. The screen shows the helper's task and its tool calls counted
   up, then a short report. /context shows the main context
   larger by about that report. The helper listed and counted
   every file, and none of that is in your context.

4. The reviewer runs git diff, sees the added line, and reports
   it with the file name. If it followed its instruction it also
   ran python3 score.py 4 5 6 and showed the output, which now
   shows an extra line, debug. Check its report against git diff
   yourself: the report is a model's text, the diff is a fact.

5. git restore puts score.py back, and git status --short prints
   nothing. The reviewer changed no file: its tools did not
   include one that edits.
```

## quiz
```quiz
q: In Claude Code, the main session hands a search through forty files to a subagent. What ends up in the main session's context, and what happens to the forty files' text?
a: Only the subagent's final message, as the result of one tool call. The files were read into the subagent's own context, which is thrown away when it finishes. That is the purpose: the answer without the reading.
```

```quiz
q: Earlier in a session you told Claude "never change the function average". Claude then starts a subagent to tidy the file. Why might the subagent change that function anyway?
a: A subagent starts with a new context. It does not see the conversation, only the task text that Claude wrote for it. If your rule was not put into that text, and is not in a file the helper loads, the rule does not exist for it.
```

```quiz
q: Someone says: "I use subagents for everything now, so my usage lasts longer." What is wrong with that?
a: A subagent sends its own requests to the model, and they count against the same usage as the main session. It saves room in the main context, not usage. For a small job, starting a helper costs more than doing the job directly.
```

```quiz
q: Why can a review by a fresh subagent find problems that the session which wrote the code does not, and why is its verdict still not proof?
a: The writing session's context is full of its own reasons, so it reads the code as intended. A fresh helper has only the diff and reads it as a stranger would. But it is the same kind of model, producing likely text, so it can miss a fault or report one that is not there. The test or proof command decides.
```

```quiz
q: A subagent file in `.claude/agents/` has the line `tools: Read, Grep, Glob`. What can this helper not do, and which idea from system security is that?
a: It cannot edit files or run shell commands, because those tools are not in its list. That is least privilege: a helper whose job is to read and report gets only the tools for reading, so a wrong proposal of its own can damage nothing.
```

## mistakes
- Giving a helper a job of two words, such as "review it". It knows nothing of your session and guesses the rest. Say the goal, the files and what a good answer looks like.
- Sending a tiny job to a subagent. The start costs more than the job. Do it in the main session.
- Thinking a helper is free. It counts against the same usage. It saves context, not usage.
- Asking for a full report. Whatever comes back lands in your context. Ask for the short answer with its evidence: names, lines, the command's output.
- Taking a helper's summary as checked fact. You saw none of its work. Run the proof, and read the diff.

## recap
- A subagent is a second loop with a context of its own. Only its last message returns to the main session.
- It keeps reading out of your context, and for the same reason it knows nothing of your conversation except the task text.
- Your own subagents are files in `.claude/agents/` with a `name`, a `description` and, to narrow them, a `tools` line.
- A helper costs usage like any session, and its report is a model's text that needs the same checks.

## next
Next: skills, hooks and MCP, three ways to give Claude more to work with.
