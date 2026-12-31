---
id: css-flexbox
title: A row with flexbox
part: programming
order: 1010
minutes: 30
needs: [css-first-rules]
---
## idea
Blocks stack. Each `h1`, `p` and `header` starts on a new line and takes the full width, so a page of blocks is one column. A header wants the opposite: the seal, the name and the nav side by side, with the nav at the far right. The problem: put boxes in a row and say who gets the room that is left, in a way that still works when the window is narrow.

```term flex container
an element with `display: flex`. Its children, the flex items, are laid out in one row, each as wide as its content needs unless a rule says otherwise.
```

```term free space
the width of the container minus the widths of its items and the gaps between them. It can be negative: then the items are too wide together.
```

Flexbox is a rule for the free space. If it is positive, it stays empty at the end of the row, unless something claims it. An item with `flex-grow: 1` claims it, and several such items share it in proportion to their numbers. A margin set to `auto` claims it too: `margin-left: auto` on an item pushes that item, and all after it, to the right end.

If it is negative, every item shrinks, the wider ones by more, but none below the width of its longest word. `flex-wrap: wrap` on the container changes that: an item that does not fit moves to a new line.

```term gap
the space between neighbouring items of a flex or grid container. There is none before the first item or after the last.
```

```term align-items
where the items sit across the row. The start value is `stretch`: all are as tall as the tallest. `center` puts their middles on one line.
```

To give a rule to some elements and not to others of the same kind, you name them.

```term class
a name you give to elements with the attribute `class="row"`. The selector `.row`, with a dot, picks every element of that class.
```

## example
A row of three boxes with fixed sizes, so that every number can be checked. Save it as `row.html` in `~/code/web` and open it with `firefox row.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>A row</title>
  <style>
    .row { display: flex; gap: 10px; width: 600px;
           background: #cccccc; }
    .row div { background: #478061; color: white; }
    .a { width: 100px; }
    .b { width: 150px; }
    .c { width: 50px; }
  </style>
</head>
<body>
  <div class="row">
    <div class="a">a</div>
    <div class="b">b<br>b</div>
    <div class="c">c</div>
  </div>
</body>
</html>
```

`<br>` breaks the line, so box b holds two lines of text. Three green boxes stand side by side on a grey band, and the band's right half is empty. The items take 100 + 150 + 50 = 300, the two gaps 20, and the container is 600: the free space is 280. All three boxes are equally tall, though a and c hold one line each: that is `stretch`.

Predict before each change, then reload. Right-click a box and choose Inspect: the Inspector marks it and shows its width.

1. Add `flex-grow: 1;` to the `.b` rule.
2. Add `flex-grow: 1;` to `.a` as well, and make b's number 3.
3. Remove both again and add `margin-left: auto;` to `.c`.

```output
1.  a 100   b 430   c 50     b took all 280
2.  a 170   b 360   c 50     280 in four shares: 70 and 210
3.  a 100   b 150   c 50     c stands at the right end
```

In the third case the auto margin took the free space, so no box changed its size.

Now the case that surprises. Remove the margin again, and change the container's `width` from 600 to 250. The items ask for 300 and two gaps, 320 in all.

```output
a 76.7   b 115   c 38.3
```

Every box is narrower than its own `width` says. In a flex row `width` is where an item starts, not a promise. The shortage is 70, and it is taken in proportion to the starting widths: 100, 150 and 50 are 2, 3 and 1 parts of 6, so the boxes lose 23.3, 35 and 11.7. Now add `flex-wrap: wrap;` to the `.row` rule:

```output
line 1:  a 100
line 2:  b 150   c 50
```

Nothing shrinks. a and b together need 260 with their gap, which is more than 250, so b starts a new line, and c fits beside it.

## deeper
The whole method, for one row:

```picture
 1. start widths    each item: its width, or what its content needs
 2. free space      container - start widths - gaps

    free > 0        to the items with flex-grow, by their numbers;
                    else to auto margins; else it stays at the end
    free < 0        with wrap: break the row into lines that fit
                    without: shrink all, wider items by more,
                             never below the longest word

 3. across the row  align-items: stretch, or start, center, end
```

In the example the items had a `width`. Most items have none, and then the start width is what the content needs on one line: for a nav of two links, the two words and the gap.

The floor in the shrinking step explains why real rows behave unevenly. A picture with `width="64"` cannot go below 64. A nav that is itself a flex container cannot go below its row of links. A heading can go down to its longest word, by breaking its text over more lines. So in a header of seal, name and nav, a shortage is taken from the name alone.

A flex item can be a flex container. The header is a row of three items; the nav, one of them, is a row of links. Each container runs the method for its own children only, as each folder holds only its own entries.

The gap belongs to the container, not to the items, so the HTML needs no spaces between links to look right. Without `display: flex`, the space between two links is a space character from the file: one character in the current font.

`flex-direction: column` turns the whole method by a quarter: the items stack, and free space and growing are counted in height.

A narrow screen needs one more line in the head. A phone lays a page out as if its screen were about 980 pixels wide and then shrinks the picture, unless the page says that it can cope with the real width:

```html
<meta name="viewport" content="width=device-width">
```

```term viewport
the area a page is laid out in: on this PC the inside of the window, on a phone without the line above a made-up wide one.
```

## exercise
Work in `~/code/web`.

1. In `style.css`, at the end, write a `nav` rule: `display: flex`, `gap: 1rem`, `margin-left: auto`. Write a `header` rule: `display: flex`, `align-items: center`, `gap: 1rem`.
2. In `index.html` and `log.html`, add the viewport line under the charset line.
3. Predict before you reload: where do the seal, the name and the nav go, and what happened to the space between Home and Log?
4. Work out the free space. The header is 590.7 pixels wide in a wide window. Inspect the seal, the `h1` and the nav for their widths. How wide is the nav's left margin?
5. Press `Ctrl+Shift+M`: Responsive Design Mode shows the page as a small screen does. The boxes at the top hold the width and the height; type 400 for the width and press Enter. Predict first: the body has a padding of 16 on each side. Does the row still fit?
6. Now 300. Predict which item gives way, and how.
7. Change one thing and predict. Add `flex-wrap: wrap` to the `header` rule, save and reload. Which item moves, and where on its line does it stand? Leave with `Ctrl+Shift+M`.

```hint
The auto margin takes all the free space of the header's row. For step 5, the room is 400 minus the padding. For step 6, ask of each item how narrow it can become. For step 7, the item that moves keeps its auto margin.
```

```answer
The new rules in style.css:

nav {
  display: flex;
  gap: 1rem;
  margin-left: auto;
}

header {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

In both pages' head, under the charset line:

  <meta name="viewport" content="width=device-width">

3. One row: the seal, then the name, and the nav at the right
   edge, all with their middles on one line. Home and Log are
   16 pixels apart: the gap replaced the space character, which
   a flex container does not draw.

4. The seal is 64 wide, the h1 115.3 and the nav 89.4 in this
   PC's font, and the two gaps are 16 each:
   590.7 - 64 - 115.3 - 89.4 - 32 = 290. That is the nav's left
   margin.

5. Yes. The room is 400 - 32 = 368, and the items with their
   gaps need 300.7. The free space is 67.3, and the nav's margin
   shrinks to that.

6. The room is 268, less than 300.7 by 32.7. The seal cannot go
   below 64 and the nav not below its two words, so the name
   gives all of it: the h1 becomes 82.6 wide, and "My site" is
   set on two lines.

7. The nav. With wrap nothing shrinks: seal and name fill the
   first line, and the nav, the item that did not fit, starts a
   second. It stands at the right end of its line, because its
   auto margin takes the free space of that line.
```

## quiz
```quiz
q: A flex container is 500 pixels wide with a gap of 10. Its three items start at 100 pixels each, and the middle one has `flex-grow: 1`. How wide is the middle item, and why?
a: 280 pixels. The free space is 500 minus 300 for the items minus 20 for the two gaps, which is 180. The only item with `flex-grow` takes all of it: 100 + 180.
```

```quiz
q: In a flex row, one item has `margin-left: auto`. Where does it go, and what happens to the items after it?
a: It moves as far right as it can, and the items after it move with it to the right end. An auto margin claims the row's free space, so all of the empty room ends up to the left of that item.
```

```quiz
q: A flex item has `width: 200px`, but in a narrow window the Inspector shows it as 150 pixels wide. Is that a bug? Explain.
a: No. In a flex row `width` is only the size an item starts from. When the items and gaps together are wider than the container, the shortage is taken from the items in proportion to their starting widths, unless `flex-wrap: wrap` lets them move to a new line.
```

```quiz
q: A page's header is a flex row of a picture, a heading and a nav of links. In a narrow window only the heading gets narrower and breaks over two lines. Why not the other two?
a: An item cannot shrink below the smallest size its content allows. The picture has a fixed width, and the nav's row of links cannot break. The heading's text can break between words, down to its longest word, so the whole shortage is taken from the heading.
```

```quiz
q: In CSS, `display: flex` is put on each link of a nav, but the links do not form a row with gaps. What is wrong?
a: `display: flex` makes an element a container that lays out its own children. Each link became a container of its text and a block of its own. The property belongs on the parent, the nav, whose children are the links.
```

```quiz
q: What does `flex-wrap: wrap` change in the way a flex container treats items that are too wide together?
a: Without it all items stay on one line and shrink. With it nothing shrinks: the items are put on a line until the next one does not fit, and that one starts a new line. Each line then shares its own free space.
```

## mistakes
- `display: flex` on the items in place of their parent. A container lays out its children, so the property goes on the element that holds the row.
- A gap with no unit, `gap: 10`. The declaration is not valid, the browser drops it without a word, and the items touch. Write `10px` or `1rem`.
- Spaces typed between links to keep them apart. A flex container does not draw them. Use `gap`.
- Reading a flex item's `width` as fixed. It is the starting size, and a full row shrinks it.
- Expecting `margin-left: auto` to do something in a row without free space. It only shares out what is left, and nothing is.

## recap
- `display: flex` puts an element's children in a row; each starts at its own width or at what its content needs.
- The free space is the container's width minus items and gaps. Positive, it goes to `flex-grow` items or auto margins; negative, the items shrink.
- No item shrinks below its longest word or its fixed content.
- `flex-wrap: wrap` moves an item that does not fit to a new line, and then nothing shrinks.
- `gap` is the space between items, and `align-items` places them across the row.

## next
Next: grid, which lays out rows and columns at once, and the whole page with it.
