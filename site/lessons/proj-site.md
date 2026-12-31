---
id: proj-site
title: The site project and its licence
part: programming
order: 1400
minutes: 30
needs: [proj-bookshelf]
---
## idea
A README tells a visitor what a project is and how to run it. It leaves one question open: may I use this? The problem: you put a project where others can read it, and most people guess that public means free to take. The law says the opposite.

```term copyright
the rule of law that a work belongs to its maker from the moment it is made. Nobody else may copy it, change it or pass it on without the maker's leave. In almost every country this needs no form, no sign and no payment.
```

So a project with no licence can be read and may not be used. Being able to copy a file and being allowed to are two different things.

```term licence
a text in which the holder of a copyright gives leave to everyone who gets a copy, and names the conditions.
```

The text lives in a file named `LICENSE`, in the project's top folder, where people and programs look for it. Do not write the text yourself. Use a known one, whole. People have read the known text once and know what it allows. Programs recognise it. Words of your own leave questions that only a court could answer, so careful people stay away.

```term MIT License
a short, widely used licence. It lets anyone use, copy, change, share and sell the work, on one condition: its notice stays in every copy.
```

Its text has three parts. The first gives the leave: "Permission is hereby granted". The second sets the condition: "The above copyright notice and this permission notice shall be included in all copies". The third promises nothing: the work comes "AS IS", and its maker is not to blame if it breaks. The year and the name on the copyright line are yours. Every other word stays.

Known licences come in two families. Those like MIT ask only that the notice stays. The others add a second condition: whoever passes on a changed version must pass it on under the same licence, with its source. Choose by what others should be allowed to do with their changes.

This PC shows how it works in practice. Every package records its licence, `xbps-query -p license NAME` prints it, and the texts are in `/usr/share/licenses`.

## example
Ask Void about the terminal you are typing in, foot:

```bash
xbps-query -p license foot
ls /usr/share/licenses/foot
wc -l < /usr/share/licenses/foot/LICENSE
```

```output
MIT
LICENSE
21
```

`-p license` prints one property of a package. The answer is the short standard name of a known text, and the text is on your disk, 21 lines long. Its third line is the copyright line of foot's maker; the last 17 lines are the three parts.

Now test the claim that a known text is used whole. foot, grim and slurp come from different makers. Hash the last 17 lines of each one's licence. Predict what you see.

```bash
for p in foot grim slurp; do
    tail -n 17 /usr/share/licenses/$p/LICENSE | sha256sum
done
```

```output
f9c4c77baa3828004ee54b8a4f2db2e88ed44a6237a493965bf551fac0fcb62d  -
f9c4c77baa3828004ee54b8a4f2db2e88ed44a6237a493965bf551fac0fcb62d  -
f9c4c77baa3828004ee54b8a4f2db2e88ed44a6237a493965bf551fac0fcb62d  -
```

Three equal hashes: the same bytes, down to each line end. Only the copyright lines above them differ. That is what "known" means. Whoever has read these 17 lines once has read the licence of every project that uses them.

Now the case that surprises. Change one word, as someone might who wants to allow a little less: "sell" becomes "lend".

```bash
tail -n 17 /usr/share/licenses/foot/LICENSE |
    sed 's/and\/or sell/and\/or lend/' | sha256sum
```

```output
4b4af0137acf1fefc8d81e37806bd9976e78641fd6c663b80a5858496bab7df9  -
```

One word, and the text is no longer the known one. No program recognises it, and no person can rely on what they know about the original: they would have to read every word again and judge what the change means. A licence with a private change is a licence of your own.

## deeper
The one condition is what makes the leave travel:

```picture
 you                   a visitor               the visitor's friend
 hold the copyright    has a copy              has a copy of the copy

 site + LICENSE  --->  may use, change,  --->  has the same leave,
                       share and sell;         given by you, and
                       must keep the           knows it only because
                       notice; is              the notice came along
                       promised nothing
```

The leave goes from you to each person who holds a copy. The friend never met you. The notice in their copy is the only way they can know what they may do, which is why the licence insists on it.

You have just seen that condition kept. foot's maker gave the leave, Void made a package, and the package put the notice on your disk beside the program. Some long licences are used without any change at all, so Void keeps one copy of each as a plain file in `/usr/share/licenses`. An MIT text differs from project to project in its copyright line, so each package carries its own file.

Four things follow from the rule that the holder gives leave.

- You are not bound by your own licence. You hold the copyright, so you may use the work as you like and give later versions another licence.
- A version once given stays given. The MIT text names no end date and has no clause for taking the leave back. Every commit is a whole snapshot, as the captures project showed, so each clone made while the `LICENSE` was there still holds it.
- The licence covers your work only. A picture, a font or a script made by someone else keeps its maker's licence, and that licence decides whether you may pass it on. The htmx file in `~/code/web` is such a file. The seal is yours.
- The third part protects you. You give the work away for nothing, so you promise nothing about it.

Where this lesson ends: it gives the general shape and is not legal advice. The laws of countries differ in detail, and work you do for an employer usually belongs to the employer.

## exercise
Build a one-page site as a project of its own, with what the last two projects taught, and give it a licence.

1. Make `~/code/projects/site` with `git init -q`. Write the test first, `test_site.py`: it reads `index.html` from its own folder, claims that the page has a `<title>`, finds every name in a `src="..."` or `href="..."` with `re.findall`, and claims for each that the file exists. Watch it fail.
2. Write `index.html`: the frame of a page, a link to `style.css`, a header with the seal and an `h1`, and a list of what you built so far. Write a short `style.css`. Copy the seal with `cp ~/code/web/seal.svg .`. Run the test after each file, and commit when it passes.
3. Write a `README.md` that answers the five questions. The page is opened in a browser, which is no command that ends, so say it in a sentence. Copy `check.sh` from the bookshelf project, run it, and commit both.
4. The licence. Predict first: after you change the copyright line, will the hash of the last 17 lines equal foot's? Copy the text with `cp /usr/share/licenses/foot/LICENSE LICENSE`. In Neovim go to line 3 with `3G`, replace it with `cc`, and type `Copyright (c)`, the year and your name. Check with `head -n 3 LICENSE` and the hash. Add a line about the licence to the README and commit both files.
5. Which lines of `LICENSE` start the three parts? Find them with `grep -n`.
6. Predict, then try. Take the licence away: `rm LICENSE`, then `git commit -am "take the licence away"`. What does `git log --oneline -- LICENSE` print? Is the text gone from the repository? May someone who cloned the project yesterday still use the page?
7. Put it back with `git revert --no-edit HEAD`, and say in your own words what a stranger may do with your site, what they must keep, and what you did not promise.

```hint
(here / name).exists() says whether a file is there, with here
set to Path(__file__).parent. assert takes a message after a
comma. One findall for src and one for href, joined with +, is
enough. For step 5, each part starts at the beginning of a line:
"Permission", "The above" and "THE SOFTWARE". For step 6: what
does a commit hold, and what does a clone copy?
```

```answer
1. test_site.py:

   import re
   from pathlib import Path

   here = Path(__file__).parent
   page = (here / "index.html").read_text()

   assert "<title>" in page, "the page has no title"
   names = re.findall(r'src="([^"]*)"', page)
   names += re.findall(r'href="([^"]*)"', page)
   for name in names:
       assert (here / name).exists(), name + " is missing"
   print("ok,", len(names), "files named")

   It fails with FileNotFoundError until index.html exists, then
   with AssertionError: seal.svg is missing, and at the end it
   prints: ok, 2 files named

2. index.html:

   <!doctype html>
   <html lang="en">
   <head>
     <meta charset="utf-8">
     <title>What I built</title>
     <link rel="stylesheet" href="style.css">
   </head>
   <body>
     <header>
       <img src="seal.svg" alt="My green seal" width="64" height="64">
       <h1>What I built</h1>
     </header>
     <main>
       <ul>
         <li>captures counts screenshots by month.</li>
         <li>bookshelf adds up the pages of a list of books.</li>
       </ul>
     </main>
   </body>
   </html>

   style.css:

   body { max-width: 40rem; margin: 2rem auto; }
   h1 { color: #478061; }

3. README.md, with the line that step 4 adds at its end:

   # site

   One page that lists the small projects I built.

   Needs: a browser. The test needs Python 3.

   Run: open index.html in the browser.

   Tests:

       python3 test_site.py

   Licence: MIT. The full text is in LICENSE.

   cp ../bookshelf/check.sh .
   ./check.sh prints: ok, 2 files named
                      the README is true

4. Yes. The copyright line is line 3, and the hash covers lines
   5 to 21, which you did not touch.

   head -n 3 LICENSE:
   MIT License

   Copyright (c) 2026 you

   tail -n 17 LICENSE | sha256sum prints the hash of the example,
   f9c4c77b... and so on.

5. grep -n -e "^Permission" -e "^The above" -e "^THE SOFTWARE" \
       LICENSE
   Lines 5, 12 and 15: the leave, the condition, no promise.

6. Two lines, with your own codes:

   1dbf79d take the licence away
   e73d8ae let others use the site under the MIT licence

   The file is gone from the folder and from the newest commit.
   The older commit still holds it, whole: git switch --detach
   to it and ls shows LICENSE. Yesterday's clone has that commit,
   with the leave in it, and nothing in the text ends that leave.
   Taking the file away changes what you offer from now on.

7. A stranger may use, copy, change, share and sell the page.
   They must keep the copyright line and the leave in every copy.
   You promised nothing: if the page is wrong or breaks, that is
   not your debt.
```

## quiz
```quiz
q: A project sits in a public repository with no licence file. A stranger wants to copy one of its functions into a program of their own. May they, and why?
a: No. Copyright gives the work to its maker from the moment it is made, and without a licence nobody else has leave to copy, change or pass it on. Public means it can be read; it does not mean it may be used.
```

```quiz
q: Someone takes the text of a known licence and changes one word to allow a little less. What have they lost?
a: Everything the known text gave them. Programs no longer recognise it, and people can no longer rely on what they know about the original: every reader has to study the whole text again and judge the change. It is now a private licence.
```

```quiz
q: The MIT License sets one condition: the copyright notice and the permission stay in every copy. What does that condition achieve for a person who gets a copy from a copy?
a: It is how they learn what they may do. The leave comes from the maker, whom they never met, and the notice in their copy is the only thing that tells them the leave exists and what it covers.
```

```quiz
q: A maker publishes a project under the MIT License for a year, then deletes the licence file in a new commit. Can people who cloned it before still use that older version?
a: Yes. The leave was given with the copies they hold, the text has no end date and no clause for taking it back, and the older commits still contain the file. The maker has only changed what is offered from then on.
```

```quiz
q: Your project is under the MIT License and contains a font that someone else made. Does your licence let visitors copy the font?
a: No. A licence covers only the work of the one who gives it. The font keeps its maker's licence, and that licence decides whether you may pass it on at all. Keep its licence with it, or leave the font out.
```

```quiz
q: On Void, `xbps-query -p license foot` prints `MIT`, and the file `/usr/share/licenses/foot/LICENSE` is on the disk. Which condition of that licence does the file fulfil?
a: The notice must be included in every copy of the software. The package is a copy, so it carries the maker's copyright line and permission text and puts them on the disk beside the program.
```

## mistakes
- Leaving out the licence because the project is small. Then nobody may copy even one line of it. Add a `LICENSE` to anything you want others to use.
- Writing a licence in your own words, or editing a known one. Nobody can tell what it allows, so careful people do not touch the work. Copy a known text whole and change only the copyright line.
- Thinking your licence covers everything in the folder. Somebody else's picture, font or script keeps its own licence. Keep that licence with the file, or leave the file out.
- Removing the notice from a copy of someone's MIT work. The notice is the one condition, and without it your copy has no leave. Keep the file.
- Deleting the `LICENSE` to take the leave back. The older commits and every clone still hold it. Decide before you publish.

## recap
- Copyright is yours from the moment you make a thing, and without a licence nobody else may copy, change or share it.
- A licence is the holder's leave with its conditions, in a file named `LICENSE`; use a known text whole and change only the copyright line.
- The MIT License has three parts: the leave, the one condition that the notice stays in every copy, and no promise.
- The notice travels with each copy, which is how a person far down the line knows what they may do.
- A licence covers your own work only, and a version once given stays given.

## next
Next: the habit tracker and its `.gitignore`, the list of files that must never reach a commit.
