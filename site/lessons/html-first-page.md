---
id: html-first-page
title: A first page, by hand
part: programming
order: 970
minutes: 26
needs: [nvim-moves, http-basics]
---
## idea
The last lesson ended with a server that sent a few bytes as `text/html`, and a browser that drew a heading from them. Those bytes are plain text, which you can write in Neovim. The problem they solve: a text has parts, a heading, paragraphs, a word with stress on it, and plain text cannot say which part is which.

```term HTML
the language web pages are written in: plain text, with tags that say what each part is.
```

```term tag
a word in angle brackets. Most come in pairs: `<p>` opens a paragraph and `</p>` closes it.
```

```term element
an opening tag, its closing tag, and everything between them: one part of the page.
```

Elements sit inside elements: a stressed word inside a paragraph inside the body. So a page is a tree, as folders inside folders are a tree.

```term DOM
the tree of elements that a browser builds from the HTML text. The browser draws the tree, never the text itself.
```

A tag says what a part is, not how it looks. `<h1>` is the page's main heading, `<p>` a paragraph, `<em>` a stress in your voice. The browser has a look of its own for each. A screen reader, which speaks a page aloud, reads the same tags.

```term semantic HTML
choosing each element for what the part is (a heading, a paragraph), not for how it looks.
```

Every page has the same frame. `<!doctype html>` says that the file is today's HTML. `<html lang="en">` holds everything and names the language. `<head>` holds facts about the page: `<meta charset="utf-8">` names the encoding of the bytes, and `<title>` is the name on the browser's tab. `<body>` holds what is shown.

Two rules surprise. A run of spaces and line ends counts as one space, so indenting is for you alone. And the browser never refuses a page. Python stops at a syntax error. HTML has a fixed repair for every mistake, and the browser builds some tree from any text. A mistake shows as a strange page, not as a message.

## example
Open a terminal with `Super+Enter`. Make a folder for your site and its first page:

```bash
mkdir -p ~/code/web && cd ~/code/web
nvim index.html
```

Press `i` and type this page by hand, so that your fingers learn the frame. Then press Esc, type `:wq` and press Enter.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My site</title>
</head>
<body>
  <h1>My site</h1>
  <p>I learn to code here, <em>one small step</em> a day.</p>
</body>
</html>
```

Open it in Firefox. It opens in a new tab. If Firefox was closed, this terminal stays busy until you close Firefox, so use a second terminal for the next commands.

```bash
firefox index.html
```

The tab says "My site". The page shows a big bold heading and one paragraph, with "one small step" slanted:

```output
My site

I learn to code here, one small step a day.
```

Press `Ctrl+Shift+C`. The Inspector opens and shows the tree that Firefox built. Click a word on the page and its element is marked in the tree. This is the tree:

```picture
 html  lang="en"
 ├── head
 │   ├── meta  charset="utf-8"
 │   └── title
 │       └── "My site"
 └── body
     ├── h1
     │   └── "My site"
     └── p
         ├── "I learn to code here, "
         ├── em
         │   └── "one small step"
         └── " a day."
```

The paragraph has three children: text, an element, and text again. The words inside `em` belong to `em`, not to `p`. The title's words are in the tree as well, under `head`, which is never drawn on the page.

Now the case that surprises. Make a page with no frame at all, and open it:

```bash
echo '<p>hello' > bare.html
firefox bare.html
```

The page shows hello. Press `Ctrl+U`: this view shows the text as it arrived, eight letters and signs. Now look in the Inspector of the page itself:

```picture
 html
 ├── head
 └── body
     └── p
         └── "hello"
```

You wrote one opening tag. The tree has four elements, and the paragraph is closed. The browser added what was missing, by the same rules on every PC.

## deeper
The way from file to screen has four steps:

```picture
 bytes ──> characters ──> tags and text ──> tree ──> picture
      (charset)     (< and >)        (repair rules)
```

The first step is the one `open` does for a Python file: bytes become characters by an encoding. `meta charset` names it, and without that line the browser has to guess. The third step is where mistakes are repaired, and a few rules explain most strange pages.

A `<p>` cannot hold another paragraph, so a new `<p>` closes the open one. The missing `html`, `head` and `body` are made. Text after `</body>` is put into the body. And when a paragraph ends while an `em` inside it is still open, the paragraph is closed and the `em` is opened again around what follows. A page with the line `<p>One <em>small step a day.</p>` and one more paragraph gives this body:

```picture
 body
 ├── p
 │   ├── "One "
 │   └── em
 │       └── "small step a day."
 └── em
     └── p
         └── "This site is my record."
```

The second paragraph is inside an `em` that the file never wrote there, so all of it is slanted. The page looks wrong, and the tree says why.

Since `<` opens a tag, a text cannot hold a bare one. Write `&lt;` for `<` and `&amp;` for `&`: the page then shows the sign itself.

A few elements have no closing tag because they cannot hold anything: `meta` is one, and `<!doctype html>` is not an element at all. Without the doctype line Firefox lays the page out by old rules, kept for pages from long ago. With it, the rules are the ones these lessons teach.

Over HTTP the server's `Content-Type` header can name the encoding as well. A file opened from the disk has no header, so the `meta` line is all there is.

## exercise
Work in `~/code/web`, with `index.html` open in Neovim and in Firefox. After each change save, and reload the page with `Ctrl+R`.

1. Add a second paragraph under the first: `<p>This site is my record: what I build, as I build it.</p>`. Predict before you reload: which words show on the page, and which only on the tab?
2. In the new paragraph, put ten spaces and three empty lines between `my` and `record`. Predict what the page shows. Then put it back.
3. Predict with the tree. Delete the `</em>` of the first paragraph. What is slanted now, and where is the second paragraph in the Inspector's tree? Put the `</em>` back.
4. Change one thing and predict again. Delete the `</p>` of the first paragraph and nothing else. Does the page change? Does the tree? Put it back.

```hint
The tab shows the title; the page shows what is inside body. For step 3, read the repair rule for an em that is still open when its paragraph ends. For step 4: can a paragraph hold a paragraph?
```

```answer
1. The tab shows "My site", from title. The page shows the h1
   and both paragraphs, from body.

2. One space, as before. A run of spaces and line ends in the
   text counts as one space.

3. "one small step a day." is slanted, and so is the whole
   second paragraph. In the tree the second p sits inside an em,
   which sits in body: the parser opened the em again after the
   first paragraph closed.

4. Neither changes. The second <p> closes the first, because a
   paragraph cannot hold a paragraph. The tree is the same as
   with the closing tag. Write it all the same: the file is then
   as easy to read as the tree.

index.html at the end:

<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My site</title>
</head>
<body>
  <h1>My site</h1>
  <p>I learn to code here, <em>one small step</em> a day.</p>
  <p>This site is my record: what I build, as I build it.</p>
</body>
</html>
```

## quiz
```quiz
q: A browser receives the text of an HTML page. What does it build from the text before it draws anything, and why does that matter when a page looks wrong?
a: A tree of elements, the DOM. The browser draws the tree, not the text. When a page looks wrong, the tree (in Firefox's Inspector) shows what the browser really understood, which can differ from what the file seems to say.
```

```quiz
q: An HTML file holds only the text `<p>hello`, with no other tags. Which elements does the browser's tree have, and why?
a: `html`, `head`, `body` and `p`. HTML is never refused: the parser has a fixed repair for everything that is missing. It makes the three frame elements itself and closes the paragraph at the end of the file.
```

```quiz
q: In an HTML file a paragraph's words are spread over five lines with deep indenting. How does the browser show the gaps between the words, and why?
a: As single spaces. A run of spaces and line ends in HTML text counts as one space. Line breaks and indenting in the file are for the person who writes it; only elements make new lines on the page.
```

```quiz
q: An HTML page has the line `<p>One <em>small step.</p>` and then more paragraphs. Everything after it is slanted. Explain it from the tree.
a: The `em` was never closed. When the paragraph ends, the parser closes it and opens the `em` again around what follows, so the later paragraphs end up inside an `em` element. Adding `</em>` before `</p>` repairs it.
```

```quiz
q: In HTML, what is the difference between what `<title>` holds and what `<h1>` holds, and where does each appear?
a: `title` is in `head`: a fact about the page, shown on the browser's tab and never on the page. `h1` is in `body`: the main heading, drawn on the page.
```

```quiz
q: A page should show the text `a < b` in a paragraph. Why can the `<` not be typed as it is in the HTML, and what is written in its place?
a: `<` is the sign that opens a tag, so the parser would try to read a tag there. `&lt;` stands for the sign itself: `a &lt; b`. In the same way `&amp;` stands for `&`.
```

## mistakes
- Looking for an error message. There is none: the browser repairs every mistake silently and shows the result. Compare the Inspector's tree with what you meant.
- A closing tag without its slash: `<p>` where `</p>` belongs opens a second, empty paragraph. Check that every closing tag starts with `</`.
- Using line breaks or many spaces to lay text out. They all become one space. A new paragraph needs a new `<p>`.
- `<b>` or `<i>` for meaning. They say only "bold" and "slanted". Say what you mean with `<strong>` (important) or `<em>` (stressed).
- Leaving out `<meta charset="utf-8">`. The browser must then guess the encoding, and a wrong guess shows letters such as é as two strange signs.

## recap
- HTML is plain text with tags; a tag pair and its content is an element, and elements nest.
- The browser builds a tree from the text, the DOM, and draws the tree.
- Tags say what a part is; the look comes from elsewhere.
- HTML is never refused: every mistake has a fixed repair, so a mistake shows as a wrong tree, not as an error.
- Spaces and line ends in the text count as one space.

## next
Next: header, nav, main, article and footer, the elements that name the big branches of the tree.
