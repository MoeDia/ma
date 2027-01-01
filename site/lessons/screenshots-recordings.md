---
id: screenshots-recordings
title: Screenshots, recordings and reading text
part: system
order: 150
minutes: 24
needs: [clipboard]
---
## idea
A program can draw only inside its own window, and it cannot see what the other windows show. That is on purpose: no program can quietly watch what you type into another. So how is a picture of the whole screen ever taken?

Only one program has the whole picture: Sway, which puts every window together. A screenshot is a request to Sway for a copy of what it drew.

```term frame
one complete picture of the screen; Sway draws a new one each time something changes, up to 144 times a second on this monitor
```

```term screenshot
a copy of one frame, or of a part of it, kept as a .png file
```

You never open a program first. This keyboard has no Print key, so the keys use `S`, for screen:

```keys
Super+Shift+S    the whole screen, at once: saved and copied
Super+S          a part of it: drag a box, then draw on it in satty
Super+R          start a recording of the screen; again to stop it
```

A whole-screen shot becomes a file in `~/Pictures/Screenshots`, named after the moment, like `2026-12-18_14-05-31.png`, and is also put on the clipboard.

After `Super+S` the screen waits for you to drag a box; `Esc` gives up. The box opens in satty, where you can mark it with an arrow, a frame, text or a blur.

```term satty
the small window where you draw on a part of the screen before you copy or save it
```

```keys
Enter     copy the marked picture to the clipboard; satty closes
Ctrl+S    save it in ~/Pictures/Screenshots; satty closes
Ctrl+Z    undo the last mark
Esc       close satty, nothing kept
```

```term recording
a video of the screen, without sound, saved as an .mp4 file in ~/Videos/Recordings
```

While a recording runs, a red square and the time show at the foot of the bar. When it stops, the address of the new file is put on the clipboard.

The launcher has one more: "Read text". Drag a box round any words on the screen, English or Arabic, and their text is copied. A notice shows the first words. No file is made.

## example
A marked picture of the clock, copied:

```keys
Super+S          the screen waits; the pointer is a cross
(drag a box)     drag round the time on the bar and let go
(drag again)     in satty, drag across the picture: an arrow is drawn
Enter            the marked picture is copied; satty closes
Super+V          the history: a thumbnail of the clock on top
Esc              the history closes
```

Four small programs worked in a row. The first asked you for the box. The second asked Sway for the pixels inside it. satty let you draw, and on `Enter` it gave the result to the same helper that holds any copy, so the clipboard history shows it like one.

Now look in the folder:

```bash
ls ~/Pictures/Screenshots
```

Nothing new is there. `Enter` copies and closes; only `Ctrl+S` writes a file. A part of the screen becomes a file only when you ask for one. Look at the thumbnail again, too: the pointer is not in it. Sway hands over the frame without the pointer unless it is asked for it.

A whole-screen shot is a large file, because it keeps every pixel. The small tool `shrink` makes a lighter copy beside the original and never touches the original:

```keys
shrink shot.png webp           shot-small.webp, at most 1920 px wide or tall
shrink photo.jpg               photo-small.jpg, the same limit
shrink letter.pdf              letter-small.pdf, lighter pictures inside
```

Without a terminal: in Thunar select one file or many, right-click and choose **Shrink**. **Shrink as JPG**, offered for pictures that are not JPG yet, also converts them. That is usually the smallest form and it opens everywhere, but see-through parts turn white. A notice for each file gives the size before and after. If a copy would not be smaller, it says "already small" and makes none.

A photo from a phone often carries more than the picture: the camera, the date, and the place where it was taken. The smaller copy of a photo leaves all that out, so it is the one to send. The original still has it.

## deeper
`Super+S` runs a small script, `~/.local/bin/shot`, and the script runs the four programs:

```picture
 Super+S
    |
  slurp    you drag a box       -->  722,410 380x160
    |                                left,top  width x height
  grim     asks Sway for those
    |      pixels of the frame  -->  a picture, in memory
  satty    you draw on it
    |
    +-- Enter   -->  wl-copy holds it      (the clipboard)
    +-- Ctrl+S  -->  a .png file           (~/Pictures/Screenshots)
```

slurp knows nothing about pictures: it only prints where the box is. grim knows nothing about boxes: it is given those numbers. Each does one job, and the script joins them.

The whole screen is 1920 by 1080 pixels, a little over two million, and each pixel is three numbers: how much red, green and blue. A `.png` packs those numbers without losing one, so letters stay sharp, and a screen full of plain black packs far smaller than a painting.

A recording is the same request, repeated. `wf-recorder` asks Sway for frame after frame. A second of video would be far too large if every pixel were kept, so the `.mp4` keeps mostly what changed since the frame before, and only roughly. That is why small text in a paused recording looks softer than in a screenshot of the same moment.

The record key is one key for two jobs, so the script must remember. On the first press it starts `wf-recorder` and writes that program's number into a small file (every running program has a number). On the second press it reads the number and asks that program to finish, which lets it close the video file properly. The bar asks the script once a second whether a recording runs, and draws the red square from the answer.

What reaches the clipboard after a recording is not the video. It is one line of text, the file's address, such as `file:///home/you/Videos/Recordings/2026-12-18_14-10-02.mp4`. A program that knows what to do with such an address can fetch the file. A terminal receives the line itself.

"Read text" takes the same picture of a box and gives it to a program that guesses letters from their shapes. Guesses can be wrong: `l` for `I`, a missed dot. Read what you paste.

One limit of the file names: the name is the moment, to the second. Two whole-screen shots inside one second have the same name, and the second replaces the first.

## exercise
1. Record five seconds of the screen and stop. Find the video with `ls`.
2. Predict: you now press `Ctrl+Shift+V` at the prompt. What is pasted? Try it, then clear the line with `Ctrl+U`.
3. Use "Read text" on the first sentence of this exercise and paste the result into the terminal. Compare it with the sentence.
4. Predict, then change one thing: take a part of the screen with `Super+S` and leave satty with `Ctrl+S`, not `Enter`. Is it in `~/Pictures/Screenshots`? Is it in the clipboard history?

```hint
The launcher is Super+D; type "read". For step 2, remember what the record script puts on the clipboard when it stops: the video, or something that points to it? For step 4, each of the two keys in satty does one thing and then closes it.
```

```answer
1. Super+R: the red square and the time appear at the foot of the
   bar. Count to five. Super+R again: they go.
   ls ~/Videos/Recordings
   The newest name, like 2026-12-18_14-10-02.mp4, is the recording.

2. One line of text, the address of the file:
   file:///home/you/Videos/Recordings/2026-12-18_14-10-02.mp4
   The clipboard holds where the video is, not the video. The
   terminal takes the address as plain text.

3. Super+D, type "read", Enter. Drag a box round the sentence. A
   notice says "text copied" and shows the first words. Ctrl+Shift+V
   pastes the sentence as text. A letter or two may be wrong: the
   program guesses from shapes.

4. The file is there: ls ~/Pictures/Screenshots shows a new name.
   It is not in the clipboard history. Ctrl+S saves and closes,
   Enter copies and closes, and satty does one of them.
```

## quiz
```quiz
q: A program can draw only in its own window and cannot see the others. How can a screenshot of the whole screen exist at all on this PC?
a: Sway puts all the windows together into each frame, so Sway alone has the whole picture. The screenshot program asks Sway for a copy of the frame; it does not look at the other windows itself.
```

```quiz
q: You take a part of the screen with Super+S and press Enter in satty. Is there a new file in ~/Pictures/Screenshots, and why?
a: No. `Enter` copies the picture to the clipboard and closes satty. Only `Ctrl+S` writes the file. A whole-screen shot with `Super+Shift+S` does both.
```

```quiz
q: You stop a screen recording with Super+R and paste into a terminal. What is pasted, and why not the video?
a: One line: the address of the file, starting with `file://`. The script puts the address on the clipboard, not the video, and a terminal takes it as plain text. A program that understands such an address can fetch the file from it.
```

```quiz
q: On this PC you press Super+Shift+S twice within the same second. How many new files are in ~/Pictures/Screenshots, and why?
a: One. A screenshot is named after the moment, down to the second, so both get the same name and the second replaces the first.
```

```quiz
q: Why is small text sharper in a .png screenshot than in an .mp4 recording paused at the same moment?
a: The `.png` keeps every pixel as it was. The `.mp4` would be far too large that way, so it keeps mostly the changes between frames and only roughly; fine detail is lost.
```

```quiz
q: Where do screen recordings go on this PC, and how do you know one is running?
a: Into `~/Videos/Recordings`, as `.mp4` files. While one runs, a red square and the time show at the foot of the bar; `Super+R` stops it.
```

## mistakes
- Pressing `Enter` in satty and looking for the file. It was only copied. Press `Ctrl+S` when you want a file.
- Forgetting that a recording is running. It records everything you open, and the file grows. The red square on the bar says it is on; `Super+R` stops it.
- Expecting sound in a recording. These recordings carry the picture only.
- Pressing `Super+Shift+R` for a recording. That is the resize mode for windows. Press `Esc` to leave it, then `Super+R`.
- Trusting "Read text" without reading it. The letters are guessed from shapes, so check numbers and names before you use them.

## recap
- Only Sway has the whole picture, so a screenshot is a request to Sway for a copy of a frame.
- `Super+Shift+S` saves and copies the whole screen. `Super+S` takes a part into satty, where `Enter` copies and `Ctrl+S` saves, never both.
- A recording is the same request repeated, packed roughly into an `.mp4` without sound; `Super+R` starts and stops it.
- After a recording the clipboard holds the file's address, not the video.
- "Read text" turns a part of the screen into text by guessing letters, so check the result.

## next
Next, volume and brightness: two pairs of keys that look alike and reach two very different places.
