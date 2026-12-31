---
id: stacks-and-queues
title: Stacks and queues: order in, order out
part: programming
order: 292
minutes: 25
needs: [data-structures]
---
## idea
A list lets you read and change any place in it. Many jobs need far less. Things arrive one at a time and leave one at a time, and the only question is which one leaves next. There are two useful answers: the newest, or the oldest.

The two answers have names, and the job decides which one it needs. Undo must take back the last change first. Pages sent to a printer should come out in the order they were sent.

```term stack
a row of things where the last one put in is the first one taken out, like a pile of plates. Putting one on is called a push, and taking one off a pop. Undo is a stack.
```

```term queue
a row of things where the first one put in is the first one taken out, like people waiting at a counter. The pages for a printer are a queue.
```

A Python list is already a good stack. `append` pushes a value on the end. `pop()` takes the last value off and hands it to you. Both touch only the end of the list.

A list is a poor queue. `pop(0)` takes the first value, but then every other value must move down one place, so the work grows with the length of the list. Python ships a container made for the job.

```term deque
a row that is cheap to add to and to take from at both ends, short for double-ended queue. `append` adds on the right and `popleft()` takes from the left.
```

A deque is not there until you ask for it. The line `from collections import deque`, at the top of a file, fetches it from the part of Python called `collections`. A later lesson explains such lines in full.

The stack you use most is one you never see. When a function calls another, Python must remember where to carry on when the inner one returns. It keeps the calls in progress on a stack.

```term call stack
Python's stack of the calls in progress. A call pushes an entry, called a frame, and a return pops it. The frame on top is the function that is running now.
```

The pile of waiting calls in a traceback is this stack, printed.

## example
A note typed one letter at a time, with every earlier state kept on a stack. In `~/code/python`, write `undo.py`, and guess the last three lines:

```python
note = ""
history = []

for letter in "pond":
    history.append(note)
    note = note + letter
    print("typed", note)

note = history.pop()
print("undo ", note)
note = history.pop()
print("undo ", note)
print(history)
```

```bash
python3 undo.py
```

```output
typed p
typed po
typed pon
typed pond
undo  pon
undo  po
['', 'p']
```

Before each change the old note is pushed. Each undo pops the newest saved state, so the changes are taken back in the opposite order to the one they were made in. Two states are left on the stack: two more undos are possible.

Now a queue. Three jobs sent to a printer, in `jobs.py`:

```python
from collections import deque

jobs = deque()
jobs.append("letter")
jobs.append("ticket")
jobs.append("map")
print(jobs.popleft())
print(jobs.popleft())
print(jobs)
```

```output
letter
ticket
deque(['map'])
```

The letter went in first and came out first. With `pop()` in place of `popleft()` the map would have come out first, and the same deque would have behaved as a stack.

Last, the stack you did not build. Write `kitchen.py`, and before you run it decide which line prints fourth:

```python
def wash():
    print("    wash starts")
    print("    wash ends")


def cook():
    print("  cook starts")
    wash()
    print("  cook ends")


print("start")
cook()
print("end")
```

```output
start
  cook starts
    wash starts
    wash ends
  cook ends
end
```

`wash` started last and ended first. `cook` could not end until `wash` had: it was waiting under it on the call stack.

## deeper
Here is the call stack of `kitchen.py`, one column for each moment, with the newest frame on top:

```picture
                         wash
              cook       cook       cook
 <module>   <module>   <module>   <module>   <module>

 start      cook()     wash()     wash       cook
            pushes     pushes     returns:   returns:
                                  pop        pop
```

A frame holds three things: which function it is, the line it has reached, and the function's local names. The lesson on scope said that each call gets its own table of names and that the table is thrown away when the call returns. The frame is that table's home. A pop removes the frame, and the local names go with it. The bottom frame, `<module>`, is the top level of the file. It is pushed when the program starts, and its names are the global ones.

A traceback is this stack printed from the bottom frame to the top one, each with the line it was on. That is the meaning of its first line, `most recent call last`. A stack is the right shape for calls for the same reason it is right for undo: the call that started last must finish first.

The stack has a limit. Python allows about 1000 frames at once, and then it stops the program with a RecursionError. The lesson after next meets that limit on purpose.

Why is the front of a list the dear end? A list keeps its values side by side in memory, with place 0 at the start. Taking the last value leaves the others where they are. Taking the first leaves a hole at the start, and every value moves down to close it. A deque is built in linked pieces, so neither end needs anything moved. `python3 -m timeit` runs a line many times and reports the time for one run, after a line of preparation given with `-s`:

```bash
python3 -m timeit -s 'q = list(range(100000))' 'q.append(q.pop(0))'
```

On this PC that line takes about 4 millionths of a second with 100000 values, and about a hundredth of that with 1000. A deque with `popleft()` takes about 12 billionths of a second at either size. Your numbers will differ. The pattern will not.

## exercise
A checker for brackets, and a look at the call stack.

1. Predict first: what does `python3 -c 'p = [1, 2, 3]; print(p.pop(), p.pop(), p)'` print? And what would the first two numbers be if `p` were a queue and you took from the front? Run the line.
2. In `~/code/python`, write `brackets.py` with a function `balanced(text)`. It returns `True` when every `(` and `[` in the text is closed by the right sign in the right order, and `False` otherwise. Keep a list `waiting` as a stack. Walk the text one character at a time. Push each opening bracket. For each closing bracket, pop, and compare what you popped with the opening bracket it needs. Print the answer for `"(a[b]c)"`, `"(a[b)c]"` and `"((a)"`. Predict the three lines first.
3. Explain why a stack is needed here. Would counting the opening and closing brackets of each kind be enough for the second text?
4. Predict, then change one thing in `kitchen.py`: replace the line that prints `wash ends` with `print(soap)`. How many `File` blocks will the traceback have, and which function is named in the last one? Run it, then put the line back.
5. Predict what `python3 -c '[].pop()'` does.

```hint
The dictionary pairs = {")": "(", "]": "["} says which opening
bracket each closing one needs. A closing bracket with nothing
waiting is a failure. So is a popped bracket that differs from
pairs[ch]. And when the text ends, nothing may still be waiting.
```

```answer
1. 3 2 [1]. pop takes from the end, so the newest comes first. A
   queue would give 1 and 2, the oldest first.

2. brackets.py:

   def balanced(text):
       pairs = {")": "(", "]": "["}
       waiting = []
       for ch in text:
           if ch in ["(", "["]:
               waiting.append(ch)
           if ch in pairs:
               if len(waiting) == 0:
                   return False
               if waiting.pop() != pairs[ch]:
                   return False
       return len(waiting) == 0


   print(balanced("(a[b]c)"))
   print(balanced("(a[b)c]"))
   print(balanced("((a)"))

   True
   False
   False

   In the second text the ) arrives while [ is on top of the stack.
   In the third, one ( is still waiting when the text ends.

3. The bracket opened last must be closed first, which is the rule
   of a stack. Counting is not enough: "(a[b)c]" has one of each
   sign, opened and closed, and is still wrong, because the order
   is wrong.

4. Three blocks: <module>, then cook, then wash. They are the three
   frames that were on the call stack when the line failed, printed
   from the bottom of the stack to the top. The last line is
   NameError: name 'soap' is not defined

5. It stops with IndexError: pop from empty list. There is nothing
   on the stack to take. A program that may pop from an empty stack
   checks len first, as balanced does.
```

## quiz
```quiz
q: What is the difference between a stack and a queue, and which of the two does an undo key need?
a: A stack hands back the newest thing first (last in, first out). A queue hands back the oldest first (first in, first out). Undo needs a stack, because the change made last is the one to take back first.
```

```quiz
q: In Python, why is a list a good stack but a poor queue, and what is used for a queue instead?
a: `append` and `pop()` work at the end of the list and move nothing else. `pop(0)` takes from the front, and then every other value moves down one place, so the work grows with the length. `collections.deque` is cheap at both ends: `append` and `popleft()`.
```

```quiz
q: A Python function `a` calls `b`, and `b` calls `c`. While `c` runs, what is on the call stack, and in which order do the three functions finish?
a: Four frames: the top level of the file at the bottom, then `a`, then `b`, and `c` on top. They finish in the opposite order to the one they started in: `c`, then `b`, then `a`. Each one waits under the call it made.
```

```quiz
q: A Python traceback shows three `File` blocks. What does that say about the call stack at the moment of the error?
a: Three frames were on it. The traceback prints the stack from the bottom, where the run started, to the top, where the line failed, which is why the first line says "most recent call last".
```

```quiz
q: To check that brackets such as ( and [ are closed in the right order, why does a program keep the open ones on a stack instead of counting them?
a: The bracket opened last must be closed first, and a stack hands back the newest thing first. Counts cannot see order: "([)]" has one of each sign opened and closed and is still wrong.
```

```quiz
q: When a Python function returns, its local names are gone. What does the call stack have to do with that?
a: Each call has a frame on the call stack, and the frame holds that call's local names. A return pops the frame, and the names go with it. The next call gets a fresh frame.
```

## mistakes
- Using `pop(0)` on a long list as a queue. Every take moves all the other values, so the program slows down as the list grows. Use a deque and `popleft()`.
- Popping from an empty list or deque. Python stops with an IndexError. Check the length first when the row may be empty.
- Mixing the two ends without meaning to: `append` with `pop()` gives a stack, `append` with `popleft()` gives a queue. Decide which order the job needs before choosing the take.
- Forgetting the line `from collections import deque`. Python stops with a NameError for `deque`. Put the line at the top of the file.

## recap
- A stack gives back the newest thing first; a queue gives back the oldest first.
- A list is a stack with `append` and `pop()`; a deque is a queue with `append` and `popleft()`.
- Calls in progress sit on the call stack: a call pushes a frame with its local names, and a return pops it.
- A traceback is the call stack printed from bottom to top.

## next
Next: the table inside every dictionary and set, and how it finds a key in one look however many keys it holds.
