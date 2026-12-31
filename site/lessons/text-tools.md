---
id: text-tools
title: Tools that read lines: grep, sort, uniq, cut
part: programming
order: 592
minutes: 26
needs: [bash-pipes-redirects]
---
## idea
A text file of lines holds answers nobody wrote a program for. Which city comes up most often in a list of costs? Which three lines hold the biggest numbers? You could write a Python program for each question. The problem is that the questions are small and never stop coming, and a program for each one is too much work.

The shell's answer is a kit of small programs that each do one thing to lines of text. You join a few of them with the pipe from the last lesson, and the pipeline is the program.

```term filter
a program that reads lines from its stdin, place 0, and writes lines to its stdout, place 1. Given a file name it reads that file; given none it reads what the pipe brings.
```

```term field
one piece of a line, cut at a separator such as a comma. In `Kyoto,food,900` the second field is `food`.
```

The kit:

- `grep PATTERN` keeps the lines that hold the pattern. `-v` keeps the others, `-i` ignores upper and lower case, `-c` prints only how many, `-n` adds line numbers.
- `cut -d, -f1` keeps field 1 of each line, with `,` as the separator. `-f1,3` keeps two fields.
- `sort` puts the lines in order. `-n` compares them as numbers, `-r` turns the order round, and `-t, -k3` sorts by field 3.
- `uniq` drops a line that equals the line before it. `-c` writes in front of each line how often it came.
- `tr a-z A-Z` swaps single characters; `tr -d ,` deletes them.
- `wc` counts, and `head` and `tail` keep the first or last lines, as you know. `tail -n +2` starts at line 2.

A grep pattern is a regex like those you wrote in Python, in an older spelling: `^`, `$`, `.`, `*` and `[0-9]` work as they are, `+`, `{4}` and `|` work with `-E`, and `\d` is not known.

At the prompt `rg` is the daily finder: it walks whole folders and colours what it found. `grep` is the one scripts use. It belongs to Void's base system, it reads its stdin like every filter, and its exit codes are the ones your `if` lines already read.

The method matters more than any option: build a pipeline one stage at a time, and look at what comes out before you add the next.

## example
Eight costs of a trip: city, kind and amount. Make the file in `~/code/bash`:

```bash
cd ~/code/bash
printf 'Kyoto,food,900\nOsaka,food,1200\nKyoto,train,560\n' > spend.csv
printf 'Kobe,food,1500\nKyoto,temple,500\nOsaka,train,240\n' >> spend.csv
printf 'Kobe,train,410\nKyoto,food,1100\n' >> spend.csv
grep train spend.csv
```

```output
Kyoto,train,560
Osaka,train,240
Kobe,train,410
```

Now a question: which city has the most lines? Stage one keeps only the city:

```bash
cut -d, -f1 spend.csv
```

It prints eight names in the file's order, Kyoto four times. Add two stages, and guess the three lines before you press Enter:

```bash
cut -d, -f1 spend.csv | sort | uniq -c
```

```output
      2 Kobe
      4 Kyoto
      2 Osaka
```

`sort` brought equal names together, and `uniq -c` folded each run into one line with its count in front. The counts are numbers at the start of each line, so one more `sort` can rank them:

```bash
cut -d, -f1 spend.csv | sort | uniq -c | sort -n -r | head -n 1
```

```output
      4 Kyoto
```

`-n` compared the counts as numbers, `-r` put the biggest first, and `head` kept one line. Five small programs, and none of them knows about cities.

Now the case that surprises. Leave out the first `sort`:

```bash
cut -d, -f1 spend.csv | uniq -c | head -n 3
```

```output
      1 Kyoto
      1 Osaka
      1 Kyoto
```

Kyoto is counted once, and then once again. `uniq` compares each line only with the line before it. In the file's order no two neighbours are equal, so nothing was folded. That is why `sort` stands before `uniq` in almost every pipeline.

## deeper
The surprise follows from how little `uniq` remembers. Each filter keeps only what its job needs, and that decides when it can print:

```picture
 tool          must remember          can print
 ----          -------------          ---------
 grep, cut,    the line it is on      after every line
 tr
 uniq          the line before        when the next line differs
 head -n 3     how many it printed    at once; ends after line 3
 wc            its counts             when the input ends
 tail -n 3     the last 3 lines       when the input ends
 sort          every line             when the input ends
```

`sort` cannot print its first line until it has read the last one, because the last line might belong at the top. You can watch that. Write `slow.sh`, give it the x bit, and predict when `pear` shows in each run:

```bash
#!/usr/bin/env bash
echo pear
sleep 3
echo apple
```

```bash
./slow.sh | tr a-z A-Z
./slow.sh | sort
```

With `tr`, `PEAR` shows at once and `APPLE` three seconds later: both programs run at the same time, as the last lesson said, and `tr` passes each line on. With `sort` the screen stays empty for three seconds, and then `apple` and `pear` come together.

This is also why a pipeline can read a file larger than memory: `grep`, `cut` and `uniq` hold one or two lines at a time. `sort` is the exception. It keeps every line, and for a huge input it parks sorted pieces in temporary files.

Two limits of the simple story. `sort` without `-n` compares text, character by character from the left, so `1100` comes before `240` as `apple` comes before `bee`. And "alphabetical" depends on the language rule in `LANG`, from the lesson on the environment. Here that rule sorts `apple`, `Banana`, `cherry`. With `LC_ALL=C sort`, the bytes themselves are compared, and `Banana` comes first, because the byte for `B`, 66, is smaller than the byte for `a`, 97.

## exercise
Work in `~/code/bash` with `spend.csv`.

1. Predict first: which number does `cut -d, -f3 spend.csv | sort | head -n 1` print? Run it. Then add the option that gives the smallest amount.
2. Build in stages, looking after each one: how many lines does each kind (food, train, temple) have, the most common first?
3. Change the question: print the three whole lines with the biggest amounts, the biggest first. `sort` can do it without `cut`.
4. Predict both numbers, then run: `cut -d, -f1 spend.csv | sort | uniq | wc -l` and the same line without `sort`.
5. Predict, then run: `tr a-z A-Z spend.csv`. Read the error and repair the command with one sign from the last lesson.

```hint
The kind is field 2. For step 3, sort needs to know the separator
(-t,) and the field (-k3), and that the field is a number. For
step 5: tr is the purest filter of all. It takes no file name, so
the file must arrive on its stdin.
```

```answer
1. 1100. Without -n, sort compares text, and "1" comes before
   "2", "4", "5" and "9".

   cut -d, -f3 spend.csv | sort -n | head -n 1
   240

2. cut -d, -f2 spend.csv
   cut -d, -f2 spend.csv | sort
   cut -d, -f2 spend.csv | sort | uniq -c
   cut -d, -f2 spend.csv | sort | uniq -c | sort -n -r

         4 food
         3 train
         1 temple

3. sort -t, -k3 -n -r spend.csv | head -n 3

   Kobe,food,1500
   Osaka,food,1200
   Kyoto,food,1100

   sort moves whole lines; -t and -k only say which part of
   each line to compare.

4. 3, then 8. Sorted, the equal names are neighbours and uniq
   folds them into Kobe, Kyoto, Osaka. Unsorted, no line equals
   the one before it, so all eight pass.

5. tr: extra operand ‘spend.csv’
   Try 'tr --help' for more information.

   tr reads only its stdin:

   tr a-z A-Z < spend.csv

   prints the file in capitals, KYOTO,FOOD,900 first.
```

## quiz
```quiz
q: A file holds three lines: a, b, a. What does `uniq` print for it, and what must stand before `uniq` in the pipeline to get each letter once?
a: All three lines, a, b, a. `uniq` compares a line only with the line just before it, and here no neighbours are equal. Put `sort` first: then equal lines are neighbours and `uniq` prints a and b.
```

```quiz
q: The lines 9, 10 and 100 go through `sort`. In which order do they come out, and which option gives the order of their size?
a: 10, 100, 9. Without options `sort` compares text from the left, and the character 1 comes before 9. `sort -n` compares the lines as numbers and gives 9, 10, 100.
```

```quiz
q: Say what each stage does in `cut -d, -f2 log.csv | sort | uniq -c | sort -n -r | head -n 3`, and what the whole line answers.
a: `cut` keeps field 2 of each line. `sort` brings equal values together. `uniq -c` folds each run into one line with its count in front. `sort -n -r` orders by count, biggest first. `head` keeps three. The answer: the three most common values of field 2.
```

```quiz
q: A slow program prints one line every second into `| sort`. Nothing shows until the program ends. With `| grep x` each matching line shows as it comes. Why the difference?
a: `grep` decides about each line alone, so it can print at once. `sort` cannot know its first output line before it has read the last input line, since that one might sort to the top. It must hold everything until the input ends.
```

```quiz
q: `tr a-z A-Z notes.txt` stops with "extra operand". Why, and how do you put the file through `tr`?
a: `tr` takes no file names; it only reads its stdin. Let the shell join the file to it: `tr a-z A-Z < notes.txt`.
```

```quiz
q: `grep '\d\d\d\d' costs.csv` finds nothing, though the file holds four-digit numbers. What is wrong and what do you write?
a: grep's patterns are an older spelling of regex that does not know `\d`. Write the set of characters: `grep '[0-9][0-9][0-9][0-9]'`, or `grep -E '[0-9]{4}'`.
```

## mistakes
- `uniq` without `sort` before it. Equal lines that are not neighbours are counted apart, since `uniq` remembers only one line. Sort first.
- Sorting numbers without `-n`. The lines are compared as text and 1100 lands before 240. Add `-n`.
- Typing a five-stage pipeline in one go. When the answer looks wrong you cannot tell which stage did it. Add one stage, read the output, then add the next.
- Using `cut -d' '` on columns lined up with several spaces. Every single space is a separator, so the fields between them are empty. `tr -s ' '` squeezes runs of spaces first; the next lesson has a better tool.
- Typing `grep word` with no file and no pipe, and waiting. It is a filter reading its stdin, which is your keyboard. Press Ctrl+D to end the input, or Ctrl+C to stop.

## recap
- A filter reads lines from place 0 and writes lines to place 1, so any filter fits after any other in a pipe.
- `grep` keeps lines, `cut` keeps fields, `sort` orders, `uniq` folds equal neighbours, `tr` swaps characters, `wc` counts.
- `uniq` sees only the line before, so `sort | uniq -c | sort -n -r` is the line that counts and ranks.
- `sort` compares text unless told `-n`, and it must read all its input before it prints.
- Build a pipeline one stage at a time and read the output of each.

## next
Next: sed and awk, two filters that run a small program of your own on every line, for changes and sums the fixed tools cannot do.
