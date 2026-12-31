---
id: git-inside
title: Inside .git: how a commit is stored
part: programming
order: 72
minutes: 30
needs: [git-remote]
---
## idea
Nine lessons have described git by what its commands do: `git add` copies into the index, a commit can never change, a branch costs nothing, a reset loses no commit. Each was a rule to remember. This lesson opens `.git` and shows that they are not separate rules. They follow from one design: a store of objects, each named by the hash of its content, and a few small files of names that point into the store.

```term object
one item in git's store, in `.git/objects`. Its name is the hash of its content, so the content can never change under the same name.
```

```term blob
an object that holds the content of one file: the bytes only, with no file name and no date.
```

```term tree
an object that holds the list of one folder: for each entry its permission bits, its name, and the name of the blob (or of another tree, for a folder inside) with its content.
```

```term ref
a small file under `.git/refs` that holds the name of one object. Branches and tags are refs.
```

The third kind of object you know already: the commit. It is a few lines of text: the name of one tree, which is the top folder as it was; the name of the parent commit, or two for a merge; the author, the time and the message.

So a commit does not contain files. It names a tree, the tree names blobs, and the blobs hold the content. To get from a branch to a file's content, git reads four small things in a row: the ref, the commit, the tree, the blob.

`git cat-file -t NAME` tells the kind of an object and `git cat-file -p NAME` prints its content. As everywhere in git, the first few characters of a name are enough. `git count-objects` says how many objects are in the store as single files.

Two facts follow at once from naming by hash. The same content always has the same name, in every repository on every PC, so it is stored once however many files or commits use it. And since a tree holds the names of its blobs and a commit the names of its tree and its parent, one changed byte anywhere changes every name above it.

## example
A new repository and one file. Watch the store fill. Predict when the first object appears: at `git add`, or at `git commit`?

```bash
cd ~/code/git
git init -q inside
cd inside
echo "passport" > list.txt
git add list.txt
git count-objects
ls .git/objects
git cat-file -t d148
git cat-file -p d148
```

```output
1 objects, 4 kilobytes
d1  info  pack
blob
passport
```

At `git add`. That is the copy "into the index" from the lesson on commits: a blob in the store, with its name noted in the index. The folder `d1` holds a file whose name is the other 38 characters. This code does not differ on your PC: the name is a hash of the content, and your file holds the same nine bytes. Now commit, and print the commit and its tree:

```bash
git commit -q -m "start the list"
git count-objects
git cat-file -p HEAD
git cat-file -p 8544
```

```output
3 objects, 12 kilobytes
tree 8544facd32fc6d1ccd2d017b63c962b6c5674a24
author you <you@example.com> 1798700077 +0000
committer you <you@example.com> 1798700077 +0000

start the list
100644 blob d14858f34c343a2edd11df1cffff82db33308b99	list.txt
```

The commit made two objects: a tree and the commit itself. The tree's name is the same on your PC too, since it holds the same bits, name and blob. The commit's name differs, because it holds your time, counted in seconds. Now the case that surprises. Copy the file, commit the copy, and predict the number of objects:

```bash
cp list.txt spare.txt
git add spare.txt
git commit -q -m "add a spare list"
git count-objects
git cat-file -p df94
```

```output
5 objects, 20 kilobytes
100644 blob d14858f34c343a2edd11df1cffff82db33308b99	list.txt
100644 blob d14858f34c343a2edd11df1cffff82db33308b99	spare.txt
```

Five, not six. A second file was committed, and no second blob was made: the content is the same, so the name is the same, and the object was there already. The new tree lists two file names for one blob.

Last, the names. A branch is a file that holds a commit's name, so a branch can be made by copying a file. Do this only in a practice repository:

```bash
cat .git/HEAD
cp .git/refs/heads/main .git/refs/heads/handmade
git branch
git branch -d handmade
```

```output
ref: refs/heads/main
  handmade
* main
Deleted branch handmade (was 525d4f7).
```

Git accepted the copied file as a branch like any other.

## deeper
The whole repository after the second commit:

```picture
 .git/HEAD                ref: refs/heads/main       names:
 .git/refs/heads/main     525d4f7                    small files
 ---------------------------------------------------------------------
 commit 525d4f7           commit 5b7cc0d             objects:
   tree   df9409e           tree   8544fac           named by the
   parent 5b7cc0d  ----->   (no parent)              hash of what
   add a spare list         start the list           they hold
       |                        |
       v                        v
 tree df9409e             tree 8544fac
   list.txt   d14858f       list.txt  d14858f
   spare.txt  d14858f           |
       |                        |
       +--------> blob d14858f <+     "passport", stored once
```

Read the earlier lessons again from this picture.

- `git add` writes a blob and notes its name in the index, the file `.git/index`. An edit made afterwards is not in that blob, so it is not in the commit.
- `git commit` writes a tree from the index and a commit that names it, then writes the commit's name into the branch file. An unchanged file costs nothing: the new tree names the old blob.
- A diff is not stored. Git reads two trees and compares their blobs.
- A branch is 41 bytes, so making one is instant. `git switch` rewrites `HEAD` and fills the folder from another tree.
- A merge commit is a commit with two `parent` lines.
- Amend and reset write new names into the branch file. Old objects stay in the store, which is why the reflog can lead back to them.
- An annotated tag is a fourth, small kind of object that names a commit. A light tag is only a ref.
- Push and fetch copy the objects the other side lacks, then update a ref.

History cannot change silently for the same reason. Alter one byte of an old file and its blob has a new name. The tree must name the new blob, so the tree's name changes, then the commit's, then every later commit's, since each names its parent. If the newest name is the one you know, everything behind it is what it was.

The name really is a hash. Git hashes a short header, the kind and the length, followed by the content. `printf 'blob 9\0passport\n' | sha1sum` builds those bytes and sends them through `sha1sum`, a sibling of `sha256sum` that gives 40 characters: it prints `d14858f3...`, the name of your blob.

The simple story has a limit. One file for each object is how objects start. Now and then git packs many of them into one file under `.git/objects/pack` and stores similar versions as differences to save space. `git count-objects` then counts fewer, and `git cat-file` answers as before: the names and the links do not change.

## exercise
1. Predict the first four characters, then check: in `~/code/git/try`, run `echo "passport" > p.txt` and `git hash-object p.txt`, which prints the name the file's blob would have. Remove `p.txt`.
2. In `~/code/git/inside`, run `echo "charger" >> list.txt` and `git add list.txt`. Predict what `git count-objects` says. Commit with the message `add a charger`, and predict again. Then print the commit with `git cat-file -p HEAD` and print its tree. Which entry kept its blob?
3. Predict, then change one thing: run `git commit --amend -q -m "add the charger"`. How many objects are there now? Compare the `tree` line of `git cat-file -p HEAD` with the one before.
4. In `~/code/git/menu`, print the newest commit with `git cat-file -p HEAD`. What is different from the commits in `inside`? In `~/code/git/proj`, run `git cat-file -t v1.0` and `git cat-file -p v1.0`.
5. See damage being found, on a copy. Run `cd ~/code/git && cp -r inside broken && cd broken`. Object files are read-only, so run `chmod u+w .git/objects/d1/*`, then add a byte with `echo x >> .git/objects/d1/*`, and ask git to check its store with `git fsck`. Then `cd ..` and `rm -rf broken`.

```hint
Same content, same name: you have seen the name of this content.
For steps 2 and 3, count what each command must write: a blob for
new content, a tree for a new list, a commit for a new commit.
Nothing is ever removed by these commands.
```

```answer
1. d148. The name depends on the content alone: not on the file's
   name, the repository or the PC.

2. After git add: 6 objects. The new content needed one new blob.
   After the commit: 8 objects, one tree and one commit more.

   git cat-file -p HEAD      (codes cut to seven characters here)
   tree 910150c
   parent 525d4f7
   author ... committer ... add a charger

   git cat-file -p 9101
   100644 blob 597b326    list.txt
   100644 blob d14858f    spare.txt

   spare.txt kept its blob. list.txt has a new one, and the old
   blob d14858f is still used by spare.txt and by older commits.

3. 9 objects: one new commit. Its tree line is the same, 910150c,
   because the files did not change; only the message did. The
   commit that was replaced is still in the store, which is why
   the reflog can find it.

4. The menu's newest commit has two parent lines: it is the merge.
   In proj, v1.0 is an object of the kind tag:

   object 61dbbc2...
   type commit
   tag v1.0
   tagger you <you@example.com> 1798690475 +0000

   greets and says bye

   The annotated tag is a small object that names a commit.

5. git fsck reports:

   error: garbage at end of loose object 'd14858f3...'
   error: ... object corrupt or missing ...
   missing blob d14858f34c343a2edd11df1cffff82db33308b99

   The file no longer gives the content that its name promises,
   and git says so. A store named by hashes cannot be altered
   without a check finding it.
```

## quiz
```quiz
q: In git, the same text is saved in two files with different names and both are committed. How many blob objects does git store for them, and why?
a: One. A blob holds only content, and its name is the hash of that content. The same content gives the same name, so the object exists once; the tree lists two file names that both point at it.
```

```quiz
q: Where does git keep a file's name and its execute bit, if a blob holds only the file's bytes?
a: In the tree object of the folder the file is in. Each entry of a tree has the permission bits, the name, and the name of the blob that holds the content.
```

```quiz
q: Someone changes one character in a file of a git commit made a year ago, without anyone noticing at first. Why does the name of today's newest commit give it away?
a: The changed file has a new blob name, so its tree gets a new name, so that commit gets a new name. Every later commit holds its parent's name, so all their names change too, up to the newest. The name people know no longer fits.
```

```quiz
q: A git project has 5000 files and you commit a change to one of them. Roughly what does git have to store for the new commit, and why not 5000 files?
a: One new blob for the changed file, new trees for the folders on the path to it, and one commit. All other entries in the trees name the blobs that already exist, since unchanged content has an unchanged name.
```

```quiz
q: In git's storage, what is the difference between a branch and a commit?
a: A commit is an object in the store, fixed for ever because its name is the hash of its content. A branch is a ref: a small file holding one commit's name, which git rewrites every time the branch moves.
```

```quiz
q: After `git add` but before `git commit`, is the file's content already in `.git`? What is still missing for a commit?
a: Yes. `git add` writes a blob with the content into the object store and notes its name in the index. Still missing are a tree that lists the index and a commit object that names the tree; `git commit` writes both and moves the branch.
```

## mistakes
- Editing files in `.git` by hand in a real project. One wrong byte in a ref and a branch points at nothing. Read them freely with `cat` and `git cat-file`; let git commands do the writing.
- Thinking a commit stores the difference from the one before. It names a full tree. Differences are worked out when you ask for a diff.
- Thinking a big history copies every file at every commit. An unchanged file is the same blob in every commit that has it.
- Expecting a blob to know its file name. Rename a file without changing its content, and only the tree changes; the blob is the same one.
- Taking `git count-objects` saying 0 for an empty store. After git has packed the objects, they are in a pack file, and every command still finds them.

## recap
- Git's store holds objects named by the hash of their content: a blob is a file's bytes, a tree is a folder's list, a commit names one tree and its parents.
- Branches and tags are refs: small files holding a commit's name, and `HEAD` names the branch you are on.
- Same content, same name: unchanged files are stored once, and the same commit has the same name in every repository.
- Because names are hashes of content that includes other names, no part of the history can change without the newest name changing.
- Every git command so far either adds objects to the store or rewrites a ref.

## next
Next: the editor itself, and how to get into Neovim, do your work, and always get out again.
