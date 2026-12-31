---
id: agents-parallel
title: Several agents: divide the work, merge the results
part: agents
order: 110
minutes: 30
needs: [agents-models]
---
## idea
One agent works through a list of jobs one after another while you wait. With herdr and worktrees you have the means to run three at once: a pane and a folder for each. The means are the easy part. The hard part is the one a team of people has: how the work is cut so that no job depends on another, and how the results are put together again.

```term independent
two jobs are independent when neither needs the other's result and neither changes something the other relies on. That something can be a file, or a name that crosses files: a function, an option, a column of a table.
```

Work with several agents goes in six steps.

1. Do the shared changes first, alone, and commit them: a rename, a new file format, a function whose arguments change.
2. Cut the rest into independent jobs. Each gets a worktree and a branch, a request with its goal, its files, its limits and its proof, and a proof that runs in its own folder.
3. Open one herdr pane for each job, `cd` into its worktree and start an agent there. Watch the states, and go to a blocked agent first: nobody else will answer it.
4. When a job is done, read its diff and run its proof yourself, in its worktree.
5. Merge one branch at a time. After each merge, run every proof, not only the proof of the job that came in.
6. Remove the worktree and delete the branch.

Step 5 is where the results meet, and the example shows why "every proof" is in it.

Two costs grow with the number of agents. Each one draws on the same usage. And each one hands back work that has to be read, by you, one result after another. Agents multiply the writing. They do not multiply your reading. The right number of agents is the number of results you can check.

`herdr worktree --help` lists helper commands that make a worktree and open it in herdr in one step. Plain `git worktree add` and a new pane do the same.

## example
A small project to divide. It is new, so that it is the same on every PC.

```bash
mkdir ~/code/agents-team && cd ~/code/agents-team
git init -q
cat > marks.py << 'END'
def average(marks):
    return sum(marks) / len(marks)
END
cat > report.py << 'END'
import sys
from marks import average

marks = [float(arg) for arg in sys.argv[1:]]
print(f"{average(marks):.1f}")
END
echo __pycache__ > .gitignore
git add . && git commit -q -m "a report of the average mark"
python3 report.py 4 5 6
```

```output
5.0
```

Two jobs are waiting. Job one: the function should be called `mean`. Job two: a new program `top.py` that lists the marks above the average. They touch different files, so they look independent. Give each a worktree.

```bash
git worktree add -q ../agents-team-rename -b rename
git worktree add -q ../agents-team-top -b top
```

Play both agents by hand, so that the result does not depend on a model. Job one, with its proof:

```bash
cd ../agents-team-rename
sed -i 's/average/mean/g' marks.py report.py
python3 report.py 4 5 6
git commit -q -a -m "average is called mean"
```

```output
5.0
```

Job two, with its proof:

```bash
cd ../agents-team-top
cat > top.py << 'END'
import sys
from marks import average

marks = [float(arg) for arg in sys.argv[1:]]
print("above the average:", [m for m in marks if m > average(marks)])
END
python3 top.py 4 5 6
git add top.py
git commit -q -m "top.py lists the marks above the average"
```

```output
above the average: [6.0]
```

Both jobs are done, and both proofs passed. Now read the second branch before merging. `git diff main...top`, with three dots, shows what the branch `top` changed since it left `main`.

```bash
cd ../agents-team
git merge -q rename
git --no-pager diff --stat main...top
```

```output
 top.py | 5 +++++
 1 file changed, 5 insertions(+)
```

One new file, and `main` holds no file of that name. Predict what the merge says, and what the two proofs print afterwards.

```bash
git merge -q --no-edit top
python3 report.py 4 5 6
python3 top.py 4 5 6 2>&1 | tail -n 1 | cut -d '(' -f 1
```

```output
5.0
ImportError: cannot import name 'average' from 'marks' 
```

The merge was silent: no conflict. And the program is broken. Each job was right in its own folder, at its own commit. Together they are wrong, because job two calls a name that job one removed. git compares lines, and the two jobs changed different lines of different files.

The proof of job two found it at once. Repair it, and clean up.

```bash
sed -i 's/import average/import mean/; s/average(/mean(/' top.py
python3 top.py 4 5 6
git commit -q -a -m "top.py uses the new name"
git worktree remove ../agents-team-rename
git worktree remove ../agents-team-top
git branch -d rename top
```

```output
above the average: [6.0]
Deleted branch rename (was 7895425).
Deleted branch top (was 71712e4).
```

Your codes differ. The mistake was made before any agent started, in the cutting. A rename changes a name that other files rely on, including files that do not exist yet. It is a shared change: step 1, alone.

## deeper
The two jobs in time:

```picture
 main   o---------------------o-----------o
         \                   / merge 1   / merge 2
          o--- job one ---o-+  check    /  check: every proof
           \                           /
            o------- job two ---------o

 one after another:   job one + job two + reading both
 side by side:        the longer job + reading both + merging
```

What gets shorter is the waiting. The reading stays, and the merging is new work that one agent alone would not have caused. For two jobs of three minutes the gain is small. For jobs of an hour each it is real, as long as every result is read.

Why the clean merge broke is worth being exact about. A merge conflict means that both branches changed the same lines since their common commit. That is the only clash git can see. A name that is defined in one file and used in another connects lines that git treats as unrelated. So a merge has three outcomes: a conflict, a clean merge that works, and a clean merge that is broken. Only a check tells the last two apart.

Neither agent could have noticed. Each context held the files as they were in its own worktree. The agent of job two ran its proof and reported the truth about its folder. It is the fault you met with two threads and one variable: each did the right thing alone, and the order of events did the damage.

Some rules for the cutting follow. Jobs that only add are the safest to run side by side: a new file, a new test, a page of notes. Jobs that change something many files use go first and alone. If two jobs would have to ask each other questions, they are one job. And each job needs a proof that runs without the others, in its own folder. A worktree separates files and nothing else, so two proofs that use the same port or the same database still meet.

The order of merging is yours to choose, and it matters little as long as you merge one branch at a time and check after each. When a check fails then, you know which branch brought the fault.

Subagents are the other way to do things at once. They suit parallel reading inside one session: searches whose short answers come back to one context. For parallel writing, separate sessions in separate worktrees are better, because each leaves a branch that you can read and refuse by itself. Claude Code also has its own ways to start and list sessions in the background, which `claude --help` shows. The dividing and the merging stay the same.

## exercise
Work in `~/code/agents-team`, after the example.

1. A real conflict. Make two worktrees: `git worktree add -q ../agents-team-two -b two` and `git worktree add -q ../agents-team-none -b none`. In the first, run `sed -i 's/:.1f/:.2f/' report.py` and commit with `git commit -q -a -m "two decimals"`. In the second, run `sed -i 's/:.1f/:.0f/' report.py` and commit with `git commit -q -a -m "no decimals"`. Back in `~/code/agents-team`, predict what `git merge -q two` and then `git merge -q --no-edit none` do. Run them, then `git merge --abort`, and remove both worktrees and branches (`git branch -D none` for the unmerged one).
2. Five jobs are waiting in a larger project. Predict which can run side by side, and in which order the rest go: write a page of notes for new users; change the date format that every module writes into the log; add a test file for one module; add a `--quiet` option to the main program; make the log reader accept the new date format.
3. Change one thing in the example's story: the rename is done first, alone, and merged before the second worktree is made. What does the agent of job two find when it reads `marks.py`, and which fault can no longer happen?
4. With real agents. Make `git worktree add -q ../agents-team-high -b high` and `git worktree add -q ../agents-team-readme -b readme`. Start `herdr`, split with `Ctrl+B` then `v`, `cd` into one worktree in each pane, and start `claude --permission-mode manual` in both. Left: `In marks.py, add a function highest(marks) that returns the largest mark. Change no other file. Proof: python3 -c "from marks import highest; print(highest([4, 5, 6]))" must print 6. Show the output, then commit.` Right: `Write README.txt: three lines on what report.py and top.py print. Change no other file. Commit it.` Answer their questions, leave both with `/exit`, and detach. Then, for each branch: read `git diff main...BRANCH`, merge it, and run `python3 report.py 4 5 6` and `python3 top.py 4 5 6`. Remove the worktrees.

```hint
For a merge, ask whether both branches changed the same lines.
For a division, ask of each job which files it writes, and which
names or formats it changes that other jobs read. A job that
changes a shared thing goes first, alone.
```

```answer
1. git merge -q two is silent: main had not moved, so it is a
   fast-forward, and report.py now prints 5.00. The second merge
   stops:
   Auto-merging report.py
   CONFLICT (content): Merge conflict in report.py
   Automatic merge failed; fix conflicts and then commit the result.
   Both branches changed the same line. git cannot choose between
   two decimals and none, and neither could an agent: it is a
   decision. git merge --abort puts main back to "two decimals".
   This clash is the kind git sees. The one in the example was
   the kind it does not.

2. The date format is a shared change: every module writes it and
   the log reader reads it. It goes first and alone, and the log
   reader's change belongs to the same job, because each half
   breaks without the other. After it is merged, the notes, the
   test file and the --quiet option can run side by side: they
   add, and they write different files.

3. It finds a function called mean, because its worktree was
   filled from a commit that already holds the rename. It writes
   top.py against the real name. The clean but broken merge
   cannot happen: there is no moment at which one job works on a
   state that the other is changing.

4. The left agent is blocked at the edit, at the python3 proof
   and at the commit, and the right one at its new file and its
   commit: each waits until you answer in its pane. The two diffs
   show one function added to marks.py, and one new file. Both
   merges are clean, and both proofs print what they printed
   before: these jobs only add, and no name is shared. Then:
   git worktree remove ../agents-team-high
   git worktree remove ../agents-team-readme
   git branch -d high readme
```

## quiz
```quiz
q: Two coding agents work in separate git worktrees. One renames a function; the other writes a new file that calls it by the old name. git merges both branches without a conflict. Why is there no conflict, and what is the state of the program?
a: git reports a conflict only when both branches changed the same lines. The rename and the new file are different lines in different files, so the merge is clean. The program is broken: the new file calls a name that no longer exists. Only running the checks after the merge shows it.
```

```quiz
q: Before starting three agents on three jobs, how do you decide whether the jobs are independent? Name the two things to compare.
a: The files each job writes, and the shared things each job changes that others read: the name of a function, a file format, a table, an option. Two jobs can write different files and still depend on each other through such a name. A job that changes a shared thing runs first and alone.
```

```quiz
q: Someone runs five coding agents at once and says the work goes five times as fast. What does not get faster, and what follows for how many agents to run?
a: The checking. Every agent hands back a diff that a person must read and a proof that must be run, one after another, and merging adds work that a single agent would not have caused. Run as many agents as you can check. More than that produces unread work, which is worth nothing or less.
```

```quiz
q: Three branches from three agents are ready. Why merge them one at a time, running all checks after each, and not all three in one step?
a: When a check fails after one merge, the fault came with that branch or with its meeting the earlier ones, so you know where to look. After three merges at once, a failure can come from any branch or any pair. One at a time keeps each step small enough to judge and to undo.
```

```quiz
q: When is a subagent inside one session the better way to do two things at once, and when are two sessions in two worktrees better?
a: A subagent suits parallel reading: a search or a test run whose short answer returns to one context. Two sessions in two worktrees suit parallel writing: each leaves its own branch, which you can read, check and refuse by itself, and neither can overwrite the other's files.
```

## mistakes
- Cutting work by files only. Two jobs meet through a shared name or format although they write different files. Ask what each job changes that the others read.
- Running a rename beside other jobs. It changes what they all rely on. Do it first, alone, and merge it before the others start.
- Taking a clean merge for a working program. git checks lines, not meaning. Run every proof after every merge.
- Merging several branches before checking. A failure then has many possible causes. One branch, then the checks.
- Starting more agents than you can read. The unread results pile up, and the usage is spent three times over. Start with two.

## recap
- Several agents need independent jobs: no shared files, and no shared name or format that one of them changes.
- Shared changes go first and alone. Jobs that only add are the safest to run side by side.
- One worktree, one branch and one proof for each job. Read each result in its own folder.
- A merge can be clean and still break the program, so merge one branch at a time and run every proof after each.
- Agents multiply writing, not your reading. Run as many as you can check.

## next
Next: reading an agent's work, the skill that every other lesson of this part has pointed to.
