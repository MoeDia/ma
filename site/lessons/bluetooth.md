---
id: bluetooth
title: Bluetooth with bluetui
part: system
order: 400
minutes: 20
needs: [sound-pipewire]
---
## idea
A cable solves two problems without anyone noticing. It carries the sound, and it settles which headphones belong to which PC: the ones at the other end. Radio does the first and not the second. Every Bluetooth device within some ten metres hears every other, your neighbour's included. So before any sound flows, two devices must agree that they belong together, and be able to prove it to each other later.

```term pair
introduce two devices once. They agree on a secret key over the radio, and each stores it. From then on each can prove to the other who it is.
```

```term connect
start using a paired device now. Both sides check the stored key, and no question is asked. A paired device can be connected and disconnected any number of times.
```

```term pairing mode
a state a device stays in for a minute or two, in which it announces itself and accepts a new key. Its manual says how to start it; often a long press on a button.
```

On this PC three parts work together. `bluetoothd` is a system service that talks to the radio; it is started when the PC starts, and runs as root. Your user is in the group `bluetooth`, which is allowed to give it orders, so nothing here needs `sudo`. And bluetui is the screen: `Super+Shift+B` opens it in a pop-up, and the same key, `q` or `Super+Shift+Q` closes it.

bluetui shows three boxes: the adapter (this PC's radio), the paired devices, and the new devices found by a scan. The foot of the window lists the keys for the box you are in.

```keys
Tab              the next box
j, k             down and up inside a box
s                start or stop scanning for new devices
Space or Enter   on a new device: pair. On a paired one: connect, disconnect
t                trust: the device may connect by itself from now on
u                unpair: this PC forgets the key
e                give the device another name
o                in the adapter box: the radio on or off
```

To add headphones: put them in pairing mode, press `s`, wait until they show under new devices, move to them and press `Space`. If a six-digit number appears, compare it with the one the device shows and confirm. They move to the paired box; if they have not connected by themselves, press `Space` on them there.

Once connected, Bluetooth headphones are a sink like any other. They show in `wpctl status` and in wiremix, and the last lesson's tools choose them.

## example
Look at the three parts from a terminal. No Bluetooth device is needed.

```bash
ps -C bluetoothd -o pid,user,comm
id -nG
bluetoothctl show | rg 'Powered|Discoverable:|Pairable|Audio S|Handsfree'
```

```output
  PID USER     COMMAND
  749 root     bluetoothd
you wheel audio video input bluetooth _pipewire _seatd socklog
    Powered: yes
    Discoverable: no
    Pairable: no
    UUID: Handsfree Audio Gateway   (0000111f-0000-1000-8000-00805f9b34fb)
    UUID: Audio Sink                (0000110b-0000-1000-8000-00805f9b34fb)
    UUID: Audio Source              (0000110a-0000-1000-8000-00805f9b34fb)
    UUID: Handsfree                 (0000111e-0000-1000-8000-00805f9b34fb)
```

`ps -C` picks a process by its name: the service runs, as root. `id -nG` lists your groups, and `bluetooth` is among them. `bluetoothctl show` asks the service about the radio. It is powered. It is not discoverable: this PC finds other devices and does not announce itself to them. The `UUID` lines name jobs the radio can do, and two kinds matter for headphones: plain audio, and "handsfree", the kind made for calls.

Now open the screen itself:

```keys
Super+Shift+B     bluetui opens in the middle of the screen
Tab               the next box is the chosen one
s                 scanning starts; devices in pairing mode appear
s                 scanning stops
q                 bluetui closes
```

A scan may list things you do not own: a neighbour's television, a passing phone. Anything in range that is announcing itself is shown.

And the case that surprises. Where is the secret key of a paired device kept?

```bash
ls -ld /var/lib/bluetooth
```

```output
drwx------ - root 19 Dec 12:59 /var/lib/bluetooth
```

In a folder that only root may enter; the date is yours. You may order `bluetoothd` to pair and connect, but you cannot read the keys it holds. A program that could copy a key could pretend to be this PC towards your headphones.

## deeper
What crosses the air, and what does not:

```picture
 pairing (once, device in pairing mode)

   PC                                          headphones
    | ---- "I want to pair" -----------------------> |
    | <--- numbers exchanged; each side works out -> |
    |      the same key, which is never sent         |
    |  [six digits shown on both, if both can show]  |
  key stored                                   key stored
  /var/lib/bluetooth                           inside the device

 connecting (every time)

    | ---- "prove you hold our key" ---------------> |
    | <--- proof, in both directions --------------> |
    | ==== sound, scrambled with the key ==========> |
```

The key itself never travels: both sides compute it from numbers they exchange, so a listener learns nothing useful. What a listener could do is stand in the middle during that first exchange and pair with each side separately. The six digits exist to rule that out: they are worked out from the exchange, and they match only if no one is in between. Headphones have no screen, so with them this check is skipped. That is why pairing mode is short and needs a button on the device: the protection is that you are standing next to it.

The two stored keys explain the commands. Connecting is a proof with keys both sides already hold, so it asks nothing. Unpairing deletes the key on this PC only. The headphones still hold theirs, try it at the next connection, and are refused; put them into pairing mode to start again. Trust is a permission, not a key: it lets the device start the connection, so headphones you switch on connect by themselves.

One device offers several services, the `UUID` lines of the example. For sound there are two, and they differ sharply. The music service carries good stereo sound in one direction, to the ears. The handsfree service carries sound both ways, for calls, in much poorer quality, because the same narrow radio link must now hold a microphone too. A headset uses one or the other, never both. On this PC WirePlumber switches by itself: when a program opens the headset's microphone, the headset drops to the call service, and a few seconds after the program lets go it returns to music. So if music suddenly sounds flat, look for a program that is listening. The configuration tab of wiremix shows which service a device is in.

Groups and permission bits, which you know from files, guard this whole road: root owns the keys, the group `bluetooth` may give orders, and everyone else may do neither.

## exercise
Use Bluetooth headphones or a speaker if you have one. If you have none, write the answers down; every step can be reasoned out.

1. Predict first: after the headphones connect, what new line appears in `wpctl status`, and does sound move to them by itself?
2. Pair and connect them with bluetui, and make them the place sound goes.
3. Press `t` on them, switch them off and on again. What happens, and what would have happened without `t`?
4. Change one thing: press `u` on them in bluetui. Then switch the headphones on as usual, without pairing mode. Predict what happens, and say why.

```hint
Connected headphones are one more sink, and the sound lesson showed two ways to make a sink the default. For step 4, count the keys: who still holds one?
```

```answer
1. A new sink with the headphones' name appears under Sinks. Whether
   sound moves there depends on the default sink: look for the * in
   wpctl status.

2. Put the headphones in pairing mode. Super+Shift+B, Tab to the new
   devices, s to scan. Move to the headphones with j or k and press
   Space; confirm a number with Enter if one is shown. They move to
   the paired devices; Space on them there connects, if they have
   not done so by themselves. q closes bluetui.
   Then wpctl status and wpctl set-default with the sink's number,
   or Super+M, the output tab, and d on the headphones.

3. They connect by themselves when they come on, because a trusted
   device may start the connection. Without t they would wait until
   you connect them from bluetui with Space.

4. Nothing connects. The PC deleted its copy of the key, the
   headphones still offer theirs, and the PC cannot check it, so it
   refuses. They no longer appear among the paired devices. Put them
   in pairing mode and pair again: a new key is made on both sides.
```

## quiz
```quiz
q: With Bluetooth, what is the difference between pairing a device and connecting it, in terms of what each side stores?
a: Pairing happens once: the two devices agree on a secret key and each stores it. Connecting happens every time you use the device: both prove they hold that stored key, and nothing new is agreed. That is why connecting asks no question.
```

```quiz
q: You unpair Bluetooth headphones on the PC. Next day you switch them on and they do not connect, though nothing on the headphones changed. Why, and what must you do?
a: Unpairing deleted the PC's copy of the shared key. The headphones still hold theirs, but the PC can no longer check it and refuses. Put the headphones in pairing mode and pair again, which makes a new key on both sides.
```

```quiz
q: During Bluetooth pairing two devices sometimes show the same six-digit number and ask you to confirm it. What is the number for?
a: It is worked out from the exchange that makes the key, and it is equal on both sides only if they talked to each other directly. If a third device had placed itself between them, the numbers would differ. Devices with no screen skip this check.
```

```quiz
q: Music in a Bluetooth headset sounds good, then turns flat and dull the moment a call program starts, and recovers afterwards. What happened?
a: A headset has a music service, one-way and of good quality, and a call service, two-way and poor. Using its microphone forces the call service. On this PC the switch is made automatically when a program opens the microphone, and back again a few seconds after it lets go.
```

```quiz
q: On this PC you can pair and connect Bluetooth devices without sudo, yet you cannot list /var/lib/bluetooth. Explain both from users and groups.
a: The service bluetoothd runs as root and keeps the keys in a folder only root may enter. Your user is in the group bluetooth, which the service accepts orders from. So you may ask it to act, but you cannot read the secrets it acts with.
```

```quiz
q: In bluetui on this PC, which key starts a scan, and which keys open and close bluetui itself?
a: `s` starts and stops scanning. Super+Shift+B opens bluetui, and the same key, q or Super+Shift+Q closes it.
```

## mistakes
- Scanning while the headphones are merely switched on. Only a device in pairing mode announces itself to strangers. Start pairing mode first, then press `s`.
- Pairing again each time. A paired device only needs connecting, and a trusted one connects by itself. Pairing twice only replaces the key.
- Headphones connected, but sound still comes from the speakers. They are a new sink, not yet the default. Use `wpctl set-default`, or `d` in wiremix.
- Confirming a six-digit number without looking at the device. The number is the only check that you are pairing with the thing in your hand. Compare first.
- Unpairing on the PC to "reset" a device and then waiting for it to connect. Its half of the key is now useless. Pair again from pairing mode.

## recap
- Radio reaches everyone nearby, so two devices first agree on a secret key (pairing) and later prove they hold it (connecting).
- The key is never sent; this PC keeps its copy where only root can read it, and unpairing deletes that copy alone.
- `bluetoothd` does the work as root, the group `bluetooth` lets you order it, and bluetui (`Super+Shift+B`) is the screen.
- Connected headphones are a sink in PipeWire; a headset is in music mode or in call mode, never both.

## next
Next: music. One program plays in the background with no window, another is only its remote control, and you learn why they are two.
