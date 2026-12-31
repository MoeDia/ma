---
id: bash-variables-quotes
title: Names for values, quotes that keep them whole
part: programming
order: 550
minutes: 22
needs: [bash-first-script]
---
## idea
You have typed commands for months and written one script. A script of any use needs to keep values: a file's name, a folder, a count. You know how bash keeps one. `city=Kyoto` puts a text into a name, with no space on either side of the `=`, and `$city` gives it back. Putting the value where the `$name` stands is an expansion, like the star that becomes file names.

The problem starts when a value holds a space, as file names often do. bash does not hand the value over as it is. After it has replaced a `$name` that stands without quotes, it looks at the result again.

```term word splitting
bash cutting the result of an unquoted expansion into separate words at every space, tab and newline. The command receives several words where you wrote one name.
```

So with `plan="summer plan.txt"`, the command `touch $plan` receives two words and makes two files. And the cutting is not the end: each of those words is then treated as a glob, so a star inside a value is replaced by file names.

Quotes decide how much of this happens.

```term double quotes
inside `"..."` a `$name` is still replaced by its value, but the result is not split and no glob is expanded. The whole quoted text stays one word.
```

```term single quotes
inside `'...'` nothing at all is replaced. Every character, the `$` included, stays as typed.
```

That gives the habit of this lesson: write `"$name"`, in double quotes, every time a variable is used. Then a value arrives as one word, whatever it holds.

Three smaller rules complete the picture. Braces mark where a name ends: `${city}s` is the value followed by an s, while `$citys` is another name. A name that was never set is not an error: it expands to nothing. And a variable set in a script belongs to the bash that runs the script, so your prompt does not have it afterwards.

## example
Make an empty folder to work in, and type these lines:

```bash
mkdir -p ~/code/bash/quotes && cd ~/code/bash/quotes
city="Kyoto"
days=3
echo "$days days in $city"
echo '$days days in $city'
```

```output
3 days in Kyoto
$days days in $city
```

Double quotes let both values in. Single quotes kept the line as typed. Now a value with a space. Predict how many files `touch` makes:

```bash
plan="summer plan.txt"
touch $plan
ls -1
```

```output
plan.txt
summer
```

Two files, and neither has the name you meant. `echo` would not have shown the fault, as it prints its words with a space between them either way. `printf '[%s]\n'` prints each word it receives on a line of its own, in brackets, and so shows what a command really gets:

```bash
printf '[%s]\n' $plan "$plan" '$plan'
```

```output
[summer]
[plan.txt]
[summer plan.txt]
[$plan]
```

Unquoted, the value arrived as two words. In double quotes it arrived as one. In single quotes it was never replaced.

Now the case that surprises. A value with a star in it:

```bash
sum="2 * 3"
echo $sum
echo "$sum"
```

```output
2 plan.txt summer 3
2 * 3
```

The first `echo` printed your files. The value was replaced, then cut into `2`, `*` and `3`, and the lone `*` was then expanded as a glob. A value can change the meaning of a command when it stands without quotes. Remove the two stray files with `rm plan.txt summer`.

## deeper
You saw the order in which bash treats a line in the lesson on globs. Word splitting has its place in it, between the `$` and the globs:

```picture
 you type        touch $plan              touch "$plan"

 1 cut the line  touch | $plan            touch | "$plan"
 2 replace $     touch | summer plan.txt  touch | summer plan.txt
 3 split         touch | summer | plan.txt   quoted: not split
 4 globs         a * or ? in an unquoted word is expanded here
 5 start         touch gets 2 names       touch gets 1 name
```

Step 1 looks only at what you typed. The space inside the value does not exist yet, so `$plan` is one word there. The value comes in at step 2, and step 3 cuts again. Quotes are instructions for steps 3 and 4. They are used up on the way: `touch` never sees a quote. It receives finished words, as your Python programs did in `sys.argv`.

Why does bash split at all? Sometimes a value is meant as several words, such as a set of options: with `opts="-l -a"`, the unquoted `ls $opts` hands over two options. That is the rare case, and it is the reason the common case needs quotes.

One place needs no quotes: the right side of an assignment. `copy=$plan` is not split, since an assignment takes one value by its nature. The quotes in `copy="$plan"` do no harm.

`name = "Nara"` with spaces fails for a reason you can now give. Step 1 cuts the line at the spaces, and the first word of a line is the command. bash looks for a program named `name`.

The empty expansion of an unset name is the dangerous one. With the name mistyped, `ls "$fodler"/*` becomes `ls /*` and lists the top of the whole file tree, without a word of warning. A command that removes files would aim at the same place. A later lesson shows the setting that turns an unset name into an error.

Last, the tie to the environment. A variable lives in one bash process. A child receives it only if it was exported, and a parent never receives anything. A script is a child of your prompt, which is why its variables are gone when it ends.

## exercise
Work in `~/code/bash/quotes`. Predict each result before you press Enter.

1. With `city="Kyoto"` set, what do `echo "Two $citys"` and `echo "Two ${city}s"` print?
2. Write `plan.sh` with five lines: the shebang; `city` set to Kyoto; `file` set to the city followed by ` trip.txt`, so that the value is `Kyoto trip.txt`; a `touch` that makes one file of that name; and an `echo` that prints `made Kyoto trip.txt`. Give it the x bit, run it, and look with `ls -1`.
3. At the prompt, type `echo "[$file]"`. What is between the brackets, and why?
4. Change one thing: take the quotes away from the `touch` line in the script, remove the file with `rm "Kyoto trip.txt"`, and run the script again. Which files does `ls -1` show? Put the quotes back and remove the stray files.
5. Find the bug. Someone wrote `city = "Nara"` in a script, and bash said `city: command not found`. Explain the message, and say what `city= "Nara"` would do.

```hint
In step 1, ask where each name ends: a letter after the name is
part of the name unless braces say otherwise. In step 3, ask which
bash process set the variable. In step 5, cut the line at its spaces
as bash does, and ask which word is the command.
```

```answer
1. echo "Two $citys"      Two
   echo "Two ${city}s"    Two Kyotos
   citys is another name, never set, so it expands to nothing and
   bash says nothing about it.

2. plan.sh:

   #!/usr/bin/env bash
   city="Kyoto"
   file="$city trip.txt"
   touch "$file"
   echo "made $file"

   chmod +x plan.sh
   ./plan.sh

   made Kyoto trip.txt

   ls -1 shows 'Kyoto trip.txt' among the names. The quotes around
   it are drawn by ls, to show that the space is part of one name.

3. [] with nothing in it. The script ran in a child bash. Its
   variables ended with it, and your prompt never had a file.

4. The script still prints made Kyoto trip.txt, because the echo
   only prints the value. ls -1 shows two new files, Kyoto and
   trip.txt: the unquoted value was split at its space.

   rm Kyoto trip.txt

5. bash cut the line into three words: city, = and Nara. The first
   word is the command, and no program is named city.
   city= "Nara" is cut into two words. The first sets city to
   nothing for one command, as TZ=UTC date did, and the command is
   Nara: bash answers Nara: command not found.
```

## quiz
```quiz
q: In bash, `plan="summer plan.txt"` is set. How many files does `touch $plan` make, how many does `touch "$plan"` make, and why?
a: Two and one. Without quotes, bash replaces `$plan` and then splits the result at the space, so `touch` receives the words `summer` and `plan.txt`. In double quotes the value is not split and arrives as one word.
```

```quiz
q: In bash, what is the difference between `echo "$city"` and `echo '$city'`?
a: Double quotes still replace `$city` with its value. Single quotes replace nothing, so the second prints the five characters `$city`.
```

```quiz
q: In a folder with files, a bash variable holds the text `2 * 3`. Why does `echo $sum` print file names?
a: The unquoted value is split into the words `2`, `*` and `3`, and each word is then treated as a glob. The lone `*` matches every file name. `echo "$sum"` keeps the value as one word and expands no glob.
```

```quiz
q: A bash script is meant to list one folder with `ls "$fodler"/*`, but the variable's name is mistyped. What does the line list, and why is there no error message about the name?
a: The top of the whole file tree: the line becomes `ls /*`. An unset name expands to nothing without any error, because bash treats an unknown name as an empty value unless it is told to treat it as an error.
```

```quiz
q: A bash script sets `file="notes.txt"`. After the script has run, `echo "$file"` at the prompt prints an empty line. Why?
a: The script was run by a new bash process, a child of the prompt's shell. Its variables lived in that process and ended with it. Nothing travels from a child back to its parent.
```

```quiz
q: Why does bash answer `city: command not found` to the line `city = "Nara"`?
a: bash first cuts the line into words at the spaces, and the first word of a line is the command. With spaces around the `=`, the first word is `city`, and no such program exists. An assignment has no spaces: `city="Nara"`.
```

## mistakes
- A variable used without quotes. A space in the value splits it into several words, and a star in it becomes file names. Write `"$name"` every time.
- Single quotes around a variable. `'$city'` stays the text `$city`. Use double quotes when the value is wanted.
- Spaces around the `=`. bash takes the name for a command and says "command not found". Write `name="value"`.
- A letter straight after a name, as in `"$citys"`. bash reads a longer name, which is empty. Write `"${city}s"`.
- Checking a value with `echo $name`. The unquoted echo hides double spaces and expands stars. Use `printf '[%s]\n' "$name"` to see the value as it is.

## recap
- An unquoted `$name` is replaced, then split into words at spaces, then each word is expanded as a glob.
- Double quotes keep the value in one word and still replace `$name`; single quotes replace nothing.
- The habit: `"$name"`, in double quotes, wherever a variable is used.
- An unset name is an empty text, not an error, and `${name}` marks where a name ends.
- A variable lives in the bash that set it: a script's variables end with the script.

## next
Next: every command answers with a number, its exit code, and a script can act on that answer.
