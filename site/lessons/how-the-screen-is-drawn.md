---
id: how-the-screen-is-drawn
title: From a program to the glass: how the screen is drawn
part: system
order: 486
minutes: 24
needs: [kernel-and-drivers]
---
## idea
The monitor shows 1920 by 1080 small dots, the pixels, and each pixel is a colour stored as a few bytes. A dozen programs want to put their pixels there at once. If each wrote to the screen itself, they would paint over one another, and any program could read what another shows: a bank page, a password as you type it. It is the same problem the kernel solves for memory and disks, and the answer has the same shape: one program owns the screen, and the others ask.

```term compositor
the one program that owns the screen and the keyboard and mouse. It takes a finished picture from every window, puts them together into one picture of the whole screen, and hands each key press to one window only. On this PC it is Sway.
```

```term buffer
a block of memory that holds the pixels of one window. The program that owns the window draws into it; nothing else may.
```

```term Wayland
the set of messages a program and the compositor send each other: "here is my new buffer", "your window is now this size", "this key was pressed". They travel through a socket file.
```

So a program never draws on the screen. It draws its own window into a buffer and tells Sway the buffer is ready. Sway knows where each window belongs, because it made the layout. It copies the buffers into place, draws the frames round them, and gives the result to the kernel's graphics driver, which sends it down the cable.

```term refresh rate
how many times a second the monitor repaints itself, measured in hertz (Hz). This monitor runs at 144 Hz, so a new picture can appear about every 7 thousandths of a second.
```

Drawing is work. A simple program fills its buffer with the processor. A program with heavy pictures, such as a browser, a video player or a game, lets the graphics card do it.

```term Mesa
the libraries that turn a program's drawing requests into commands for this graphics card. They are the half of the graphics driver that lives inside each program; the kernel's half, `amdgpu`, carries the commands to the card.
```

Sway answers questions about all of this. `swaymsg -t get_outputs` describes the monitor, and `swaymsg -t get_tree` lists every window. Both only read.

## example
Find the socket, then ask Sway about the monitor.

```bash
echo $WAYLAND_DISPLAY
ls -lg $XDG_RUNTIME_DIR/$WAYLAND_DISPLAY
swaymsg -t get_outputs
```

```output
wayland-1
srwxr-xr-x - you you 22 Dec 11:55 /run/user/1000/wayland-1
Output HDMI-A-1 '...' (focused)
  Current mode: 1920x1080 @ 143.981 Hz
  Power: on
  Position: 0,0
  Scale factor: 1.000000
  ...
```

The first letter `s` marks a socket file, like the one the lights service waits at. Sway made it at login and put its name in the environment, so every program started since knows where to connect. Between the quotes stand the monitor's maker, model and serial number, left out here. `Current mode` is the size in pixels and the refresh rate. More lines follow, ending with the list of modes the monitor offers.

Now the windows. Predict first: will a window on a workspace you cannot see be in the list?

```bash
swaymsg -t get_tree
```

```output
#1: root "root"
  #25: output "HDMI-A-1"
    #4: workspace "1"
      #5: con "foot" (xdg_shell, pid: 1480, app_id: "foot", ...)
    #43: workspace "2"
      #44: con "Mozilla Firefox" (xdg_shell, pid: 7578, app_id: ...)
```

It is a tree: the screen holds workspaces, and a workspace holds windows. Each `con` line with a PID is one window, with its title, the PID of the process that draws it, and the name it gave itself, `app_id`. A line that says only `con "(null)"` is no window: it is a box of the lesson on tiling, and what it holds stands indented below it. You may see some. The window on workspace 2 is there. Sway keeps every window; it only draws the ones in view. Your list also has two lines about a hidden workspace named `__i3`, left out here, and the long lines are cut.

Now the case that surprises. Take a picture of the screen from the terminal and ask what it is:

```bash
mkdir -p ~/try/screen && cd ~/try/screen
grim shot.png
file shot.png
```

```output
shot.png: PNG image data, 1920 x 1080, 8-bit/color RGB, non-interlaced
```

`grim` is an ordinary program with one small job, and it has no window. No program can read the screen, yet here is the whole screen in a file. grim did not read it. It asked Sway, through the same socket, for a copy of the finished picture, and Sway gave one. That is the only way a screenshot can be made here, and it is how `Super+S` works too.

## deeper
Follow one picture from the programs to the glass:

```picture
 foot                        Firefox, mpv, a game
 draws with the processor    asks Mesa; Mesa has the card draw
        |                              |
 a buffer in memory          a buffer in the card's memory
        |                              |
        +-----------> Sway <-----------+    over the Wayland socket
                       |  puts each buffer where the layout says,
                       |  draws the frames: ONE picture
                       v
        the kernel's driver (amdgpu) shows it at the next repaint
                       v
               the monitor, 144 repaints a second
```

The numbers explain the design. One full picture is 1920 x 1080 = 2,073,600 pixels of 4 bytes each, about 8.3 MB. At 144 a second that is more than a gigabyte of pixels every second. So nothing is drawn that need not be. When no window changed, Sway sends no new picture, and the card shows the old one again. After each repaint Sway tells the windows in view that now is the moment to draw the next one. A window on a hidden workspace is told nothing, so a well-made program there stops drawing and costs almost no work.

A new picture is swapped in only between two repaints, never in the middle of one. That is why you never see the top half of one picture above the bottom half of another.

The wallpaper and the rail are not part of Sway. Each is a program with a buffer like any other: `swaybg` draws the wallpaper and `eww` the rail, and Sway places them behind and beside the windows. They are not windows you can tile, so the tree leaves them out.

Keys follow the same wall. Sway sends each key press to the one window that has the coloured frame, and to no other. A program in the background does not learn what you type elsewhere.

The wall has a door, and you should know where it is. Sway gives a copy of the screen to any program you run that asks as grim does, without a question to you. The protection is that a program must be started by you and must ask Sway; it cannot quietly read the screen's memory. Sharing the screen from Firefox goes a longer way and does ask, with a small menu of what to share.

Some programs speak an older set of messages. Steam and many games do. For them Sway starts a translator, Xwayland, the first time one opens. Their windows carry a `class` in place of an `app_id`, which is why the rule that sends games to workspace 3 matches on `class`.

## exercise
1. Predict first: how many thousandths of a second pass between two repaints at the rate `swaymsg -t get_outputs` prints? Work it out in the launcher (`Super+D`): 1000 divided by the rate.
2. Open a second terminal with `Super+Enter`. Predict what `swaymsg -t get_tree` shows under your workspace, then run it.
3. Change one thing. Send that second terminal to workspace 5 with `Super+Shift+5`, and predict the tree again before you run the command. Then bring the window back or close it.
4. Predict: with only one small window on the screen, what size in pixels will a new `grim` picture have? Take one in `~/try/screen` and ask `file`. Remove both pictures when you are done.

```hint
A workspace exists while it holds a window. For step 4: is grim given a window's buffer, or Sway's finished picture?
```

```answer
1. 1000 / 143.981 = 6.945...

   About 7 thousandths of a second. Every program that wants smooth
   motion has that long to draw its next buffer.

2. swaymsg -t get_tree

       #4: workspace "1"
         #5: con "foot" (xdg_shell, pid: 1480, app_id: "foot", ...)
         #10: con "(null)"
           #9: con "foot" (xdg_shell, pid: 2210, app_id: "foot", ...)

   Two windows under the same workspace, each with its own PID: two
   processes, two buffers. The (null) line is the box made ready for
   the next split of the focused window. Your numbers will differ,
   and you may see more such boxes.

3. A new line, workspace "5", appears with the second con under it.
   Sway made the workspace because a window needed it, and the rail
   shows a 5. The window still exists and its program still runs;
   Sway only stopped drawing it.

4. file shot2.png

   shot2.png: PNG image data, 1920 x 1080, 8-bit/color RGB,
   non-interlaced

   Still the whole screen. grim received Sway's finished picture,
   wallpaper and rail included, not the buffer of one window.

   rm shot.png shot2.png
```

## quiz
```quiz
q: On a Wayland desktop such as Sway, why does a program draw into its own buffer and not straight onto the screen?
a: If every program wrote to the screen, they would overwrite each other and could read each other's windows. So one program, the compositor, owns the screen. Each program draws only its own window's pixels and hands them over; the compositor builds the one picture that is shown.
```

```quiz
q: Under Sway, a screenshot tool has no access to the screen's memory. How does it still produce a picture of the whole screen?
a: It asks the compositor. Sway holds the finished picture of the screen and sends the tool a copy through the Wayland socket. No program can take a screenshot without Sway's part in it.
```

```quiz
q: A video plays in a window on workspace 2 while you work on workspace 1 in Sway. Is Sway drawing that window 144 times a second? What follows for the program?
a: No. Sway draws only windows in view, and it tells only those when to draw their next picture. The hidden window gets no such message, so a well-made program stops drawing until it is shown again.
```

```quiz
q: A monitor runs at 144 Hz. Does the PC therefore make 144 new pictures every second, even when nothing on the desktop moves?
a: No. 144 Hz is how often the monitor repaints. The compositor makes a new picture only when some window changed; otherwise the old picture is shown again and almost no work is done.
```

```quiz
q: What are the two halves of the graphics driver on this Void PC, and where does each run?
a: The kernel's half, the module `amdgpu`, owns the card and runs inside the kernel. The other half, Mesa, is a set of libraries loaded into each program that draws with the card; it turns the program's drawing requests into commands for that card.
```

```quiz
q: You type a password into one window while another program runs in the background of the same Sway desktop. Can that program read the keys? Why?
a: Not through the desktop. The compositor receives every key press and passes it only to the window that has the focus. Other programs are sent nothing.
```

## mistakes
- Thinking a window on another workspace is closed or paused. Its process runs as before; only the drawing stopped. Music keeps playing and downloads go on.
- Expecting a higher refresh rate to make a slow program fast. The monitor repaints 144 times a second, but a program that needs longer than 7 thousandths of a second for a picture still shows fewer.
- Looking for the wallpaper or the rail in `swaymsg -t get_tree`. They are drawn by `swaybg` and `eww`, which are not tiled windows. `ps -C swaybg` shows the process.
- Assuming nothing can see the screen. Any program you start may ask Sway for a copy, as grim does. Run only programs you trust, which is the rule for your files as well.

## recap
- One program, the compositor Sway, owns the screen and the input; every other program draws its own window into a buffer and hands it over.
- Programs and Sway talk in Wayland messages through a socket file whose name is in `WAYLAND_DISPLAY`.
- Heavy drawing goes through Mesa to the graphics card; Sway joins the buffers into one picture, and the kernel's driver shows it between two repaints.
- A new picture is made only when something changed, and hidden windows are not drawn at all.
- A screenshot is a copy of the finished picture that Sway chose to give.

## next
Next: the boot, from the power button to this desktop, where the kernel, its drivers and Sway each take their turn.
