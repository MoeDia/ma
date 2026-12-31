---
id: encryption-basics
title: Hashes, keys and secrets
part: system
order: 466
minutes: 26
needs: [dns-and-names]
---
## idea
The last lessons left three worries. Packets pass through many machines that are not yours. A DNS answer comes with no proof. And every package on this PC was fetched from a server far away. Behind them are three separate questions, and each has its own tool. Has this data changed on the way? Can anybody else read it? Who really made it?

```term hash
a short fingerprint worked out from any amount of data. The same data always gives the same hash; the smallest change gives a completely different one; and the data cannot be worked back out of it.
```

A hash answers the first question. `sha256sum FILE` prints one: 64 hexadecimal digits, which is 256 bits, whether the file holds one line or a whole film. Nobody has ever found two different files with the same SHA-256 hash, so equal hashes are taken to mean equal files, byte for byte.

```term key
a long random number that a locking method uses. Without the right key, locked data is noise.
```

```term symmetric encryption
locking and unlocking with the same key. Whoever has the key can do both.
```

Symmetric encryption answers the second question, and raises a new one: both sides need the key. How do you get it to the other side across a network you do not trust?

```term key pair
two keys made together, a private one and a public one. What one of them locks, only the other can unlock.
```

The public key may be given to everybody; the private key never leaves its owner. This turns the problem around in two ways. Anybody can lock a message with your public key, and then only you can open it, so no secret had to travel first. And you can lock something with your private key. That hides nothing, since everybody has the public key to open it. But it proves that you, and nobody else, locked it.

```term signature
the hash of some data, locked with a private key. Whoever has the public key can check two things at once: the data is unchanged, and the holder of the private key signed it.
```

A signature answers the third question, and it is how this PC trusts its packages. Void signs every package with a private key that never leaves Void. The public key came with the system, under `/var/db/xbps/keys`. Before xbps unpacks a package it works out the hash and checks the signature. A server on the way can read a package, but it cannot change one unnoticed, because it cannot sign.

## example
First the fingerprint. Predict: the second note differs from the first in one letter. How alike will the two hashes be?

```bash
mkdir -p ~/try/keys && cd ~/try/keys
echo "Meet at the north gate at nine" > note.txt
echo "Meet at the north gate at ninE" > note2.txt
sha256sum note.txt note2.txt /bin/ls
```

```output
7eca2e6c8493d2bc3467097b1c762ebfb9cccf24e3f27fbd8732ab46b3ff41f0  note.txt
b6d6c89fd8e12292f125cced4fb0e5fb9d92b0397d81ea13044497592d5e2a7a  note2.txt
56f04ea1b4b9f37f238a7d8257743a5a4cb08257d8821492e8040b0772312851  /bin/ls
```

Not alike at all: one changed letter, and no digit of the hash can be guessed from the old one. And a program of 154456 bytes gets a hash as long as a note of 31. Your first two lines are exactly these, on any computer; the third differs with the version of the program.

Now make a key pair, sign the note, and check the signature. `stat -c '%a %s %n'` prints each file's permission bits, size and name.

```bash
openssl genpkey -quiet -algorithm RSA -out key.pem
openssl pkey -in key.pem -pubout -out pub.pem
openssl dgst -sha256 -sign key.pem -out note.sig note.txt
stat -c '%a %s %n' key.pem pub.pem note.sig
openssl dgst -sha256 -verify pub.pem -signature note.sig note.txt
openssl dgst -sha256 -verify pub.pem -signature note.sig note2.txt
```

```output
600 1708 key.pem
644 451 pub.pem
644 256 note.sig
Verified OK
...
Verification failure
```

`genpkey` made the private key, and openssl gave the file the bits 600: only you may read it. `pkey -pubout` worked the public key out of it. `dgst -sha256 -sign` hashed the note and locked the hash with the private key: the signature is 256 bytes, however long the note. The first check passed. The second, against the note with one changed letter, failed: its hash is not the one that was signed. The `...` stands for two lines of error codes. Your key is a new random number, so your files hold other bytes than anybody's, and the key file's size may differ by a few bytes.

## deeper
```picture
 the signer, with the private key      anybody, with the public key

 note.txt --sha256--> hash             note.txt --sha256--> hash A
 hash + private key --> note.sig       note.sig + public key --> hash B

 sends note.txt and note.sig           A = B: Verified OK
                                       A not B: the note or signature
                                       changed, or another key signed
```

This is what xbps does, with other file names. `xbps-query -L` shows the words `(RSA signed)` after each repository. Each package file is fetched with a small signature file beside it, and xbps prints "Verifying package integrity" while it checks them. That is why this PC may fetch from any copy of Void's repository, whoever runs it: a copy can hand out only what Void signed.

A hash alone does not do this. A hash printed beside a download guards against accidents, such as a file that broke on the way. Somebody who can replace the file can replace the hash beside it too. Only a signature guards against people, because making one needs a key that they do not have.

Three limits. First, a check with a public key proves only "the holder of the matching private key signed this". Whether that holder is who you think depends on how the public key reached you. On this PC it came with the installer. Trust has to start from something that you got in a way you trust. Second, a private key that is copied is lost for good: whoever has the copy can sign as its owner, and nothing in the signature shows it. Third, encryption hides what is said, not that something was said. The size of the data, the time, and the addresses on the packets stay readable, because the routers on the way need them. And both ends see everything: encryption protects the road, not the house at the other end.

## exercise
Go on in `~/try/keys`. Now the second question: keeping a note unreadable.

1. Lock the note with a password: `openssl enc -aes-256-cbc -pbkdf2 -in note.txt -out a.enc`. It asks for a password twice; use `kettle`. Do it once more into `b.enc`, with the same password. Predict: are the hashes of `a.enc` and `b.enc` the same? Check with `sha256sum`.
2. Compare the sizes with `stat -c '%s %n' note.txt a.enc`. What does somebody who sees only `a.enc` still learn?
3. Unlock it: `openssl enc -d -aes-256-cbc -pbkdf2 -in a.enc`. Then again with a wrong password.
4. Now with the key pair. Make a short secret with `echo "secret: 4471" > pin.txt` and lock it with the public key: `openssl pkeyutl -encrypt -pubin -inkey pub.pem -in pin.txt -out pin.enc`. Predict: can the same public key unlock it? Try `openssl pkeyutl -decrypt -pubin -inkey pub.pem -in pin.enc`, then the same without `-pubin` and with `key.pem`.

```hint
For step 1: if the same note and password always gave the same locked bytes, what could a watcher tell about two messages? For step 4, recall the rule of a key pair: what one key locks, only the other unlocks.
```

```answer
1. sha256sum a.enc b.enc
   9553bddd20e324a5db74a0c3725a707522b0301f2b7a804bf7735ea2c4543564  a.enc
   0ca1adb9eede4c36af06830495245f9b3e72d19d721aba50330b5678c4bdcded  b.enc

   Different, and yours differ again. openssl mixes a fresh random
   number into every locking, so that nobody can see that two locked
   files hold the same note.

2. 31 note.txt
   48 a.enc

   The size, roughly: a watcher knows it is a short note, not a
   film. Encryption does not hide how much there is.

3. With kettle it prints: Meet at the north gate at nine
   With a wrong password it prints "bad decrypt", a line of error
   codes, and a few bytes of noise.

4. openssl pkeyutl -decrypt -pubin -inkey pub.pem -in pin.enc
   A private key is needed for this operation
   pkeyutl: Error loading key

   openssl pkeyutl -decrypt -inkey key.pem -in pin.enc
   secret: 4471

   The public key locks and cannot unlock. So it can be handed to
   anybody, and no secret has to travel before the first message.
```

## quiz
```quiz
q: A download page shows a file and, beside it, the file's SHA-256 hash. You download the file, and your `sha256sum` prints the same hash. What have you proven, and what have you not?
a: You have proven that your copy is byte for byte the file the page describes: nothing broke on the way. You have not proven who made it: somebody able to replace the file could replace the hash on the same page too. That needs a signature.
```

```quiz
q: xbps fetches a package from a repository copy run by a stranger. Why can that stranger not slip a changed program into the package?
a: Every package is signed with Void's private key, and xbps checks the signature with the public key that came with the system. A changed package has another hash, and the stranger cannot make a new signature without the private key.
```

```quiz
q: With a key pair, what is the difference between locking a message with somebody's public key and locking it with your own private key?
a: Locked with their public key, only their private key opens it: that keeps a secret. Locked with your private key, anybody's copy of your public key opens it: that hides nothing, and proves that you made it. It is a signature.
```

```quiz
q: Two people want to use symmetric encryption over a network they do not trust. What problem do they have, and how does a key pair solve it?
a: Both need the same key, and sending it over that network would hand it to any watcher. With a key pair, one sends a public key openly, and the other locks the shared key with it; only the private key can open that.
```

```quiz
q: All the traffic between a PC and a website is encrypted. Name two things that somebody watching the cable can still learn.
a: Which addresses talk to each other and when, and how much data moves. The labels on packets must stay readable for the routers, and encryption does not hide size.
```

```quiz
q: Somebody copies your private key without your knowing. What can they do, and what would a person checking a signature notice?
a: They can sign anything as you, and read whatever was locked with your public key. A person checking would notice nothing: the signature is valid. The key pair must be replaced and the old public key no longer trusted.
```

## mistakes
- Trusting a hash that came from the same place as the file to prove who made the file. It proves the copy is whole. Origin needs a signature and a public key that you got some other way.
- Sending a private key, or keeping it where others can read it. Only the public half is for sharing. Keep the bits at 600, as openssl made them.
- Thinking a long password makes weak contents safe to keep for ever. A locked file can be copied and guessed at for years, as fast as the guesser likes. The password is the key: make it long and unlike anything else you use.
- Believing encryption hides everything. Size, time and addresses stay visible, and the other end reads it all.
- Comparing two hashes by their first few digits. Compare all of them, or let a program do it.

## recap
- A hash is a fingerprint of data: the same data gives the same hash, and any change gives another.
- Symmetric encryption uses one key for locking and unlocking; the hard part is sharing the key.
- A key pair splits the key in two: the public half locks or checks, the private half unlocks or signs.
- A signature is a hash locked with a private key. It proves both that the data is unchanged and who signed it, and it is how xbps trusts a package.
- Every check rests on a public key that reached you in a way you trust.

## next
Next: the same three tools at work between Firefox and a website: HTTPS, and the certificate behind the padlock.
