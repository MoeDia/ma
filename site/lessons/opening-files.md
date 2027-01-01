---
id: opening-files
title: Opening files with Thunar, gThumb, zathura and LibreOffice
part: system
order: 310
minutes: 32
needs: [home-folders]
---
## idea
A file is a row of bytes, and nothing in a path says which program should show them. Yet you press `Enter` on a picture and a picture viewer opens. The problem is that something must get from a file to the right program, and you must be able to see its choice and change it.

On this PC that takes three lookups, and each one is a file you can read.

```term file type
a label for what a file holds, written as two words with a slash between: `image/png`, `application/pdf`, `text/plain`.
```

First, from the file to its type. The ending of the name, such as `.png`, is tried first. When the name says nothing, the first bytes of the file are read, the way `file` does it.

Second, from the type to a program. `~/.config/mimeapps.list` is a settings file with one line for each type.

```term desktop file
a small text file that describes one program to the desktop: its name, and in the line `Exec=` the command that starts it. Packages put theirs in `/usr/share/applications`; this PC's own are in `~/.local/share/applications`.
```

Third, from the program's desktop file to a command, with the file's path put where `%U` or `%F` stands. The launcher builds its list from the same desktop files.

The programs this leads to:

- **Thunar** shows folders and files in a window. Start it from the launcher: `Super+D`, type `thunar`, `Enter`. `Enter` or a double-click on a file runs the three lookups. Right-click and **Open With** picks another program. `Ctrl+H` shows hidden files and `Ctrl+L` lets you type a path.
- **gThumb** shows pictures, and rotates, flips, crops and resizes them.
- **zathura** shows PDFs and is driven from the keyboard. It only reads; three other programs change a PDF, further down.
- **LibreOffice** Writer, Calc and Impress open and write documents, spreadsheets and slides.
- **mpv** plays video and sound, and text files open in Neovim; both have lessons of their own.

In the terminal, `xdg-open FILE` runs the same three lookups.

Thunar's right-click menu also holds actions made for this PC. **Unpack here** unpacks an archive into a folder beside it, and **Pack as zip** packs a selection. **Shrink** makes smaller copies of pictures and PDFs. **Paste picture here**, on a folder, or `Ctrl+Shift+V`, saves a copied picture, such as a screenshot, as a file named after the moment. Plain `Ctrl+V` pastes files only, so with a picture on the clipboard it does nothing.

## example
Make a small text file and a picture, then do the three lookups by hand.

```bash
mkdir -p ~/try/open && cd ~/try/open
echo "buy rice" > list.txt
magick -size 200x100 xc:green green.png
xdg-mime query filetype green.png
xdg-mime query default image/png
grep Exec /usr/share/applications/org.gnome.gThumb.desktop
```

```output
image/png
org.gnome.gThumb.desktop
Exec=gthumb %U
Exec=gthumb --new-window
```

`magick` drew a green picture of 200 by 100 pixels. The first answer is its type. The second is the desktop file set for that type; the line that says so is `image/png=org.gnome.gThumb.desktop` in `~/.config/mimeapps.list`. The third shows the command: `gthumb`, with the file where `%U` stands. (The second `Exec` line belongs to an extra entry of the same file.)

Now let the desktop do it:

```bash
xdg-open green.png
```

```keys
Space      the next picture in the folder
Backspace  the one before
f          full screen, and back
Esc        back to the folder's pictures
Ctrl+F1    the list of all gThumb's keys
```

```output
a gThumb window with the green picture; its name shows at the top
```

Close it with `Super+Shift+Q`. In gThumb the palette button (Edit file) holds rotate, flip, crop and resize, and **Save As** keeps the original.

Now the case that surprises. Give the picture a name that ends in `.txt`. Predict what each command says:

```bash
cp green.png green.txt
file green.txt
xdg-mime query filetype green.txt
gio info -a standard::content-type green.txt
```

```output
green.txt: PNG image data, 200 x 100, 1-bit colormap, non-interlaced
image/png
uri: file:///home/you/try/open/green.txt
local path: /home/you/try/open/green.txt
unix mount: /dev/nvme0n1p2 / ext4 rw,noatime
attributes:
  standard::content-type: text/plain
```

Two different answers for one file. `file` and `xdg-mime` read the first bytes, and the bytes are those of a PNG picture whatever the name says. `gio info` asks the library that Thunar uses, which trusts the name's ending first. So `xdg-open green.txt` shows the picture, and `Enter` on it in Thunar opens Neovim on a screen of nonsense. Nothing is damaged: the name is wrong, and the bytes are as they were.

**Changing a PDF.** A PDF is made for looking the same everywhere, not for being edited. So first ask what you want to change; each kind of change has its own program. Right-click the PDF, **Open With**, or start the program from the launcher.

```picture
 what you want to change             program

 the pages: join, split, turn,       PDF Arranger
 reorder, delete, crop
 something on top: write,            Xournal++
 highlight, sign
 the words that are there            LibreOffice Draw
```

- **PDF Arranger** shows every page as a small picture. Drag pages into another order, and import a second PDF to join the two. Save under a new name, and the original stays.
- **Xournal++** lays a sheet over the page, and you write on it with a pen, a highlighter or the text tool. Its own **Save** keeps a `.xopp` file, which you can go on editing. **File, Export as PDF** makes the PDF you send.
- **LibreOffice Draw** takes the page apart into pieces of text and pictures. Click a line and change it, then **File, Export As** writes a PDF. Use it last: the layout may shift, most of all when the PDF's letters are of a kind this PC does not have. If you have the document that the PDF was made from, change that instead.

One trap: cropping in PDF Arranger hides the edge of a page and does not remove it. The words out there are still in the file, and another program can show them. Never crop to keep something secret.

For a PDF that is too large to send, right-click it and choose **Shrink**. The pictures inside become coarser, and the copy's name ends in `-small`.

## deeper
The three lookups, drawn:

```picture
 green.png
    |   1. what kind?      the name's ending, else the first bytes
    v
 image/png
    |   2. which program?  ~/.config/mimeapps.list
    v
 org.gnome.gThumb.desktop
    |   3. which command?  the Exec line of that desktop file
    v
 gthumb /home/you/try/open/green.png
```

A name's ending is a label that anybody can change with `mv`. The first bytes are part of the file. Every PNG picture starts with the same eight bytes, and `file` knows hundreds of such openings. A file with no ending at all is still opened correctly for that reason, and renaming `report.odt` to `report.pdf` converts nothing.

Desktop files are found as settings were in the last lesson: the first one found wins, and your home is searched before `/usr/share`. This PC keeps its own entry for Neovim there, with `Exec=foot --log-level=error nvim %F`. Neovim draws in a terminal, so the entry starts a terminal, foot, with Neovim inside it. That is why a text file opened from Thunar appears in a new terminal window.

The default for a type is one line, so you can change it. `xdg-mime default firefox.desktop application/pdf` rewrites the line for PDFs in `mimeapps.list`, and from then on PDFs open in Firefox. **Open With** in Thunar is a choice for one time.

A type with no line and no program that claims it has no default. A font is such a type here: `gio mime font/ttf` answers that there is none. Archives have one: a double-click on a zip opens Xarchiver, which shows what is inside. The lesson on archives goes further.

zathura's keys, from `man zathura`: `J` and `K` for the next and the previous page, `j` and `k` to scroll, `/` to search, `a` to fit the page and `s` to fit the width, `Tab` for the table of contents, `q` to quit.

LibreOffice saves in its own formats, such as `.odt`. **File, Save As** writes a Word file, and **File, Export As** writes a PDF. Firefox shows a PDF from a website itself; save it first if you want it in zathura.

## exercise
1. Predict from what you know of this PC: which desktop file is set for PDFs, and which for `video/mp4`? Check both with `xdg-mime query default TYPE`. Then find the `Exec` line of the second one, which is in `~/.local/share/applications`.
2. In a terminal run `mkdir -p ~/try/pack && cd ~/try/pack`, then `echo passport > one.txt` and `echo charger > two.txt`. In Thunar go to that folder, select both files (click one, `Ctrl`+click the other), right-click and choose **Pack as zip**. Predict the zip's name. Delete the two files, then right-click the zip and choose **Unpack here**. Where are the files now?
3. Change one thing: run `xdg-mime default firefox.desktop application/pdf`. Predict what `grep pdf ~/.config/mimeapps.list` shows now. Then put the old line back.

```hint
The two actions are near the foot of Thunar's right-click menu. A desktop file's name is the answer of step 1; put it after the folder's path to read it. Putting a default back is the same command with the old desktop file.
```

```answer
1. xdg-mime query default application/pdf
   org.pwmt.zathura.desktop
   xdg-mime query default video/mp4
   play.desktop
   grep Exec ~/.local/share/applications/play.desktop
   Exec=play %U

   PDFs go to zathura. Videos go to play, one of this PC's own
   scripts, which hands the file to mpv.

2. The zip appears beside the files, named after one of them with
   .zip added: one.txt.zip. Unpack here makes a folder named after
   the zip without its ending, one.txt, and puts both files in it:

   ~/try/pack/one.txt/one.txt
   ~/try/pack/one.txt/two.txt

3. grep pdf ~/.config/mimeapps.list
   application/pdf=firefox.desktop

   One line changed. Put it back:

   xdg-mime default org.pwmt.zathura.desktop application/pdf
```

## quiz
```quiz
q: On this PC you press Enter on a file in the file manager and a program opens it. Which three lookups led from the file to the command that ran?
a: From the file to its type, by the name's ending or the first bytes. From the type to a desktop file, by the line for that type in ~/.config/mimeapps.list. From the desktop file to a command, by its Exec line with the file's path put in.
```

```quiz
q: A PNG picture is renamed from photo.png to photo.txt. Is it still a picture, and what happens when you press Enter on it in Thunar?
a: It is still a picture: renaming changes a name, not the bytes. Thunar goes by the name's ending first, takes it for text and opens the editor, which shows nonsense. Rename it back.
```

```quiz
q: A file holds a PNG picture but its name has no ending at all. Can the desktop still open it in the picture viewer? How?
a: Yes. When the name says nothing, the first bytes of the file are read. Every PNG starts with the same eight bytes, so the type is found as image/png.
```

```quiz
q: On this PC, where is it written that PDFs open in zathura, and how do you make them open in another program from now on?
a: In the line for application/pdf in ~/.config/mimeapps.list. `xdg-mime default NAME.desktop application/pdf` rewrites that line; Open With in Thunar only chooses for one time.
```

```quiz
q: On this PC a text file opened from the file manager appears in a new terminal window. Why a terminal?
a: Text files are set to open in Neovim, and Neovim draws in a terminal. This PC's desktop file for it has an Exec line that starts the terminal foot with Neovim inside.
```

```quiz
q: A word processor's document report.odt is renamed to report.pdf. Why can a PDF viewer still not show it, and what would work?
a: The bytes are still those of the document; the new ending is only a wrong label. Open the document in LibreOffice and use File, Export As to write a real PDF.
```

## mistakes
- Saving in Xournal++ and sending that file. It is a `.xopp`, which others cannot open. Use **File, Export as PDF**.
- Packing one file of a folder and expecting the whole folder. **Pack as zip** packs exactly what is selected. Select the folder itself to pack all of it.
- Renaming a file to change its kind. Only the label changes, and then the wrong program opens it. Convert with the program that made it: **Save As** or **Export As**.
- Opening a PDF on a website and expecting zathura. Firefox shows PDFs itself. Save the file, then open it from Thunar.
- Choosing **Open With** each time for the same kind of file. That choice is for once. Change the default with `xdg-mime default`.

## recap
- Opening a file is three lookups: file to type, type to desktop file, desktop file to command.
- The type comes from the name's ending or from the first bytes. The bytes are the truth; the ending is a label.
- `~/.config/mimeapps.list` holds one line for each type, and `xdg-mime default` changes one.
- `xdg-open FILE` opens a file from the terminal as `Enter` does in Thunar.
- To change a PDF: PDF Arranger for its pages, Xournal++ to write on it, LibreOffice Draw for its words. A cropped edge is hidden, not removed.

## next
Next you plug in a USB drive and follow it from the socket to a folder in the tree, and safely out again.
