---
id: theme-and-wallpapers
title: The look, and the picture behind
part: system
order: 170
minutes: 20
needs: [launcher]
---
## idea
The terminal, the menus, the bar, the notices and the file manager are separate programs, written by different people, each with its own idea of colours. Yet on this PC they look like one thing. The problem is how, when no program can reach into another.

There is no switch that does it. The look is a few values, written again into each program's own settings file:

```keys
#000000    the ground: pitch black
#cccccc    text: light grey
#62b086    the accent, which means "here"; green until a picture gives its own
#f58e84    red, which means live or wrong
```

The accent marks the focused window, the desk you are on, the chosen row in a menu. Red marks a recording, a critical notice, a failed command. The desktop is dark only: there is no light mode.

```term GTK
the toolkit most desktop apps here are built with, such as the file manager; it draws their buttons, lists and text
```

The fonts are part of the look: IBM Plex in windows, menus and notices, Iosevka on the bar, Fira Mono in the terminal, and IBM Plex Sans Arabic for Arabic. The pointer is white, 24 pixels. Each app keeps its own icon; folders are grey, since the accent is kept for "here".

Behind everything is the wallpaper.

```term wallpaper
the picture behind your windows
```

`Super+Shift+W`, "Wallpapers" in the launcher, or the command `wallpaper` opens a menu of small pictures, four across, starting at the one in use, with its title and painter on top. Choose with the arrows and press `Enter`. The picture is set at once, remembered, and set again at every login. The lock screen shows it too.

The menu shows every `.jpg`, `.png` or `.webp` in `~/Pictures/Wallpapers`. 163 dark old paintings come with this PC, already cut to the size of the screen. A picture you add is in the menu the next time you open it, under its file name.

## example
Put a picture of your own into the folder, here one named `mountain.jpg` from `Downloads`, and open the menu:

```bash
cp ~/Downloads/mountain.jpg ~/Pictures/Wallpapers/
wallpaper
```

`cp` copies a file: first the file, then the folder it goes into. The menu opens, and among the paintings is a row named `mountain`. Press `Enter` on it and the picture is behind your windows at once. Then ask what was remembered:

```bash
cat ~/.local/state/wallpaper
```

```output
/home/you/Pictures/Wallpapers/mountain.jpg
```

The whole memory of your choice is this one line in one small file: the place of the picture. At login a script reads the line and sets that picture. The lock screen reads the same file.

Now look for the green. `grep -n` prints the lines of a file that hold a word, with their line numbers:

```bash
grep -n 62b086 ~/.config/sway/config
grep -n 62b086 ~/.config/fnott/fnott.ini
```

```output
31:client.focused          #62b086  #000000    #cccccc  #62b086   #62b086
32:progress-color=62b086ff
```

The same green stands in the settings of Sway, for the frame of the focused window, and in those of fnott, for a notice's progress line. Look how differently it is written: one with a `#` in front, the other with `ff` after it. Each program has its own way of writing settings. That is the reason no single switch could exist, and the reason the value is repeated by hand in every file.

## deeper
A colour like `#62b086` is three numbers: how much red, how much green, how much blue, each from 0 to 255, written in a short form that a later lesson explains. `#000000` is no light at all. fnott's extra `ff` is a fourth number: how solid the colour is.

GTK apps take the dark look from three places, because an app may read any of them depending on how it was built and started: the line `GTK_THEME=Adwaita:dark`, set at login in `~/.bash_profile`; the file `~/.config/gtk-3.0/settings.ini`; and a small database of defaults under `/etc/dconf`. All three say the same thing.

The wallpaper is not a setting inside Sway. It is drawn by a small program, swaybg, that does nothing else. Sway stacks what programs draw in layers:

```picture
 nearest to you
   +---------------------------------------------+
   |  on top of all:  the level pop-up           |
   |  above windows:  the bar, the notices       |
   |  the windows:    foot, Firefox, ...         |
   |  the background: swaybg, with one picture   |
   +---------------------------------------------+
 farthest
```

The terminal is 90 % solid, so Sway mixes each of its pixels with the pixel of the layer below. That is the wallpaper you see faintly through it.

When you choose a picture, the `wallpaper` script starts a new swaybg with it, waits half a second, and only then stops the old one, so the screen never flashes black between them. swaybg stretches the picture evenly until it covers the whole screen and cuts off what hangs over. A picture with the screen's shape loses nothing; a tall photo loses its top and bottom.

The small pictures in the menu are copies made to save time, kept in `~/.cache/wallpapers`. The script makes one for each new picture and removes those whose picture is gone. The menu never offers what you put in that folder by hand.

swaybg reads the picture once and keeps it in memory. So if you delete the file of the wallpaper in use, the screen does not change. The next time the menu opens, the script sees that the remembered line points at nothing and forgets it. The next login starts with a black background, the same as on the first day.

## exercise
1. Print the remembered line with `cat ~/.local/state/wallpaper`. Predict what it prints after you choose another painting, then choose one and check.
2. Take a whole-screen shot with `Super+Shift+S`. Find its name with `ls ~/Pictures/Screenshots`, and copy it into the wallpapers folder under the name `my-desk.png`, with `cp` as in the example. Predict the name of its row in the menu. Open the menu and set it.
3. Predict, then try: delete the file with `rm ~/Pictures/Wallpapers/my-desk.png` (`rm` removes a file for good). Does the screen change? What does the remembered line say?
4. Change one thing: open the menu and close it with `Esc`, choosing nothing. Print the remembered line once more.

```hint
The menu names your own pictures after the file, without the ending, and with spaces for dashes. For step 3, ask where the picture on the screen comes from now: the file, or the program that already read it?
```

```answer
1. It prints the place of the picture in use, and after you choose
   another one, the place of that one. Choosing rewrites the line.

2. ls ~/Pictures/Screenshots
   cp ~/Pictures/Screenshots/2026-12-18_14-05-31.png \
      ~/Pictures/Wallpapers/my-desk.png
   (use the name ls showed; the \ lets one command go on two lines)
   The row is named "my desk". It stands among the paintings in
   alphabetical order of the file names.

3. The screen does not change: swaybg read the picture once and
   keeps it in memory. The line still says
   /home/you/Pictures/Wallpapers/my-desk.png
   because nothing has looked at it since.

4. cat now answers
   [bat error]: '/home/you/.local/state/wallpaper': No such file or
   directory (os error 2)
   Opening the menu made the script tidy up: the thumbnail of the
   deleted picture went, and the line that pointed at nothing was
   forgotten. The old picture stays on the screen until you choose
   another; the next login would start black.
```

## quiz
```quiz
q: On this PC the same green marks the focused window, the chosen menu row and a notice's progress line. Why is there no single switch that changes this green everywhere?
a: Each of those is a separate program with its own settings file and its own way of writing a colour. The look is the same value written into every one of those files, so changing it means changing each file.
```

```quiz
q: You delete the picture file that is set as your wallpaper. The screen still shows it. Why, and what happens at the next login?
a: swaybg, the program that draws the wallpaper, read the file once and keeps the picture in memory. At the next login the remembered line points at a file that is gone, so the background starts black until you choose another picture.
```

```quiz
q: You set a photo that is taller than it is wide as the wallpaper on this PC's wide screen. What do you see, and why?
a: The photo fills the whole width and its top and bottom are cut off. swaybg stretches a picture evenly until it covers the screen and cuts what hangs over, so the shape is never squeezed.
```

```quiz
q: Where does this PC remember which wallpaper you chose, and what exactly is stored there?
a: In the small file `~/.local/state/wallpaper`: one line, the place of the picture file. The picture itself is not copied. The login script and the lock screen both read that line.
```

```quiz
q: The terminal on this PC shows the wallpaper faintly through its black ground. What makes that happen?
a: The terminal's ground is 90 % solid. Sway stacks what programs draw in layers and mixes each not fully solid pixel with the pixel below it, and the wallpaper is the lowest layer.
```

```quiz
q: Which folder does the wallpaper menu on this PC read its pictures from?
a: `~/Pictures/Wallpapers`. Every `.jpg`, `.png` or `.webp` in it is offered, the paintings that came with the PC and your own.
```

## mistakes
- Looking for a light mode or a theme switch. There is none: the look is written into each program's settings, dark only.
- Putting a picture into `~/.cache/wallpapers` by hand. That folder holds only the small copies, and the script removes any with no picture behind it. Put pictures in `~/Pictures/Wallpapers`.
- Deleting the wallpaper's file and expecting the screen to change. The picture in use stays in memory until you choose another or log in again.
- Changing a colour in one program's settings to "fix" the look. Only that program changes, and it no longer matches the others. Leave each app on the shared values.
- Moving or renaming the wallpapers folder. The script looks only in `Wallpapers` inside your pictures folder, and makes a new, empty one if it is missing.

## recap
- The look is not one setting: the same few colours and fonts are written into every program's own settings file.
- Green means "here" and red means live or wrong, everywhere.
- The wallpaper is drawn by its own small program, swaybg, on the lowest layer; windows and the bar are stacked above it.
- Your choice is one line in `~/.local/state/wallpaper`, the place of the picture, read again at every login and by the lock screen.
- The menu offers what is in `~/Pictures/Wallpapers`; its thumbnails in `~/.cache/wallpapers` are copies the script makes and removes by itself.

## next
Next, the terminal: the window where you type commands, opened with `Super+Enter`, and the program inside it that runs them.
