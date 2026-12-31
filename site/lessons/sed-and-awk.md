---
id: sed-and-awk
title: Change lines with sed, pick columns with awk
part: programming
order: 594
minutes: 28
needs: [text-tools]
---
## idea
The filters of the last lesson each do one fixed thing: `grep` keeps lines, `cut` keeps fields, `sort` orders. None of them can change a word inside a line, add up a column, or keep the lines whose third field is over 1000. The problem is the gap between a fixed tool and a whole Python program.

Two filters fill it. Each takes a small program of your own as its first argument and runs it once for every line it reads.

```term sed
the stream editor: a filter that reads a line, runs your editing commands on it, and prints the result. `sed 's/old/new/'` replaces the first `old` on each line with `new`.
```

sed's commands are single letters. `s/old/new/` substitutes; a `g` after the last slash replaces every match on the line, not only the first. `p` prints the line, `d` deletes it. An address in front limits a command to some lines: `3` is line 3, `2,4` lines 2 to 4, `$` the last line, and `/train/` every line that holds the pattern. With `-n`, sed prints nothing by itself, so `sed -n '2,4p'` shows only lines 2 to 4.

`sed -i` changes the file itself and prints nothing. There is no undo. Run the command without `-i` first and read the output; `-i.bak` keeps the old file under the name with `.bak` added.

```term awk
a filter with a small language for lines made of fields. It cuts each line into `$1`, `$2` and so on, then runs each of your rules: a pattern, and an action in curly braces that runs when the pattern is true.
```

In awk, `$0` is the whole line, `NF` the number of fields and `$NF` the last one, and `NR` the number of the line. `-F,` makes the comma the separator. Without `-F`, fields are cut at runs of spaces, however many, which is what `cut` could not do. A rule with no pattern runs on every line. A rule with no action prints the line. The pattern `END` is true once, after the last line.

Write the program in single quotes, always. `$1` must reach awk as you typed it, and inside double quotes bash would put its own `$1` there first.

## example
In `~/code/bash`, with `spend.csv` from the last lesson. First sed. Guess the first line of each output:

```bash
cd ~/code/bash
sed 's/o/0/' spend.csv | head -n 2
sed 's/o/0/g' spend.csv | head -n 2
sed -n '/Kobe/s/food/meal/p' spend.csv
```

```output
Ky0to,food,900
Osaka,f0od,1200
Ky0t0,f00d,900
Osaka,f00d,1200
Kobe,meal,1500
```

Without `g`, only the first `o` of each line changed. The third command reads: on lines that hold Kobe, substitute, and print the line if a substitution was made. `-n` kept every other line off the screen.

Now awk. One rule with a pattern, then a sum:

```bash
awk -F, '$3 > 1000 { print $1, $3 }' spend.csv
awk -F, '{ sum += $3 } END { print sum }' spend.csv
```

```output
Osaka 1200
Kobe 1500
Kyoto 1100
6410
```

The first program ran its action only where field 3 was over 1000. The comma in `print $1, $3` puts a space between the two. The second program has two rules: one with no pattern, which added field 3 to `sum` on all eight lines, and `END`, which printed the total once. `sum` was never set to 0: a name awk has not seen counts as 0 in sums.

Now the case that surprises. Leave out `-F,`:

```bash
awk '{ print $2 }' spend.csv | head -n 3
```

It prints three empty lines. awk cut each line at spaces, and there are none, so the whole line is `$1` and `$2` is empty. An empty field is not an error in awk. It printed nothing, eight times, and reported success.

## deeper
Both tools are the same loop, and you write only its body:

```picture
 sed 's/food/meal/'              awk -F, '$3 > 1000 { n += 1 }
                                          END { print n }'
 for each line of input:         for each line of input:
   1 read it into a buffer         1 read it, cut it into $1 $2 ...
   2 run the commands whose        2 for each rule: if its pattern
     address fits this line          is true, run its action
   3 print the buffer            after the last line:
     (not with -n)                 run the END rule
```

Step 3 on the left explains a classic slip: `sed '2,4p'` without `-n` shows lines 2 to 4 twice, once from `p` and once from the print at the end of every round.

Names in awk live across the rounds, like the running total you kept across the turns of a Python loop. awk also has the dictionary: `sum[$1] += $3` keeps one total for each different first field.

```bash
awk -F, '{ sum[$1] += $3 } END { for (c in sum) print sum[c], c }' \
  spend.csv | sort -n -r
```

```output
3060 Kyoto
1910 Kobe
1440 Osaka
```

The `\` at the end of a line tells bash that the command goes on. awk gives the keys in no fixed order, so `sort` ranks them.

`sed -i` does not write into your file. It writes the changed lines to a new file beside it and then renames that over the old name: `ls -i`, from the lesson on links, shows a different inode number afterwards. That is why it escapes the trap of `sed ... f > f`, where the shell empties `f` before sed reads it.

Where the simple story ends: both tools see lines, not meaning. `-F,` cuts at every comma, so in a real CSV line such as `"Nara, old town",food,700` awk's `$3` is `food`. Python's `csv` module knows the quoting rule. Reach for Python when the data has structure of that kind (quotes, JSON, nesting), when the program grows past a line or two, or when it needs tests and error handling.

## exercise
Work in `~/code/bash`. Start with a copy to practise on: `cp spend.csv copy.csv`.

1. Predict, then run: how many lines does `sed '/train/d' copy.csv | wc -l` count? Is `copy.csv` changed afterwards?
2. Change `train` to `rail` in `copy.csv` itself. Look at the result on the screen first, then do it with a backup. Check with `grep -c rail copy.csv`.
3. Run `wc -l spend.csv trip.txt packing.txt`. Predict what `cut -d' ' -f1` makes of that output, try it, then print each name followed by its count with awk.
4. With awk, print the total of the food lines only.
5. Change one thing and predict: in the sum of the example, write `$1` in place of `$3`. What is printed, and why is there no error?

```hint
In step 2 the order is: sed without -i, read, then sed -i.bak. In
step 4 the pattern compares a field with a text: $2 == "food". In
step 5, ask what awk makes of the text Kyoto when a number is
needed.
```

```answer
1. 5. The three train lines are deleted from what sed prints.
   copy.csv is unchanged: without -i, sed only reads the file
   and writes to its stdout.

2. sed 's/train/rail/' copy.csv
   sed -i.bak 's/train/rail/' copy.csv
   grep -c rail copy.csv

   3

   The folder now holds copy.csv and the old lines in
   copy.csv.bak.

3.   8 spend.csv
     3 trip.txt
     2 packing.txt
    13 total

   wc lines its numbers up with spaces in front. For cut every
   space is a separator, so field 1 is the empty text before the
   first space: four empty lines. awk cuts at runs of spaces
   and ignores the ones in front:

   wc -l spend.csv trip.txt packing.txt | awk '{ print $2, $1 }'

   spend.csv 8
   trip.txt 3
   packing.txt 2
   total 13

4. awk -F, '$2 == "food" { sum += $3 } END { print sum }' spend.csv

   4700

5. 0. A text that does not start with a number counts as 0 in
   a sum, so awk added 0 eight times. awk treats a field as a
   number or as text according to how it is used, and never
   complains.

Tidy up: rm copy.csv copy.csv.bak
```

## quiz
```quiz
q: `sed 's/a/b/'` is run on the line `banana`. What comes out, and what do you add to change every a?
a: `bbnana`. `s` replaces only the first match on each line. A `g` after the last slash, `s/a/b/g`, replaces all of them and gives `bbnbnb`.
```

```quiz
q: `sed '2,4p' file` prints lines 2 to 4 twice and all other lines once. Why, and how do you print only lines 2 to 4?
a: sed prints every line by itself at the end of each round, and `p` prints the addressed lines once more. `-n` switches the automatic print off: `sed -n '2,4p' file`.
```

```quiz
q: In `awk -F, '{ sum += $3 } END { print sum }' costs.csv`, how often does each of the two rules run for a file of 100 lines, and why is `sum` not lost between lines?
a: The first rule has no pattern, so it runs 100 times, once per line. `END` runs once, after the last line. awk's names belong to the whole run, not to one line, so `sum` grows from round to round.
```

```quiz
q: A file has fields separated by commas. `awk '{ print $2 }' file` prints only empty lines and no error. What happened?
a: Without `-F,` awk cuts lines at spaces. A line with no space is one field, so `$2` is empty, and printing an empty field is allowed. Add `-F,`.
```

```quiz
q: Someone writes `awk "{ print $1 }" names.txt` with double quotes, and whole lines are printed in place of the first field. Why?
a: Inside double quotes bash expands `$1` itself, to its own first argument, which is empty at the prompt. awk receives the program `{ print }`, which prints the whole line. Single quotes pass `$1` to awk unchanged.
```

```quiz
q: Why does `sed -i 's/x/y/' notes.txt` work, when `sed 's/x/y/' notes.txt > notes.txt` leaves an empty file?
a: With `>`, the shell empties notes.txt before sed starts, so sed reads nothing. `sed -i` reads the old file, writes the result to a new file beside it, and renames the new file over the old name at the end.
```

## mistakes
- Running `sed -i` on the only copy without looking first. A wrong pattern rewrites the file at once and there is no undo. Run it without `-i`, read the output, then use `-i.bak`.
- Forgetting `g` in `s/old/new/`. Only the first match on each line changes, and the rest slip through unseen. Add `g` when every match is meant.
- Forgetting `-n` with `p`. Each addressed line appears twice, because sed also prints every line by itself.
- Double quotes round an awk program. bash replaces `$1` before awk sees it. Use single quotes.
- Forgetting `-F,` for a comma file. Every line is one field, the other fields are empty, and awk says nothing.
- Splitting real CSV, with quoted commas, by `-F,`. The fields come out wrong without any error. Use Python's `csv` module for such files.

## recap
- sed and awk are filters that run your small program once for every line they read.
- `sed 's/old/new/g'` changes text, an address such as `2,4` or `/word/` chooses the lines, and `-n` with `p` prints only those.
- `sed -i` rewrites the file with no undo: look first, and keep a `.bak`.
- awk cuts each line into `$1` to `$NF` and runs `pattern { action }` rules; its names live across lines, and `END` runs after the last.
- When the data has quoting or nesting, or the program grows, write it in Python.

## next
Next: find and xargs, which walk a tree of folders and run a command on every file that passes a test.
