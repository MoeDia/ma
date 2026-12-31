---
id: root-and-sudo
title: Root, and borrowing its rights with sudo
part: system
order: 296
minutes: 26
needs: [users-and-permissions]
---
## idea
The nine bits protect the system from you: `/etc` and `/usr` belong to another user, and you may only read them. But somebody has to install a package, edit a file in `/etc` or restart the network's service. The problem is how to allow those few jobs without leaving the whole system open the rest of the time.

```term root
the user with UID 0, the administrator. The kernel skips the permission check for a process that runs as UID 0: it may read, change or remove any file, and stop any process.
```

Root owns the system's files, and runit and most services run as root. All of your work could be done as root too. It is not, for one reason: every program you start runs with exactly your rights. As root, a slip in an `rm` line, a careless script or a faulty program could remove any file on the PC. As yourself, the same mistake stops where your rights stop, at your own files.

So daily work is done as you, and root's rights are borrowed for one command at a time.

```term sudo
a program that runs one command as root (or as another user), after it has checked a list of rules and asked for your own password. `sudo sv restart dhcpcd` runs `sv restart dhcpcd` as root.
```

```term wheel
the group whose members may use sudo for any command on this PC. You were put in it at install; `id` shows it.
```

The rules are text files that only root may read: `/etc/sudoers`, and the files in `/etc/sudoers.d`. This PC has two of its own there. One lets the group wheel run anything after a password. The other lets wheel run three commands with no password, `zzz` (sleep), `reboot` and `poweroff`, so that the power menu can work.

sudo asks for your password, not root's. It proves that the person at the keyboard is you, not somebody who found the terminal open. After a right answer sudo does not ask again in that terminal for five minutes.

What needs root on this PC comes down to files you may not write: `xbps-install` writes into `/usr`, an editor saves into `/etc`, and `sv` reaches a system service through a folder only root may open.

## example
Try three things as yourself. Each is refused by the bits.

```bash
cat /etc/shadow
echo test > /etc/try.txt
sv status dhcpcd
```

```output
[bat error]: '/etc/shadow': Permission denied (os error 13)
bash: /etc/try.txt: Permission denied
warning: dhcpcd: unable to open supervise/ok: access denied
```

`/etc/shadow` holds the scrambled passwords and has the bits `r--------` for root. `/etc` gives w to root only. The service's control folder is `drwx------ root`.

Now borrow root for one command. `sudo -k` first makes sudo forget that you typed your password lately, so that you see the question.

```bash
sudo -k
whoami
sudo whoami
sudo sv status dhcpcd
```

```output
you
[sudo] password for you:
root
run: dhcpcd: (pid 701) 5410s; run: log: (pid 698) 5410s
```

Nothing shows while you type the password. The same program, `whoami`, gave two answers: the second one ran as UID 0. The fourth line did not ask again, and `sv` could open the folder. It reports two processes: the service, and the small one beside it that writes its log. Your PIDs and seconds will differ.

Read what you are allowed:

```bash
sudo -l
```

```output
User you may run the following commands on yourpc:
    (ALL : ALL) ALL
    (root) NOPASSWD: /usr/bin/zzz, /usr/bin/reboot, /usr/bin/poweroff
```

These are the last lines; `yourpc` stands for the PC's name. The first rule reads: as any user and any group, any command. The second: as root, without a password, exactly these three programs.

Last, the case that surprises. Run `sudo -k` again, then predict what this does:

```bash
sudo echo test > /etc/try.txt
```

```output
bash: /etc/try.txt: Permission denied
```

No password was asked, because sudo never started. Look at who printed the error: bash. The shell sets up `>` itself, before it starts the command, and the shell is you. Only the program named after `sudo` gets root's rights; everything the shell does around it is done as you.

## deeper
sudo is a file like any other, and you start it. How can it do what you may not?

```bash
ls -l /usr/bin/sudo
```

```output
.rwsr-xr-x 290k root 27 Apr 03:00 /usr/bin/sudo
```

The size and date change with updates. Where the owner's `x` should be there is an `s`. It is one more bit beside the nine, written as a 4 in front of the usual digits: 4755. When a file with this bit is started, the process does not run as the user who started it but as the file's owner. The owner is root, so sudo runs as UID 0 from its first instruction. The kernel still records who started it.

```picture
 you type:   sudo sv restart dhcpcd

 bash   UID 1000
  └─ sudo   UID 0, because of the s bit on a file owned by root
      │  1. who started me?       UID 1000, groups: wheel ...
      │  2. what do the rules say?   /etc/sudoers, /etc/sudoers.d
      │  3. is it really them?    asks for your password
      │  4. writes a line in the log
      └─ sv restart dhcpcd   UID 0, a child of sudo
```

Everything that guards the system here is in step 2 and step 3, inside one small program. That is why the rule files are readable by root alone and why a mistake in them is serious. The command that sudo starts is its child, so it gets UID 0 the way every child gets its parent's UID.

Each use is written down. On this PC the lines go to `/var/log/socklog/secure/current`, which you may read because you are in the group `socklog`: who, from which folder, as which user, which command.

`sudoedit /etc/FILE` is the safe way to change a file root owns. sudo copies the file to a temporary one that you own, starts your editor as you, and copies the result back as root when you save and quit. The editor, a large program, never runs as root.

Where the simple story ends: root passes every check of the nine bits, yet it cannot change what is not stored, such as most files in `/proc`, and it cannot read a password back out of `/etc/shadow`, because only a scrambled form is kept. Some desktop jobs use a different gate, also a rule file in `/etc`: it is why you can eject a USB drive without a password.

## exercise
You type your own password in this exercise. Nothing is changed.

1. Run `sudo -k`, then `sudo cat /etc/sudoers.d/10-wheel`. Read the rule. Then run `sudo cat /etc/sudoers.d/20-power` at once. Predict first: does it ask for the password again?
2. Change one thing: open a second terminal with `Super+Enter` and run `sudo whoami` there. Predict: does this one ask?
3. Read, do not run: in `sudo cat /etc/shadow > ~/copy.txt`, which part runs as root and which as you? Would it work, and who would own `copy.txt`?
4. Run `type update`. It prints the function behind the monthly update. Say which of its lines run as root.

```hint
sudo remembers a right password for five minutes, and it keeps one record for each terminal. For step 3 and step 4, find the single program that stands after the word sudo, with its arguments. All else belongs to your shell.
```

```answer
1. sudo cat /etc/sudoers.d/10-wheel
   [sudo] password for you:
   %wheel ALL=(ALL:ALL) ALL

   % marks a group. The rule reads: members of wheel, on any
   PC, as any user and group, may run any command.

   sudo cat /etc/sudoers.d/20-power
   # power menu: these three, for wheel, without a password. ...
   %wheel ALL=(root) NOPASSWD: /usr/bin/zzz, /usr/bin/reboot,
   /usr/bin/poweroff

   It does not ask again: less than five minutes have passed in
   this terminal. (The rule is one line in the file.)

2. It asks. sudo keeps a separate record for each terminal, so a
   password typed in one window opens nothing in another.

3. cat /etc/shadow runs as root and can read the file. The > is
   set up by bash, as you, and your home is yours to write, so it
   works: copy.txt is yours and holds every scrambled password.
   The line is a bad idea for that reason.

4. update is: sudo sh -ec ' ... ' && icons
   sh is the program after sudo, and the whole quoted text is its
   argument: every xbps line in the quotes runs as root. icons,
   after the &&, is started by your shell and runs as you.
```

## quiz
```quiz
q: On Linux, what makes the user root different from every other user when a file is opened?
a: Root is UID 0, and the kernel skips the check of the permission bits for a process with UID 0. Any other user gets only what the owner, group or others bits allow.
```

```quiz
q: sudo is an ordinary program file that you start yourself. How can it then do things your user is not allowed to do?
a: The file belongs to root and has the s bit (set-user-ID). A process started from such a file runs as the file's owner, so sudo runs as UID 0, checks its rules and your password, and starts the command as its child.
```

```quiz
q: `sudo echo test > /etc/try.txt` answers "Permission denied" without asking for a password. Why?
a: The shell opens the file for `>` before it starts any program, and the shell runs as you, who may not write in /etc. sudo, and with it the password question, never starts.
```

```quiz
q: You are the only person who uses the PC. Why is it still a bad idea to do your daily work as root?
a: Every program you start gets your rights. As root, a mistyped rm, a faulty script or a program that was tricked could change or remove any file. As a normal user the same mistake can reach only your own files.
```

```quiz
q: On this PC `sudo poweroff` asks for no password, but `sudo xbps-install` does. Where is that decided?
a: In the rule files under /etc/sudoers.d. One rule lets the group wheel run anything after a password; another names zzz, reboot and poweroff with NOPASSWD, for the power menu.
```

```quiz
q: Why is `sudoedit /etc/fstab` safer than `sudo nvim /etc/fstab`?
a: With sudoedit the editor runs as you, on a temporary copy, and only the copying back is done as root. With `sudo nvim` the whole editor, with its plugins, runs as root.
```

## mistakes
- Putting `sudo` in front of a command "to be safe". Files it makes belong to root, also in your home, and later your own programs are refused there. Use sudo only when the job needs a file you may not write.
- Pasting a `sudo` line from a web page without reading it. You hand a stranger's command the whole system. Find the program after `sudo`, read its arguments, and read the manual page for any option you do not know.
- Writing `sudo command > /etc/file`. The shell opens the file as you and is refused. Use `sudoedit /etc/file` to change the file.
- Opening a root shell with `sudo -i` and staying in it. Every later line runs as root with no question asked. Run single commands with sudo.
- Typing root's password, or thinking sudo is broken when nothing shows. sudo wants your own password, and it never shows what you type.

## recap
- Root is UID 0: the kernel does not check the permission bits for it.
- Daily work is done as you, so that a mistake stops at your own files.
- `sudo COMMAND` runs one command as root, if the rules in `/etc/sudoers.d` allow it and you give your own password.
- Only the program after `sudo` gets root's rights; redirects and the rest of the line belong to your shell.
- `sudo -l` lists what you may run; `sudoedit` changes a root-owned file with your editor running as you.

## next
Next you look under a file's name: the same file can have two names, and `rm` removes only a name.
