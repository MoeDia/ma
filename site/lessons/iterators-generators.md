---
id: iterators-generators
title: One at a time: iterators and generators
part: programming
order: 406
minutes: 28
needs: [classes-methods]
---
## idea
You have written `for x in something:` over lists, strings, dictionaries, ranges and open files. Those kinds keep their values in very different ways, and the one loop walks them all. It does not walk a number: `for x in 5:` stops with `TypeError: 'int' object is not iterable`. So what does `for` ask of a value?

It asks for two things, one after the other. First it calls `iter(something)` and gets back a small object whose only skill is to hand out the next value. Then it calls `next` on that object, again and again, and runs the block once for each value that comes back. When there is nothing left, `next` raises an exception, and `for` takes that as the end.

```term iterable
a value that `iter()` accepts: a list, a string, a dictionary, a range, an open file. Anything a `for` loop can walk.
```

```term iterator
what `iter()` gives back: an object that remembers a position. `next(it)` returns the next value and moves on. It goes one way, and once.
```

```term StopIteration
the exception that `next` raises when no value is left. A `for` loop catches it and ends quietly.
```

An iterator of your own can be written as a class with two special methods. A function can do it with one new word.

```term generator
a function with `yield` in its body. Calling it runs none of the body. It returns an iterator, and each `next` runs the body as far as the next `yield`.
```

```term yield
hands one value to whoever called `next`, and stops the function at that line, with all its local names kept, until the next `next`.
```

That makes a new way of working possible.

```term lazy
making each value at the moment it is asked for, and no sooner. The opposite is to build every value first and hand over the full list.
```

A lazy row of values needs memory for one value at a time, however long the row is. It can even have no end.

## example
First the loop done by hand. In `~/code/python`, write `byhand.py`:

```python
titles = ["Kokoro", "Emma"]
it = iter(titles)
print(next(it))
print(next(it))
print(next(it))
```

```bash
python3 byhand.py
```

```output
Kokoro
Emma
Traceback (most recent call last):
  File "/home/you/code/python/byhand.py", line 5, in <module>
    print(next(it))
          ~~~~^^^^
StopIteration
```

Two values came out, and the third `next` raised `StopIteration`. A `for` loop over `titles` makes exactly these calls. It turns the exception into the end of the loop, so you have never seen it until now.

Now a generator. Write `lazy.py`, and before you run it, decide where in the output the word `start` appears. `//` divides and drops what is after the point:

```python
def halves(n):
    print("start")
    while n >= 1:
        yield n
        n = n // 2
    print("done")


g = halves(5)
print(g)
print(next(g))
print(next(g))
for x in g:
    print("loop", x)
print(list(g))
```

```output
<generator object halves at 0x7fce6eb12260>
start
5
2
loop 1
done
[]
```

The address in the first line differs from run to run. That first line is the surprise: `halves(5)` printed no `start`. Calling a generator runs nothing. It makes the iterator and returns it.

The first `next(g)` ran the body from the top: it printed `start`, reached `yield n`, handed out 5 and stopped there. The second `next` went on from that line: `n` became 2, the loop came round, and `yield` handed out 2. The `for` loop then took over the same iterator. It got 1, and on its next call the `while` ended, `done` was printed, and the function returned. For a generator, returning is how `StopIteration` is raised.

The last line shows the price. `g` is used up, and `list(g)` finds nothing. To walk the values again, call `halves(5)` again.

## deeper
A `for` loop is a short way to write this, and the long way runs:

```picture
 for x in titles:          it = iter(titles)
     print(x)              while True:
                               try:
                                   x = next(it)
                               except StopIteration:
                                   break
                               print(x)
```

`iter` and `next` ask the object, like `len` in the last lesson: `iter(x)` calls `x.__iter__()`, and `next(it)` calls `it.__next__()`. A class with those two methods works in a `for` loop. A generator is Python writing that class for you.

An iterable and an iterator are not the same thing. A list is not its own iterator. Each `iter(titles)` makes a new one that starts at the front, so two loops over one list both see everything, and so do two loops over a `range`. A generator is its own iterator: there is one position, and a second loop finds it at the end. An open file is its own iterator too. That is the rule behind the file that could be read only once in the lesson on reading files. `enumerate(...)` behaves the same way.

How does a function stop in the middle and go on later? A normal call puts its table of local names on the call stack, and the table is thrown away at `return`. At a `yield`, the table is taken off the stack and kept. The next `next` puts it back and goes on from the same line. So a generator costs one small table, whatever it produces:

```bash
python3 -c 'import sys
big = [n * n for n in range(1000000)]
gen = (n * n for n in range(1000000))
print(sys.getsizeof(big), sys.getsizeof(gen))'
```

```output
8448728 208
```

`sys.getsizeof` gives the bytes one object takes. The list needs 8 MB for its million arrows alone, before the numbers they point at. The generator expression, which is a generator written without `def`, needs 208 bytes for any count.

The limits follow from "one way, once". A generator has no `len`, no `g[0]` and no way back. When you need those, build a list with `list(g)` and pay for the memory.

## exercise
A file of distances, one to a line, with an empty line in it. Work in `~/code/python`, and make the file first:

```bash
printf '3\n5\n\n2\n8\n4\n' > km.txt
```

1. Predict first: after `it = iter("ab")`, what do three calls of `next(it)` give? Try it with `python3`.
2. Write `stream.py`. A generator `numbers(path)` opens the file with `with`, loops over its lines, strips each, and for every line that is not empty prints `read` and the line, then yields it as an `int`. Under it, loop over `numbers("km.txt")` and print `got` and the number. Predict the order of the first four lines of output, then run it.
3. Change one thing: loop over `list(numbers("km.txt"))`. Predict the new order.
4. Put the loop back as it was. Add a second generator `running(nums)` that keeps a total and yields it after each number. Loop over `running(numbers("km.txt"))`, print `total` and the value, and `break` when the total is more than 9. Predict: which `read` lines appear?
5. Remove the loop and write `g = numbers("km.txt")`, then `print(sum(g))`, then `print(max(g))`. Predict both results, and repair the second.

```hint
In numbers, the yield sits inside the if, inside the for, inside the
with. running is a for loop over nums with a yield in its block. For
the order of the output, follow one value at a time: nothing in a
generator runs until somebody asks for the next value.
```

```answer
1. 'a', then 'b', then a traceback that ends in StopIteration. A
   string is iterable, and its iterator gives one character a turn.

2. stream.py:

   def numbers(path):
       with open(path) as f:
           for line in f:
               line = line.strip()
               if line:
                   print("read", line)
                   yield int(line)


   for n in numbers("km.txt"):
       print("got", n)

   read 3
   got 3
   read 5
   got 5
   (and so on, to got 4)

   Reading and using take turns. Each number goes the whole way
   before the next line of the file is read.

3. Five read lines, then five got lines. list() asks for every
   value before the loop starts, so the whole file is read first
   and all five numbers are in memory at once.

4. def running(nums):
       total = 0
       for n in nums:
           total = total + n
           yield total


   for t in running(numbers("km.txt")):
       print("total", t)
       if t > 9:
           break

   read 3
   total 3
   read 5
   total 8
   read 2
   total 10

   The lines for 8 and 4 are never read. Nobody asked for a fourth
   value, so numbers never ran that far.

5. 22, then ValueError: max() iterable argument is empty. sum used
   the generator up, and max found nothing left. Make a new one for
   each walk: print(max(numbers("km.txt"))) gives 8. Or build the
   list once: nums = list(numbers("km.txt")).
```

## quiz
```quiz
q: Which two calls does a Python `for` loop make on the value it walks, and how does it know when to stop?
a: It calls `iter()` once on the value to get an iterator, then `next()` on that iterator before every turn. When no value is left, `next` raises `StopIteration`, which the loop catches and treats as the end.
```

```quiz
q: A Python function has `print("start")` as its first line and a `yield` further down. The line `g = make()` calls it. Why is nothing printed?
a: A function with `yield` is a generator. Calling it runs none of its body and returns an iterator. The body starts at the first `next(g)`, or at the first turn of a `for` loop over `g`.
```

```quiz
q: In Python you can loop twice over a list and get every value both times, but a second loop over a generator gets nothing. What is the difference?
a: A list is iterable but is not an iterator: each loop calls `iter()` on it and gets a new iterator that starts at the front. A generator is its own iterator with one position, and after the first loop that position is at the end.
```

```quiz
q: In Python, `g = (n * n for n in range(10))`. What do `sum(g)` and then a second `sum(g)` give, and why?
a: 285, then 0. The first `sum` asked for every value and used the generator up. The second found nothing left, and the sum of nothing is 0. No error is raised, which makes this mistake easy to miss.
```

```quiz
q: A Python generator reads a file of ten million lines and yields one number for each line. A `for` loop adds them up. About how many of the numbers are in memory at any moment, and why?
a: One. The generator makes a value only when the loop asks for the next, and stops again at its `yield`. The loop keeps only the running total. Wrapping the generator in `list()` would hold all ten million.
```

```quiz
q: What happens to a Python generator function's local names when it reaches `yield`, compared with a normal function that reaches `return`?
a: At `return` the call is over and its local names are thrown away. At `yield` the function is only paused: its names and its place in the body are kept, and the next `next()` goes on from there.
```

## mistakes
- Walking a generator twice. The second walk is empty and no error says so: a second `sum` gives 0. Call the generator function again, or keep `list(g)` when you need the values more than once.
- Calling a generator function and expecting its work to be done. `numbers("km.txt")` alone reads nothing, not even the first line. The work happens only when something asks for values.
- Asking a generator for `len(g)` or `g[0]`. Both stop with a `TypeError`: there is no stored row to count or to index. Build a list first if you need them.
- Wrapping every generator in `list()` out of habit. That builds everything at once and gives up the low memory. Loop over the generator itself, or hand it to `sum`, `max` or `any`.
- Writing `return n` where `yield n` was meant. The function is then a normal one that hands back a single value, and a `for` loop over an `int` stops with "object is not iterable".

## recap
- `for` calls `iter()` once and `next()` before every turn; `StopIteration` ends the loop.
- An iterator goes one way, once. A list hands out a new iterator for each loop; a generator and an open file are their own.
- A function with `yield` returns an iterator. Its body runs between one `next` and the following `yield`, and pauses there with its names kept.
- Lazy values take turns with the code that uses them, and only one is in memory at a time.

## next
Next: type hints, short notes on a function that say which kinds of value go in and come out, and a program that reads them before yours runs.
