---
id: settings-are-files
title: Your settings are plain files
part: system
order: 300
minutes: 22
needs: [what-void-is, home-folders]
---
## idea
Every program must be told how to behave: which keys it answers to, which colours and fonts it draws, where it saves. The problem is where to keep those answers, so that you can find one, change it, and undo the change when it goes wrong.

This PC has no settings app. Every setting is a line in a text file. That makes each one a thing you already know how to handle: you find it with `rg`, save a copy with `cp`, and the owner and the bits say who may change it.

```term config file
a text file a program reads when it starts, to learn how to behave. Config is short for configuration; this course says settings file as well.
```

The files live in three places, sorted by owner:

- **Your home.** `~/.config` holds one folder for each program: `sway/config` for the windows and keys, `foot/foot.ini` for the terminal, `rofi/` for the menus, `fnott/fnott.ini` for the notices, `mpv/mpv.conf` for video. `~/.bashrc` sets up the shell. These are yours, and no update touches them.
- **`/etc`.** Settings for the whole PC. Root owns them, so you change one with `sudoedit`, and xbps keeps your edits at an update.
- **`/usr/local`.** Files made for this PC alone, outside any package.

One mechanism explains most surprises with settings. A program reads its file once, when it starts, and from then on it works from the copy in its own memory. The file on the disk and the running program are two things. Saving the file changes nothing that is running until the program reads again:

- Sway reads again when you press `Super+Shift+C`.
- eww, which draws the bar, watches its files and reads them again the moment they are saved.
- foot reads its file for each new terminal window. Open windows keep the old settings.
- bash reads its files when a terminal opens. `source FILE` makes the running shell read a file now.

`~/.bashrc` ends by reading a file called `~/.bashrc.local`, if there is one. That file is yours alone. Put your own aliases and settings there, and `~/.bashrc` stays as it came.

## example
Find the gap between windows in Sway's file. The space in `'gaps '` keeps a line of notes out of the answer.

```bash
rg -n 'gaps ' ~/.config/sway/config
```

```output
28:gaps inner 8
29:gaps outer 0
```

Line 28 sets 8 pixels between windows. Now change the gap in the running Sway, not in the file. Predict what the file says afterwards.

```bash
swaymsg gaps inner all set 24
rg -n 'gaps inner' ~/.config/sway/config
```

```output
28:gaps inner 8
```

The windows moved apart at once, and the file still says 8. `swaymsg` hands a command to the Sway that is running, which changes the copy in its memory. Press `Super+Shift+C`: Sway reads the file again and the gap is 8 once more. The file is the lasting answer; the running copy is only for now.

Now the other direction, and the case that surprises. Add an alias to your own file and use it at once:

```bash
echo "alias today='date +%A'" >> ~/.bashrc.local
today
source ~/.bashrc.local
today
```

```output
bash: today: command not found
Thursday
```

`>>` added one line to the end of the file, and made the file, since it was not there. The first `today` failed: the line is on the disk, but this shell read its files when the terminal opened. `source` made it read the file now, and the second `today` printed the day. Yours will print today's.

## deeper
The two copies, drawn:

```picture
 on the disk                       in memory

 ~/.config/sway/config             sway, running
   gaps inner 8     -- start -->     gaps inner: 8
                    -- reload ->
                                        ^
        swaymsg gaps inner all set 24 --+   changes this copy only
```

A running program learns of a changed file in one of three ways. Most never do: they must be started again, as foot and bash are with each new window. Some read again when told, as Sway does at its reload key; many services answer the signal HUP by reading their file again instead of ending. A few ask the kernel to tell them when a file changes, and act by themselves, as eww does.

Which file is read? There are two schemes. In the first, the program takes the first file it finds and reads no other. Sway looks for `~/.config/sway/config` and then for `/etc/sway/config`, the file its package ships. Your file therefore replaces the package's as a whole, and if yours is missing Sway starts with the package's keys and none of this PC's. In the second scheme the files are read one after another and a later line replaces an earlier one. bash works like this: `~/.bashrc` first, then `~/.bashrc.local`, so what you write there wins.

Sway's file is a list of commands, the same ones `swaymsg` takes, run in order at start. That is why the example's command and line 28 look alike. Other programs use other forms: `foot.ini` has `key=value` lines under `[section]` headings, and `~/.bashrc` is shell code. In all three a line that starts with `#` is a note for people.

Some settings arrive as environment variables. They are still lines in a file: `~/.bashrc` holds `export EDITOR=nvim`, and every program started from the shell inherits it.

Where the simple story ends: not every program keeps plain text. gThumb and other GTK programs share one small database, `~/.config/dconf/user`, which is not text; `dconf read /org/gnome/desktop/interface/font-name` asks it one question. Firefox writes its own settings files while it runs, so an edit by hand is lost: change those inside Firefox.

## exercise
1. Open a new terminal with `Super+Enter`. Predict first: does `today` work there, though you never ran `source` in it? Try it, and explain.
2. Make a broken copy of foot's file and let foot check it. Predict what the check reports.
   `cp ~/.config/foot/foot.ini ~/try/foot-test.ini`
   `echo "fnt=Fira Mono" >> ~/try/foot-test.ini`
   `foot --check-config -c ~/try/foot-test.ini`
3. Run `xbps-query -o /etc/sway/config`. Who owns that file? Predict what Sway would use at its next start if `~/.config/sway/config` were not there.
4. Change one thing: in step 2 you used `>>`. Predict what `>` would have left in `foot-test.ini`.

```hint
Every new shell reads ~/.bashrc, and its last line reads ~/.bashrc.local. A settings file has its own words: one that the program does not know is an error, and the check names the line.
```

```answer
1. today
   Thursday

   It works. The new shell read ~/.bashrc when it started, and
   the last line of ~/.bashrc read ~/.bashrc.local. Only shells
   that were already open needed source.

2. err: config.c:1615: /home/you/try/foot-test.ini:50:
   [colors-dark].fnt: Fira Mono: not valid option

   (One line on the screen.) The new line landed at the end, line
   50, inside the last section, [colors-dark], and fnt is not a
   word foot knows there. Nothing changed for your terminals: the
   check only read a copy. rm ~/try/foot-test.ini tidies up.

3. sway-1.12_1: /etc/sway/config (configuration file)

   The package sway owns it. Sway takes the first file it finds,
   so without yours it would start with this one: the package's
   keys and look, and none of this PC's own.

4. One line, fnt=Fira Mono. > empties the file before it writes;
   >> adds to the end. On a real settings file the difference is
   the whole file.
```

## quiz
```quiz
q: You change a line in a program's settings file and save it, and the program behaves as before. Why, and what has to happen?
a: A program reads its settings file when it starts and then works from the copy in its memory. Saving changes only the file. The program must read it again: by a reload, as with Sway's Super+Shift+C, or by starting again.
```

```quiz
q: In Sway, `swaymsg gaps inner all set 24` widens the gaps at once, and after a reload they are narrow again. Explain both from where the setting is kept.
a: swaymsg changes the value in the running Sway's memory, so it shows at once, but the file still holds the old value. A reload reads the file again and replaces the copy in memory.
```

```quiz
q: On this PC you add an alias to ~/.bashrc.local. In which terminals does it work without doing anything more, and why?
a: In terminals opened after the change. Each new shell reads ~/.bashrc, which reads ~/.bashrc.local at its end. Shells that were already open read the files before the change; they need `source ~/.bashrc.local`.
```

```quiz
q: Sway looks for ~/.config/sway/config first and /etc/sway/config second. What does it use when both exist, and when only the second exists?
a: With both, only the one in your home: the first file found is read and no other. With only the second, the package's default file, so the keys and look are the package's, not this PC's.
```

```quiz
q: bash reads ~/.bashrc and then ~/.bashrc.local. Both define an alias with the same name. Which one counts, and why?
a: The one in ~/.bashrc.local. The files are read in order and a later definition replaces an earlier one, and ~/.bashrc.local is read last.
```

```quiz
q: Saving a changed file in /etc fails with "Permission denied". What is the cause and the right way to make the change?
a: Files in /etc belong to root, and your user has no write bit on them. Use `sudoedit /etc/FILE`: your editor works on a copy, and sudo writes it back as root.
```

## mistakes
- Saving a change and expecting it to show at once. The program still runs with the copy it read at start. Reload it or start it again.
- Adding a line with `>` when you meant `>>`. The whole settings file is replaced by that one line. Copy the file first, `cp FILE FILE.bak`, and read the line before `Enter`.
- A typo in Sway's file. On reload Sway keeps running and shows a bar at the top that reports the faulty line. Fix that line and press `Super+Shift+C` again. `sway -C` checks the file without a reload.
- Putting your own lines into `~/.bashrc`. They work, but they are mixed with the lines that came with this PC. `~/.bashrc.local` keeps yours apart and is read last.
- Editing a file in `/etc` with a plain editor. The save is refused, because root owns the file. Use `sudoedit`.

## recap
- Every setting is a line in a text file: yours in `~/.config` and `~/.bashrc.local`, the whole PC's in `/etc`.
- A program reads its file at start and then works from a copy in memory. A change counts when the program reads again.
- Sway reloads with `Super+Shift+C`, eww by itself, foot and bash with each new window.
- Know which scheme a program uses: first file found, or all files in order with the last word winning.
- Copy a settings file before you change it.

## next
Next you see how the desktop decides which program opens a file, in Thunar and from the terminal.
