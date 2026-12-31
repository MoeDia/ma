---
id: agents-prompts
title: Asking well: a task with its proof
part: agents
order: 15
minutes: 25
needs: [agents-session]
---
## idea
The model knows your project only through its context, and at the start of a session the context holds your request and little else. Whatever the request leaves out, the model fills with the likeliest guess, and a likely guess reads exactly like a fact. So the work can be no better than what you put in. The problem is the one you would have with a new colleague: able, quick, and never told what you decided, what you tried, or what "done" means here.

```term prompt
the text you give a model to continue from. In a session, each message you type is a prompt, added to the context.
```

A request that a colleague could act on has four parts.

- The goal: what must be true afterwards, seen from outside. Not "fix it", but what the program has to print or do.
- The place: the file, the function, the command that shows the fault. Claude can search, but every search fills the context, and a wrong find costs more.
- The limits: what must stay as it is, and what must not be added.
- The proof: a command, with the output it must give, that shows the goal is reached.

```term proof
here, a command and its expected output that show a piece of work is done: a test that passes, an exit code, a line on the screen.
```

The proof matters most. With it the loop can close: Claude makes the change, runs the command, reads the output, and goes on working if it is not right yet. Without it, the work ends when it looks finished, and looking finished is the one thing a language model always achieves.

Hand over the thing itself, not your description of it. "It crashes with a division error" is your summary. The error text holds the file, the line and the exact words. In a session there are two short ways. A line that starts with `!` is run as a shell command by Claude Code, and its output goes into the context. An `@` followed by a path puts that file into your message. `Enter` sends a message; `Ctrl+J` starts a new line inside it.

Leave out what Claude can read in the project. Say what it cannot find there: a decision, a preference between two reasonable ways, the thing you already tried.

When Claude reports that it is done, the report is text from the model. Ask for the evidence, the command it ran and what was printed, and then read the change yourself.

## example
A small program with faults to ask about. In `~/code/agents-demo`, write `score.py`. It prints the average of the marks given on the command line.

```python
import sys


def average(marks):
    return sum(marks) / len(marks)


marks = [float(arg) for arg in sys.argv[1:]]
print(f"{average(marks):.1f}")
```

Run it three ways. Predict the second and the third before you look.

```bash
cd ~/code/agents-demo
python3 score.py 4 5 6
python3 score.py
python3 score.py 4 five
```

```output
5.0
Traceback (most recent call last):
  File "/home/you/code/agents-demo/score.py", line 9, in <module>
    print(f"{average(marks):.1f}")
             ~~~~~~~^^^^^^^
  File "/home/you/code/agents-demo/score.py", line 5, in average
    return sum(marks) / len(marks)
           ~~~~~~~~~~~^~~~~~~~~~~~
ZeroDivisionError: division by zero
Traceback (most recent call last):
  File "/home/you/code/agents-demo/score.py", line 8, in <module>
    marks = [float(arg) for arg in sys.argv[1:]]
             ~~~~~^^^^^
ValueError: could not convert string to float: 'five'
```

Two different crashes, in two different lines. Commit the program as it is, so that a later `git diff` shows only what an agent changed:

```bash
git add score.py && git commit -q -m "a program that averages marks"
```

Here is a request many people would type:

```text
score.py crashes, fix it
```

Read it as the colleague. Which crash? There are two, and you did not say how to make either happen. What should the program do in its place: print `0.0`, print a message, print nothing? May `average` be changed, or only the lines that call it? And when is the job done? Each open question will be answered by a guess, and the guess will be delivered as finished work.

The same job, asked well:

```text
python3 score.py, with no marks given, ends in the traceback above.

Goal: with no marks it prints "no marks" and exits with code 2.
Place: score.py, in the lines that read the arguments.
Limits: leave average() as it is. No new import, no new file.
Proof: run these and show me their output:
    python3 score.py; echo $?
    python3 score.py 4 5 6
The first must print "no marks" and 2. The second must print 5.0.
```

Nothing in it is about how to write the code. Every line is something only you know: which fault, what you want in its place, what you care about keeping, and how both of you will know. The second proof command guards the case that works today, the same idea as a test that must stay green.

Now the case that surprises: the longer request is the faster one. The short one costs a round of work on the wrong fault, your reading of it, and a second request that says what the first should have said.

## deeper
Why the four parts work follows from the loop.

```picture
  your request                        the loop
  +-----------------------+
  | goal    what is true  |          edit score.py
  | place   where         | ----->        |
  | limits  what stays    |               v
  | proof   command and   |          run the proof  <-----+
  |         its output    |               |               |
  +-----------------------+               v               |
                                   output as wanted? -- no, edit
                                          |
                                         yes: report, with the output
```

Goal, place and limits are information that was nowhere in the context before. The proof is different in kind: it is a tool call whose result comes from this PC and not from the model. It turns "I think this is right" into an exit code. You met the idea twice already. A test states what must be true and lets a machine check it, and the method for bugs began with the smallest command that shows the fault. A good request carries both.

The limits of the simple story:

A proof checks only what it names. A program that prints `5.0` for every input passes the second command above. Claude rarely writes that, but the proof cannot tell you. The diff can, which is why reading it is part of the job and not a matter of trust.

Words such as "carefully", "properly" or "make sure it works" add nothing. They hold no fact about your project, so they change little in what comes next.

Not every job can be stated sharply at the start. For a wide or unclear one, ask for the reverse: tell Claude to ask you questions until the goal, the limits and the proof are written down, and to change nothing before that. And when you are only looking around, a loose question such as "what does this file do?" is fine. Nothing is changed, so nothing needs a proof.

A request is also a record. Because a session is saved, the text of what you asked sits beside what was done, and a sharp request makes that record readable later.

## exercise
Work in `~/code/agents-demo`.

1. Predict: name three different changes that would each "fix" the request `score.py crashes, fix it`, and that you would not want.
2. Start `claude --permission-mode manual`. Type `! python3 score.py` so that the traceback is in the context. Then send the sharp request from the example as one message, with `Ctrl+J` between its lines. Allow the edit to `score.py` and the two proof commands when you are asked.
3. Check the work as you would a colleague's. Type `/exit`, run `git diff`, and run the two proof commands yourself. Which parts of your request can only the diff confirm?
4. Change one thing: write your own request for the other crash, `python3 score.py 4 five`. The program should print `not a number: five` and exit with code 2. Start a new session, send it, check it the same way, and commit.

```hint
For step 1, think of what a program could do in place of crashing
that is technically no crash. For step 4, keep the four parts, and
add a proof command for every case that must keep working: there
are three now.
```

```answer
1. For example: print 0.0 when no marks are given, which hides a
   mistake as a result. Wrap everything in try and print nothing.
   Skip words that are not numbers without saying so. Each one
   stops the crash, and each is a decision you did not make.

2. The line with ! runs here and shows the traceback. Claude then
   proposes an edit to score.py, and after it the proof commands.
   Their output is shown in the session.

3. git diff shows the lines that changed. Run the proof:

   python3 score.py; echo $?
   no marks
   2
   python3 score.py 4 5 6
   5.0

   The proof confirms the goal. Only the diff confirms the
   limits: that average() is untouched, that no import was added,
   and that no line does more than you asked for. git status
   --short shows whether a file was added.

4. One request that works:

   python3 score.py 4 five ends in "ValueError: could not convert
   string to float: 'five'".
   Goal: for a word that is not a number, print "not a number: "
   and the word, and exit with code 2.
   Place: score.py, where the arguments are turned into numbers.
   Limits: leave average() as it is. No new import, no new file.
   Proof: show me the output of
       python3 score.py 4 five; echo $?
       python3 score.py; echo $?
       python3 score.py 4 5 6
   They must print "not a number: five" and 2, "no marks" and 2,
   and 5.0.

   After your own check:
   git commit -q -a -m "score.py answers bad input with a message"

   Your diff will differ in detail from anyone else's. The three
   proof outputs must not.
```

## quiz
```quiz
q: You ask a coding agent to "fix the crash" and include a command with the exact output it must print when the work is right. What can the agent do with that command that it could not do without it?
a: It can check its own work inside its loop: make the change, run the command, read the real output, and keep working while the output is wrong. Without such a check, the work ends when the model judges that it looks finished, and that judgement is only more text from the model.
```

```quiz
q: Why is pasting the full error text into a request to a coding agent better than writing "it fails with some division error"?
a: The model knows only what is in its context. The error text holds the file, the line number, the chain of calls and the exact message. A description is a summary that drops these, so the model must search for them or guess, and a guess reads the same as a fact.
```

```quiz
q: An agent reports "done, both checks pass", and the two commands you gave as proof do print the right output. Why should you still read the diff?
a: A proof checks only what it names. The diff shows what the proof cannot: whether code you wanted left alone was changed, whether something was added that you did not ask for, and whether the change solves the problem or only the two sample cases.
```

```quiz
q: A request to a coding agent says "refactor the parser carefully and make sure nothing breaks". Which of the four parts of a good request are missing, and what would you add?
a: All four are vague or missing. The goal: what should be different afterwards. The place: which file and functions. The limits: what must keep its behaviour and its name. The proof: the test command that must pass before and after. "Carefully" and "make sure" hold no fact about the project.
```

```quiz
q: You want an agent's help with a change, but you cannot yet say what "done" means. What is a better first request than a vague order to start?
a: Ask it to question you until the goal, the limits and the proof are written down, and to change nothing before that. A model fills every gap with a likely guess, so the gaps are better closed by your answers than by its work.
```

## mistakes
- Asking in five words and correcting three times. Each round costs a full turn and fills the context with wrong work. Write the four parts once.
- Describing an error from memory. The model then works from your summary. Put the real text into the context with `!` and the command.
- Giving no proof and accepting "it works now". That sentence is text from the model. Name the command and the output, and ask to see them.
- Trusting the proof alone. It checks the cases you named. Read the diff for what was changed beyond them.
- Telling Claude how to type the code and leaving out what you want. It can find the how in the project. It cannot find your decision.

## recap
- A model fills whatever a request leaves open with a likely guess, so say what only you know.
- A request has four parts: the goal, the place, the limits, and the proof.
- The proof is a command with its expected output. It lets the agent check itself, and it lets you check the agent.
- Give the error text and the file, not a description of them.
- When the work comes back, run the proof yourself and read the diff.

## next
Next: `CLAUDE.md`, the file where the things you would otherwise repeat in every request are written once.
