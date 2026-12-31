---
id: firefox-search-tabs
title: Finding things fast in Firefox
part: system
order: 340
minutes: 20
needs: [firefox-keys]
---
## idea
`Ctrl+L` puts you in the address bar. That one box has two jobs. Sometimes you know where a page lives and type its address. More often you know only what you want, and somebody must find the page for you. Firefox has to guess which of the two you meant from the line you typed.

```term address
the text that names one page: a site's name, such as docs.voidlinux.org, and often a path after it.
```

```term search engine
a site that takes words and answers with a list of pages. You choose yours in Firefox's settings, under Search.
```

The guess follows a rule. A line with no space that looks like a site's name is an address: letters, a dot, and an ending that site names really use, such as `.org`. Numbers with dots, such as `127.0.0.1:8417`, are an address too, and so is anything that starts with `/` or `~/`: that opens a file of this PC. Everything else is a search.

A search is less special than it looks. Firefox takes your words, puts them at the end of an address of the search engine, and opens that address. So the engine learns every word you search for. On this PC nothing is sent while you type: the rules for Firefox switch off the suggestions that would send each letter. The list under the bar comes from your own history, bookmarks and open tabs.

A sign at the start of the line, followed by a space, narrows the bar to one of those lists:

```keys
^ words     only pages from your history
% words     only tabs that are open now
* words     only your bookmarks
? words     always a search, whatever the words look like
@           the list of sites Firefox can search directly
```

Inside a page, `Ctrl+F` opens the find bar at the foot of the window. It counts as you type: "3 of 14 matches". `Enter` goes to the next match, `Shift+Enter` to the one before, `Esc` closes the bar. Capitals do not matter, and a part of a word counts, unless you tick Match Case or Whole Words in the bar.

Two lists of your own are one chord away. `Ctrl+H` opens your history at the side of the window, grouped by day; the same chord closes it. `Ctrl+Shift+Y` opens your downloads in a window of their own. Downloads land in `~/Downloads`.

## example
First the two jobs of the bar. Guess what each `Enter` does before you press it.

```keys
Ctrl+T                       a new tab, the cursor in the address bar
docs.voidlinux.org, Enter    Void's handbook opens: an address
Ctrl+T
void linux handbook, Enter   a list of results: a search
Ctrl+T
% hand                       the list shows the open tab with the handbook
Enter                        Firefox goes to that tab; no new page loads
```

The first line has no space and ends in `.org`. The second has spaces, so it can be no site's name. The third never left this PC: `%` searched the titles and addresses of your open tabs.

Now find a word on a page. Do it on this lesson.

```keys
Ctrl+F                 the find bar opens at the foot of the window
address                the first place is marked; the bar shows a count
Enter, Enter           the next place, and the next
Shift+Enter            back one
Esc                    the find bar closes
```

Last, the case that surprises:

```keys
Ctrl+T
/etc/hostname, Enter   the name of this PC, as plain text
```

The address bar opened a file. A line that starts with `/` is a path, and Firefox shows local files as well as pages. `~/Downloads` in the bar lists that folder.

## deeper
What happens between `Enter` and the page:

```picture
 the line you typed
        |
        +-- starts with ? ......................... search
        +-- starts with / or ~/ ................... a file of this PC
        +-- has a space ........................... search
        +-- name.ending, the ending in use
        |   for sites (.org .com .md ...) ......... address
        +-- numbers with dots, or ends in / ....... address
        +-- anything else (one word, 3.5, a.b) .... search

 search:  the engine's address + your words  ->  one request,
          sent to the engine like any other page
```

The rule about endings explains an odd pair. `file.txt` becomes a search, because no site name ends in `.txt`. `notes.md` is taken for an address, because `.md` is an ending that sites use. Firefox carries a list of such endings and knows nothing of your files. To search for words that look like an address, put `?` and a space in front. To open a one-word name, such as a device on your home network, end it with `/`.

Your history is a file, like every setting you have met: a small database in Firefox's folder under `~/.config/mozilla/firefox`. Each visit adds a line with the address, the page's title and the time. When you type, Firefox does not look for the newest match. It ranks pages by how often and how lately you went there, so three letters are often enough for a page you use every day. That is the same idea as `Ctrl+R` in bash and as `zoxide`: what you did before is the best guess at what you want now.

The find bar has a limit that follows from how it works. It searches the text the page holds at this moment, inside the page's process. Words inside a picture are not text, so they are never found. A long page that loads more as you scroll holds only what it has loaded so far. And it looks at one tab only, never at the whole site.

## exercise
1. Predict first, for each line typed into the address bar and followed by `Enter`: an address, a search, or a file? `kernel.org`, `kernel org`, `kernel`, `? kernel.org`, `~/Downloads`.
2. Try the first three, each in a new tab.
3. Now change one thing: type `runit/` with the slash. Predict what Firefox does, then look.
4. Without the mouse and without loading anything new, go back to the tab that shows `kernel.org`.
5. Open your history and your downloads with the keyboard, and close them again.

```hint
Look for a space, for a dot with an ending that sites use, and for the sign in front. A slash at the end says "this is a name, not a word". For step 4, one of the signs searches the open tabs.
```

```answer
1. kernel.org     address: no space, and .org is an ending for sites.
   kernel org     search: a space cannot be part of a site's name.
   kernel         search: one word with no dot.
   ? kernel.org   search: the ? in front decides, whatever follows.
   ~/Downloads    a file: the line starts with ~/, so Firefox lists
                  the folder.

2. Ctrl+T before each one. The first opens the site, the other two
   show your search engine's results.

3. The slash makes it an address, so Firefox looks for a site named
   runit. None exists, and an error page says the site was not found.
   No search was made.

4. Ctrl+L, then % kernel and Enter. Firefox switches to the open tab.
   Alt+1 to Alt+9 work too, if you know its place.

5. Ctrl+H opens the history at the side; Ctrl+H again closes it.
   Ctrl+Shift+Y opens the downloads window; Super+Shift+Q closes that
   window. Firefox goes on, because its main window is still open.
```

## quiz
```quiz
q: In Firefox's address bar, `kernel.org` opens a site but `kernel org` gives search results. What rule decides?
a: Firefox treats a line as an address only if it looks like a site's name: no space, and a dot followed by an ending that sites use. A space cannot be in a site's name, so the second line is handed to the search engine.
```

```quiz
q: In Firefox's address bar, typing `file.txt` gives search results, but `notes.md` makes Firefox look for a site. Neither is a site you know. Why the difference?
a: Firefox judges by the ending. `.md` is an ending that site names use, `.txt` is not, so only the first looks like an address. Firefox knows nothing about your files. A `?` and a space in front forces a search.
```

```quiz
q: When you search from Firefox's address bar, who learns the words you typed, and how do they get there?
a: The search engine does. Firefox puts the words at the end of an address of the engine and opens it, so the words travel to that site as part of the request. Pages found from your own history with `^` are looked up on this PC and sent nowhere.
```

```quiz
q: A word is plainly visible on a web page, but Ctrl+F in Firefox reports no match. Name two reasons that follow from how the find bar works.
a: The find bar searches the text the page holds now. The word may be inside a picture, which is not text, or in a part of the page that has not been loaded yet. A third: Match Case or Whole Words is ticked.
```

```quiz
q: You read a page last week and want it again. Why is `^` and a few words in Firefox's address bar quicker and more private than a new web search?
a: `^` searches your history, a database file on this PC, by title and address. Nothing is sent to a search engine, no result list has to be read, and the page you visited is ranked by how often and how lately you used it.
```

```quiz
q: In Firefox's address bar, which sign limits the list to open tabs, and which to your history?
a: `%` and a space for open tabs, `^` and a space for history. (`*` is for bookmarks, `?` forces a search.)
```

## mistakes
- Typing an address with a space in it. The space makes the whole line a search, and the words go to the search engine. Remove the space.
- Typing a one-word name, such as a device at home, and getting search results. One word with no dot is a search. End it with `/`.
- Scrolling a long page to look for one word. `Ctrl+F` finds every place and counts them.
- Searching the web again for a page you read last week. Your history has it: `^` and a word of its title, or `Ctrl+H`.
- Expecting `Ctrl+F` to search the whole site. It reads only the page in the tab in front; the site's own search box, or `? words`, covers the rest.

## recap
- The address bar decides by the look of the line: a site's name, numbers or a path is opened, everything else is searched.
- A search is an address of the search engine with your words in it, so the engine sees them; on this PC nothing is sent before `Enter`.
- `^`, `%` and `*` search your own history, tabs and bookmarks on this PC; `?` forces a search.
- `Ctrl+F` searches the text of the one page in front, as it is loaded now.
- History and downloads are your own lists: `Ctrl+H` and `Ctrl+Shift+Y`.

## next
Next: the two extensions Firefox carries on this PC, what an extension is allowed to see, and the file of rules that sets Firefox up.
