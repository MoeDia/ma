---
id: js-values-functions
title: JavaScript, the language: values and functions
part: programming
order: 1054
minutes: 28
needs: [browser-renders]
---
## idea
A script is a program in JavaScript. You can program already: values with types, names, lists and dictionaries, functions as values, closures. JavaScript has all of them under other spellings. The spelling is not the problem. The problem is the few places where a line that looks like Python does something else, and does it silently. This lesson crosses the common ground fast and stops at those places.

```term node
a program that runs JavaScript in the terminal, without a browser: `node file.mjs`. It has the language and `console.log`, and no page.
```

A file whose name ends in `.mjs` is a module, the kind of JavaScript file your pages will load. Every file of this course is one. Blocks are marked by braces, not by indenting, and a statement ends with a semicolon. A name has to be declared before it is used.

```term const and let
`const title = "Kokoro";` makes a name that can never be given another value. `let page = 1;` makes one that can. Both exist only inside the braces they stand in.
```

There is one type of number, the float you met in Python: `7 / 2` is `3.5`, and `Math.floor` cuts it to 3. In backticks, `${page}` puts a value into a string, as an f-string does.

```term undefined
the value of everything that was never given one: a name declared without a value, an item past the end of a list, a missing key, a parameter nobody passed, the result of a function that returns nothing. `null` is a second nothing, the one a programmer writes on purpose, like Python's `None`.
```

Where Python stops with an IndexError or a KeyError, JavaScript hands you `undefined` and goes on.

```term ===
"the same type and the same value". The older `==` first converts one side to the type of the other, so `1 == "1"` is true. Write `===` and `!==`, always.
```

```term array and object
an array is Python's list: `[1, 2, 3]`, with `.length`. An object is Python's dictionary with strings as keys: `{ title: "Kokoro", pages: 248 }`. A key is read as `book.title` or `book["title"]`.
```

```term arrow function
a function written as a value: `(x) => x * 2`. One expression after the arrow is the result. With braces after the arrow it is a block, and needs `return`.
```

`function double(x) { return x * 2; }` is the long form, like `def`. A function is a value, and it keeps the variables around it alive, as a closure does in Lua.

## example
Make a folder and a first file, `values.mjs`:

```bash
mkdir -p ~/code/js && cd ~/code/js
nvim values.mjs
```

```js
const title = "Kokoro";
let page = 124;
page = page + 1;
console.log(`${title}: page ${page}`);
console.log(typeof page, typeof title, typeof true);
console.log(7 / 2, Math.floor(7 / 2), 0.1 + 0.2);
console.log("3" + 4, "3" * 4);
console.log(1 == "1", 1 === "1");
```

Predict each of the five lines, then run `node values.mjs`.

```output
Kokoro: page 125
number string boolean
3.5 3 0.30000000000000004
34 12
true false
```

`typeof` gives the name of a value's type. A whole number and a fraction are both `number`, and `0.1 + 0.2` shows the same float as in Python. The fourth line is the first trap. With a string on one side, `+` joins text and turns the number into text. `*` knows only numbers, so it turns the string into a number. Python refuses `"3" + 4` with a TypeError. JavaScript converts and says nothing. The same converting is what makes `==` unsafe, as the last line shows.

Now lists, dictionaries and functions. Save `shelf.mjs`:

```js
const books = [
  { title: "Kokoro", pages: 248 },
  { title: "The Tale of Genji", pages: 970 },
  { title: "The Sound of Waves", pages: 175 },
];

function isLong(book) {
  return book.pages > 200;
}

const long = books.filter(isLong);
const titles = long.map((book) => book.title);
console.log(titles);
console.log(books.length, books[0].title);
console.log(books[5], books[0].author);
console.log(books[5].title);
```

`filter` calls the function for each item and keeps the items for which it answers true. `map` calls it for each item and collects the results. In Python both are comprehensions. Predict the four prints, the last two with care.

```output
[ 'Kokoro', 'The Tale of Genji' ]
3 Kokoro
undefined undefined
file:///home/you/code/js/shelf.mjs:16
console.log(books[5].title);
                     ^

TypeError: Cannot read properties of undefined (reading 'title')
    at file:///home/you/code/js/shelf.mjs:16:22
```

A few lines about node itself follow. This is the case that surprises. A sixth book does not exist, and no book has an author, yet the third print ran without complaint and showed `undefined` twice. The error came one step later, when the program asked `undefined` for its `title`. The message names what was read and from what. It does not name the mistake, which was the 5. In a longer program the `undefined` can travel through ten lines before something reads a key from it. Read this error backwards: which value before the dot was `undefined`, and where did it come from?

## deeper
The common ground, side by side:

```picture
 Python                        JavaScript
 x = 5                         let x = 5;   or   const x = 5;
 None, True, False             null, true, false
 and, or, not                  &&, ||, !
 if x > 3: ... elif ...        if (x > 3) { } else if ( ) { }
 # a note                      // a note
 print(x)                      console.log(x);
 7 // 2                        Math.floor(7 / 2)
 f"{title}: {n}"               `${title}: ${n}`
 len(a), a.append(x)           a.length, a.push(x)
 d["title"]                    d.title   or   d["title"]
 a == b    the same content    no sign for lists and objects
 a is b    the same object     a === b
 def f(x): return x * 2        function f(x) { return x * 2; }
 lambda x: x * 2               (x) => x * 2
 [x * 2 for x in a]            a.map((x) => x * 2)
 [x for x in a if x > 1]       a.filter((x) => x > 1)
 for x in a:                   for (const x of a) { }
```

Three rules explain most surprises.

A number is always a 64-bit float. Whole numbers are exact up to 2 to the power 53, and `2 ** 53 + 1` prints `9007199254740992`, one too few. Python's `int` has no such limit.

`const` fixes the name, not the value. It is the picture of names and objects you know from Python: `const books = []` ties the name to one array for good, and `books.push(x)` still changes that array. For the same reason `===` on two arrays or two objects asks whether they are one object, like Python's `is`: `[1, 2] === [1, 2]` is false.

Values are converted where Python would stop. In arithmetic `null` counts as 0, and `undefined` gives `NaN`, "not a number", which spreads through every sum it meets. Sorting converts too:

```js
console.log([10, 9, 1].sort());
console.log([10, 9, 1].sort((a, b) => a - b));
```

```output
[ 1, 10, 9 ]
[ 1, 9, 10 ]
```

Without a function, `sort` compares the items as text, and the text `10` comes before `9`. The function is asked about two items at a time: a negative answer puts `a` first.

One word has no twin in Python. A function stored in an object is a method, and inside it `this` is the object in front of the dot at the moment of the call:

```js
const book = {
  title: "Kokoro",
  describe() {
    return `${this.title} is on the shelf`;
  },
};
console.log(book.describe());
const loose = book.describe;
console.log(loose());
```

The first call prints `Kokoro is on the shelf`. The second has no dot and no object, `this` is `undefined`, and you meet the error of the example again. Python's `book.describe` remembers its object. JavaScript decides at every call. An arrow function has no `this` of its own and uses the one of the place it was written in.

## exercise
Work in `~/code/js`.

1. Write `progress.mjs`. A `const books` holds three objects with `title`, `pages` and `read`, the page you reached: Kokoro, 248 and 124; The Tale of Genji, 970 and 97; The Sound of Waves, 175 and `null`. A function `percent(book)` returns `Math.floor(book.read * 100 / book.pages)`. A `for (const book of books)` loop prints lines like `Kokoro: 50 %`. Predict the third line, then run it.
2. Repair it. `percent` returns `null` when `book.read === null`. A second function, `line(book)`, returns the text for one book, with `not started` in place of the percent when it is `null`.
3. With `filter`, make `started`, the books that have a page. Print their titles with `map`. Then predict and print `started.map((book) => book.read).sort()`. Make it right.
4. Change one thing and predict. At the end add `books.push({ title: "Botchan", pages: 176, read: null });` and print `books.length` and `started.length`. Then add `books = [];` as the last line, run it, and delete that line again.
5. At the end write a function `makeCounter` that holds `let count = 0;` and returns an arrow function, which adds 1 to `count` and returns it. Make two counters, `a` and `b`. Predict `console.log(a(), a(), b());`.

```hint
For step 1, read the third rule of the deeper section: what does null count as in arithmetic? For step 3, sort without a function compares text: which comes first, "124" or "97"? For step 4, ask what const fixes. For step 5, each call of makeCounter runs its let line once.
```

```answer
1. Kokoro: 50 %
   The Tale of Genji: 10 %
   The Sound of Waves: 0 %

   null * 100 is 0. A book nobody opened looks like a book at
   0 %, and no error says that a value was missing.

2 and 3. progress.mjs:

   const books = [
     { title: "Kokoro", pages: 248, read: 124 },
     { title: "The Tale of Genji", pages: 970, read: 97 },
     { title: "The Sound of Waves", pages: 175, read: null },
   ];

   function percent(book) {
     if (book.read === null) {
       return null;
     }
     return Math.floor(book.read * 100 / book.pages);
   }

   function line(book) {
     const done = percent(book);
     if (done === null) {
       return `${book.title}: not started`;
     }
     return `${book.title}: ${done} %`;
   }

   for (const book of books) {
     console.log(line(book));
   }

   const started = books.filter((book) => book.read !== null);
   console.log(started.map((book) => book.title));
   console.log(started.map((book) => book.read).sort());

   The Sound of Waves: not started
   [ 'Kokoro', 'The Tale of Genji' ]
   [ 124, 97 ]

   Not sorted, it seems. As text, "124" comes before "97",
   because "1" comes before "9". With .sort((a, b) => a - b)
   the line is [ 97, 124 ].

4. 4 2. push changed the array that the name books is tied to,
   which const allows. started is another array, made earlier
   from three books, and does not grow. The line books = [];
   stops the program:
   TypeError: Assignment to constant variable.

5. function makeCounter() {
     let count = 0;
     return () => {
       count = count + 1;
       return count;
     };
   }

   const a = makeCounter();
   const b = makeCounter();
   console.log(a(), a(), b());

   1 2 1. Each call of makeCounter made a new count, and each
   arrow function keeps its own alive: a closure, as in Lua.
```

## quiz
```quiz
q: A JavaScript array holds three items and a program reads `list[5]`. What does it get, how does Python differ, and why does the difference matter?
a: It gets `undefined`, with no error. Python raises an IndexError at that line. In JavaScript the program goes on, and the error shows up later, where something is read from the `undefined`, far from the line with the mistake.
```

```quiz
q: In JavaScript, `1 == "1"` is true and `1 === "1"` is false. What is the difference between the two signs?
a: `==` converts one side to the type of the other before it compares, so the string becomes the number 1. `===` converts nothing: the values must have the same type and the same value. That is why `===` is the one to write.
```

```quiz
q: In JavaScript, `const list = [1, 2];` is followed by `list.push(3);`. Does the second line fail? Explain what `const` fixes.
a: It works, and the array holds three items. `const` fixes the name: `list` can never be tied to another value, so `list = []` fails. The array it is tied to can still change.
```

```quiz
q: In JavaScript, what does `[10, 9, 1].sort()` give, why, and how do you sort the numbers by size?
a: `[1, 10, 9]`. Without a function, `sort` compares the items as text, and the text `10` comes before `9`. Pass a function that compares two items as numbers: `.sort((a, b) => a - b)`.
```

```quiz
q: A JavaScript function is written as `const double = (x) => { x * 2; };`. What does `double(4)` give, and why?
a: `undefined`. Braces after the arrow make a block, and a block gives a result only through `return`. The line works out 8 and throws it away. Write `(x) => x * 2`, or put `return` inside the braces.
```

```quiz
q: In JavaScript, a method that uses `this.title` works as `book.describe()`. After `const f = book.describe;` the call `f()` fails. What rule decides what `this` is?
a: `this` is the object in front of the dot at the moment of the call. `book.describe()` has `book` there. `f()` has no dot, so `this` is `undefined`, and reading `title` from it is a TypeError. The function does not remember the object it was taken from.
```

## mistakes
- Writing `==`. It converts before it compares, so `0 == ""` is true. Write `===`.
- Braces after an arrow and no `return`. The function gives `undefined` and nothing complains. One expression needs no braces; a block needs `return`.
- Comparing two arrays with `===` to see whether they hold the same items. It asks whether they are one object. Compare their lengths and their items.
- `for (const x in list)`. With `in` the loop gives the positions, as the strings `"0"`, `"1"`. The items come with `of`.
- `if (list)` to ask whether a list has items. An empty array counts as true, unlike Python's empty list. Ask `list.length > 0`.

## recap
- JavaScript has Python's values under other spellings: arrays for lists, objects for dictionaries, arrow functions for lambda, `const` and `let` for names.
- A missing item, key or argument is `undefined`, not an error, and the error comes later, where something is read from it.
- JavaScript converts types silently in `+`, `*`, `==` and `sort`. `===` never converts.
- `const` fixes the name, and `===` on two objects asks whether they are one.
- `this` is the object in front of the dot when the function is called.

## next
Next: your first module in a page, which finds an element in the tree and counts your clicks.
