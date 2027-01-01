---
id: theme-and-wallpapers
title: The look, and the picture behind
part: system
order: 170
minutes: 25
needs: [launcher]
---
## idea
The terminal, the menus, the bar, the notices and the file manager are separate programs, written by different people, each with its own idea of colours. Yet on this PC they look like one thing. The problem is how, when no program can reach into another.

The look is a few values, written again into each program's own settings file:

```keys
#000000        the ground: pitch black
#cccccc        text: light grey
the accent     "here"; taken from your wallpaper
#f58e84        red, which means live or wrong
```

```term accent
the one colour that stands out from the greys. It marks where you are: the focused window, the desk you are on, the chosen row in a menu
```

The accent is not fixed. Each time you choose a wallpaper, a small script, `accent`, finds the picture's strongest hue and writes that colour into the settings files. With no wallpaper, or a grey one, the accent is Void's green, `#62b086`.

Red marks a recording, a critical notice, a failed command. Green that means "good" stays green whatever the picture: an added line, a passed test. So does this site, whose pages are not part of the desktop. The desktop is dark only: there is no light mode.

```term GTK
the toolkit most desktop apps here are built with, such as the file manager; it draws their buttons, lists and text
```

GTK apps are told to be dark in three places, as an app may read any of them: the line `GTK_THEME=Adwaita:dark` in `~/.bash_profile`, the file `~/.config/gtk-3.0/settings.ini`, and a small database under `/etc/dconf`.

The fonts are part of the look: IBM Plex in windows, menus and notices, Iosevka on the bar, Fira Mono in the terminal, and IBM Plex Sans Arabic for Arabic. The pointer is white, 24 pixels. Each app keeps its own icon; folders are grey, since the accent is kept for "here".

Behind everything is the wallpaper.

```term wallpaper
the picture behind your windows
```

`Super+Shift+W`, "Wallpapers" in the launcher, or the command `wallpaper` opens a menu of small pictures, four across, starting at the one in use, with its title and painter on top. Choose with the arrows and press `Enter`. The picture and its accent are set at once, remembered, and set again at every login. The lock screen shows it too.

The menu shows every `.jpg`, `.png` or `.webp` in `~/Pictures/Wallpapers`. 163 dark old paintings come with this PC, already cut to the size of the screen. A picture you add is in the menu the next time you open it, under its file name.

## example
Put a picture of your own into the folder, here one named `mountain.jpg` from `Downloads`, and open the menu:

```bash
cp ~/Downloads/mountain.jpg ~/Pictures/Wallpapers/
wallpaper
```

`cp` copies a file: first the file, then the folder it goes into. The menu opens, and among the paintings is a row named `mountain`. Press `Enter` on it and the picture is behind your windows at once, and the frames and the bar take its colour. Then ask what was remembered:

```bash
cat ~/.local/state/wallpaper
```

```output
/home/you/Pictures/Wallpapers/mountain.jpg
```

The whole memory of your choice is this one line in one small file: the place of the picture. At login a script reads the line and sets that picture. The lock screen reads the same file.

Beside it stands the accent that was taken from the picture:

```bash
cat ~/.local/state/accent
```

```output
d38a69
```

Your six characters will differ, because your picture does. (If `cat` finds no such file, the accent has never been anything but the green, `62b086`.) Keep them in mind and look for them elsewhere. `grep -n` prints the lines of a file that hold some text, with their line numbers:

```bash
grep -n 'client.focused ' ~/.config/sway/config
grep -n progress-color ~/.config/fnott/fnott.ini
grep -n regular2 ~/.config/foot/foot.ini
```

```output
31:client.focused          #d38a69  #000000    #cccccc  #d38a69   #d38a69
32:progress-color=d38a69ff
36:regular2=62b086
```

In the first two lines you find your own accent. The same colour stands in the settings of Sway, for the frame of the focused window, and in those of fnott, for a notice's progress line. Look how differently it is written: one with a `#` in front, the other with `ff` after it. Each program has its own way of writing settings. That is why the value must be repeated in every file, and why a script does the repeating.

The third line is green on every PC and under every picture. `regular2` is the terminal's own green, the one a program asks for when it prints "good", and the script leaves it alone.

## deeper
A colour like `#62b086` is three numbers: how much red, green and blue, each from 0 to 255, in a short form that a later lesson explains. fnott's extra `ff` is a fourth: how solid the colour is.

How does a script find "the" colour of a painting? It shrinks the picture to 96 by 54 points and sorts them by hue into 36 boxes, like slices of a colour wheel. Greys go into no box. A strong colour counts for more than a dull one, and brown for less, since old varnish browns everything. The fullest box wins:

```picture
 red  orange  yellow  green   blue  violet
  .     #       .       .      .      .
  #     #       .       .      #      .
  #     #       #       .      #      .
        ^ the winner gives the hue
```

Only the hue is taken. The lightness is always the same, about that of Void's green. A navy blue taken as it is would be unreadable on black; lifted to that lightness, it reads as well as the green did.

Then the script replaces the old accent by the new one in each file. A program sees that only when it reads its file:

```keys
at once             window frames, the bar, the level pop-ups
when next shown     menus, notices, the lock screen
when next started   terminals, the editor, Firefox, GTK apps
```

The first group is told directly by the script. The others read their files when they start.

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

When you choose a picture, the `wallpaper` script starts a new swaybg with it, waits half a second, and only then stops the old one, so the screen never flashes black between them. swaybg stretches the picture evenly until it covers the screen and cuts off what hangs over: a tall photo loses its top and bottom.

The small pictures in the menu are copies, kept in `~/.cache/wallpapers`. The script makes one for each new picture and removes those whose picture is gone.

swaybg reads the picture once and keeps it in memory. So if you delete the file of the wallpaper in use, the screen does not change. The next time the menu opens, the script sees that the remembered line points at nothing and forgets it. The next login starts with a black background and the green accent, as on the first day.

## exercise
1. Print the remembered line with `cat ~/.local/state/wallpaper`. Predict what it prints after you choose another painting, then choose one and check. Print `~/.local/state/accent` too.
2. Make a picture of one plain, very dark blue, with `magick`, a program that makes and changes pictures: `magick -size 1920x1080 xc:navy ~/Pictures/Wallpapers/deep-blue.png`. Predict the name of its row in the menu, and the colour of the window's frame after you choose it: as dark as the picture, or not? Open the menu and set it.
3. Look at the terminal you typed in: is its `$` blue? Open a second one with `Super+Enter` and compare. Say why they differ.
4. Predict, then try: delete the file with `rm ~/Pictures/Wallpapers/deep-blue.png` (`rm` removes a file for good). Does the screen change? What does the remembered line say?
5. Change one thing: open the menu and close it with `Esc`, choosing nothing. Print the remembered line once more. Then choose the painting you like best.

```hint
The menu names your own pictures after the file, without the ending, and with spaces for dashes. The accent takes a hue from the picture, not its darkness. For steps 3 and 4, ask when a program read its file: again and again, or once, when it started?
```

```answer
1. It prints the place of the picture in use, and after you choose
   another one, the place of that one. Choosing rewrites the line,
   and the accent file with it.

2. The row is named "deep blue". It stands among the paintings in
   alphabetical order of the file names. The frame is a light blue:
   cat ~/.local/state/accent  prints  789cec
   The hue is the picture's, the lightness is always the same.

3. The first $ keeps the old accent, the second is blue. bash read
   the colour from ~/.bashrc when each terminal opened.

4. The screen does not change: swaybg read the picture once and
   keeps it in memory. The line still says
   /home/you/Pictures/Wallpapers/deep-blue.png
   because nothing has looked at it since.

5. cat now answers
   [bat error]: '/home/you/.local/state/wallpaper': No such file or
   directory (os error 2)
   Opening the menu made the script tidy up: the thumbnail of the
   deleted picture went, and the line that pointed at nothing was
   forgotten. The old picture stays on the screen until you choose
   another; the next login would start black.
```

## quiz
```quiz
q: On this PC you choose a blue painting as the wallpaper. The window frames turn blue at once, but a terminal that was already open keeps the old colour in its prompt. Why?
a: The script writes the new accent into every program's settings file, but a program reads its file when it starts. The frames change at once because the script also tells Sway directly. A new terminal is blue.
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
q: This PC takes its accent colour from the wallpaper. Why does a nearly black painting still give an accent that is easy to read on a black ground?
a: Only the hue comes from the picture. The lightness is the same for every picture, about that of Void's green, so words in the accent stand out from black equally well whichever painting is set.
```

## mistakes
- Looking for a light mode or a list of themes. There is none: the desktop is dark, and the accent follows the picture. To change the accent, choose another wallpaper.
- Putting a picture into `~/.cache/wallpapers` by hand. That folder holds only the small copies, and the script removes any with no picture behind it. Put pictures in `~/Pictures/Wallpapers`.
- Deleting the wallpaper's file and expecting the screen to change. The picture in use stays in memory until you choose another or log in again.
- Writing another accent into one program's settings by hand. Only that program changes, and the script, which looks for the old accent to replace it, no longer finds it there. Let the wallpaper decide.
- Moving or renaming the wallpapers folder. The script looks only in `Wallpapers` inside your pictures folder, and makes a new, empty one if it is missing.

## recap
- The look is not one setting: the same few colours and fonts are written into every program's own settings file.
- The accent means "here" and comes from the wallpaper: its strongest hue, always equally light. Red means live or wrong. Green that means "good" stays green.
- Frames and the bar change at once; menus and notices when next shown; terminals, GTK apps and Firefox when next started.
- The wallpaper is drawn by its own small program, swaybg, on the lowest layer; your choice is one line in `~/.local/state/wallpaper`.
- The menu offers what is in `~/Pictures/Wallpapers`; its thumbnails in `~/.cache/wallpapers` are copies the script makes and removes by itself.

## next
Next, the terminal: the window where you type commands, opened with `Super+Enter`, and the program inside it that runs them.
