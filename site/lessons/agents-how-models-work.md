---
id: agents-how-models-work
title: What a language model is
part: agents
order: 5
minutes: 25
needs: []
---
## idea
This part of the course is about working with an assistant that reads and writes code. Before you use one, you need a true picture of the thing inside it, because every strength and every odd failure follows from that picture. The problem it was built to solve sounds small: given some text, say what comes next.

```term language model
a program that takes a piece of text and gives, for every piece that could come next, the chance that it does. It writes by picking one piece, adding it to the text, and asking again.
```

```term token
one piece of text as a model sees it: a common word, a part of a longer word, a punctuation mark. Each token has a number, and the model works only with the numbers.
```

You know the first step from the lesson on bytes: text becomes numbers through a table. There the table gave a byte for each character. Here a second table gives a number for each token.

The model itself is one very large formula with fixed numbers in it.

```term weights
the numbers inside a model's formula, billions of them. They decide what chances the model gives for every input.
```

```term training
the making of a model. It is shown a huge amount of text, and after each guess its weights are moved a little, so that the token that really came next gets a higher chance.
```

Nobody writes grammar or facts into a model. The weights hold whatever helped to guess the next token in the training text. That turns out to include grammar, facts, styles, and the shape of working code.

```term context window
all the tokens a model takes in at one time: the text it continues from. It has a largest size. What is not in it does not exist for the model.
```

```term sampling
picking the next token by chance, weighted by the model's numbers: a token with the chance 0.7 is taken about seven times in ten.
```

Three things follow, and the rest of this part leans on them.

- A model produces likely text, not checked text. A false sentence is made by the same steps as a true one, and nothing in the output marks which is which.
- Training ends before you ever use the model. Your conversation changes no weight, so the model learns nothing from it and keeps nothing of it.
- A model only writes text. It cannot open a file or run a test. A program around it has to do that, and you have to check what comes back.

## example
A real model needs a hall of machines. Its mechanism fits in forty lines. Make a folder for this part's small programs:

```bash
mkdir -p ~/code/agents && cd ~/code/agents
```

There, write `next.py`. Its training text is five sentences about a kitchen, its tokens are whole words, and its context window is the last `N` tokens.

```python
import random
from collections import Counter, defaultdict

N = 2
TEXT = """
the kettle is on the shelf . the kettle is hot .
the cup is on the shelf . the cup is in the sink .
the spoon is in the drawer .
"""


def train(tokens):
    follows = defaultdict(Counter)
    for i in range(len(tokens) - N):
        seen = tuple(tokens[i:i + N])
        follows[seen][tokens[i + N]] += 1
    return follows


def chances(follows, context):
    counts = follows[tuple(context[-N:])]
    total = sum(counts.values())
    return {token: n / total for token, n in counts.items()}


def write(follows, prompt, rng):
    out = prompt.split()
    while out[-1] != ".":
        table = chances(follows, out)
        out.append(rng.choices(list(table), list(table.values()))[0])
    return " ".join(out)


follows = train(TEXT.split())
print(chances(follows, "the cup is in the".split()))
print(chances(follows, "the spoon is in the".split()))
rng = random.Random(7)
for _ in range(4):
    print(write(follows, "the spoon is in", rng))
```

`train` walks the text and counts, for every run of `N` tokens, which token came next. That table of counts is this model's weights. `chances` turns one row of counts into chances. `write` is the loop from the idea: take the context, get the chances, let `rng.choices` pick one token by its weight, add it, and repeat until a full stop. `random.Random(7)` is a source of chance with the seed 7, so your run matches this one.

Read the training text first. Predict the two tables, and where the model will say the spoon is.

```bash
python3 next.py
```

```output
{'sink': 0.5, 'drawer': 0.5}
{'sink': 0.5, 'drawer': 0.5}
the spoon is in the sink .
the spoon is in the drawer .
the spoon is in the drawer .
the spoon is in the sink .
```

The two tables are the same, though one context is about the cup and the other about the spoon. With `N = 2`, the model sees only `in the` when it chooses the place. After `in the`, the training text had `sink` once and `drawer` once. So half the time it writes that the spoon is in the sink. No sentence of the training text says so. The sentence is as well formed as the true one, and nothing marks it as different.

The four lines also differ from each other, though the prompt was the same each time. That is sampling.

Now the case that surprises. Add one line at the end of the file and run it again:

```python
print(write(follows, "the fork is in", rng))
```

```output
the fork is in the drawer .
```

The training text has no fork. The model answers all the same, in the same sure form, because the last two tokens are ones it knows.

## deeper
A real model runs the same loop:

```picture
 context window, as tokens                 chances for the next token
 +-------------------------------+         +------------------+
 | the | spoon | is | in | the   | ------> | drawer   0.5     |
 +-------------------------------+ weights | sink     0.5     |
      ^                                    +------------------+
      |                                             |
      +----- add the token picked <--- sampling ----+
```

Four things are different in size or kind.

The tokens are pieces of words, many thousands of different ones, so any text can be written with them, including code and words nobody has used before.

A table of counts fails for long contexts: nearly every long context is new, and the toy has no row for it. A real model has no rows. Its formula gives chances for any context at all, and training has tuned the weights so that contexts which resemble each other get similar chances. That is why it can work on your code, which it never saw. It is also the fork: where it knows nothing, it still produces the likeliest text.

The context window is far larger than five tokens: it holds many files at once. It is still fixed, and a later lesson is about what happens when it fills.

A conversation is one growing text. Your message is added, the model writes the next part, and for your next message the whole text goes in again. Between two requests nothing is kept inside the model. It is like a function that uses no outside variable: the weights are the same on every call, and only the argument differs.

Here the simple story stops being the whole truth. A real model is trained further to follow instructions, and it may write out working steps before it answers. Both make it right far more often than the toy. Neither changes what it is. Sampling can also be turned down so that the top token nearly always wins, and the top token can still be false.

One more limit follows from training. The text a model learned from ends on some date, and it cannot contain your files. What a model says about a new program version, or about your project, is true only if the facts were put into its context.

## exercise
Work in `~/code/agents` with `next.py`, the fork line included.

1. Predict, then add two lines at the end to check: what does `chances(follows, "the kettle is".split())` give, and what does `chances(follows, "the cup is on the".split())` give?
2. Out of 1000 sentences that start with `the spoon is in`, how many end in `sink`? Predict, then add these lines at the end and run.

```python
ends = Counter(write(follows, "the spoon is in", rng).split()[-2]
               for _ in range(1000))
print(ends)
```

3. Give the model more training. Add `the spoon is in the drawer .` two more times to `TEXT`. Predict the first table and the new count. Can the false sentence still appear?
4. Change one thing: set `N = 4`. Predict the first two tables, the count, and what the fork line does. Run it, then remove the fork line and run it again.

```hint
For each question, find the last N tokens of the context and look
in the training text for what followed them. In step 3, count how
often each place follows "in the". In step 4 the model sees four
tokens: which sentences of the text contain exactly those four?
```

```answer
1. {'on': 0.5, 'hot': 0.5}
   {'shelf': 1.0}
   After "kettle is" came "on" once and "hot" once. After "on the"
   came "shelf" both times, so the model is certain, and right.

2. Counter({'sink': 529, 'drawer': 471})
   About half, as the table said. The model is wrong about the
   spoon in half of its answers, and each one reads like a fact.

3. {'sink': 0.25, 'drawer': 0.75}
   Counter({'drawer': 716, 'sink': 284})
   After "in the" the text now has sink once and drawer three
   times. More training made the false sentence rarer. It cannot
   make it impossible, because the cause is not a lack of text:
   when the place is chosen, "spoon" is outside the window.

4. {'sink': 1.0}
   {'drawer': 1.0}
   With four tokens the model still sees "cup" or "spoon" when it
   chooses, and each has one place in the text. The fork line now
   ends the program:

   IndexError: list index out of range

   No run of four tokens in the training text holds "fork", so
   the row is empty and there is nothing to pick from. Without
   that line, the count is Counter({'drawer': 1000}).

   The toy has two ways to go wrong: with a small window it says
   false things, with a large one it has no answer for anything
   new. A real model never has an empty row. It answers every
   context, which is what makes it useful, and why its answers
   need checking.
```

## quiz
```quiz
q: A language model states, in a clear and sure sentence, a fact that is false. It was not told to lie. How does the way a model writes text explain this?
a: A model gives a chance for each next token from the text before it, and one token is picked by those chances. It produces likely text. A false sentence is made by exactly the same steps as a true one, and no step checks it against the world, so nothing in the output marks it as false.
```

```quiz
q: You explain your project to a language model for an hour, close the conversation, and open a new one. Why does it know nothing of what you said?
a: The model's weights were fixed when training ended, and a conversation changes none of them. Everything it knew of your project was text in its context window. A new conversation starts with a new context, so that text is gone unless something puts it back.
```

```quiz
q: What is a token, and why does a language model need text to be cut into tokens?
a: A token is one piece of text, such as a common word or a part of a longer word, with a number of its own. A model is a formula over numbers, so text has to become numbers first, and its answer is a chance for each token that could come next.
```

```quiz
q: You ask a language model the same question twice, in two new conversations, and get two different answers. Nothing is broken. Why?
a: The model gives chances for the next token, and sampling picks one by chance, weighted by those numbers. A different pick early on changes the text that every later token is chosen from, so two runs can part ways after the first few words.
```

```quiz
q: A language model was trained a year ago. You ask it which options a command has in the version installed on your PC today. What should you expect, and what would make the answer reliable?
a: It will answer from its training text, which may describe an older version, and it will sound just as sure. The answer becomes reliable only when the real facts are in its context, for example the output of the command's own help, and when you check the answer by running it.
```

```quiz
q: A toy model picks each word from only the two words before it. It was trained on "the cup is in the sink" and "the spoon is in the drawer". Why can it write "the spoon is in the sink"?
a: When it chooses the last word, its context is only "in the". The word "spoon" is outside its window, and after "in the" the training text had both "sink" and "drawer". What is outside the context window does not exist for a model, so it cannot keep the two sentences apart.
```

## mistakes
- Taking a fluent answer for a checked one. Fluency is what a model is trained for, so a wrong answer reads as well as a right one. Ask how the claim can be checked, and run the check.
- Thinking the model looks facts up somewhere. It has no store of facts beside the weights and the context. If the fact matters, put the source into the context: the file, the error text, the help output.
- Expecting it to remember yesterday. Nothing you type changes the weights. What must be known in every conversation has to be written in a file that is read again each time.
- Asking the model whether its own answer is right, and stopping there. The second answer is made the same way as the first. A test, a compiler or your own reading is a check; a second opinion from the same model is not.
- Believing that more training removes false statements. It makes them rarer. The mechanism still produces the likeliest text where the model knows nothing.

## recap
- A language model turns text into tokens, gives a chance for every possible next token, and sampling picks one. Writing is that step, repeated.
- It produces likely text, not checked text, so it can state false things in the same sure form as true ones.
- Its weights are fixed after training. All it knows of you and your project is what is in its context window right now.
- It only writes text. To act on files it needs a program around it, and its work needs checks that do not come from the model.

## next
Next: Claude Code, the program that puts a model in a loop with your files and your shell, one session from start to finish.
