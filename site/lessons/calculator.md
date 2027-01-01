---
id: calculator
title: Sums in the launcher
part: system
order: 80
minutes: 18
needs: [launcher]
---

## idea
A quick sum should not need a program of its own. On this PC the launcher's box works it out: press `Super+D`, type the sum, press `Enter`.

One rule decides what `Enter` does. While a row shows under the line, `Enter` starts that program. When no name matches what you typed, there is no row, and `Enter` hands the line to Qalculate instead. The line then becomes the answer, in colour.

```term Qalculate
the calculator behind the launcher's sums; it understands numbers, units, percentages and currencies
```

```term unit
a measure that a number is counted in, such as h for hours, cm for centimetres or usd for dollars
```

From a coloured answer you have four moves. Type more, such as `/ 2` or `to usd`, and `Enter` works out the longer line. `Backspace` turns the answer into ordinary text that you can change. `Enter` on the answer alone copies it, ready to paste somewhere else, and closes the box. `Esc` closes the box.

Qalculate reads a sum much as you would write it on paper:

- `12*7` or `2^10` for plain sums. Brackets work as usual.
- `500 + 25%` adds a quarter, and `2400 * 15%` takes 15 per cent of 2400.
- `90 min to h` or `5 ft to cm` converts between units. The word `to` goes between them.
- `100 usd to aed` converts money, at the day's rates.
- `gold` is one gram of pure gold in dirhams, `10 gold` is ten grams, and `gold to usd` is one gram in dollars.

The gold price is the world market price of the day. A shop asks a little more, and jewellery adds a charge for the making.

## example
Three and a half hours in minutes, and then a third of that:

```keys
Super+D         the launcher opens: one empty line
3.5 h to min    what you type; no row shows, as no name matches
Enter           the line becomes 210 min, in colour
/ 3             typed after it: the line reads 210 min / 3
Enter           the line becomes 1 h + 10 min
Enter           the answer is copied, and the box closes
```

No program's name holds `3.5`, so no row showed, and the first `Enter` went to Qalculate. The answer came back as the text of the line. What you typed next joined that text, and the second `Enter` worked out the whole line, `210 min / 3`. The third `Enter` found the line unchanged since the answer, and that means "copy it".

The second answer may surprise: 70 minutes came back as `1 h + 10 min`. Qalculate shows a time in the form it finds most readable. To choose the form yourself, end the line with `to` and a unit: `210 min / 3 to min` gives `70 min`.

Now the case that surprises more. Leave out the word `to`:

```keys
Super+D       the launcher opens
5 ft to cm    then Enter: 152.4 cm
Esc           the box closes
Super+D       the launcher opens again
5 ft cm       then Enter: 15240 mm²
Esc           the box closes
```

Without `to`, Qalculate saw two units side by side, and things that stand side by side are multiplied. Five feet times one centimetre is an area, so the answer is in square millimetres. It is a correct answer to a question you did not mean to ask.

## deeper
What `Enter` does in this box is a short chain of questions, always asked in this order:

```picture
 Enter
   |
   v
 does a row show? ------------ yes --> start that program
   | no
   v
 does the line begin with n: ? yes --> add it to notes.md
   | no
   v
 is the line still the answer
 the box last showed? -------- yes --> copy it, close the box
   | no
   v
 Qalculate works the line out; the box shows the answer
```

The first question is the launcher's own, from the last lesson. The rest is why one box can be a launcher, a notebook and a calculator without a switch between them.

Qalculate treats letters as units and as names it knows, and it multiplies what stands side by side. Those two rules explain odd answers. A misspelt program name such as `stem` matches no row, so it is worked out: `s` is seconds, `t` is tonnes, `m` is metres and `e` is the number 2.718…, which gives `2.718281828 t·m·s`. Nothing is broken. The line was read as a sum because nothing else claimed it.

Money needs something that plain sums do not: the day's rates. They are kept in a file on this PC. When the launcher opens and that file is more than six hours old, a fresh copy is fetched in the background. Qalculate itself never goes to the internet. Two things follow. A sum typed in the first moments after a long pause may still use the old file. And with no network the old file stays, so a currency answer is only as fresh as the last time the PC was online. Hours and centimetres never change, and need no network at all.

The word `gold` is replaced, before Qalculate sees the line, by the price of one gram. The market prices gold by the troy ounce, which is 31.1 grams, so the box divides for you, and it adds `to AED` unless you named another currency.

## exercise
1. Predict first: how many minutes are in a week? Work it out in your head or on paper, then type `1 week to min` in the launcher and press `Enter`.
2. Type `2400 * 15%` and predict the answer before `Enter`. Then, without closing the box, type ` / 12` after the answer. Predict what the line reads, and what `Enter` gives.
3. Change one thing: on the new answer, type the digit `0` directly after it and press `Enter`. Predict the result first.
4. Predict both: `2 + 3 * 4`, and `(2 + 3) * 4`.

```hint
An answer is ordinary text in the line. Whatever you type next is
joined to that text, and Enter works out the whole line.
```

```answer
1. 7 days of 24 hours of 60 minutes:

   10080 min

2. 2400 * 15% gives 360. After typing, the line reads 360 / 12,
   and Enter gives 30.

3. The line reads 300, and Enter gives 300. The 0 joined the
   digits of the answer; nothing was multiplied. To work with an
   answer, begin with a sign: * 10, not 0.

4. 2 + 3 * 4 gives 14, because multiplying comes before adding.
   (2 + 3) * 4 gives 20, because brackets come first.
```

## quiz
```quiz
q: In this PC's launcher, what decides whether Enter starts a program or works out a sum?
a: Whether a row shows under the line. If a program's name matches what was typed, Enter starts that program. If nothing matches, the line is handed to Qalculate and worked out.
```

```quiz
q: In this PC's launcher, `5 ft to cm` gives 152.4 cm, but `5 ft cm` gives 15240 mm². What rule explains the second answer?
a: Qalculate multiplies things that stand side by side. Without `to`, the line is five feet times one centimetre, which is an area, so the answer is in square millimetres.
```

```quiz
q: This PC has been without a network for a week, and you type `100 usd to aed` in the launcher. Do you get an answer, and how far can you trust it?
a: You get an answer, worked out from the rates file last fetched, so it is a week old. Rates are fetched only when the launcher opens, the file is older than six hours and the network is there.
```

```quiz
q: This PC's launcher shows the answer 84 in colour. You type 2 directly after it and press Enter. What do you get, and why?
a: 842. The answer is plain text in the line, and what you type joins it. To halve or double an answer, type a sign first, such as `/ 2` or `* 2`.
```

```quiz
q: In this PC's launcher you mistype a program's name, press Enter, and a number with strange units appears. Why?
a: No name matched, so the line was treated as a sum. Qalculate reads letters as units and known names and multiplies them, which gives a number with units for almost any word.
```

```quiz
q: In this PC's launcher, which word goes between two units to convert one into the other?
a: `to`, as in `90 min to h`. Without it the two units are multiplied instead.
```

## mistakes
- Looking for an `=` key. There is none: `Enter` gives the answer.
- Typing a number directly after an answer. It joins the answer's digits. Begin with a sign: ` * 3`, not `3`.
- Going on from an answer that holds a `+`, such as `1 h + 10 min`, with `/ 2`. Division comes before addition, so only the 10 minutes are halved. Ask for one unit first, with `to min`, and go on from that.
- Writing a percentage in words, as in `15% of 240`. The box does not read `of`. Write `240 * 15%`.
- Trusting a currency answer after days without a network. The rates are as old as the last fetch. Connect the cable, open the launcher again, wait a moment and repeat the sum.

## recap
- `Enter` with no matching row hands the line to Qalculate, and the line becomes the answer in colour.
- An answer is text: typing after it extends the line, `Backspace` makes it editable, `Enter` alone copies it.
- `to` converts between units and currencies; without it, units side by side are multiplied.
- Letters are read as units, which is why a misspelt name gives a strange number.
- Currency and gold use a rates file fetched at most every six hours, and only with a network.

## next
Next: the other menus of this PC, for power, keys and time, and how a timer can run with no program counting.
