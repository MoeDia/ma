---
id: home-folders
title: Your home, kept in order
part: system
order: 200
minutes: 18
needs: [files-and-paths]
---
## idea
Your home folder, `~`, is the one branch of the tree that is yours. Outside it you can read most things and change almost nothing. Inside it live two very different kinds of things: your own files, and the notes that dozens of programs keep about you. The problem is to keep the first kind easy to find and the second kind out of the way, without losing either.

Your own files go in five plain folders, made when this PC was set up. Programs know them, so things land in the right place by themselves:

```keys
Documents    yours to fill
Downloads    what Firefox, the downloads pop-up, torrents and LocalSend save
Music        what the music player reads; songs put here show in its library
Pictures     Screenshots and Wallpapers are inside it
Videos       Recordings is inside it
```

A program does not guess these names. It asks, and the command `xdg-user-dir` gives the same answer on the command line: `xdg-user-dir PICTURES` prints the path of your pictures folder. The answers are written in one small file, `~/.config/user-dirs.dirs`.

Everything else in your home belongs to programs, and it is kept out of sight by a rule as plain as it sounds.

```term dotfile
a file or folder whose name starts with a dot; ls leaves such names out of a listing unless you ask for all
```

`ls -a`, or the short name `la`, shows them. The main ones:

```keys
.bashrc, .bash_profile    the shell's own settings
.config                   one folder of settings for each program
.local/bin                the small scripts behind your keys
.local/share              what programs need to keep: lists, icons
.local/state              what programs remember: the chosen wallpaper
.cache                    copies made to save time: thumbnails
```

The split has a purpose. Each place answers one question: what is lost if this is deleted?

## example
List your home twice, the second time with everything:

```output
~ $ ls
Documents  Downloads  Music  Pictures  Videos
~ $ ls -a
.cache   Documents  Pictures       .bash_profile  .hushlogin
.config  Downloads  Videos         .bashrc
.local   Music      .bash_history  .gitconfig
~ $ xdg-user-dir PICTURES
/home/you/Pictures
```

The second list holds the first, and more: every name that starts with a dot. Yours will be longer, because programs add their own as you use them, and a `notes.md` is there once you have kept a note with the launcher.

Now the case that surprises. `.config` is hidden. Predict what this shows, with no `-a`:

```output
~ $ ls ~/.config
btop     gtk-4.0      mpv    service             xdg-desktop-portal-wlr
eww      gtklock      nvim   sway                xfce4
fnott    lazygit      rmpc   Thunar              mimeapps.list
foot     libreoffice  rofi   transmission        user-dirs.dirs
gtk-3.0  mpd          satty  xdg-desktop-portal
```

Everything inside shows. Hiding is not a property of the folder. It is only the habit of `ls` to skip names that begin with a dot, in the folder it lists. Listing your home skips the name `.config`. Listing `.config` itself finds names like `foot` and `sway`, which begin with no dot, so nothing is skipped.

It follows that a dot protects nothing. A hidden file can be read, changed and removed like any other. The dot keeps your listings short, and that is all it does.

## deeper
Here is what lives where, sorted by what a loss would cost:

```picture
 place             holds                          if it is deleted
 ----------------  -----------------------------  ---------------------
 Documents, ...    your own work                  gone for good
 ~/.config         settings, a folder per app     the app starts as new
 ~/.local/share    what apps must keep            that data is gone
 ~/.local/state    what apps remember             they forget
 ~/.cache          copies made to save time       time, not work, is lost
 /run/user/...     notes for this login only      emptied at every logout
```

You have met most rows already. The wallpaper you chose is one line in `~/.local/state/wallpaper`: delete it and the next login starts black, but no picture is lost. The small pictures of the wallpaper menu are in `~/.cache/wallpapers`: delete them and the menu draws them again, a little slower once. The number the brightness keys remember is in the last row, a folder that exists only in memory and only while you are logged in.

The rule is not perfect, and it is honest to say where. The clipboard history is kept under `~/.cache`, and nothing can make it again. The pictures of the volume pop-up are there too, and they come back only when the command `render-levels` draws them. "Safe to delete" means your own work survives, not that nothing changes.

The five visible folders are not fixed by their names either. A program that needs the pictures folder asks, as `xdg-user-dir` does, and the answer comes from the lines in `~/.config/user-dirs.dirs`. This explains a puzzle. Rename `Pictures` to `Photos` in the file manager and take a screenshot: a new `Pictures` folder appears, with the screenshot in it. The script asked where pictures go, the file still said `Pictures`, and the script made the folder again. The names in that file and the names in your home must change together.

It is the same idea as in the lesson on the look: on this PC a setting is a line in a file, and a program reads the line each time it needs the answer.

## exercise
1. Take a whole-screen screenshot with `Super+Shift+S`. In a terminal, go to the folder it landed in and list it.
2. Predict: does `ls ~/.local` need `-a` to show what is inside? Try it. Then list `~/.local/state`.
3. Print the path of your videos folder with one command. Then find the line that gave that answer: `grep VIDEOS ~/.config/user-dirs.dirs`.
4. Predict, without deleting anything: which of these three would come back by itself after being deleted, and which is gone for good? A thumbnail in `~/.cache/wallpapers`; a letter in `~/Documents`; the file `~/.local/state/wallpaper`.
5. Change one thing: run `ls -a ~/Pictures`. Predict first whether it shows more than `ls ~/Pictures`.

```hint
Screenshots live one level below the folder that xdg-user-dir PICTURES prints. For step 2, look at the first character of each name inside the folder, not at the folder's own name.
```

```answer
1. cd ~/Pictures/Screenshots
   ls
   The new file is named after the moment, like
   2026-12-18_09-41-07.png

2. No. ls ~/.local prints
   bin  share  state
   None of those names starts with a dot, so none is skipped.
   ls ~/.local/state shows at least  sway.log  wallpaper

3. xdg-user-dir VIDEOS
   /home/you/Videos
   grep prints the line
   XDG_VIDEOS_DIR="$HOME/Videos"
   $HOME stands for your home folder.

4. The thumbnail comes back: the wallpaper script makes it again the
   next time the menu opens. The letter is gone for good: it was
   your own work and nothing else holds it. The state file does not
   come back, but nothing of yours is lost: the PC forgets which
   picture you chose, and you choose again.

5. It shows the same two names, Screenshots and Wallpapers. -a adds
   only names that start with a dot, and that folder has none.
```

## quiz
```quiz
q: In bash, `ls` in your home does not show the folder `.config`. Why not, and what does that protect the folder from?
a: Its name starts with a dot, and `ls` leaves such names out unless you add `-a`. It protects nothing: the folder can be read, changed and removed like any other. The dot only keeps listings short.
```

```quiz
q: `.config` is a hidden folder, yet `ls ~/.config` shows foot, sway and the rest without `-a`. Why are they not hidden too?
a: Hiding is decided name by name, in the folder being listed. The names inside `.config` do not start with a dot, so `ls` skips none of them. Only the name `.config`, seen from the home folder, is skipped.
```

```quiz
q: On this PC you rename the folder Pictures to Photos in the file manager and then take a screenshot. Where does the screenshot go, and why?
a: Into a new folder `Pictures/Screenshots`. The screenshot script asks where pictures go, and the answer comes from a line in `~/.config/user-dirs.dirs` that still says `Pictures`, so the script makes that folder again. The line must be changed too.
```

```quiz
q: Someone deletes everything in ~/.cache to free space. Is any of their own work lost? Name one thing that returns by itself and one that does not.
a: No work of their own is lost: `.cache` holds what programs made for themselves. The wallpaper thumbnails are drawn again when the menu next opens. The clipboard history, which this PC also keeps there, does not come back.
```

```quiz
q: What kind of thing belongs in ~/.config, and what in ~/.local/state?
a: `~/.config` holds settings, one folder for each program: what you or the system chose. `~/.local/state` holds what programs remember from use, such as which wallpaper was picked. Deleting the first resets a program; deleting the second makes it forget.
```

## mistakes
- Saving your own files inside `.config` or `.local`. They get lost among program settings, and a clean-up may remove them. Keep them in `Documents`, `Pictures` and the other plain folders.
- Mixing `Music` and `music`. Big and small letters differ, and the music player reads only `Music`.
- Deleting a dotfile to "clean up". A program loses its settings or its memory. Find out which row of the table it belongs to first.
- Thinking a hidden file is private or safe. Anyone who can use your login can list it with `ls -a` and read it.
- Renaming one of the five folders in the file manager only. Programs still ask the file `user-dirs.dirs` and make the old folder again.

## recap
- Your own files live in five plain folders; everything programs keep about you lives in names that start with a dot.
- A dot only makes `ls` skip the name in a listing; `ls -a` shows it, and the file is as open as any other.
- Settings are in `~/.config`, kept data in `~/.local/share`, remembered state in `~/.local/state`, and copies that save time in `~/.cache`.
- Programs do not guess where pictures or videos go: they ask, and the answer is a line in `~/.config/user-dirs.dirs`.

## next
Next you copy, move and remove files from the terminal, and see what each of the three really does to a name.
