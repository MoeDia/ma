---
id: paths-in-code
title: Paths, now inside a program
part: programming
order: 340
minutes: 24
needs: [files-writing]
---
## idea
So far a file's place was a string: `open("books.txt")`. A string works, and it is a poor tool for the job. To put a folder and a file name together you must mind the slash yourself. To get the name without its ending you cut the string by hand. And one fault from the lesson on reading is still open: a relative name starts from the folder the program was run from, so the same program finds its file from one folder and not from another.

Python has a kind of value made for paths. It comes with the line `from pathlib import Path`.

```term Path
a value that stands for a path. It joins with /, knows its own parts, and can ask the system about the file or folder it names.
```

`Path("data") / "list.txt"` is the path `data/list.txt`. After a Path, the sign `/` does not divide: it means "inside". A Path knows its parts without any cutting. `p.name` is the last part, `list.txt`. `p.parent` is everything before it, as a Path. `p.stem` is the name without its ending.

```term suffix
the ending of a file's name, from its last dot: .txt in list.txt. A Path gives it as p.suffix.
```

A Path is a description, not the thing. Making one or joining two touches nothing on the disk, and the file need not be there. Only some methods go and ask: `p.exists()`, `p.is_file()` and `p.is_dir()` answer `True` or `False`. `p.mkdir()` makes the folder. `p.read_text()` gives the file's content as one string, and `p.write_text(text)` replaces its content.

To end the trouble with the working folder, a program needs a starting point that does not move. There are two. `Path.home()` is your home folder, from anywhere.

```term __file__
a name Python makes in every program it runs from a file: the full path of that file, as a string. Path(__file__).parent is the folder the program is in.
```

A path built from either of these names the same place whichever folder the program is run from. `Path.cwd()` is the third starting point, the working folder itself, and it is what a relative path uses.

## example
A path taken apart. In `~/code/python`, write `parts.py`. No folder `books` is there, and none is needed. Guess the last line:

```python
from pathlib import Path

p = Path("books") / "read.txt"
print(p)
print(p.name)
print(p.stem)
print(p.suffix)
print(p.parent)
print(p.exists())
```

```bash
python3 parts.py
```

```output
books/read.txt
read.txt
read
.txt
books
False
```

The first five lines were worked out from the text of the path alone. Only `exists()` asked the system, and the answer was no. The path was a good value all the same.

Now the three starting points. Write `here.py`:

```python
from pathlib import Path

print(Path.cwd())
print(Path(__file__).parent)
print(Path.home())
```

Run it where it is, and then from another folder. Guess which lines change:

```bash
python3 here.py
cd /usr
python3 ~/code/python/here.py
cd ~/code/python
```

```output
/home/you/code/python
/home/you/code/python
/home/you
/usr
/home/you/code/python
/home/you
```

Your home shows your own name. In the second run only the first line changed. The working folder followed you to `/usr`. The folder of the program's file and your home stayed where they are, so a path built from them stays right.

## deeper
A Path's work falls in two halves, and it helps to know on which side a line stands:

```picture
 worked out from the text alone        asks the kernel
 ------------------------------        ----------------------------
 Path("data") / "list.txt"             p.exists()  p.is_file()
 p.name   p.stem   p.suffix            p.is_dir()  p.mkdir()
 p.parent                              p.read_text()  p.write_text(s)
                                       p.iterdir()  p.glob("*.txt")
 never fails, whatever is on           p.resolve()
 the disk                              can fail: FileNotFoundError,
                                       PermissionError, ...
```

A relative Path holds only what you wrote. `Path("data")` does not remember the folder it was made in. The working folder is put in front at the moment the kernel is asked, as with any relative path since the lesson on files and paths. `p.resolve()` shows the full path the kernel would use now.

The `/` works because Python lets each kind of value say what a sign means for it. `+` adds two numbers and joins two strings, and `/` joins when a Path stands on one side. Two plain strings will not do: `"data" / "list.txt"` stops with a TypeError. Joining also follows the rule you know from `cd`: a part that starts with `/` starts again from the root, so `Path("data") / "/etc"` is `/etc`.

The `~` for home is something the shell fills in before a program starts. Python does not. `Path("~/code")` names a folder that is really called `~`, and `exists()` says `False`. Write `Path.home() / "code"`.

`read_text` and `write_text` are the last two lessons in one call each: open, read or write everything, close. `write_text` replaces the file as mode `"w"` does. For a file to be read line by line, a Path opens as usual: `with p.open() as f:`, and `open(p)` accepts a Path too.

Three more askers are worth knowing. `p.mkdir(parents=True, exist_ok=True)` makes the missing folders above as well, and stays quiet when the folder is there. `folder.iterdir()` gives a Path for each thing in a folder. `folder.glob("*.txt")` gives those that fit a pattern of the kind the shell uses. Here Python does the matching, and the order is not promised, so wrap it in `sorted()`.

## exercise
Work in `~/code/python`.

1. Predict first: for `p = Path("notes") / "japan" / "kanji.md"`, what are `p.name`, `p.suffix` and `p.parent`? Does it matter that no such folder is there?
2. Write `paths.py`. Make `p`, the path `list.txt` inside a folder `data`. Print its name, its suffix and its parent. Make the folder `data`, quietly if it is there. Write `hi` into the file. Print whether it exists and what it holds. Run it twice.
3. Predict: you type `cd /` and run `python3 ~/code/python/paths.py`. Where does it try to make `data`, and what is the last line on the screen? Try it.
4. Change one thing so that the program works from any folder: build `p` from the folder the program is in. Run it from `/` again, then `cd ~/code/python`. Which printed line is different now?
5. Write `texts.py`: for every `.txt` file in the program's own folder, in sorted order, print its name and its size in bytes. `p.stat().st_size` gives the size.

```hint
p.parent.mkdir(exist_ok=True) makes the folder and stays quiet if it
is there. The folder of the program is Path(__file__).parent, and
more parts are joined to it with /. For step 5: here.glob("*.txt")
inside sorted(...), in a for loop.
```

```answer
1. kanji.md, .md and notes/japan. It does not matter: these are
   worked out from the text of the path, and the disk is not asked.

2. paths.py:

   from pathlib import Path

   p = Path("data") / "list.txt"
   print(p.name)
   print(p.suffix)
   print(p.parent)
   p.parent.mkdir(exist_ok=True)
   p.write_text("hi")
   print(p.exists())
   print(p.read_text())

   list.txt
   .txt
   data
   True
   hi

   The second run prints the same: exist_ok=True keeps mkdir quiet,
   and write_text replaces the file.

3. It prints the first three lines, then tries to make /data,
   because the relative path starts from the working folder, /.
   Only root may write there, so the last line is
   PermissionError: [Errno 13] Permission denied: 'data'

4. The line that makes p becomes

   p = Path(__file__).parent / "data" / "list.txt"

   Now it works from /. The third line is different: the parent is
   the full path /home/you/code/python/data, not the bare data.

5. texts.py:

   from pathlib import Path

   here = Path(__file__).parent
   for p in sorted(here.glob("*.txt")):
       print(p.name, p.stat().st_size)

   The list depends on the files you have made so far. It includes
   lines such as

   books.txt 31
   notes.txt 14
```

## quiz
```quiz
q: In Python, what does `Path("a") / "b.txt"` make, and does a file have to be there for the line to work?
a: The path a/b.txt, as a Path value. Nothing has to be there: joining is worked out from the text alone and does not touch the disk. Only methods such as `exists()` or `read_text()` ask the system.
```

```quiz
q: A Python program opens `Path("data") / "list.txt"`. It works when run in its own folder and fails when run from another. Why, and what is the cure?
a: The path is relative, so it starts from the working folder, which is wherever the program was run from. Build the path from a fixed starting point: `Path(__file__).parent`, the folder of the program's file, or `Path.home()`.
```

```quiz
q: For the Python path `Path("trip") / "day1" / "plan.md"`, what do `.name`, `.stem`, `.suffix` and `.parent` give?
a: `plan.md`, `plan`, `.md` and `trip/day1`. The name is the last part, the stem is the name without its ending, the suffix is the ending from the last dot, and the parent is everything before the last part.
```

```quiz
q: In Python, `Path("~/notes.txt").exists()` is False though the file is in your home. Why?
a: The `~` is turned into the home folder by the shell, and only on a command line. Python takes it as a folder really named `~` under the working folder. Use `Path.home() / "notes.txt"`.
```

```quiz
q: In Python, why does `"data" / "list.txt"` stop with a TypeError when `Path("data") / "list.txt"` works?
a: What `/` does is decided by the kind of value beside it. For two strings it has no meaning. A Path says that `/` joins, so one side must be a Path.
```

```quiz
q: A Python program calls `Path("out").mkdir()` every time it runs. What happens on the second run, and how is it written so that both runs work?
a: The second run stops with FileExistsError, because the folder is there. `Path("out").mkdir(exist_ok=True)` makes it when missing and stays quiet otherwise.
```

## mistakes
- Joining path strings with `+`. `"data" + "list.txt"` gives `datalist.txt`, with no slash. Use `Path("data") / "list.txt"`.
- Thinking `Path("x")` makes `x`. Nothing is on the disk until `mkdir`, `write_text` or an `open` for writing.
- Calling `mkdir` without `exist_ok=True` in a program that runs more than once. The second run stops with FileExistsError.
- Writing `~` inside a path string. Python does not fill it in. Use `Path.home()`.
- Using a relative path in a program that is run from elsewhere. It starts where you are, not where the program is. Build it from `Path(__file__).parent` or `Path.home()`.

## recap
- A Path is a value for a path: `/` joins, and `.name`, `.stem`, `.suffix` and `.parent` give its parts.
- Making and joining Paths never touches the disk; `exists`, `mkdir`, `read_text`, `write_text` and `glob` ask the system.
- A relative path starts from the working folder at the moment it is used.
- `Path(__file__).parent` and `Path.home()` are starting points that do not move.

## next
Next: your own code in more than one file, and what the `import` line at the top of these programs really does.
