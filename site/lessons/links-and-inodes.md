---
id: links-and-inodes
title: A name is not the file: links
part: system
order: 298
minutes: 26
needs: [root-and-sudo]
---
## idea
Until now a file and its name looked like one thing. They are two, and the difference explains several puzzles: why you could remove a file you had no right to write, why moving a huge file inside your home takes no time, and how one line turns a service on.

The problem a filesystem must solve is this. It stores millions of files, and it must find each one by its path, let it be renamed or moved cheaply, and sometimes let the same file be reached from two places. Storing the name inside the file would make all of that slow or impossible. So the name is kept apart.

```term inode
the record a filesystem keeps for each file: its kind, owner, group, permission bits, size, dates, and where its bytes are. Everything about the file except its name. Each inode has a number.
```

A folder is then a small thing: a list of names, each with an inode number beside it. The path `try/links/plan.txt` is walked by reading three such lists.

```term hard link
one entry in a folder's list: a name with an inode number. Every file has at least one. `ln OLD NEW` adds a second name for the same inode, and neither name is "the real one".
```

```term symbolic link
a small file of its own whose content is a path. When a program opens it, the kernel reads that path and goes there instead. `ln -s TARGET NAME` makes one.
```

The two differ in what they hold on to. A hard link holds the file itself, by number. A symbolic link holds a name, and trusts that something with that name will be there.

The inode counts how many names point at it. `rm` removes one name and lowers the count. The bytes are given back to the disk only when the count reaches zero. That is why removing a file needed the folder's w bit and not the file's: `rm` rewrites the folder's list.

## example
Make a file, give it a second name, and make a symbolic link to it.

```bash
mkdir -p ~/try/links && cd ~/try/links
echo Kyoto > plan.txt
ln plan.txt same.txt
ln -s plan.txt short.txt
ls -liH
```

```output
21238 .rw-r--r-- 2 6 you 31 Dec 08:03 plan.txt
21238 .rw-r--r-- 2 6 you 31 Dec 08:03 same.txt
21239 lrwxrwxrwx 1 - you 31 Dec 08:03 short.txt -> plan.txt
```

`-i` adds the inode number at the front and `-H` adds the count of names after the bits. Your numbers will differ. `plan.txt` and `same.txt` carry the same number: one file with two names, and the count says 2. `short.txt` has a number of its own, the kind `l`, and the path it holds is shown after the arrow.

Predict before each of the next three steps. First, write through one name and read through the other:

```bash
echo Osaka >> same.txt
cat plan.txt
```

```output
Kyoto
Osaka
```

There is one set of bytes, so there is nothing to keep in step. Now remove the first name. Which of the two others still works?

```bash
rm plan.txt
cat same.txt
cat short.txt
```

```output
Kyoto
Osaka
[bat error]: 'short.txt': No such file or directory (os error 2)
```

`rm` took one name away. The inode still had another, so the bytes stayed. The symbolic link is still there too, but the path inside it now leads to nothing: it dangles. The error speaks of `short.txt` and means the name it holds.

Last, the case that surprises. Make a new file with the old name:

```bash
echo Nara > plan.txt
cat short.txt
cat same.txt
```

```output
Nara
Kyoto
Osaka
```

`short.txt` works again and shows the new file, because it only ever held the name `plan.txt`. `same.txt` still shows the old bytes, because it held the inode. Both were made from the same `plan.txt`, and they now lead to different files.

## deeper
Here is what the folder and the inodes look like after the first step of the example:

```picture
 the folder ~/try/links          inode 21238
 (a list of names)               kind: file     owner: you
                                 bits: rw-r--r--    names: 2
   plan.txt   21238  --------->  size: 6
   same.txt   21238  --------->  where the bytes are
   short.txt  21239  ----+
                         |       inode 21239
                         +---->  kind: link     names: 1
                                 content: the path "plan.txt"
```

Several rules you already use fall out of this picture.

`mv` inside one filesystem writes the new name into a folder's list and removes the old one. The inode and the bytes do not move, so a film of many gigabytes is moved at once. Across filesystems, for example to a USB drive, `mv` must copy every byte and then remove the original. `cp` always makes a new inode.

The owner and the permission bits are in the inode. `chmod` through one name changes what every name shows. A symbolic link's own bits, `rwxrwxrwx`, mean nothing: the bits of the file it leads to are checked.

An open file counts as well. The bytes are given back only when no name is left and no process has the file open. This is how an update can replace a program that is running: the old inode lives on, nameless, until that process ends.

Inode numbers are counted inside one filesystem. So a hard link cannot lead into another filesystem: `ln` answers "Invalid cross-device link". It may not name a folder either. A symbolic link holds only a path and can do both. A path that does not start with `/` is read from the folder the link is in, not from where you stood when you made it.

This PC's services use exactly that. `ls -l /var/service/` shows lines such as `dhcpcd -> /etc/sv/dhcpcd`: each running service is a symbolic link to its folder. A service is turned on by making such a link and turned off by removing it, and removing the link leaves the folder in `/etc/sv` whole, because `rm` removes a name. `/var/service` is itself a link, and so is `/bin`, which holds the path `usr/bin`.

## exercise
Go on in `~/try/links`, where the example left `plan.txt`, `same.txt` and `short.txt`.

1. Run `ln same.txt twin.txt`, then `chmod 600 twin.txt`. Predict the bits of `same.txt`, then look with `ls -liH`.
2. Run `cp plan.txt copy.txt` and `mv same.txt other.txt`. Predict which of the two gets a new inode number. Look again.
3. Run `mkdir sub`, then `ln -s plan.txt sub/short.txt`, then `cat sub/short.txt`. Predict what you see, and explain it. Then repair the link.
4. Run `readlink /var/service` and `readlink -f /var/service`. `readlink` prints the path a link holds. What does `-f` add?

```hint
Bits live in the inode. For step 3: the path inside a link is read starting from the folder the link is in. ln -sf replaces a link that is already there.
```

```answer
1. 21240 .rw-r--r-- 1  5 you 31 Dec 08:03 plan.txt
   21238 .rw------- 2 12 you 31 Dec 08:03 same.txt
   21239 lrwxrwxrwx 1  - you 31 Dec 08:03 short.txt -> plan.txt
   21238 .rw------- 2 12 you 31 Dec 08:03 twin.txt

   same.txt changed with twin.txt. There is one inode, and the
   bits are in it.

2. 21241 .rw-r--r-- 1  5 you 31 Dec 08:03 copy.txt
   21238 .rw------- 2 12 you 31 Dec 08:03 other.txt
   ...

   The copy is a new file with a new number. The moved file kept
   its number: only a name in the folder's list changed.

3. cat sub/short.txt
   [bat error]: 'sub/short.txt': No such file or directory (os error 2)

   The link holds "plan.txt", read from the folder the link is in:
   sub/plan.txt, which does not exist. Repair it with a path that
   is right from inside sub:

   ln -sf ../plan.txt sub/short.txt
   cat sub/short.txt
   Nara

4. readlink /var/service
   ../run/runit/runsvdir/current
   readlink -f /var/service
   /etc/runit/runsvdir/default

   Without -f you get the one path this link holds; it is read
   from /var, so it means /run/runit/runsvdir/current. That is a
   link again. -f follows every link to the end and prints the
   real folder.
```

## quiz
```quiz
q: On Linux, `ln report.txt copy.txt` was run, and then `rm report.txt`. Is the text lost? Why?
a: No. Both names pointed at the same inode. rm removed one name and lowered the inode's count from 2 to 1; the bytes are given back only when the count reaches 0.
```

```quiz
q: A symbolic link notes -> /home/you/notes.md exists. You remove notes.md and later make a new, different file with that name. What does the link show now, and what would a hard link have shown?
a: The symbolic link shows the new file: it holds only the path, and follows whatever has that name. A hard link holds the inode, so it would still show the old contents.
```

```quiz
q: Why does `mv` move a 20 GB file to another folder of your home at once, but take minutes to move it to a USB drive?
a: Inside one filesystem mv only adds a name in one folder's list and removes it from another; the inode and bytes stay. A USB drive is another filesystem, so every byte must be copied and the original removed.
```

```quiz
q: In /var/service on Void each running service is a symbolic link to a folder in /etc/sv. What does removing such a link do to the service's folder, and why?
a: Nothing. rm removes a name, here the link itself, and a symbolic link is a small file of its own. The folder it pointed to in /etc/sv is untouched.
```

```quiz
q: You run `ln -s todo.txt ~/Desktop/todo.txt` from inside ~/Documents, and the new link does not work. Why?
a: The link holds the path "todo.txt", and a path with no / in front is read from the folder the link is in, ~/Desktop. So it points at itself, not at ~/Documents/todo.txt. Give the full path as the target.
```

```quiz
q: A file has two names, a.txt and b.txt, made with ln. You run `chmod 600 a.txt`. What bits does b.txt have, and why?
a: The same, rw-------. The permission bits are stored in the inode, and both names lead to that one inode.
```

## mistakes
- Making a symbolic link with a relative target from the wrong place. The path is read from the link's folder, so the link dangles. Give an absolute path, or check with `cat` at once.
- Treating a hard link as a backup. Both names lead to the same bytes: a change or a mistake through one name is in the other too. A backup is a copy, made with `cp`.
- Removing "the original" and expecting a symbolic link to keep the data. The link holds only a path, so the data is gone and the link dangles. `ls -l` shows where each link leads.
- Typing `rm -r` on a link to a folder with a `/` at its end, as in `rm -r link/`. The `/` means the folder behind the link, and that folder is emptied. To remove a link, name it without the `/`.
- Reading the count of names on a folder as a mistake. A folder always has at least 2, its name in the parent and its own `.`, and one more for each folder inside it, whose `..` points back.

## recap
- A file is an inode: its bytes and all its facts except the name. A folder is a list of names with inode numbers.
- A hard link is a second name for the same inode. A symbolic link is a small file that holds a path.
- `rm` removes a name. The bytes go when no name is left and no process has the file open.
- `mv` inside one filesystem changes only names; `cp` makes a new inode.
- A symbolic link follows the name, a hard link keeps the file. `ls -liH` and `readlink` show which is which.

## next
Next you use all of this on the system itself: every setting of this PC is a plain file, and you learn where each one lives and when it is read.
