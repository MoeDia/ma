---
id: syncplay-and-mpv
title: Films with mpv, together with Syncplay
part: system
order: 370
minutes: 22
needs: [opening-files]
---
## idea
You know that each kind of file has one program that opens it, chosen by the file's type. For every video on this PC that program is mpv.

```term mpv
the video player: one window that holds only the picture, and a key for everything else.
```

A film is a harder file than a picture or a text. It holds several things at once, and they must be played in step.

```term track
one stream inside a video file: the pictures, one language of sound, or one set of subtitles. A file can hold several of each kind.
```

mpv reads the file, picks a video track, an audio track and maybe subtitles, and turns their compressed bytes back into pictures and sound at the right moments. The keys choose and steer:

```keys
Space          pause and play
Left, Right    5 seconds back or forward
Down, Up       a minute back or forward
f              fullscreen and back
9, 0           mpv's own volume down and up
m              mute
j              the next subtitle track
#              the next audio track
s              save the frame as a picture in ~/Pictures/Screenshots
q              quit
```

Move the mouse and a bar of controls shows at the foot of the window. The full list of keys is in `man mpv`.

The settings are a file, `~/.config/mpv/mpv.conf`. It tells mpv to decode on the graphics card when the card can, to keep a large part of the film in memory so that small jumps never wait for the disk, to remember where you stopped, and to hold the last frame at the end.

Now a second problem. You and a friend in another town want to watch the same film at the same moment and talk about it. Sending the picture from one to the other would need a fast line and would look poor.

```term Syncplay
a program that keeps two or more video players in step over the internet. Everyone plays their own copy of the file; only small messages travel.
```

```term room
a name on a Syncplay server. Everyone who gives the same server and the same room name is kept in step with each other.
```

When one of you pauses, a message of a few bytes says "paused at 12:31", and every player in the room pauses. The film never leaves anyone's PC.

## example
You need any video. A screen recording from `~/Videos/Recordings` will do; if the folder is empty, press `Super+R`, wait a minute, and press it again. First ask which program opens a video:

```bash
xdg-mime query default video/mp4
```

```output
play.desktop
```

Not mpv itself: `play`, a small script of this PC in `~/.local/bin`. It looks whether an mpv window is already open. If so, it hands the file to that window. If not, it starts mpv. Use it, with `Tab` to finish the file's name:

```bash
play ~/Videos/Recordings/
```

```keys
Space          the picture stops; Space again and it runs
Right          5 seconds forward
9, 9, 0        a little quieter, then one step back up
q              mpv closes; press it while the picture still runs
```

While mpv runs, the terminal prints nothing and waits; the prompt comes back when mpv closes. Now press the Up arrow and `Enter` to run the same `play` line again. Before you do: where does the film start?

It starts where you pressed `q`, not at the beginning. On quitting, mpv wrote the position into a small file under `~/.local/state/mpv/watch_later`.

Now the case that surprises. Leave the film playing, press `Super+Enter` for a second terminal, and run `play` there with another video, or the same one. Guess first: one mpv window, or two?

One. The second `play` ended at once, and the window that was already open changed to the new file. Something told the running mpv what to do from outside. That is the mechanism Syncplay is built on.

## deeper
A running mpv can be steered by other programs. `play` starts it with a socket, a file-like door at `$XDG_RUNTIME_DIR/mpv.sock`, and mpv listens there for one-line commands: load this file, pause, jump to this second, tell me your position. The second `play` wrote "load this file" into the door and left.

Syncplay does the same, with a server between the players:

```picture
 your PC                                       your friend's PC

 film.mkv (your copy)                          film.mkv (their copy)
     |                                              |
    mpv <--socket--> Syncplay <--> server <--> Syncplay <--socket--> mpv
                                (the room)

 travels:  "paused at 12:31"   "jumped to 40:02"   positions   chat
 never:    the film
```

Each Syncplay keeps asking its mpv for the position and reports it to the server about once a second. The server passes the numbers round, and each Syncplay corrects its own player. If you are more than 1.5 seconds ahead of someone, your mpv is slowed to 95 % speed until you are level. More than 4 seconds ahead, it jumps back. More than 5 seconds behind, it jumps forward. That is why play and pause feel shared, though nothing but numbers is shared.

It also explains the rule about files. The numbers are times, so both copies must show the same picture at the same time. Syncplay compares name, size and length and warns when they differ. Two releases of one film may be cut differently: the clocks agree and the scenes do not.

The position that mpv remembers is filed under the full path of the film. Rename the file or move it to another folder, and mpv sees a film it has never played: it starts at the beginning. Nothing was lost; the old note no longer matches.

The other settings in `mpv.conf` are answers to how video works. A film is some 24 pictures a second, stored compressed, like an archive that must be unpacked while you watch. Unpacking is heavy arithmetic, and the graphics card has circuits for it; `hwdec=auto-safe` uses them and falls back to the processor for formats the card does not know. This screen shows 144 pictures a second, six for each picture of the film, and `video-sync=display-resample` nudges the film's speed by a fraction of a percent so that the two clocks never drift. The memory cache holds up to 1 GiB ahead and 512 MiB behind the place you are watching.

One limit of privacy: by default Syncplay tells the server, and the room, the name and size of your file. Its settings can send them scrambled or not at all.

## exercise
A friend writes: "Room `sunday.film.k7` on `syncplay.pl:8999`, eight o'clock." You both have the same film file.

1. Predict first: when you press `Space` in your mpv, what travels to your friend, and what happens on their screen?
2. Start Syncplay from the launcher and fill in its first window for this room. Which player path do you give? You can join the room alone to see that it works.
3. Open your copy of the film from Syncplay's window and say that you are ready.
4. Change one thing: your friend's copy is a different release, eleven megabytes larger. Predict what Syncplay says, and whether watching together still works.
5. After the evening you move the film into `~/Videos/seen/`. Where will mpv start it next time?

```hint
The first window has one field each for the server, your name, the room and the path to the player. Think about what the messages hold: times, never pictures.
```

```answer
1. A short message: you paused, and at which time. Their Syncplay
   tells their mpv to pause, so their picture stops too. Their Syncplay
   window notes who paused and when.

2. Super+D, type syncplay, Enter.
   Server address:        syncplay.pl:8999
   Username:              any name
   Default room:          sunday.film.k7
   Path to media player:  /usr/bin/mpv
   Then "Store configuration and run Syncplay". Alone in the room,
   Syncplay tells you so.

3. Pick the file in Syncplay's window: mpv starts with it. Tick
   "I'm ready to watch!". The film starts when someone unpauses and
   the others are ready.

4. Syncplay warns that your file differs in size. It still keeps the
   two clocks together. Whether you see the same scene depends on the
   cut: if one release is longer in the middle, the same time shows
   different pictures from there on. Get the same file.

5. At the beginning. The remembered position belongs to the old path,
   and the moved file has a new one.
```

## quiz
```quiz
q: Two people watch a film together with Syncplay, each on their own PC. What is sent between them when one pauses, and why does the film not need a fast internet line?
a: Only a short message: who paused, and at which time. Each PC plays its own copy of the file, so the pictures and sound never travel. A few bytes are enough to keep the players in step.
```

```quiz
q: With mpv set to remember positions, you watch half a film, quit, rename the file and open it again. Where does it start, and why?
a: At the beginning. mpv files the remembered position under the file's full path. The renamed file has a path it has never seen, so no note matches.
```

```quiz
q: On this PC a video is playing in mpv and you open a second video from the file manager. No second window appears; the first one changes film. What makes that possible?
a: mpv was started with a socket, a door other programs can write commands into. The opener, a script named play, finds the door and sends "load this file" to the running mpv, where it would otherwise have started a new one.
```

```quiz
q: In Syncplay your copy of a film is a different release from your friend's. The player times stay equal, yet you see different scenes. How can both be true?
a: Syncplay keeps the clocks equal: both players are at the same minute and second. If one release has scenes cut or added, the same time holds a different picture. The tool compares times, never pictures.
```

```quiz
q: A video file has two languages of sound and three sets of subtitles. How is that one file, and which mpv keys choose among them?
a: A video file is a container of tracks: one or more for pictures, sound and subtitles. mpv plays one of each kind at a time. `#` goes to the next audio track and `j` to the next subtitle track.
```

```quiz
q: Which mpv key pauses and plays, and which jump five seconds?
a: Space pauses and plays. Left and Right jump five seconds back and forward; Down and Up jump a minute.
```

## mistakes
- Two different releases of a film in one room. Syncplay warns about name, size or length, and the scenes drift apart though the clocks agree. Get the same file as your friend.
- A room name anyone could guess, such as `movie`, on a public server. A stranger who types the same name joins and can pause your film. Add a few odd letters and digits.
- Expecting the film to resume after you moved or renamed it. The position is kept per path. Use `Right` and `Up` to find your place.
- Pressing the desktop's music keys and expecting mpv to obey. `playerctl -l` lists the players those keys can reach; if mpv is not in the list, use mpv's own keys in its window.
- Starting a film twice to get two windows side by side. Opening a file sends it to the window that is already there. For a second, separate player type `mpv FILE` in a terminal.

## recap
- A video file is a container of tracks; mpv picks one of each kind and unpacks them in step, on the graphics card when it can.
- mpv is steered by keys, and from outside through a socket: that is how one window is reused, and how Syncplay controls it.
- Syncplay shares times and pauses, never the film, so everyone needs the same file.
- mpv remembers where you stopped, per file path; settings live in `~/.config/mpv/mpv.conf`.

## next
Next: downloads that go on where they stopped, and torrents, which fetch a large file in pieces from many computers at once and check each piece before it is trusted.
