---
id: music-mpd-rmpc
title: Music with mpd and rmpc
part: system
order: 410
minutes: 22
needs: [sound-pipewire]
---
## idea
A music player that is one window has a weak point: close the window and the music stops, and with it goes the list you had lined up. On this PC the player is cut in two, and the cut is where the lesson is.

```term mpd
the music server: a program with no window that runs from login to shutdown. It knows your collection, holds the queue and plays it.
```

```term client
a program that sends orders to a server and shows its answers. rmpc is a client of mpd; so is the command mpc, and so are the music keys.
```

```term queue
the list of songs waiting to be played, in order. It is kept inside mpd, not in any client.
```

mpd plays whatever is under `~/Music`. It reads each file once and notes the tags inside it.

```term tag
a labelled fact stored inside a music file: title, artist, album, track number. Players sort by tags, not by file names.
```

Those notes are mpd's database, and that is why a search over thousands of songs answers at once: no file is opened to search. mpd watches `~/Music`, so new files are added to the database as they arrive.

rmpc is the screen. Start it from the launcher, as Music, or type `rmpc` in a terminal.

```keys
1 to 7      tabs: Queue, Folders, Artists, Album artists, Albums,
            Playlists, Search
j, k        down and up; l goes into a folder or artist, h back out
a           add what is under the cursor to the queue
Enter       in the Queue: play this song
p           pause and play
>, <        next and previous song
f, b        a few seconds forward and back
., ,        mpd's volume up and down
d, D        in the Queue: remove this song, remove all
z, x        repeat and random, on and off
u           scan ~/Music for changes by hand
?           every key
q           quit rmpc; the music goes on
```

Three keys work from anywhere, with no window open: `Super+\` pauses and plays, `Super+]` is next, `Super+[` is previous.

## example
You need no music for this. Ask the server how it is, with the small client `mpc`:

```bash
mpc status
mpc outputs
```

```output
volume:100%   repeat: off   random: off   single: off   consume: off
Output 1 (PipeWire) is enabled
```

With an empty queue the status is one line of settings. While a song plays, two lines stand above it: the artist and title, then the place in the queue and in the song. The second command shows where mpd sends its sound: into PipeWire, as one more stream.

Now ask whether the player is running. No music window is open.

```bash
ps -e -o pid,ppid,comm | rg 'mpd|rmpc'
sv status ~/.config/service/mpd
```

```output
  791   790 mpd
run: /home/you/.config/service/mpd: (pid 791) 775093s
```

Your numbers differ. mpd is there, and has been for as many seconds as you have been logged in; here that is nearly nine days. There is no `rmpc` line, because rmpc exists only while you look at it.

And the case that surprises. What do a client and mpd say to each other? Plain text, and you can say it yourself. `curl` can open a bare connection; `printf` sends two lines into it.

```bash
printf 'status\nclose\n' | curl -s telnet://127.0.0.1:6600
```

```output
OK MPD 0.24.0
volume: 100
repeat: 0
random: 0
single: 0
consume: 0
partition: default
playlist: 2
playlistlength: 0
mixrampdb: 0
state: stop
lastloadedplaylist: 
OK
```

mpd greets with `OK MPD` and the version of its language, answers `status` with one fact a line, and ends with `OK`. `mpc status` asked the same question and laid the answer out. Everything rmpc shows comes from answers like this one.

## deeper
One server, many remote controls:

```picture
 rmpc (a window) -------+
 mpc (a command) -------+--> 127.0.0.1:6600 --> mpd --> PipeWire
 Super+\  Super+]  [ ---+     text orders        |       --> sink
                                                 |
                       reads ~/Music, keeps:     |
                       database   ~/.local/share/mpd/database
                       state      ~/.local/state/mpd/state
```

`127.0.0.1` is the address that on every computer means "this computer itself", and 6600 is the numbered door, the port, at which mpd listens. Later lessons take addresses and ports apart. What matters here is that mpd is set to listen on this address only, so no other computer can reach it.

The split explains what you see. Close rmpc and the music goes on, because the thing that plays was never in the window. Open rmpc in two terminals and both show the same queue; a song added in one appears in the other, because each asks the same server. The music keys work with no window, because they run `mpc`.

It explains the two files as well. The database is mpd's notes on your collection: for each file its path, its length and its tags. Delete it and nothing is lost but time, since a scan writes it again. The state file holds the queue, the place in the current song and the settings. mpd writes it when it stops and reads it when it starts, and on this PC it comes back paused: after a restart of the PC the queue is as you left it, and silent until you press play.

A song has three volumes on its way out. mpd's own, changed by `.` and `,` in rmpc, comes first. Then mpd's stream in PipeWire, then the sink: the two volumes of the sound lesson. Leave mpd's at 100 % and use the volume keys.

Tags are the limit of the tidy picture. A file with no tags has no artist and no album, and shows only under Folders, by its file name. Two spellings of one artist are two artists. The database is as good as the tags in the files.

Last, the service. mpd is supervised like PipeWire: `sv restart ~/.config/service/mpd` starts it afresh if it ever stops answering, without `sudo`, and the queue survives through the state file.

## exercise
Make two songs to play with. `ffmpeg` can write a tone and put tags in the file. Type this line, then once more with `660`, `b.flac` and the title `A fifth above`:

```bash
mkdir -p ~/Music/tones
cd ~/Music/tones
ffmpeg -loglevel error -f lavfi -i "sine=frequency=440:duration=20" \
  -metadata title="Concert pitch" -metadata artist="Test Tones" \
  -metadata album="Tuning" a.flac
```

1. Predict first: in rmpc, under which name will these files show on the Artists tab, and under which on the Folders tab?
2. Put both in the queue and play the first, using rmpc.
3. Quit rmpc while the tone sounds. Predict what you hear. Then stop the sound without opening any window.
4. Change one thing: start rmpc in two terminals, both in view, and delete a song from the queue in one. Predict what the other shows.
5. Clean up: empty the queue and remove the folder.

```hint
The Artists tab is built from tags, the Folders tab from the disk. For step 3, three keys act on the music from anywhere. If the new files do not show, u in rmpc scans the folder.
```

```answer
1. Artists shows "Test Tones", the tag, with the album "Tuning" and
   the titles "Concert pitch" and "A fifth above" inside. Folders
   shows the folder tones with a.flac and b.flac. The file names
   appear nowhere on the Artists tab.

2. rmpc, then 3 for Artists, j or k to Test Tones, a to add
   everything by that artist. 1 for the Queue, Enter on the first
   song. A steady tone plays for 20 seconds, then a higher one.

3. The tone goes on: rmpc was only the remote control, and mpd is
   still playing. Super+\ pauses it. From a terminal, mpc pause does
   the same, and mpc status shows the song as paused.

4. The song vanishes from the other rmpc too, within a moment. The
   queue lives in mpd; both windows only show it.

5. In rmpc: 1, then D and Enter to confirm, then q. In the terminal:
   rm -r ~/Music/tones
   mpd notices that the files are gone and drops them from the
   database.
```

## quiz
```quiz
q: On this PC you close rmpc in the middle of a song and the music keeps playing. Why does closing the music program not stop the music?
a: rmpc does not play anything. It is a client: it sends orders to mpd and shows the answers. mpd, a separate program with no window, holds the queue and plays it, and it keeps running whether or not any client is open.
```

```quiz
q: Two rmpc windows are open on the same PC. You add a song to the queue in one. What does the other show, and what does that tell you about where the queue is kept?
a: The other shows the new song too. The queue is kept inside the server, mpd, not inside either window. Every client asks the same server, so all of them see the same queue.
```

```quiz
q: A music file named `track07.flac` shows in a player's artist list under "Nina Simone" and not under its file name. Where does the player get that name from, and where does a file with no such data end up in rmpc?
a: From the tags stored inside the file: title, artist, album. mpd reads them into its database and sorts by them. A file without tags has no artist or album, so it can only be found on the Folders tab, by its file name.
```

```quiz
q: mpd keeps a database file and a state file. What does each hold, and what do you lose if the database is deleted?
a: The database holds mpd's notes on every file under ~/Music: path, length and tags. The state file holds the queue, the place in the song and settings such as repeat. Deleting the database loses only time, because a new scan of the folder rebuilds it.
```

```quiz
q: On a PC with mpd and PipeWire, a song is quiet although the volume keys show 100 %. Name the three volumes on the song's way out, in order.
a: First mpd's own volume, changed in rmpc with `.` and `,`. Then the volume of mpd's stream in PipeWire, set per program in the mixer. Then the sink's volume, which the volume keys change. All three multiply.
```

```quiz
q: Which keys on this PC pause the music, skip to the next song and go back one, with no music window open?
a: Super+\ pauses and plays, Super+] is the next song, Super+[ the previous one.
```

## mistakes
- Quitting rmpc to stop the music. The server plays on. Pause with `p` before you quit, or with `Super+\` after.
- Looking for a new album under Artists when its files have no tags. It is there under Folders only. Tags are read from inside the files, never guessed from names.
- Turning the music down with `,` in rmpc and later finding all music quiet. That was mpd's own volume, and the volume keys cannot raise it. Set it back to 100 % with `.`.
- Pressing `D` in the Queue to "delete a bad album". It empties the queue, which is only a list; no file is touched. Files are removed in `~/Music`, with `rm` or Thunar.
- Expecting music at once after a restart of the PC. mpd comes back with the old queue, paused. Press `Super+\`.

## recap
- The player is two programs: mpd, a server with no window that holds the queue and plays; and clients such as rmpc, mpc and the music keys, which only send orders.
- Clients and mpd talk in plain text through port 6600 on this PC itself; any number of clients see the same queue.
- mpd reads the tags of every file under `~/Music` into a database, and sorts and searches by tags, not file names.
- The queue and the place in the song survive a restart in mpd's state file; mpd comes back paused.
- In rmpc: number keys for tabs, `a` adds, `Enter` plays, `p` pauses, `q` quits and leaves the music on.

## next
Next: btop, one screen that shows what the processor, the memory, the disks and every process are doing right now.
