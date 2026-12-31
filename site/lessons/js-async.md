---
id: js-async
title: Later, not now: promises and await
part: programming
order: 1064
minutes: 28
needs: [js-dom-events]
---
## idea
A page has one thread. While a function of yours runs, nothing is painted and no click is answered: you saw a loop keep a page empty for three seconds. Yet a program has to wait all the time: for a timer, for a server's answer, for the next click. The problem: how does a program wait without holding the thread?

The answer is that it never waits. It asks for something, hands over a function to be called when the thing is ready, and returns.

```term callback
a function handed over to be called later, when something has happened. A click listener is one. So is the function in `setTimeout(fn, 1000)`, which is called after about 1000 milliseconds.
```

```term event loop
the round that runs all JavaScript: take the oldest waiting job from a queue, run it to its end, take the next. A job is the first run of a script, a click with its listeners, a timer that is due. A job is never interrupted, and when the queue is empty the loop sleeps.
```

Callbacks inside callbacks are hard to read, and an error in one has nowhere to go. So the thing that was asked for got a shape of its own.

```term promise
an object that stands for a result that is not there yet. It is pending. Later it is either fulfilled with a value or rejected with an error, once and for good.
```

```term async and await
`async function` marks a function that may pause. Inside it, `await promise` pauses the function until the promise is settled, and then gives the promise's value or throws its error. While the function is paused the thread is free, and the loop runs other jobs.
```

An async function may not be finished when it returns. So calling one always gives a promise, at once, for the result it will have.

`await` reads like waiting and is the opposite: the function steps aside. In a module, `await` may also stand outside any function.

## example
In `~/code/js`, save `later.mjs`. Predict the order of the three words, then run `node later.mjs`.

```js
console.log("one");
setTimeout(() => console.log("two"), 0);
console.log("three");
```

```output
one
three
two
```

Zero milliseconds, and still last. `setTimeout` runs nothing. It puts a job into the queue for later, and the loop takes the next job only when the running one has ended. The running job was the file itself, down to its last line.

Now promises. Save `brew.mjs`:

```js
function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function brew(name, ms) {
  console.log(`${name}: start`);
  await sleep(ms);
  console.log(`${name}: done`);
  return name.length;
}

const start = Date.now();
const tea = brew("tea", 1000);
const rice = brew("rice", 2000);
console.log(tea);
console.log(await tea, await rice);
console.log(`${Date.now() - start} ms`);
```

`new Promise(fn)` makes a pending promise and hands `fn` a function, here called `resolve`. Calling `resolve` fulfils the promise. So `sleep(ms)` gives a promise that a timer fulfils after `ms` milliseconds. `Date.now()` is the time in milliseconds. One brew takes a second and the other two. Predict the lines and the total time.

```output
tea: start
rice: start
Promise { <pending> }
tea: done
rice: done
3 4
2002 ms
```

Your last number differs by a few milliseconds. Two things here surprise. The first is the third line: `brew("tea", 1000)` did not give 3. It ran until its first `await`, paused there, and returned a promise. The main lines went on at once and started the second brew, which paused too. The second surprise is the total: two seconds, not three. Both timers were running while the main lines waited at `await tea`. Nothing ran twice as fast. The two waits overlapped, and waiting needs no thread.

## deeper
The same run as a picture. The thread is busy only in the short stretches in brackets:

```picture
 ms       0                     1000                  2000

 thread   [main ...]   sleeps   [tea: done]   sleeps  [rice: done]
           |    |                ^                     ^ [main ...]
 timers    +----|--- 1000 ms ----+                     |
                +------------- 2000 ms ----------------+
```

Compare this with the threads you used in Python. There, two lines of execution ran side by side and could be interrupted between any two steps, which made `total = total + 1` a race and called for a lock. Here there is one line of execution and a job is never interrupted. A function gives up the thread only at an `await`, and every such place is written in the text. Between two awaits nothing else can run. Across an await, anything may have changed. With the `sleep` of the example:

```js
let total = 0;

async function add(n) {
  const seen = total;
  await sleep(10);
  total = seen + n;
}

await Promise.all([add(1), add(1)]);
console.log(total);
```

This prints 1. Both calls read 0 before either wrote. The cure needs no lock: do not carry a value across an `await` and write it back. `Promise.all` takes a list of promises and gives one promise for the list of their values.

The price of one thread is the other half of the picture. `await` frees the thread only while something outside is awaited: a timer, the network, a file. A loop that computes for three seconds holds the thread whether it stands in an async function or not, and every timer and every click waits behind it. So the time given to `setTimeout` is a least time, never a promise of punctuality.

An error thrown inside an async function rejects its promise, and `await` on that promise throws the error again, where `try` and `catch` take it like Python's `try` and `except`. A rejected promise that nobody awaits is reported by node as an error, and the program ends.

Where the simple story ends: there are two queues. What continues after an `await` is put into a queue of its own, which is emptied after every job, before the next timer or click. That is why a function that awaits a value that is ready at once still runs on before a timer of 0 milliseconds.

A browser runs the same loop. Its queue also holds the clicks and the keys, and between jobs it paints.

## exercise
Work in `~/code/js`.

1. Save the program below as `order.mjs`. Predict the order of the four letters, then run it.
2. In `brew.mjs`, make the two brews run one after the other: `const tea = await brew("tea", 1000);` and the same for rice, and print `tea, rice` without `await`. Predict the order of the lines and the total.
3. Undo step 2. After the line that starts the rice, add `while (Date.now() - start < 3000) {}`, a loop that computes for three seconds. Predict when `tea: done` is printed, and the total.
4. Write `load.mjs` with `sleep` and an async function `load(title)`. It sleeps 100 milliseconds, then throws `new Error("a book needs a title")` when the title is `""`, and otherwise returns `title.toUpperCase()`. In a `try` block print `await load("Kokoro")` and then `await load("")`. In the `catch (error)` block print `failed:` and `error.message`. Predict the output.
5. Change one thing and predict. After the `catch` block, add `const n = load("Botchan");` and `console.log(n + "!");`.
6. As the last line add `await load("");`, outside any `try`. Run it, then type `echo $?`.

```js
async function quick() {
  console.log("a");
  await null;
  console.log("b");
}

setTimeout(() => console.log("c"), 0);
quick();
console.log("d");
```

```hint
For step 1: an async function runs like any other until its first await, and what follows an await is queued, even when the value is ready. The last part of the deeper section says which queue goes first. For step 3, ask when the thread is free to run a timer's job. For step 5, ask what a call of an async function gives.
```

```answer
1. a d b c. quick() ran at once and printed a. At await it
   paused, though null is no promise and is "ready" at once,
   and the main lines went on to d. Then the first job ended.
   The rest of quick was waiting in the queue that is emptied
   after every job, so b came before the timer's c.

2. tea: start
   tea: done
   rice: start
   rice: done
   3 4
   3002 ms

   await brew(...) pauses the main lines until the tea is done,
   so the rice starts a second late. The waits no longer
   overlap: three seconds.

3. tea: start
   rice: start
   then nothing for three seconds, and then at once:
   tea: done
   rice: done
   3 4
   3000 ms

   Both timers were due long before, but their jobs could not
   run while the loop held the thread. await does not help
   against computing.

4. load.mjs:

   function sleep(ms) {
     return new Promise((resolve) => setTimeout(resolve, ms));
   }

   async function load(title) {
     await sleep(100);
     if (title === "") {
       throw new Error("a book needs a title");
     }
     return title.toUpperCase();
   }

   try {
     console.log(await load("Kokoro"));
     console.log(await load(""));
   } catch (error) {
     console.log(`failed: ${error.message}`);
   }

   KOKORO
   failed: a book needs a title

   The throw rejected the promise, and await threw the error
   again inside the try block.

5. [object Promise]!
   n is a promise, not a string, because the await is missing.
   + turned it into text. No error, as so often.

6. node prints the line of the throw and
   Error: a book needs a title
   and ends. echo $? prints 1: a rejected promise that nothing
   catches ends the program with a failure, like an exception
   in Python that nothing catches.
```

## quiz
```quiz
q: A JavaScript file runs `setTimeout(() => console.log("two"), 0);` and then `console.log("three");`. Which word is printed first, and why?
a: `three`. `setTimeout` only puts a job into the event loop's queue. The loop takes the next job when the running one has ended, and the running one is the file itself, to its last line. Zero milliseconds means "as soon as the thread is free".
```

```quiz
q: In JavaScript, `const n = count();` calls an async function that returns 3, and `console.log(n)` shows a promise, not 3. Why, and what gives the 3?
a: Calling an async function always returns a promise at once, because the function may pause before it is finished. `await count()` pauses the caller until the promise is fulfilled and gives its value, 3.
```

```quiz
q: Two JavaScript async functions each wait one second for a timer. Started one after the other without `await` between them, and then both awaited, they take one second together. How can one thread do two waits at once?
a: Waiting needs no thread. Each function runs up to its `await`, hands its timer to the system and pauses, which frees the thread. Both timers run down at the same time. The thread is needed only for the short moments when a function goes on.
```

```quiz
q: Python threads needed a lock around `total = total + 1`. JavaScript code that runs between two `await`s needs none. Why, and when can a lost update still happen in JavaScript?
a: A JavaScript job is never interrupted: a function gives up the thread only at an `await`, so the lines between two awaits run as one piece. A lost update still happens when a function reads a value, awaits, and then writes back what it read: another function may have changed the value during the pause.
```

```quiz
q: A page's click listener starts a loop that computes for five seconds inside an `async` function. Does the page still answer other clicks during that time? Explain.
a: No. `async` and `await` free the thread only while something outside is awaited, such as a timer or the network. A computing loop holds the one thread until it ends, so no other job runs: no click, no timer, no paint.
```

```quiz
q: In JavaScript, how does an error that happens inside an async function reach the code that called it?
a: The error rejects the promise that the call returned. When the caller awaits that promise, `await` throws the error at that line, and a `try` and `catch` around the `await` takes it. Without an `await`, the caller never sees the error.
```

## mistakes
- Forgetting `await`. You hold a promise where you wanted its value, and the next line makes `[object Promise]` or `NaN` of it without an error.
- Writing `await` in a plain function. It is a SyntaxError outside an `async function` and outside the top level of a module.
- Awaiting things one by one that could wait together. Start them all first, then await each, or use `Promise.all`.
- Expecting `setTimeout(fn, 1000)` to call after exactly one second. It is called when a second has passed and the thread is free.
- Reading a value, awaiting, and writing it back. The value may have changed during the pause.

## recap
- One thread runs jobs from a queue, each to its end. A job is never interrupted.
- A program does not wait: it hands over a callback, or it awaits a promise and steps aside.
- A promise stands for a later result, and calling an async function gives one at once.
- `await` pauses only its own function. It gives the value or throws the error.
- Waits overlap for free, and computing does not: a long loop holds everything up.

## next
Next: `fetch`, the function with which a script makes an HTTP request, and a promise for the server's answer.
