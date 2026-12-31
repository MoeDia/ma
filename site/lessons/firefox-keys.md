---
id: firefox-keys
title: Firefox without the mouse
part: system
order: 330
minutes: 20
needs: [six-keys]
---
## idea
You know that a chord with `Super` belongs to Sway: Sway takes it before any window hears of it. Every other key goes to the window that has the focus. Firefox is such a window, and it has a problem of its own to solve. One window must hold many pages, and you want to move among them, close them and get them back without reaching for the mouse.

Firefox is the only browser on this PC. It has no key on the desktop: press `Super+D`, type `fire` and press `Enter`.

```term browser tab
one page inside a browser window, shown in the strip at the top. It has nothing to do with the Tab key.
```

```term address bar
the box at the top of the window that shows the page's address. You type a new address or a search there.
```

A handful of keys do most of the work:

```keys
Ctrl+T              a new tab, the cursor already in its address bar
Ctrl+W              close the tab in front
Ctrl+L              jump to the address bar; the whole address is selected
Ctrl+Tab            the next tab (with Shift: the one before)
Alt+1 to Alt+8      the tab at that place, counted from the left
Alt+9               the last tab, however many there are
Alt+Left, Alt+Right back and forward through the pages this tab has shown
Ctrl+R              load the page again
```

Closing is safe, because Firefox writes down what you close.

```term session
the list Firefox keeps of every open window and tab, and of the ones closed lately. It is saved in your home while you browse.
```

`Ctrl+Shift+T` undoes the last close, whatever it was: a tab or a whole window. Press it again for the close before that. Firefox keeps the last 25 closed tabs of each window and the last 5 closed windows.

Two keys close more than a tab. `Ctrl+Q` ends Firefox with every window; it sits beside `Ctrl+W`, so Firefox asks before it obeys. `Super+Shift+Q` is the desktop's key for closing a window: on Firefox it closes the window with every tab in it, and when that was the only Firefox window, Firefox itself ends.

New tabs and the first page are empty on purpose: a blank page, no news, no sponsored tiles. The cursor waits in the address bar. So after a start Firefox looks as if it had forgotten everything. It has not: the session of last time is still in its file.

## example
Open a tab, close it by mistake, and bring it back. Before the last line, say what you expect: a blank tab, or the page?

```keys
Super+D, fire, Enter       Firefox opens a window
Ctrl+T                     a new tab, the cursor in its address bar
voidlinux.org, Enter       Void's home page in that tab
Ctrl+W                     the tab is gone
Ctrl+Shift+T               the tab is back
```

The tab comes back on the same page, at its old place in the strip, and `Alt+Left` still goes back through what it showed before. Firefox did not open the address again in a new tab: it took the whole tab out of the list of closed ones.

Now the case that surprises. Read all of it before you try it, because this lesson closes with the window.

```keys
Super+Shift+Q              the only Firefox window closes: Firefox ends
Super+D, fire, Enter       Firefox starts with one blank tab
Ctrl+Shift+N               nothing happens
Ctrl+Shift+T               every tab of last time is back, this lesson too
```

`Ctrl+Shift+N` reopens a window that was closed while Firefox went on running in another window. After a new start that list is empty, so the key has nothing to do. `Ctrl+Shift+T` looks further: when nothing was closed since the start, it brings back the whole session of last time. The same command is in the menus: press `Alt`, then History, Restore Previous Session.

## deeper
Three programs may want the same key, and they are asked in a fixed order.

```picture
 a key is pressed
       |
       v
 Sway        a binding of its own (every Super chord)?   Sway acts
       | no
       v
 Firefox     one of its reserved keys?                   Firefox acts
       |       Ctrl+T  Ctrl+W  Ctrl+N  Ctrl+Q  F11
       | no
       v
 the page    does the page's own program take it?        the page acts
       | no
       v
 Firefox     any other Firefox key (Ctrl+L, Ctrl+F ...)  Firefox acts
```

A page is a program too, and Firefox lets it use the keyboard: a mail page may take `Ctrl+F` for its own search. Only a few keys are reserved, so that no page can stop you from opening or closing a tab. If a Firefox key does something odd on one site and works on the next, the page took it.

Firefox is also more than one process. Each site runs in a process of its own, beside the main one that draws the window:

```bash
ps -e -o pid,ppid,comm | rg 'firefox|Web'
```

```output
 7578     1 firefox
 7805  7737 WebExtensions
 8008  7737 Isolated Web Co
 8069  7737 Isolated Web Co
 8301  7737 Web Content
 8390  7737 Web Content
```

Your numbers and the count of lines differ. `|` inside the quotes means "or" to `rg`. The lines under `firefox` are its helpers: pages, and the extensions. Their parent, 7737 here, is a small process that Firefox keeps only to start them. This is the process tree you met with `ps`, and it explains two things. A page that hangs or crashes takes its own process with it, and the other tabs go on. And closing a tab gives memory back, because its process ends. Firefox shows the same list itself: `Shift+Esc` opens a page with the memory and the processor share of each site.

The session is a file in Firefox's folder under `~/.config/mozilla/firefox`, saved again and again while you browse. That is why it outlives the process that wrote it, and why `Ctrl+Shift+T` can reach back past a restart. The limit: Firefox keeps one last session only. Start it, close it again, and the session before that is gone.

## exercise
Use the keyboard only.

1. Predict first. You open three tabs, on `voidlinux.org`, `docs.voidlinux.org` and `man.voidlinux.org`, then close the third and then the second. You press `Ctrl+Shift+T` once. Which page comes back, and where in the strip?
2. Do it. Then use `Alt+1`, `Alt+2` and `Alt+9` to move, and put a new address into the first tab without deleting the old one by hand.
3. Change one thing. Open a second Firefox window with `Ctrl+N`, load `voidlinux.org` in it, and close that window with `Super+Shift+Q`. Predict: does Firefox end? Which keys bring the window back?
4. Press `Shift+Esc` and find the row of the site that uses the most memory.

```hint
Closed things come back in the opposite order: the last one closed is the first to return. For step 3, count the Firefox windows that are left after the close.
```

```answer
1. docs.voidlinux.org comes back, as the second tab. The last tab closed
   is the first to return, and it returns to its old place. A second
   Ctrl+Shift+T brings man.voidlinux.org back as the third.

2. Ctrl+T, voidlinux.org, Enter. Ctrl+T, docs.voidlinux.org, Enter.
   Ctrl+T, man.voidlinux.org, Enter. Ctrl+W, Ctrl+W, Ctrl+Shift+T.
   Alt+1, then Ctrl+L: the address is selected, so what you type
   replaces it. Enter loads it in the same tab.

3. Firefox does not end: the first window is still open, and Firefox
   ends only with its last window. Ctrl+Shift+N reopens the closed
   window, and so does Ctrl+Shift+T, because that close was the last
   thing closed.

4. Shift+Esc opens a tab with one row for each process: its name, its
   memory and its share of the processor. The numbers are yours.
   Ctrl+W closes that tab like any other.
```

## quiz
```quiz
q: In Firefox you close tab A, then tab B, then tab C. You press Ctrl+Shift+T once. Which tab comes back, and why that one?
a: C. Firefox keeps closed tabs in the order they were closed and gives back the last one first; a second press brings B, a third A.
```

```quiz
q: On this PC you press Super+Shift+Q on the only Firefox window and lose ten tabs. You start Firefox again and see one blank tab. What brings the tabs back, and why does Ctrl+Shift+N not do it?
a: Ctrl+Shift+T, or History, Restore Previous Session. Firefox ended with its last window, and the list of closed windows that Ctrl+Shift+N reads starts empty in a new run. Ctrl+Shift+T falls back to the saved session of the last run.
```

```quiz
q: Firefox has the focus and you press Super+D. Does Firefox ever see that key? Explain.
a: No. Sway looks at every key first and has a binding for Super+D, so it opens the launcher and passes nothing on. Only keys Sway has no binding for reach the focused window.
```

```quiz
q: On one web page Ctrl+F opens the page's own search box, not Firefox's find bar, yet Ctrl+T still opens a new tab there. Why the difference?
a: A page may take most keys before Firefox acts on them, and this page took Ctrl+F. Ctrl+T is one of the few keys Firefox reserves, so no page can take it.
```

```quiz
q: One Firefox tab hangs on a heavy page while the other tabs still scroll and load. What about the way Firefox runs makes that possible?
a: Each site runs in a process of its own. The hanging page keeps only its own process busy; the main process and the other sites' processes go on.
```

```quiz
q: In Firefox on this PC, which keys go straight to the address bar with the whole address selected, and which go to the last tab?
a: Ctrl+L for the address bar, and Alt+9 for the last tab (Alt+1 to Alt+8 pick a tab by its place).
```

## mistakes
- Pressing `Super+Shift+Q` to close one tab. It closes the window with every tab, because Sway knows windows, not tabs. Use `Ctrl+W`; if it happened, `Ctrl+Shift+T` brings the tabs back.
- Pressing `Ctrl+Shift+N` after starting Firefox again and concluding the tabs are lost. That key only knows windows closed in this run. `Ctrl+Shift+T` restores the last session.
- Starting and closing Firefox twice before restoring. Only one old session is kept, so the second start replaced the one you wanted. Restore first, then go on.
- Trying `Ctrl+1` to pick a tab. Here the tab numbers are on `Alt`: `Alt+1` to `Alt+9`.
- Clicking into the address bar and deleting the old address by hand. `Ctrl+L` selects all of it, and typing replaces it.

## recap
- Keys with `Super` go to Sway; all others go to the focused window, and in Firefox a page may take most of them before Firefox does.
- `Ctrl+T`, `Ctrl+W`, `Ctrl+L` and `Alt+` a number open, close, address and pick tabs.
- Firefox keeps a session of open and closed tabs in a file, so `Ctrl+Shift+T` undoes a close, even the close of the whole program.
- Each site runs in its own process: one bad page cannot stop the others, and `Shift+Esc` shows what each one costs.

## next
Next: the address bar itself, which decides for every line you type whether it is an address or a search, and the lists Firefox keeps of where you have been.
