---
id: bash-loops
title: Do it for each one
part: programming
order: 580
minutes: 22
needs: [bash-if-test]
---
## idea
A script so far runs each of its lines once. Real jobs repeat: check every item on a list, rename every photo, look into every text file of a folder. Writing the same three lines once for each file is slow, and it cannot work at all when you do not know in advance which files there will be. The problem is to write the commands once and have them run for each thing.

Python gave you `for` and `while` for this, and bash has the same two, built from parts you know.

```term for
`for NAME in WORDS; do COMMANDS; done` runs the commands once for each word, with the variable NAME set to that word. `do` and `done` enclose the body.
```

The words after `in` are an ordinary piece of a command line. bash expands them as it expands every line, once, before the first round. So the list can be typed out, as in `for city in Kyoto Osaka Nara`. It can be a glob, as in `for f in *.txt`, where bash writes the matching names in. It can be braces, as in `for n in {1..5}`. The loop never sees a star or a brace. It receives finished words, like any command.

```term while
`while COMMAND; do COMMANDS; done` runs the command, and if its exit code is 0, runs the body and starts again. It ends the first time the command gives another code.
```

`while` is `if`, repeated. The command is usually a test with `[`, and the body must change what the test asks about, or the loop never ends. For counting there is `$((n - 1))`: bash works out the sum inside and writes the result into the line.

Two commands steer a loop from inside. `continue` leaves out the rest of this round and goes on with the next. `break` leaves the loop altogether.

Everything you learnt about quotes applies inside the body. The loop variable is a variable, so it is written `"$f"`, and then a name with a space in it stays one word.

## example
Make a folder with a few known files, and type the first loop on several lines. After `do`, the prompt changes to `>` until `done` closes the loop:

```bash
mkdir -p ~/code/bash/loops && cd ~/code/bash/loops
touch kyoto.txt osaka.txt "summer plan.txt" notes.md
for city in Kyoto Osaka Nara
do
  echo "visit $city"
done
```

```output
visit Kyoto
visit Osaka
visit Nara
```

The same loop fits on one line, with a `;` where the line ends were. Now let a glob make the list:

```bash
for f in *.txt; do echo "found $f"; done
```

```output
found kyoto.txt
found osaka.txt
found summer plan.txt
```

bash replaced `*.txt` with three names, and the loop ran three times. `notes.md` did not fit. The name with a space arrived as one word: the names a glob produces are not split again.

A `while` loop, counting down:

```bash
n=3
while [ "$n" -gt 0 ]; do echo "$n"; n=$((n - 1)); done
```

```output
3
2
1
```

Before each round bash ran `[ "$n" -gt 0 ]`. Three times it gave 0. Then `n` was 0, the test gave 1, and the loop ended.

Now the case that surprises. There is no PDF file in this folder. Predict how often this loop runs:

```bash
for f in *.pdf; do echo "found $f"; done
```

```output
found *.pdf
```

Once, and with a file that does not exist. You know the rule from the lesson on globs: a glob that fits no name is left as it is. So the list held one word, the five characters `*.pdf`, and the body ran for it. A loop that removes or converts files would now work on a name with a star in it. The cure is a test as the first line of the body: `[ -e "$f" ] || continue` skips a word that is no existing file.

## deeper
What bash does with a `for` loop, step by step:

```picture
 for f in *.txt; do echo "found $f"; done

 1 expand the words after in, once:
        kyoto.txt | osaka.txt | summer plan.txt
 2 round 1    f=kyoto.txt          run the body
   round 2    f=osaka.txt          run the body
   round 3    f=summer plan.txt    run the body
 3 no word is left: go on after done
```

Step 1 happens once. A file that the body makes does not join the list, and a file that the body removes is still visited. With no words at all, as in `for x in $empty` for an empty variable, the body never runs.

Each round runs the body anew, so the body is expanded each time, with the value `f` has in that round. That is why `"$f"` needs its quotes there. The glob kept `summer plan.txt` in one piece, and an unquoted `$f` in the body cuts it in two again.

A list kept in a plain variable has no good form. With `names="kyoto.txt summer plan.txt"`, the loop `for f in $names` runs three times, for `kyoto.txt`, `summer` and `plan.txt`, and `for f in "$names"` runs once, for the whole text. A string cannot say which of its spaces separate names and which belong to one. So let a glob write the names, or keep them one on a line in a file. A coming project reads such a file line by line with `while`.

A loop is one command to the rest of the script. Its exit code is that of the last command it ran, and after `done` the loop variable still holds its last value. A failing command in the body does not stop the loop, as it does not stop a script: each round runs whatever the one before did.

`while` has no list. It asks its command again before every round, which makes it the loop for "until something changes". A test that never changes gives a loop that never ends: `Ctrl+C` sends the signal INT and ends it.

## exercise
1. Predict first, in any folder: how many lines do these three loops print? `for n in 1 2 3; do echo "run $n"; done`, the same with `{1..3}` after `in`, and the same with `"1 2 3"`.
2. In `~/code/bash`, where `packing.txt` holds the lines passport and charger, write `loop-pack.sh`. For each of passport, charger and umbrella it prints `<item>: packed` if `grep -q` finds the item in `packing.txt`, and `<item>: missing` if not. Use one `for` loop with an `if` inside. Run it.
3. Give it an honest exit code. Set `missing=0` before the loop, and add one for each missing item with `missing=$((missing + 1))`. After the loop, if `missing` is greater than 0, print the count and the word `missing`, and end with code 1. Predict what `./loop-pack.sh && echo "ready to go"` prints.
4. Add a fourth item, sandwich, to the list. Predict the output. Which lines of the body had to change?
5. Change one thing, in `~/code/bash/loops`: run `for f in *.txt; do wc -c $f; done`, with `$f` unquoted. Predict what happens at the third file, then repair the loop.

```hint
In step 1, count the words after in once bash has expanded and
split them: quotes make one word. In step 3, the if after done is
an ordinary test: [ "$missing" -gt 0 ]. In step 5, the glob gave
the loop one word with a space in it; what does an unquoted $f do
to that word when the body is expanded?
```

```answer
1. Three lines, three lines, one line. The braces are written out
   as 1 2 3 before the loop starts. The quoted "1 2 3" is one
   word, so the body runs once and prints run 1 2 3.

2. loop-pack.sh:

   #!/usr/bin/env bash
   for item in passport charger umbrella; do
     if grep -q "$item" packing.txt; then
       echo "$item: packed"
     else
       echo "$item: missing"
     fi
   done

   chmod +x loop-pack.sh
   ./loop-pack.sh

   passport: packed
   charger: packed
   umbrella: missing

3. #!/usr/bin/env bash
   missing=0
   for item in passport charger umbrella; do
     if grep -q "$item" packing.txt; then
       echo "$item: packed"
     else
       echo "$item: missing"
       missing=$((missing + 1))
     fi
   done
   if [ "$missing" -gt 0 ]; then
     echo "$missing missing"
     exit 1
   fi

   ./loop-pack.sh && echo "ready to go" prints the three lines and
   1 missing. ready to go does not appear: the script ended with
   code 1. Without the last if, it would have ended with the code
   of the loop, which is the code of the last echo: 0.

4. A line sandwich: missing is added, and the count is 2 missing.
   No line of the body changed. The body works for any item, and
   only the list grew.

5. 0 kyoto.txt
   0 osaka.txt
   wc: summer: No such file or directory
   wc: plan.txt: No such file or directory
   0 total

   The unquoted $f was split at its space, and wc received two
   names. The repair:

   for f in *.txt; do wc -c "$f"; done

   The third line is then 0 summer plan.txt.
```

## quiz
```quiz
q: In bash, a folder holds no PDF files. How many times does `for f in *.pdf; do echo "$f"; done` run its body, and what does it print?
a: Once, and it prints `*.pdf`. A glob that fits no name is left unchanged, so the list holds that one literal word. A first line `[ -e "$f" ] || continue` in the body skips a word that is no existing file.
```

```quiz
q: In bash, who replaces `*.txt` in `for f in *.txt` with file names, and when?
a: bash itself, once, before the first round, as it expands the words of any command line. The loop receives finished words. A file made during the loop does not join the list.
```

```quiz
q: A bash loop `for f in *.txt` meets a file named `summer plan.txt`. The loop gets the name as one word, yet `wc -c $f` in the body complains about two missing files. Why?
a: The names a glob produces are not split, so the loop variable holds the whole name. But the body is expanded anew in each round, and the unquoted `$f` is split there at its space. `"$f"` keeps it whole.
```

```quiz
q: In bash, `names="a.txt summer plan.txt"`. How many rounds does `for f in $names` make, and how many does `for f in "$names"` make?
a: Three and one. Unquoted, the value is split at every space into three words. Quoted, it stays one word holding the whole text. Neither gives the two file names: a plain string cannot mark which spaces separate names.
```

```quiz
q: How does a bash `while` loop decide whether to run its body once more, and how is that like `if`?
a: Before each round it runs the command written after `while` and looks at its exit code: 0 means run the body and ask again, anything else ends the loop. `if` reads a code in the same way, once.
```

```quiz
q: A bash script ends with a `for` loop whose last round runs a successful `echo`, although an earlier round reported a failure. What is the script's exit code, and what should the script do?
a: 0. A loop's code is that of the last command it ran, and the script ends with the code of its last command. The script should count or remember the failures in a variable and say `exit 1` after the loop.
```

## mistakes
- Forgetting `done`. bash waits for it, and the prompt shows `>`. Type `done`, or press `Ctrl+C` to start again.
- Leaving `$f` unquoted in the body. A file name with a space becomes two words there. Write `"$f"`.
- Trusting a glob to match. With no match the loop runs once for the pattern itself. Start the body with `[ -e "$f" ] || continue`.
- Keeping file names in one variable with spaces between them. Splitting cannot tell a separator from a space in a name. Use a glob, or a file with one name on a line.
- A `while` whose body does not change what the test asks. It never ends. Stop it with `Ctrl+C` and make the body move towards the end.

## recap
- `for NAME in WORDS` runs its body once for each word; the words are expanded once, before the first round.
- A glob after `in` gives one word for each matching name, spaces and all, and the pattern itself when nothing matches.
- `while COMMAND` repeats as long as the command's exit code is 0: it is `if`, asked again before every round.
- The body is expanded in every round, so the loop variable is quoted: `"$f"`.
- A loop's exit code is that of its last command, so a script that must report failure keeps count and says `exit 1`.

## next
Next: pipes and redirects, which join a command's output to another command or to a file, so that small programs work as one.
