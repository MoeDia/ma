---
id: bits-and-bytes
title: Everything is numbers: bits, bytes and hex
part: system
order: 234
minutes: 24
needs: [what-a-computer-is]
---
## idea
Memory and the disk hold electric charges, and a charge is either there or not. So whatever this PC stores, a word, a song, a program, must be built from things that have only two states. The problem is how to store anything useful with so little.

```term bit
the smallest piece of data: one thing with two possible states, written 0 and 1.
```

One bit can only say yes or no. Two bits have four patterns: 00, 01, 10, 11. Every added bit doubles the count.

```term byte
eight bits taken together. Eight bits have 256 patterns, so one byte holds one number from 0 to 255. Memory, disks and files are counted in bytes.
```

```term binary
counting with two digits. Each place is worth twice the place to its right: 1, 2, 4, 8, 16 and so on, where the decimal places are worth 1, 10, 100.
```

So the byte `01001011` means 64 + 8 + 2 + 1, which is 75. Eight digits for one small number is hard to read, and decimal hides the bits. A third way of writing sits between them.

```term hexadecimal
counting with sixteen digits: 0 to 9, then a, b, c, d, e, f for ten to fifteen. Called hex for short. One hex digit is exactly four bits, so one byte is always two hex digits, from 00 to ff. A hex number is often marked with `0x` in front.
```

75 in hex is `4b`: 4 sixteens and 11 ones. Tools that show raw bytes use hex for that reason: two digits, one byte, every time.

A file is a row of bytes and nothing more. Its size is the count of them.

Large counts get short names, and there are two sets of them. KB, MB, GB and TB step by 1000. KiB, MiB, GiB and TiB step by 1024, which is 2 multiplied by itself ten times. The two sets are close, and they drift apart as the numbers grow: 1 GB is 1,000,000,000 bytes, 1 GiB is 1,073,741,824. Tools do not agree on which they print. `free -h` writes `Gi` and means GiB. `lsblk` writes `G` and means GiB too. `ls -l` on this PC writes `M` and means MB.

## example
Make a small file and look at its bytes. `od` dumps a file byte by byte. `-t u1` shows each byte as a decimal number, `-t x1` as hex, and `-A d` counts the position on the left in decimal.

```bash
mkdir -p ~/bytes
cd ~/bytes
echo Kyoto > city.txt
ls -l city.txt
od -A d -t u1 city.txt
od -A d -t x1 city.txt
```

```output
.rw-r--r-- 6 you 31 Dec 07:59 city.txt
0000000  75 121 111 116 111  10
0000006
0000000 4b 79 6f 74 6f 0a
0000006
```

`ls -l` prints the size after the first block of letters: 6. Your date differs. Both dumps show the same six bytes. The left column is the position of the first byte of the line, counted from 0; the last line is the position after the end, which is the size. `4b` and 75 are one byte written two ways. Five letters made five bytes, and the sixth, `0a` or 10, marks the end of the line. The next lesson says which number stands for which letter.

bash can convert for you. Inside `$(( ))` it does arithmetic; a number that starts with `0x` is read as hex, and one that starts with `2#` as binary. `printf '%x\n'` prints a number in hex.

```bash
echo $((0x4b))
echo $((2#01001011))
printf '%x\n' 75
```

```output
75
75
4b
```

Now the case that surprises. The disk of this PC is sold as 1 TB, and `lsblk` showed it as `931.5G`. A program shows the same kind of gap. Ask `ls` for one size three ways: plain, with `-b` for steps of 1024, with `-B` for bytes.

```bash
ls -l /usr/bin/rg
ls -lb /usr/bin/rg
ls -lB /usr/bin/rg
echo $((1000**4 / 1024**3))
```

```output
.rwxr-xr-x 5.4M root 25 Nov 16:07 /usr/bin/rg
.rwxr-xr-x 5.1Mi root 25 Nov 16:07 /usr/bin/rg
.rwxr-xr-x 5,355,936 root 25 Nov 16:07 /usr/bin/rg
931
```

Nothing is missing. 5,355,936 bytes is 5.4 when you divide by 1000 twice and 5.1 when you divide by 1024 twice. In the last line `**` means "to the power of": 1 TB is 1000 to the power of 4 bytes, and divided into GiB that is 931. The maker counted in steps of 1000, `lsblk` in steps of 1024. The size of `rg` changes with updates.

## deeper
Here is one byte, with the worth of each place:

```picture
 worth    128   64   32   16    8    4    2    1
 bit        0    1    0    0    1    0    1    1
                64             + 8       + 2  + 1   = 75

 halves   [ 0    1    0    0 ] [ 1    0    1    1 ]
                  4                    b            = 0x4b
```

Cut the byte in two halves of four bits and each half is one hex digit. That is all hex is: a short way to read bits.

A byte stops at 255. Larger numbers take more bytes side by side: two bytes give 65,536 patterns, four give about 4,295 million, eight give more than anyone can count to. This PC's processor is called 64-bit because it works on eight bytes in one step.

You have already met a number that lives in one byte: the exit code of a command. That is why exit codes run from 0 to 255. A program that tries to end with code 256 leaves 0, because 256 is a 1 followed by eight 0 bits, and only the last eight bits fit.

A byte has no meaning of its own. The byte 75 can be the number 75, the letter K, a shade of red in a picture, or part of an instruction for the processor. The program that reads the byte decides. Nothing inside a file says what kind of file it is, and the name is not inside it either: the name is kept in the folder.

The simple story, "size is the count of bytes", is true for what a file holds and not for the room it takes. The disk hands out space in blocks of 4096 bytes on this PC, so the six bytes of `city.txt` occupy one whole block.

## exercise
Work in `~/bytes`.

1. Predict the size of the file that `echo Nara > n.txt` makes, then check with `ls -l n.txt`.
2. Dump it with `od -A d -t x1 n.txt`. Work out by hand what the first byte is in decimal. Check it with `$(( ))`, and again with the other dump.
3. Write 200 in binary and in hex by hand. Check both with bash.
4. Change one thing and predict again: after `echo Kyoto Nara > city.txt`, how many bytes does `city.txt` hold?

```hint
Count what echo writes after the letters. For hex to decimal: the left digit counts sixteens, the right digit counts ones, and e is fourteen. For 200, take away the largest worth that fits (128, 64, 32 ...) until nothing is left.
```

```answer
1. 5: four letters and the byte that ends the line.
   ls -l n.txt          .rw-r--r-- 5 you 31 Dec 07:59 n.txt

2. od -A d -t x1 n.txt  0000000 4e 61 72 61 0a
   4e is 4 sixteens and 14 ones: 64 + 14 = 78.
   echo $((0x4e))       78
   od -A d -t u1 n.txt  0000000  78  97 114  97  10

3. 200 = 128 + 64 + 8, so the bits are 11001000.
   The halves are 1100 (twelve, c) and 1000 (eight): c8.
   echo $((2#11001000)) 200
   printf '%x\n' 200    c8

4. 11. > replaced the old content. Five letters, one space, four
   letters, and the end of the line: the space is a byte too (hex 20).
   od -A d -t x1 city.txt
   0000000 4b 79 6f 74 6f 20 4e 61 72 61 0a
   0000011
```

## quiz
```quiz
q: Why can one byte hold exactly the numbers 0 to 255, and not more?
a: A byte is 8 bits, and each bit doubles the number of patterns: 2 multiplied by itself 8 times is 256 patterns. Counting from 0, that is 0 to 255.
```

```quiz
q: A disk is sold as 1 TB, and the command `lsblk` shows its size as 931.5G. Is part of the disk missing?
a: No. The maker counts in steps of 1000 (1 TB is 1000 x 1000 x 1000 x 1000 bytes), and `lsblk` counts in steps of 1024, so the same number of bytes makes fewer of the larger units.
```

```quiz
q: What is the hex number 0x2f in decimal, and how do you work it out?
a: 47. The left digit counts sixteens and the right digit counts ones: 2 x 16 is 32, f is 15, and 32 + 15 is 47.
```

```quiz
q: A dump of a file shows six bytes: 4b 79 6f 74 6f 0a. Can you tell from the bytes alone whether the file is text, a list of numbers or part of a picture?
a: No. A byte is only a number from 0 to 255 and carries no meaning. The program that reads the file decides what the bytes stand for.
```

```quiz
q: The exit code of a command is kept in one byte. A program tries to end with the code 256. Which code does the shell see, and why?
a: 0. In binary 256 is a 1 followed by eight 0s, which needs nine bits. Only the last eight fit in a byte, and they are all 0.
```

```quiz
q: Tools that show raw bytes print them in hex, not in decimal. What makes hex the better fit?
a: One hex digit is exactly four bits, so every byte is exactly two digits and the bits can be read off digit by digit. In decimal a byte takes one, two or three digits and the bits are hidden.
```

## mistakes
- Reading a hex dump as decimal. `10` in a dump is sixteen, and `0a` is ten. Convert with `echo $((0x10))` when unsure.
- Taking GB and GiB for the same thing. A 1 TB disk and 931 GiB are the same bytes; a 16 GB stick shows as about 14.9. Check which unit the tool prints before you think space is lost.
- Counting only the letters you see. The end of a line and a space are bytes as well, so `echo Kyoto` writes six bytes, not five.
- Believing that a name such as `.txt` changes what a file holds. The name lives in the folder; the bytes stay the same under any name.
- Writing a zero in front of a number inside `$(( ))`. bash reads `010` in base eight and prints 8. Leave the zero out.

## recap
- A bit has two states; eight bits make a byte, and a byte holds one number from 0 to 255.
- Hex writes a byte as exactly two digits, because each hex digit is four bits.
- A file is a row of bytes, and its size is how many there are.
- GB steps by 1000 and GiB by 1024, and tools differ in which they print.
- A byte means nothing by itself: the program that reads it gives it meaning.

## next
Next: text is bytes too, and one agreed table says which number stands for which letter.
