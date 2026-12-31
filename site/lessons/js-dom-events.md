---
id: js-dom-events
title: The page as objects: DOM and events
part: programming
order: 1062
minutes: 28
needs: [js-first-module]
---
## idea
Your module found one element and changed its text. A real page does more: it strikes a book off a list, adds a line, takes one away. The problem has two halves. How does a program reach any part of the tree and change it? And how does one function learn which of fifty items was clicked?

The first half. Every element of the DOM is an object, and `document` is the object for the whole tree. `querySelector` and `querySelectorAll` find elements with the selectors you know from CSS. Called on an element, they search only below it. From an element, `parentElement` leads up and `children` leads down.

```term classList
the classes of an element as a set you can change: `item.classList.add("done")`, `.remove("done")`, and `.toggle("done")`, which adds the class when it is missing and removes it when it is there.
```

A class is how a program changes looks. The program says what an element is now, and a CSS rule says how that looks.

```term createElement
`document.createElement("li")` makes a new element object. It is in no tree yet, so it is not drawn. `parent.append(child)` puts it into the tree as the last child, and `element.remove()` takes an element out.
```

The second half. When the browser calls a listener, it passes one argument.

```term event object
the object a listener is called with. `event.type` is the name of the event. `event.target` is the element the event happened on. `event.currentTarget` is the element whose listener is running now.
```

Why two elements? Because an event does not stay where it happened.

```term bubbling
an event that happened on an element is handed up the tree: to the parent, the grandparent, and on to `document`. On each of them the listeners for that event are called, the innermost first.
```

So a click on a list item is also a click on the list. One listener on the list hears the clicks on all its items, and `event.target` tells it which one.

```term default action
what the browser does by itself after some events: it follows the link that was clicked, it sends the form that was submitted. `event.preventDefault()` in a listener cancels it.
```

## example
In `~/code/web`, with the server running, save `pile.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>The pile</title>
  <style>
    .done { text-decoration: line-through; }
  </style>
  <script type="module" src="pile.js"></script>
</head>
<body>
  <h1>The pile</h1>
  <ul id="pile">
    <li>Kokoro</li>
    <li>The Tale of Genji</li>
  </ul>
  <p><button type="button" id="more">One more</button></p>
</body>
</html>
```

And `pile.js`, which gives every item a listener:

```js
const pile = document.querySelector("#pile");

for (const item of pile.querySelectorAll("li")) {
  item.addEventListener("click", () => {
    item.classList.toggle("done");
  });
}

document.querySelector("#more").addEventListener("click", () => {
  const item = document.createElement("li");
  item.textContent = "The Sound of Waves";
  pile.append(item);
});
```

Open `http://127.0.0.1:8000/pile.html`. Click Kokoro: a line goes through it. Click it again: the line is gone. The listener changed one class, and the rule in the style element did the rest. Press the button: a third item appears, made by `createElement` and put into the tree by `append`.

Now the case that surprises. Predict, then click The Sound of Waves. Nothing happens. The loop ran once, when the page loaded, over the two items that `querySelectorAll` found at that moment. The third item was made later, and nobody gave it a listener.

Replace the loop by one listener on the list, and leave the rest:

```js
pile.addEventListener("click", (event) => {
  console.log(event.type, event.target.localName, event.currentTarget.id);
  if (event.target.matches("li")) {
    event.target.classList.toggle("done");
  }
});
```

Reload with `Ctrl+R`, press the button, and click each of the three items. All three work now, and the console (`Ctrl+Shift+K`) prints for each click:

```output
click li pile
```

`localName` is an element's name. The click happened on an `li` and bubbled up to the `ul`, where the one listener was waiting. The listener was added before the third item existed, and that does not matter: it belongs to the list, and it looks at the target anew at every click. `matches` asks whether an element fits a selector. It is needed because a click on the list's own edge, beside an item, has the `ul` as its target.

## deeper
The path of one click, on a word inside an item:

```picture
 document                    6
 └── html                    5
     └── body                4
         └── ul  id="pile"   3   a listener here: currentTarget
             ├── li
             └── li          2
                 └── em      1   the click: target
```

The target is the innermost element under the pointer, here the `em`. That is the second surprise of this page: with a slanted word inside an item, `event.target.matches("li")` is false for a click on that word. `event.target.closest("li")` is the answer. It walks from the element up the tree and gives the first element that fits the selector, or `null`.

The first surprise has a rule too. `querySelectorAll` answers with the elements that match at the moment of the call. The list it gives does not grow. A listener on the parent keeps no list, so it cannot be out of date. The same holds when a part of the page is replaced whole, which a later lesson does: listeners on the replaced elements go with them, and a listener further up stays.

An element object has one place. `append` of an element that is already in the tree moves it, and makes no copy. An element that is in no tree lives on as long as a variable holds it, like any object.

Your changes meet the four steps of the browser after the listener has returned. Ten changes in one listener are followed by one round of values, layout and paint, and no half-changed page is ever painted.

A listener runs before the default action, which is why it can cancel it. For a form, the `submit` event comes only after the browser's own checks, such as `required`, have passed.

`textContent` takes its value as plain text. A title typed as `<b>Botchan</b>` shows with all its signs, and no `b` element is made.

Where the simple story ends: not every event bubbles. `focus`, the event of the keyboard arriving at a field, stays on its element, and `event.bubbles` says which kind an event is.

## exercise
Work in `~/code/web`, with the server running and the second `pile.js` of the example.

1. In `pile.html`, make the first item `<li>Kokoro, <em>slowly</em></li>`. Predict what a click on the word slowly does, and try it. Then repair the listener with `closest`.
2. Under the list, add `<p id="left"></p>`. In `pile.js`, write a function `count()` that sets its text to `1 of 2 read`, from the number of elements in the pile with the class `done` and the number of the pile's children. Call it once at the end of the file and after every change.
3. Replace the paragraph with the button by a form with the id `add`: a label, an input with `id="title"`, `name="title"` and `required`, and a button Add. Replace the button's listener by a `submit` listener on the form. It cancels the default action, makes an item from the field's `value`, appends it, empties the field by assigning `""` to `value`, and counts.
4. Predict: you press Add with an empty field. Is an empty item added?
5. Change one thing and predict. Delete the `preventDefault` line, reload, and add Botchan. What does the pile hold a moment later, and what does the address bar say? Put the line back.
6. Type `document.querySelector("h1").remove()` into the console. Then reload. Explain both pictures.

```hint
For step 1, look at the picture of the deeper section: what is the target of a click on a slanted word? For step 5, the listener still runs first and to its end, the line that empties the field included, and then the form does what a form does. For step 6, ask what changed: the file or the tree.
```

```answer
1. Nothing happens. The target is the em, and an em does not
   match "li". With closest the listener finds the item from
   any element inside it.

pile.js at the end of step 3:

const pile = document.querySelector("#pile");
const left = document.querySelector("#left");
const form = document.querySelector("#add");
const field = document.querySelector("#title");

function count() {
  const done = pile.querySelectorAll(".done").length;
  left.textContent = `${done} of ${pile.children.length} read`;
}

pile.addEventListener("click", (event) => {
  const item = event.target.closest("li");
  if (item !== null) {
    item.classList.toggle("done");
    count();
  }
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const item = document.createElement("li");
  item.textContent = field.value;
  pile.append(item);
  field.value = "";
  count();
});

count();

And in pile.html, under the list:

  <p id="left"></p>
  <form id="add">
    <label for="title">Title</label>
    <input id="title" name="title" required>
    <button>Add</button>
  </form>

2. The page keeps no second record of what is read. The count
   is taken from the tree each time, so it cannot disagree with
   what the page shows.

4. No. Firefox shows "Please fill out this field." and sends no
   submit event, so the listener is not called.

5. The pile holds its first two items, none struck through,
   and the address ends with pile.html?title=
   The listener ran first: it added Botchan and emptied the
   field. Then the default action sent the form, with the field
   as it was by then, as a GET to the page's own address. The
   browser loaded the page anew, and the new page knows nothing
   of the old tree.

6. The heading is gone, and the reload brings it back. remove()
   changed the tree of the living page. The file on the disk
   never changed, and a reload builds the tree from the file.
```

## quiz
```quiz
q: A page's script gives a click listener to every `li` of a list when the page loads. Later the script adds a new `li`. Clicks on the new item do nothing. Why, and what is the usual cure?
a: The listeners were given to the items that existed when the loop ran. The new item was made afterwards and has none. The cure is one listener on the list itself: clicks on any item, old or new, bubble up to it, and `event.target` says which item was clicked.
```

```quiz
q: In a browser's click listener, what is the difference between `event.target` and `event.currentTarget`?
a: `event.target` is the innermost element the click happened on. `event.currentTarget` is the element whose listener is running. They differ whenever the event has bubbled up from a child to a listener on a parent.
```

```quiz
q: A page's list items contain `<em>` words. A listener on the list toggles a class `if (event.target.matches("li"))`. Clicks on the slanted words do nothing. Explain, and repair it.
a: The target of such a click is the `em`, the innermost element under the pointer, and an `em` does not match the selector `li`. `event.target.closest("li")` walks up from the target and gives the item that holds it, whatever was clicked inside.
```

```quiz
q: A script's submit listener adds the typed title to a list on the page, but it does not call `event.preventDefault()`. The new item flashes and is gone. What happened?
a: After the listener returned, the browser did the form's default action: it sent the form and loaded the answer as a new page. The new page was built from the HTML file, which never held the added item. `preventDefault()` cancels the sending.
```

```quiz
q: A script runs `const item = document.createElement("li");` and sets its text, and nothing new shows on the page. Why not, and which call is missing?
a: `createElement` makes an element object that is in no tree, and the browser draws only the tree. A call such as `list.append(item)` puts it into the tree as the last child of the list, and then it is laid out and painted.
```

```quiz
q: A script marks an item as read by adding a class to it, and never touches a colour or a line. How does the item get its new look?
a: Through CSS. The class changes what matches: a rule such as `.done { text-decoration: line-through; }` now picks the item, so the browser works out its values again and paints it. The script states what the element is, and the stylesheet decides how that looks.
```

## mistakes
- Giving a listener to every item in a loop. Items made later have none. Put one listener on the parent.
- Testing `event.target` as if it were always the element you had in mind. It is the innermost element under the pointer. Use `closest`.
- Forgetting `event.preventDefault()` in a submit listener. The form is sent, the page loads anew, and everything the script built is gone.
- Making an element and never appending it. It exists as an object and is not on the page.
- Keeping a count in a variable beside the tree. One forgotten update, and the number and the page disagree. Count from the tree when you need the number.

## recap
- Every element is an object: find it with a selector, change its text and its classes, make new ones with `createElement` and put them in with `append`.
- A script changes what an element is, by a class, and a CSS rule decides how that looks.
- An event bubbles from its target up to `document`, so one listener on a parent serves all its children, those made later included.
- `event.target` is where it happened, and `closest` finds the element you care about from there.
- `preventDefault` cancels what the browser would do by itself, such as sending a form.

## next
Next: what happens when an answer takes time, with the queue behind every listener, promises and `await`.
