---
id: firefox-extensions-privacy
title: Few extensions, few leaks
part: system
order: 350
minutes: 22
needs: [firefox-search-tabs]
---
## idea
A web page is not one file from one place. Firefox asks the site for the page, and the page then tells Firefox to fetch more: pictures, programs and small frames, often from other sites. Each of those sites learns that you opened this page. A site that sits unseen inside thousands of pages can follow you from one to the next.

```term request
one question Firefox sends to a site: "give me this file". Loading a page is many requests, and each one tells its site where you are.
```

```term tracker
a part of a page, loaded from another site, whose job is to record who opened the page.
```

Firefox alone cannot tell a wanted request from an unwanted one. Small added programs can.

```term extension
a program added to the browser. It runs inside Firefox and may see and change the pages you open, as far as its permissions go.
```

```term permission
one thing an extension is allowed to do. Firefox lists them for each extension, and the extension can do nothing outside the list.
```

This PC installs two. **uBlock Origin** looks at every request before it leaves and drops those that match its lists of ads and trackers. **Proton Pass** keeps your passwords and types them into login pages. Both need the widest permission there is: "Access your data for all websites". The blocker must see every request to judge it, and the password keeper must read every page to find the login boxes. With that permission an extension can read and change everything you see: your mail, your bank. The power that lets one extension protect you would let another steal. So the rule of this lesson: few extensions, each one from a maker you trust.

Firefox here is not set up by clicking through its settings. It is set up by a file, `/etc/firefox/policies/policies.json`, which Firefox reads at every start.

```term policy
a rule for Firefox written in a file by whoever runs the PC. Firefox follows it over your own clicks, and lists the rules it found at about:policies.
```

The rules install the two extensions and forbid removing them. They switch off Firefox's own password store, so passwords live in one place. Telemetry and studies are off. Tracking protection is set to strict. Pages load over HTTPS only. New tabs are blank, sponsored suggestions are off, and Firefox's own updater is off, because Firefox is updated with the rest of Void.

One more thing is particular to this PC. Firefox's toolbar shows only the tabs, back, forward and the address. The buttons of the extensions are hidden, so you reach them through the page `about:addons`.

## example
Read the rules, first as the file they are. `rg` shows the lines that hold one of three words:

```bash
cd /etc/firefox/policies
ls -l policies.json
rg -n 'Telemetry|HttpsOnly|PasswordManager' policies.json
```

```output
.rw-r--r-- 5.2k root 19 Dec 19:14 policies.json
27:    "DisableTelemetry": true,
34:    "PasswordManagerEnabled": false,
70:    "HttpsOnlyMode": "enabled",
```

The date is yours. The permission bits say the rest: root may write the file, everyone may read it. You can look, Firefox can look, and no page and no program of yours can change the rules.

Now the same rules as Firefox understood them:

```keys
Ctrl+T                   a new tab
about:policies, Enter    the page of active rules
```

It lists each rule under Policy Name with its value beside it, in the order of the file. A rule that Firefox could not apply would stand under Errors at the left.

Last, the case that surprises: what uBlock Origin may do is written inside its own file. An extension is a zip archive, and the list of permissions is one small file in it. The folder holds one `.xpi` file for each extension, and the glob `uBlock0@*.xpi` fits the blocker's. `-O` makes `bsdtar` print the small file to the terminal, and `jq` picks one entry out of it.

```bash
cd ~/.config/mozilla/firefox/*/extensions
bsdtar -xOf uBlock0@*.xpi manifest.json | jq .permissions
```

```output
[
  "alarms",
  "dns",
  "menus",
  "privacy",
  "publicSuffix",
  "storage",
  "tabs",
  "unlimitedStorage",
  "webNavigation",
  "webRequest",
  "webRequestBlocking",
  "<all_urls>"
]
```

Two lines carry the weight. `<all_urls>` is "all websites". `webRequestBlocking` is the right to stop a request before it is sent. Nothing on a web page can grant more than this list: Firefox enforces it.

## deeper
Where the blocker stands when a page loads:

```picture
 you press Enter
      |
      v
 Firefox --- request: the page ------------------------> the site
      |   <-- the page: text, and a list of more to fetch --
      |
      |-- request: picture from the same site ---------> the site
      |-- request: program from an ad site ----X  dropped by uBlock
      |-- request: tracker in a hidden frame --X  dropped by Firefox
      v
 the page is drawn from what arrived
```

Every request passes two filters in a row. Firefox's own tracking protection works from a list that Firefox keeps. uBlock Origin works from larger lists that it fetches and renews by itself. A dropped request is never sent, so the other site learns nothing, and the page loads less and often faster.

This explains why blocking sometimes breaks a page. The page's own program may wait for an answer that never comes: a video player that first asks an ad site, a login box that lives in a frame from another site. The cure is to trust that one site. In `about:addons`, the three dots beside uBlock Origin open Preferences; under Trusted sites you add the site's name on a line of its own and press Apply changes. On that site uBlock then lets everything through.

It also shows the limits. The lists name known ad and tracker sites; a new one passes until a list learns of it. Nothing here hides you from the site you visit: it sees your request, and whatever you type into it. And HTTPS, which the rules demand, protects the road between Firefox and the site, not what the site does with what it gets. A later lesson opens that up.

The permissions tie back to an idea you know from files. A file has bits that say who may read and write it; the kernel checks them, not the program. An extension has a list that says which pages and requests it may touch; Firefox checks it, not the extension. In both cases the question to ask is the same: who is allowed to see what, and who enforces it?

One more consequence of the policy file: both extensions update themselves, without asking. You trust not one version of a program but its maker, for as long as it is installed.

## exercise
1. Predict first: in `about:addons`, can you remove uBlock Origin or switch it off? Then look: `Ctrl+T`, `about:addons`, `Enter`, then Extensions at the left.
2. Open uBlock Origin there with a click on its name, and read the part named Permissions and data. Which line matches `<all_urls>` from the example?
3. Predict, then try: a site does not work and you add its name to uBlock's Trusted sites. What changes on that site, and what on all others? Add `voidlinux.org`, press Apply changes, then delete the line again and apply.
4. Without opening Firefox's settings: will Firefox offer to save a password you type? Find the rule that decides, with `rg` in the policy file.

```hint
The menu behind the three dots of an extension shows what you may do with it. For step 4, search the file for the word Password.
```

```answer
1. No. The three dots show "Can't Be Removed" where Remove would be,
   and there is no switch to turn the extension off. The policy file
   installs both extensions by force.

2. Required: "Access your data for all websites", "Read and modify
   privacy settings", "Access browser tabs", "Access browser activity
   during navigation". The first line is <all_urls>.

3. On voidlinux.org uBlock stops filtering: every request of that
   site's pages goes out. Everywhere else nothing changes. The list is
   one site per line, so deleting the line and pressing Apply changes
   puts the blocking back. Firefox's own tracking protection is a
   second filter and stays on throughout.

4. cd /etc/firefox/policies
   rg -n Password policies.json

   34:    "PasswordManagerEnabled": false,

   No: Firefox's own password store is off. (The line above it in the
   file, "OfferToSaveLogins": false, says the same for the question
   Firefox would ask.) Proton Pass keeps the passwords.
```

## quiz
```quiz
q: An ad blocker for Firefox asks for the permission "Access your data for all websites". Why can it not do its job with less, and what does that tell you about installing extensions?
a: It must look at every request of every page to decide which to drop, so it needs to see all sites. The same permission lets any extension read and change every page, bank and mail included. So install few extensions, and only from makers you trust.
```

```quiz
q: A page you open in Firefox loads a picture and a small program from two other sites. What do those two sites learn, and at what moment can a blocking extension prevent it?
a: Each learns that your browser asked for its file from that page, so it knows you were there. The extension sees each request before it is sent; a request it drops never leaves the PC, and that site learns nothing.
```

```quiz
q: On this PC you try to change /etc/firefox/policies/policies.json with your editor and it refuses to save. Why, and when would a change made with sudo take effect?
a: The file belongs to root and others may only read it, so that no program running as you can loosen Firefox's rules. Firefox reads the file when it starts, so a change counts from the next start.
```

```quiz
q: With a blocking extension on, a video on one site stays blank while the rest of the page works. What is the likely cause, and what do you try?
a: The player waits for an answer from a site whose requests are blocked. Add that one site to the blocker's trusted sites, reload, and take it off the list again if nothing changed.
```

```quiz
q: Firefox on this PC blocks trackers and loads pages over HTTPS only. Name two things that still learn what you do on a site.
a: The site itself sees every request and everything you type into it. And any tracker that is on no list yet passes the filters. Blocking shortens the list of watchers; it does not empty it.
```

```quiz
q: Which file holds the rules Firefox follows on this PC, and which address shows them inside Firefox?
a: /etc/firefox/policies/policies.json, read at every start. about:policies lists the rules Firefox found, with any it could not apply under Errors.
```

## mistakes
- Adding many extensions to try them. Each one that may access all websites sees every page you open, for as long as it is installed, and updates itself. Keep only what you use.
- Looking for the extensions button or a shield in the toolbar. On this PC the toolbar holds only tabs, back, forward and the address. `about:addons` reaches every extension.
- Leaving a site in uBlock's Trusted sites after a test. Its trackers load again from then on. Delete the line unless the site needs it.
- Looking for Firefox's own update button. It is off by a rule, so that one program is not updated behind the system's back. Firefox is renewed with the rest of Void, in the lesson on updates.
- Reading "blocked" as "invisible". The site you visit still sees you, and a password typed into the wrong site is not protected by any blocker.

## recap
- A page is many requests to many sites, and each request tells its site that you were there.
- An extension may do only what its permissions list, and "all websites" means it sees everything, so few extensions means few programs that see everything.
- uBlock Origin drops listed requests before they leave; Proton Pass keeps the passwords; neither can be removed here.
- Firefox's rules are a root-owned file, `/etc/firefox/policies/policies.json`, read at every start and shown at `about:policies`.
- When a page breaks, trust that one site in uBlock, reload, and undo it afterwards.

## next
Next: Reader View and fullscreen, which strip a long page down to its text, and how Firefox decides what the text is.
