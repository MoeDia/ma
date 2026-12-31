---
id: https-and-certificates
title: The padlock: HTTPS and certificates
part: system
order: 468
minutes: 26
needs: [encryption-basics]
---
## idea
You type `voidlinux.org`. DNS gives an address with no proof, and the packets cross routers that belong to strangers. Two things can go wrong. A watcher on the way could read the page, and everything you type into it. And a liar could answer in the site's place, by a wrong address or from a machine in between. Encryption with a shared key would stop the watcher. But you have never met this server: with whom do you share the key, and how do you know it is the right one?

```term TLS
the method that sets up an encrypted and checked connection between two programs. HTTPS is the web's language, HTTP, spoken inside TLS, on port 443.
```

```term certificate
a small file that a server shows to every visitor. It says "this public key belongs to this name", from one date until another, and it carries a signature.
```

```term certificate authority
an organisation whose work is to check that whoever asks for a certificate really controls the name, and then to sign the certificate. The public keys of the authorities come with the system.
```

Here the tools of the last lesson work together. The first exchange is called the handshake, and it goes in four steps:

1. Your program says which name it wants.
2. The server answers with its certificate.
3. Your program checks three things. Was the certificate signed by an authority whose key it holds? Is the name in it the name you asked for? Is today between its two dates?
4. The server proves that it holds the private key that matches the certificate, by signing part of this very handshake. A certificate is public and can be copied by anybody; the private key cannot.

Then both sides make a fresh shared key for this one connection, and everything after that is locked with it.

If a check fails, the program stops and warns. Firefox shows a warning page in place of the site. On this PC Firefox is also set to HTTPS only: it asks before it loads any page without TLS.

The padlock means two things and no more: nobody on the way can read or change what passes, and the other end holds the certificate for the name in the address bar. It does not say that the site is honest. A site made to cheat can have a perfect certificate for its own name, so read the name.

## example
Do the handshake by hand. `openssl s_client` connects to an address and port, does the handshake and reports. `</dev/null` gives it an empty input, so it ends when the handshake is done.

```bash
openssl s_client -connect voidlinux.org:443 -brief </dev/null
```

```output
Connecting to 2606:50c0:8000::153
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_128_GCM_SHA256
Peer certificate: CN=voidlinux.org
Hash used: SHA256
Signature type: rsa_pss_rsae_sha256
Verification: OK
Negotiated TLS1.3 group: X25519MLKEM768
DONE
```

The first line is the address that DNS gave; yours may be of the four-number kind. `Peer certificate` shows the name the certificate is for. `Verification: OK` is the three checks of step 3, all passed. The other lines name the tools you know: `AES` is the symmetric method for the data, `SHA256` the hash, `rsa` the kind of key pair that signed, and the last line the method by which the two sides made their shared key.

Now the case that surprises. Tell openssl to expect another name from the same server. A `\` at the end of a line means that the command goes on in the next line. `2>&1 |` passes everything it prints to `grep`, which keeps the line you want. Predict what that line says.

```bash
openssl s_client -connect voidlinux.org:443 -brief \
  -verify_hostname example.org </dev/null 2>&1 | grep Verif
```

```output
Verification error: hostname mismatch
```

Same server, same certificate, same valid signature, and the check fails: the certificate vouches for `voidlinux.org` and for no other name. This is what catches a wrong DNS answer. A liar's machine can answer at any address, but it cannot show a certificate for the name you typed together with its private key. openssl is a tool for testing: it reports the error and goes on. Firefox and curl stop at this point.

## deeper
The handshake has an order, and `curl -v` prints it. `-s` and `-o /dev/null` keep the page itself off the screen.

```bash
curl -sv -o /dev/null https://voidlinux.org 2>&1 | grep handshake
```

```output
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* TLSv1.3 (IN), TLS handshake, Encrypted Extensions (8):
* TLSv1.3 (IN), TLS handshake, Certificate (11):
* TLSv1.3 (IN), TLS handshake, CERT verify (15):
* TLSv1.3 (IN), TLS handshake, Finished (20):
* TLSv1.3 (OUT), TLS handshake, Finished (20):
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
```

`OUT` is what curl sent and `IN` what came back. The two hellos agree on the methods and make the shared key, so everything from the third line on is already encrypted. `Certificate` is step 2, and `CERT verify` is step 4: the server's signature over the handshake. The last line is a ticket that lets a later connection start faster.

```picture
 /etc/ssl/certs       the public keys of about 110 authorities,
        |             brought by a package and renewed by updates
        | one of them signed
        v
 in-between certificates           sent by the server
        | the last of them signed
        v
 the certificate: voidlinux.org, a public key, two dates
        | the server signs the handshake with the matching private key
        v
 a shared key for this one connection: all the rest is encrypted
```

Trust starts on your own disk, as it did for packages. curl, git and xbps use the list in `/etc/ssl/certs`; Firefox carries its own. Take the list away, with the options `-no-CAfile -no-CApath -no-CAstore`, and the same site fails with `unable to get local issuer certificate`. Nothing is wrong with the site. The PC has nobody left to vouch for it.

What a watcher still sees: the addresses and the port, how much data moves and when, and the name of the site. The name is visible twice: in the DNS question, and in the first hello, which must name the site before any key exists so that the server can pick the right certificate. Hidden are the page you ask for inside the site, what it holds, and what you type.

The shared key is made new for each connection and then thrown away. A watcher who records everything today and gets hold of the server's private key next year still cannot read the recording.

## exercise
Work in `~/try/keys`. In every command that goes over two lines, type the `\` and press Enter, then type the rest.

1. Save what the server sends, and read its certificate. Predict first: is it valid for years, or for months?
   `openssl s_client -connect voidlinux.org:443 </dev/null > site.txt 2>/dev/null`, then `openssl x509 -in site.txt -noout -subject -dates`.
2. The time check. `-attime N` makes openssl check as if the clock stood at second N since 1970. Predict the line for `-attime 0`, then run the first command of the answer.
3. Change one thing and predict again: `-attime 1900000000`, a moment in the year 2030.
4. The name check, with curl. Get the four-number address of the site with `getent ahostsv4 voidlinux.org` and ask for the page by number: `curl https://ADDRESS/`. It is the right machine. Does curl accept it?

```hint
A certificate holds two dates and a name. Second 0 is in 1970, before the first date; 2030 is after the second. And in step 4, what did you ask for: a name, or a number?
```

```answer
1. subject=CN=voidlinux.org
   notBefore=Dec 29 22:48:56 2026 GMT
   notAfter=Mar 29 22:48:55 2027 GMT

   About ninety days; your dates will be later ones. Short lives
   limit the harm of a stolen private key, and the site renews its
   certificate by a program, without anybody's hands.

2. openssl s_client -connect voidlinux.org:443 -brief -attime 0 \
     </dev/null 2>&1 | grep Verif
   Verification error: certificate is not yet valid

   This is what every secure site looks like to a PC whose clock is
   far behind.

3. openssl s_client -connect voidlinux.org:443 -brief \
     -attime 1900000000 </dev/null 2>&1 | grep Verif
   Verification error: certificate has expired

4. curl https://185.199.109.153/
   curl: (60) SSL: no alternative certificate subject name matches
   target IPv4 address '185.199.109.153'

   (One line on the screen, with some lines of advice after it;
   your number may differ.) No.
   The certificate vouches for the name, and you asked for a number.
   curl stops before it sends anything.
```

## quiz
```quiz
q: A browser connects to a site over HTTPS. Which three things does it check in the site's certificate before it shows the page?
a: That the certificate was signed by a certificate authority whose key the browser holds, that the name in it is the name in the address bar, and that today lies between its two dates. The server must also prove that it holds the matching private key.
```

```quiz
q: A wrong DNS answer sends your browser to a liar's machine in place of your bank. The liar has copied the bank's real certificate. Why does the padlock still not appear?
a: A certificate is public, and copying it gives no power. In the handshake the server must sign with the private key that matches the certificate, and the liar does not have it. The check fails and the browser warns.
```

```quiz
q: A PC's clock is years wrong, and every HTTPS site gives a certificate warning. The sites are fine. What is happening?
a: Every certificate is valid only between two dates. To a clock years behind, none is valid yet; to a clock years ahead, all have expired. Set the clock right and the warnings go.
```

```quiz
q: You read a page over HTTPS in a place where somebody else runs the network. What can that person see, and what not?
a: They see that your PC talks to that site: the addresses, the site's name (from the DNS question and the first hello), and how much data moves. They cannot see which page inside the site, what it says, or what you type.
```

```quiz
q: A site shows a padlock. Does that mean the site can be trusted with your money?
a: No. The padlock says the connection is private and the other end holds the certificate for the name shown. A cheat can get a valid certificate for a name of his own, perhaps one that looks like a known name. Read the name.
```

```quiz
q: Where does the chain of trust for an HTTPS connection begin on a PC running Void, and what follows from that for updates?
a: With the list of authorities' public keys on the disk, in `/etc/ssl/certs` (Firefox carries its own list). The list changes as authorities come and go, so the package that holds it must be kept up to date like any other.
```

## mistakes
- Clicking through a certificate warning to get on with it. The warning means one of the checks failed: the other end may not be the site. On a site where you log in or pay, stop. Check the PC's clock with `date`, then try another network.
- Reading the padlock as "this site is safe". It says who is at the other end of the name, not whether they are honest.
- Thinking HTTPS hides which sites you visit. The site's name is visible to the network; only the pages and their contents are hidden.
- Typing a password into a page after Firefox asked whether to load it without HTTPS. Without TLS, everything you type crosses the network as plain packets.
- Fetching a page by its number and reading the error as a broken site. Certificates are for names. Use the name.

## recap
- HTTPS is HTTP inside TLS: the connection is encrypted, and the server proves its name.
- A certificate ties a public key to a name between two dates, and an authority's signature vouches for it.
- The checks are: signed by an authority on this PC's list, the right name, valid today, and proof of the private key.
- The network still sees the site's name, the addresses and the amount of data.
- A certificate warning means a check failed; a padlock means only that they passed.

## next
Next: back to the desktop, where Steam runs as one more plain Void package.
