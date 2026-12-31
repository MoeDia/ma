---
id: agents-task
title: One real task, done well and done badly
part: agents
order: 120
minutes: 30
needs: [agents-parallel]
---
## idea
You have every piece now: the loop, the request with its proof, the notes file, permission modes, a skill and a hook, worktrees, the two kinds of undo, and the five checks. This lesson puts them in order around one job, because each piece covers a different way for the job to go wrong, and they only work together.

The job is small and real: `score.py` gets an option `--max` that prints the highest mark.

Done badly, it looks like this. You type "add a max option" into a session that happens to be open, in the main folder, with yesterday's half-finished edit still uncommitted, in a mode that asks nothing. A minute later the summary says "done, tested". You are glad, and you commit. Nothing in that story is unusual. Each step leaves out one protection, and the faults that slip through are the ones you met: a guess in place of a decision, a test that cannot fail, a change nobody asked for, your own edit mixed into the agent's.

```term handover
the moment a job passes from you to an agent, and the moment its result passes back. Mistakes enter at these two points far more often than in between.
```

Done well, the same job has seven steps. Each names the lesson it comes from.

1. A clean floor. `git status --short` prints nothing, and the project's check passes before anything changes.
2. A place of its own. A worktree on a new branch, so that the main folder stays as it is.
3. A plan first. In plan mode Claude reads and proposes, and you correct the idea in words.
4. The request: goal, place, limits, proof. The proof names real cases.
5. The work, in a mode that asks. The deny rules and the hook stand guard whatever mode you choose.
6. The five checks: files, diff, proof, a test that can fail, a small commit.
7. The merge, every check once more, and the clean-up.

Steps 1, 2, 6 and 7 are yours and need no model. Steps 3 to 5 are the session. So more than half of a job done well is plain git and plain commands, which is why the first parts of this course came before this one.

The good way costs some minutes more. The bad way usually costs nothing extra, and now and then it costs an afternoon, on a day you cannot choose.

## example
The whole job in `~/code/agents-demo`, with the agent played by hand so that every output below is the same for you. The exercise repeats it with a real session.

Steps 1 and 2: the floor and the place.

```bash
cd ~/code/agents-demo
git status --short
python3 score.py 4 5 6
git worktree add -q ../agents-demo-max -b max
```

```output
5.0
```

Step 4, the request. It can be short, because the skill `new-option` holds the standing rules and `CLAUDE.md` holds the check.

```text
Add an option --max to score.py: it prints the highest mark.
Place: score.py only, plus one line in CLAUDE.md.
Limits: leave average() as it is. No import, no new file.
Proof: show the output of
    python3 score.py --max 4 6 5          must print 6.0
    python3 score.py 4 5 6                must print 5.0
    python3 score.py --min 4 5 6; echo $?
        must print "unknown option: --min" and 2
```

Step 5, the work. This is what a careful agent could hand back. Write it in the worktree and commit it there.

```bash
cd ../agents-demo-max
cat > score.py << 'END'
import sys


def average(marks):
    return sum(marks) / len(marks)


def highest(marks):
    return max(marks)


args = sys.argv[1:]
result = average
if args and args[0].startswith("--"):
    if args[0] != "--max":
        print(f"unknown option: {args[0]}")
        sys.exit(2)
    result = highest
    args = args[1:]
if not args:
    print("no marks")
    sys.exit(2)
marks = []
for arg in args:
    try:
        marks.append(float(arg))
    except ValueError:
        print(f"not a number: {arg}")
        sys.exit(2)
print(f"{result(marks):.1f}")
END
echo "- score.py --max prints the highest mark." >> CLAUDE.md
git commit -q -a -m "score.py --max prints the highest mark"
```

Step 6, the checks. First the files, read from the main folder.

```bash
git -C ../agents-demo --no-pager diff --stat main...max
```

```output
 CLAUDE.md |  1 +
 score.py  | 18 +++++++++++++++---
 2 files changed, 16 insertions(+), 3 deletions(-)
```

Your numbers for `score.py` differ, because your old version does. Two files, the two the request named. Read the diff itself with `git -C ../agents-demo diff main...max`, for what was asked, what was not, and names you do not know. Then the proof, run by you, with the two older cases added.

```bash
python3 score.py --max 4 6 5
python3 score.py 4 5 6
python3 score.py --min 4 5 6; echo $?
python3 score.py; echo $?
python3 score.py 4 five; echo $?
```

```output
6.0
5.0
unknown option: --min
2
no marks
2
not a number: five
2
```

Now the check that the proof can fail. Break the new function, and predict which of the first two commands notices.

```bash
sed -i 's/return max(marks)/return min(marks)/' score.py
python3 score.py 4 5 6
python3 score.py --max 4 6 5
git restore score.py
```

```output
5.0
4.0
```

This is the case that surprises people who trust one check. The project's standing check still prints 5.0 with the new code broken. It says nothing about `--max`, because it never runs that path. Only the new proof noticed. A check guards what it runs, and new code needs a new case.

Step 7: merge, check again in the main folder, clean up.

```bash
cd ../agents-demo
git merge -q max
python3 score.py --max 4 6 5
python3 score.py 4 5 6
git worktree remove ../agents-demo-max
git branch -d max
```

```output
6.0
5.0
Deleted branch max (was 98f830b).
```

Your code differs. The job is in `main` as one commit, and one `git revert` would take it out again.

## deeper
What each step protects against, and what holds if it fails:

```picture
 step                      the fault it stops           if it fails
 --------------------------------------------------------------------
 1 clean floor             your work mixed with the     nothing can
                           agent's                      be told apart
 2 worktree, branch        a half-done job in the       git restore,
                           main folder                  git clean
 3 plan                    a wrong idea, built          the diff shows
 4 request with proof      guesses in place of your     it late
                           decisions
 5 a mode that asks,       an action that cannot be     nothing: it
   deny rules, the hook    taken back                   is done
 6 the five checks         wrong work that looks        the next user
                           finished                     finds it
 7 merge, check again      two right jobs that are      the checks
                           wrong together               after it
```

Read the last column. For most steps a later step catches what an earlier one let through, which is the reason to have several thin layers and not one thick one. Step 5 is the exception. An action outside the folder has no later layer, so that is where the enforced rules belong and not advice.

The layers are of two kinds, and the difference has run through this whole part. Some are text for the model: the request, `CLAUDE.md`, the skill, the plan. They make good work likely. The others are enforced by a program or done by you: deny rules, the hook, git, the checks. They hold when the likely thing does not happen. A job done well uses both, and never expects the first kind to do the work of the second.

The steps scale down as well as up. For a change of three lines in a file you know, a clean floor, a clear sentence and the diff are enough. The worktree and the plan earn their minutes when the job is long, when the place is unfamiliar, or when a second job runs beside it. What never scales away is the first step and the sixth: a commit before, and your own reading after.

The same order holds for a headless run and for three agents at once. Only the middle changes. Before the agent stands a clean, committed state and a request that carries everything. After it stand evidence and a person.

One limit of the whole method: it checks the work against what you asked. If the request described the wrong thing, every layer passes and the result is still not what you needed. That part was never the agent's. It is the oldest step in programming, deciding what the program should do, and it was yours in the first lesson on scripts as it is here.

## exercise
The same job once more, with a real agent, in `~/code/agents-demo`. If you ran the example, take its commit out first with `git revert --no-edit HEAD`, so that `--max` is gone and the floor is clean.

1. Predict what `git status --short` and `python3 score.py --max 4 6 5` print now. Check both.
2. Start `claude -w max --permission-mode plan`. Send the request from the example. Read the plan. Does it name only `score.py` and `CLAUDE.md`? Correct it in words if not, then approve it in a way that keeps asking before edits.
3. While it works, answer each question after reading it. Predict: which of its commands will ask you, and which will the hook look at?
4. When it reports, type `/exit` and keep the worktree. Before you believe the summary, run the five checks: `git diff --stat main...worktree-max`, the diff itself, the five proof commands in `.claude/worktrees/max`, one break on purpose, and a commit there if the agent left the work uncommitted.
5. Merge `worktree-max` into `main`, run the proofs again, then `git worktree remove .claude/worktrees/max` and `git branch -d worktree-max`.
6. Change one thing, in thought: the same job is given as `add a max option` with no proof, in the main folder. List which of the seven steps are now missing and, for each, one fault from this part that can pass.

```hint
For step 3, remember what each mode lets through, and that the
hook is asked before every use of the shell tool but only acts
on a commit. For step 6, go down the picture in deeper row by
row.
```

```answer
1. git status --short prints nothing: a revert is a commit, so
   the floor is clean. The second command prints
   "not a number: --max" and nothing else, because the old
   score.py takes every argument for a mark. If you never ran
   the agents-prompts exercises it ends in a ValueError
   traceback instead.

2. A good plan names the two files, keeps average(), adds a
   function for the highest mark, and lists the proof commands.
   It may mention the skill new-option. Approving in the mode
   that asks keeps you in the loop for every edit.

3. Edits to score.py and CLAUDE.md ask. So do the python3 proof
   commands and git commit. Reading files does not. The hook
   runs before every shell command and leaves at once unless the
   command holds "git commit"; then it runs the standing check,
   and blocks the commit if that does not print 5.0.

4. The stat should show two files. The proofs print 6.0, 5.0,
   "unknown option: --min" and 2, "no marks" and 2, and
   "not a number: five" and 2. After a break such as min for
   max, the --max proof must print another number. If any of
   this differs, say so to the agent with the output, or throw
   the branch away. Your diff will not match the example's line
   for line; the proofs must match.

5. git merge -q worktree-max is silent, and the proofs print the
   same in the main folder. If git says the worktree is locked,
   run git worktree unlock on it first.

6. Missing: the clean floor, if work was uncommitted; the
   worktree; the plan; three of the request's four parts; and
   usually the checks, since nothing was named to check. What
   can pass: a guess about what "max" means, such as a largest
   allowed mark; a changed average(); an import; an unknown
   option treated as a mark; a summary that says "tested" about
   a test that cannot fail; your own edit committed together
   with the agent's.
```

## quiz
```quiz
q: Before handing a job to a coding agent, why should `git status` show a clean folder, and what do you lose if it does not?
a: A commit is what the diff afterwards is compared with. From a clean folder, the diff is exactly the agent's work, and throwing it away removes only that. With your own uncommitted edits in the folder, the two are mixed in one diff: you cannot review the agent's part alone, and an undo takes yours with it.
```

```quiz
q: A project's standing check passes after an agent added a new option to a program. Why does that say little about the new option, and what is needed?
a: A check guards only the paths it runs. The standing check was written before the option existed and never uses it, so it passes even when the new code is wrong. The new behaviour needs a new case in the proof, and that case should be seen to fail when the new code is broken on purpose.
```

```quiz
q: In work with a coding agent, some protections are text the model reads and others are enforced by a program or done by a person. Give two of each, and say why both kinds are needed.
a: Text for the model: the request, the notes file, a skill, a plan. Enforced or done by you: deny rules, a hook, git's diff and undo, running the proof. The first kind makes good work likely and saves rounds. The second kind holds when the likely thing does not happen. Without the first you correct all day; without the second one wrong proposal goes through.
```

```quiz
q: Most mistakes in a job handed to an agent can be caught by a later step. Which kind cannot, and what follows for where to put the strictest rule?
a: An action with an effect outside the project's files: a push, a sent message, a change to a database. No diff shows it and no undo reaches it. So the strictest protection belongs before the act, as a deny rule or a question the program enforces, and not in a check afterwards.
```

```quiz
q: An agent's work passes every check you set: the diff is clean, the proofs pass, the tests can fail. The result is still not what you needed. Where was the mistake?
a: In the request. Every check compares the work with what was asked, so a request that describes the wrong thing is met perfectly. Deciding what the program should do stays with the person. A plan read before the work starts is the cheapest place to notice.
```

## mistakes
- Starting in the main folder with uncommitted work. The agent's changes and yours cannot be separated afterwards. Commit, then give the job its own worktree.
- A request without a proof, or with a proof that names no case. "Must work" can be met by anything. Name the commands and their output.
- Trusting the standing check for new behaviour. It never runs the new path. Add a case, and see it fail once.
- Skipping the checks because the job was small. Small jobs carry invented names and unasked changes too. The files and the diff take a minute.
- Dropping every step when in a hurry. The first and the sixth cost least and protect most: a commit before, your reading after.

## recap
- A job done well has a clean floor, a place of its own, a plan, a request with a proof, a mode that asks, five checks and a checked merge.
- More than half of those steps are plain git and plain commands, done by you.
- Text for the model makes good work likely. Enforced rules and your own checks hold when it does not happen.
- A check guards only what it runs, so new behaviour needs a new case that can fail.
- The agent answers the request. Deciding what to ask for stays yours.

## next
Next: Harmony, one map of the whole stack, where every layer you have worked with in this course takes its place in a single picture.
