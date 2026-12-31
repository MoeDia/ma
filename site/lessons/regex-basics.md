---
id: regex-basics
title: A pattern finds text
part: programming
order: 430
minutes: 28
needs: [cli-arguments]
---
## idea
The log scanner found a size by cutting each line at its spaces and taking the second word. That works while every line has the same three words. Real text is rarely so tidy: a date sits in the middle of a sentence, a number has its unit after it, a line holds two of the things you want. `"error" in line` finds a fixed word. It cannot find "four digits, a dash, two digits, a dash, two digits". For that you need a way to describe a shape.

```term regular expression
a pattern, written as a string, that describes a shape of text: which characters may come, in which order, and how many times. The short name is regex.
```

In a pattern, a letter, a digit or a space stands for itself. The other pieces are few:

```keys
\d       one digit
\w       one letter, digit or `_`
\s       one space, tab or newline
.        any one character; write `\.` for a real dot
[abc]    one of the characters listed; `[^abc]` is one that is not listed
+        one or more of the piece before it
*        none or more of the piece before it
?        none or one of the piece before it
{4}      exactly four of the piece before it
^ $      the start of the text, and its end
( )      a group: a part of the match that you want handed back
```

Python's `re` module does the matching. `re.findall(pattern, text)` returns every match as a list of strings. `re.sub(pattern, new, text)` returns the text with every match replaced. `re.search(pattern, text)` looks for the first match only.

```term match object
what `re.search` returns when it finds something. It knows where the match is and what it holds: `m.group(0)` is the whole match and `m.group(1)` the first group. When nothing matches, `re.search` returns `None`.
```

Patterns are full of backslashes, and a Python string has its own use for backslashes: in `"\n"` the two characters make one newline. So a pattern is written as a raw string.

```term raw string
a string with an `r` before the quote, such as `r"\d+"`. Python leaves every backslash in it alone, and `re` receives the pattern as you typed it.
```

## example
In `~/code/python`, write `hide.py`:

```python
import re

line = "backup on 2026-11-09 took 120 MB"
print(re.findall(r"\d+", line))
print(re.findall(r"\d{4}-\d{2}-\d{2}", line))
print(re.sub(r"\d", "#", line))

m = re.search(r"(\d+) MB", line)
print(m)
print(m.group(0), m.group(1))
print(re.search(r"(\d+) MB", "failed 7 times"))
```

Guess the first line before you run it:

```bash
python3 hide.py
```

```output
['2026', '11', '09', '120']
['2026-11-09']
backup on ####-##-## took ### MB
<re.Match object; span=(26, 32), match='120 MB'>
120 MB 120
None
```

`\d+` means a run of digits, as long as it goes, and the line holds four runs. Every match is a string: `'120'`, not 120. The second pattern asks for the whole shape of a date and finds one. `re.sub` replaced each single digit.

`re.search` found `120 MB` at places 26 to 32 of the line. The whole match is group 0. The brackets made group 1, the digits alone, which is the part worth having. The dashes of the date did not fit the pattern at all, so the first three runs of digits were passed over. In the last line nothing fits: there are digits, and no ` MB` after them. The answer is `None`, so its hint is the `X | None` of the lesson on type hints: test the result before you ask it for a group.

Now the case that surprises. Write `greedy.py`, which should find the two quoted words. A string in single quotes may hold double quotes:

```python
import re

line = 'say "yes" or "no"'
print(re.findall(r'".*"', line))
print(re.findall(r'"[^"]*"', line))
```

```output
['"yes" or "no"']
['"yes"', '"no"']
```

The first pattern says: a quote, any characters, a quote. It found one match that runs from the first quote of the line to the last. `*` and `+` are greedy: they take as many characters as they can, and a dot accepts a quote like any other character. The second pattern says what was meant: a quote, then characters that are not a quote, then a quote. Its middle part cannot run past the closing quote.

## deeper
`re` turns the pattern into a small program and runs it against the text. It tries a starting place, and from there it fits the pieces of the pattern one after the other. If a piece does not fit, it moves the start one character on and tries again. The first place where all the pieces fit is the match. Here is `\d+ MB` on a short text:

```picture
 text:    t o o k   7   o r   1 2 0   M B
 place:   0 1 2 3 4 5 6 7 8 9 ...

 start 0 to 4   \d does not fit "t", "o", "o", "k", " "    move on
 start 5        \d+ takes "7"; then " MB" is needed,
                but " or" comes                             move on
 start 6 to 9   \d does not fit                             move on
 start 10       \d+ takes "120"; " MB" fits                 match
```

Greed works inside this walk. A piece with `+` or `*` first takes everything it can. If the rest of the pattern then does not fit, it gives back one character and the rest is tried again, and so on. In `".*"`, the `.*` ran to the end of the line, then gave back characters until a quote fitted. That was the last quote, and so the match was the long one. `findall` repeats the whole walk, each time from the end of the match before.

Giving back is also where a pattern can become slow. In `(a+)+b` a repeat sits inside a repeat, and a row of the letter a can be shared out between the two in a great many ways. With no b in the text, `re` tries them all before it gives up:

```bash
python3 -c 'import re; print(re.search(r"(a+)+b", "a" * 26))'
```

On this PC that one line takes about two seconds to print `None`. Each letter more doubles the time, which is a growth far worse than the quadratic kind of the lesson on big-O. `a+b` finds the same matches and answers at once. Keep a repeat out of a repeat when both can take the same characters.

The same patterns work in the terminal. `rg -o '\d{4}-\d{2}-\d{2}' file` prints only the matching part of each line. `rg` matches in another way that never gives back, so its time grows with the length of the text alone.

A pattern knows shapes, and nothing of meaning. `\d{4}-\d{2}-\d{2}` matches `2026-99-99`. Whether a match makes sense is a question for the code after it.

## exercise
Work in `~/code/python`.

1. Predict first: what does `re.findall(r"\d+", "room 12 floor 3")` give? How many items, and of which kind?
2. Write `dates.py`. It sets `line = "backup ran on 2026-11-09 and again on 2026-11-10"` and prints every date in it with `re.findall`, using `\d{4}` and `\d{2}`.
3. Predict, then change one thing: the pattern `r"\d{4}-\d{2}"`. Then try `r"\d{4}-\d{2}-\d{2}$"`. What is left each time?
4. Predict, then try: put brackets round the year, `r"(\d{4})-\d{2}-\d{2}"`. What does `findall` return now?
5. Write `size_re.py` with a new `size(line: str) -> int` for the log scanner. It uses `re.fullmatch(r"ok (\d+) MB", line.strip())`, which matches only when the whole text fits the pattern. It raises `ValueError(line)` when there is no match, and returns the group as an `int`. Predict what it does with `"ok 120 MB\n"`, `"failed 7 times"`, `"ok 120 MB today"` and `"ok -5 MB"`, then try all four in a loop with `try`.

```hint
\d+ takes each run of digits whole. When a pattern has a group,
findall hands back the groups, not the whole matches. In step 5,
fullmatch returns a match object or None, like search: test for
None first, then use m.group(1).
```

```answer
1. ['12', '3']. Two items, both strings.

2. dates.py:

   import re

   line = "backup ran on 2026-11-09 and again on 2026-11-10"
   print(re.findall(r"\d{4}-\d{2}-\d{2}", line))

   ['2026-11-09', '2026-11-10']

3. The shorter pattern gives ['2026-11', '2026-11']: it is content
   with the first seven characters of each date. With $ the match
   must end where the text ends, so only ['2026-11-10'] is left.

4. ['2026', '2026']. With one group in the pattern, findall returns
   what the group matched. The rest of the date must still be
   there for a match, and is not handed back.

5. size_re.py:

   import re


   def size(line: str) -> int:
       m = re.fullmatch(r"ok (\d+) MB", line.strip())
       if m is None:
           raise ValueError(line)
       return int(m.group(1))


   tries = ["ok 120 MB\n", "failed 7 times", "ok 120 MB today",
            "ok -5 MB"]
   for line in tries:
       try:
           print(size(line))
       except ValueError:
           print("bad")

   120
   bad
   bad
   bad

   The pattern is the whole rule in one line: the word ok, a space,
   digits, a space, MB, and nothing else. "today" is something
   else, so fullmatch refuses the third line. A minus sign is not a
   digit, so the fourth is refused too, without an extra if.
```

## quiz
```quiz
q: In Python, what does `re.findall(r"\d+", "room 12 floor 3")` return, and why are there not three items for the three digits?
a: `['12', '3']`. `\d+` means one or more digits, and `+` takes as many as it can, so 12 is one match. The items are strings, not numbers.
```

```quiz
q: In Python, `re.findall(r'".*"', 'say "yes" or "no"')` returns one long match, `"yes" or "no"`, where two short ones were wanted. Why, and what pattern finds the two?
a: `*` is greedy, and a dot accepts any character, quotes too. So `.*` runs to the end of the line and gives back only until the last quote fits. `"[^"]*"` allows only characters that are not a quote between the two quotes, so each match ends at its own closing quote.
```

```quiz
q: Why are regular expressions in Python written as raw strings, such as `r"\d+"`?
a: An ordinary string gives backslashes a meaning of its own: `"\n"` is one newline and `"\b"` one backspace character. With the `r` in front, Python leaves every backslash alone, and the `re` module receives the pattern as it was typed.
```

```quiz
q: In Python, `m = re.search(r"(\d+) MB", line)` and then `m.group(1)` stops with an `AttributeError` for some lines. What happened, and what is the repair?
a: For a line with no match, `re.search` returns `None`, and `None` has no `group`. Test first with `if m is None:` and use `m.group(1)` only in the other branch.
```

```quiz
q: The pattern `\d{4}-\d{2}-\d{2}` is used to find dates in a text. Does it match `2026-99-99`, and what does that say about patterns?
a: Yes. The pattern asks for digits in the right places, and 99 is two digits. A pattern describes the shape of text and knows nothing about meaning. Whether the month exists must be checked by the code that uses the match.
```

```quiz
q: A regular expression is tried against the text "took 7 or 120 MB" with the pattern `\d+ MB`. Why is the match `120 MB` and not something starting at the 7?
a: The matcher tries each starting place from the left. At the 7, `\d+` fits, but the next piece, a space and MB, does not: " or" follows. So that start fails and the matcher moves on. At 120 every piece fits.
```

## mistakes
- Writing a pattern without the `r`. For `"\d"` Python prints a `SyntaxWarning` about an invalid escape sequence, and `"\b"` silently becomes another character. Always write `r"..."`.
- Forgetting that a dot means any character. `r"3.5"` also matches `345`. Write `r"3\.5"` for a real dot.
- Using `.*` between two marks. It runs to the last mark on the line. Say what may stand between them, as in `[^"]*`.
- Calling `.group()` on the result of `re.search` without a test. A line that does not match gives `None`, and the program stops. Ask `if m is None` first.
- Reaching for a pattern for everything. For a fixed word, `"error" in line` is shorter and clearer, and for words apart by spaces, `split` is. Use a pattern when you need a shape.

## recap
- A regular expression describes a shape: `\d`, `\w`, `\s` and `.` for kinds of character, `+`, `*`, `?` and `{n}` for how many, `( )` for the part you want.
- `re.findall` gives all matches as strings, `re.sub` replaces them, and `re.search` gives a match object or `None`.
- The matcher tries each starting place from the left and fits the pieces in order; `+` and `*` take all they can and give back only when they must.
- Write patterns as raw strings.
- A pattern checks shape, never meaning.

## next
Next: back to finding bugs. The method said to look at the middle of a program, and a well-placed print is the first tool for looking.
