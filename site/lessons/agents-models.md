---
id: agents-models
title: Model, effort and the usage limit
part: agents
order: 100
minutes: 25
needs: [agents-rewind]
---
## idea
Every request of a session is answered by one language model, and the service offers several. You want three things from the one you pick: answers that are right on hard problems, answers that come quickly, and little drawn from what your account allows. No setting gives all three. Depth costs time and usage, and this lesson is about spending them where they buy something.

The first choice is the model. A larger model has more weights. It gets hard problems right more often, each of its tokens takes longer, and the same text counts for more of your usage. A smaller model is quick and cheap, and it is enough for work that is clear and mechanical. `/model` lists the models your account offers, with a line about each, and switches to the one you pick. `claude --model NAME` starts one session on a chosen model.

The second choice is the effort.

```term effort
a setting for how much the model reasons before it answers. The reasoning is text that the model writes for itself first, and the answer continues from it.
```

You know why that can help: a model continues the text it has, so an answer that follows worked-out steps is built on more than an answer written at once. You also know the price: more tokens to write, each of them waited for and paid for. `/effort` sets the level in a session, and `claude --effort LEVEL` for one session.

Both draw on the third thing, which is not a choice.

```term usage limit
the amount of work your account allows within a window of time. Every session, every subagent and every headless run draws on the same one.
```

`/usage` shows what the current session used and where your account stands. When a limit is reached, Claude Code says so, and requests wait until the window starts again.

One rule matches the three: choose by how hard the job is, not by how big it is. Renaming a word in forty files is big and easy. Finding out why a program sometimes hangs is small and hard.

The names of the models, the levels and the sizes of the limits change often, and this lesson gives none of them on purpose. Look them up where they are true today: `/model`, `/effort`, `/usage`, `claude --help`, and [the documentation](https://code.claude.com/docs/en/model-config).

## example
The levels of the version on this PC:

```bash
claude --help | grep -A 1 -- '^  --effort' | tr -s ' '
```

```output
 --effort <level> Effort level for the current session
 (low, medium, high, xhigh, max)
```

Your version may list others, and not every model accepts every level.

Now the trade-off itself, as arithmetic you can change. In `~/code/agents`, write `tradeoff.py`. Every number in it is invented. A job takes 20 steps. The small model's step costs 1 and takes 2 seconds. The large model's step costs 5 and takes 6 seconds, and it is right more often, above all in a hard job.

```python
"""Two models and two jobs, in invented numbers. Only the shape is real."""
import sys

STEPS = 20
# for one step: its cost, its seconds, and the chance that it is right
MODELS = {"small": (1, 2, {"easy": 0.98, "hard": 0.80}),
          "large": (5, 6, {"easy": 0.99, "hard": 0.97})}
checked = sys.argv[1:] == ["checked"]

print("job   model   steps   cost  minutes")
for job in ("easy", "hard"):
    for name, (cost, seconds, right) in MODELS.items():
        if checked:
            steps = STEPS / right[job]            # a wrong step is redone
        else:
            steps = STEPS / right[job] ** STEPS   # a wrong run is redone
        print(f"{job}  {name}  {steps:6.0f} {steps * cost:6.0f} "
              f"{steps * seconds / 60:8.1f}")
```

Without a check, a job is good only if all 20 steps are right, and the chance of that is the chance of one step multiplied by itself 20 times. A failed run is thrown away and done again. The table shows the steps you pay for on average until one run is good. Predict which model is cheaper for the easy job, and which for the hard one.

```bash
cd ~/code/agents
python3 tradeoff.py
```

```output
job   model   steps   cost  minutes
easy  small      30     30      1.0
easy  large      24    122      2.4
hard  small    1735   1735     57.8
hard  large      37    184      3.7
```

For the easy job the small model costs a quarter and takes less than half the time. The large one buys nothing there. For the hard job it is the other way round by far: the small model is right four times in five at each step, which sounds good, and over 20 steps that leaves one good run in about ninety. The model with five times the price for a step is nine times cheaper for the job.

Now the case that surprises. Give the loop a check after each step, so that a wrong step is seen and done again at once and no whole run is lost.

```bash
python3 tradeoff.py checked
```

```output
job   model   steps   cost  minutes
easy  small      20     20      0.7
easy  large      20    101      2.0
hard  small      25     25      0.8
hard  large      21    103      2.1
```

The small model wins the hard job too, at a quarter of the cost. The check changed the result more than the choice of model did. Real checks do not catch every wrong step, so the truth lies between the two tables. The direction is real: a proof that the agent can run inside its loop is worth more than a size of model.

## deeper
What one job draws from your usage:

```picture
  usage of a job  =  steps  x  ( context sent  x  the model's price
                                 + reasoning written )

  steps        fewer with a sharp request and a proof in it
  context      smaller with one job in one session
  price        set by the model
  reasoning    set by the effort
```

Two of the four factors are settings. The other two are how you work, and they are multiplied with the rest. A long session on the smallest model can draw more than a short one on the largest.

A larger model cannot know what is not in its context. When an answer is wrong because a decision of yours, the error text or the right file was missing, a larger model or more effort buys a more elaborate guess. So after a wrong result, ask first whether the model had what it needed. Raise the model or the effort when the facts were there and the reasoning failed.

More effort is not always better. On a plain job the extra reasoning finds complications that are not there, and you wait for them. The highest levels are for problems with many parts that depend on each other.

Switching in the middle of a session has a hidden cost. The lesson on context said that the service reuses its work on the part of the context that did not change. That reuse belongs to one model, and mostly to one effort level. After a switch, the next request is read from its first token again. Choose at the start of a job, and change at a break, such as after `/clear`.

Different parts of one job can run on different models. A subagent's file takes a line `model:`, so a helper that only searches and sums up can run on a small one while the main session keeps the large one. `/model` may also offer a setting that plans on one model and carries out on another.

The limit is counted for the account, not for a session, so three agents side by side reach it three times as fast. A turn that stops at the limit can leave files half changed. The conversation is saved, and `claude -c` goes on later, but look at `git status` before you trust the folder. This is one more reason to commit before a long job.

It is the question you asked of every algorithm: what grows, and how fast? Here the steps, the context and the price multiply.

## exercise
1. In `~/code/agents/tradeoff.py`, change one thing: set `STEPS = 5`, a short job. Predict which model is cheaper for the hard job now, without a check. Run `python3 tradeoff.py`. Then set `STEPS = 60`, predict the direction, and run it again. Put 20 back.
2. Predict which model and effort suit each of five jobs: rename a function in forty files; find why a program hangs about once in a hundred runs; sum up the commits of a week; design the tables for a new program; fix a typing mistake in one message.
3. A session has made the same mistake twice on a job, at the default settings. Name two things to check before you raise the model or the effort.
4. Start `claude` in `~/code/agents-demo`. Type `/model`, read the list and the line about each model, and leave with `Esc` without choosing. Type `/effort` and read the levels. Type `/usage` and find what this session has used and where the account stands. Type `/exit`.

```hint
In the model without a check, every step of a run must be right,
so the length of the job is an exponent. Ask what happens to a
chance of 0.8 when it is multiplied by itself 5 times, and 60
times. For step 2, ask of each job: where does it need judgement?
```

```answer
1. With STEPS = 5:
   hard  small      15     15      0.5
   hard  large       6     29      0.6
   The small model is cheaper even for the hard job: five steps
   at 0.8 leave one run in three good, and its steps are cheap.
   With STEPS = 60 the row for the small model shows about 39
   million steps: 0.8 multiplied by itself 60 times is almost
   nothing. Errors multiply with the length of a job. Splitting
   a long job into short ones that are each checked helps for the
   same reason as the check in the example.

2. The rename and the summary are mechanical: a small model, low
   effort. The typing mistake too, or do it by hand. The hang is
   small and hard: a large model, high effort, since the cause
   must be reasoned out from little evidence. The table design is
   judgement with consequences that last: a large model, and a
   plan to read before anything is built.

3. Whether the request named the goal, the place, the limits and
   the proof, and whether the facts were in the context: the real
   error text, the right file, the decision already made. Then
   whether the context is crowded with the failed attempts; if
   so, clear it or rewind before asking again. Only when all of
   that is in order does more depth help.

4. The list, the levels and the numbers are those of your account
   and your version; they are the reason this lesson names none.
   /usage shows the session's own figures and how much of the
   account's windows is used.
```

## quiz
```quiz
q: A coding agent offers a small, fast model and a large, slow one. A job renames one function in forty files; another finds why a program hangs once in a hundred runs. Which model suits which, and what is the rule?
a: The small model for the rename, the large one for the hang. The rule is to choose by how hard the job is, not by how big. The rename is large and mechanical, and can be checked by a search. The hang is small and needs reasoning from little evidence, which is what the larger model and more effort buy.
```

```quiz
q: A model is right at each step of a job four times in five, and a job has twenty steps with no check in between. Why is the job almost never right, and what changes that more than a better model?
a: Every step must be right, so the chances multiply: 0.8 twenty times over is about one in ninety. Errors grow with the length of the job. A check after each step, such as a test the agent runs in its loop, lets a wrong step be seen and redone at once, so one slip no longer spoils the run. Shorter jobs help for the same reason.
```

```quiz
q: An agent's answer is wrong because it never saw the real error message. Someone switches to the largest model at the highest effort and asks again. Why will that probably not help?
a: A model knows only what is in its context. The missing fact is missing for a larger model too, so it produces a more elaborate guess. The fix is to put the error text into the context. More depth helps when the facts were there and the reasoning was not good enough.
```

```quiz
q: In the middle of a long Claude Code session you switch to another model for one question and then back. Why can those two switches cost more than the question?
a: The service reuses its work on the unchanged start of the context, and that reuse belongs to one model. After each switch the whole conversation is read again from its first token. In a long session that is a large amount, paid twice. Choose the model at the start of a job, or switch after clearing the context.
```

```quiz
q: Three agents run side by side on one account, each in its own worktree. Each alone would stay within the usage limit for the day. Why might the work stop anyway, and what should be true of the folders before that happens?
a: The limit is counted for the account, and every session, subagent and headless run draws on the same one, so three agents use it up three times as fast. A turn can then stop with files half changed. Each folder should start from a commit, so that `git status` and `git diff` show what a stopped agent left.
```

## mistakes
- The largest model and the highest effort for everything. Mechanical jobs get slower and dearer and no better. Choose by how hard the job is.
- Raising the model when the request was the problem. A larger model guesses more finely from the same gaps. Fix the request and the context first.
- Switching model or effort back and forth inside one session. Each switch reads the whole context anew. Decide at the start.
- Learning model names and limits by heart. They change, and an old number misleads. Read `/model` and `/usage`.
- Starting a long job near the limit with uncommitted work. A stop in the middle leaves a folder you cannot judge. Commit first, and look at `/usage`.

## recap
- A larger model and more effort buy depth, and both cost time and usage. A smaller model at low effort is right for clear, mechanical work.
- Choose by how hard the job is, not by how big.
- The usage of a job is steps times context times price, so a sharp request, a proof and a small context save more than any setting.
- More depth does not replace a missing fact. Check what was in the context before raising anything.
- Names, levels and limits change: `/model`, `/effort` and `/usage` show what is true today.

## next
Next: several agents at once, where the hard parts are cutting the work into jobs and putting the results together.
