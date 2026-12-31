# Lessons
Each rule comes from a correction by the owner or an incident; the newest are last.

## From corrections (18 Dec 2026)
- **A visual request is done only when the screen proves it.** Each one gets a measured check in `tools/audit-shots.py` (position, size, colour), seen failing on the old screen and passing on the new one. The green lock stars were "done" in a file but grey on screen.
- **gtk.css outranks an app's own CSS.** Colours and sizes for GTK apps (the lock field's stars and caret) go in `home/.config/gtk-3.0/gtk.css`, or they silently lose.
- **Edges line up with the windows.** The bar's first and last ink sit on the windows' frame columns, x 8 and 1911; a new surface's edges are checked against them.
- **Keys are tested by pressing them in the installed Firefox.** A page handler must claim (`preventDefault`) every key it acts on: Firefox's own Esc action cancelled the move to today.
- **A failed ISO build can leave /proc, /sys and /dev mounted in its folder.** Unmount (`findmnt -R`) before removing it; never `rm -rf` a build folder blind.
- **Shipped files never name another project or distribution, not even in a comment** (two sysctl comments credited other distributions' values). Sources belong in `docs/`, never in `rootfs/`, `home/`, `install/` or `iso/`; the whole-word name scan runs before every commit that touches them.
- **Before reporting, every request is checked against its proof**: a list of what was asked, each with the command, screenshot or check that shows it.

## Found on the final clean install (19 Dec 2026)
- **A tool that repoints missing folders runs after they exist.** `xdg-user-dirs-update` set Documents, Downloads, Music and Videos to the home folder because they did not exist yet; `install/user.sh` now makes the five first.
- **Firefox's first start on screen opens only what was asked for.** The password extension's welcome tab covered the learning site; setup's hidden first start now waits until both extensions are installed.
- **Hidden means hidden.** `#panel button { display: block }` outranked `button[hidden]`, so the puzzle's finish showed before the puzzle was solved. The site uses one `[hidden] { display: none !important; }`.
- **Unattended chains wait for success, not for any end.** A chain that waits for a build's `EXIT` line must require `EXIT 0`: stopping a build also writes an `EXIT` line.
- **Every key binding is placed by position** (`bindsym --to-code`): with ع active, letter-bound shortcuts did nothing. Toggles also get `--no-repeat`.
- **Text that changes width gets a fixed width** (the clock as wide as 10:00:00 AM, the layout as wide as EN), so a chunk's edges never move.
- **One owner per screen layer.** Sway's own background covered the wallpaper after a reload; only the wallpaper script draws the background now.
- **A shortcut that hides focus must give it back.** An opened answer kept focus and swallowed the Enter meant for finish.

## Found on the PC (19 Dec 2026)
- **In a udev rule every ATTRS must match the same parent device.** The USB ids sit on one parent and the interface number on another, so the lights' rules never matched; the interface's `modalias` holds both.
- **udev ignores a group that does not exist when it reads its rules.** The group is made at install, before the boot image, which carries the group list too (`/etc/dracut.conf.d/10-hostonly.conf`).
- **An LED is not a screen.** A screen's colour numbers sent straight to LEDs look blue; a light's colour is matched by eye on the real device.
- **A device's answer is not its effect.** The cooler display took every "off" and showed 99, then went dark 3 s late; what a device does is seen on the device, and timed there.
- **A background program inherits every open lock.** The level pop-up's program kept brightness's lock for good, so the second press waited for ever; locks are closed (`9>&-`) for anything that outlives the script.
- **A sign comes from a named font.** ⏸ fell to a colour emoji font and ▶ to another, so they differed in size and place.
- **Tests run in a sealed desktop, never on the owner's screen.** A test menu took their typing and a test's `pkill` stopped their wallpaper.
- **A setting given to Sway while it runs is lost at its next reload.** The 144 Hz mode was set by a script at start, so each reload fell back to 120 Hz; it now stands in Sway's config.
- **"Nothing flickers" is measured, frame by frame.** Each surface is recorded while it opens and the frames compared: everything must arrive in one change. Waiting for the whole list (`-sync`), icons drawn at their size beforehand, and updating a window in place instead of reopening it removed every late step.
- **What must never be seen is never started first.** The bar drew for 40 ms before the lock; now the lock starts the rest.
- **A program that starts helpers must also end them.** Waybar ends its scripts on SIGINT and SIGUSR2, not on SIGTERM.
- **Look at each window without the keys too.** Thunar's chosen file was right with the focus and black without it.
- **Each program reads its own font syntax.** A fallback list that foot understands gave the notices a letter size of 0; fallbacks belong in `/etc/fonts/local.conf`, for every program at once.
- **A speed measured once is not a speed kept.** A mirror won the 4-second test at 22 MB/s, then gave 0.2 MB/s for ten minutes; the installer now watches the download and changes mirrors.
- **The copy of a folder brings its mode.** `cp -a home/. ~/` made the home folder 775; the mode is set after the copy.
- **Look at a fresh install, not only at this PC.** The welcome box and the pink app showed only where nobody had been before.
- **Test the mouse as a person uses it.** Menus picked only on a double click, and the bar answered only on the letters; keys-only tests saw neither.
- **A state file read and written by clicks needs a lock.** Two quick clicks read it half written, and the calendar went to the year 0.
- **What looks active must be active.** A menu had the keys, but the close key still meant the window behind it.
- **A program's own download reaches more than it needs.** Qalculate also asked a crypto exchange, and its failure showed as an error in the calculator.
- **A theme's colour variants are not named alike.** Papirus calls its grey home folder user-grey-home, not folder-grey-home, so the home folder stayed blue.
- **A panel that takes the keyboard stops focus from following the mouse.** The calendar only needs Escape, which a Sway key gives it.
- **A stock app beats a script around another.** The torrent script needed three programs and many keys; Transmission does the five things the owner wants by itself.
- **Taking a frame away must not move what was inside it (21 Dec 2026).** The bar lost its boxes and its words slid 10 px; keep the spacing, make the frame invisible.
- **A menu with no typing field still searches what is typed (21 Dec 2026).** rofi filters a hidden line, so "p" and Enter in the power menu chose Power off; such rows must be permanent, with no typed entry.
- **A new pointer theme must have every pointer name (22 Dec 2026).** Vanilla DMZ lacks the newer names such as "default"; imv asked for it and crashed the moment the pointer entered, which looked like opening and closing at once. Test a theme with an app that sets its own pointer, from a freshly started program.
- **Stop a program by its number, never by matching its command text (22 Dec 2026).** `pkill -f` on a picture's path also matched the session's service supervisor, whose status text quotes recent service logs; it died, the session folder went with it, and the bar and every new window failed until a fresh login.
- **An inherited pointer set is read as icons too (22 Dec 2026).** GTK warned "Theme file for Vanilla-DMZ has no directories"; link the pointer pictures into the theme instead of inheriting the set.
- **In eww, `:visible` on a widget of our own does nothing (22 Dec 2026).** The empty USB slot kept a row in the rail; wrap such a widget in a box and hide the box. Its theme also paints labels unless they are set clear.
- **A screen that goes away takes the rail with it (25 Dec 2026).** After sleep eww still listed the rail as open, but nothing was drawn. Anything that must always show is tested by turning the output off and on, not only by restarting it.
- **A clean log is checked, not assumed (31 Dec 2026).** The kernel warned at every start that it had no wireless regulatory database: dhcpcd's question about wireless made it load a wireless layer this cabled PC never uses (`/etc/modprobe.d/wireless.conf` stops that). The session log filled with foot's and swayidle's standing complaints, which hid real errors; both are now silent. Read `dmesg --level=err,warn` and `~/.local/state/sway.log` after a change.
- **Every program a script calls is in the package list by its own name (31 Dec 2026).** The launcher calls `qalc`, but the list named only the library: a fresh install had no calculator, and here the first `update` would have removed it as an orphan. Compare `xbps-query -m` with `install/packages.txt`, and check `xbps-query -O` is empty and `xbps-pkgdb -a` silent, before an ISO is built.
- **Try what you tell the owner to try (31 Dec 2026).** A test card said "15% of 240" gives 36; the calculator printed nonsense, as Qalculate wants `15% * 240`. The launcher now reads "% of" itself, and a conversion that came back in mixed units is asked again for the one unit named.
- **What lives in the cache comes back by itself (31 Dec 2026).** The level pop-up's pictures were drawn once, at install; emptying `~/.cache` removed the pop-up for good. `level` now draws them again when one is missing. Proof: with an empty cache the pop-up showed at 50 %, and 63 pictures were back.
- **An installed package is not a working feature (31 Dec 2026).** The media keys were meant to reach mpv, and its package for that was installed, but nothing loaded it: only Firefox answered. `mpv.conf` now loads it. Proof: with a silent file playing, mpv stood in the players' list and went Playing, Paused, Playing on two orders. Not tried: the key itself on a film.
- **A name two packages offer is pinned (31 Dec 2026).** `lua` started Lua 5.1, which only comes along with a library of Neovim's, though the course teaches 5.4. The install now gives the name to 5.4 (`xbps-alternatives`), and the lessons type `lua`. Proof: `lua -v` prints 5.4.9.
- **The editor agrees with the course (31 Dec 2026).** Saving a C file reformatted it to another layout, which moved every line number the C lessons name, and the checker marked `bool` and `nullptr`, which the course writes, as errors. Two settings files in the home folder now say C23 and the lessons' layout. Proof: the checker reports 0 errors where it reported 2, and the formatter leaves all 42 whole C programs of the lessons unchanged. Not seen: a save in the real editor.
- **The editor leaves the course's Lua and its own settings alone (31 Dec 2026).** Saving re-indented Lua to four spaces while the lessons print two, saving the editor's settings file reshaped 77 of its lines, and the Lua checker marked `vim` in the editor's own files. A home settings file says two spaces for Lua, the settings file ships in the layout a save gives it, and one line names `vim` to the checker. Proof (in a scratch copy): a save leaves the settings file byte for byte unchanged with 0 marks, and 39 of 41 Lua listings as printed, the other two reshaped to match; on this PC the editor starts with 8 plugins and no message. Not seen: a save in the real editor's window.
- **A puzzle accepts every mate (31 Dec 2026).** The daily puzzle compared the last move with the one stored and refused another move that also mated. Now a last move that mates is right. Proof: 23 of the 600 puzzles have such a second mate, counted with the site's rules code. Not seen: the page itself accepting one.
- **Typing goes on where it stopped (31 Dec 2026).** The typing page kept the stage but not the line, so every day began the stage again and a slow typist could never pass it. Now each finished line is kept. Proof: the page's script driven by a stand-in page lost the line on reload before and kept it after. Not seen: the real page in Firefox.
- **The rail has three fixed groups (31 Dec 2026).** The owner dropped the ruler of the day and the travelling time. Measured on the screen: the time's ink runs from row 507 to 572, its middle 539.5, the frame's middle; top and bottom gaps 12 px; lines of the time 8 px apart; single signs and the layout key equal on both sides. Words of an odd width stand half a pixel off, which an even rail cannot avoid.
