---
id: loops
title: Do it again, and again
part: programming
order: 180
minutes: 22
needs: [lists]
---
## idea
A list of four titles can be printed with four `print` lines, one for each index. A list of four hundred cannot, and neither can a list whose length is only known while the program runs. What is needed is a way to say: do this once for each value, however many there are.

```term loop
a statement that runs its block again and again. A `for` loop runs it once for each value of a list.
```

It is written `for title in books:` with a block under it, indented as under an `if`. Python runs it in a fixed round, and each time round is called a turn.

1. It takes the next value from the list. If none is left, the loop is over, and Python goes on with the first line after the block.
2. It makes the name after `for` refer to that value. This is an ordinary assignment, done by the loop.
3. It runs the block, from its first line to its last.
4. It goes back up to the `for` line and starts at step 1 again.

Step 4 is new. Until now a program only ever moved down through its file, and `if` let it skip. A loop is the first thing that sends it back up.

The name after `for` is a variable like any other, and you choose it. Pick one that says what a single value is: `for title in books` reads almost as English.

Often you want to repeat something a number of times, with no list at hand. `range` supplies the numbers.

```term range
`range(n)` gives the whole numbers from 0 up to, but not including, n. `range(3)` gives 0, 1 and 2.
```

`for i in range(3):` runs its block three times, with `i` as 0, then 1, then 2. The numbers start at 0 and stop before n for the same reason that list places do: `range(len(books))` is exactly the indexes of `books`.

As with `if`, the indent alone says what belongs to the block. An indented line is repeated every turn. A line after the block, back at the old indent, runs once, when the loop is over.

## example
In `~/code/python`, write `turns.py`: one loop over a list, one that counts.

```python
for desk in ["code", "web"]:
    print(desk)
for i in range(3):
    print(i)
print("done")
```

```bash
python3 turns.py
```

```output
code
web
0
1
2
done
```

The first block ran twice, because the list has two values. The second ran three times. `done` appeared once: its line is not indented, so it is not part of any block.

Now the case that surprises. The prices in a list should all be doubled. Write `double.py` and predict its last line:

```python
prices = [3, 5, 2]
for p in prices:
    p = p * 2
    print(p)
print(prices)
```

```output
6
10
4
[3, 5, 2]
```

The doubled numbers were printed, and the list is unchanged. Step 2 explains it. Each turn, the loop makes `p` refer to the value of one place. `p = p * 2` then moves the name `p` to a new number. The place in the list still refers to the old one. An assignment to a name never changes a list.

To change the places, assign to the places. Add these lines to the file:

```python
for i in range(len(prices)):
    prices[i] = prices[i] * 2
print(prices)
```

```output
[6, 10, 4]
```

Here the loop runs over the indexes 0, 1 and 2, and each turn is an assignment to a place of the list.

## deeper
Write a loop down turn by turn, as you wrote a program down line by line:

```picture
 books = ["Kokoro", "Emma"]
 for title in books:
     print(title, len(title))
 print("done")

 turn    title refers to    the block prints
 ----    ---------------    ----------------
   1     "Kokoro"           Kokoro 6
   2     "Emma"             Emma 4
   -     no value left: on to the line after the block      done
```

The middle column is the assignment of step 2, once a turn. During turn 1 the name `title` and place 0 of the list refer to the same string. That is all the loop does with the name. It does not tie `title` to the list, which is why moving `p` in `double.py` left the list alone.

`for` works on more than lists. It asks the thing after `in` for one value at a time, and several types can answer. A list gives its values. A string gives its characters, so `for letter in "tea":` has three turns. A `range` gives its numbers. A number cannot give anything: `for n in 5:` stops with `TypeError: 'int' object is not iterable`.

A `range` is not a list. `print(range(3))` shows `range(0, 3)`, not three numbers. It is a small value that knows where to start and where to stop, and works out the next number when the loop asks. `range(1000000)` therefore takes no more memory than `range(3)`. To see the numbers, make a list of them:

```bash
python3 -c 'print(list(range(5)))'
```

```output
[0, 1, 2, 3, 4]
```

A block may hold any statements, as you saw in the bill project. An `if` inside a loop is tested anew on every turn, with the value of that turn, and its own block is indented twice.

Each turn of these loops stands alone: nothing done in one turn is remembered in the next. The next lesson changes that.

## exercise
Work in `~/code/python`.

1. Predict: how many lines does `for i in range(4): print(i)` write, and what is the last one? Check with `python3 -c 'for i in range(4): print(i)'`.
2. Write `each.py`. Make a list `books` with the two titles `"Kokoro"` and `"Emma"`. With a `for` loop, print each title with its length, as `Kokoro 6`. After the loop, with no indent, print `done`.
3. Change one thing: indent the `print("done")` line by four spaces. Predict what the screen shows, then run it. Move the line back.
4. Put an `if` inside the loop so that only titles longer than four letters are printed. Predict the output first.
5. Predict, then try: what does `for letter in "tea":` with `print(letter)` under it show?

```hint
The loop line is for title in books: and its block is one f-string
with {title} and {len(title)}. In step 4 the print moves under the
if and is indented by eight spaces.
```

```answer
1. Four lines, 0 to 3. The last is 3: range(4) stops before 4.

2. each.py:

   books = ["Kokoro", "Emma"]
   for title in books:
       print(f"{title} {len(title)}")
   print("done")

   Kokoro 6
   Emma 4
   done

3. Kokoro 6
   done
   Emma 4
   done

   The line is now part of the block, so it runs once a turn.
   Python sees nothing wrong with it.

4. books = ["Kokoro", "Emma"]
   for title in books:
       if len(title) > 4:
           print(f"{title} {len(title)}")
   print("done")

   Kokoro 6
   done

   The if is tested on each turn. Emma has four letters, and 4 is
   not more than 4, so its turn prints nothing.

5. t, e and a, each on its own line. A string gives the loop its
   characters, one a turn.
```

## quiz
```quiz
q: In Python, `prices = [3, 5, 2]` and the loop `for p in prices:` has the block `p = p * 2`. After the loop the list is unchanged. Why?
a: Each turn the loop makes the name `p` refer to one value of the list. `p = p * 2` moves that name to a new number; the place in the list still refers to the old one. To change the list, assign to a place: `prices[i] = prices[i] * 2`.
```

```quiz
q: How many times does the block of Python's `for i in range(4):` run, and what are the first and last values of `i`?
a: Four times. `range(4)` gives 0, 1, 2 and 3: it starts at 0 and stops before 4, so the first value is 0 and the last is 3.
```

```quiz
q: A `print("done")` that should run once after a Python `for` loop is indented by mistake, and the list has five values. What happens, and why is there no error?
a: `done` is printed five times, once a turn. The indent makes the line part of the block, and a longer block is a well formed program. Only the indent says what is repeated.
```

```quiz
q: What does Python do, step by step, on each turn of `for title in books:`?
a: It takes the next value from the list, makes the name `title` refer to it, runs the block from top to bottom, and goes back to the `for` line. When no value is left, it goes on with the first line after the block.
```

```quiz
q: Why does `for i in range(len(books)):` give exactly the valid indexes of a Python list?
a: `range(n)` gives the numbers from 0 to n - 1. A list of n values has the places 0 to n - 1. Both count from 0 and stop before the length.
```

```quiz
q: What does Python's `for letter in "tea":` put in `letter`, and what happens with `for n in 5:`?
a: The characters t, e and a, one each turn: a string hands a loop its characters. A number has nothing to hand over one at a time, so `for n in 5:` stops with a TypeError; `range(5)` gives the numbers 0 to 4.
```

## mistakes
- A missing colon at the end of the `for` line. Python reports `SyntaxError: expected ':'` and runs nothing.
- Indenting a line that should run once. It becomes part of the block and runs every turn. Move it back to the old indent.
- Expecting `range(3)` to reach 3. It gives 0, 1 and 2, and stops before 3.
- Assigning to the loop's name to change the list. The name moves and the list stays. Assign to `prices[i]`.
- Writing `for n in 5:` to count to five. A number is not a row of values. Write `for n in range(5):`.

## recap
- A `for` loop runs its block once for each value: take the next value, name it, run the block, go back up.
- The name after `for` is assigned anew on every turn; assigning to it yourself does not touch the list.
- `range(n)` gives 0 up to n - 1, the same numbers as the indexes of a list of n values.
- The indent decides what is repeated; a line after the block runs once.

## next
Next: loops that carry a value from one turn to the next, a total that grows, the trace that shows it, and `while`.
