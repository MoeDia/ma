---
id: torrents
title: Torrents and magnet links
part: system
order: 380
minutes: 11
needs: [opening-files]
---

## idea
A torrent downloads a file in small pieces from many computers at once, instead of from one server. While you download, you also send pieces you already have to others. That is called seeding.

```term torrent
a small file, or a magnet link, that describes a download and how to find the people who share it
```

```term magnet link
a link starting with magnet: that does the job of a torrent file, without a file
```

```term seeding
sending the pieces you have to other people; it goes on while the torrent stays in the list
```

Transmission is the program that downloads. `Super+T` opens it: one window with a row per torrent, its bar green while it comes in.

- **Add a magnet link.** Copy the link (in Firefox: right-click it, Copy Link), then press `Ctrl+U` in Transmission, or File, Open URL. The link is already in the field; press `Enter`. Clicking a magnet link in Firefox, or opening a `.torrent` file in Thunar, does the same.
- **Pick the files.** A window lists the files inside, each with a tick. Untick what you do not want, then press Open. Later, right-click the torrent, Properties, Files: tick or untick more.
- **Open where it went.** Right-click the torrent, Open Folder, or `Ctrl+E`: Thunar opens on it.
- **Choose where downloads go.** For one torrent: the Destination folder in the same window, before Open. For every torrent from now on: Edit, Preferences, Downloading, Save to Location. Downloads start in `~/Downloads`.
- **Copy a torrent's magnet link,** to send to someone: right-click it, Copy Magnet Link to Clipboard.

Downloads carry on while the window is open. Closing it stops them; the next `Super+T` goes on where they stopped. `Delete` takes a torrent off the list and keeps its files.

Download only what you have the right to download, such as Linux images and freely licensed films.

## example
A page offers a free film as a magnet link. Take the film and leave the rest.

```keys
(copy the link)   in Firefox: right-click it, Copy Link
Super+T           Transmission opens
Ctrl+U            the link is in the field
Enter             a window lists the files inside
(untick)          everything but the film
Open              the download starts
```
```output
Film
45.3 MB of 1.21 GB (3.7%) - 4 min, 12 sec remaining
Downloading from 18 of 42 connected peers - 4.2 MB/s
```

The name and the speed depend on the torrent and on how many people share it.

## exercise
A download finished. You want to watch the film, send its magnet link to a friend, then stop seeding but keep the file. What do you do, and in what order?

```hint
Everything starts from the torrent's row in Transmission: right-click it.
```

```answer
Right-click it, Open Folder: Thunar opens on it; open the film from there.
Right-click it, Copy Magnet Link to Clipboard; paste it to your friend.
Select it and press Delete, then Remove: it leaves the list and the seeding stops. The file stays.
Pause also stops the seeding, but leaves the torrent in the list.
```

## quiz
```quiz
q: Which key adds the magnet link you copied, inside Transmission?
a: Ctrl+U, then Enter.
```

```quiz
q: How do you take one more file from a torrent you already have?
a: Right-click it, Properties, Files, and tick the file.
```

```quiz
q: Does Delete in the list erase the downloaded files?
a: No. The torrent leaves the list; the files stay. "Delete Files and Remove" is the one that erases.
```

## mistakes
- Pressing `Ctrl+U` before copying the link: the field is empty. Copy the link, then try again.
- Expecting `Delete` to free disk space: it keeps the files. Delete them in Thunar.
- Closing Transmission and expecting the download to go on: it stops until you open it again.
- Waiting on a link that never shows its files: nobody who has them is online. Remove it and try another link.
- Downloading something from an unknown source and running it: a torrent can carry anything. Open only files you trust, and never run a program from one.

## next
Next, how sound works on this PC: PipeWire, and wiremix to pick where it goes.
