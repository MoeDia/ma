# Progress

**Done when:** `make check` exits 0:
- the ISO builds twice, byte for byte the same;
- it installs in the QEMU test VM;
- every app in `docs/decisions.md` starts and does its job (scripted checks);
- real VM screenshots pass every measurement in `docs/design/README.md`;
- shellcheck and the linters show 0 findings;
- the learning site has the full course, typing and chess, with 0 broken links;
- a scan of the ISO and the test install finds no project or outside name.

Then, on the real PC: `check-lights`, plus the GPU, 144 Hz and Steam checks.

## Milestones
| # | Milestone | Check | State |
|---|---|---|---|
| M0 | Tools: QEMU, the verified Void live ISO, a Void build VM | `xbps-query` works in the VM | done |
| M1 | Every program, its reason and its lesson | no program without a lesson | done |
| M2 | Base install: ISO, installer, services, sound, auto-login into Sway | VM install boots to Sway, clean logs | done; final clean install pending |
| M3 | Desktop: Sway, rofi, fnott, gtklock, eww, foot, fonts, GTK, cursor, icons, wallpaper | screenshots pass the measurements | — |
| M4 | Apps: Firefox, Neovim, herdr, Claude Code, terminal tools, mpd/rmpc, Thunar, Transmission, LibreOffice, zathura, mpv/gThumb, screenshots and recording, cliphist, bluetui, Steam, ddcutil | a start-and-do test per app | — |
| M5 | Lights and cooler display (`src/lights`) | 48 unit tests; `check-lights` on the PC | code done |
| M6 | Learning site engine, typing, chess | perft, engine answers over http | done |
| M7 | Course content | every tool covered, 0 errors | done (232 lessons) |
| M8 | Wallpapers: 200 links, credits, downloader, 1080p cache | download and cache test | — |
| M9 | Reproducible ISO, full VM run, release | `make check` exits 0 | — |

## Next: the final round on the PC (from 19 Dec 2026)
**Now:** every item of `docs/pc-bugs.md` is built, tested and installed on the PC; a box is ticked
when the owner has seen it on the real screen. Next: restart, then the checklist, each check run
by the session. The ISO built on the PC installs in a VM (42 of 42 apps and tools, clean logs).
The owner installed the release ISO on the PC and found a few bugs. The work moves to the PC.
Done when: every box in `docs/pc-checklist.md` is ticked with proof, every reported bug is fixed
and proven on the PC, nothing that checks ships (checklist § 15), `make check` exits 0, and the
final ISO is built on the PC and scanned by hand. Start with `CLAUDE.md` § Start here; the first
step is the reminder to discuss updating (checklist § 13).

## Done (19 Dec 2026, hardening pass asked by the owner)
- Fixed and committed tonight (each proven on the test PC unless noted):
  home folders; Firefox welcome tab and restored blank tab; chess finish shown early; the day
  model (no skipping, splitting or doubling; reloads keep their place; Enter on answers);
  installer retries, clock, names, passwords, boot fallback, package cache (code + shell
  proofs; clean install pending); every shortcut on the Arabic layout; no held-key repeats;
  media keys; sleep locks; DDC probe once; wallpaper thumbnails per file name; clipboard
  thumbnails; OCR cut by letters; bar scripts restart; clock and layout widths fixed; a Sway
  reload keeps the wallpaper; keys list monospace and in words; chess panel wraps.
- Final run (19 Dec 2026): release ISO from 981324f, 356 MB, sha256 5bd7b1d3…2eba0e, in
  ~/Downloads/void-20261218.iso with its .sha256. Clean install: five home folders, empty
  package cache, Firefox first start shows one tab (the site). Synced 981324f: app test 42/42,
  screen audit 19/19, media play/pause/resume, brightness asked again after a minute. Name
  scan of the ISO and the install: only upstream words (inside "sensor", and a kernel keyboard driver's name).
- Seen in the VM only: with uBlock and Proton Pass the site shows about 30 s later than in a
  profile without them (uBlock holds pages until its lists load; emulated CPU). Check on the PC.

## Course: deeper lessons and new ones (owner, 31 Dec 2026; walkthrough paused in Part 3 for it)
- Asked: "take the learning experience (information wise and understanding) to the next: improve
  the lessons' info even further and make more lessons"; also harden the system and its design.
- The standard: `docs/lesson-format.md` (deeper, recap, 4-6 standalone questions; the site adds
  recall by itself). Model lesson: `site/lessons/bash-pipes-redirects.md`.
- The plan: 233 lessons become 318 (85 new), in 31 batches of neighbours. The plan, the brief for
  helpers and the batch list are in the scratchpad `course/` with a copy in `/var/tmp/course/`
  (`python3 batch.py` lists the batches, `python3 batch.py N` one of them).
- `python3 tools/build-site.py --lint` lists lessons not yet in the new form.
- The helpers use the owner's Claude usage, and the five-hour limit is what paces the work: it
  was reached twice on 31 Dec (the second window lasted from 10:50 to about 11:40 and paid for
  about ten batches). All helpers stop when it is reached; their work is saved. A stopped helper
  is continued with a message; if its id is lost, start the batch again with the lessons left
  (`build-site.py --lint` names them). Run four at a time and tell them to work economically.
- The Claude Code program itself stopped once on 31 Dec at about 16:37 with six helpers running
  (the owner: "the bun issue, work around it"). All helpers stopped with it; their files and
  scratch folders stayed. Work around: four helpers at a time, each told to write a lesson file
  as soon as it is checked, a commit after every report. The scratchpad `course/` survived; the
  copy in `/var/tmp/course/` is the spare.
- Batches running at 17:05 on 31 Dec: 21, 26, 28. Interrupted with nothing written, to
  continue next: 30, 31. Not started: 29
  (start each with BRIEF.md, `notes.py N` and `batch.py N`; `review.py N` checks a finished one).
- Batches done, reviewed and committed: 1-20, 22-25, 27.
- The owner (31 Dec, after the course): "ditch the moving clock and rule idea from our main rail
  bar keep it clean and nice and well spaced and aligned and center everything proper 100% pixel
  by pixel". So the rail loses the day ruler and the clock that travels along it; the clock gets
  a fixed place. Changes the Bar row of decisions.md (their decision). Measure on the real screen.
- The owner (31 Dec): keep going until all 31 are done, then report the overall improvement as a
  percentage and the level of skill the whole course leads to.
- The editor's settings now match the course (C, Lua, its own settings file: see lessons.md).
- The owner (31 Dec, after the course): "ditch the moving clock and rule idea from our main rail
  bar keep it clean and nice and well spaced and aligned and center everything proper 100% pixel
  by pixel". So the rail loses the day ruler and the clock that travels along it; the clock gets
  a fixed place. Changes the Bar row of decisions.md (their decision). Measure on the real screen.
- The owner (31 Dec): keep going until all 31 are done, then report the overall improvement as a
  percentage and the level of skill the whole course leads to.
- The editor's settings are being matched to the course (the batch 17 helper tests in its scratch
  copy): Lua re-indented to 4 spaces on save while the lessons print 2; the Lua server warns
  "Undefined global vim" in the editor's own Lua files. Done already: C (home/.clang-format,
  home/.config/clangd/config.yaml).
- Also done on the side: 17 new typing stages (32 in all); lists drawn with dashes; the logs,
  the package check and the calculator's package fixed (see lessons.md, 31 Dec).
- After all batches: every `next` line names the real next lesson; "233" becomes the new count
  (how-to-use-this-course, decisions.md, checklist); decisions.md Learning site rows; make the
  build require the new sections; commit per batch.
- To ask the owner (cards): `tldr` has no pages until its first run with the network (the
  lesson says so; decisions.md says every lesson works offline), so fetch them when the ISO is
  built, or leave it; Firefox's toolbar hides the extensions' buttons, so uBlock's panel is
  reached only through about:addons (keep, or show the button); the SQL lessons' sample data names three
  real authors beside their books, as the release did (keep as public names of a lesson, or
  invent names); the editor's syntax plugin (nvim-treesitter) is installed but has no
  parsers and is never started, so it colours nothing (make it work at install, or remove it);
  the bash language server marks nothing without shellcheck, which is not shipped (ship it as a
  learner's tool, or leave bash unmarked); the site's small labels (h3, the block captions, the typing
  stats) are in the agreed faint grey, 4.4 : 1, a little under the 4.5 : 1 the course's own
  accessibility lesson teaches (keep, or use the muted grey, 6.5 : 1); a glossary page; a course map; 318 days and 20-30 minute lessons.
- Still open in the walkthrough: calculator and clipboard ("we will get back"), then parts 4-8.

## Stress plan (each item: trigger on the test PC, screenshot or command output as proof)
1. Bar: workspaces 1-9 all open (left chunk grows evenly, order 1..9), back to 3; long media
   title (right chunk never reaches the clock); Arabic layout (width change, no jump of other
   chunks); recording indicator on.
2. Pop-ups: volume 0, 100, mute, past 100; brightness with no DDC monitor.
3. Wallpapers: a picture with spaces/quotes/non-ASCII name; a portrait picture; delete the
   current one (thumbnail and state cleaned, black, no error); picker with 95 pictures.
4. Lock: wrong password, then right; lock twice.
5. Launcher: open twice; keys list; power menu.
6. Learning site: reload mid-typing, back button, midnight, day 234, old progress data.
7. Install path: review findings; network drop; NVMe naming.
8. Then: app test, screen audit, name scan, release ISO, merge.

## Notes
- QEMU keeps its own Caps Lock/Shift state for VNC typing; a failed vncdo key name can leave
  it stuck (typed "TEST"). Reboot the test PC to reset; check /sys/class/leds/*capslock.
- Never send `!` to the serial shell (bash history expansion); write files through base64.
- vncdo key names: `super-=` (not equal), `bsp`, `esc`, `caplk`; the `\s` sed class needs GNU sed.
- In this tool shell `ls` is an alias that can hang; use `/bin/ls`.
- vncdo types `:` only as `key shift-;`; it mangles `|` and `$`.
- The test VM has no GPU: after a test install, write `export WLR_RENDERER=pixman WLR_NO_HARDWARE_CURSORS=1` to the installed `/etc/profile.d/test-vm.sh` (with the serial login link). The shipped system has no VM code.
