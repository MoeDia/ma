---
id: proj-bookshelf
title: The bookshelf project and its README
part: programming
order: 1390
minutes: 35
needs: [proj-captures]
---
## idea
The captures project ended with a README of two commands. This project is about that file. The problem: a visitor to your project has the files and does not have you. They cannot ask what it is, what it needs or how it starts. If the first command they try fails, they stop believing the rest.

```term README
a text file in a project's top folder, named `README.md`, that answers a visitor's first questions. It is the first file most people open, and sites that host repositories show it on the project's page.
```

It answers the questions in the order a visitor asks them:

- What is this? The name, and one sentence.
- What does it need? The programs that must be there before it runs.
- How do I run it? The command, and what it prints.
- How do I know it works? The command that runs the tests.
- What does it expect? The files it reads and their shape.

```term Markdown
plain text with a few light marks, made to be read as it stands. A line that starts with `#` is a heading. A line with four spaces in front is code. The `.md` in a file name says the text is Markdown.
```

Every answer in a README is a claim about the code, and nothing ties the two together. A test fails when the code changes under it. A README stays as it was and becomes false without a sound. So you make its claims testable. Each command stands on a line of its own with four spaces in front. A person can copy the line, and `grep` can find it, so the commands can be taken out of the file and run.

Where you run them matters as much. Your folder holds more than a visitor gets: files you never committed, and everything else that is on this PC. A visitor gets what `git clone` copies, the commits and nothing more. So the true test of a README is to run its commands in a fresh clone.

The project is small on purpose: bookshelf adds up the pages of the books in a list.

## example
Make the project and its data, one book on a line as `title;pages`:

```bash
mkdir -p ~/code/projects/bookshelf && cd ~/code/projects/bookshelf
git init -q
printf 'Kokoro;248\nBotchan;176\nSnow Country;175\n' > books.txt
```

Write the test first, as `test_shelf.py`, and see it fail:

```python
from shelf import total

assert total([248, 176]) == 424
assert total([]) == 0
print("ok")
```

Then `shelf.py`:

```python
def read_pages(path):
    numbers = []
    with open(path) as f:
        for line in f:
            title, pages = line.strip().split(";")
            numbers.append(int(pages))
    return numbers


def total(numbers):
    return sum(numbers)
```

And `app.py`, which finds the list beside itself, as the lesson on paths taught:

```python
from pathlib import Path

from shelf import read_pages, total

numbers = read_pages(Path(__file__).parent / "books.txt")
print(total(numbers), "pages in", len(numbers), "books")
```

Commit the three, then write `README.md`:

```bash
git add test_shelf.py shelf.py app.py
git commit -q -m "add up the pages of the books"
nvim README.md
```

```text
# bookshelf

Adds up the pages of the books in books.txt.

Run:

    python3 app.py

Tests:

    python3 test_shelf.py
```

Now let the README run itself. `grep` keeps the lines that start with four spaces, and the pipe hands them to a new bash:

```bash
grep '^    ' README.md | bash -e
```

```output
599 pages in 3 books
ok
```

Both claims hold. Commit the README, then be the visitor: clone the project into a folder beside it and run the same line there. Predict what happens.

```bash
git add README.md
git commit -q -m "say what bookshelf does and how to run it"
git clone -q . ../visitor
cd ../visitor
grep '^    ' README.md | bash -e
cd ../bookshelf
```

```output
Traceback (most recent call last):
  File "/home/you/code/projects/visitor/app.py", line 5, in <module>
    numbers = read_pages(Path(__file__).parent / "books.txt")
  File "/home/you/code/projects/visitor/shelf.py", line 3, in read_pages
    with open(path) as f:
         ~~~~^^^^^^
FileNotFoundError: [Errno 2] No such file or directory:
'/home/you/code/projects/visitor/books.txt'
```

The first command a visitor types fails, on a project where everything passed a minute ago. Nothing is wrong with the code or with the README's words. `books.txt` was never added, so it is in no commit, and a clone holds only commits. In your folder the file was there, and the run leaned on it without telling you.

## deeper
Put the two folders side by side:

```picture
 your folder                        the visitor's clone
 ~/code/projects/bookshelf          ~/code/projects/visitor

 README.md       tracked    ---->   README.md
 app.py          tracked    ---->   app.py
 shelf.py        tracked    ---->   shelf.py
 test_shelf.py   tracked    ---->   test_shelf.py
 books.txt       untracked          (not there)
 __pycache__/    untracked          (not there)

 python3, your PATH,                the same on this PC,
 your home folder                   other things on another PC
```

A command that passes in your folder proves little, because your folder is the one place where everything the program leans on is present. The lesson on deploying a program named what a program leans on: its working folder, its environment and the packages it imports. A project adds one more: files that sit in the folder and are in no commit. `git status --short` marks them with `??`.

The clone removes that last kind of leaning and no other. It is still on this PC, with this PC's programs and your home. A command with `/home/you` in it passes in the clone and fails for everyone else. A program you installed last month is there for the clone and missing on another PC. So the line that says what the project needs cannot be tested from here. You have to write it from knowledge: look at the imports and at the commands.

Why `bash -e`? bash reads its commands from standard input, the place the pipe is joined to, exactly as it reads them from the keyboard. Without `-e` it runs every line whatever happens, and its exit code is that of the last one. A failed run followed by a passing test would end with 0. `-e` is the `set -e` of the lesson on strict mode, given as an option: stop at the first command that fails.

Where the check ends: it runs commands. It cannot read the sentence "Adds up the pages" and compare it with what the code does. Prose is checked by people only, so keep it short, and do not repeat in the README what the code says better. A list of every function is stale after the next commit.

Markdown has a second way to mark code, between two lines of three backtick signs. This project uses the four spaces because one `grep` finds them.

## exercise
Work in `~/code/projects/bookshelf`, as it stands after the example.

1. Find the cause with one command in your folder, before you fix anything. Which line of `git status --short` explains the visitor's failure? Decide what `books.txt` is: private data, or a sample that belongs to the project. Here it is a sample. Commit it, remove the clone with `rm -rf ../visitor`, clone again and run the README's commands there.
2. Make the visit one command. Write `check.sh`: in strict mode, it makes a temporary folder with `mktemp -d`, sets a trap that removes the folder at the end, clones the project into it, goes there, runs the README's commands with `bash -e`, and prints `the README is true`. Make it executable, run it and commit it.
3. The README answers three of the five questions. Add the two that are missing: a line `Needs:` and a line `Data:`. Under `Run:`, say what the command prints. Commit, and run `./check.sh`.
4. Predict, then try. Rename the program with `git mv app.py main.py`, which renames the file and records the rename in the index. Commit it and leave the README alone. What does `./check.sh` print, and what is its exit code?
5. Change one thing and predict again. Correct the README in Neovim, save it, do not commit, and run `./check.sh`. Does it pass? Then commit and run it once more.
6. In thought: the README of another project says `Needs: Python 3`, and its program starts with `import textual`. The check passes on its maker's PC. Why, and who finds out?

```hint
mktemp -d makes a new empty folder and prints its name, as
mktemp does for a file: visitor=$(mktemp -d). The trap line is
trap 'rm -rf "$visitor"' EXIT, right after it. git clone takes
the place to copy from and the place to copy to: here . and
"$visitor". For step 5, ask what a clone copies.
```

```answer
1. ?? books.txt
   The two question marks say that git does not track the file.

   git add books.txt
   git commit -m "add the sample list of books"
   rm -rf ../visitor
   git clone -q . ../visitor
   cd ../visitor
   grep '^    ' README.md | bash -e
   cd ../bookshelf
   rm -rf ../visitor

   599 pages in 3 books
   ok

2. check.sh:

   #!/usr/bin/env bash
   set -euo pipefail

   visitor=$(mktemp -d)
   trap 'rm -rf "$visitor"' EXIT
   git clone -q . "$visitor"
   cd "$visitor"
   grep '^    ' README.md | bash -e
   echo "the README is true"

   chmod +x check.sh
   ./check.sh

   599 pages in 3 books
   ok
   the README is true

3. README.md:

   # bookshelf

   Adds up the pages of the books in books.txt.

   Needs: Python 3, and nothing else.

   Run:

       python3 app.py

   It prints one line, such as: 599 pages in 3 books

   Tests:

       python3 test_shelf.py

   It prints ok.

   Data: books.txt holds one book on a line, as title;pages.

   The sentences under the commands have no spaces in front, so
   grep does not take them for commands.

4. python3: can't open file '/tmp/tmp.chsoCtce3G/app.py': [Errno 2]
   No such file or directory

   The exit code is 2, python3's own, passed on by bash -e and
   then by set -e. The folder's name is random and differs each
   time. "the README is true" is not printed.

5. It fails in the same way. The clone copies commits, and the
   corrected README is only in your folder. After
   git commit -am "name main.py in the README" it passes. The
   check tests the last commit, which is what a visitor gets.

6. textual is installed on the maker's PC, so the clone there
   finds it. The first visitor on a PC without it finds out, at
   the first command. The clone removes untracked files from the
   test and nothing else. Read the imports before you write the
   Needs line.
```

## quiz
```quiz
q: A project's README lists the commands to run it. They all pass in the author's own folder and the first one fails for a visitor who cloned the repository. What is the most likely cause, and which command shows it to the author?
a: The program reads a file that is in the author's folder and was never committed, so the clone does not have it. `git status --short` in the author's folder marks such a file with `??`.
```

```quiz
q: The commands of a README are taken out with `grep` and piped into `bash`. The first command fails and the second passes. What is the exit code of that `bash`, and what changes with `bash -e`?
a: 0, because bash runs every line it reads and ends with the exit code of the last one, so the failure is hidden. With `-e` it stops at the first command that fails and ends with that command's code.
```

```quiz
q: A script tests a README by cloning the project into a temporary folder and running the README's commands there. You correct a wrong command in the README, save the file, and the script still fails. Why?
a: A clone copies commits, and the corrected file is only in the working tree. The script tests what the last commit holds, which is what a visitor would get. Commit the correction and it passes.
```

```quiz
q: Which five questions does a project's README answer, and why in that order?
a: What is this, what does it need, how do I run it, how do I know it works, and what data does it expect. That is the order in which a visitor asks: nobody reads how to run a thing before knowing what it is, or tests it before it runs.
```

```quiz
q: A README says the project needs only Python. Its commands pass in a fresh clone on the author's PC. Why does that not prove the sentence?
a: The clone is on the same PC, with every program and package the author ever installed. The test removes untracked files and nothing else. A package the program imports may be present there and missing for everyone else.
```

```quiz
q: Why does each command in a README stand on a line of its own, with four spaces in front, and not inside a sentence?
a: It gives the command two readers. A person can copy the whole line without cutting words away, and a program such as `grep` can find every command by how the line begins, so the README's claims can be run as a test.
```

## mistakes
- A README that starts with how the project was built. A visitor first wants to know what it is. Put the name and one sentence on top.
- Testing the README only in your own folder. Everything the program leans on is there, so the test proves little. Run the commands in a fresh clone.
- A command with a path from your own home, such as `/home/you/code/...`. It passes on your PC, even in a clone, and fails for everyone else. Write commands that run from the project's folder.
- Renaming a file in the code and not in the README. The first command a visitor types fails. Run the check after every rename.
- Describing every function in the README. It repeats the code and is false after the next change. Answer the five questions and stop.

## recap
- A README answers, in order: what is this, what does it need, how do I run it, how do I know it works, what data does it expect.
- Its answers are claims that nothing keeps true, so write the commands on lines of their own and run them as a test.
- Run them in a fresh clone, because a visitor gets the commits and not the other files in your folder.
- The clone still has this PC's programs and your home, so the line about what the project needs is written from knowledge.

## next
Next: the site project and its licence, the file that says what a visitor may do with the work once it runs.
