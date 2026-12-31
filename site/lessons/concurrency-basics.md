---
id: concurrency-basics
title: Doing two things at once
part: programming
order: 544
minutes: 30
needs: [processes-from-python]
---
## idea
Every program you have written does one thing at a time. `subprocess.run` starts a child and stands still until it ends. With four slow children, the program stands still four times. Meanwhile this PC has 12 CPUs, and your program uses one of them, or none. The problem is to stop doing things one after another when nothing forces that order.

A program is slow for one of two reasons, and they need different cures. It waits: for a child, a disk or the network. A waiting process is asleep, in state S, and uses no core. Or it works: it computes, in state R, and keeps one core busy.

```term thread
a second line of execution inside one process. Each thread runs its own calls, and all threads of a process share its memory: the same variables, the same objects.
```

```term pool
a fixed number of workers and a line of jobs. `ThreadPoolExecutor(max_workers=4)` makes four threads. `pool.map(function, values)` gives each value to a free worker and hands back the results in the order of the values.
```

Threads cure waiting. While one thread sleeps in a wait, the others go on, so four waits of a second each take a second together.

Threads do not cure computing in this Python. The interpreter lets only one thread run Python code at any moment, so four threads that compute take turns on one core. For computing there is `ProcessPoolExecutor`. Its workers are separate processes, each with its own interpreter on its own core. The price: nothing is shared. Each value is copied to a worker and each result is copied back.

Sharing memory is what makes threads cheap, and it has a price too.

```term race
a fault where the result depends on which thread happens to run first. Two threads read a value, both change it, and one change is lost.
```

```term lock
an object that only one thread can hold at a time. `with lock:` waits until the lock is free, takes it, runs the block, and gives it back.
```

## example
Waiting first. Each call of `slow` waits for a child that takes one second, which stands for any slow program. Save this as `wait.py` in `~/code/python`:

```python
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor


def slow(city: str) -> str:
    subprocess.run(["sleep", "1"])
    return city.upper()


cities = ["kyoto", "osaka", "kobe", "nara"]

start = time.perf_counter()
print([slow(city) for city in cities])
print(f"one after another: {time.perf_counter() - start:.1f} s")

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=4) as pool:
    print(list(pool.map(slow, cities)))
print(f"four threads:      {time.perf_counter() - start:.1f} s")
```

```bash
cd ~/code/python
python3 wait.py
```

```output
['KYOTO', 'OSAKA', 'KOBE', 'NARA']
one after another: 4.0 s
['KYOTO', 'OSAKA', 'KOBE', 'NARA']
four threads:      1.0 s
```

The same four calls, the same results in the same order, in a quarter of the time. Each thread started its child and slept until it ended, and four sleeps overlap. The end of the `with` block waits until every worker is done.

Now computing. Predict the three times before you run this, saved as `work.py`:

```python
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

WORKERS = 4
JOBS = [20_000_000] * 4


def busy(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total


def timed(label: str, pool_class) -> None:
    start = time.perf_counter()
    with pool_class(max_workers=WORKERS) as pool:
        list(pool.map(busy, JOBS))
    print(f"{label} {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    start = time.perf_counter()
    for n in JOBS:
        busy(n)
    print(f"one after another: {time.perf_counter() - start:.1f} s")
    timed("threads:          ", ThreadPoolExecutor)
    timed("processes:        ", ProcessPoolExecutor)
```

```output
one after another: 2.4 s
threads:           2.5 s
processes:         0.7 s
```

Your times differ a little. The surprise is the middle line: four threads were no faster than none. `busy` never waits, and only one thread at a time may run Python code, so the four took turns. Four processes each had a core, and the work took about as long as one job, plus the time to start the workers.

The line `if __name__ == "__main__":` is required here. Each worker process imports your file to find `busy`. Without the guard, the import would run the bottom lines again and try to start a pool inside the pool. Python refuses that and stops the program with a `RuntimeError`.

## deeper
The two pools, drawn as the kernel sees them:

```picture
 ThreadPoolExecutor                 ProcessPoolExecutor

 one process, one memory            parent process
 +---------------------------+      +----------+
 | total = 0   (shared)      |      | JOBS     |--copy--> worker 1
 |                           |      |          |--copy--> worker 2
 | thread 1  thread 2  ...   |      | results  |<-copy--- worker 3
 +---------------------------+      +----------+<-copy--- worker 4
 only one runs Python code          each has its own memory and
 at a time; the others wait         its own core
```

Now the price of the shared memory. Four threads each sell a million items and add each price to one total. Save this as `race.py`:

```python
import threading
from concurrent.futures import ThreadPoolExecutor

total = 0
lock = threading.Lock()


def price(item: int) -> int:
    return 1


def sell(items: int) -> None:
    global total
    for item in range(items):
        total += price(item)


with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(sell, [1_000_000] * 4))
print(f"sold {total} of 4000000")
```

```output
sold 1615746 of 4000000
```

More than half is missing, and each run gives another number. `total += price(item)` is three steps: read `total`, call `price`, write the sum. Python may pause a thread between them:

```picture
 thread A                      total    thread B

 reads total: 10                 10
 calls price, is paused          10     reads 10, writes 11
                                 11     ... sells on, up to 5000
                               5000
 goes on: 10 + 1, writes 11      11     all that B did is lost
```

The cure is to make the three steps one. Put `with lock:` above the line `total += price(item)`, indented under the `for`. A thread that is paused inside the block still holds the lock, so no other thread can enter, and the total is 4000000 on every run. It takes longer: a lock is a queue of one.

The two kinds of pool share one limit: work needs cores. Ten computing processes on two cores take turns as threads do. The scheduler from the lesson on processes shares the cores out, and nothing is gained beyond their number. Waiting is different, since a sleeper needs no core: a pool of threads may hold many more waiters than the PC has cores.

## exercise
Work in `~/code/python`, with the three programs above. Your times differ from the ones shown; compare them with each other.

1. Predict first: in `wait.py`, what does the last line say with `max_workers=2`? And with `max_workers=8`? Try both, then put 4 back.
2. Run `race.py` three times. Then add the lock as described and run it three times more.
3. Change one thing in the race: take the lock out again and write `total += 1` in place of `total += price(item)`. Predict the result, then run it five times. What do you see, and would you rely on it?
4. Take cores away. `taskset -c 0,1 COMMAND` runs a command that may use only CPUs 0 and 1. Predict the three lines of `taskset -c 0,1 python3 work.py`, then run it.
5. Keep the two cores and set `WORKERS = 2` in `work.py`. Predict the `processes` line and compare it with step 4. Put 4 back.

```hint
For step 1, count how many waits can overlap. For step 3, a thread
can be paused at a call and between two rounds of a loop: is there
still a pause point between reading total and writing it? For steps
4 and 5, work needs cores: how many jobs can really run at once?
```

```answer
1. With 2 workers: four threads: 2.0 s. Two waits overlap, then
   the other two. With 8 workers: 1.0 s, as with 4. There are only
   four jobs, so four workers have nothing to do.

2. Without the lock, three different totals, for example

   sold 1615746 of 4000000
   sold 1993420 of 4000000
   sold 2462350 of 4000000

   With the lock, in sell:

       for item in range(items):
           with lock:
               total += price(item)

   sold 4000000 of 4000000, every time.

3. sold 4000000 of 4000000, five times out of five.
   Without the call there is no point between the read and the
   write at which this Python pauses a thread, so nothing is lost.
   Do not rely on it. The steps are still three, the program is
   right only by an accident of where the pauses fall, and one
   more call in that line brings the race back. Shared data that
   is read, changed and written gets a lock.

4. one after another: 2.6 s
   threads:           2.4 s
   processes:         1.4 s

   Two cores do two jobs at a time: the four jobs take about as
   long as two. The first two lines do not change, since they used
   one core all along.

5. processes: 1.4 s again. With two cores, two workers are as fast
   as four: the extra processes only take turns. More workers than
   cores gains nothing for computing.
```

## quiz
```quiz
q: A Python program downloads 20 files, and each download mostly waits for the network. Another program computes 20 large sums. Which should use a pool of threads and which a pool of processes, and why?
a: The downloads suit threads: a waiting thread uses no core, so many waits overlap. The sums need processes: in Python only one thread runs Python code at a time, so computing threads take turns on one core, while separate processes each get a core.
```

```quiz
q: Four Python threads each run `total += price(item)` a million times on one shared `total`, and the final total is far below four million. What happened?
a: The line is three steps: read total, call the function, write the sum. A thread paused after its read writes back a stale sum later and wipes out everything the other threads added meanwhile. That is a race; a lock around the line makes the three steps one.
```

```quiz
q: A function running in a `ProcessPoolExecutor` worker changes a global variable. What does the parent program see in that variable afterwards, and why?
a: Its old value. A worker is a separate process with its own memory; it changed its own copy. Only what the function returns is copied back to the parent.
```

```quiz
q: A PC has 2 free cores. A computing job split over 2 worker processes takes 10 seconds. About how long does it take with 8 worker processes, and why?
a: About 10 seconds still. Computing needs a core, and two cores run two workers at a time; the other six wait for a turn. More workers than cores gains nothing for work, though it does help for waiting.
```

```quiz
q: Why must a Python program that uses `ProcessPoolExecutor` put its starting lines under `if __name__ == "__main__":`?
a: Each worker process imports the program's file to find the function it must run, and an import runs every top-level line. Without the guard, the starting lines would run again during that import and try to make another pool, which Python stops with an error. Under the guard they run only in the program that was started.
```

```quiz
q: A lock makes a threaded Python program correct but slower. Why slower, and how do you keep the cost small?
a: Only one thread can hold the lock, so the threads queue up for the locked block and run it one at a time. Keep the block short: lock only the lines that read, change and write the shared data, and do everything else outside it.
```

## mistakes
- Using threads to speed up computing in Python. They take turns on one core and nothing is gained. Use a pool of processes.
- Changing shared data from several threads without a lock. It works in a small test and loses updates under load, differently each run. Lock every read-change-write.
- Starting more computing workers than there are cores. The extra ones only wait for a turn. `os.cpu_count()` gives the number of CPUs.
- Leaving out `if __name__ == "__main__":` with a pool of processes. The workers import the file, its starting lines run again, and the program stops with a `RuntimeError`.
- Expecting a worker process to change the parent's variables. It has its own memory. Return the result and collect it from `pool.map`.

## recap
- Waiting and working are different: a waiter needs no core, a worker needs one for itself.
- Threads share one memory and overlap waits; in Python they do not compute at the same time.
- Processes compute at the same time, each on a core with its own memory, and values are copied in and out.
- Shared data changed by several threads needs a lock, or updates are lost at random.
- For computing, workers beyond the number of cores gain nothing.

## next
Next: the bash track begins, with names for values and the quotes that keep a value in one piece.
