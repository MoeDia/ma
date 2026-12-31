---
id: proj-tally
title: Project: counting votes
part: programming
order: 210
minutes: 30
needs: [dictionaries]
---
## idea
There is nothing new in this lesson. You build one program from tools you have: a list, a loop, a dictionary, a comparison, a comprehension and a sort. What is new is the question every project starts with: which shape should the data have at each step?

The program counts votes. People choose a drink, and the program announces the result. Follow the data through it.

The votes arrive as a list, one string for each vote, in the order they were cast: `["tea", "milk", "tea"]`. A list is the right shape, because the same choice comes many times and nothing is known about it yet.

The question "how many for each?" needs one number for each different choice, found by the choice's name. That is a dictionary: the choice is the key, the count is the value. One loop over the list fills it, with the line from the lesson on dictionaries: `counts[vote] = counts.get(vote, 0) + 1`.

The question "who won?" needs the largest value and the key it belongs to. You will answer it twice: first by hand, with a biggest-so-far loop, so that you see the work; then with `max`.

The question "what is the ranking?" needs an order, and a dictionary has only the order of arrival. So the pairs go into `sorted`, which gives a list of tuples.

```term tally
a count of how many times each different thing came up; here, a dictionary from each choice to its number of votes.
```

List, dictionary, sorted list: each step changes the shape so that the next question becomes easy. Most small programs that handle data are this chain.

Never type a whole program and then run it. Build it in pieces and run after each piece. When a run goes wrong, the mistake is in the few lines you added last.

## example
The counting line is the heart of the program, so watch it once on something small. A `for` loop over a string gives its characters one at a time. In `~/code/python`, save this as `letters.py`, guess its last line, and run it with `python3 letters.py`:

```python
counts = {}
for letter in "coffee":
    counts[letter] = counts.get(letter, 0) + 1
    print(letter, counts)
```

```output
c {'c': 1}
o {'c': 1, 'o': 1}
f {'c': 1, 'o': 1, 'f': 1}
f {'c': 1, 'o': 1, 'f': 2}
e {'c': 1, 'o': 1, 'f': 2, 'e': 1}
e {'c': 1, 'o': 1, 'f': 2, 'e': 2}
```

Each row is one turn. A letter seen for the first time is not a key yet, so `.get` answers 0, and the assignment adds the pair with 1. That happens on rows 1, 2, 3 and 5. A letter seen before finds its count, and the assignment replaces it with one more: rows 4 and 6. The dictionary never has to be told the letters in advance. It learns them from the data.

This is the surprise that the project must deal with: to a dictionary, `"tea"` and `"Tea"` are two keys. A count is only as good as the sameness of its keys.

```bash
python3 -c 'print(len({"tea": 1, "Tea": 1}))'
```

```output
2
```

## deeper
Here is the whole program as a chain. Each box is a shape, and each arrow is a few lines you already know:

```picture
 votes (list)           counts (dictionary)    ranked (list of tuples)

 ["tea", "milk",  loop  {"tea": 3,      sorted  [("tea", 3),
  "tea", "juice", ---->  "milk": 2,     ----->   ("milk", 2),
  "tea", "milk"]  .get   "juice": 1}     key=    ("juice", 1)]
                              |
                              | max
                              v
                         top = 3  --> winners = ["tea"]
```

Two decisions in it deserve a reason.

Finding the winner by hand uses `if n > top`. With `>`, a later choice with the same count does not replace the first, so the first to arrive wins a tie. With `>=` the last one wins. Neither is fair: the result would depend on the order of the ballot papers. `max(counts, key=lambda name: counts[name])` has the same flaw, since it keeps the first of equal answers. The honest answer to a tie is to say that it is a tie. So the program finds the top number first, then collects every name that has it, with a comprehension. One name is a winner; more is a tie.

The share of each choice is `n * 100 // total`. Multiply first and divide after. `n // total * 100` would give 0 for every choice that did not get all the votes, because `3 // 6` is already 0, the whole part of the division from the lesson on numbers. The shares then need not add up to 100: 50, 33 and 16 make 99, because `//` drops each remainder.

Every program has an empty case, and it is worth asking about before a user finds it. With no votes at all, the counting loop runs no turn, `counts` stays empty, and `max` of nothing stops with a ValueError. The program should check `total` before it asks for a winner.

## exercise
Work in `~/code/python`, in a file `tally.py`. Run `python3 tally.py` after every piece.

1. Piece 1, the data. `votes = ["tea", "milk", "tea", "juice", "tea", "milk"]`, then `counts = {}`, then the counting loop, then `print(counts)`. Predict the dictionary, with its order, before you run.
2. Piece 2, the winner by hand. Under it: `best = ""` and `top = 0`, a loop over `counts.items()` that keeps the bigger count and its name, then `print("winner by hand:", best, top)`.
3. Piece 3, the ranking. Remove the two prints and the winner loop. Sort the pairs by name, then by votes with the most first. Print each as `tea 3 (50%)`. Predict the three percentages.
4. Piece 4, the honest result. Put the highest count in `top` with `max(counts.values())`. Build the list `winners` of every name with that count. Print `winner: tea`, or `tie:` and the list.
5. Predict, then change one thing: add one more `"milk"` to the list. What are the last line and the percentages now?
6. Read the votes from the keyboard. Replace the first line with a loop that asks `vote? ` until an empty answer, and stores each vote in small letters. Try it with tea, milk and Tea, then Enter alone. Then predict what happens if the first answer is empty, and repair it.

```hint
The ranking is two sorts, as in the lesson on sorting: first
sorted(counts.items()), then that list with
key=lambda pair: pair[1], reverse=True.
The winners are [name for name, n in ranked if n == top].
The keyboard loop is while True: with an if and a break inside.
True is always true, so break is that loop's only way out.
```

```answer
1. {'tea': 3, 'milk': 2, 'juice': 1}. The keys stand in the order
   each choice was first seen in the list.

2. best = ""
   top = 0
   for name, n in counts.items():
       if n > top:
           top = n
           best = name
   print("winner by hand:", best, top)

   winner by hand: tea 3

3 and 4. tally.py:

   votes = ["tea", "milk", "tea", "juice", "tea", "milk"]

   counts = {}
   for vote in votes:
       counts[vote] = counts.get(vote, 0) + 1

   total = len(votes)
   by_name = sorted(counts.items())
   ranked = sorted(by_name, key=lambda pair: pair[1], reverse=True)
   for name, n in ranked:
       print(f"{name} {n} ({n * 100 // total}%)")

   top = max(counts.values())
   winners = [name for name, n in ranked if n == top]
   if len(winners) == 1:
       print("winner:", winners[0])
   else:
       print("tie:", winners)

   tea 3 (50%)
   milk 2 (33%)
   juice 1 (16%)
   winner: tea

5. With seven votes, tea and milk both have 3:

   milk 3 (42%)
   tea 3 (42%)
   juice 1 (14%)
   tie: ['milk', 'tea']

   milk stands before tea because equal counts keep the order of
   the first sort, which was by name.

6. The first line becomes:

   votes = []
   while True:
       vote = input("vote? ")
       if vote == "":
           break
       votes.append(vote.lower())

   tea, milk and Tea give tea 2 (66%), milk 1 (33%), winner: tea.
   Without .lower() there would be three choices with one vote each.

   An empty first answer stops with
   ValueError: max() iterable argument is empty
   because counts has no values. The repair goes after total:

   if total == 0:
       print("no votes")
   else:
       (the ranking and the winner lines, indented under else)
```

## quiz
```quiz
q: A Python program counts votes from a list of strings into a dictionary. Why is a dictionary a better shape for the counts than a second list?
a: Each count belongs to a choice, and a dictionary finds a value by its key in one look. The line `counts[vote] = counts.get(vote, 0) + 1` adds a new choice or raises an old one without searching and without knowing the choices in advance.
```

```quiz
q: A Python loop finds the winner of a vote with `if n > top:` and replaces `top` and `best` inside it. Two choices tie for the most votes. Which one ends up in `best`, and what changes with `>=`?
a: The one the loop met first: for the second, `n > top` is false, so nothing is replaced. With `>=` the later one replaces the earlier, so the last one wins. Either way the result depends on order, which is why a tie should be reported as a tie.
```

```quiz
q: In Python, 3 votes out of 6 should print as 50 percent. Why does `3 // 6 * 100` give 0, and what gives 50?
a: `//` keeps only the whole part, and `3 // 6` is 0; 0 times 100 is still 0. Multiply first: `3 * 100 // 6` is `300 // 6`, which is 50.
```

```quiz
q: A Python vote counter shows `{"tea": 1, "Tea": 1}` for two people who wanted the same drink. What is the cause, and where is it repaired?
a: Dictionary keys are compared exactly, and "tea" and "Tea" are different strings. The repair is at the door: turn every vote into one form, for example with `.lower()`, before it is counted.
```

```quiz
q: A Python program runs `max(counts.values())` on a dictionary filled by a loop over a list of votes. What happens when the list of votes is empty, and why?
a: It stops with a ValueError. A loop over an empty list runs no turn, so the dictionary stays empty, and `max` has no value to give. Check the number of votes first.
```

## mistakes
- Writing `counts[vote] = counts[vote] + 1` for the count. The first vote for a choice reads a key that is not there, and the program stops with a KeyError. Use `counts.get(vote, 0) + 1`.
- Announcing the first of two equal counts as the winner. The result then depends on the order of the votes. Collect every name with the top count, and report a tie.
- Dividing before multiplying for a percentage. `n // total * 100` is 0 for nearly every choice. Write `n * 100 // total`.
- Counting votes as they were typed. `Tea`, `tea` and `TEA` become three choices. Bring every vote into one form before the counting loop.
- Typing all six pieces and then running for the first time. One mistake could be anywhere. Run after each piece.

## recap
- Choose the shape for the question: a list for what arrives, a dictionary for a count by name, a sorted list for a ranking.
- `counts[x] = counts.get(x, 0) + 1` inside a loop is a tally of anything.
- The largest value may belong to more than one key; find the value first, then every key that has it.
- Make the keys the same before you count, and ask what the program does with no data at all.

## next
Next: a review that puts every tool so far into one program, and trains reading code you did not write.
