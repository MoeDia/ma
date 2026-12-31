---
id: css-grid
title: The whole page on a grid
part: programming
order: 1020
minutes: 30
needs: [css-flexbox]
---
## idea
Flexbox shares out one direction: the width of a row. A whole page has two. The footer should sit at the bottom of the window even when the page is short, and a side column should keep its width from the top of the page to the bottom. In a flex row each line shares its own room and knows nothing of the next. The problem: lay boxes out in rows and columns at once, where every row has one height and every column one width.

```term grid container
an element with `display: grid`. You describe its rows and columns, and its children are placed in the cells.
```

```term track
one row or one column of a grid. `grid-template-columns: 150px 1fr` makes two column tracks; `grid-template-rows` makes the rows.
```

A track's size can be given in three ways. A length such as `150px` is fixed. `auto` fits the content of the track. `fr` is a share of what is left.

```term fr
one share of a grid's free space. The fixed and `auto` tracks and the gaps are taken off first; the rest is divided among the `fr` tracks by their numbers, so `1fr 3fr` gives a quarter and three quarters.
```

`grid-template-areas` draws the page as a map in words. Each quoted string is one row and each word in it one cell. The same word in neighbouring cells makes one bigger area.

```term grid area
a named block of cells in the map, like `top`. A child is put there with `grid-area: top`.
```

For the rows to have room to share, the container needs a height. `min-height: 100dvh` makes it at least as tall as the window.

```term dvh
a hundredth of the height of the window as it is now. `100dvh` is the whole window.
```

A grid places boxes by name, not by their order in the file. The tree keeps its order, and a screen reader reads the tree. So write the HTML in the order in which it makes sense, and let the map decide where things stand.

## example
A page of three rows and two columns. Save it as `grid.html` in `~/code/web` and open it with `firefox grid.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>A grid</title>
  <style>
    body {
      margin: 0;
      display: grid;
      grid-template-areas:
        "top    top"
        "side   middle"
        "bottom bottom";
      grid-template-columns: 150px 1fr;
      grid-template-rows: 50px 1fr auto;
      min-height: 100dvh;
    }
    header { grid-area: top; background: #478061; }
    nav { grid-area: side; background: #cccccc; }
    main { grid-area: middle; }
    footer { grid-area: bottom; background: #cccccc; }
  </style>
</head>
<body>
  <header>My shelf</header>
  <nav>Books</nav>
  <main>Read slowly, one chapter a night.</main>
  <footer>Written by hand.</footer>
</body>
</html>
```

A green band lies across the top and a grey one across the bottom of the window, with a grey column on the left between them. In a window that is 800 wide and 400 high inside, the boxes measure:

```output
header   800 wide   50 high
nav      150 wide  328 high
main     650 wide  328 high
footer   800 wide   22 high
```

The rows first: 50 is fixed, and `auto` gives the footer the height of its one line, 22. The window is 400 high, so the `1fr` row gets 400 - 50 - 22 = 328. The columns: 150 is fixed, and `1fr` gets the other 650. Your window has other sizes; the Inspector shows a box's size when you point at its element.

Predict each change, then reload:

1. `grid-template-columns: 1fr 3fr;`
2. The same, and `gap: 20px;` in the body rule.

```output
1.  nav 200 wide   main 600 wide
2.  nav 195 wide   main 585 wide   both 288 high
```

With a gap, 20 comes off the width before it is shared: 780 in four shares. Two gaps of 20 come off the height: 400 - 50 - 22 - 40 = 288.

Now the case that surprises. Take the gap out again, and in the map swap the first string with the last, so that `"bottom bottom"` is the first row. Do not touch the HTML.

```output
footer   at the top      800 wide   50 high
header   at the bottom   800 wide   22 high
```

"Written by hand." now stands at the top of the page, though the footer is the last element in the file. The map decides the place. The row sizes stayed with their positions, so the first row is still the one of 50. And the tree did not change: a screen reader still reads the header first.

## deeper
The method for the tracks of one direction:

```picture
 height of the container                      400
   - fixed tracks                             - 50
   - auto tracks (what their content needs)   - 22
   - gaps                                     -  0
                                              ----
 free space                                    328
   shared among the fr tracks by their numbers
```

It is the free space of flexbox again, with one difference: the result holds for a whole track. Every cell in a row has that row's height, and every cell in a column that column's width.

`min-height` is a least, not a limit. If the content of the `auto` and `fr` rows needs more than the window has, the container grows and the page scrolls. `height: 100dvh` would fix the box at the window's height, and longer content would spill out below it.

The height has a catch, which comes from the box model. `min-height` measures the content, and padding is added outside it. A body with `min-height: 100dvh` and `padding: 1rem` is 32 pixels taller than the window, and a page with three lines on it scrolls. `box-sizing: border-box` changes what the size properties measure: the box up to its border, padding included. It changes every size property of that element, so a `max-width` of `66ch` then includes the padding too, and the text column gets 32 pixels narrower.

Inside a grid container the margins of the children stay inside their cells. In a plain stack of blocks, the margin above a first paragraph pokes out through the top of its parent; in a cell it counts as part of the cell's content. That is why your footer is taller in the grid than it was before.

A child whose `grid-area` names a word that the map does not have is not an error. The browser adds a row and a column outside your map and puts the child there, which squeezes everything else.

Grid and flexbox work together. The page is a grid; the header, one of its cells, is a flex row.

## exercise
Work in `~/code/web/style.css`.

1. In the `body` rule, add `display: grid` and `grid-template-areas` with three rows of one column: `"head"`, `"main"` and `"foot"`. Add `grid-template-rows: auto 1fr auto` and `min-height: 100dvh`.
2. At the end of the file, write three rules: `header` with `grid-area: head`, `main` with `grid-area: main`, `footer` with `grid-area: foot`.
3. Predict before you reload `index.html`, which is short: where does the footer sit, and can the page be scrolled?
4. Add `box-sizing: border-box` to the body rule. Predict two things: the scrolling, and the width of the text.
5. Press `Ctrl+Shift+M` and set the size to 1000 by 500. The header is 94.1 high and the footer 57.6. Work out the height of main, then check it in the Inspector.
6. Change one thing and predict. Set the height to 200: the text no longer fits. What does the page do? Leave with `Ctrl+Shift+M`.

```hint
The body's padding is 16 on every side. For step 5, take the padding off the 500 first, then the two auto rows. For step 6: min-height is a least.
```

```answer
The body rule at the end:

body {
  background: var(--bg);
  color: var(--text);
  max-width: 66ch;
  margin: 0 auto;
  padding: 1rem;
  line-height: 1.6;
  display: grid;
  grid-template-areas: "head" "main" "foot";
  grid-template-rows: auto 1fr auto;
  min-height: 100dvh;
  box-sizing: border-box;
}

And at the end of the file:

header {
  grid-area: head;
}

main {
  grid-area: main;
}

footer {
  grid-area: foot;
}

(The file now has two header rules, one for the row and one for
the area. Both apply: they set different properties.)

3. The footer sits at the bottom, and the page scrolls a little:
   it is the window's height plus 32 pixels of padding.

4. The scrolling stops: the padding now counts inside the 100dvh.
   The text column gets narrower, from 590.7 pixels to 558.7,
   because max-width includes the padding now as well.

5. 500 - 32 = 468 for the three rows.
   468 - 94.1 - 57.6 = 316.3 for main, the 1fr row.

6. The body grows to 282.9 pixels, as much as the content needs,
   and the page scrolls. The 1fr row cannot be smaller than its
   content, and min-height does not stop the body from growing.
```

## quiz
```quiz
q: A CSS grid container is 600 pixels high and has `grid-template-rows: 80px 1fr auto`. The content of the last row is 40 pixels high. How high is the middle row, and how is that worked out?
a: 480 pixels. The fixed track takes 80 and the `auto` track the 40 its content needs. No gap is set, so 600 - 80 - 40 = 480 is free, and the single `fr` track gets all of it.
```

```quiz
q: A grid has `grid-template-columns: 1fr 2fr` and `gap: 30px`, and it is 630 pixels wide. How wide are the two columns?
a: 200 and 400. The gap comes off first: 630 - 30 = 600. That is three shares of 200; the first column gets one and the second two.
```

```quiz
q: In a page laid out with `grid-template-areas`, the footer element comes last in the HTML but is drawn at the top of the page. How can that be, and in which order does a screen reader meet the parts?
a: A grid places each child in the area its `grid-area` names, wherever that area is in the map; the order in the file plays no part. The tree is unchanged, and a screen reader follows the tree, so it still reads the footer last.
```

```quiz
q: A page's body has `min-height: 100dvh` and `padding: 1rem`. The page holds three short lines, yet it scrolls a little. Why, and which declaration stops it?
a: `min-height` measures the content of the box, and the padding is added around it, so the body is the window's height plus the padding above and below. `box-sizing: border-box` makes the size include the padding, and the body is exactly as tall as the window.
```

```quiz
q: What is the difference between `min-height: 100dvh` and `height: 100dvh` on a page's grid container when the content is taller than the window?
a: `min-height` is a least: the container grows with its content and the page scrolls. `height` fixes the size: the content that does not fit spills out past the container's edge.
```

```quiz
q: In CSS grid, a child has `grid-area: sidebar`, but the map in `grid-template-areas` only has the words `top`, `side` and `bottom`. What does the browser do?
a: It reports nothing. It makes an extra row and an extra column outside the map and places the child there, and the other tracks get less room. The page looks squeezed, and the cure is to make the two names match.
```

## mistakes
- A name in `grid-area` that the map never draws. The browser adds a row and a column for it, and the page is squeezed. Check that the names match.
- `grid-template-areas: "head main foot"` as one string. That is one row of three columns, side by side. Each row needs its own quotes.
- `1fr` rows in a container with no height. With nothing to share, the row is as high as its content. Give the container `min-height`.
- `min-height: 100dvh` with padding and without `box-sizing: border-box`. The page scrolls by the padding.
- Changing the order of things with the map while the HTML stays in an order that makes no sense when read aloud. Order the HTML for the listener, then place the boxes.

## recap
- A grid has row and column tracks; every cell of a track shares its size.
- Fixed and `auto` tracks and gaps are taken off first; `fr` tracks share the rest by their numbers.
- `grid-template-areas` is a map in words, and `grid-area` puts a child into a named area, whatever its place in the file.
- `min-height: 100dvh` gives the rows a window's height to share and still lets the page grow.
- `box-sizing: border-box` makes sizes include the padding.

## next
Next: a project, a page of book cards on a grid that works out its own number of columns.
