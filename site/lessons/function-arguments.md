---
id: function-arguments
title: Arguments give a function something to use
part: programming
order: 240
minutes: 24
needs: [functions]
---
## idea
A function with empty brackets does exactly the same work on every call. `greet()` can say `Welcome`, and it cannot say it to anyone by name. To greet two people you would need two functions that differ in one word, which is the copying that functions were meant to end.

You already know the way out, because you have used it since the first lesson. `print("hi")` and `len(word)` are calls with something between the brackets. The body of `len` was written once, long ago, and works on whatever you hand in. Your own functions can do the same.

```term parameter
a name between the brackets of a def line: in `def hello(name):` it is name. Inside the body it holds what the call handed in.
```

```term argument
a value between the brackets of a call: in `hello("Aiko")` it is "Aiko". It is handed to the parameter in the same position.
```

A call with arguments does two things. First it makes the parameters: for each one, an assignment of the argument to the parameter's name, as if `name = "Aiko"` stood at the top of the body. Then the body runs. So one body gives different results, because its names hold different things on each call.

With more than one, commas go between them, and they are matched by position: the first argument goes to the first parameter, the second to the second. The number must fit. Too few or too many, and Python stops before the body runs.

An argument can also be handed over by the parameter's name, and then the position no longer matters. You did this in the lesson on sorting with `key=len` and `reverse=True`.

```term keyword argument
an argument written as name=value in a call, such as `shout(times=2, text="go")`. It goes to the parameter with that name, whatever its position.
```

```term default value
a value given to a parameter in the def line, as in `def shout(text, times=1):`. A call may leave that argument out, and the parameter then holds the default.
```

Defaults are why `sorted(titles)` works without a key: its `key` and `reverse` parameters have defaults. In a `def` line, the parameters with defaults come after those without.

## example
In `~/code/python`, write `greeting.py`: one body, called four times. Guess the last line:

```python
def hello(name):
    print("hello", name)

hello("Aiko")
hello("Ren")
person = "Mio"
hello(person)
hello("Aiko" + " and " + "Ren")
```

```bash
python3 greeting.py
```

```output
hello Aiko
hello Ren
hello Mio
hello Aiko and Ren
```

Each call assigned its argument to `name` and ran the body. The third call handed in what the variable `person` points at; the function never learns that the caller called it `person`. In the fourth, the argument is worked out first, to one string, and that one value is handed in. Two names inside one string are still one argument.

Now the case that surprises. Write `basket.py` and guess both printed lines:

```python
def add_milk(basket):
    basket.append("milk")

def start_again(basket):
    basket = []

mine = ["tea"]
add_milk(mine)
print(mine)
start_again(mine)
print(mine)
```

```output
['tea', 'milk']
['tea', 'milk']
```

The first function changed the caller's list. The second did not empty it. Both follow from one fact: handing over an argument is an assignment, and an assignment never copies. During each call, `basket` is a second name for the list that `mine` points at. `append` changes that one list, so the caller sees the milk. `basket = []` moves the name `basket` to a new empty list and leaves the caller's list alone.

## deeper
A call wires each argument to a parameter, and then the body runs with those names:

```picture
 shout("go", 3)                    def shout(text, times):
        |    |                                |      |
        |    '--------------------------------|------'   times = 3
        '-------------------------------------'          text = "go"

 shout(times=3, text="go")         the same wiring, made by name
```

Three rules sit behind the picture.

The arguments are worked out first, in the caller, and only the finished objects travel. The function gets no expressions and none of the caller's names. That is why `hello("name")` prints the word name: the argument is a string, not the variable.

The parameters are fresh names on every call. They are made when the call starts, and they are gone when it ends; the next call makes them again. A later lesson looks at where these names live.

The count and the names are checked when the call is made, before any line of the body runs. `shout("stop")`, for a function that needs two, stops with `missing 1 required positional argument: 'times'`. The types are not checked at all. `shout(3, "go")` starts running, and fails only inside the body, at the line where `range` is given a string. Python trusts the call and finds the mistake where the value is used.

Here the lesson on names returns with full weight. A parameter and the caller's variable are two names for one object, so a function that changes a list or dictionary it was given changes it for the caller too. This is useful, and it is a common source of bugs. A function should either say in its name that it changes its argument, as `add_milk` does, or leave the argument alone and build something new.

A default value is worked out once, when the `def` line runs, not on every call. For a number or a string that makes no difference. A list as a default is one list, shared by every call that leaves the argument out: with `def add(item, basket=[])`, the second such call finds the first call's item still in the basket. Do not use a list or a dictionary as a default value.

## exercise
Work in `~/code/python`. Step 5 uses this file, with two functions that both mean to put a list in order:

```python
def tidy(names):
    names.sort()

def tidy_copy(names):
    names = sorted(names)

mine = ["Ren", "Aiko"]
tidy_copy(mine)
print(mine)
tidy(mine)
print(mine)
```

1. Predict first: with the example's `hello`, what does `hello("Aiko", "Ren")` do?
2. Write `repeat.py`. Define a function `shout` with two parameters, `text` and `times`. Its body is a `for` loop over `range(times)` that prints `text`. Below it, call `shout("go", 3)` and then `shout("stop", 1)`. Predict the number of lines, then run it.
3. Change one thing: give `times` the default value 1. Change the second call to `shout("stop")`, and add a third call that uses two keyword arguments, in the opposite order of the parameters, to print `hey` twice.
4. Two bugs, one at a time. Make the last call `shout()` and read the last line of the error. Then make it `shout(3, "go")` and read it again. Which of the two errors comes from the call, and which from inside the body? Put the call back.
5. Predict the two lines that the file above prints, then check.

```hint
Two parameters and two levels of indent: the loop inside the def,
the print inside the loop. For step 5, ask of each body: does it
change the object it was handed, or move its own name?
```

```answer
1. It stops with TypeError: hello() takes 1 positional argument but
   2 were given. Two arguments cannot go to one parameter.

2 and 3. repeat.py:

   def shout(text, times=1):
       for i in range(times):
           print(text)

   shout("go", 3)
   shout("stop")
   shout(times=2, text="hey")

   go
   go
   go
   stop
   hey
   hey

   Before the default, shout("stop", 1) gave the same fourth line.

4. shout() ends in
   TypeError: shout() missing 1 required positional argument: 'text'
   It comes from the call: the count is checked before the body
   runs. Only text is named, because times has a default.

   shout(3, "go") ends in
   TypeError: 'str' object cannot be interpreted as an integer
   It comes from inside the body. The call was accepted, with
   text = 3 and times = "go", and range("go") failed.

5. ['Ren', 'Aiko']
   ['Aiko', 'Ren']

   tidy_copy built a new sorted list and moved its own name to it;
   the caller's list was not touched, and the new list was dropped
   when the call ended. tidy sorted the caller's list in place.
```

## quiz
```quiz
q: In Python, `def f(a, b):` is called as `f(1, 2)` and then as `f(b=1, a=2)`. What does `a` hold in each call, and why?
a: 1 in the first call and 2 in the second. Plain arguments are matched by position, the first to the first parameter. Keyword arguments are matched by name, whatever their order.
```

```quiz
q: A Python function is `def add_milk(basket):` with the body `basket.append("milk")`. After `mine = ["tea"]` and `add_milk(mine)`, what does `mine` hold, and why?
a: ["tea", "milk"]. Handing over an argument is an assignment, which never copies: during the call, `basket` is a second name for the caller's list. `append` changes that one list.
```

```quiz
q: A Python function is `def clear(basket):` with the body `basket = []`. After `mine = ["tea"]` and `clear(mine)`, why does `mine` still hold ["tea"]?
a: `basket = []` moves the parameter name to a new empty list. It changes no object, and the caller's name `mine` still points at the old list. A function cannot move the caller's names; it can only change objects it was handed.
```

```quiz
q: In Python, `def shout(text, times=1):` is defined. Which of the calls `shout("go")`, `shout()` and `shout("go", 3)` work, and what decides it?
a: `shout("go")` and `shout("go", 3)` work. `times` has a default value, so it may be left out. `text` has none, so `shout()` stops with a TypeError that names the missing argument.
```

```quiz
q: A Python function `def shout(text, times):` loops over `range(times)`. The call `shout(3, "go")` has its arguments in the wrong order. Why does the error appear inside the body and not at the call?
a: Python checks only the number and the names of the arguments when a call is made, not their types. The call is accepted with `times` holding a string, and the failure comes later, on the line where `range` cannot use it.
```

```quiz
q: With Python's `def hello(name):` whose body prints the name, what does `hello("name")` print, and what would hand over the value of a variable called name?
a: It prints the word name, because the argument is the string "name". Without quotes, `hello(name)` works out the variable first and hands over the object it points at.
```

## mistakes
- Putting arguments in the wrong order. They are matched by position, not by meaning, and Python accepts the call. Check the `def` line, or use keyword arguments.
- Expecting a function to leave a list alone because it was "only passed in". The parameter is another name for the same list, and `append` or `.sort()` in the body changes it for the caller. Copy it in the body if it must stay whole.
- Assigning to a parameter to change the caller's variable. `basket = []` moves a name that lives only during the call. The caller's name does not move.
- Using a list or dictionary as a default value. It is made once, when the `def` runs, and every call shares it. Make the list in the caller and hand it in.
- Putting quotes around a variable you meant to pass. `hello("person")` hands over the word; `hello(person)` hands over what the name points at.

## recap
- A parameter is a name in the `def` line; an argument is a value in a call; a call assigns each argument to its parameter, then runs the body.
- Arguments go by position, or by `name=value`; a parameter with a default may be left out.
- Only the number and names of arguments are checked at the call. A wrong kind of value fails where the body uses it.
- An argument is never copied: a function can change a list or dictionary it is given, and cannot move the caller's names.

## next
Next: the traceback, the report Python prints when a line fails, which shows the chain of calls that led there.
