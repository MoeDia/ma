---
id: firefox-reading-mode
title: Long reading, calm
part: system
order: 360
minutes: 18
needs: [firefox-keys]
---
## idea
A long article on the web arrives wrapped in other things: a menu on top, boxes at the side, a bar that follows you down the page. You came for the text. The problem is to get the text alone, in a size and colours you can read for an hour, without touching the page itself.

Firefox can do it because a web page is not a picture. It is text in which every piece carries a label: this is a heading, this is a paragraph, this is a link, this is a menu. Firefox draws the page from those labels, and it can also read them for another purpose.

```term Reader View
a second way to show a page: Firefox takes a copy, keeps the article's headings, paragraphs, pictures and links, and shows them in a font, size and colours that you choose.
```

`Ctrl+Alt+R` turns Reader View on, and the same chord turns it off. The page is not changed: Reader View is a copy made on this PC, and the page comes back as it was.

Reader View is offered only where Firefox finds an article. When a page has loaded, Firefox looks for paragraphs of some length. A few long ones close together count as an article. A shop page or a list of search results has no such run of paragraphs, so the chord does nothing there. On this PC the toolbar shows no Reader View button; the key is the way in, or `Alt`, then View, then Enter Reader View, which is greyed when there is no article.

At the left of Reader View stands a small column of buttons: a cross to close it, **Aa** for the text and its layout (size, font, spacing), and a brush for the theme (light, dark, sepia and more). Above the title stand the site's name and a guess at the reading time.

Three more keys make reading calm:

```keys
F11         Firefox fullscreen: no tabs, no address bar, only the page
Ctrl+=      larger, one step a press
Ctrl+-      smaller
Ctrl+0      back to the normal size
```

On an ordinary page these three change the zoom, and Firefox remembers the zoom for each site. In Reader View the same keys change the reader's text size, which is one setting for every article.

`Ctrl+F` still finds words in Reader View, so you can find your place again.

## example
Use this lesson: it is a page with long paragraphs, so Firefox finds an article in it. Read the steps first.

```keys
Ctrl+Alt+R      this lesson alone: title on top, a reading time under it
Ctrl+=          the text grows one step
F11             the tabs and the address bar go; the text fills the screen
F11             the tabs are back
Ctrl+0          the text is back to its first size
Ctrl+Alt+R      the lesson as it was
```

In Reader View the hidden answers of the lesson still open with a click. The finish button at the foot of the lesson is gone: a button is not part of an article. That is the whole method in one screen. What carries the label of a paragraph, a heading or a list stays. What is labelled as the site's own furniture goes.

Now the case that surprises. Go to the course's first page: `Ctrl+L`, `127.0.0.1:8417`, `Enter`. Guess what the chord does there.

```keys
Ctrl+Alt+R      nothing happens
Alt, then V     the View menu opens: Enter Reader View is grey
Esc, Esc        the menu closes
```

The first page is short lines and a few words. Firefox found no run of long paragraphs when the page loaded, decided there is no article, and switched the command off. Nothing is broken. `Alt+Left` takes you back to the lesson.

## deeper
What Firefox does with the labels, in two steps:

```picture
 when the page has loaded            when you press Ctrl+Alt+R

 +----------------------------+      +--------------------------+
 | menu  menu  menu  menu     |      |                          |
 +------+---------------------+      |  Title                   |
 | side | Title               |      |  4-5 minutes             |
 | box  | paragraph (long)  + |      |                          |
 |      | paragraph (long)  + |  =>  |  paragraph               |
 | side | picture             |      |  paragraph               |
 | box  | paragraph (long)  + |      |  picture                 |
 +------+---------------------+      |  paragraph               |
 | foot: links links links    |      |                          |
 +----------------------------+      +--------------------------+
   + counts towards "there is an article here"
```

The first step is a quick count. Each paragraph of at least 140 characters adds to a score, more for a longer one, and when the score passes a mark Firefox calls the page readable. The second step runs only when you ask. Firefox goes through a copy of the page, finds the block where the long paragraphs sit most densely, keeps it with its headings and pictures, and drops blocks that are mostly links, which is what menus and footers are.

Both steps are guesses made from the labels, so they fail in known ways. An article cut into many very short paragraphs may never reach the mark. A page whose text is put in by the page's own program after loading may show Firefox nothing to count. And a page with bad labels can lose a table or a caption in Reader View. When that happens, the ordinary page with `Ctrl+=` and `F11` is the fallback.

The reading time is arithmetic, not knowledge of you: the number of characters in the article divided by an average reading speed, about 870 to 1100 characters a minute for English. Hence a range such as "4-5 minutes".

The find bar of the last lesson read the page's text as loaded, and Reader View reads the same text with its labels. Later in the course you write those labels yourself, and a page you label well is one that Reader View shows well.

Zoom and reader size are kept in different places, which is why they behave differently. The zoom is stored against the site's name, so every page of that site opens at your zoom and other sites are untouched. The reader's text size is a single setting of Firefox.

## exercise
1. Predict first: in Reader View on this lesson you press `Ctrl+=` twice, leave Reader View, open another lesson and enter Reader View there. Is its text larger too? Try it.
2. Now the ordinary page, not Reader View: press `Ctrl+=` three times on a lesson. Predict what another lesson of the course looks like, and what `docs.voidlinux.org` looks like in a new tab. Check both.
3. Put everything back with one key on each page.
4. Change one thing: press `F11` while in Reader View. What is left on the screen, and how do you get out when there is no button?

```hint
Ask where each size is kept: with the site, or with Firefox as a whole. The lessons of this course all come from one site, 127.0.0.1.
```

```answer
1. Yes. The reader's text size is one setting for every article, so
   the second lesson opens in Reader View two steps larger.

2. Every other lesson is larger too: the zoom is remembered for the
   site, and all lessons come from 127.0.0.1. docs.voidlinux.org is
   another site and opens at its normal size.

3. Ctrl+0 on a lesson page resets the zoom for the whole course site.
   Ctrl+0 in Reader View resets the reader's text size.

4. Only the article and the small column of reader buttons: no tabs,
   no address bar. F11 again brings them back, and Ctrl+Alt+R leaves
   Reader View. Both are switches: the key that turned it on turns
   it off.
```

## quiz
```quiz
q: Firefox's Reader View shows an article without the site's menus and side boxes. How does Firefox know which part of the page is the article?
a: A web page is text with labels (heading, paragraph, link, menu). Firefox looks for the block where long paragraphs sit together, keeps it with its headings and pictures, and drops blocks that are mostly links.
```

```quiz
q: You press Ctrl+Alt+R in Firefox on a shop's page and nothing happens. What does that tell you about the page, and is something broken?
a: Nothing is broken. When the page loaded, Firefox found no run of long paragraphs, so it sees no article and the command is switched off. Reader View exists only where there is an article to show.
```

```quiz
q: In Firefox you zoom one page of a site to make it larger with Ctrl+=. What happens to other pages of the same site, to other sites, and to Reader View?
a: Other pages of that site open at the same zoom, because zoom is stored per site. Other sites keep their own. Reader View is not affected: it has one text size of its own for all articles.
```

```quiz
q: Does turning on Reader View in Firefox change the page on the site, or what other people see?
a: No. Firefox makes a copy on this PC and shows the copy. The same key shows the original page again, unchanged.
```

```quiz
q: Reader View in Firefox shows "6-8 minutes" under an article's title. Where does that number come from, and why is it a range?
a: Firefox divides the number of characters in the article by an average reading speed. It uses a slower and a faster speed, which gives the two ends of the range. It knows nothing about how fast you read.
```

```quiz
q: Which key turns Firefox's fullscreen on and off, and which chord does the same for Reader View?
a: F11 for fullscreen, Ctrl+Alt+R for Reader View. Each is a switch: the same key undoes it.
```

## mistakes
- Looking for a Reader View button in the address bar. This PC's toolbar hides it. Use `Ctrl+Alt+R`, or `Alt`, View, Enter Reader View.
- Pressing `Ctrl+Alt+R` on a page with no article and waiting. Firefox counted the paragraphs when the page loaded and found too few; nothing will come.
- Zooming every article by hand. Set the text size once in Reader View: it holds for all articles, on every site.
- Looking for a way out of fullscreen with the mouse. There is no button; `F11` is a switch.
- Trying to use a site's buttons, comments or login in Reader View. Only the article was copied. Press `Ctrl+Alt+R` to get the working page back.

## recap
- A web page is text with labels, and Reader View is a copy of the page that keeps only what is labelled as the article.
- `Ctrl+Alt+R` switches it; it works only where Firefox counted enough long paragraphs.
- `F11` hides Firefox's own bars; `Ctrl+=`, `Ctrl+-` and `Ctrl+0` change the size.
- Zoom is remembered per site; the reader's text size is one setting for all articles.

## next
Next you leave the browser for the video player: mpv, the keys that drive it, and Syncplay, which keeps two players in step over the internet.
