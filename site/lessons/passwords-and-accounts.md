---
id: passwords-and-accounts
title: Passwords: how they are kept and broken
part: system
order: 522
minutes: 25
needs: [doors-and-security]
---
## idea
The doors inside this PC, the lock screen and `sudo`, open to one thing: your password. So the system must be able to check it. The plain way would be to keep every password in a file and compare. The problem is that file. Whoever reads it once has every password, and people use the same password in other places.

You have the tool for a better way. A hash turns any text into a fixed row of characters, the same every time, and cannot be run backwards. So the system keeps only the hash of your password. When you type one, it hashes what you typed and compares the two hashes. It can check a password it does not know. This is why even root cannot read your password out of a file.

One weakness is left. The same password always gives the same hash, so equal passwords would show as equal lines, and a list of ready-made hashes of common passwords would break them all at once.

```term salt
a short random text, different for every account, that is mixed with the password before hashing and stored beside the hash. Equal passwords then give different hashes, and a ready-made list fits nobody.
```

The hashes live in `/etc/shadow`, one line for each account, readable by root alone. The public facts about accounts, which programs need all day, are in `/etc/passwd`, readable by all.

Since a hash cannot be run backwards, breaking a password means guessing: hash a guess with the same salt, compare, try the next. Two things decide how that goes. The first is where the guessing happens. At the lock screen each guess must be typed. With a copy of the hash in hand, guesses run as fast as the attacker's machines allow, millions or more each second. The second is how many passwords are possible, and that grows with length: every added character multiplies the number.

```term passphrase
a password made of several words chosen at random, such as five words drawn from a long list. It is long, which makes it strong, and it is words, which makes it possible to remember and type.
```

Two more rules follow from the same facts and are explained below: one password for each site, kept by a password manager, and a second factor where a site offers one.

## example
Look at your account from the outside. `$USER` holds your name.

```bash
getent passwd $USER
ls -lg /etc/shadow
passwd -S
```

```output
you:x:1000:1000::/home/you:/bin/bash
.r-------- 440 root root 19 Dec 21:23 /etc/shadow
you P 2026-12-19 -1 99999 7 -1
```

The first line is your entry in `/etc/passwd`: name, a lone `x`, your UID and GID, your home and your shell. The `x` stands where passwords were once kept and means "look in shadow". The second line shows that file's bits: read for root, nothing for anyone else. `passwd -S` reports on your own account without showing the hash: `P` says a password is set, then comes the day it was last changed. Your date will differ.

Now make a hash the way the system does. Use a throwaway word, never a real password. `-6` chooses the method this PC uses, and `-salt` gives the salt.

```bash
openssl passwd -6 -salt Yb3xQ2aL tulip
openssl passwd -6 -salt Yb3xQ2aL tulip
openssl passwd -6 -salt W7fPz0dK tulip
```

```output
$6$Yb3xQ2aL$4CcGnv07cu0.pt3qbrY1...WNKfnVlynfOIVb522gNCVyScs/
$6$Yb3xQ2aL$4CcGnv07cu0.pt3qbrY1...WNKfnVlynfOIVb522gNCVyScs/
$6$W7fPz0dK$ntNQ4hJt7V.Ont830qp....TZtTi/ECPwnC1P.pBg8/ARGeXiqPQ/8O0
```

Each line is 98 characters long and is shortened here. The same word with the same salt gives the same line, which is what makes checking possible. The same word with another salt gives a line with nothing in common.

Now the surprise. Leave the salt out, and predict whether two runs agree:

```bash
openssl passwd -6 tulip
openssl passwd -6 tulip
```

They differ, because each run draws a fresh random salt. Then how can a login ever be checked? Look at where the salt is: between the second and third `$`, in plain sight. It is stored with the hash, in the same line. The checker reads the salt from the stored line, hashes what you typed with it, and compares. A salt is not a secret and does not need to be. Its job is done by being different for every account.

## deeper
A line of `/etc/shadow` has nine fields with colons between them. Drawn with the hash from the example, not a real account:

```picture
 you:$6$Yb3xQ2aL$4CcGnv07cu0...VyScs/:20806::99999:7:::
  |   |    |            |               |
  |   |    |            |               +- day of the last change,
  |   |    |            |                  counted from 1 Jan 1970
  |   |    |            +- the hash, 86 characters
  |   |    +- the salt, in the clear
  |   +- the method: 6 is SHA-512, repeated 5000 times
  +- the account
```

The repeating is deliberate. One login costs you a few thousandths of a second; an attacker pays the same for every single guess. A field that holds `!` or `*` in place of a hash fits no password at all: such an account cannot be logged in to with one. The service users, like `_lights`, are made that way.

How long does guessing take? Suppose an attacker who holds a hash can try a thousand million passwords a second. The table counts all possible passwords of each kind:

```picture
 a password of                possible          time to try all
 --------------------------   ---------------   ---------------
 8 small letters              26^8              3.5 minutes
 8 of all 94 keyboard signs   94^8              71 days
 12 small letters             26^12             3 years
 5 random words from 7776     7776^5            900 years
```

Four more small letters beat every trick with signs and capitals. And the table is kind to passwords people choose. Guessers do not start at `aaaaaaaa`. They start with words, names, dates and the passwords found in earlier break-ins, with a digit added at the end. A password a person thought of falls far sooner than its length suggests. Only random choice earns the full number, which is why the words of a passphrase are drawn, by dice or by a program, not picked.

On this PC the lock screen refuses a wrong password at once and allows any number of tries, but each one is typed by hand. The danger is the other kind of guessing. The disk is not encrypted, so someone who holds it can read `/etc/shadow` from another system and guess at full speed. That is one reason the account's password should be a passphrase.

Web sites keep your password as this PC does, if they do it well, and you cannot check. Sites are broken into, and the stolen hashes are guessed at leisure. A password used on two sites then opens both. So every site gets its own, long and random. Nobody can remember those, and nobody has to: on this PC the extension Proton Pass in Firefox makes them, keeps them encrypted under one passphrase of yours, and fills them in. It fills a password in only on the site it belongs to, and it compares the site's real name, which a look-alike page cannot fake.

A second factor adds something you have to something you know: a code from an app on your phone, or a small key you plug in. A stolen password is then not enough. It does not help against a false page that asks for the code as well and uses it at once. A plugged-in key resists even that, because it too checks the site's name.

## exercise
Use throwaway words only.

1. Predict first: how much of the output changes between `openssl passwd -6 -salt Yb3xQ2aL tulip` and the same with `tulips`? Run both.
2. Run `openssl passwd -6 tulip`. Find the salt in the line.
3. Change one thing. Run the command again with `-salt` and the salt you found. Predict the output before you press `Enter`. Which part of a login did you repeat by hand?
4. Open the launcher with `Super+D` and work out `26^8 / 10^9`, the seconds for all passwords of 8 small letters at a thousand million guesses a second. Predict first: is `26^12 / 10^9 / 3600 / 24 / 365`, in years, more or less than one?
5. Run `passwd -S` and read when your password was last changed.

```hint
A hash changes completely when one character of the input changes. The salt stands between the second and the third $ sign.
```

```answer
1. openssl passwd -6 -salt Yb3xQ2aL tulip
   $6$Yb3xQ2aL$4CcGnv07cu0.pt3q...
   openssl passwd -6 -salt Yb3xQ2aL tulips
   $6$Yb3xQ2aL$xBI4.JxJKwXx3D0s...

   The front, $6$Yb3xQ2aL$, is the same: method and salt. The 86
   characters after it share nothing. One added letter changed the
   whole hash, so a hash gives no hint that a guess was close.

2. A line such as $6$P3i8uxLB.vPtbp17$PZIrDXpm...
   The salt is P3i8uxLB.vPtbp17. Yours is different at every run.

3. openssl passwd -6 -salt P3i8uxLB.vPtbp17 tulip

   The very same line as in step 2. That is the check at a login:
   read the salt from the stored line, hash what was typed with it,
   and compare the result with the stored line.

4. 208.827... seconds, about three and a half minutes.
   26^12 / 10^9 / 3600 / 24 / 365 = 3.026..., about three years.
   Four more letters made the work 26 x 26 x 26 x 26 times as long.

5. you P 2026-12-19 -1 99999 7 -1

   P: a password is set. The date is the day it was last changed.
   Typing passwd alone changes it: it asks for the old one, then the
   new one twice, and the lock screen and sudo use the new one at
   once.
```

## quiz
```quiz
q: How can a computer check that the password you typed is right without having your password stored anywhere?
a: It stores only a hash of the password. At a login it hashes what you typed in the same way and compares the two hashes. A hash cannot be turned back into the password, so the stored line does not reveal it.
```

```quiz
q: Two accounts on a Linux PC have the same password, yet their stored hashes are different. Why, and what does that prevent?
a: Each account has its own random salt, mixed with the password before hashing and stored beside the hash. So equal passwords do not show as equal, and a ready-made list of hashes of common passwords fits no account.
```

```quiz
q: A web site you use is broken into and its password hashes are copied. Why does it matter whether you used that password anywhere else?
a: With the hashes in hand, attackers can guess at full speed, and a guessed password is then tried on other sites with your name. A password used in one place opens one door only, which is the reason for one password per site.
```

```quiz
q: Which is harder to guess by trying every possibility: 8 characters drawn from all 94 keyboard signs, or 12 random small letters? Why?
a: The 12 small letters. The count of possible passwords is the number of signs raised to the length: 26^12 is about fifteen times 94^8. Length multiplies the work with every added character; a larger set of signs helps much less.
```

```quiz
q: On Linux the salt of a password is stored in plain sight next to the hash. Why is that not a weakness?
a: The salt was never meant to be secret. The checker needs it to repeat the hashing, and its job is only to be different for each account, so that guessing must be done separately for every account and ready-made lists are useless.
```

```quiz
q: An account is protected by a password and by a code from an app on a phone. Name one attack this stops and one it does not.
a: It stops someone who has only the password, whether guessed or stolen from another site. It does not stop a false page that asks for the password and the code together and uses both at once.
```

## mistakes
- Typing a real password as part of a command, as the example does with `tulip`. The line is saved in your shell's history and can be seen in the list of processes while it runs. Real passwords go only into prompts that ask for them.
- Making a short password "strong" with a capital and a `1` at the end. Guessers try exactly those patterns first. Add length, chosen at random.
- Using the PC's password on a web site as well. A break-in there then opens the lock screen and `sudo` here.
- Believing that root can look your password up for you. Only the hash is stored. A forgotten password can be replaced by root with `sudo passwd NAME`, never read.
- Trusting your eyes to tell a site's name from a look-alike. Let the password manager decide: when it offers nothing on a page you think you know, stop and read the address.

## recap
- A system keeps a salted hash of each password, never the password, and checks a login by hashing what was typed with the stored salt.
- `/etc/shadow` holds those lines and only root may read it; `/etc/passwd` holds the public facts.
- Breaking a password is guessing, and it is fast for whoever holds the hash, so the file's secrecy and the password's length both matter.
- Length beats tricks: each added random character multiplies the work, and a passphrase of random words is long and can still be typed.
- One password per site, made and kept by the password manager, and a second factor where it is offered.

## next
Next: the whole system once more, with every part of it in one picture.
