---
id: dates-and-times
title: Dates and times without tears
part: programming
order: 346
minutes: 28
needs: [standard-library]
---
## idea
A date looks like three numbers, and it does not behave like numbers. Months have 28, 29, 30 or 31 days. Sixty minutes after 23:30 is a different day, and sometimes a different year. In many places the clocks are moved an hour twice a year, so a day there can last 23 or 25 hours. And "12:00" is a different moment in every part of the world. Sums done by hand on days and hours go wrong at each of these edges. The `datetime` module of the standard library knows the calendar, and gives you three kinds of value.

```term date
a day in the calendar: date(2026, 12, 31). It knows its year, month, day and weekday.
```

```term datetime
a day together with a time of day: datetime(2026, 12, 31, 23, 30).
```

```term timedelta
a length of time, such as 60 days or 90 minutes: timedelta(days=60). Taking one date from another gives a timedelta, and adding a timedelta to a date gives a date.
```

Text goes in and out in two ways. `d.isoformat()` writes a date as year, month, day, `2026-12-31`, and `date.fromisoformat(text)` reads that form back. For any other form you give a pattern of codes: `strftime` writes by a pattern and `strptime` reads by one. `%d/%m/%Y` is a day, a month and a four-digit year with slashes, `%H:%M` is hours and minutes, and `%A` and `%B` are the names of the weekday and the month.

Underneath, a moment in time is a single number: the seconds since the start of 1970, counted on a clock that is the same everywhere and is never moved for summer or winter.

```term UTC
the world's reference clock. It has no summer time. Every place's local time is UTC plus or minus a number of hours that the place has chosen, and may change.
```

```term aware
a datetime that knows which clock it was read from, so it names one exact moment. A datetime without that is called naive: a reading of some clock, nobody knows where.
```

The whole lesson comes to one rule. Keep and compare moments in UTC, and turn them into a local time only to show them to a person.

## example
Days first. In `~/code/python`, write `days.py`, and guess the fourth line:

```python
from datetime import date, timedelta

today = date(2026, 12, 31)
trip = date(2027, 3, 1)
wait = trip - today
print(wait)
print(wait.days)
print(today + timedelta(days=1))
print(date(2028, 3, 1) - timedelta(days=1))
print(trip.strftime("%A %d %B %Y"))
```

```bash
python3 days.py
```

```output
60 days, 0:00:00
60
2027-01-01
2028-02-29
Monday 01 March 2027
```

A date minus a date is a timedelta, and `.days` is its number of days. One day after 31 December is in the next year. The day before 1 March 2028 is the 29th of February, because 2028 is a leap year, and you did not have to know. `strftime` wrote the weekday and the month in words.

Text with a time in it, in `stamp.py`:

```python
from datetime import datetime, timedelta

t = datetime.strptime("31/12/2026 23:30", "%d/%m/%Y %H:%M")
print(t)
print(t + timedelta(hours=1))
print(t.isoformat())
```

```output
2026-12-31 23:30:00
2027-01-01 00:30:00
2026-12-31T23:30:00
```

`strptime` read the text by the pattern and built a datetime. One hour later is another day, month and year. `isoformat` puts a `T` between the date and the time.

Now the case that surprises. In London the clocks went forward one hour in the night after 28 March 2026. Write `zones.py`. It takes noon on that day, adds one day, and measures the gap two ways:

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

london = ZoneInfo("Europe/London")
utc = timezone.utc

noon = datetime(2026, 3, 28, 12, 0, tzinfo=london)
later = noon + timedelta(days=1)
print(noon)
print(later)
print(later - noon)
print(later.astimezone(utc) - noon.astimezone(utc))
```

```output
2026-03-28 12:00:00+00:00
2026-03-29 12:00:00+01:00
1 day, 0:00:00
23:00:00
```

These two datetimes are aware: each ends with its distance from UTC, `+00:00` and then `+01:00`. Adding a day moved the hands of the London clock to the same reading on the next day. The third line says one day passed. The fourth line turns both into UTC first, and gives what a stopwatch would have shown: 23 hours. Sums on local times count what the clock on the wall says. Sums in UTC count the time that passed.

## deeper
One moment, written on three clocks:

```picture
 the moment 1782907200 seconds after the start of 1970, UTC

 UTC              2026-07-01 12:00:00+00:00
 Europe/London    2026-07-01 13:00:00+01:00
 Asia/Tokyo       2026-07-01 21:00:00+09:00

 three ways to write it, one moment: all three are == in Python
```

`t.astimezone(zone)` does not change the moment. It writes the same moment as another clock shows it. `t.timestamp()` gives the number of seconds, and `datetime.fromtimestamp(n, timezone.utc)` goes back. The modification time of a file, `p.stat().st_mtime`, is such a number, and so is what `time.time()` gives for now.

A naive datetime has no place on this picture. `datetime(2026, 7, 1, 12, 0)` could be any of the three lines, or none. Python therefore refuses to mix the two kinds: comparing a naive with an aware one stops with `TypeError: can't compare offset-naive and offset-aware datetimes`. `datetime.now()` is naive, a reading of this PC's clock. `datetime.now(timezone.utc)` is aware, and is the one to store.

A zone is a set of rules, not a fixed number of hours. London is at `+00:00` in winter and `+01:00` in summer, and governments change such rules. The rules for every zone are kept in files under `/usr/share/zoneinfo`, which `ZoneInfo` reads, and they are renewed with the system's updates. That is why a zone is named by a place, such as `Asia/Tokyo`, and not by its hours.

Local clocks also have readings that do not exist and readings that come twice. In London, 01:30 on 29 March 2026 never happened: the clock went from 01:00 to 02:00. On 25 October it showed 01:30 two times. A time stored as a local reading can therefore be impossible, or mean two moments. UTC has neither fault, which is the reason behind the rule.

The year-first form has one more use. Strings compare character by character, as the lesson on sorting said, so `"2026-12-31"` sorts before `"2027-01-15"`: text order is date order. With `31/12/2026` and `15/01/2027` it is not.

A timedelta keeps days and seconds apart. For `timedelta(hours=36)`, `.days` is 1 and `.seconds` is 43200, the part left over. The whole length is `.total_seconds()`, here 129600.0.

## exercise
Work in `~/code/python`.

1. Predict first: what do `date(2027, 3, 1) - date(2027, 2, 1)` and `date(2028, 3, 1) - date(2028, 2, 1)` give? Check with a `python3 -c` line that starts with `from datetime import date;`.
2. Write `until.py`. A trip starts on the day written as the text `"01/03/2027"`, day first. Read it with `strptime`, and take the date out of the result with `.date()`. Print how many days that is after 31 December 2026, and the name of its weekday.
3. Predict, then change one thing: make the text `"2027-03-01"` and leave the pattern as it is. What is the last line on the screen? Then repair the program for the new text with one call that needs no pattern.
4. A call is set for 15:00 UTC on 1 July 2026. Write `call.py`: make that moment as an aware datetime, and print it as the clocks in `Asia/Tokyo` and `Europe/London` show it. Predict both lines: Tokyo is 9 hours ahead of UTC all year, and London is 1 hour ahead in July. Last, print whether the two are `==`.
5. Predict: is `datetime(2026, 7, 1, 12, 0) < datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)` True, False or an error?
6. Predict the three values for `t = timedelta(hours=36)`: `t.days`, `t.seconds` and `t.total_seconds()`.

```hint
strptime takes the text first and the pattern second, and gives a
datetime. An aware datetime is made with tzinfo=timezone.utc as its
last argument, and moment.astimezone(ZoneInfo("Asia/Tokyo")) shows
it on another clock. For step 3, look at the idea for the call that
reads the year-first form.
```

```answer
1. 28 days, 0:00:00 and 29 days, 0:00:00. February has 28 days in
   2027 and 29 in 2028, a leap year.

2. until.py:

   from datetime import date, datetime

   text = "01/03/2027"
   trip = datetime.strptime(text, "%d/%m/%Y").date()
   today = date(2026, 12, 31)
   print((trip - today).days, "days")
   print(trip.strftime("%A"))

   60 days
   Monday

3. ValueError: time data '2027-03-01' does not match format '%d/%m/%Y'
   The pattern is exact: it wants two digits and a slash first.
   For the year-first form no pattern is needed:

   trip = date.fromisoformat(text)

4. call.py:

   from datetime import datetime, timezone
   from zoneinfo import ZoneInfo

   call = datetime(2026, 7, 1, 15, 0, tzinfo=timezone.utc)
   tokyo = call.astimezone(ZoneInfo("Asia/Tokyo"))
   london = call.astimezone(ZoneInfo("Europe/London"))
   print(tokyo)
   print(london)
   print(tokyo == london)

   2026-07-02 00:00:00+09:00
   2026-07-01 16:00:00+01:00
   True

   In Tokyo the call is at midnight, and on the next day. The two
   lines look different and are equal: they are one moment.

5. An error:
   TypeError: can't compare offset-naive and offset-aware datetimes
   The first datetime is naive. Without a clock it names no exact
   moment, so Python cannot say which comes first.

6. 1, 43200 and 129600.0. A timedelta holds whole days and the
   seconds left over: 36 hours is 1 day and 12 hours. Only
   total_seconds() is the whole length.
```

## quiz
```quiz
q: In Python's datetime module, what do you get when you take one `date` from another, and what when you add a `timedelta` to a `date`?
a: A date minus a date gives a timedelta, a length of time such as 60 days. A date plus a timedelta gives a new date. The calendar's rules for month lengths and leap years are applied for you.
```

```quiz
q: Why should a program store moments in UTC and turn them into local time only when showing them to a person?
a: UTC is never moved for summer time and is the same everywhere, so every stored value names one exact moment, and gaps between them are true. Local clocks are moved for summer time: some readings never happen, some happen twice, and a day can be 23 or 25 hours long.
```

```quiz
q: In Python, what is the difference between a naive and an aware datetime, and what happens when the two are compared with `<`?
a: An aware datetime knows the clock it was read from, so it names one moment. A naive one is a reading with no clock attached and could be any of many moments. Python refuses to compare them and stops with a TypeError.
```

```quiz
q: In a zone where the clocks go forward one hour during a certain night, a Python program adds `timedelta(days=1)` to an aware datetime at noon the day before. What time does the result show, and how many hours really passed?
a: It shows noon on the next day: adding to a local time moves the reading of the wall clock. Only 23 hours passed, because one hour of that night was skipped. Turning both into UTC before subtracting gives the 23 hours.
```

```quiz
q: A Python program must read the text "15/01/2027" as a date. Why does `date.fromisoformat` fail, and what reads it?
a: `fromisoformat` reads only the year-first form, 2027-01-15. For any other form, `datetime.strptime(text, "%d/%m/%Y")` reads it by a pattern that says where the day, month and year stand; `.date()` then gives the date.
```

```quiz
q: Dates are saved as text in a file and sorted as plain strings. Why does the form 2026-12-31 sort correctly when 31/12/2026 does not?
a: Strings are compared character by character from the left. With the year first, then month, then day, the most important part is compared first, so text order equals date order. With the day first, the 15th of any month sorts before the 31st of an earlier one.
```

## mistakes
- Doing date sums by hand, such as adding 30 to a day number or 24 to an hour. The edges of months, years and leap years go wrong. Use `date`, `datetime` and `timedelta`.
- Storing `datetime.now()`. It is naive: a reading of this PC's clock that means another moment on a PC elsewhere. Store `datetime.now(timezone.utc)`.
- Measuring a gap between two local times across a clock change. The answer is off by an hour. Turn both into UTC first.
- Reading `.seconds` or `.days` of a timedelta as its whole length. They are two parts of it. Use `.total_seconds()`.
- Writing a pattern that does not fit the text exactly. `strptime` stops with a ValueError that shows the text and the pattern. Compare them sign by sign.

## recap
- `date` is a day, `datetime` a day with a time, `timedelta` a length of time; the sums between them follow the calendar.
- `isoformat` and `fromisoformat` use the year-first form; `strftime` and `strptime` write and read any other form by a pattern.
- A moment is a number of seconds since 1970 in UTC; an aware datetime names one moment, a naive one does not.
- A zone is a set of rules that change, read from the system's files by `ZoneInfo`.
- Store and calculate in UTC; convert to a local time only to show it.

## next
Next: errors as values with names, and how your own code can raise one when it is handed something it cannot use.
