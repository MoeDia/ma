---
id: text
title: Text is a value too
part: programming
order: 120
minutes: 22
needs: [numbers]
---
## idea
Most of what programs handle is text: titles, names, messages, the lines of a file. Since your first `print` you have written strings, but only to show them. A string is a value like a number. A name can refer to it, and expressions can work on it. Its type is called `str`.

It is a different type from a number, and that matters at once: the same sign can do different work for different types. `7 + 2` is 9. `"7" + "2"` is `"72"`, because `+` between two strings joins them. `"7"` in quotes is a character that happens to be a digit. It is not a number.

The two types do not mix. `"desk " + 3` stops with a TypeError. Python will not guess whether you want the text `desk 3` or a sum. You say which, by converting: `str(3)` makes the string `"3"` from the number, and `int("7")` makes the number 7 from the string.

`len` is a function that counts the characters of a string: `len("moon")` is 4. Other tools belong to the string itself.

```term method
a function that belongs to a value and is called on it with a dot: `word.upper()`. Each type has its own methods.
```

`word.upper()` gives the same letters as capitals. Read that sentence closely: it gives a new string. A string can never be changed once it exists. Every method that seems to change one makes a new string and leaves the old one as it was. To keep the result, give it a name.

Joining with `+` and `str` becomes clumsy fast. There is a better way to build a sentence.

```term f-string
a string with `f` before its first quote. Each pair of curly braces inside holds an expression; Python works it out and puts its value there as text.
```

`f"{count} cups"` makes `"3 cups"` when `count` is 3. The braces can hold any expression, such as `{count * 2}`, and the value may be of any type.

## example
In `~/code/python`, write `moon.py`: one word and five things done with it. Guess the fourth line of output before you run it.

```python
word = "moon"
print(len(word))
print(word.upper())
print(word)
print(word + "light")
print(f"{word} on desk {2 + 1}")
```

```bash
python3 moon.py
```

```output
4
MOON
moon
moonlight
moon on desk 3
```

The third `print` shows `moon`, in small letters, although the line above it made capitals. `word.upper()` built a new string, `print` showed it, and no name was given to it. `word` still refers to the old one. The same goes for `word + "light"`: a new string, shown and dropped.

Now the two types side by side. Write `kinds.py` and predict every line:

```python
print(7 + 2)
print("7" + "2")
print("ab" * 3)
print("desk " + str(3))
print("desk " + 3)
```

```output
9
72
ababab
desk 3
Traceback (most recent call last):
  File "/home/you/code/python/kinds.py", line 5, in <module>
    print("desk " + 3)
          ~~~~~~~~^~~
TypeError: can only concatenate str (not "int") to str
```

`+` added the numbers and joined the strings. `*` between a string and a number repeats the string. The last line mixes the types under `+`, and the report says so in its own words: concatenate means join, and it can only join a `str` to a `str`. A TypeError always means this: the value is of a type that the operation does not accept.

## deeper
Draw the names. On the left, the result of `upper` gets a name of its own. On the right, the old name is moved to it:

```picture
 word = "moon"                    word = "moon"
 loud = word.upper()              word = word.upper()

 word ---> "moon"                 word -+   "moon"   (no name left)
 loud ---> "MOON"                       +-> "MOON"
```

The picture on the right is the assignment rule again: the right side of the line is worked out first, with the old value, and then the name moves. That is how a program "changes" a string: it makes a new one and moves the name. The string `"moon"` itself was never altered.

A string is a row of characters, and each has a place number, counted from 0. Square brackets after a string read one character:

```picture
 word ---> "moon"

 place          0    1    2    3
 character      m    o    o    n
 from the end  -4   -3   -2   -1
```

`word[0]` is `m` and `word[-1]` is `n`. Reading works. Writing does not: `word[0] = "s"` stops with `TypeError: 'str' object does not support item assignment`. Make a new string, for example with `word.replace("m", "s")`, which gives `soon`.

Inside the machine each character is a number, as you saw when text turned out to be bytes. `len` counts characters, not bytes: `len("café")` is 4, though the word takes 5 bytes in a file.

An f-string is worked out once, at the moment its line runs. The result is an ordinary string that knows nothing of the names it was built from:

```python
count = 3
line = f"{count} cups"
count = 4
print(line)
```

This prints `3 cups`. The name `line` refers to a finished string. Moving `count` afterwards cannot reach into it, for the same reason that moving `first` did not change `second` in the lesson on variables.

## exercise
Work in `~/code/python`.

1. Predict each, then check with `python3 -c 'print(...)'`: `len("two words")`, `"3" + "4"`, `"ha" * 3`.
2. Write `say.py`. Make two names: `word` for `"moon"` and `count` for the number 3. Print the word in capitals. On the next line print `3 moon` with an f-string. On a third line print the length of the word.
3. Change one thing: put the line `word.upper()`, alone, straight after the two assignments. Predict: does the f-string line now print `3 MOON`? Run it.
4. Change that line so that the f-string does print `3 MOON`.
5. Predict what `print("moon" + 3)` does, run it with `python3 -c`, and repair it in two ways.

```hint
A space is a character. In step 3, ask what happens to the value of
an expression that stands alone on a line of a file. In step 4 the
new string needs a name.
```

```answer
1. 9: the space counts. 34: two strings joined, not 7. hahaha.

2. say.py:

   word = "moon"
   count = 3
   print(word.upper())
   print(f"{count} {word}")
   print(len(word))

   MOON
   3 moon
   4

3. It still prints 3 moon. word.upper() alone on a line makes the
   string "MOON" and throws it away, as any expression alone on a
   line of a file is thrown away. The name word was not moved.

4. word = word.upper()

   MOON
   3 MOON
   4

   Now the name refers to the new string, and every later line
   sees capitals.

5. It stops: TypeError: can only concatenate str (not "int") to
   str. Either turn the number into text, "moon" + str(3), or let
   an f-string do it: f"moon{3}". Both print moon3.
```

## quiz
```quiz
q: In Python, what do `"7" + "2"` and `7 + 2` give, and why do they differ?
a: "72" and 9. The first two values are strings, and `+` joins strings; the other two are numbers, and `+` adds numbers. The type of the values decides what the sign does.
```

```quiz
q: In Python: `word = "moon"`, then the line `word.upper()` alone, then `print(word)`. What is printed, and why?
a: moon. A string cannot be changed: `upper` makes a new string, and since nothing gave it a name, it is thrown away. `word = word.upper()` would move the name to the new string.
```

```quiz
q: In Python: `count = 3`, then `line = f"{count} cups"`, then `count = 4`, then `print(line)`. What is printed, and why?
a: 3 cups. An f-string is worked out once, when its line runs, and the result is a finished string. Moving `count` later does not reach into it.
```

```quiz
q: Why does Python stop with a TypeError at `"desk " + 3`, and what are two ways to get the text `desk 3`?
a: A string and a number are different types and `+` cannot mix them: Python does not guess between joining and adding. Convert the number with `"desk " + str(3)`, or write `f"desk {3}"`.
```

```quiz
q: What does Python's `len("a b")` give, and why?
a: 3. `len` counts every character of the string, and the space between the letters is a character like any other.
```

```quiz
q: In Python, `word[0]` reads the first character of a string, but `word[0] = "s"` fails. Why, and how do you get a changed word?
a: A string cannot be changed once it exists, so no place in it can be assigned. Make a new string, for example with `word.replace("m", "s")`, and give it a name.
```

## mistakes
- Joining a number to a string with `+`. Python stops with a TypeError. Use `str(3)` or an f-string.
- Forgetting the `f`. `"{word}"` prints the braces and the name, because without `f` it is a plain string. Put `f` before the first quote.
- Leaving the brackets off a method: `print(word.upper)` shows a note about the method itself, not the capitals. A call needs its brackets: `word.upper()`.
- Calling a method and expecting the name to change. `word.upper()` alone changes nothing. Assign the result.
- Doing arithmetic on digits in quotes. `"3" * 3` is `"333"`, not 9. Convert with `int` first.

## recap
- A string is a value of type `str`; a number is another type, and the type decides what `+` and `*` do.
- `str(3)` and `int("7")` convert between the two; an f-string builds text from any expressions.
- A string never changes: a method gives a new string, and you keep it by naming it.
- `len` counts characters, and each character has a place number counted from 0.

## next
Next: a program that asks a question, and why the answer always arrives as a string.
