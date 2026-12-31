---
id: deployment-basics
title: A program that runs from anywhere
part: programming
order: 500
minutes: 24
needs: [tests-pytest, paths-in-code]
---
## idea
Until now you started every Python program the same way: you stood in its folder and typed `python3 hello.py`. That line hides three favours you did the program. You named the program that reads it. You said where the file is. And you stood in the folder where its other files are. The problem of this lesson is to take all three favours away, so that the program still runs when something else starts it, from some other folder.

```term deploy
to put a program where it does its real work, started by its name alone: from any folder, by a key, by another program.
```

Whoever starts a program needs three questions answered, and a deployed program answers them itself.

What reads this file? You met the answer with your first bash script: a first line `#!` and the execute bit. The kernel does not care that the file is Python. It reads the first line, starts the program named there, and hands it the file's path. For Python the line is `#!/usr/bin/env python3`.

Where is the file? A name with no slash is searched for in the folders of `PATH`, from left to right. On this PC the first folder is `~/.local/bin`, in your home, so a runnable file placed there is a command.

What does the program lean on? Three things, and each can be missing in the new place: the working folder, which is where the starter stands; the environment, which is a copy of the starter's; and the packages it imports, which Python finds along `sys.path`.

For the last one there is a tool. `uv tool install` gives a program a private set of packages and puts its command in `~/.local/bin`.

```term virtual environment
a folder with its own Python packages and a link to Python. A program started through that link sees those packages and not the ones other programs installed.
```

## example
Open a terminal with `Super+Enter`. Make a folder and a two-line program, and try to start it by its path:

```bash
mkdir -p ~/code/deploy && cd ~/code/deploy
printf '#!/usr/bin/env python3\nprint("hello from anywhere")\n' > hello.py
./hello.py
chmod +x hello.py
./hello.py
```

```output
bash: ./hello.py: Permission denied
hello from anywhere
```

The kernel refused a file without the `x` bit, as it did with your bash script. After `chmod +x` it read the first line and started `/usr/bin/env python3 ./hello.py`.

Now take the second favour away. Go to the top folder, run the file by its full path, then copy it into `~/.local/bin` under a plain name:

```bash
cd /
~/code/deploy/hello.py
cp ~/code/deploy/hello.py ~/.local/bin/hello
hello
command -v hello
```

```output
hello from anywhere
hello from anywhere
/home/you/.local/bin/hello
```

`hello` has no slash, so bash searched `PATH` and found the copy in the first folder. A command needs no `.py` ending: the first line says what reads it, not the name.

Now the case that surprises. Go back to `~/code/deploy` and save this as `where.py`. It prints the three things a program could lean on:

```python
#!/usr/bin/env python3
import sys
from pathlib import Path

print("python:", sys.executable)
print("folder:", Path.cwd())
print("file:  ", Path(__file__))
```

Predict which lines change, then run it from two folders, the second time as a copy:

```bash
cd ~/code/deploy
chmod +x where.py
./where.py
cp where.py ~/.local/bin/where
cd /
where
```

```output
python: /usr/bin/python3
folder: /home/you/code/deploy
file:   /home/you/code/deploy/where.py
python: /usr/bin/python3
folder: /
file:   /home/you/.local/bin/where
```

Two of the three moved. The working folder is where you stood. `__file__` is where the copy lies, which is no longer the folder of your project. A program that reads `Path(__file__).parent / "notes.txt"` works in its project and fails as a copy in `~/.local/bin`. Data that a deployed program needs gets a fixed home, built from `Path.home()`.

## deeper
What does `uv tool install` build? In the exercise you install a small project named `greet`. Afterwards three things exist:

```picture
 you type: greet

 ~/.local/bin/greet            a symbolic link, found along PATH
      |
      v
 ~/.local/share/uv/tools/greet/
      bin/greet                a small Python file; its first line:
        |                      #!/home/you/.local/share/uv/tools/
        |                         greet/bin/python
        v
      bin/python               a link to /usr/bin/python3
      lib/python3.14/
        site-packages/greet    the program's own packages
```

There is no new mechanism in it. The link in `~/.local/bin` is the kind you made with `ln -s`. The small file starts with a shebang, as every script does. The one new idea is which Python that shebang names. Python looks at the path it was started through. When a file named `pyvenv.cfg` lies one folder above, it takes that folder's `site-packages` as the last entry of `sys.path`, in place of the system's. So `greet` can import its packages, and a plain `python3` cannot see them. Two tools can then need two versions of one package and never meet.

The two kinds of shebang behave differently. `#!/usr/bin/env python3` asks `env` to search `PATH` at the moment of starting, so the answer depends on the starter's environment:

```bash
PATH=/nowhere ~/code/deploy/hello.py
```

```output
/usr/bin/env: ‘python3’: No such file or directory
```

The shebang of an installed tool is a full path. It needs no search and cannot find the wrong Python, but it stops working if that folder is moved.

Your shell is not the only starter. Sway starts the scripts behind your keys, and its settings name each one by its full path in `~/.local/bin`, so no search is involved. Whatever starts a program hands it a copy of its own environment and its own working folder. That is the rule from the lesson on the environment, seen from the program's side.

## exercise
1. Predict first: which file does the kernel start for a first line `#!/usr/bin/env python3`, and which file does `env` start in turn? Check the second with `command -v python3`.
2. Make a real command. In `~/code/deploy`, run `uv init --package greet`, then `eza --tree greet`. Read `greet/pyproject.toml` and find the line that names the command. Then:

```bash
cd greet
uv run greet
uv tool install .
cd ~
greet
```

3. Predict, then look: what is the first line of the file behind `greet`? Use `head -n 1 ~/.local/bin/greet`. Then, still in your home folder, try `python3 -c 'import greet'`. Why does it fail?
4. Remove both commands again: `uv tool uninstall greet` and `rm ~/.local/bin/hello ~/.local/bin/where`.
5. Change one thing. In `~/code/deploy`, make `notes.txt` with `echo "buy tea" > notes.txt`. Write `notes.py`: a shebang, then a program that prints the text of the `notes.txt` next to it, found with `Path(__file__).parent`. Run it from `/` by its full path. Then copy it to `~/.local/bin/notes` and predict what `notes` says. Change the program so that the copy works too, and remove the copy at the end.

```hint
For step 3, look at the picture: the file behind greet is a script
with a shebang, and that shebang names a Python inside the tool's own
folder. Which site-packages does the plain python3 search?
For step 5, print Path(__file__) from the copy, or remember what
where.py showed. Which starting point does not move when the file is
copied?
```

```answer
1. The kernel starts /usr/bin/env, with python3 and the file's path
   as its words. env searches PATH for python3 and starts the first
   one: command -v python3 prints /usr/bin/python3.

2. eza --tree greet shows pyproject.toml, README.md and
   src/greet/__init__.py. In pyproject.toml, under [project.scripts]:

   greet = "greet:main"

   The command greet runs the function main of the module greet.
   uv run greet prints, after a few lines about building:

   Hello from greet!

   uv tool install . ends with: Installed 1 executable: greet
   From your home, greet prints Hello from greet! again.

3. #!/home/you/.local/share/uv/tools/greet/bin/python
   The tool's own Python, not /usr/bin/env python3.

   python3 -c 'import greet' ends with
   ModuleNotFoundError: No module named 'greet'
   The package lies in the tool's site-packages. The system's Python
   does not have that folder in sys.path.

5. notes.py, first version:

   #!/usr/bin/env python3
   from pathlib import Path

   here = Path(__file__).parent
   print((here / "notes.txt").read_text(), end="")

   chmod +x notes.py
   cd /
   ~/code/deploy/notes.py          prints buy tea
   cp ~/code/deploy/notes.py ~/.local/bin/notes
   notes

   FileNotFoundError: [Errno 2] No such file or directory:
   '/home/you/.local/bin/notes.txt'

   __file__ is the path of the copy, so its parent is ~/.local/bin,
   and no notes.txt is there. A path from the home folder does not
   move with the file:

   notes = Path.home() / "code" / "deploy" / "notes.txt"
   print(notes.read_text(), end="")

   Copy it again and notes prints buy tea from any folder.
   rm ~/.local/bin/notes
```

## quiz
```quiz
q: A Python file starts with `#!/usr/bin/env python3` and has the execute bit. You type `./tool.py`. Which programs are started, in order, and by whom?
a: The kernel reads the first line and starts `/usr/bin/env` with the words `python3` and `./tool.py`. `env` searches PATH for `python3` and starts it, and that Python reads the file.
```

```quiz
q: A Python program reads its data file with `Path(__file__).parent / "data.txt"`. It works in its project folder. You copy the program alone into `~/.local/bin` and it fails. Why?
a: `__file__` is the path of the file that is running, and that is now the copy. Its parent is `~/.local/bin`, where no `data.txt` lies. Build the path from a place that does not move with the file, such as `Path.home()`.
```

```quiz
q: On this PC you put a runnable file named `tidy` into `~/.local/bin`. Why can you now type `tidy` in any folder?
a: A name without a slash is searched for in the folders of PATH, and `~/.local/bin` is the first of them here. The folder you stand in plays no part in the search.
```

```quiz
q: A command installed with `uv tool install` imports a package. A plain `python3 -c 'import thatpackage'` fails. Why can the command import it and the plain Python cannot?
a: The command's first line names a Python inside the tool's own folder, a virtual environment. That Python adds the folder's own `site-packages` to `sys.path`. The system's Python never searches that folder.
```

```quiz
q: A script with the first line `#!/usr/bin/env python3` runs from your terminal but fails with "env: 'python3': No such file or directory" when another program starts it. What differs?
a: The PATH. `env` searches the PATH of whoever started the script, and that starter's environment has no folder with `python3` in it. A shebang with the full path to Python needs no search.
```

```quiz
q: Why does a command in `~/.local/bin` need no `.py` at the end of its name?
a: The kernel does not look at the name. It reads the first line of the file, `#!` and a program, and starts that program with the file's path. The ending is only a habit for people and editors.
```

## mistakes
- Forgetting `chmod +x`. The kernel refuses with "Permission denied", whatever the first line says. Give the bit once; `cp` keeps it.
- Opening a data file by a relative path in a program meant to run from anywhere. The path starts in the working folder of whoever starts it. Build it from `Path.home()`.
- Trusting `Path(__file__).parent` after copying the file into `~/.local/bin`. The copy's folder is `~/.local/bin`. Keep the data under a fixed path, or install the whole project with `uv tool install`.
- Installing packages for one command into the system's Python. Every other program then sees them, and two commands cannot have different versions. `uv tool install` gives each command its own.
- Naming a command like one that exists, such as `test` or `ls`. An alias, a function or a builtin of that name wins before PATH is searched. Ask `type NAME` before you choose.

## recap
- A deployed program answers three questions itself: what reads it (shebang and `x` bit), where it is (a folder of PATH), and what it leans on.
- The working folder and the environment belong to whoever starts the program; `__file__` belongs to the file, and moves when the file is copied.
- `~/.local/bin` is the first folder of PATH on this PC, so a runnable file there is a command.
- `uv tool install` builds a virtual environment and a small script whose shebang names that environment's Python; that is how a command carries its packages.

## next
Next: a program that needs a secret, such as a key, and where the secret lives, since the code is copied everywhere.
