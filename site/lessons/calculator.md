---
id: calculator
title: Sums in the launcher
part: system
order: 80
minutes: 10
needs: [launcher]
---

## idea
The launcher's box is also the calculator. Press `Super+D`, type a sum, and press `Enter`. When no program matches what you typed, the line is worked out by Qalculate, a calculator that knows units and money.

```term Qalculate
the calculator library behind the launcher's sums; it understands units, percentages and currencies
```

Type a sum and press `Enter`: the line becomes the answer, in green. Go on from it by typing more, such as ` / 2` or ` to usd`. `Backspace` turns it into ordinary text you can change or delete. `Enter` on the answer alone copies it to the clipboard and closes the box; `Esc` closes it. Each time it opens empty: nothing from last time is kept.

It reads sums the way you would say them:

- `12*7` or `2^10` for plain sums.
- `500 + 25%` for percentages.
- `90 min to h` or `5 ft to cm` to convert between units. Write `to` between them.
- `100 usd to aed` for money. The rates are the day's, fetched from the internet at most every 6 hours while the launcher is used. When the PC has been offline, they can be old.
- `gold` for one gram of gold in dirhams, `10 gold` for ten grams, `gold to usd` in dollars. It is the world market price of pure gold that day; a shop asks a little more, and jewellery adds a charge for the making.

```term unit
a measure a number is counted in, such as h for hours or cm for centimetres
```

## example
Three and a half hours, in minutes:

```keys
Super+D          the launcher opens, an empty line
3.5 h to min     what you type
Enter            the line becomes 210 min, in green
Enter            210 min is copied, and the box closes
```
```output
one line: first the sum, then the answer 210 min
```

## exercise
Open the launcher. Find out how many minutes are in a week, and what 15 % of 2400 is (type it as `2400 * 15%`). Predict each answer before you look.

```hint
A week is a unit Qalculate knows: try 1 week to min.
```

```answer
1 week to min gives 10080 min. 2400 * 15% gives 360. Esc closes the box.
```

## quiz
```quiz
q: Which chord opens the box that works sums?
a: Super+D
```
```quiz
q: Which word goes between two units to convert one into the other?
a: to
```
```quiz
q: What does Enter do on an answer you did not change?
a: It copies the answer and closes the box.
```

## mistakes
- Looking for an `=` key: there is none. `Enter` gives the answer.
- Typing a number right after an answer: it joins the answer's last digits. Put an operator first: ` * 3`, not `3`.
- Typing a sum that is also part of a program's name, such as `calc`: the program shows, and `Enter` starts it. A sum has numbers in it.
- Writing `5 ft cm` without `to`: Qalculate does not read it as a conversion, and the answer makes no sense. Write `5 ft to cm`.
- Trusting a currency answer while offline: the rate may be old. Connect the cable and open the launcher again.
- Writing `gold to aed per gram`: `gold` is already one gram. Write `gold`, or `5 gold` for five grams.

## next
Next: the other menus of this PC, all drawn the same way.
