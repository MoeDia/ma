---
id: proj-diary
title: Project: a diary on a branch
part: programming
order: 760
minutes: 35
needs: [nvim-moves]
---
## idea
There is no new command in this lesson. You build one small thing with the git you know and the editor you have learnt in the last lessons: a diary, one line a day, kept in a repository.

The rule of the diary is that `main` holds only finished days. Each day is written on a branch of its own and joins `main` when it is done. That sounds like more ceremony than a diary needs, and it is. The diary is chosen because it is the hardest file there is for branches. Every day adds its line at the same place, the end. The lesson on conflicts gave the rule: two branches that each add a line after the same last line conflict, although neither changed a line that was there. So this small file meets the same trouble as every shared list, changelog and notes file, and you settle it here where it is easy to see.

Three things can happen when a day joins `main`, and the project brings out each one:

- `main` did not move since the day's branch began. The merge is a fast-forward.
- `main` gained another day in the meantime. Both branches added a line at the end: a conflict, and you decide.
- `main` changed somewhere else in the meantime. The two changes do not touch, and git joins them alone.

Before each merge you predict which of the three it will be. That prediction is the skill: reading where two branches changed a file, and knowing from the rule what git will do.

The editor has its part. A conflict leaves marker lines in the file, and one command of the last lesson removes them all. A wrong word is found with a search and changed with a verb and a thing. After every edit, `git diff` shows what you changed before you commit it.

The pieces, in the order you build them:

1. The first day on `main`.
2. A day on a branch, joined by a fast-forward.
3. Two days written at the same time, joined with a conflict.
4. A correction on `main` while a day is being written, and a rebase.
5. A second copy of the whole history, as a remote.

## example
The third piece is the one with something to see, so here it is alone, in a throwaway repository. Two branches start from the same commit and each adds a day:

```bash
cd ~/code/git
git init -q d
cd d
echo "monday: quiet" > diary.txt
git add diary.txt
git commit -q -m "add monday"
git switch -q -c tuesday
echo "tuesday: rain" >> diary.txt
git commit -q -am "add tuesday"
git switch -q main
git switch -q -c wednesday
echo "wednesday: sun" >> diary.txt
git commit -q -am "add wednesday"
git switch -q main
git merge tuesday
```

```output
Updating 172fae9..2eb2f52
Fast-forward
 diary.txt | 1 +
 1 file changed, 1 insertion(+)
```

`main` had not moved, so its name slid forward to `tuesday`. The codes differ on your PC. Now `main` has moved, and `wednesday` still starts from Monday. Predict what the second merge prints, then run it:

```bash
git merge wednesday
cat diary.txt
```

```output
Auto-merging diary.txt
CONFLICT (content): Merge conflict in diary.txt
Automatic merge failed; fix conflicts and then commit the result.
monday: quiet
<<<<<<< HEAD
tuesday: rain
||||||| 172fae9
=======
wednesday: sun
>>>>>>> wednesday
```

Both sides put a line after `monday: quiet`. Between `|||||||` and `=======` stands what the base had at that place: nothing. For a diary the answer is plain: keep both days, in order. They are in order already, so only the four marker lines must go. Each starts with seven of the same sign. Open the file and delete every such line with one global command:

```keys
nvim diary.txt             the seven lines, markers and all
:g/^[<|=>]\{7}/d Enter     the four marker lines are gone
:wq                        save and leave
```

The pattern reads: at the start of a line, one of the four signs, seven times. Then tell git the place is settled, and look at the history:

```bash
git add diary.txt
git commit -q -m "merge wednesday"
cat diary.txt
git log --oneline --graph
```

```output
monday: quiet
tuesday: rain
wednesday: sun
*   f85fd06 merge wednesday
|\  
| * ec8c1e0 add wednesday
* | 2eb2f52 add tuesday
|/  
* 172fae9 add monday
```

## deeper
Why the same act, adding a day, gave a fast-forward once and a conflict once. Git compares each side with the merge base:

```picture
 merge tuesday into main          merge wednesday into main

 base    monday                   base    monday
 main    monday        (same)     main    monday, tuesday
 theirs  monday, tuesday          theirs  monday, wednesday

 only one side moved:             both sides added a line after
 slide the name forward           monday: the same place, differently
```

Nothing about Wednesday's commit was different from Tuesday's. What differed was `main`: by the second merge it had moved. A conflict is a fact about two branches, never about one.

The fourth piece of the project shows the other case. While Friday is written on its branch, a word in Monday's line is corrected on `main`. Both branches changed the file, but the changes lie four lines apart, and lines that do not touch merge by themselves. There you use `git rebase main` on the day's branch first: Friday's commit is copied onto the corrected `main`, and the merge that follows is a fast-forward. The history stays one line, which suits a diary: the days in the order they happened.

A rebase can stop with a conflict as a merge can, for the same reason. Had the correction been made in the last line of the file, next to the new day, it would have stopped. The repair is the same edit, followed by `git add` and `git rebase --continue`.

The global command is sharper than it looks. `:g/^[<|=>]\{7}/d` keeps what is between the markers, so it is right only when both sides should stay, in the order git wrote them. When one side must go, or a third text is the answer, you edit by hand, as in the lesson on conflicts. The command saves typing. It does not make the decision.

One more thing follows from the rule, and it is how real projects avoid this trouble. If each day were a file of its own, `tuesday.txt` and `wednesday.txt`, no two branches would touch the same place, and every merge would be clean. Files that many branches add to at the end conflict; many small files do not.

## exercise
Build the diary in `~/code/git/diary`. Write every line in Neovim. Before each `git merge` and the `git rebase`, say which of the three cases it will be, then run it.

1. Piece 1. `mkdir -p ~/code/git/diary && cd ~/code/git/diary`, then `git init`. Write `diary.txt` with the one line `monday: quiet, read forty pages`. Add and commit it with the message `add monday`.
2. Piece 2. Make the branch `tuesday`. With `G` and `o`, add the line `tuesday: rain, wrote the plan`. Read `git diff` before you commit with `add tuesday`. Switch to `main`, look at the file with `cat`, merge `tuesday`, and delete the branch.
3. Piece 3. From `main`, make `wednesday` and add `wednesday: sun, long walk`. Commit. Go back to `main`, make `thursday` from there, and add `thursday: rain again, museum`. Commit. On `main`, merge `wednesday`, then merge `thursday`. Settle the file in Neovim, `git add` it, and commit with `merge thursday`. Delete both branches.
4. Piece 4. Make `friday` and add `friday: packed, train at nine`. Commit. On `main`, it was fifty pages, not forty: find the word with `/forty`, change it with `ciw`, read `git diff`, and commit with `it was fifty pages`. Switch to `friday`, run `git rebase main`, then merge `friday` into `main` and delete the branch.
5. Piece 5. `git init --bare ../diary.git`, `git remote add origin ../diary.git`, `git push -u origin main`. Check the copy with `git -C ../diary.git log --oneline main`.
6. Look at `git log --oneline --graph`. Which commit has two parents, and why is there only one such commit although three days were merged after Tuesday?
7. Change one thing, in your head: suppose every day had been a file of its own. Which of the merges in pieces 2 to 4 would have gone differently?

```hint
The three cases: main did not move (fast-forward), both added at
the end (conflict), the changes do not touch (git joins them).
In piece 3 the file holds four marker lines after the failed
merge; the example removes them with one :g command. In piece 4,
compare where the two branches changed the file: line 1, and
after line 4.
```

```answer
2. git diff shows the new line with a + in front and monday's
   line unchanged. On main, cat shows one line before the merge.
   The merge says Fast-forward: main had not moved.

3. git merge wednesday is a fast-forward. git merge thursday
   stops: CONFLICT (content): Merge conflict in diary.txt. Both
   branches added a line after tuesday's. The file holds:

   monday: quiet, read forty pages
   tuesday: rain, wrote the plan
   <<<<<<< HEAD
   wednesday: sun, long walk
   ||||||| 508e819
   =======
   thursday: rain again, museum
   >>>>>>> thursday

   The code after ||||||| differs on your PC. In Neovim, :g/^[<|=>]\{7}/d and :wq leave the four days in
   order. Then git add diary.txt and
   git commit -m "merge thursday".

4. /forty and Enter put the cursor on the word; ciw, fifty, Esc
   change it; :wq. The rebase prints

   Successfully rebased and updated refs/heads/friday.

   with no conflict: main changed line 1, friday added after
   line 4, and the two do not touch. git merge friday is then a
   fast-forward, because friday now starts from the newest main.

5. The push ends with: branch 'main' set up to track
   'origin/main'. The log of the copy starts with add friday.

6. The graph, with other codes on your PC:

   * d561b24 add friday
   * 033eddb it was fifty pages
   *   23f011d merge thursday
   |\
   | * ed527ae add thursday
   * | 4e66c83 add wednesday
   |/
   * 16d72c4 add tuesday
   * c0cbed0 add monday

   Only merge thursday has two parents. Tuesday, Wednesday and
   Friday joined by fast-forward, which makes no commit: the
   name main only moved. Friday could do so because the rebase
   had put it on top of main first.

7. Only the merge of thursday. With wednesday.txt and
   thursday.txt no place is changed by both sides, so git makes
   the merge commit alone, with no conflict. The fast-forwards
   and the rebase would be the same.
```

## quiz
```quiz
q: Two git branches start from the same commit, and each adds one new line at the end of the same file. Neither changes an existing line. What happens when the second is merged after the first, and why?
a: A conflict. After the first merge, both sides have put a different line after the same last line of the base. For git that is the same place changed in two ways, and it cannot know which line comes first or whether both should stay.
```

```quiz
q: After a failed `git merge`, a file holds lines that begin with `<<<<<<<`, `|||||||`, `=======` and `>>>>>>>`. In Neovim, `:g/^[<|=>]\{7}/d` removes them. When is that the right repair, and when is it not?
a: It is right when the text of both sides should stay, in the order git wrote it, as with two diary entries. It only deletes the marker lines. When one side must go or the answer is a new text, the lines between the markers must be edited by hand.
```

```quiz
q: A branch adds a line at the end of a file. Meanwhile `main` changes a word in the first line of the same file, five lines higher. Does `git rebase main` on the branch stop with a conflict? Give the rule.
a: No. Git compares each side with the base, and a place conflicts only when both sides changed it, or changed lines that touch. Line 1 and the end of the file are apart, so the branch's commit is copied onto the new `main` without a question.
```

```quiz
q: A git history shows five commits that each added a day to a diary from its own branch, but only one merge commit. How can four branches have been merged without leaving a merge commit?
a: They were fast-forwards. When `main` has not moved since the branch began, or the branch was rebased onto `main` first, the merge only slides the name `main` forward to the branch's commit. A merge commit is made only when both lines have commits the other lacks.
```

```quiz
q: A team keeps its notes in one file, and every branch adds its notes at the end. Merges conflict all the time. What change to how the notes are kept stops the conflicts, and why does it work?
a: One file for each entry. Git finds conflicts by place: the same lines of the same file changed on both sides. Branches that each add a new file of their own never change the same place, so every merge is clean.
```

## mistakes
- Merging while still on the day's branch. Git says `Already up to date`, because a merge brings the named branch into the one you stand on. `git switch main` first.
- Committing a file that still holds marker lines. Git does not check: `git add` only records that you call the place settled. Search for `/^<<<<<<<` before you add, and read the file.
- Deleting the markers with the global command when one side should have gone. Both texts stay, and the file says two things. Decide first, then choose the tool.
- Leaving Neovim with `:q!` after writing the day. The line is thrown away, `git diff` is empty, and the commit has nothing to record. Leave with `:wq`, and read the diff before every commit.
- Rebasing `main` onto the day's branch. That rewrites commits which the remote already has. Rebase the day's own branch, the one nobody else has yet.

## recap
- Whether a merge is a fast-forward, a clean merge or a conflict depends on what both branches did since their base, not on the branch alone.
- Lines added at the same end of a file by two branches conflict; changes that do not touch merge by themselves.
- In the editor, a search finds the place, a verb and a thing change it, and `:g` removes marker lines when both sides stay.
- Rebasing your own branch onto `main` first turns the merge into a fast-forward and keeps the history one line.
- `git diff` before every commit shows what you are about to record.

## next
Next: editing real files in Neovim, where there are many of them and the first job is to find the right one.
