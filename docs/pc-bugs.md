# The owner's bugs and changes (19 Dec 2026)

Fixed before the walk through `pc-checklist.md`. Ticked only when the real screen shows it.
For the walk, the session runs each check on the screen, slowly, one by one, and the owner says
what they saw.

## Installing and updating
- [ ] 1. LocalSend, on this PC and in what the project installs, so every install from the ISO has it.
- [ ] 2. Faster package downloads during the install.
- [ ] 3. The ISO's installer gets a simple, friendly interface, less intimidating (the owner named the look to aim for in chat).
- [ ] 4. LibreOffice: only the Word, Excel and PowerPoint equivalents.
- [x] 5. Boot fully silent and hidden: white text flashes briefly on the way.

## Lock screen
- [x] 6. The lock screen shows the same picture as the desktop.
- [x] 7. After waking it, the monitor never goes off while the password is typed: 8 s from the last key (owner, walkthrough).
- [x] 8. After locking, about 8 s before everything goes off (5 now).

## The look
- [x] 9. Text is smooth (anti-aliased) in Firefox's top bar and everywhere else.
- [ ] 10. A smaller pointer.
- [ ] 11. No empty spaces in Firefox's top bar.
- [ ] 12. Notices: text and font as in the terminal.
- [ ] 13. The calendar and the notices line up with the window frames.

## The bar
- [ ] 14. A click on the clock opens the timer.
- [ ] 15. The calendar opens on a click on the date, not on hover.
- [x] 16. No play sign in the bar at all; the shortcut stays (owner, walkthrough).
- [ ] 17. The media button controls the right source (it drove a closed YouTube video whose tab was still open).
- [x] 18. ع is centred in the layout sign when switching.
- [x] 19. The red recording sign is centred and aligned.

## Pop-ups and menus
- [ ] 20. Timer: a small pop-up with presets (10, 15 minutes and so on) and a custom time; what is left shows by the clock with a small hourglass.
- [ ] 21. Wallpaper picker redesigned: spacing and alignment are wrong.
- [ ] 22. Clipboard menu redesigned.
- [ ] 23. Clipboard menu: delete one entry, delete all.
- [ ] 24. Bluetooth menu: cleaner and larger; its key pressed again behaves.
- [ ] 25. Bluetooth menu closes with the normal close key.
- [x] 26. Volume and brightness pop-ups: no glitches; brightness works (broken now).
- [ ] 27. The calculator works, menu and function (broken now).
- [ ] 28. WireMix: an icon in the launcher, and a key of its own.

## Apps and keys
- [ ] 29. Neovim: no glitches, such as the small artifact when a command starts.
- [ ] 30. Transmission goes; a lighter, faster terminal torrent app comes.
- [ ] 31. Torrents (rTorrent, chosen by the owner): grab a magnet link, drop it in and pick which files to download, all quickly.
- [ ] 32. Thunar: a double click on a picture opens it.
- [ ] 33. Thunar: the top bar redesigned, aligned.
- [ ] 34. Thunar: USB drives mount by themselves; its pop-ups look right.
- [ ] 35. Super+Shift+R works.
- [ ] 36. Text files (.md, .txt and so on) open in Neovim.

## Added on 19 Dec 2026, evening
- [x] 37. The PC starts at the lock screen, never at an open desktop.
- [ ] 38. The bar shows each USB drive, with a proper Eject.
- [ ] 39. Questions such as "Save Document?" have a frame and a clean design.
- [ ] 40. The launcher, the calculator, and every menu: no horizontal lines.
- [ ] 41. The music player fits the theme.
- [ ] 42. Wallpaper picker: no lines, title and painter on top, opens at the picture in use, no search.
- [ ] 43. Nothing flickers, pops in late or jumps.
- [ ] 44. Smooth scrolling, at the screen's 144 Hz.
- [ ] 45. A wide hunt for bugs nobody reported. Found and fixed:
  - the screen fell from 144 to 120 Hz at every reload of Sway;
  - every restart of the bar left its helper programs running;
  - the menus drew first and filled in after; the clipboard closed and reopened at each delete;
  - the bar showed for 40 ms before the lock at start;
  - a file chosen in Thunar turned black on blue when another window had the keys;
  - Firefox's right-click menu, address list and find bar were grey; its scrolling jumped;
  - Syncplay was white; LibreOffice flashed its logo for one frame;
  - reopening a torrent's file list cancelled the torrent; its list used under half its window;
  - Arabic was blank in the terminal and in an ill-matched font in notices.
  - the installer stayed with a download server that had turned slow (10 minutes for 1 %);
  - a fresh install: LibreOffice opened with a white welcome box, LocalSend was pink, the home folder was readable by every account.
  - Enter in the screenshot editor did nothing; now it copies and closes, as the lesson says.

## From the walkthrough (19 Dec 2026)
- [x] 48. Awake again behind the lock, everything goes off after the same 8 s.
- [x] 49. A wrong password is refused at once (2 s before).
- [ ] 50. The bar's boxes have a Void green frame.
- [ ] 51. The timer's menu closes on a second click, and one click picks a row in every menu.
- [ ] 52. The timer shows a circle that empties, not an hourglass.
- [ ] 53. The calendar's month and year are centred between their arrows; clicks beside the letters count.
- [ ] 54. The timer's circle is Void green; the clock stands in the middle of its box.
- [ ] 55. Quick clicks on the calendar never send the year to 0.
- [ ] 56. Every pop-up is the active window: green frame, grey windows behind, and the close key means it (it closed the window behind).
- [ ] 57. A YouTube video left paused on another page does not start again from the key.
- [x] 58. The launcher is a smaller box with its entries centred.
- [ ] 59. The calculator is a smaller box that shows only the answer; currencies, sums and 24k gold per gram in AED; no crypto site and no error.
- [ ] 60. The clipboard list is narrower, its entries centred, no typing field: arrows, Enter, D and Shift+D.
- [ ] 61. The key list is compact: the keys end and the actions start at the middle of the box, written as on the keyboard (Super+D, Super+/).
- [ ] 62. The home folder is grey like every other folder.
- [ ] 63. After the calendar or the USB panel closes, the window under the pointer is the active one.
- [x] 64. The calculator is one line: the answer comes on Enter, Enter again copies it; nothing old is kept.
- [ ] 65. The timer menu is narrow and its entries centred.
- [ ] 66. Super+T opens Transmission, in the desktop's look; no torrent script. Add a magnet, pick files, open the folder, set the download folder, copy a magnet link.
- [x] 67. The calculator box is smaller, typing centred; the answer is ordinary text (Backspace edits it).
- [ ] 68. The timer menu and the key list are smaller.
- [ ] 69. Super+D is a box on the bar that guesses the program as you type.
- [ ] 70. The bar is separate boxes: workspaces as squares (green where you are), user, date and layout each in its own box.
- [x] 71. The bar's boxes are back, a little see-through; the workspaces in use are triangles with an empty eye.
- [x] 72. Super+D is one small box for programs and sums; Super+C is gone.
- [x] 77. A worked-out answer in the Super+D box shows in green, and Backspace makes it plain.
- [x] 73. Typing in the timer sits in the middle of its box; no circle beside the clock.
- [x] 74. The pointer is white and a comfortable size.
- [x] 76. The terminal prompt ends in a green `$`, red after a failed command.
- [x] 78. In Super+D, `n:` and text adds a note to ~/notes.md, parted by a line of dashes.
- [ ] 79. Clipboard pictures show sharp.
- [ ] 80. The key list is grouped under headings, repeated keys on one row.
- [ ] 81. The bar's boxes have no frame; the desks are numbers again, only those in use; the clock's seconds are plain.
- [ ] 82. The stopwatch shows on the bar; the timer and stopwatch send no notices.
- [ ] 83. Notices look like a small terminal: its font, size and black, compact.
- [x] 84. The timer menu says Start stopwatch; a typed number of minutes is used as typed, not matched to a row.
- [ ] 85. Menus without a typing field ignore typing (power, wallpapers, clipboard, notice actions, screen share): a stray key never picks a row.
- [x] 86. Notices take the bar's look (its font, no frame) on solid black.
- [x] 87. The empty clipboard says "Nothing copied yet", centred in its box.
- [ ] 88. Bug hunt (21 Dec 2026): the notice-action and screen-share pickers no longer narrow as you type and get the usual menu frame; the clock turns green under the pointer like other clickable labels; the key list says Super+Enter; lessons, decisions and the checklist match the system again.
- [ ] 89. The bar is one black strip on the top edge, not separate boxes.
- [ ] 90. The lights no longer flash when changes are applied: they restart only when their program changes.
- [ ] 91. The bar is a 40 px rail down the left edge: desks at the top, the stacked time in the middle, the date and layout at the foot; pop-ups open beside it.
- [x] 92. Pictures no longer close the moment they open: imv was replaced by gThumb (93); the pointer theme has every pointer name and still looks the same.
- [x] 93. Pictures open in gThumb, which also rotates, flips, crops and resizes, and saves; imv is gone.
- [x] 94. The rail's first word and its layout line up with the window frames (now 12 px inside its own frame; see 95 and 97).
- [x] 95. The rail is a ruler of the day (eww), floating like a window with a green frame: a tick every 10 minutes, the time riding on it in Iosevka (white hour, green minutes), DESK over the desks, the date with a large day, EN as a small key, everything 12 px inside the frame.
- [ ] 96. The rail comes back by itself after sleep, or when the monitor is unplugged and plugged in.
- [x] 97. The rail is calmer: one font, three sizes, one grey for words, a darker ruler numbered only at 6, 12 and 18; ↓ marks the timer and ↑ the stopwatch.
