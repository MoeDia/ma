---
id: text-is-bytes
title: Text is bytes too: ASCII and UTF-8
part: system
order: 236
minutes: 25
needs: [bits-and-bytes]
---
## idea
A file is a row of bytes, and a byte is a number from 0 to 255. Yet `city.txt` shows the word Kyoto. Somewhere a number becomes a letter. The problem is agreement: the program that writes the file and the program that shows it must use the same table, or the reader sees rubbish.

```term character
one sign of writing: a letter, a digit, a comma, a space, an Arabic letter, a small picture such as a smiling face.
```

```term ASCII
the oldest table still in use. It gives the numbers 0 to 127 to the English letters, the digits, common signs and a few orders such as "new line". Each character is one byte.
```

In ASCII, `A` is 65 and `a` is 97, the digit `0` is 48, and a space is 32. The digit `5` is the byte 53, not the byte 5: a digit you can read is a character like any other.

```term newline
the byte 10, hex 0a. It draws nothing: it says "the line ends here". A text file is lines, each ended by this byte.
```

ASCII has no room for other alphabets. So a larger table gives one number to every character of every language: more than a hundred thousand of them.

```term Unicode
the table that gives every character of every writing system its own number. The first 128 numbers are the same as in ASCII.
```

Those numbers do not fit in one byte, so a rule is needed for writing them as bytes.

```term UTF-8
the rule this PC uses to write a character's number as bytes. Numbers up to 127 take one byte, the same byte as in ASCII. Larger numbers take two, three or four bytes, and each of those bytes is 128 or more.
```

Arabic letters have numbers between 1536 and 1791, which UTF-8 writes in two bytes. The euro sign takes three, most small pictures four. So the count of bytes in a text is often larger than the count of characters.

```term binary file
a file whose bytes are not meant as characters: a picture, a song, a program. Read as text it shows rubbish, and it nearly always holds bytes that never occur in text, such as 0.
```

## example
`hexdump -C` shows a file three ways at once: the position on the left, the bytes in hex in the middle, and the same bytes as ASCII characters on the right.

```bash
cd ~/bytes
echo Kyoto 5 > word.txt
hexdump -C word.txt
```

```output
00000000  4b 79 6f 74 6f 20 35 0a                           |Kyoto 5.|
00000008
```

`4b` is K, the small letters follow, `20` is the space, and the digit 5 is the byte `35`, which is 53. The last byte, `0a`, is the newline; the right column prints a dot for any byte that has no sign to show.

It works the other way too. `printf` writes the byte you name after `\x`. Predict what this prints:

```bash
printf '\x4b\x79\x6f\x74\x6f\x0a'
```

```output
Kyoto
```

The terminal received six numbers, looked each one up and drew it.

Now a word that is not ASCII. `\u` and four hex digits make `printf` write the character with that Unicode number. These four are the Arabic letters of the word for peace. `wc -c` counts bytes and `wc -m` counts characters. Predict both counts first.

```bash
printf '\u0633\u0644\u0627\u0645\n' > salam.txt
wc -c salam.txt
wc -m salam.txt
hexdump -C salam.txt
```

```output
9 salam.txt
5 salam.txt
00000000  d8 b3 d9 84 d8 a7 d9 85  0a                       |.........|
00000009
```

Four letters and a newline are five characters and nine bytes: each letter took two bytes, the newline one. The right column is all dots, because it knows only ASCII. Typing the word with the Arabic layout (`Alt+Shift`) makes the same bytes. foot draws Arabic letters apart, not joined; that is only its drawing, and the bytes are right.

Last, the case that surprises. `file` says what a file holds. Copy a picture, give the copy a name that ends in `.txt`, and ask.

```bash
cp /usr/share/void-artwork/void-logo.png logo.txt
file city.txt salam.txt logo.txt
```

```output
city.txt:  ASCII text
salam.txt: Unicode text, UTF-8 text
logo.txt:  PNG image data, 283 x 206, 8-bit/color RGBA, non-interlaced
```

`file` never trusts the name. It reads the first bytes and tests them. Bytes all below 128 are ASCII text. Bytes that follow the UTF-8 rule are UTF-8 text. A picture of this kind always starts with the same eight bytes, and `file` knows them. `cat logo.txt` prints a warning and no rubbish: on this PC `cat` is bat, and it will not write a binary file to the terminal.

## deeper
How does a reader know where one character ends, when some take one byte and some four? The first bits of every byte say what it is:

```picture
 number of the character     its bytes, bit by bit
 0 to 127                    0xxxxxxx
 128 to 2,047                110xxxxx 10xxxxxx
 2,048 to 65,535             1110xxxx 10xxxxxx 10xxxxxx
 65,536 and above            11110xxx 10xxxxxx 10xxxxxx 10xxxxxx

 the first letter of salam.txt has the number 1587, hex 633:
 its bits            11000 110011
 put in the x's   110 11000   10 110011    =  d8 b3
```

A byte that starts with 0 is a whole character. One that starts with 11 opens a longer character, and its count of 1s says how many bytes it has. One that starts with 10 is a later byte of a character and never a start. So a program that lands in the middle of a text can find the next character at once, and old programs that know only ASCII still read the English parts correctly.

This is the same idea as in the last lesson: a byte means nothing alone, and the reader decides. Text is the case where nearly all readers agree on one rule. When a program reads bytes with the wrong rule, or a file is cut in the middle of a character, you see wrong signs or the mark `�`, which stands for "these bytes are no character".

The simple story, "one number, one character", ends with accents and joined pictures. The letter é can be stored as one number, 233. It can also be stored as two: a plain e, then the number 769, which means "put an accent on the letter before". Both draw the same. `wc -m` counts numbers, not shapes: it reports 1 for the first form and 2 for the second, and searching for one form does not find the other.

## exercise
Work in `~/bytes`. Predict before each run.

1. Which six bytes does `echo ab AB > case.txt` write? Check with `hexdump -C case.txt`.
2. The euro sign has the number 8364, hex 20ac. Run `printf '5 \u20ac\n' > price.txt`. How many bytes and how many characters will `wc -c` and `wc -m` report?
3. Change one thing: `echo 10 > ten.txt`. Does the file hold the byte 10? Dump it.

```hint
A is 65, hex 41, and a is 97, hex 61; the next letter is one more. For the euro, find 8364 in the table of ranges in the deeper section. For step 3, remember what the digit 5 was stored as.
```

```answer
1. hexdump -C case.txt
   00000000  61 62 20 41 42 0a                                 |ab AB.|
   a and b are 61 and 62, the space is 20, A and B are 41 and 42, and
   echo adds the newline 0a. A small letter is its capital plus 32.

2. wc -c price.txt      6 price.txt
   wc -m price.txt      4 price.txt
   The characters are 5, space, the euro sign and the newline: four.
   8364 lies between 2,048 and 65,535, so the euro sign takes three
   bytes (e2 82 ac), and the other three take one byte each.

3. hexdump -C ten.txt
   00000000  31 30 0a                                          |10.|
   It holds the characters 1 and 0, the bytes 31 and 30 (49 and 48).
   The byte 10 is there too, but as the newline at the end. The text
   "10" and the number ten are different bytes.
```

## quiz
```quiz
q: For one text file, `wc -c` reports 9 and `wc -m` reports 5. How can both be right?
a: `wc -c` counts bytes and `wc -m` counts characters. In UTF-8 a character outside ASCII takes two to four bytes, so the file holds characters that need more than one byte each, such as four Arabic letters and a newline.
```

```quiz
q: A text file holds the single digit 7 and a newline. Which two bytes are in it?
a: 55 and 10 (hex 37 and 0a). A digit you can read is a character, and the ASCII table gives the character 7 the number 55. The byte 7 itself is not in the file.
```

```quiz
q: A picture `photo.png` is renamed `photo.txt`. What does the command `file photo.txt` report, and why?
a: Still a PNG image. `file` reads the first bytes of the file and tests them; the name is kept in the folder, not in the file, and changing it changes no byte.
```

```quiz
q: Why is a file of plain English text exactly the same bytes in ASCII and in UTF-8?
a: UTF-8 writes every character whose number is 127 or less as one byte with that same number, and those are the ASCII characters. Only characters above 127 take more bytes.
```

```quiz
q: In UTF-8, a byte begins with the bits 10. What does that tell a program that starts reading at this byte?
a: It is a later byte of a character that takes several bytes, never the first. The program skips forward to a byte that starts with 0 or 11, where the next character begins.
```

```quiz
q: A form accepts names of at most 10 bytes. A name of six Arabic letters is refused, and a name of ten English letters is accepted. Why?
a: In UTF-8 each Arabic letter takes two bytes, so six letters are 12 bytes. Each English letter takes one byte, so ten letters are 10 bytes. The limit counts bytes, not characters.
```

## mistakes
- Taking the size of a text file for its number of letters. Outside ASCII a character takes two to four bytes. Count characters with `wc -m`, bytes with `wc -c`.
- Treating the digit and the number as the same thing. The text `5` is the byte 53. A program must turn text into a number before it can add.
- Trusting the end of a name. `.txt` and `.png` are hints for people and for programs that choose to look. `file` tells what the bytes are.
- Leaving the newline off the last line. Many tools count lines by counting newline bytes, so `wc -l` reports one line too few.
- Sending a binary file to the terminal with a tool that does not refuse. Some of its bytes are orders to the terminal, and the screen can end up garbled. Use `file` or `hexdump -C` to look inside.

## recap
- A character is stored as a number, and a table says which number is which character.
- ASCII covers 0 to 127 in one byte each; Unicode numbers every character there is.
- UTF-8 writes a Unicode number as one to four bytes, and ASCII text stays unchanged.
- The newline is a real byte, 10, at the end of every line.
- A binary file is bytes that are not characters; `file` reads the bytes, not the name, to say what a file holds.

## next
Next: what happens when you press `Enter`, from the bytes of the line you typed to a program running in memory.
