---
id: calculator
title: The calculator, one key away
part: system
order: 80
minutes: 10
needs: [launcher]
---

## idea
`Super+C` opens the calculator. It is a small box in the middle of the screen, drawn by rofi like the launcher. Its sums are worked out by Qalculate, a calculator that knows units and money.

```term Qalculate
the calculator library behind Super+C; it understands units, percentages and currencies
```

Before you type, the box shows the price of one gram of pure (24-carat) gold in dirhams. Type a sum: only the answer shows under the line, as you type; there is no button to press. `Enter` copies the answer to the clipboard and closes the box; `Esc` closes it.

It reads sums the way you would say them:

- `12*7` or `2^10` for plain sums.
- `500 + 25%` for percentages.
- `90 min to h` or `5 ft to cm` to convert between units. Write `to` between them.
- `100 usd to aed` for money. The rates are the day's, fetched from the internet at most every 6 hours while the calculator is used. When they are more than 3 days old (the PC was offline), the gold line shows their date.
- `gold` for one gram of gold in dirhams, `10 gold` for ten grams, `gold to usd` in dollars. It is the world market price of pure gold that day; a shop asks a little more, and jewellery adds a charge for the making.

```term unit
a measure a number is counted in, such as h for hours or cm for centimetres
```

## example
Three and a half hours, in minutes:

```keys
Super+C          the calculator opens, an empty line
3.5 h to min     the answer shows as you type: 210 min
Enter            210 is copied, and the calculator closes
```
```output
one row under the line, with the answer: 210 min
```

## exercise
Open the calculator. Find out how many minutes are in a week, and what 15 % of 2400 is (type it as `2400 * 15%`). Predict each answer before you look.

```hint
A week is a unit Qalculate knows: try 1 week to min.
```

```answer
1 week to min gives 10080 min. 2400 * 15% gives 360. Esc closes the calculator.
```

## quiz
```quiz
q: Which chord opens the calculator?
a: Super+C
```
```quiz
q: Which word goes between two units to convert one into the other?
a: to
```
```quiz
q: What does Enter do in the calculator?
a: It copies the answer and closes the calculator.
```

## mistakes
- Waiting for an `=` key: there is none. The answer shows as you type.
- Writing `5 ft cm` without `to`: Qalculate does not read it as a conversion, and the answer makes no sense. Write `5 ft to cm`.
- Trusting a currency answer while offline: the rate may be old. The gold line says so with a date. Connect the cable and open the calculator again.
- Writing `gold to aed per gram`: `gold` is already one gram. Write `gold`, or `5 gold` for five grams.

## next
Next: the other menus of this PC, all drawn the same way.
