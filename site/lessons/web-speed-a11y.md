---
id: web-speed-a11y
title: Light and open to all, measured
part: programming
order: 1110
minutes: 35
needs: [htmx-fastapi]
---
## idea
On this PC your site opens at once, and you read it with your own eyes. Two visitors are not so placed: one on a slow line, and one who cannot see the screen. What each of them gets follows from a mechanism, and both can be measured. A guess is wrong here more often than right.

Speed first. You know the rules from the lesson on how a browser draws a page, where you watched them on a test page:

- A stylesheet holds up the paint: nothing is drawn before it has arrived.
- A plain `<script src="...">` holds up the parser, and with it everything that stands below the script.
- A picture holds up nothing. The page is drawn with an empty box, and the picture follows.
- A script with `type="module"`, or with the attribute `defer`, is fetched while the parser reads on, and runs when the tree is whole.

Here the rules get numbers, on your own site.

```term first paint
the moment a browser first draws text or a picture of a page. Until then the visitor looks at an empty window.
```

```term blocking
a file blocks when the browser will not paint, or will not parse on, before that file has arrived.
```

So the wait is not the sum of all bytes. It is the HTML and every file that blocks.

Now the visitor who cannot see. The browser builds a second tree from the DOM, for programs that are not a screen.

```term screen reader
a program that reads a page aloud and is driven by keys. It can list the headings or the links of a page and jump to one.
```

```term accessibility tree
a tree the browser derives from the DOM for such programs. Each node has a role, which says what kind of thing it is (link, button, heading, image), and a name, which says what it is called.
```

The role comes from the element: `nav` is navigation, `button` is a button, `div` is nothing in particular. The name comes from the text inside, from `alt` for a picture, from the `label` for an input. A screen reader says "Log, link". It can only say what the tree holds, so the right element with the right text is the whole work.

The third measure is for eyes that see less well: text must stand out from its ground.

```term contrast ratio
a number from 1 to 21 that compares the light of two colours: 1 is the same colour twice, 21 is black on white. Text of normal size needs 4.5 or more, and large text and the lines of a control need 3.
```

## example
The server `late.py` of that lesson answered every request with an empty file. This one hands out the real files of the folder it is started in, and makes one of them two seconds late. Save it as `slow.py` in `~/code/python`:

```python
import sys
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

slow = sys.argv[1]


class Slow(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" + slow:
            time.sleep(2)
        SimpleHTTPRequestHandler.do_GET(self)


ThreadingHTTPServer(("127.0.0.1", 8001), Slow).serve_forever()
```

`SimpleHTTPRequestHandler` is the class behind `python3 -m http.server`. For each GET the server calls `do_GET`. The class `Slow` inherits everything and replaces that one method: it sleeps for the named file, then calls the parent's method to do the real work. The server gives every request a thread of its own, so the other files are not held up.

Predict first: which of the two makes the visitor wait, a slow stylesheet or a slow picture?

```bash
cd ~/code/web
python3 ~/code/python/slow.py style.css
```

Open `http://localhost:8001` in Firefox and press `Ctrl+Shift+K` for the console. Press `Ctrl+Shift+R`, which loads the page again and fetches every file anew. Then type this line in the console:

```js
performance.getEntriesByType("paint")[0].startTime
```

It answers with the milliseconds from the request for the page to the first paint. Stop the server with `Ctrl+C`, start it again with `seal.svg` as the slow file, reload with `Ctrl+Shift+R` and ask once more:

```output
slow file    first paint
style.css    2019
seal.svg     35
```

Your numbers differ by a few milliseconds. The stylesheet held the whole page back for the two seconds. With the slow picture the words were there at once, and the seal dropped into its box two seconds later. The reading list is empty here, because this server knows no `/books`.

The contrast ratio is arithmetic, so Python can do it. Save this as `contrast.py` in `~/code/python`:

```python
def light(part):
    c = part / 255
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def luminance(colour):
    red, green, blue = [int(colour[i:i + 2], 16) for i in (0, 2, 4)]
    return (0.2126 * light(red) + 0.7152 * light(green)
            + 0.0722 * light(blue))


def contrast(one, two):
    high, low = sorted([luminance(one), luminance(two)], reverse=True)
    return (high + 0.05) / (low + 0.05)


for one, two in [("000000", "ffffff"), ("777777", "ffffff"),
                 ("ff0000", "00ff00")]:
    print(one, two, f"{contrast(one, two):.2f}")
print("808080", f"{luminance('808080'):.3f}")
```

```output
000000 ffffff 21.00
777777 ffffff 4.48
ff0000 00ff00 2.91
808080 0.216
```

A colour is three numbers from 0 to 255. `luminance` turns them into one: how much light the colour gives, from 0 for black to 1 for white. The three weights say how bright the eye finds each part: green counts ten times as much as blue. `contrast` divides the lighter by the darker, each with 0.05 added.

Two lines surprise. Pure red on pure green fails with 2.91, though no two colours look more different: contrast measures light, not colour, and those two give nearly the same light. And the grey `808080`, half of 255, gives a fifth of the light, not half. A screen stores colours on a bent scale that spends more of its numbers on the dark tones, where the eye tells more steps apart. `light` bends each part back before the sum.

The grey `777777` on white gives 4.48. That is not 4.5: the ratio is compared as it is and never rounded up.

## deeper
What a screen reader is given for your home page:

```picture
 the DOM                         the accessibility tree
 -------                         ----------------------
 header                          banner
 ├── img  alt="My green seal"    ├── image    "My green seal"
 ├── h1   My site                ├── heading  "My site"  level 1
 └── nav                         └── navigation
     ├── a  Home                     ├── link  "Home"
     ├── a  Log                      ├── link  "Log"
     └── a  Shelf                    └── link  "Shelf"
 main                            main
 ├── p, p                        ├── two paragraphs
 ├── button  Stamp the day       ├── button   "Stamp the day"
 ├── output                      ├── status
 ├── h2   Reading                ├── heading  "Reading"  level 2
 └── ul                          └── list, three items
 footer                          contentinfo
```

Every role on the right came from the choice of element on the left, and you wrote no extra line for it. The landmarks have roles of their own, which is how a screen reader offers "jump to navigation". Had you built the page from `div` elements with classes, the picture on the screen could be the same, and the right column would be a flat run of text.

Three rules decide the name. A link, a button and a heading take it from the text inside them. A picture takes it from `alt`. An input takes it from its `label`. Three cases follow. An `img` without `alt` is an image with no name, and a screen reader can only say "image". With `alt=""` the picture is left out of the tree, which is right for decoration. A link whose only content is a picture with an empty `alt` is a link with no name: the worst case, because it can be reached and nothing says where it leads.

The keys follow the same tree. `Tab` goes to the next thing that can take the keys: links, buttons and inputs, in the order of the tree. A grid or a flex row changes where boxes stand and never that order. A `div` with a click listener is not in the list, so `Tab` passes it by.

Firefox shows this tree. Press `Shift+F12`, or open the tools and choose the Accessibility tab. Each row is a role and a name. Firefox writes some roles in its own words, so read the names first.

The limit of measuring: a program can find a missing `alt` and compute a ratio. It cannot tell whether "My green seal" is a true description, or whether the page makes sense read from top to bottom. That part stays with you.

## exercise
Use the site in `~/code/web`, and your own server from the last lessons for steps that say `localhost:8000`.

1. Count the bytes. Predict which file is the largest and what share of the site it is, then run `wc -c *.html *.css *.js *.svg` in `~/code/web`.
2. Predict the first paint with `htmx.min.js` as the slow file. Look at its `script` tag in the head of `index.html` first. Then measure as in the example.
3. Change one word and predict again: write `defer` into that `script` tag, in `index.html` and in `shelf.html`. Measure. Then check on `localhost:8000` that the reading list still fills.
4. Make a tool of `contrast.py`. Replace the last lines with code that reads two colours from `sys.argv` and prints the ratio with two decimals and a grade: `AAA` from 7, `AA` from 4.5, `large text only` from 3, else `fails`. Type colours without the `#`, which starts a comment in bash.
5. Measure your site. `style.css` holds two sets of colours. Run the tool for the text on the ground and for the accent on the ground, in both sets: `252525 f5f5f5`, `478061 f5f5f5`, `cccccc 000000`, `62b086 000000`. Your links are accent on ground, in normal size. Which visitors get a link that fails?
6. Repair it in one place: set the light `--accent` to `#3f7357` and measure that pair. The seal keeps its own colour. Why is that allowed?
7. At the end of `style.css` add the rule below. Predict the order in which `Tab` visits the home page, then press it. Click the button with the mouse: does the ring show?

```css
:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 2px;
}
```

```term AA and AAA
two levels of the Web Content Accessibility Guidelines, WCAG, the public standard these numbers come from. AA asks a ratio of 4.5 for normal text and is the level most rules require. AAA asks 7.
```

```term outline
a line drawn around an element, outside its border. It takes no room in the layout, so nothing moves when it appears.
```

```hint
A plain script in the head stops the reading of everything below
it, and the body is below it. In step 4, test from the highest
grade down with if, elif, elif, else. In step 5, remember which
set of colours this PC shows, and who sees the other one.
```

```answer
1. 1072 index.html
    741 log.html
   1065 shelf.html
    210 shelf.css
   1265 style.css
  52182 htmx.min.js
    223 main.js
    239 seal.svg
  56997 total

   These are the eight files of the site. Your pages differ by
   a few bytes, and practice pages of earlier lessons that still
   lie in the folder are listed and counted too. htmx.min.js is
   92 percent of the site. Everything you wrote by hand for it
   is under 5000 bytes.

2. About 2035. The tag is a plain <script src>, so the reading
   stops there until the file has come and run. The body stands
   below it, so there is nothing to draw for two seconds.

3. <script defer src="htmx.min.js" integrity="sha384-..."></script>

   About 33. The file still takes two seconds, but the reading
   goes on, the page is drawn, and htmx runs when the tree is
   complete. That is early enough: the list fills as before.
   main.js never blocked, because a module is deferred by itself.

4. The end of contrast.py, with import sys at the top:

if __name__ == "__main__":
    ratio = contrast(sys.argv[1], sys.argv[2])
    if ratio >= 7:
        grade = "AAA"
    elif ratio >= 4.5:
        grade = "AA"
    elif ratio >= 3:
        grade = "large text only"
    else:
        grade = "fails"
    print(f"{ratio:.2f}:1 {grade}")

5. python3 contrast.py 252525 f5f5f5     14.06:1 AAA
   python3 contrast.py 478061 f5f5f5     4.25:1 large text only
   python3 contrast.py cccccc 000000     13.08:1 AAA
   python3 contrast.py 62b086 000000     8.07:1 AAA

   The light accent fails for text of normal size. The headings
   pass, because they are large. The links in the nav do not.
   You never saw it: this PC asks for dark pages and shows the
   second set. A visitor whose system is light gets the first.

6. python3 contrast.py 3f7357 f5f5f5     5.07:1 AA

   One line changed, and every link, heading and border follows,
   because they read var(--accent). The seal is a picture, not
   text. A picture needs 3 against its ground, and it has 4.25.

7. Home, Log, Shelf, then the button: the order of the tree.
   The ring shows on each. After a click with the mouse the
   button has the keys and shows no ring: :focus-visible matches
   only when the keys are in use, so a ring never appears under
   a pointer that already shows where you are.
```

## quiz
```quiz
q: A web page has a stylesheet of 2 KB and a photograph of 2 MB, both on a slow line. Which of the two delays the first paint of the page, and why?
a: The stylesheet. A browser will not draw anything before the stylesheets in the head have arrived and been read, because the page would show in the wrong shape and then jump. A picture blocks nothing: the page is drawn with an empty box and the picture follows. The wait before the first paint is the HTML plus the files that block, not the sum of all bytes.
```

```quiz
q: A page has `<script src="big.js"></script>` in its head, and the first paint waits for that file. Name two changes to that line, either of which lets the page be drawn before the script has arrived, and say what both have in common.
a: Add `defer`, or make it `type="module"`. In both cases the browser fetches the file while it goes on reading the HTML, and runs the script only when the tree is complete. A plain script stops the reading until it has arrived and run, and the body below it cannot be drawn.
```

```quiz
q: Two pages look the same on the screen. One is built from `header`, `nav`, `button` and `h1`; the other from `div` and `span` with classes and click listeners. What is different for a visitor who uses a screen reader and the keyboard?
a: The screen reader reads the accessibility tree, which the browser derives from the elements. On the first page it finds a banner, a navigation, buttons and a heading, and can list them and jump to them. On the second page every node is generic: no roles, a flat run of text. `Tab` also skips the second page's controls, because only links, buttons and inputs take the keys by themselves.
```

```quiz
q: What does a screen reader get for each of these: `<img src="a.png" alt="A map of the town">`, `<img src="a.png" alt="">`, and `<img src="a.png">`?
a: The first is an image with the name "A map of the town". The second is left out of the accessibility tree: an empty alt says the picture is decoration. The third is an image with no name, so the screen reader can only say "image", or reads out the file name. Leave alt empty on purpose, never leave it out.
```

```quiz
q: Pure red text, `#ff0000`, on a pure green ground, `#00ff00`, has a contrast ratio of 2.91. The colours could hardly look more different. Why is the ratio so low?
a: The contrast ratio compares how much light two colours give, not which colour they are. Red and green of full strength give nearly the same amount of light, so the ratio is near 1. A visitor who cannot tell red from green sees two patches of similar brightness. Text needs a difference in light: 4.5 to 1 for normal size.
```

```quiz
q: A text colour has a contrast ratio of 4.48 against its ground. Does it meet the rule of 4.5 for text of normal size?
a: No. The ratio is compared as it is and never rounded up, so 4.48 fails even though it prints as 4.5 with one decimal. Compare the full number and round only when you print.
```

## mistakes
- Judging speed by how the site feels on the PC that serves it. Every file arrives in a millisecond there. Slow one file on purpose and measure the first paint.
- Putting a large plain script in the head. The page stays empty until it has arrived. Add `defer`, or use a module.
- Leaving `alt` out because the picture "is obvious". A screen reader then says "image" and nothing else. Describe the picture, or write `alt=""` when it is decoration.
- Writing `outline: none` to make links look clean. A keyboard user can no longer see where the keys are. Keep a ring and style it.
- Checking the colours only in the scheme your own system shows. Measure every pair the stylesheet can produce.

## recap
- The first paint waits for the HTML, the stylesheets and every plain script above the content; pictures, modules and deferred scripts do not block.
- Measure, do not guess: bytes with `wc -c`, requests in the server's terminal, the first paint in the console.
- A screen reader reads the accessibility tree: a role from the element, a name from the text, the `alt` or the `label`.
- `Tab` follows the order of the tree and stops only at links, buttons and inputs.
- Contrast is a ratio of light, 4.5 or more for normal text, and it is never rounded up.

## next
Next, your site becomes a folder of plain files that any server can hand out, and you see what such a folder must never hold.
