---
id: hash-tables
title: How a dictionary finds a key at once
part: programming
order: 294
minutes: 28
needs: [stacks-and-queues]
---
## idea
Ask a list `"Emma" in titles` and Python compares the word with each value in turn. With a million titles that can be a million comparisons. Ask a dictionary or a set the same thing and the answer comes after about one comparison, whatever the size. The lesson on dictionaries said how in two lines: the key is turned into a number, and the number says where to look. This lesson opens the machine. The trick is that nothing is searched. The place is worked out from the key itself, in three steps.

First, the key becomes a whole number. Python's own function for this is `hash`: `hash(42)` is 42, and `hash("Emma")` is a number of about nineteen digits. Second, that number is cut down to the size of the table with `%`, the sign for what is left over after a division. A table of 8 places uses `hash(key) % 8`, which is always 0 to 7. Third, Python looks at that one place and compares the key it finds there with yours, using `==`.

```term hash
a whole number worked out from a value's content. During one run of a program, the same value always gives the same hash, and two values that are equal give the same hash.
```

```term hash table
a row of places, with a rule that sends every key to one place: its hash, cut down to the size of the row. Dictionaries and sets are hash tables.
```

```term bucket
one place of a hash table, and what is kept there.
```

```term collision
two different keys that are sent to the same bucket. It is normal and it is handled: the table keeps both, and tells them apart by comparing with ==.
```

Two things about `hash` surprise people. The hash of a string is different every time Python starts, on purpose, so that nobody can prepare a set of keys that all fall into one bucket and slow a program down. And a hash is not a secret code for the value: many values share each hash, and a table only uses it to choose a place.

## example
First the numbers themselves. Run this line twice:

```bash
python3 -c 'print(hash(42), hash("Emma") == hash("Emma"), hash("Emma"))'
python3 -c 'print(hash(42), hash("Emma") == hash("Emma"), hash("Emma"))'
```

```output
42 True -8520938145822428694
42 True -4013490750106303446
```

Your long numbers will differ from these and from each other. Inside one run the two hashes of `"Emma"` are equal, which is all a table needs: a dictionary lives and dies within one run.

Now build a small table by hand. To get the same output on every PC it uses its own simple hash: the sum of the numbers of the characters. `ord(ch)` gives the number that stands for one character. In `~/code/python`, write `table.py`:

```python
def simple_hash(word):
    total = 0
    for ch in word:
        total += ord(ch)
    return total


table = [[] for n in range(8)]


def put(key, value):
    place = simple_hash(key) % len(table)
    for pair in table[place]:
        if pair[0] == key:
            pair[1] = value
            return
    table[place].append([key, value])


def get(key):
    place = simple_hash(key) % len(table)
    for pair in table[place]:
        if pair[0] == key:
            return pair[1]
    return None


for word in ["tea", "milk", "juice", "eat"]:
    put(word, len(word))
    print(word, simple_hash(word), simple_hash(word) % len(table))

put("tea", 99)
print(get("eat"), get("tea"), get("water"))
for place in range(len(table)):
    print(place, table[place])
```

Guess what the line with three answers prints. Then:

```bash
python3 table.py
```

```output
tea 314 2
milk 429 5
juice 528 0
eat 314 2
3 99 None
0 [['juice', 5]]
1 []
2 [['tea', 99], ['eat', 3]]
3 []
4 []
5 [['milk', 4]]
6 []
7 []
```

The table is a list of eight buckets, each a list of pairs. `put` works out the place and looks only in that bucket. If the key is there, the value is replaced, which is why `put("tea", 99)` did not add a second tea. If not, the pair is added. `get` works out the same place and compares only the keys in that bucket.

`tea` and `eat` collided: the same letters give the same sum. Both sit in bucket 2, and `==` tells them apart. `get("water")` looked in one bucket, found no such key and gave `None`. It never saw juice or milk.

## deeper
Follow one lookup:

```picture
 get("eat")

 "eat" --> simple_hash --> 314 --> 314 % 8 --> place 2

  place   bucket
    0     ['juice', 5]
    1
    2     ['tea', 99]  ['eat', 3]    "eat" == "tea"?  no
    3                                "eat" == "eat"?  yes: 3
    4
    5     ['milk', 4]
    6
    7
```

The work is one sum and as many comparisons as the bucket is long. So the table is fast only while the buckets stay short, and Python makes sure they do. It keeps at least a third of the places empty. When a dictionary fills past that, Python makes a bigger table and puts every key in again. The places change, because the hash is cut to a new size. Speed is paid for with memory: on this PC a set of 1000 numbers takes about four times the memory of a list of them.

Python's own table differs from yours in two ways. Its hash for strings mixes every character with its position, so `tea` and `eat` get different numbers; a good hash spreads keys evenly. And a bucket holds one pair, not a list. On a collision Python tries another place in the same table, chosen by a fixed rule from the hash, until it finds the key or an empty place.

The rules you met earlier now have reasons. A key is stored at the place its content gave when it went in. If the content changed afterwards, a lookup would work out another place and miss the pair. So Python gives no hash to things that can change: `hash([1, 2])` stops with `TypeError: unhashable type: 'list'`. A tuple has a hash only if everything in it has.

Equal values must have equal hashes, or `==` would never be asked. `1`, `1.0` and `True` are equal, and all hash to 1. So `{1: "a", 1.0: "b", True: "c"}` is one pair, `{1: 'c'}`: each later key found the first one and replaced its value.

What a hash table cannot do: it finds only an exact key. It cannot give the keys in order or the key nearest to another. For those you sort, as an earlier lesson showed.

## exercise
Use `table.py` from the example.

1. Predict first: you run `python3 -c 'print(hash("tea") == hash("tea"), hash(7))'` two times. Are the two lines the same? And two runs of `python3 -c 'print(hash("tea"))'`?
2. Predict, then try: add `"ate"` and `"cat"` to the list of words in `table.py`. Which bucket does `ate` go to, and why can you know without adding up? `cat` has the hash 312: which bucket is that?
3. Predict, then change one thing: make the table 16 buckets long. Do `juice` and `cat` still share a bucket? Do `tea`, `eat` and `ate`?
4. Measure. Run the four lines below. Predict first which pair of times will be far apart and which will be the same.

```bash
python3 -m timeit -s 'big = list(range(1000))' '999 in big'
python3 -m timeit -s 'big = list(range(1000000))' '999999 in big'
python3 -m timeit -s 'big = set(range(1000))' '999 in big'
python3 -m timeit -s 'big = set(range(1000000))' '999999 in big'
```

5. Predict what `python3 -c 'd = {}; d[1] = "a"; d[1.0] = "b"; print(d)'` prints, and whether `hash((1, 2))` and `hash((1, [2]))` work.

```hint
A bucket is the hash cut down with %: 312 % 8 and 312 % 16. Two keys
with different hashes can be parted by a bigger table. Two keys with
the same hash go to the same place at every size. timeit prints the
time of one run: usec is a millionth of a second, nsec a thousand
times less, msec a thousand times more.
```

```answer
1. The first line is "True 7" in both runs: within a run a string
   has one hash, and a small whole number is its own hash. The
   second line shows a different long number in each run.

2. ate goes to bucket 2. It has the letters of tea, so the sum is
   again 314, and 314 % 8 is 2. cat: 312 % 8 is 0, the bucket of
   juice. The run shows:

   0 [['juice', 5], ['cat', 3]]
   2 [['tea', 99], ['eat', 3], ['ate', 3]]

3. Change range(8) to range(16). juice (528 % 16 = 0) and cat
   (312 % 16 = 8) are parted: they collided only because of the
   cutting down. tea, eat and ate stay together in bucket 10: they
   have the same hash, so they share a place at every size. Only a
   better hash would part them.

4. On this PC (your times will differ):

   list of 1000:        4.87 usec
   list of 1000000:     5.23 msec
   set of 1000:         12.1 nsec
   set of 1000000:      12.8 nsec

   The list is walked to its end, so a thousand times more values
   take a thousand times longer. The set works out one place and
   looks there, so its size does not matter.

5. {1: 'b'}. 1 and 1.0 are equal and have the same hash, so the
   second assignment found the first key and replaced its value.
   hash((1, 2)) works. hash((1, [2])) stops with
   TypeError: unhashable type: 'list'
   because the tuple holds something that can change.
```

## quiz
```quiz
q: In a hash table, such as a Python dictionary, what are the three steps from a key to its value?
a: The key is turned into a whole number, its hash. The number is cut down to the size of the table, which gives one place. That place is looked at, and the key found there is compared with the wanted key by ==.
```

```quiz
q: Why does looking up a key in a Python dictionary of a million pairs take about as long as in one of ten pairs?
a: Nothing is searched. The place is worked out from the key, and Python keeps the table partly empty by making it bigger as it fills, so each place holds about one key. One sum and about one comparison are needed at any size.
```

```quiz
q: What is a collision in a hash table, and does it make the table give wrong answers?
a: A collision is two different keys that are sent to the same place. The answers stay right: the table keeps both keys and compares with == to tell them apart. Many collisions only make it slower.
```

```quiz
q: In Python, `d = {1: "a"}` and then `d[1.0] = "b"`. How many pairs does `d` hold, and why?
a: One: {1: 'b'}. 1 and 1.0 are equal, and equal values have the same hash, so the lookup for 1.0 arrived at the key 1, found it equal, and replaced the value.
```

```quiz
q: Suppose Python allowed a list as a dictionary key. What would go wrong after the list was changed?
a: The pair was stored at the place worked out from the list's old content. A lookup with the changed list works out another place and does not find the pair, though it is still in the table. That is why Python gives lists no hash.
```

```quiz
q: A Python program prints `hash("tea")`, and the number is different each time the program is started. Does that break dictionaries?
a: No. A dictionary only needs the same key to give the same hash during one run, and it does. Python changes the hashes of strings between runs on purpose, so that nobody can prepare keys that all fall into one place and slow a program down.
```

## mistakes
- Expecting `hash("word")` to be the same tomorrow. It changes every time Python starts, so never save a hash in a file to compare later.
- Thinking a hash tells you what the value was. Many values share one hash; it only chooses a place, and `==` does the real comparing.
- Using a list or a dictionary as a key, or putting one in a set. Python stops with a TypeError that says `unhashable type`. Use a tuple of things that cannot change, or a string.
- Keeping a big collection in a list and asking `in` again and again. Each question walks the list. When the question is "is it there?", make a set once and ask that.
- Expecting a dictionary to find the nearest key, or all keys that start with a letter. It finds exact keys only. For anything else, loop or sort.

## recap
- A hash table does not search: it works out the place from the key (hash, then cut to size) and looks there.
- Two keys in one place are a collision; `==` tells them apart, and a table that grows keeps collisions few.
- The time for a lookup does not grow with the number of keys; the price is memory.
- A key must be hashable, which means it can never change, and equal values count as the same key.
- Dictionaries and sets are the same machine; a set keeps only the keys.

## next
Next: recursion, a function that calls itself, which puts the call stack from the lesson on stacks to work.
