---
id: css-fluid-type
title: Type that grows, rules that nest
part: programming
order: 1040
minutes: 28
needs: [css-grid]
---
## idea
Two loose ends from the stylesheet so far. The first: a title that is right in a wide window is too big in a narrow one. A media query could switch between two sizes, but then the title jumps at one width and fits badly just before and after it. The wish is a size that follows the window smoothly and still has a least and a greatest value.

```term rem
the font size of the root element, 16 pixels unless the reader has set another in the browser. Sizes in rem follow that setting.
```

```term vw
a hundredth of the window's width. In a window 800 pixels wide, `1.5vw` is 12 pixels.
```

```term clamp()
`clamp(least, wanted, greatest)` gives the wanted value, held between the two others. `clamp(1.75rem, 1.25rem + 1.5vw, 2.25rem)` grows with the window and never leaves the range from 28 to 36 pixels.
```

The wanted value may be a sum of two units. The `vw` part makes it grow, and the `rem` part keeps the reader's own font setting in it.

The second loose end: the file has a `header` rule, a `nav` rule for the nav in the header, and soon a rule for the links in that nav. They belong together, and nothing in the file shows it.

```term nesting
writing a rule inside another rule. `header { nav { gap: 1rem; } }` means the same as `header nav { gap: 1rem; }`: the inner rule applies to matching elements inside the outer rule's elements.
```

Inside a nested rule, `&` stands for the outer selector itself. `&:hover` inside an `a` rule means `a:hover`: a link while the pointer is on it.

Nesting makes selectors longer, and length is what the second step of the cascade measures. It is time to count it exactly.

```term specificity
three numbers for a selector: how many ids it names, how many classes, and how many element names. A part with one colon, like `:hover`, counts as a class. The selector with the larger first number wins; if equal, the second decides, then the third. Only when all three are equal does the later rule win.
```

`a` is 0, 0, 1. `header nav a` is 0, 0, 3. `.shelf` is 0, 1, 0, and it beats both, because the middle number is compared first.

## example
A title that grows, and link rules nested where they belong. Save it as `type.html` in `~/code/web` and open it with `firefox type.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My shelf</title>
  <style>
    header {
      h1 { font-size: clamp(1.75rem, 1.25rem + 1.5vw, 2.25rem); }
      nav {
        a { color: #478061; &:hover { text-decoration: none; } }
      }
    }
  </style>
</head>
<body>
  <header>
    <h1>My shelf</h1>
    <nav><a href="index.html">Home</a> <a href="log.html">Log</a></nav>
  </header>
</body>
</html>
```

The two links are green, and the underline of a link goes away while the pointer is on it. Now the title. With a rem of 16, the wanted size is 20 pixels plus 1.5 hundredths of the width. Press `Ctrl+Shift+M`, and predict the size for the widths 400, 800 and 1200 before you type each. To read it, right-click the title, choose Inspect, and open the Computed tab beside the rules: it lists the final value of every property.

```output
width  400   wanted 26   font-size 28px   held at the least
width  800   wanted 32   font-size 32px
width 1200   wanted 38   font-size 36px   held at the greatest
```

The size moves only between two widths. It leaves 28 when 1.5vw passes 8 pixels, at a width of 533, and it reaches 36 when 1.5vw is 16, at 1067. Leave with `Ctrl+Shift+M`.

Now the case that surprises. Add a rule at the very end of the style element, after the closing brace of `header`, to make the links black. Predict, then reload:

```css
a { color: black; }
```

Nothing changes. The rule is yours and it is the last, and it loses: the nested rule is `header nav a`, 0, 0, 3, against 0, 0, 1. Order is only asked when the numbers are equal. Change the new rule's selector to `nav a`: 0, 0, 2, and it still loses. Now change it to `a:first-child`, which picks a link that is the first child of its parent:

```output
Home   black
Log    green
```

`a:first-child` is 0, 1, 1. Its middle number is 1 against 0, and the third number is never looked at. One class, or one part with a colon, beats any number of element names. Take the rule out again.

## deeper
What the browser does with `clamp(a, b, c)` is take the larger of a and b, and then the smaller of that and c. The values are worked out anew whenever the window changes, without any rule being matched again. A media query cannot do this: it only switches between sets of rules at one width.

```picture
 font-size
  36px |                      ..............   2.25rem
       |                  ...
       |              ...       1.25rem + 1.5vw
  28px |..............                         1.75rem
       +-------------+---------+------------- width
                    533       1067
```

The rem part matters for one reader in particular: the one who has set a larger font in the browser because small type is hard to read. Every rem grows with that setting, and a vw does not. A size in vw alone would ignore the setting, and the rem bounds of the clamp would still hold.

Nesting changes nothing in the tree and nothing in the matching. The browser reads the nested form as the long selectors: `header nav a` and `header nav a:hover`. Leave the `&` out, and the inner rule is joined with a space: `a { :hover { } }` means `a :hover`, something inside a link under the pointer, and a link holds nothing but its text.

The count explains the order of the three kinds. An id, picked with `#name`, should name one element of a page; a class names a group; an element name picks all of a kind. The narrower the pick, the more it weighs. A selector made of a hundred element names still loses to one class.

Where the simple story stops: when the outer selector is a list, such as `h1, .big { em { } }`, the nested rule counts as the most specific of the list for every element it matches, the `h1` ones too. And nesting more than two or three levels deep builds selectors so heavy that the only way to overrule them is something heavier still. Nest to show what belongs together, not as deep as the HTML goes.

## exercise
Work in `~/code/web/style.css`.

1. Your file has two `header` rules and a `nav` rule. Make them one `header` rule that holds everything the two set, with the `nav` rule nested inside it, indented two spaces. Delete the old ones. Predict before you reload: does anything on the page move?
2. Inside the nested `nav` rule, nest an `a` rule: `text-underline-offset: 0.25em`, and inside it `&:hover` with `text-decoration: none`.
3. Replace the `h1, h2` rule with an `h1` rule: `font-size: clamp(1.75rem, 1.25rem + 1.5vw, 2.25rem)`, the color from `--accent`, `margin: 0`, `line-height: 1.2`. Keep an `h2` rule with the color.
4. In Responsive Design Mode, check the title's size at 400, 800 and 1200.
5. Change one thing and predict. Make the middle value `1.25rem + 3vw`. What are the sizes at 400 and 800 now, and at which width does the title stop growing? Put `1.5vw` back.
6. Count three selectors: `header nav a`, `nav a:hover`, and `.shelf a`. If all three set the colour of one link, in any order, which wins?

```hint
For step 1, the nested nav rule is "header nav": does it pick other elements than "nav" did? For step 5, the wanted size is 20 pixels plus 3 hundredths of the width; find the width at which that is 36. For step 6, write each selector as three numbers and compare from the left.
```

```answer
style.css, the parts that changed:

h1 {
  font-size: clamp(1.75rem, 1.25rem + 1.5vw, 2.25rem);
  color: var(--accent);
  margin: 0;
  line-height: 1.2;
}

h2 {
  color: var(--accent);
}

header {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  grid-area: head;

  nav {
    display: flex;
    gap: 1rem;
    margin-left: auto;

    a {
      text-underline-offset: 0.25em;

      &:hover {
        text-decoration: none;
      }
    }
  }
}

1. Nothing moves. The only nav of the page is inside the
   header, so "header nav" picks the same element as "nav" did,
   with the same declarations. The file changed, the tree and
   the result did not.

4. 28px, 32px and 36px, as in the example.

5. At 400 the wanted size is 20 + 12 = 32px. At 800 it is
   20 + 24 = 44, held at 36px. The title stops growing where
   3vw is 16 pixels: at a width of 533.

6. header nav a   is 0, 0, 3
   nav a:hover    is 0, 1, 2
   .shelf a       is 0, 1, 1
   nav a:hover wins while the pointer is on the link: its middle
   number ties with .shelf a, and its third is larger. When the
   pointer is elsewhere it does not match at all, and .shelf a
   wins over header nav a by the middle number.
```

## quiz
```quiz
q: A CSS title has `font-size: clamp(1.5rem, 1rem + 2vw, 3rem)` and the root font size is 16 pixels. What is the size in a window 1000 pixels wide, and from which width on does it stay at its greatest value?
a: 36 pixels: 16 plus 2 hundredths of 1000, which is 20, lies between the least, 24, and the greatest, 48. It reaches 48 when 2vw is 32 pixels, at a width of 1600, and stays there in every wider window.
```

```quiz
q: A stylesheet ends with `a { color: black; }`, yet the links in the nav stay green because of an earlier rule `header nav a { color: green; }`. Why does the later rule lose?
a: Specificity is compared before order. `header nav a` names three elements, 0, 0, 3, and `a` names one, 0, 0, 1. The more specific selector wins wherever it stands; the later rule wins only when the numbers are equal.
```

```quiz
q: In CSS, which selector is more specific: `main article h2 a` or `.card`? Explain how they are compared.
a: `.card`. A selector counts as three numbers: ids, classes, element names. `.card` is 0, 1, 0 and `main article h2 a` is 0, 0, 4. The numbers are compared from the left, so one class beats any count of element names.
```

```quiz
q: In nested CSS, what is the difference between `a { &:hover { color: red; } }` and `a { :hover { color: red; } }`?
a: `&` stands for the outer selector, so the first means `a:hover`: the link itself while the pointer is on it. Without `&` the inner selector is joined with a space, `a :hover`: an element inside a link under the pointer. A link that holds only text has no such element, so nothing turns red.
```

```quiz
q: Why should a font size that grows with the window be written as `1.25rem + 1.5vw` and not as `3vw` alone?
a: A `vw` depends only on the window's width. A reader who has set a larger font size in the browser changes the rem, not the window. The rem part carries that setting into the size; a size in `vw` alone would ignore it.
```

```quiz
q: A stylesheet's `nav { gap: 1rem; }` rule is moved inside the `header` rule as a nested rule. The page has one nav, inside the header. What changes on the page, and what changes for the cascade?
a: Nothing changes on the page: `header nav` picks the same element with the same declarations. For the cascade the rule became heavier, 0, 0, 2 where it was 0, 0, 1, so a later plain `nav` rule that sets the same property would now lose to it.
```

## mistakes
- A clamp whose least is above its greatest. The size stays at the least for every width. Put the smaller value first.
- A size in `vw` only. The reader's own font setting no longer reaches it. Add a rem part.
- Nesting `nav` under `header` and keeping the old `nav` rule too. There are two rules for one thing again, and they will drift apart. Delete the old one.
- Putting a rule last and expecting it to win. A more specific selector earlier in the file still wins. Count the three numbers, or read the struck-through lines in the Inspector.
- Leaving out the `&` before `:hover` in a nested rule. The rule then means an element inside the link, and nothing happens.

## recap
- `clamp(least, wanted, greatest)` holds a value in a range; a wanted value of rem plus vw grows smoothly with the window.
- Sizes in rem follow the reader's font setting; a vw follows only the window.
- A nested rule is the long selector written inside its parent, and `&` is the parent's selector itself.
- Specificity is three numbers, ids, classes and element names, compared from the left; order decides only a tie.

## next
Next: container queries and `:has()`, rules that ask about the box a part sits in, and about what an element holds.
