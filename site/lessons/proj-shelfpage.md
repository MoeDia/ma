---
id: proj-shelfpage
title: Project: a shelf page by hand
part: programming
order: 1030
minutes: 35
needs: [css-grid]
---
## idea
Your site has two pages and no place for the books you read. This project adds a third: a shelf, with one card for each book. Two cards fit side by side in a wide window, and one in a narrow one. With what you know you would write a grid of two columns and a media query that turns it into one. The trouble with that: the numbers in the query depend on the width of the body, the padding and the gap, and each of them can change. The problem is a grid that works out its own number of columns from the room it has.

You have every other part: the frame of a page, the named parts, `article`, a class, the box model, a grid, custom properties and the cascade. One new piece does the counting.

```term repeat(auto-fill, minmax(14rem, 1fr))
a value for `grid-template-columns`. It makes as many columns as fit when each is at least 14rem wide, and then shares the width equally among them, because each may grow to `1fr`.
```

The count follows from the method of the last lesson. With a width W, a gap g and a least column width m, n columns need n times m and n - 1 gaps. The largest n that fits is (W + g) / (m + g), rounded down. Each column is then (W - (n - 1) times g) / n wide.

Build the page in four pieces, and look at it after each one.

1. The frame: a new file `shelf.html` with the head of `index.html`.
2. The parts: the header with the seal, a nav of three links, `main`, the footer.
3. The cards: three `article` elements in `main`, each a title and an author.
4. The looks: a second stylesheet, `shelf.css`, loaded after `style.css`.

`style.css` stays as it is. The shelf page loads both files, and the browser reads them as one list of rules, in the order of the `link` elements. So `shelf.css` can read the colours that `style.css` set on `:root`, and where both set the same property with equal selectors, the later file wins.

## example
Two cards alone, to see the counting. Save this as `cards.html` in `~/code/web` and open it with `firefox cards.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Cards</title>
  <style>
    .shelf {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(14rem, 1fr));
      gap: 1rem;
    }
    article { border: 2px solid #478061; padding: 0 1rem; }
  </style>
</head>
<body>
  <main class="shelf">
    <article><h2>Kokoro</h2><p>Natsume Soseki</p></article>
    <article><h2>The Tale of Genji</h2><p>Murasaki Shikibu</p></article>
  </main>
</body>
</html>
```

Press `Ctrl+Shift+M` for Responsive Design Mode and set the width to 700. The body has the browser's margin of 8 on each side, so `main` is 684 wide. A rem is 16 pixels: m is 224 and g is 16. (684 + 16) / 240 is 2.9, so two columns fit, each (684 - 16) / 2 = 334 wide. Predict the columns for a width of 400, and for 1000, before you type each number.

```output
width  400   main 384   1 column  of 384
width  700   main 684   2 columns of 334
width 1000   main 984   4 columns of 234
```

At 1000 comes the case that surprises. Four columns fit, and there are only two cards. The two cards stand at the left, 234 wide each, and half of the row is empty: `auto-fill` makes every column that fits, with or without a card in it. Both cards are equally tall, though only the longer title needs two lines at that width: a row has one height. Change `auto-fill` to `auto-fit`, reload, and the empty columns are given a width of nothing: the two cards share the row, 484 each. Put `auto-fill` back, and leave with `Ctrl+Shift+M`.

A grid changes where boxes stand and never the order of the tree. This prints the words in the order in which a screen reader meets them:

```bash
grep -o -E '<h2>[^<]*|<p>[^<]*' cards.html | cut -d '>' -f 2
```

```output
Kokoro
Natsume Soseki
The Tale of Genji
Murasaki Shikibu
```

## deeper
On the shelf page three grids and one flex row are at work, each inside a cell of the one above:

```picture
 body               grid: three rows, head / main / foot
 ├── header         its cell: head       itself a flex row
 │   └── nav        a flex item          itself a flex row
 ├── main.shelf     its cell: main       itself a grid of cards
 │   ├── article    a cell of the shelf
 │   ├── article
 │   └── article
 └── footer         its cell: foot
```

Every container lays out its own children and nothing further down. The body's grid gives `main` a box. The shelf's grid shares that box among the cards and does not know how it came about.

That decides the number of columns on your page. The room is not the window. It is the width of `main`, and the body is never wider than `66ch` with its padding inside: 558.7 pixels of content in this PC's font. (558.7 + 16) / 240 is 2.39, so the shelf has two columns of 271.35 in every wide window, however wide. Three columns would need 3 times 224 and two gaps, 704 pixels.

The cards are taller than their words need. `main` is the `1fr` row of the page, so in a tall window it is higher than three cards, and a grid stretches its rows to fill its own height. Each row then stretches its cards.

Two stylesheets are one cascade. The rule `article { border: ... }` in `shelf.css` and the rules in `style.css` are matched against the same tree, and for a property that both set, the order of the `link` elements is the order of the rules. This is also why `var(--accent)` works in a file that never sets it: the value lives on the `html` element of the page, not in a file.

The limit of this page: the border follows `--accent`, so the cards change with the dark colours. The seal does not, because its colour is inside the picture's own file.

## exercise
Work in `~/code/web`. Look at the page in Firefox after each piece.

1. Piece 1: `nvim shelf.html`. Write the frame with the head of `index.html`, and the title `Shelf`. Under the `style.css` link add a second link, to `shelf.css`.
2. Piece 2: copy the header and the footer of `index.html`. In the nav add a third link: Shelf, to `shelf.html`.
3. Piece 3: in `main`, write three `article` elements, each with an `h2` for the title and a `p` for the author: Kokoro by Natsume Soseki, The Tale of Genji by Murasaki Shikibu, The Sound of Waves by Yukio Mishima. Give `main` the class `shelf`.
4. Piece 4: predict first. `shelf.css` will read `var(--accent)` and never set it. Will the borders be green? Then write `shelf.css`: the `.shelf` rule of the example, and an `article` rule with `border: 2px solid var(--accent)` and `padding: 0 1rem`.
5. Predict the number of columns in Responsive Design Mode at the widths 700 and 400, then try them. At 400 the body's content is 400 - 32 wide.
6. Change one thing and predict. Add `h2 { color: var(--text); }` at the end of `shelf.css`. Which headings change, and on which pages? Then swap the two `link` lines in `shelf.html` and reload. Undo both.
7. Add the Shelf link to the nav of `index.html` and of `log.html`, after Log.

```hint
A custom property set on :root is inherited by every element of the page, whichever file a rule stands in. For step 5, put W = 558.7 and then W = 368 into (W + 16) / 240. For step 6: equal selectors, so the later rule wins, and the later file holds the later rules.
```

```answer
shelf.html:

<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width">
  <title>Shelf</title>
  <link rel="stylesheet" href="style.css">
  <link rel="stylesheet" href="shelf.css">
</head>
<body>
  <header>
    <img src="seal.svg" alt="My green seal" width="64" height="64">
    <h1>My site</h1>
    <nav><a href="index.html">Home</a> <a href="log.html">Log</a>
      <a href="shelf.html">Shelf</a></nav>
  </header>
  <main class="shelf">
    <article>
      <h2>Kokoro</h2>
      <p>Natsume Soseki</p>
    </article>
    <article>
      <h2>The Tale of Genji</h2>
      <p>Murasaki Shikibu</p>
    </article>
    <article>
      <h2>The Sound of Waves</h2>
      <p>Yukio Mishima</p>
    </article>
  </main>
  <footer>
    <p>Made by hand in Neovim.</p>
  </footer>
</body>
</html>

shelf.css:

.shelf {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(14rem, 1fr));
  gap: 1rem;
}

article {
  border: 2px solid var(--accent);
  padding: 0 1rem;
}

4. Yes. style.css sets --accent on :root, the article inherits
   it, and it does not matter which file the rule that reads it
   stands in.

5. At 700: the body is at its widest, main is 558.7, and
   574.7 / 240 = 2.39: two columns of 271.35, with the third
   card alone in a second row. At 400: 384 / 240 = 1.6: one
   column of 368, three cards in a stack.

6. The three titles on the shelf page take the text colour.
   "h2" in shelf.css and "h1, h2" in style.css are equally
   specific, and shelf.css is linked later. Home and Log do not
   change: they never load shelf.css. With the link lines
   swapped, style.css is the later file, and the titles are
   green again.

7. In both pages the nav ends:
   <a href="log.html">Log</a> <a href="shelf.html">Shelf</a></nav>

To see which stylesheets each page loads:
grep -o 'href="[a-z]*\.css"' *.html
```

## quiz
```quiz
q: A CSS grid has `grid-template-columns: repeat(auto-fill, minmax(200px, 1fr))` and `gap: 20px`, and it is 700 pixels wide. How many columns does it have, and how wide is each?
a: Three columns of 220 pixels. n columns need n times 200 and n - 1 gaps: three need 640, four would need 860. (700 + 20) / (200 + 20) is 3.27, rounded down to 3. The width left after two gaps is 660, shared equally: 220 each.
```

```quiz
q: A page loads `style.css` and then `shelf.css`. `shelf.css` uses `var(--accent)` but never sets `--accent`. Why does it still get a colour?
a: The browser reads all stylesheets of a page into one list of rules and matches them against one tree. `style.css` sets `--accent` on `:root`, the `html` element, and custom properties are inherited by every element below it. The value belongs to the page's tree, not to a file.
```

```quiz
q: Two stylesheets linked from one page both hold a rule `h2 { color: ... }` with different colours. Which colour does the heading get, and how can you turn the result round without editing either file?
a: The one from the file that is linked later. Equal selectors are equally specific, so the later rule wins, and the order of the `link` elements is the order of the rules. Swapping the two `link` lines in the HTML turns the result round.
```

```quiz
q: A grid of cards uses `repeat(auto-fill, minmax(14rem, 1fr))`. The window is very wide, but the grid never shows more than two columns. What should you look at?
a: The width of the grid container itself, not the window. The columns are counted from the room the container has. If a parent limits it, for example a body with `max-width`, the count stops growing however wide the window becomes.
```

```quiz
q: In a CSS grid with `repeat(auto-fill, minmax(14rem, 1fr))`, two cards sit in a container where four columns fit. Half of the row is empty. Why, and which word changes it?
a: `auto-fill` makes every column that fits, whether or not there is a card for it, so the two cards take two of four columns. `auto-fit` gives the empty columns no width, and the cards that exist share the whole row.
```

## mistakes
- Writing `--accent: #478061` again in `shelf.css`. There are then two places to change, and the dark colours no longer reach the cards. Read the colour with `var(--accent)`.
- Forgetting the dot. `shelf { ... }` picks elements named `shelf`, there are none, and nothing changes. A class is picked with `.shelf`.
- Counting columns from the window's width. The grid shares the width of its own container. Inspect `main` and use its width.
- Linking `shelf.css` before `style.css` and wondering why a rule in it loses. Of two equal rules the later one wins: link the more special file last.
- Copying the nav without the third link. The shelf page is then missing from its own nav. Every page carries the whole nav.

## recap
- `repeat(auto-fill, minmax(m, 1fr))` makes as many columns of at least m as fit, and shares the width equally among them.
- The count is (W + gap) / (m + gap), rounded down, where W is the width of the grid container, not of the window.
- Containers nest: each lays out its own children inside the box its parent gave it.
- All stylesheets of a page form one cascade, in the order of their `link` elements.
- A custom property belongs to the tree, so any file's rules can read it.

## next
Next: type that grows with the window, rules nested inside rules, and specificity counted exactly.
