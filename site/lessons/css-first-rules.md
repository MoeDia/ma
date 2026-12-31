---
id: css-first-rules
title: A first stylesheet
part: programming
order: 1000
minutes: 30
needs: [html-links-images]
---
## idea
Your HTML says what each part is. How the page looks was decided so far by a small stylesheet built into the browser. The problem: you want to decide the looks yourself, once, for every page of the site, without touching the HTML.

```term CSS
the language of a page's looks: a list of rules that the browser matches against the tree of elements.
```

```term rule
a selector and, in braces, one or more declarations: `h1 { color: green; }`.
```

```term selector
the part before the braces. It picks the elements a rule applies to: `h1` picks every `h1`, `nav a` every `a` inside a `nav`, and `h1, h2` both kinds.
```

```term declaration
one property and its value, ended by a semicolon: `color: green;`.
```

For each element the browser collects the rules whose selector matches it and takes the value of every property from them. Two things can happen that need a rule of their own. No rule may give a property to this element. Or several may.

```term inherit
to take a property's value from the parent element. Properties of text do it: `color`, the font, `line-height`. Properties of the box do not: `background`, `margin`, `padding`.
```

```term cascade
the order in which one declaration wins over the others: your stylesheet beats the browser's own; then the more specific selector beats the less specific; then the later rule beats the earlier.
```

A value can be given a name. Names that begin with two dashes are yours.

```term custom property
a value named by you, like `--accent: #478061`, and read with `var(--accent)`. It inherits, so one set on `:root`, the `html` element, is known in the whole tree.
```

```term stylesheet
a file of CSS rules, such as `style.css`. A page joins it with `<link rel="stylesheet" href="style.css">` in its head, and the browser fetches it with a request of its own.
```

A `<style>` element in the head holds rules for its own page only. One file shared by all pages means one line to change.

## example
Save this page as `~/code/web/try.html` and open it with `firefox try.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My shelf</title>
  <style>
    :root { --text: #252525; --bg: #f5f5f5; --accent: #478061; }
    body { background: var(--bg); color: var(--text); }
    h1 { color: var(--accent); }
  </style>
</head>
<body>
  <h1>My shelf</h1>
  <p>Read slowly, <a href="index.html">one chapter</a> a night.</p>
</body>
</html>
```

Before you look, predict the colour of four things: the page, the heading, the paragraph, and the link inside the paragraph.

- The page is pale grey, `#f5f5f5`, from the `body` rule.
- The heading is green, `#478061`, from the `h1` rule.
- The paragraph is near black, `#252525`, though no rule names it.
- The link is blue and underlined.

No rule of yours names `p`. The browser's stylesheet gives `p` its space above and below and says nothing about its colour, so the paragraph inherits the colour of its parent, `body`. The heading would inherit it too, but a rule gives it a colour of its own.

The link is the case that surprises. It sits inside the paragraph, and still it is blue. Inheriting is what happens when no rule at all gives the property. For links the browser's own stylesheet has a rule with a colour, and any matching rule beats inheriting, however far down the cascade it stands. Add a rule of your own to the style element, save, and reload with `Ctrl+R`:

```css
a { color: var(--accent); }
```

Now two rules give a colour to the link, yours and the browser's. Yours wins by the first step of the cascade, and the link is green.

Open the Inspector with `Ctrl+Shift+C` and click the link. The panel beside the tree lists every rule that matches the element, the winner on top, and each declaration that lost is struck through. To see the page with the browser's stylesheet alone, press `Alt` for the menu bar, then View, Page Style, No Style.

## deeper
A rule does not paint anything. The browser walks the tree, and for every element it works out one value for every property: from the winning declaration, or from the parent, or the property's starting value. Then it draws.

Every element is drawn as a box, and four properties give the box its size:

```picture
 +--------------------- margin ---------------------+
 |   +---------------- border -----------------+    |
 |   |   +----------- padding ------------+    |    |
 |   |   |                                |    |    |
 |   |   |   content: width and height    |    |    |
 |   |   |                                |    |    |
 |   |   +--------------------------------+    |    |
 |   +-----------------------------------------+    |
 +--------------------------------------------------+
```

`width` and `max-width` measure the content. Padding is room inside the box, in its background. Margin is room outside it, where the parent shows through.

The exercise gives `body` three such lines, and their result can be worked out. `max-width: 66ch` lets the content be at most 66 times the width of the digit 0, about 591 pixels in this PC's font. `padding: 1rem` adds the root's font size, 16 pixels, on every side: the box is 623 wide. `margin: 0 auto` sets no margin above and below, and `auto` left and right, which means "share what is left". In a window 1000 pixels wide, 377 are left, so each side gets about 189 and the body is centred. A line of 66 characters is easy to read, which is why the limit is counted in `ch`.

One special rule: the background of `body` spreads over the whole window, though the body's box is narrower.

`@media (prefers-color-scheme: dark) { ... }` holds rules that count only while the condition is true: the system asks for dark pages. On this PC it always does. The rules inside take part in the cascade like any others. A dark `:root` rule has the same selector as the light one, so it wins only by standing later in the file.

Specificity, counted roughly for now: a selector with two element names, such as `header h1`, is more specific than one with a single name, and it wins wherever it stands. A later lesson counts exactly.

## exercise
Work in `~/code/web`.

1. Write `style.css` with four rules. A `:root` rule names three colours: `--bg` as `#f5f5f5`, `--text` as `#252525`, `--accent` as `#478061`. A `body` rule: background from `--bg`, color from `--text`, `max-width: 66ch`, `margin: 0 auto`, `padding: 1rem`, `line-height: 1.6`. An `h1, h2` rule with the color from `--accent`. An `a` rule with the same color.
2. In `index.html` and in `log.html`, add `<link rel="stylesheet" href="style.css">` inside head, under the title. Predict the colour of the footer's line and of the slanted words, then reload and click to Log.
3. Give the site a dark look. Between the `body` rule and the `h1, h2` rule, add the block below. Predict what changes, and whether the seal changes.
4. In the Inspector (`Ctrl+Shift+C`), above the list of rules, are a sun and a moon: they make the page believe that the system is light or dark. Press each.
5. Change one thing and predict. Move the `@media` block to the very top of the file. Reload. Then put it back.
6. Three predictions about the cascade. Add `h1 { color: var(--text); }` at the end of the file, and reload. Move that rule to the top of the file, and reload. Change its selector to `header h1`, and reload. Then delete it.

```css
@media (prefers-color-scheme: dark) {
  :root { --bg: #000000; --text: #cccccc; --accent: #62b086; }
}
```

```hint
The footer's p and the em have no colour rule: where does their colour come from? The seal is a picture with its colours in its own file. For steps 5 and 6, run the cascade's steps in order: whose rule, how specific, which is later.
```

```answer
style.css at the end:

:root {
  --bg: #f5f5f5;
  --text: #252525;
  --accent: #478061;
}

body {
  background: var(--bg);
  color: var(--text);
  max-width: 66ch;
  margin: 0 auto;
  padding: 1rem;
  line-height: 1.6;
}

@media (prefers-color-scheme: dark) {
  :root { --bg: #000000; --text: #cccccc; --accent: #62b086; }
}

h1, h2 {
  color: var(--accent);
}

a {
  color: var(--accent);
}

2. Both have the text colour. Neither has a rule for color, so
   each inherits it: the footer's p from footer, which inherits
   from body, and the em from its paragraph. Both pages look the
   same, from one file.

3. The page turns black, the text light grey, and the headings
   and links a lighter green. Only the three custom properties
   changed; every rule that reads them followed. The seal stays
   as it was: its green is written in seal.svg, and a rule for
   the page does not reach into a picture.

5. The page is pale again. Both :root rules always match, with
   the same selector, and now the light one stands later, so it
   wins. A dark block has to come after the rule it replaces.

6. At the end: the h1 has the text colour. The new rule and
   "h1, h2" are equally specific, and the later one wins.
   At the top: green again, for the same reason turned round.
   As "header h1" at the top: the text colour. Two element names
   are more specific than one, and that is decided before the
   order is looked at.
```

## quiz
```quiz
q: A stylesheet has `body { color: #252525; }` and no rule for `p` or `a`. The paragraphs get that colour, but the links inside them stay blue. Why?
a: A paragraph has no colour from any rule, so it inherits the colour from its parent. A link does have a rule: the browser's built-in stylesheet gives links a colour. Any rule that matches the element beats inheriting. Only a rule of your own for `a` changes it.
```

```quiz
q: In CSS, two rules set the colour of the same heading: `h1 { color: green; }` first and `h1 { color: black; }` further down the file. Which wins, and what changes if the first is written `header h1`?
a: With equal selectors the later rule wins: black. As `header h1` the first rule is more specific, two element names against one, and specificity is decided before order: green, though it stands earlier.
```

```quiz
q: A page's body has `max-width: 600px`, `padding: 20px` and `margin: 0 auto`, and the window is 1000 pixels wide. How wide is the body's box with its padding, and how much margin is on each side?
a: 640 pixels: `max-width` measures the content, and the padding of 20 on each side is added. 360 pixels are left, and `auto` on the left and right margins shares them: 180 on each side, so the body is centred.
```

```quiz
q: In CSS, why is a custom property such as `--accent` usually set on `:root`, and how does an `h2` deep in the page get its value?
a: `:root` is the `html` element, the top of the tree, and custom properties inherit. Every element takes the value from its parent, all the way down, so `var(--accent)` can be read anywhere on the page. Changing it in one place changes every rule that reads it.
```

```quiz
q: A stylesheet has a dark colour block, `@media (prefers-color-scheme: dark) { :root { ... } }`, at the top and the plain `:root` rule below it. On a dark system the page still shows the light colours. Why?
a: The rules inside `@media` join the cascade like any others when the condition is true. Both `:root` rules match with the same specificity, so the later one wins, and that is the light one. The dark block must stand after the rule it replaces.
```

```quiz
q: Which CSS properties does an element inherit from its parent when no rule sets them, and which not? Give two of each and the reason behind the split.
a: Properties of text inherit, such as `color`, the font and `line-height`: text inside a part should look like the text around it. Properties of the box do not, such as `background`, `margin`, `padding` and `border`: a border on a section should not appear again on every paragraph inside it.
```

## mistakes
- A missing semicolon between two declarations. The first swallows the second and both are lost, with no message. End every declaration with `;`.
- `var(accent)` without the two dashes. The name must match letter for letter: `var(--accent)`.
- `href="Style.css"` when the file is `style.css`. The request gets a 404, the page comes out plain, and nothing on it says why. Compare the href with what `ls` shows.
- Fighting the cascade by writing a rule twice. When a rule seems ignored, another one won. The Inspector shows which, struck through.
- Expecting `background` or `padding` to pass down to the children. Only properties of text inherit.

## recap
- CSS is rules; each has a selector that is matched against the tree, and declarations for the elements it picks.
- When several rules set one property, the cascade decides: yours over the browser's, then the more specific, then the later.
- When no rule sets it, properties of text are inherited from the parent; properties of the box are not.
- Every element is a box: content, then padding, border and margin around it.
- Custom properties on `:root` name the site's values once; a media query swaps them for dark.

## next
Next: flexbox, the rule by which a row of boxes shares its room.
