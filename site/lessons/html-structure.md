---
id: html-structure
title: The parts of a page
part: programming
order: 980
minutes: 24
needs: [html-first-page]
---
## idea
Your page is a tree with two branches under `body`: a heading and paragraphs. A real page has more: a top with the site's name, a way around the site, the content itself, a line at the end. To the browser so far they would all be paragraphs. The problem: the tree does not say which branch is which, so nothing that reads the tree can find "the content" or "the way around".

Five elements name the big branches.

- `<header>` is the top: the site's name, often the nav.
- `<nav>` holds the main ways around the site.
- `<main>` is what this page is about. A page has one.
- `<article>` is a piece that stands alone: a post, one day of a log.
- `<footer>` is the end: who made it, when.

```term landmark
a big named part of a page (header, nav, main, footer) that a program reading the tree can find and jump to.
```

```term article
an element for a piece that would still make sense alone, copied to another page.
```

They draw nothing of their own. Each one is a plain block.

```term block
an element that starts on a new line and is as wide as the element it sits in. `h1`, `p` and the five parts are blocks. `em` and `a` are not: they run along inside a line of text.
```

`<h2>` is the heading one step below `h1`: the title of a part. A page has one `h1`, and as many `h2` as it has parts. The numbers are levels, as in a book's contents, not sizes.

`<div>` is a block with no name. It says nothing about what is inside it.

Who reads the names? A screen reader lists the landmarks, and its user jumps straight to the main part without hearing the top again. Firefox's reader view looks for the content. A stylesheet, soon, will say "the links inside `nav`". And you, when you open the file next month.

## example
In `~/code/web`, save this page as `parts.html` and open it with `firefox parts.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My shelf</title>
</head>
<body>
  <header>
    <h1>My shelf</h1>
    <nav><a href="index.html">Home</a></nav>
  </header>
  <main>
    <article>
      <h2>Kokoro</h2>
      <p>Read slowly, one chapter a night.</p>
    </article>
    <article>
      <h2>The Sound of Waves</h2>
      <p>Next on the pile.</p>
    </article>
  </main>
  <footer>
    <p>Written by hand.</p>
  </footer>
</body>
</html>
```

```output
My shelf

Home

Kokoro

Read slowly, one chapter a night.

The Sound of Waves

Next on the pile.

Written by hand.
```

The `h2` headings are bold and smaller than the `h1`, and Home is a link, which the next lesson explains. Nothing marks where the header ends or the footer begins. Count how often each tag opens. `grep -o` prints each match alone on a line, and the pattern matches a `<` with a name after it:

```bash
grep -o '<[a-z][a-z0-9]*' parts.html | sort | uniq -c | sort -rn | head -n 4
```

```output
      3 <p
      2 <h2
      2 <article
      1 <title
```

Now the case that surprises. Make a copy in which every one of the five parts is a `div`. sed takes several commands with `;` between them, and `header>` matches the end of both `<header>` and `</header>`:

```bash
sed 's/header>/div>/g; s/nav>/div>/g; s/main>/div>/g;
     s/article>/div>/g; s/footer>/div>/g' parts.html > divs.html
firefox divs.html
```

Switch between the two tabs. Not one dot on the screen differs. The two pages are the same picture and different trees: in one, a program can ask for the main part; in the other there are six boxes without names.

## deeper
The look of an element comes from a small stylesheet built into the browser. It makes `h1` big and bold and gives `p` a space above and below. For `header`, `main` and `footer` it says only "block", and for `div` the same. That is the whole reason the two pages look alike.

From the DOM the browser builds a second, smaller tree for programs that read a page aloud. In it every element has a role:

```picture
 the DOM                    the role a screen reader is given

 body
 ├── header                 landmark: the top of the page
 │   ├── h1                 heading, level 1
 │   └── nav                landmark: navigation
 │       └── a              link
 ├── main                   landmark: main
 │   └── article            article
 │       ├── h2             heading, level 2
 │       └── p              paragraph
 └── footer                 landmark: about the page
```

A `div` has no role. In `divs.html` the headings and the link still have theirs, and the three landmarks are gone.

The role depends on the place in the tree, like a file's meaning depends on its folder. A `header` directly inside `body` is the top of the page. A `header` inside an `article` is only the top of that article, and no landmark. The same holds for `footer`.

The heading levels form the page's outline: `h1`, under it the `h2` parts, under an `h2` its `h3` parts. A screen reader can list the headings and jump by level, so a level left out, an `h4` straight under an `h2`, reads like a missing chapter.

Where the simple story ends: an element's name is a promise, and nothing checks it. The browser accepts a `nav` full of poems and three `main` elements, as it accepts every mistake. The programs that trust the names are then misled.

## exercise
In `~/code/web`, open `index.html` and give it its parts.

1. Put `<header>` above the `h1` and `</header>` below it. Inside the header, under the `h1`, add `<nav><a href="index.html">Home</a></nav>`. Copy the link as it stands: links come in the next lesson.
2. Put both paragraphs inside `<main>` and `</main>`. Inside main, under them, add an article with `<h2>Day 1</h2>` and `<p>My page has its parts now: header, nav, main and footer.</p>`.
3. After main, add a footer that holds `<p>Made by hand in Neovim.</p>`.
4. Predict before you reload Firefox: what is new on the page, and does anything show for the header itself?
5. Predict the output, then run the `grep` count of the example on `index.html` without the `sort -rn | head -n 4` at the end. How many elements does the tree have?
6. Change one thing and predict. Put a `<header>` with an `<h2>` and no `nav` inside the article. Does the page have two landmarks for its top now? Remove it again.
7. A friend's log has three articles, and each sits inside its own `<main>`. How many mains does the page have, how many should it have, and who is misled?

```hint
The five parts are names, not looks: only new words can show. In step 5 the doctype line is not counted, because ! is not a letter. In step 6, ask what the header's parent is.
```

```answer
4. The new words show: the link Home under the heading, the
   heading Day 1 with its paragraph, and the footer's line.
   Nothing shows for header, main or footer themselves.

5.    1 <a
      1 <article
      1 <body
      1 <em
      1 <footer
      1 <h1
      1 <h2
      1 <head
      1 <header
      1 <html
      1 <main
      1 <meta
      1 <nav
      4 <p
      1 <title

   Eighteen elements.

6. No. A header inside an article is the top of that article.
   Only a header whose parent is body is the page's top. The
   page looks no different apart from the new heading.

7. Three, and it should have one that holds all three articles:
   together they are what the page is about. The browser shows
   the page as before. A screen reader's user who jumps to
   "main" is misled: there are three, and none is the whole
   content.

index.html at the end:

<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My site</title>
</head>
<body>
  <header>
    <h1>My site</h1>
    <nav><a href="index.html">Home</a></nav>
  </header>
  <main>
    <p>I learn to code here, <em>one small step</em> a day.</p>
    <p>This site is my record: what I build, as I build it.</p>
    <article>
      <h2>Day 1</h2>
      <p>My page has its parts now: header, nav, main and footer.</p>
    </article>
  </main>
  <footer>
    <p>Made by hand in Neovim.</p>
  </footer>
</body>
</html>
```

## quiz
```quiz
q: Two HTML pages look exactly the same in the browser. One uses `header`, `nav`, `main` and `footer`; the other uses a `div` for each. What is the difference, and who notices it?
a: The trees differ. The named elements are landmarks with a role, and a `div` has none. A screen reader can list the landmarks and jump to the main part, a stylesheet can pick the parts by name, and a person reading the file sees what each block is for. With `div` all of that is lost.
```

```quiz
q: Why do the HTML elements `header`, `main` and `footer` change nothing in how a page looks?
a: The browser's built-in stylesheet gives them no look of their own. It only makes them blocks: each starts on a new line and is as wide as its parent. They exist to name parts of the tree, not to draw anything.
```

```quiz
q: In HTML, what is a block element, and how does `em` or `a` behave differently?
a: A block starts on a new line and takes the full width of the element it sits in: `p`, `h1`, `div`, `header`. `em` and `a` are not blocks. They run along inside a line of text, only as wide as their words.
```

```quiz
q: An HTML page has a `header` directly inside `body` and another `header` inside each `article`. How many page-top landmarks does it have, and what rule decides?
a: One. A `header` is the page's top only when it belongs to the body. Inside an `article` it is the top of that article and no landmark. The role of the element depends on where it sits in the tree.
```

```quiz
q: A page uses `h1` for its title and then `h4` for each part, because `h4` has the size the author likes. What is wrong with that, and what should be done?
a: The numbers are levels in the page's outline, not sizes. A jump from 1 to 4 reads like missing chapters to anyone who moves through the page by its headings. Use `h2` for the parts and set the size with a stylesheet.
```

## mistakes
- Choosing an element for its look, such as `h3` because it is small. The look is the stylesheet's work. Choose by what the part is.
- More than one `main` on a page. A page has one main part. Put every article inside the one `main`.
- `main` inside an `article` or a `header`. Main is the page's middle, never a part of a part.
- A `<div>` where a part has a name. Nobody can jump to it. Use `header`, `nav`, `main`, `article` or `footer` when one fits, and `div` only when none does.
- An `article` for every paragraph. An article is a piece that could stand alone on another page, with its own heading.

## recap
- `header`, `nav`, `main`, `article` and `footer` name the big branches of the tree and draw nothing.
- They are blocks: each starts on a new line and is as wide as its parent.
- The browser builds a second tree of roles from the DOM, and programs that read a page aloud find their way by it.
- Heading numbers are levels of an outline, not sizes.
- A `div` is a block without a name: use it only when no named part fits.

## next
Next: links between your pages, and a picture that says what it shows.
