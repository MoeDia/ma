---
id: css-container-has
title: Parts that fit where they are
part: programming
order: 1050
minutes: 30
needs: [css-fluid-type]
---
## idea
A media query asks about the window. But a part of a page does not live in the window: it lives in a box that some layout gave it. The same article can stand in a wide `main` and in a narrow side column of the same page, at the same window width. The question "is there room for two columns here?" has a different answer in each place, and a media query can give only one.

```term container query
`@container (width > 25rem) { rules }`: the rules inside apply to an element while its container is more than 25rem wide.
```

```term container
an element marked with `container-type: inline-size`. For any element, its container is the nearest element above it in the tree that is marked so. An element is never its own container.
```

So the browser lays out the container first, and then, knowing its width, decides which rules hold for the elements inside it.

The second tool turns a selector round. Every selector so far looks down the tree: `header nav a` starts at a `header` and ends at the link that gets the rule. Nothing could say "the header, when one of its links is under the pointer".

```term :has()
picks an element by what is inside it. `article:has(p)` is an article that holds a paragraph, and the rule goes to the article, not to the paragraph.
```

Two relatives take a list as well. `a:is(:hover, :focus-visible)` picks a link in either of the two states. `:not(.shelf)` picks what does not match.

```term :focus-visible
picks the element that the keyboard is on, when the browser shows a mark for it, as it does after Tab.
```

A state that comes and goes can be shown as a movement.

```term transition
how a property gets to a new value: `transition: rotate 0.2s` turns an element over a fifth of a second where it would otherwise jump.
```

## example
One page with two containers of different widths, and the same article in each. `<aside>` is the element for a part beside the main content. Save this as `fit.html` in `~/code/web` and open it with `firefox fit.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My shelf</title>
  <style>
    body { display: grid; grid-template-columns: 1fr 12rem;
           gap: 1rem; }
    main, aside { container-type: inline-size; }
    @container (width > 25rem) {
      article { display: grid; grid-template-columns: 6rem 1fr; }
    }
    article:has(p) h2 { color: #478061; }
  </style>
</head>
<body>
  <main>
    <article><h2>Kokoro</h2><p>Read slowly, one chapter a night.</p>
    </article>
    <article><h2>Botchan</h2></article>
  </main>
  <aside>
    <article><h2>Kokoro</h2><p>Read slowly, one chapter a night.</p>
    </article>
  </aside>
</body>
</html>
```

Press `Ctrl+Shift+M` and set the width to 1000. Predict first: the body has a margin of 8, the side column is 12rem, 192 pixels, and the gap is 16. Which articles have their title beside their text?

```output
main    776 wide   its articles: title left, text right
aside   192 wide   its article:  title above the text
```

`main` is 1000 - 16 - 192 - 16 = 776 wide, more than 25rem, which is 400. Its articles get the rule. The article in the `aside` is the same HTML under the same rule in the same window, and it does not get it: its container is 192 wide. A media query could not have told the two apart.

The titles show the second tool. Both Kokoro titles are green, and Botchan is black: that article holds no `p`, so `article:has(p)` does not pick it.

Now predict the width at which the articles in `main` give up their two columns, and try it. `main` is the window less 224, so it is 400 at a width of 624. At 600 all three articles are stacked.

Now the case that surprises. Set the width back to 1000, and in the style change the selector `main, aside` to `article`, so that the line reads `article { container-type: inline-size; }`. The articles in `main` are 776 wide, and each is a container now. Predict, then reload.

```output
main    776 wide   its articles: title above the text
```

No article gets the rule. The query asks about the container of the element that the rule would style. For an article that is the nearest marked element above it, and none is left: `main` is no longer marked, and an article is never its own container. Put `main, aside` back, and leave with `Ctrl+Shift+M`.

## deeper
Why can an element not ask about its own width? Because the rule could change the answer.

```picture
 1. lay out the container         its width is now known
 2. test the queries against it   which rules hold inside?
 3. lay out what is inside        with those rules

 a rule about the container itself would go back to step 1
```

Suppose a box could say: when I am wider than 400, make me 300 wide. At 300 the rule no longer holds, so the box is wide again, so the rule holds. The browser avoids the circle by the order above, and that order has a price. A container's width must be settled without looking at its content: it comes from outside, from the parent's layout. `main` in your page is a cell of the body's grid, so its width is given. An element that takes its width from its content, such as a link in a row, collapses to nothing when it is made a container.

The query's rules join the cascade like those of a media query: with the weight of their selector and nothing extra. An `article` rule inside `@container` is 0, 0, 1, and any `article` rule after it, or any heavier one, can overrule it.

`:has()` used to be impossible for a plain reason. To decide whether a rule holds for an element, the browser looks at the element and at what is above it, which is known when the element appears. `:has()` depends on what is below, so the browser must look at an element again whenever something inside it changes. What it weighs: the heaviest selector between its brackets is added to the count. `header:has(nav a:hover)` is the `header`, plus 0, 1, 2.

`:hover` exists only for a pointer. A person who moves through the page with Tab never hovers, so anything shown on `:hover` alone is hidden from the keyboard. `:focus-visible` is the keyboard's counterpart, and `:is(:hover, :focus-visible)` serves both.

Movement is not welcome to everyone. A reader can ask the system for less of it, and a page can listen: rules inside `@media (prefers-reduced-motion: no-preference) { ... }` hold only for readers who have not asked.

## exercise
Work in `~/code/web`.

1. In `style.css`, add `container-type: inline-size` to the `main` rule. At the end of the file write `@container (width > 25rem)` with an `article` rule inside: `display: grid`, `grid-template-columns: 6rem 1fr`, `gap: 1rem`, `align-items: baseline`.
2. Open `log.html`. Predict where Day 1 stands in a wide window. Then predict the window width at which it changes, with the body's padding of 16 on each side, and check it in Responsive Design Mode with the widths 440 and 420.
3. Open `shelf.html` in a wide window and predict before you look: do the cards change? Explain what you see from the widths of `main` and of a card.
4. Repair the cards in `shelf.css`, without touching `style.css`: add a rule with the selector `.shelf article` and `display: block`. Why does it win?
5. Inside the `header` rule, after the nested `nav` rule, add two rules: `img` with `transition: rotate 0.2s`, and `&:has(nav a:hover) img` with `rotate: -12deg`. Predict what the seal does while the pointer is on Log.
6. Change one thing and predict. Click on the page beside the text and press Tab until Log is marked. Does the seal turn? Change `a:hover` to `a:is(:hover, :focus-visible)`, reload, and press Tab again.

```hint
For step 2, main is as wide as the window less 32, up to its greatest width, and 25rem is 400 pixels. For step 3, ask which element is the container of a card. For step 4, count ".shelf article" and "article".
```

```answer
The parts of style.css that changed:

header {
  ...the declarations and the nav rule from before, then:

  img {
    transition: rotate 0.2s;
  }

  &:has(nav a:is(:hover, :focus-visible)) img {
    rotate: -12deg;
  }
}

main {
  grid-area: main;
  container-type: inline-size;
}

@container (width > 25rem) {
  article {
    display: grid;
    grid-template-columns: 6rem 1fr;
    gap: 1rem;
    align-items: baseline;
  }
}

And at the end of shelf.css:

.shelf article {
  display: block;
}

2. Day 1 stands at the left in a column of 6rem, with its words
   to the right on the same base line. main is more than 400
   wide when the window is more than 432. At 440 the days have
   two columns, and at 420 the title is above the words.

3. They do. Each title is squeezed into a column of 96 pixels
   and breaks over several lines, with the author beside it. A
   card is 271 wide, but the rule does not ask the card. The
   container of every article is main, 558.7 wide, and that is
   more than 400. For the log this is the right question,
   because a day is as wide as main. For a card it is not.

4. ".shelf article" is 0, 1, 1 and the rule in the query is
   0, 0, 1. A query adds no weight, so the class decides, and
   the cards are plain blocks again. The other three
   declarations of the query still reach the cards and do
   nothing: they only mean something in a grid.

5. The seal turns 12 degrees to the left in a fifth of a second,
   stays so while the pointer is on any link of the nav, and
   turns back when the pointer leaves.

6. With a:hover alone the seal stays still: Tab moves the
   keyboard's mark, and nothing hovers. With
   :is(:hover, :focus-visible) a link under the pointer or under
   the keys turns the seal.
```

## quiz
```quiz
q: A page uses `@container (width > 30rem)` to lay out an article in two columns. The same article appears in a wide main area and in a narrow side column, and only the one in main gets two columns. Why could a media query not do this?
a: A media query asks about the window, and both articles are in the same window, so both would get the same answer. A container query asks about the nearest container above each article: main is wider than 30rem, the side column is not.
```

```quiz
q: In CSS, `container-type: inline-size` is put on an article, and a rule inside `@container (width > 25rem)` styles `article`. The article is 600 pixels wide, yet the rule never applies. Why?
a: An element is never its own container. The query for an element is answered by the nearest marked element above it in the tree, and here there is none. Put `container-type` on the parent, or let the rule style something inside the article.
```

```quiz
q: Why does CSS not let an element ask about its own width in a container query?
a: The rules of the query could change that width, which could change whether the query holds, in a circle. So the browser first settles the container's width from outside, then tests the queries, then lays out what is inside with the rules that hold.
```

```quiz
q: What does the CSS selector `article:has(img) h2` pick, and what could selectors not do before `:has()`?
a: The `h2` headings inside every article that holds an image. Selectors without `:has()` only look at an element and what is above it. They could not pick an element by what it holds.
```

```quiz
q: A page turns its logo while a nav link matches `:hover`. A reader who moves through the links with the Tab key never sees it turn. Why, and what is the repair?
a: `:hover` is a state of the pointer, and the Tab key moves the keyboard's place without hovering anything. `:focus-visible` picks the element the keyboard is on. `a:is(:hover, :focus-visible)` matches in either case.
```

```quiz
q: A rule `article { display: grid; }` stands inside an `@container` block, and a rule `.shelf article { display: block; }` stands in another stylesheet. Which wins for an article inside an element of class `shelf`, when the query holds?
a: `.shelf article`. A rule in a container query has only the weight of its selector, 0, 0, 1 here, and the query adds nothing. `.shelf article` is 0, 1, 1, and the class decides before the order of the files is looked at.
```

## mistakes
- `@container` with no `container-type` on anything above the element. No container is found, and the rules never apply.
- `container-type` on the element that the rule should style. An element asks about the container above it, never about itself. Mark the parent.
- A container query written for one page, with a bare `article` selector, in a file that every page loads. It reaches every article under any container. Check the other pages.
- A `:hover` effect with no `:focus-visible` beside it. It does not exist for a keyboard.
- `nav a:hover img` to turn the seal. That picks an image inside the link, and there is none. `:has()` on the header reaches the seal beside the nav.

## recap
- A container query asks about the width of the nearest marked element above the styled one, not about the window.
- The container's width is settled first and from outside; an element is never its own container.
- `:has()` picks an element by what is inside it, so a rule can go to a parent or to a neighbour's parent.
- `:is()` takes a list of alternatives; `:hover` with `:focus-visible` serves pointer and keyboard.
- A `transition` shows a change of state as a short movement, and some readers ask for none.

## next
Next: from text to pixels, the steps by which the browser turns the tree and the rules into the picture on the screen.
