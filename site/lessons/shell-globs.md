---
id: shell-globs
title: Stars and braces: the shell writes the names
part: system
order: 282
minutes: 24
needs: [zoxide-eza-bat]
---
## idea
Commands take file names as words: `cp plan.txt japan`, `rm draft.txt`. Real jobs concern many files at once: move every text file, list all the pictures of March, make a folder for each of five days. Typing each name is slow, and one forgotten name is a mistake nobody notices. The problem is to say "all the names like this" in a few signs.

bash solves it before any program runs. You know that it cuts your line into words and looks up the first one. Between those two steps it rewrites certain words.

```term expansion
bash replacing a word of your line with other words before the command starts. The program receives only the result.
```

```term glob
a word that holds `*`, `?` or `[ ]`. bash replaces it with the names in the folder that fit it, in alphabetical order.
```

The signs of a glob:

- `*` fits any run of characters, also none.
- `?` fits exactly one character.
- `[abc]` fits one character out of those listed, `[a-z]` one out of a range, and `[!abc]` one that is not listed.

Two rules surround them. A name that starts with a dot is fitted only by a glob that starts with a dot itself, so hidden files stay out of `*`. And a glob that fits no name at all is left as it is: the program receives the word with its star.

```term brace expansion
a word with `{a,b,c}` or `{1..5}` in it. bash writes the word once for each piece between the braces. It does not look at the folder: the names need not exist.
```

You have met one expansion already: `~` becomes the path of your home.

Quotes switch all of this off. Inside `"..."` or `'...'` a star, a question mark, a brace and a `~` are plain characters.

`echo` is the tool for seeing an expansion, because it does nothing but print the words it was given. Put `echo` in front of any command, and you see what that command would receive.

## example
Make a few empty files and let `echo` show what bash writes. `touch` makes an empty file for every name that does not exist yet.

```bash
mkdir -p ~/globs
cd ~/globs
touch day1.txt day2.txt day3.txt week1.txt plan.md .secret.txt
echo *
echo *.txt
echo day?.txt
echo *1.txt
echo day[!1].txt
echo .*
echo "*.txt"
```

```output
day1.txt day2.txt day3.txt plan.md week1.txt
day1.txt day2.txt day3.txt week1.txt
day1.txt day2.txt day3.txt
day1.txt week1.txt
day2.txt day3.txt
.secret.txt
*.txt
```

`echo` never saw a star, except in the last line. bash looked into the folder each time and handed over the names that fit. `*` alone left out `.secret.txt`; `.*` asked for it. The quoted star stayed a star.

Braces look similar and work differently. Predict the first line of this output:

```bash
echo day{1,2,9}.txt
echo {1..5}
mkdir -p trip/{food,maps,photos}
echo trip/*
```

```output
day1.txt day2.txt day9.txt
1 2 3 4 5
trip/food trip/maps trip/photos
```

There is no `day9.txt`. Braces only write words, which is what makes them useful for names that do not exist yet, such as the three folders `mkdir` then received.

Now the case that surprises: a glob that fits nothing.

```bash
echo *.pdf
ls *.pdf
```

```output
*.pdf
"*.pdf": No such file or directory (os error 2)
```

No name ends in `.pdf`, so bash left the word alone. `ls` received the five characters `*.pdf`, took them for a file's name and found no such file. The star in the error message is the proof that the program got it unchanged.

## deeper
The order in which bash treats a line:

```picture
 you type      ls -l day{1,2}.txt ~/globs/*.md

 1 alias       eza --group-directories-first -l day{1,2}.txt ...
 2 braces      ... day1.txt day2.txt ~/globs/*.md
 3 ~ and $     ... day1.txt day2.txt /home/you/globs/*.md
 4 globs       ... day1.txt day2.txt /home/you/globs/plan.md
 5 start       eza receives the finished words, and no sign of
               what you typed
```

Step 5 is the heart of it. No program contains code for stars. `cp`, `rm`, `wc` and any script you write get them for nothing, and all in the same way, because the work was done before they started. The other side of that: a program cannot know that you typed a star. `rm *` receives a plain list of names and removes them. It cannot ask "all of them?", since it never saw the word "all".

A star stops at `/`. `*.txt` fits names in the working folder only; `*/*.txt` fits one level down. And the words arrive in alphabetical order, whatever order the folder keeps them in.

The same rule explains a trap. `mv *.txt` with the destination forgotten is not refused as incomplete. bash writes out the names, and `mv` takes the last name as the place to move to. With two files that fit, the first is moved over the second, and the second is gone.

It also explains why the search tools of two lessons back often need quotes. `fd` and `rg` have a pattern language of their own, in which a star means something else. With `-g`, `fd` reads its pattern as a glob: `fd -g '*.txt'`. The quotes keep bash from expanding the star first. Without them, bash would replace `*.txt` with the names in your folder, and `fd` would get those in place of a pattern.

One limit: the finished words must fit in the space the kernel allows for a new process, about two million bytes on this PC. A glob that fits hundreds of thousands of names fails with `Argument list too long`.

## exercise
Work in `~/globs`, with the files and folders of the example. Predict every result before you press `Enter`.

1. What do `echo *1*`, `echo day[23].*` and `echo ?????.txt` print?
2. Move the three `day` files into `trip/maps` with one command. Put `echo` in front first, read what `mv` would receive, then run it without `echo`.
3. What do `echo *.txt` and `echo */*/*.txt` print now?
4. Make a spare copy of `plan.md` named `plan.md.bak` with one `cp` and one pair of braces. Check the words with `echo` first.
5. Change one thing: compare `wc -c *.md` with `wc -c "*.md"`. What does each print, and who speaks?

```hint
Count the characters for each ?. In step 4, a brace piece may be empty: {,.bak} stands for "nothing" and for ".bak". In step 5, ask what wc receives in each case.
```

```answer
1. echo *1*          day1.txt week1.txt    a 1 anywhere in the name
   echo day[23].*    day2.txt day3.txt
   echo ?????.txt    week1.txt             exactly five, then .txt

2. echo mv day?.txt trip/maps
   mv day1.txt day2.txt day3.txt trip/maps
   mv day?.txt trip/maps

3. echo *.txt        week1.txt             the others have left
   echo */*/*.txt    trip/maps/day1.txt trip/maps/day2.txt
                     trip/maps/day3.txt
   Each star stays inside one folder, so two levels need two stars.

4. echo cp plan.md{,.bak}
   cp plan.md plan.md.bak
   cp plan.md{,.bak}

5. wc -c *.md        0 plan.md      bash wrote the name; the file is
                                    empty, so it holds 0 bytes
   wc -c "*.md"      wc: '*.md': No such file or directory
   The quotes kept the star, and wc looked for a file with that name.
```

## quiz
```quiz
q: In bash you run `cp *.txt backup`. Which program replaces `*.txt` with file names, the shell or `cp`? How can you see the result before running the command?
a: The shell. bash rewrites the word into the list of names that fit before `cp` starts, so `cp` receives plain names. Put `echo` in front: `echo cp *.txt backup` prints the words `cp` would get.
```

```quiz
q: In a folder with no PDF files, `ls *.pdf` answers with an error that names the file `*.pdf`. Why does the star appear in the message?
a: A glob that fits no name is left unchanged by bash. `ls` received the literal word `*.pdf`, treated it as a file name and reported that no such file exists.
```

```quiz
q: In bash, `echo day{1,2,9}.txt` prints `day9.txt` although no such file exists, while `echo day?.txt` never prints a name that does not exist. What is the difference?
a: Braces only write words: one for each piece between them, without looking at the folder. A glob such as `?` is matched against the names really in the folder, so it can produce only names that exist.
```

```quiz
q: A folder holds the files `a.txt` and `.env`. You run `rm *` in it. Which files are removed, and why?
a: Only `a.txt`. A name that starts with a dot is fitted only by a glob that itself starts with a dot, so `*` does not produce `.env`.
```

```quiz
q: A folder holds exactly two text files, `a.txt` and `b.txt`. Someone types `mv *.txt` and forgets the destination. What happens?
a: bash writes the line out as `mv a.txt b.txt`. `mv` moves `a.txt` onto the name `b.txt`, and the old `b.txt` is lost. The program cannot know a destination was meant: it sees only the finished words.
```

```quiz
q: Why does `fd -g '*.txt'` need its quotes?
a: Without quotes bash would expand `*.txt` first, replacing it with the matching names in the working folder, and `fd` would receive those names. The quotes pass the star through unchanged, so `fd` can use it as its own pattern.
```

## mistakes
- A stray space, as in `rm * .txt`. That is two words: `*`, which is every file, and `.txt`. Read the line again, and put `echo` in front of any `rm` that holds a star.
- Forgetting the destination of `mv` or `cp` after a glob. The last name that fits is taken as the destination. Preview with `echo`.
- Expecting `*` to include hidden files. It skips names that start with a dot. Name them with `.*`.
- Quoting a glob you wanted expanded. `ls "*.txt"` looks for one file with a star in its name. Quote only when the star is meant for the program.
- Expecting braces to find files. `{1,2,9}` writes three words whether the files exist or not. Use `[129]` to ask the folder.

## recap
- bash rewrites globs and braces into plain words before the program starts; the program never sees the signs.
- `*` fits any run of characters, `?` exactly one, `[ ]` one out of a set; none of them fits a leading dot.
- A glob that fits nothing is handed over unchanged, which is why errors can name a star.
- Braces write words without looking at the folder; globs produce only names that exist.
- Quotes switch expansion off, and `echo` in front of a command shows what it would receive.

## next
Next: what Void is, and where its files live in the tree whose names you can now gather with a star.
