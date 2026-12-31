---
id: trees-and-graphs
title: Things that point at things: trees and graphs
part: programming
order: 386
minutes: 30
needs: [sorting-algorithms]
---
## idea
A list is a row, and a dictionary is a table of pairs. Much of what a program has to handle is neither. Folders hold folders. Towns are joined by roads. Pages link to pages, and a package needs other packages. The data is the connections, and the questions are about them: what is inside this folder, at any depth? Can I get from here to there, and in how few steps?

```term graph
a set of things, called nodes, and the connections between them, called edges. Towns and roads are a graph, and so are pages and links.
```

```term tree
a graph with one starting node, the root, in which every other node is reached from the root in exactly one way. The folders of a disk are a tree: each has one parent, and no path leads back to where it began.
```

You need no new container to hold one. A dictionary of lists does it: each node is a key, and its value is the list of the nodes it points at. For a tree those are its children. For a map they are the neighbouring towns.

To answer a question about connections, a program walks the graph: it starts at one node and visits every node it can reach. There are two orders to do that in, and each one rests on a lesson you have had.

```term depth-first
a walk that follows one way as far as it goes before it turns back to try the next. Recursion does it: the call stack remembers the way back.
```

```term breadth-first
a walk that visits everything one step from the start, then everything two steps away, and so on. A queue does it: nodes wait in the order they were found.
```

A tree can be walked without care, because no path returns. A graph may hold a way round in a circle, called a cycle, and a walk that does not remember where it has been goes round it for ever. The cure is a set of the nodes already seen.

Breadth-first has one more gift. Because it reaches nodes in order of distance, the first time it meets a node is by a way with the fewest steps.

## example
A small tree of folders. In `~/code/python`, write `folders.py`:

```python
from collections import deque

tree = {
    "home": ["code", "notes", "music"],
    "code": ["python", "site"],
    "python": ["find.py", "sorts.py"],
    "notes": ["trip.txt"],
}


def show(name, depth):
    print("  " * depth + name)
    for child in tree.get(name, []):
        show(child, depth + 1)


def by_level(start):
    order = []
    queue = deque([start])
    while len(queue) > 0:
        name = queue.popleft()
        order.append(name)
        for child in tree.get(name, []):
            queue.append(child)
    return order


show("home", 0)
print(" ".join(by_level("home")))
```

Files and empty folders have no key of their own, so `tree.get(name, [])` gives an empty list for them. `deque([start])` makes a queue that already holds the start. Guess in which order each function meets the nine names.

```bash
python3 folders.py
```

```output
home
  code
    python
      find.py
      sorts.py
    site
  notes
    trip.txt
  music
home code notes music python site trip.txt find.py sorts.py
```

`show` is depth-first. It went into `code`, then into `python`, and printed both files there before it came back for `site`, and it finished all of `code` before it looked at `notes`. Each call waits on the stack while its children are shown. `by_level` is breadth-first. It took `home`, then the three names inside it, then the three one level down, then the two files. The queue made that order: children join at the back, so every name of one level leaves before any name of the next.

Now a map, where roads run both ways:

```picture
 Alder ----- Brook
   |           |
 Cliff ----- Dale
   |           |
  Elm ------ Ford ----- Glen
```

Write `towns.py`. Each road is written down twice, once at each end:

```python
from collections import deque

roads = {
    "Alder": ["Brook", "Cliff"],
    "Brook": ["Alder", "Dale"],
    "Cliff": ["Alder", "Dale", "Elm"],
    "Dale": ["Brook", "Cliff", "Ford"],
    "Elm": ["Cliff", "Ford"],
    "Ford": ["Dale", "Elm", "Glen"],
    "Glen": ["Ford"],
}


def visit(town, depth):
    print("  " * depth + town)
    for nxt in roads[town]:
        visit(nxt, depth + 1)


visit("Alder", 0)
```

`visit` is `show` under another name. Guess what it prints, then look at the last line only:

```bash
python3 towns.py 2>&1 | tail -n 1
```

```output
RecursionError: maximum recursion depth exceeded
```

It printed `Alder` and `Brook` in turn, about a thousand lines, each one deeper than the last. Brook's first neighbour is Alder, and Alder's first neighbour is Brook. The walk has no memory, so the cycle caught it. Replace everything under the `roads` dictionary with a walk that remembers, and a breadth-first walk that counts steps. `x not in s` is the opposite of `x in s`.

```python
def visit(town, depth, seen):
    seen.add(town)
    print("  " * depth + town)
    for nxt in roads[town]:
        if nxt not in seen:
            visit(nxt, depth + 1, seen)


def steps_from(start):
    steps = {start: 0}
    queue = deque([start])
    while len(queue) > 0:
        town = queue.popleft()
        for nxt in roads[town]:
            if nxt not in steps:
                steps[nxt] = steps[town] + 1
                queue.append(nxt)
    return steps


visit("Alder", 0, set())
for town, n in steps_from("Alder").items():
    print(n, town)
```

```output
Alder
  Brook
    Dale
      Cliff
        Elm
          Ford
            Glen
0 Alder
1 Brook
1 Cliff
2 Dale
2 Elm
3 Ford
4 Glen
```

The depth-first walk went seven towns deep along one winding way and reached Glen after six roads. Every call shares the one set `seen`, so no town is entered twice. The breadth-first walk says Glen is four roads away. In `steps_from` the dictionary does two jobs: it is the memory of the towns already found, and it holds the answer.

## deeper
Follow the queue of `steps_from("Alder")`, one row for each town taken from the front:

```picture
 taken    queue afterwards     new towns, and their steps
 Alder    Brook Cliff          Brook 1, Cliff 1
 Brook    Cliff Dale           Dale 2
 Cliff    Dale Elm             Elm 2
 Dale     Elm Ford             Ford 3
 Elm      Ford                 none: Cliff and Ford are known
 Ford     Glen                 Glen 4
 Glen     (empty)              none: the walk ends
```

The towns in the queue are always in order of their steps: the 1s leave before the 2s, and the 2s before the 3s. So when a town is found for the first time, it is found from a town with the smallest count that can reach it, and its own count is the fewest roads possible. Elm found Ford again later, by a way of the same length, and was ignored. Depth-first makes no such promise. It found a way to Glen, and it was the long one.

The two walks are closer than they look. Replace `popleft()` with `pop()` in a breadth-first walk and the newest node is taken, not the oldest. The queue has become a stack, and the walk is depth-first. The lesson on recursion said a loop can do recursion's job by keeping its own stack in a list. This is that loop. Taking the oldest gives rings round the start, and taking the newest gives one long way.

The cost is modest. Each node enters the queue once, and each edge is looked at once from each end, so a walk is O(nodes + edges). That holds only because `in` on a set or a dictionary is one look. With a list for `seen`, every check would be a walk of its own, and the whole thing quadratic.

"Fewest steps" counts roads, not distance. If the roads had lengths, the way with the fewest roads might not be the shortest, and breadth-first would not be enough.

You have met these shapes all over this PC. The file tree is a tree, and so is the family of processes, each with one parent. The commits of a git repository point at their parents and form a graph. Two modules that import each other, the trap in the lesson on modules, are a cycle.

## exercise
Work in `~/code/python`, with `towns.py` from the example.

1. Predict what `steps_from("Glen")` gives for Alder and for Elm. Then print the whole dictionary.
2. Write `route(start, goal)`. It walks breadth-first like `steps_from`, but its dictionary `came_from` records, for each new town, the town it was found from; the start is recorded with `None`. After the walk, begin at the goal and follow `came_from` back until you reach `None`, collecting the towns in a list. `path.reverse()` turns a list round in place. Return the list. Predict `route("Alder", "Glen")` and `route("Glen", "Brook")`, then print both.
3. Add two towns that join only each other: `roads["Holm"] = ["Isle"]` and `roads["Isle"] = ["Holm"]`. Predict `len(steps_from("Alder"))`. What should `route("Alder", "Isle")` return, and what does yours do? Make it return an empty list.
4. Predict, then change one thing in `folders.py`: write `queue.pop()` in place of `queue.popleft()`. In which order are the nine names printed now? Put it back.
5. Without running it: the `visit` with `seen` is called on the tree of folders in place of the map. Is the set needed there? Does it do harm?

```hint
For step 2, the loop is the loop of steps_from with one line
changed: came_from[nxt] = town. Walking back is a while loop:
start with town = goal, and while town is not None, append it and
move to came_from[town]. For step 3, a town that was never found
is not a key of came_from.
```

```answer
1. Alder is 4 and Elm is 2. The roads run both ways, so the count
   from Glen to Alder equals the count from Alder to Glen.

   {'Glen': 0, 'Ford': 1, 'Dale': 2, 'Elm': 2, 'Brook': 3,
   'Cliff': 3, 'Alder': 4}   (one line on the screen)

2 and 3. Added to towns.py:

   def route(start, goal):
       came_from = {start: None}
       queue = deque([start])
       while len(queue) > 0:
           town = queue.popleft()
           for nxt in roads[town]:
               if nxt not in came_from:
                   came_from[nxt] = town
                   queue.append(nxt)
       if goal not in came_from:
           return []
       path = []
       town = goal
       while town is not None:
           path.append(town)
           town = came_from[town]
       path.reverse()
       return path


   print(route("Alder", "Glen"))
   print(route("Glen", "Brook"))

   ['Alder', 'Brook', 'Dale', 'Ford', 'Glen']
   ['Glen', 'Ford', 'Dale', 'Brook']

   Four roads and three roads, the counts steps_from gave. There
   is a second way from Alder to Glen of the same length, through
   Cliff. The walk reports the one it found first.

   With the two new towns, len(steps_from("Alder")) is still 7: a
   walk reaches only what is connected to its start. Without the
   two lines that begin with `if goal not in came_from`, the walk
   back stops with KeyError: 'Isle', because Isle was never found.
   With them, route("Alder", "Isle") returns [].

4. home music notes trip.txt code site python sorts.py find.py

   Taking the newest name turns the queue into a stack, and the
   walk is depth-first: all of music, then all of notes, then all
   of code. The children come last one first, because the last one
   added is the first one taken.

5. It is not needed: in a tree no path leads back to a node, so
   nothing is met twice. It does no harm. It costs one look and
   one stored name for each node.
```

## quiz
```quiz
q: A map of towns is stored in Python as a dictionary of lists, each town with its neighbours. A recursive walk that calls itself for every neighbour stops with a RecursionError. What is wrong, and what is the cure?
a: The roads form cycles: a town's neighbour has that town as a neighbour, so the walk goes back and forth for ever and fills the call stack. Keep a set of the towns already seen, and call only for neighbours that are not in it.
```

```quiz
q: What is the difference between a depth-first and a breadth-first walk of a graph, and which earlier structure drives each?
a: Depth-first follows one way to its end before it turns back for the next; a stack drives it, most often the call stack of a recursion. Breadth-first visits everything one step away, then two steps, and so on; a queue drives it.
```

```quiz
q: Why does a breadth-first walk find the way with the fewest steps from the start to any node, when a depth-first walk does not?
a: Its queue hands out nodes in order of distance: all nodes one step away leave before any node two steps away. So the first time a node is found, it is found by a way with the fewest steps. Depth-first reports whatever way it happened to follow first.
```

```quiz
q: What makes a tree different from a graph in general, and what does a program gain from knowing its data is a tree?
a: In a tree every node is reached from the root in exactly one way, so there are no cycles. A walk of a tree needs no memory of the nodes it has seen, because it can never come back to one.
```

```quiz
q: A breadth-first walk keeps its waiting nodes in a deque and takes them with `popleft()`. What changes if it takes them with `pop()`?
a: It takes the newest node where it took the oldest, so the deque is used as a stack and the walk becomes depth-first. The order of visiting changes, and the first way found to a node is no longer one with the fewest steps.
```

```quiz
q: A graph walk records the nodes it has seen in a Python list and checks `if node not in seen` for every neighbour. Why is that slow on a large graph, and what should hold the seen nodes?
a: `in` on a list walks the list, so each check costs up to as many steps as there are nodes, and the walk becomes quadratic. A set or a dictionary answers `in` in one look.
```

## mistakes
- Walking a graph with no record of the nodes seen. On a cycle a recursion ends in a RecursionError and a queue grows for ever. Keep a set, or use the dictionary of results as the record.
- Marking a node as seen only when it is taken from the queue. It can then be added many times while it waits. Mark it when it is added.
- Writing a two-way road at one end only. The walk can then go from Alder to Brook and never back. List each connection in both nodes.
- Reading `roads[town]` for a node that has no key. It stops with a KeyError. Give every node a key, or use `.get(town, [])` as the tree did.
- Taking a depth-first way for the shortest one. It is only a way. Use breadth-first when the number of steps matters.

## recap
- A graph is nodes and the edges between them; a dictionary of lists holds it, each node with the nodes it points at.
- A tree is a graph where each node is reached in one way from the root, so it has no cycles.
- Depth-first follows one way to its end and uses a stack; breadth-first goes ring by ring and uses a queue.
- A walk of a graph must remember the nodes it has seen, in a set or a dictionary.
- Breadth-first reaches every node by a way with the fewest steps.

## next
Next: `try` and `except`, which catch an exception on its way up the call stack, so that one bad value or one missing file need not end the program.
