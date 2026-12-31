---
id: proj-dues
title: Project: a tool that guards its key
part: programming
order: 530
minutes: 40
needs: [security-basics-2]
---
## idea
This project joins the last four lessons in one small tool: tests written first and run by pytest, a program that starts by its name from any folder, a key that comes through the environment, and a key file that only you can read.

A club keeps what each member paid in a text file, `paid.txt`, one line each, such as `Ren 40`. Anyone who can write that file can change a number. A hash of the file would show the change, but you know the weakness from the lesson on encryption: whoever changes the file can work out the new hash too. The tool closes that gap with the one new piece of this project.

```term keyed tag
a hash worked out from a text and a secret key together. The same text and key always give the same tag. Without the key, nobody can work out the right tag for a changed text.
```

Python has it in the module `hmac`: `hmac.new(key, text, "sha256").hexdigest()` gives the tag as 64 hexadecimal digits. It wants bytes, and `"abc".encode()` gives a string's bytes.

The tool, `dues`, has two commands. `dues seal` works out the tag of the ledger and writes it to `paid.tag`. `dues check` works the tag out again and compares. A changed ledger no longer fits its tag, and only a holder of the key can make a new one.

So the key is a real secret here, and the rule of the project is that it appears in one place only: a file with the bits `600`, outside the project. It is not in the code, not in the repository, and not in a line you type.

The program has three parts, each with one job.

- `ledger.py` holds two functions, `total(text)` and `tag(text, key)`. They know nothing about files, folders or the environment, so a test can call them with plain strings.
- `test_ledger.py` holds the tests. It is written first.
- `dues.py` is the tool. It knows the paths, reads the key, and decides what to print and which exit code to give.

Build it in pieces, and run something after each piece.

## example
The first piece, tried alone at its edges. Make the folder and start `ledger.py`:

```bash
mkdir -p ~/code/dues && cd ~/code/dues
nvim ledger.py
```

```python
import hmac


def tag(text: str, key: str) -> str:
    return hmac.new(key.encode(), text.encode(), "sha256").hexdigest()


paid = "Aiko 25\nRen 40\nMio 15\n"
print(tag(paid, "abc123")[:16])
print(tag(paid, "abc123")[:16])
print(tag(paid.replace("25", "20"), "abc123")[:16])
print(tag(paid, "abc124")[:16])
```

Four tags are printed, each cut to its first 16 digits. Predict which of them are equal. Then:

```bash
python3 ledger.py
```

```output
9523a1a6c14eef3f
9523a1a6c14eef3f
d0d58f442926f0da
172948588a24aba9
```

The first two are equal: nothing random is in a tag, so the same text and key give the same digits on any PC, and yours match these. The third has one payment changed, and no digit is left in place. The fourth is the surprise for anyone who hoped to guess: the text is untouched and the key differs in its last character, and the tag is as different as the third. A tag gives no hint of how close a wrong key was. A guesser learns nothing from a near miss.

Remove the five trial lines under the function before you go on.

## deeper
Follow the key and the ledger through the finished tool:

```picture
 ~/.config/dues/key.sh   bits rw-------, folder rwx------
   export DUES_KEY=...
        |
        | source: your shell runs the line
        v
 bash, your prompt       DUES_KEY in its environment
        |
        | copy, at the birth of the child
        v
 dues check              os.environ.get("DUES_KEY")
        |
        |   paid.txt --> text --+
        |                       +--> tag(text, key) --> 9523a1a6...
        +--> key ---------------+             |
                                              v
                                 equal to paid.tag?   yes: unchanged
                                                      no:  CHANGED
```

Each lesson has its place in it. The key rests in a file that the kernel opens only for you, and it travels down one branch of the process tree as a copy. The tool reads a name, `DUES_KEY`, and the code holds no value. The folder `~/code/dues` can be committed, pushed and shown to anyone: the ledger, the tag and the program reveal nothing that helps to forge a tag.

Why does `tag` take the key as a parameter when it could read `os.environ` itself? Because of the tests. A function that reads the environment can only be tested with the real key set. A function that is handed its key can be tested with `"abc123"`, on any PC. Only `dues.py`, the outermost part, touches the world.

`hmac.compare_digest(a, b)` is used in place of `==`. Both answer whether two strings are equal. `==` stops at the first character that differs, so how long it takes says a little about where that is. `compare_digest` takes the same time wherever they differ.

The limits are the ones you know. Every program you start runs as you and can read the key file. And a tag proves that the ledger is one that a key holder sealed, not that it is the newest: someone who kept last month's `paid.txt` and `paid.tag` can put both back, and the check passes.

## exercise
Work in `~/code/dues`. Use the made-up key `abc123` throughout.

1. Piece 1, the tests. Write `test_ledger.py`. It imports `tag` and `total` from `ledger` and holds `PAID = "Aiko 25\nRen 40\nMio 15\n"`. Write five test functions: the total of `PAID` is 80; the total of `""` is 0; the tag of `PAID` with one key is equal to itself; the tag changes when 25 becomes 20; the tag changes when the key does. Predict what `uvx pytest -q` says now, then run it.
2. Piece 2, the function. Add `total(text: str) -> int` to `ledger.py`. `text.splitlines()` gives the lines of a text without their newlines; the amount is the last word of each line. Run `uvx pytest -q` until it says `5 passed`.
3. Piece 3, the tool. Write `dues.py`. Its first line is the shebang for Python. It builds the paths of `paid.txt` and `paid.tag` from `Path.home()`. It takes one positional argument, `command`, with `choices=["seal", "check"]`, which makes `argparse` refuse any other word. It reads `DUES_KEY` and ends with `sys.exit("no key: set DUES_KEY")` when it is missing. Then it reads the ledger and works out the total and the tag. For `seal` it writes the tag and a newline to `paid.tag` and prints `sealed: paid 80`. For `check` it prints `unchanged: paid 80` when the tags are equal, and ends with `sys.exit("CHANGED since it was sealed")` when they are not, or with a message of its own when `paid.tag` does not exist. Give it `chmod 700`.
4. Make the ledger with `printf 'Aiko 25\nRen 40\nMio 15\n' > paid.txt`. Predict the output and the exit code of `./dues.py seal`, with no key set. Run it, then `echo $?`.
5. Piece 4, the key. Make the key file with the door closed first:

```bash
mkdir -p ~/.config/dues
chmod 700 ~/.config/dues
touch ~/.config/dues/key.sh
chmod 600 ~/.config/dues/key.sh
nvim ~/.config/dues/key.sh
```

   In the editor, write the one line `export DUES_KEY=abc123` and save. Then `source ~/.config/dues/key.sh`, and run `./dues.py seal` and `./dues.py check`.
6. Tamper. Open `paid.txt` in nvim and change `Ren 40` to `Ren 4`. Predict what `./dues.py check` prints and what `echo $?` shows. Then predict this: a person without your key seals the changed ledger with a guess, `DUES_KEY=guess ./dues.py seal`. What does your own `./dues.py check` say now? Put `Ren 40` back and seal again.
7. Piece 5, deploy. Predict, then try: `cp dues.py ~/.local/bin/dues`, then `cd /` and `dues check`. Remove the copy, make a link with `ln -s ~/code/dues/dues.py ~/.local/bin/dues`, and try again. Why does the link work?
8. Change one thing. Add an empty line and then `Noa 30` to `paid.txt`, and run `dues seal`. Read the last line of the traceback. Write a sixth test that fails for the same reason, then repair `total`, and run the tests and the tool.

```hint
Piece 1: with no ledger.py function named total, the import in the
test file fails before any test runs. Piece 3: argparse first, then
the key, then the work; hmac.compare_digest(a, b) compares, and
.strip() removes the newline you wrote after the tag. Step 7: where
does Python look for the module ledger? In the folder of the program
file. Which folder is that for a copy, and which for a link? Step 8:
what does "".split() give, and what is its last item?
```

```answer
1. test_ledger.py:

   from ledger import tag, total

   PAID = "Aiko 25\nRen 40\nMio 15\n"


   def test_total_adds_the_last_word_of_each_line():
       assert total(PAID) == 80


   def test_total_of_nothing_is_zero():
       assert total("") == 0


   def test_tag_is_the_same_for_the_same_text_and_key():
       assert tag(PAID, "abc123") == tag(PAID, "abc123")


   def test_tag_changes_with_the_text():
       changed = PAID.replace("25", "20")
       assert tag(PAID, "abc123") != tag(changed, "abc123")


   def test_tag_changes_with_the_key():
       assert tag(PAID, "abc123") != tag(PAID, "abc124")

   uvx pytest -q stops while collecting, with
   ImportError: cannot import name 'total' from 'ledger'
   No test ran. That is the failure you wanted to see first.

2. In ledger.py, above tag:

   def total(text: str) -> int:
       return sum(int(line.split()[-1]) for line in text.splitlines())

3. dues.py:

   #!/usr/bin/env python3
   import argparse
   import hmac
   import os
   import sys
   from pathlib import Path

   from ledger import tag, total

   folder = Path.home() / "code" / "dues"
   paid = folder / "paid.txt"
   tag_file = folder / "paid.tag"

   parser = argparse.ArgumentParser(description="Seal and check.")
   parser.add_argument("command", choices=["seal", "check"])
   args = parser.parse_args()

   key = os.environ.get("DUES_KEY")
   if key is None:
       sys.exit("no key: set DUES_KEY")

   text = paid.read_text()
   amount = total(text)
   now = tag(text, key)

   if args.command == "seal":
       tag_file.write_text(now + "\n")
       print("sealed: paid", amount)
   elif not tag_file.exists():
       sys.exit("never sealed: run dues seal first")
   elif hmac.compare_digest(now, tag_file.read_text().strip()):
       print("unchanged: paid", amount)
   else:
       sys.exit("CHANGED since it was sealed")

4. no key: set DUES_KEY
   1
   sys.exit with a text prints it on stderr and gives exit code 1.

5. sealed: paid 80
   unchanged: paid 80

6. CHANGED since it was sealed
   1
   After the stranger's seal, paid.tag holds a tag made with the key
   "guess". Your check works the tag out with your key, gets other
   digits, and still says CHANGED. Without the key, nobody can make
   the pair of files agree.

7. The copy fails:
   ModuleNotFoundError: No module named 'ledger'
   Python looks for modules in the folder of the program file first.
   For the copy that is ~/.local/bin, where no ledger.py lies. For a
   link, Python follows the link to the real file, so the folder is
   ~/code/dues, and dues check prints unchanged: paid 80 from /.

8. IndexError: list index out of range
   "".split() is an empty list, and it has no last item. The test:

   def test_total_skips_an_empty_line():
       assert total("Aiko 25\n\nRen 40\n") == 65

   It fails with the same IndexError. The repair:

   def total(text: str) -> int:
       lines = [line for line in text.splitlines() if line.strip()]
       return sum(int(line.split()[-1]) for line in lines)

   uvx pytest -q says 6 passed, and dues seal prints
   sealed: paid 110
   Because the total is worked out before the tag is written, a
   ledger that cannot be read was never sealed.
```

## quiz
```quiz
q: A file's SHA-256 hash is stored beside it to detect changes. Why does that not stop someone who can write both files, and what does a keyed tag change?
a: Anyone can work out a plain hash, so the person who changes the file writes the new hash too, and the pair agrees again. A keyed tag is worked out from the text and a secret key together, so without the key the right tag for the changed text cannot be made.
```

```quiz
q: A Python tool imports a module that lies next to it. Copied alone into `~/.local/bin` it fails with ModuleNotFoundError, but a symbolic link there to the original file works. Why?
a: Python searches the folder of the program file first. For the copy that folder is `~/.local/bin`, where the module is not. For a link, Python follows it to the real file, whose folder holds the module.
```

```quiz
q: A function needs a secret key. Why is it better to hand the key to the function as a parameter than to let the function read the environment variable itself?
a: A function with a parameter can be tested with a made-up key on any PC, with nothing set up. One that reads the environment works only where the real key is set, and its tests would need the secret. Only the outermost part of the program should touch the environment.
```

```quiz
q: A tool ends with `sys.exit("no key")` when its key is missing. What does the caller see, on which output, and with which exit code?
a: The text `no key` on stderr, and exit code 1. A string given to `sys.exit` is printed as an error message, and the program counts as failed, so `&&` after it does not run the next command.
```

```quiz
q: A ledger and its keyed tag are both replaced by last month's ledger and last month's tag. Does a check with the right key notice?
a: No. The old pair was sealed with the same key, so the tag fits the text. A tag proves that a key holder sealed this text, not that it is the newest version.
```

```quiz
q: A project folder holds a program, its tests, a data file and that file's keyed tag. The key is in `~/.config`, mode 600. Which of these may be pushed to a shared repository, and why?
a: Everything in the project folder. None of it reveals the key, and the tag cannot be forged without it. The key file stays outside the repository: git would keep it in the history for good and would not even keep its mode.
```

## mistakes
- Writing `ledger.py` in full before any test. You never see the tests fail, so you do not know that they can. Run them once while the function is still missing.
- Typing the real key in front of the command to try the tool. The line goes into `~/.bash_history`. Load the key file with `source`.
- Letting `tag` read `os.environ` itself. The tests then need the real key. Hand the key in as a parameter.
- Copying `dues.py` alone into `~/.local/bin`. The module beside it stays behind. Link the file, or install the project with `uv tool install`.
- Comparing the tag before stripping it. The file ends with a newline, so the strings never match. Use `.strip()` on what you read.

## recap
- A keyed tag is a hash of text and key together: a changed text cannot be given a fitting tag without the key.
- The key rests in one `600` file outside the project and reaches the tool through the environment; the code holds only its name.
- Functions that are handed their values can be tested; only the outer program touches files and the environment.
- A tool that fails says why on stderr and gives an exit code that is not 0.
- A copy of a program leaves its modules behind; a link or an installed project does not.

## next
Next: reading documentation, so that a module such as `hmac` can be learnt from its own pages.
