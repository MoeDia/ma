---
id: git-merge-conflicts
title: When two branches change the same line
part: programming
order: 62
minutes: 26
needs: [git-branches]
---
## idea
A fast-forward works when only one branch moved: the other name is slid forward along the same line. Often both moved. While an idea grew on its branch, `main` gained a commit of its own. Now each branch has a commit the other lacks, and neither name can be slid onto the other without dropping work. The problem is to make one state that holds the work of both.

Git solves it with a third version: the commit where the two lines parted.

```term merge base
the newest commit that two branches share: the point where their lines parted.
```

```term merge commit
a commit with two parents, made by `git merge` to join two lines. Its files hold the work of both.
```

```term conflict
the case where both branches changed the same place of a file in different ways, so git cannot choose and asks you.
```

For every place in every file, git compares three versions: the base, yours (the branch you stand on), and theirs (the branch you merge). The rule is short:

- Changed on one side only: the changed version is taken. The other side did not care about that place.
- Changed on both sides in the same way: that version is taken.
- Changed on both sides in different ways: a conflict.

The base is what makes this work. With only the two newest versions, git would see that a line differs and could not tell who changed it. The base shows which side left the line alone.

When there is no conflict, git makes the merge commit by itself. When there is one, git stops in the middle. It writes both versions into the file, between marker lines, and waits. You edit the file until it says what it should say, tell git with `git add` that the place is settled, and finish with `git commit`. If you would rather not decide now, `git merge --abort` puts everything back as it was before the merge began.

A conflict is not an error and nothing is broken. It is a question that only a person can answer: two people, or you twice, wanted different things at the same place.

## example
The `menu` repository from the last lesson has `main` at soup and cake, and the branch `drinks` one commit ahead with tea. Let `main` move too, in another file, and merge:

```bash
cd ~/code/git/menu
echo "open at six" > hours.txt
git add hours.txt
git commit -q -m "add opening hours"
git merge --no-edit drinks
git log --oneline --graph
```

```output
Merge made by the 'ort' strategy.
 menu.txt | 1 +
 1 file changed, 1 insertion(+)
*   201adc1 (HEAD -> main) Merge branch 'drinks'
|\  
| * 43a14a5 (drinks) add tea
* | c243f82 add opening hours
|/  
* 623be21 add cake
* df55db2 start with soup
```

No conflict: one side added a file, the other added a line to a different file. `--graph` draws the two lines parting at `623be21`, the merge base, and joining in the new commit. `--no-edit` accepts the message git prepared. Without it Neovim opens with that message, and `:wq` accepts it. `ort` is the name of git's merging method.

Now a conflict. A branch `evening` adds wine and opens later. Meanwhile `main` decides to open earlier. Predict which of the two files git can merge by itself:

```bash
git branch -d drinks
git switch -q -c evening
echo "wine" >> menu.txt
git commit -q -am "add wine"
echo "open at seven" > hours.txt
git commit -q -am "open at seven"
git switch -q main
echo "open at five" > hours.txt
git commit -q -am "open at five"
git merge evening
git status --short
cat hours.txt
```

```output
Deleted branch drinks (was 43a14a5).
Auto-merging hours.txt
CONFLICT (content): Merge conflict in hours.txt
Automatic merge failed; fix conflicts and then commit the result.
UU hours.txt
M  menu.txt
<<<<<<< HEAD
open at five
||||||| 201adc1
open at six
=======
open at seven
>>>>>>> evening
```

Git merged what it could and stopped for the rest. `menu.txt` was changed on one side only, so the wine is in it already, added to the index: `M` on the left. `hours.txt` is `UU`: unmerged, changed by both. Git wrote all three versions of the place into it. From `<<<<<<< HEAD` down: your line. From `|||||||` down: the line as it was in the merge base. From `=======` down to `>>>>>>> evening`: their line.

Open `hours.txt` in Neovim. Replace the seven lines with the one line that should be there, here `open at five, kitchen until seven`, and save. `dd` in normal mode deletes the line under the cursor. Then tell git and finish:

```bash
git add hours.txt
git commit -q -m "merge evening: open at five, kitchen until seven"
cat hours.txt
git branch -d evening
```

```output
open at five, kitchen until seven
Deleted branch evening (was cf2ac19).
```

The answer was neither side's line. Settling a conflict means writing what is right, which is often a third thing.

## deeper
The history after the first merge, and the rule applied to the conflict:

```picture
                    c243f82  add opening hours
                   /        \
 df55db2 -- 623be21          201adc1  Merge branch 'drinks'
            (base) \        /         (two parents)
                    43a14a5  add tea

 file         base           yours (main)    theirs (evening)
 hours.txt    open at six    open at five    open at seven
              changed on both sides, differently: conflict
 menu.txt     3 lines        3 lines         4 lines, with wine
              changed on one side only: theirs is taken
```

A merge commit is an ordinary commit with one thing more: a second parent. `git show` on it prints a line `Merge:` with the short codes of both. Because it has two parents, `main` now leads to every commit of both lines, which is why `git branch -d drinks` agreed to delete the name.

The comparing is the line by line comparing of `git diff`, done twice: base against yours, base against theirs. Two results follow.

"The same place" means lines that touch. Two branches that each add a different line at the end of a file conflict, although no existing line was changed: both put something after the same last line. Changes to lines next to each other conflict too. Changes with at least one untouched line between them merge by themselves.

Git merges text and knows nothing of meaning. If one branch renames a file and the other adds a script line that uses the old name, every place is changed on one side only. The merge is clean, and the script is broken. A merge without conflicts is a merge git could do, not a merge that is right. Run the program after every merge.

While a merge waits for you, `.git` holds a file named `MERGE_HEAD` with the other branch's commit name. That file is how `git status` knows to say "You have unmerged paths", and `git merge --abort` uses it to clean up.

The middle part of the markers, the base, appears because git on this PC is set to show it. Git's own default shows only the two sides.

## exercise
1. In `~/code/git/try`, `main` holds `two` and the branch `idea` holds `three`. First let `main` move: write `two and a half` into `a.txt` and commit with `-am` and a message. Predict: will `git merge idea` conflict? What will the three parts between the markers be?
2. Run the merge, and look at the file and at `git status`.
3. Predict, then change one thing: run `git merge --abort`. What do `cat a.txt` and `git status --short` show now?
4. Merge again. This time settle it: make the file hold the one line `three, after two and a half`, then add and commit with a message. Look at `git log --oneline --graph`, and delete `idea`.
5. Without typing, apply the rule. Two branches part from a base where a file has forty lines. Say for each case whether git merges by itself: (a) one changes line 1, the other line 40; (b) both change line 7 to the same new text; (c) both add a different new line at the end.

```hint
The base is the commit where idea began: what did a.txt hold there?
The file is settled when no marker line is left and it reads as you
want. git add tells git so; git commit ends the merge.
```

```answer
1. echo "two and a half" > a.txt
   git commit -am "make it two and a half"

   It will conflict: the one line was changed on both sides, in
   different ways. Yours is two and a half, the base is two,
   theirs is three.

2. git merge idea
   CONFLICT (content): Merge conflict in a.txt

   <<<<<<< HEAD
   two and a half
   ||||||| b3fe4e1
   two
   =======
   three
   >>>>>>> idea

   git status says: You have unmerged paths, both modified: a.txt

3. cat a.txt shows two and a half, and the status prints nothing.
   The abort removed the markers and the waiting merge. main and
   idea are where they were.

4. git merge idea
   nvim a.txt        (one line left: three, after two and a half)
   git add a.txt
   git commit -m "merge idea: keep both numbers"
   git log --oneline --graph

   *   dcd68e4 (HEAD -> main) merge idea: keep both numbers
   |\  
   | * 32744ba (idea) change two to three
   * | 454acab make it two and a half
   |/  
   * b3fe4e1 change one to two
   * 56714d5 add a

   git branch -d idea      Deleted branch idea (was 32744ba).

   -d agrees now: main leads to idea's commit through the merge.

5. (a) Merges by itself: each place was changed on one side only.
   (b) Merges by itself: both sides made the same change.
   (c) Conflict: both put a line after the same last line, and
   git cannot know which comes first or whether both are wanted.
```

## quiz
```quiz
q: Git merges two branches by comparing three versions of each file, not two. What is the third version, and what does it make possible?
a: The merge base: the newest commit both branches share. Against it git can see which side changed a place and which left it alone, so a change made on one side only is taken without asking.
```

```quiz
q: During a git merge a file contains a block that starts with `<<<<<<< HEAD` and ends with `>>>>>>> idea`. What are you looking at, and what must you do to the file?
a: A conflict: the same place was changed differently on both branches. Above `=======` is your branch's version, below it the other branch's. Edit the block into the text you want, remove every marker line, then `git add` the file and commit.
```

```quiz
q: Two git branches each add one new line at the very end of the same file, with different text. No existing line was changed. Does the merge conflict, and why?
a: Yes. Both changed the same place, the spot after the last line, in different ways. Git cannot know which line should come first or whether both are wanted.
```

```quiz
q: A git merge finishes with no conflict. Does that mean the merged program works? Give an example.
a: No. Git only checks that no place was changed differently on both sides. If one branch renames a file and the other adds a line that uses the old name, the merge is clean and the program is broken. Run it after merging.
```

```quiz
q: In the middle of a conflicted git merge you decide you do not want to deal with it now. Which command gets you out, and what state are you in afterwards?
a: `git merge --abort`. The files, the index and the branch are as they were before `git merge`: no markers, no merge commit, both branches untouched.
```

```quiz
q: How does a git merge commit differ from an ordinary commit, and why can the merged branch's name be deleted safely afterwards?
a: It has two parents, one from each line. Through the second parent the branch you are on leads to all the other branch's commits, so they stay reachable without the other name.
```

## mistakes
- Running `git add` on a file that still has marker lines. `git add` does not look inside: it records the file as settled, and the markers go into the commit. Read the file, or search it for `<<<<<<<`, before you add.
- Deleting one side without reading it, to make the conflict go away. That throws away someone's work, perhaps your own from last week. Read both sides and the base, then write what should be there.
- Panic at the word CONFLICT, followed by deleting the folder. Nothing is lost: both versions are in commits. `git merge --abort` returns to the state before the merge.
- Starting other work while a merge waits. The next commit would finish the merge with whatever is in the index. Read `git status`: settle the merge or abort it first.
- Trusting a clean merge. Git joined the text; whether the result works is for you to check by running it.

## recap
- When both branches moved, git joins them in a merge commit, which has two parents.
- Git compares base, yours and theirs for every place: one side changed, take it; both the same, take it; both differently, conflict.
- In a conflict git writes the versions between marker lines and waits; you edit the file, `git add` it, and commit.
- `git merge --abort` goes back to before the merge, with nothing lost.
- A merge without conflicts is not proof that the result works.

## next
Next: the ways to undo in git, and which of them can lose work.
