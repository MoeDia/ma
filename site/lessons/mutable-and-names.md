---
id: mutable-and-names
title: Two names, one list
part: programming
order: 202
minutes: 25
needs: [dictionaries]
---
## idea
The lesson on variables said that an assignment writes a row in a table: a name, and an arrow to its value. With numbers and strings you never had to think about the arrow. With lists and dictionaries you do, because of one question: after `b = a`, are there two lists, or one list with two names?

There is one. An assignment never copies anything. It makes the name on its left point at whatever the right side worked out to.

```term object
one value as it sits in memory: this list, that string, that number. Names point at objects; the objects hold the data.
```

Why did it not matter before? A number or a string can never be changed once it exists. `word.upper()` makes a new string. `n + 1` makes a new number. Two names for the same unchangeable thing can never notice each other. A list is different: `append` changes the list itself, and so does assigning to a place, as in `a[0] = "x"`. A dictionary changes when you assign to a key.

```term mutable
able to be changed in place after it is made. Lists and dictionaries are mutable. Numbers and strings are immutable: every operation on them makes a new object.
```

So there are two ways to make `a` look different, and they are not the same act. One moves the name: `a = ["new"]` points `a` at another object, and no other name is touched. The other changes the object: `a.append("x")` alters the list that `a` points at, and every name that points at the same list sees the change, because there is only one list to see.

When you want a second list that starts with the same values, ask for one: `a.copy()`, or `list(a)`. For a dictionary, `d.copy()`.

Two questions can then be asked about two names, and Python has a sign for each.

```term is
`a is b` asks whether the two names point at the very same object. `a == b` asks whether the two objects hold equal content. Two separate lists with the same values are `==` but not `is`.
```

`id(a)` gives a number that stands for the object `a` points at. Two names have the same `id` exactly when `is` says `True`. The number itself means nothing to you and differs from run to run.

## example
In `~/code/python`, write `names.py`. Guess the first line of output before you run it:

```python
a = ["tea", "milk"]
b = a
b.append("juice")
print(a)
print(a is b)

c = a.copy()
c.append("water")
print(a)
print(c)
print(a == c, a is c)
```

```bash
python3 names.py
```

```output
['tea', 'milk', 'juice']
True
['tea', 'milk', 'juice']
['tea', 'milk', 'juice', 'water']
False False
```

`a` was never mentioned on the `append` line, yet `a` shows the juice. `b = a` gave the one list a second name, and `a is b` says so. `c` is a real second list: the water went into it and `a` did not change. After that the two lists differ, so even `==` is `False`.

Now the same moves with a string. Add these lines and guess again:

```python
s = "moon"
t = s
t = t.upper()
print(s, t)
```

```output
moon MOON
```

Here `s` is untouched. `t.upper()` could not change the string, so it made a new one, and `t =` moved the name `t` to it. Nothing was done to the object that `s` points at. The line that surprised you with the list was a change to an object. This one is a name being moved.

## deeper
Draw the names on the left and the objects on the right. This is `names.py` when its first part has run, down to `c.append("water")`:

```picture
 names            objects

 a ---------.
             >--> ['tea', 'milk', 'juice']
 b ---------'

 c -------------> ['tea', 'milk', 'juice', 'water']
```

Every surprise in this subject is answered by asking which arrow moved, or which object changed. Three cases come up again and again.

A loop cannot change a list by assigning to its loop name. `for n in nums:` points `n` at each value in turn, and `n = n * 2` in the block only moves `n` to a new number. The list still points at the old ones. To get doubled values, build a new list with `append`.

A list can hold lists, and then it holds arrows to them. `.copy()` makes a new outer list with the same arrows in it. It is one level deep:

```picture
 week ----> [  o  ,    o  ]
               |       |
               v       v
            ['tea']  ['milk']
               ^       ^
               |       |
 backup --> [  o  ,    o  ]
```

`backup.append(...)` changes only the lower outer list. `backup[0].append("juice")` changes an inner list, and `week[0]` is that same inner list.

`+=` is the place where the simple story of the last lessons ends. For a number, `n += 1` makes a new number and moves the name. For a list, `b += ["x"]` adds to the list in place, as `append` does, so every other name sees it. `b = b + ["x"]` builds a new list instead.

This is also the reason behind a rule from the lesson on dictionaries. A key must not change, and a list can, so a list cannot be a key.

Use `==` to compare values. `is` on numbers or strings tells you only how Python chose to store them: `int("5") is int("5")` is `True` and `int("1000") is int("1000")` is `False` on this PC, though both pairs are equal.

## exercise
A shelf of books, and two people who each think the list is theirs. Step 4 uses this loop, which is meant to double every number of a list:

```python
nums = [1, 2, 3]
for n in nums:
    n = n * 2
print(nums)
```

1. Predict first: `prices = {"tea": 2}`, then `menu = prices`, then `menu["milk"] = 3`. What does `print(len(prices))` write? Check it with a three-line file or with `python3 -c`.
2. In `~/code/python`, write `shelves.py`. Make `shelf` with Kokoro and Emma. Make `mine = shelf` and `yours = shelf.copy()`. Append Walden to `mine` and Ulysses to `yours`. Print the three lists, then `mine is shelf` and `yours is shelf` on one line. Predict all four lines, then run it.
3. Predict, then change one thing: put `mine = ["Sanshiro"]` directly before the prints. Which of the three printed lists changes?
4. Predict what the loop above prints, then try it, and repair it so that a new list `doubled` holds 2, 4 and 6.
5. Predict the last line: `week = [["tea"], ["milk"]]`, then `backup = week.copy()`, then `backup[0].append("juice")`, then `backup.append(["water"])`, then `print(week)`.

```hint
For every line ask one question: does it move a name (a plain = with
the name alone on the left) or change an object (append, or = to a
key or a place)? A moved name affects that name only. A changed
object shows through every name that points at it.
```

```answer
1. 2. menu and prices are two names for one dictionary, so the pair
   added through menu is in prices too.

2. shelves.py:

   shelf = ["Kokoro", "Emma"]
   mine = shelf
   yours = shelf.copy()
   mine.append("Walden")
   yours.append("Ulysses")
   print(shelf)
   print(mine)
   print(yours)
   print(mine is shelf, yours is shelf)

   ['Kokoro', 'Emma', 'Walden']
   ['Kokoro', 'Emma', 'Walden']
   ['Kokoro', 'Emma', 'Ulysses']
   True False

   Walden went into the one list that shelf and mine share. yours is
   a separate list, so Ulysses is only there.

3. Of the lists, only the second: it becomes ['Sanshiro']. The
   assignment moved the name mine to a new list. shelf still points
   at the old one, which keeps Walden. The last line now says
   False False, since mine and shelf no longer share an object.

4. It prints [1, 2, 3]. n = n * 2 moves the loop name to a new number
   and leaves the list alone. The repair builds a new list:

   nums = [1, 2, 3]
   doubled = []
   for n in nums:
       doubled.append(n * 2)
   print(doubled)

   [2, 4, 6]

5. [['tea', 'juice'], ['milk']]. The copy is one level deep. The
   juice went into an inner list that both outer lists point at. The
   water went into backup's own outer list, so week does not show it.
```

## quiz
```quiz
q: In Python, `a = [1, 2]`, then `b = a`, then `b.append(3)`. What does `print(a)` write, and why?
a: [1, 2, 3]. Assignment does not copy: `b = a` makes `b` a second name for the same list. `append` changes that one list, and `a` still points at it.
```

```quiz
q: In Python, `s = "moon"`, then `t = s`, then `t = t.upper()`. Why does `s` still hold "moon" when a list in the same position would have changed?
a: A string cannot be changed in place. `t.upper()` makes a new string and the assignment moves only the name `t` to it. The object `s` points at was never altered. A list has methods, such as `append`, that change the object itself.
```

```quiz
q: In Python, what is the difference between `a == b` and `a is b` for two lists?
a: `==` asks whether the two lists hold equal values. `is` asks whether the two names point at the very same list. Two separate lists `[1, 2]` and `[1, 2]` are `==` but not `is`.
```

```quiz
q: In Python, `a = [1, 2]` and `b = a`. Then `a = [9]`. What does `b` hold, and why did it not follow `a`?
a: [1, 2]. `a = [9]` moves the name `a` to a new list. It changes no object, so `b` still points at the old list. Only a change to the object itself is seen through both names.
```

```quiz
q: In Python, `week = [["tea"], ["milk"]]` and `backup = week.copy()`. After `backup[0].append("juice")`, what is `week[0]`, and why?
a: ['tea', 'juice']. `.copy()` makes a new outer list that holds the same inner lists, not copies of them. `backup[0]` and `week[0]` are one list with two ways to reach it.
```

```quiz
q: A Python loop says `for n in nums:` with the block `n = n + 1`. Why does the list `nums` hold the same numbers afterwards?
a: The assignment moves the loop name `n` to a new number each turn. It does nothing to the list, which still points at the old numbers. Build a new list, or assign to a place such as `nums[0]`.
```

## mistakes
- Writing `backup = items` to keep the old state of a list. That is a second name, not a second list, so the backup changes with the original. Write `backup = items.copy()`.
- Expecting `.copy()` to copy lists that sit inside a list. It copies one level; the inner lists are shared. Copy each inner list too when they must be apart.
- Assigning to the loop name to change a list. `n = n * 2` moves the name and the list stays as it was. Append the new values to a new list.
- Comparing values with `is`. It asks about the object, not the content, and for numbers and strings the answer depends on how Python stored them. Use `==`.
- Thinking a string method changes the string. `word.upper()` alone makes a new string and drops it. Keep the result: `word = word.upper()`.

## recap
- A name points at an object. Assignment moves a name and never copies the object.
- Lists and dictionaries can be changed in place, and a change shows through every name that points at them. Numbers and strings cannot be changed at all.
- For every line, ask: does it move a name, or change an object?
- `.copy()` gives a second list or dictionary, one level deep.
- `==` compares content; `is` asks whether it is the same object.

## next
Next: comprehensions, which build a new list from an old one in a single line, the repair you made by hand in step 4.
