// Worked example (2026-11-02): a real how-to built from the Yealink BH71 quick start guide.
// Copy this file, replace the content, keep the structure: In short → steps → gap/inferred → controls.
#import sys.inputs.templates + "/guide.typ": *
#show: guide.with(
  title: "Use one headset with your laptop and your phone",
  product: "Yealink BH71 / BH71 Pro",
  source-url: "https://support.yealink.com/search-result?keyword=BH71",
  source-title: "the Yealink BH71 / BH71 Pro Quick Start Guide (file Yealink-BH71-User-Manual.pdf)",
  generator: "Claude",
  date: "2026-11-02",
  kind: "how-to",
  extra-sources: (
    ("Yealink: Connect BH71 to Mobile", "https://support.yealink.com/docs/bh71/x/ff8a167a9b964b99adf675090dfb8bb8"),
    ("Yealink: Connect BH71 to PC", "https://support.yealink.com/docs/bh71/x/50b34f02be7145e0b15969354d599131"),
    ("Yealink: Reconnect BH71", "https://support.yealink.com/docs/bh71-lite/x/a8fc9935e4eb419ead14c65a0c3ae356"),
  ),
)

*In short:* the BH71 stays connected to two devices at the same time (Bluetooth
"multipoint"). Yealink documents *no button for moving audio* from one device to the
other. Audio goes to whichever device is playing or on a call. You choose the device by
what you start, and on the laptop by its sound settings.

= 1. Connect both devices (one time)

The headset holds up to *two* connections at once. The BT51A dongle that comes with the BH71 Pro counts as one of them.
#cite-src[Quick Start Guide §5 note; Yealink "Connect to Mobile"]

+ *Laptop, BH71 Pro:* plug the BT51A dongle into the laptop and turn the headset on.
  The dongle comes paired already. The headset says _"PC connected"_ and the dongle LED
  goes solid blue. #cite-src[QSG §5 "Pair with PC"]
  - *Laptop, BH71 without a dongle:* put the headset in pairing mode (step 2), then
    choose *Yealink BH71* in the laptop's Bluetooth settings. #cite-src[Yealink "Connect to PC"]
+ *Pairing mode:* slide the power switch and hold it for *3 seconds*. The LED flashes
  red and blue and the headset says _"Pairing mode"_. #cite-src[QSG §5]
+ *Phone:* while the headset is in pairing mode, turn on Bluetooth on the phone and tap
  *Yealink BH71*. The headset says _"Mobile one connected"_. #cite-src[QSG §5]

#note[From then on, sliding the switch to the Bluetooth (on) position reconnects to the
devices you used most recently. You don't need to pair again. An iPhone and an Android
phone together also counts as a valid pair. #cite-src[Yealink "Reconnect"; "Connect to Mobile" FAQ]]

= 2. Send audio to the device you want

#gap[The Quick Start Guide and Yealink's BH71 support articles (checked 2026-11-02)
don't say how the headset chooses between two connected devices, or whether a button
switches between them. Section 2 is Claude's explanation of how multipoint Bluetooth
headsets usually behave. Check it on your own headset.]

#inferred[
  - *Media (music, video):* audio comes from the device that *starts playing*. To move
    it, pause on one device and press play on the other. Many headsets keep the first
    stream and ignore a second one that starts while the first is still playing.
  - *Calls:* a call takes over the headset on whichever device it rings on. Use the
    call button below to answer or reject it.
  - *To make sure a device stays silent,* disconnect it: turn Bluetooth off on the
    phone, or unplug the BT51A dongle from the laptop. The headset then has only one
    device.
]

== On the laptop: choose the headset as the output

The headset only takes laptop audio when the laptop sends audio to it. If sound comes
from the laptop speakers, set the output in the system sound settings:
- *Windows:* the speaker icon in the taskbar → choose the Yealink / BT51A device.
- *macOS:* Control Centre → Sound → choose the headset.
- *Linux (GNOME/KDE):* Sound settings → Output → choose the headset.
- Teams, Zoom and other softphones have *their own* speaker and microphone setting.
  Choose the headset there as well.

#cite-src[general OS behaviour, not from the manual]

= 3. Call buttons
#cite-src[QSG §7 "Call Control"]

#controls(
  [Press the call button once while it rings], [Answer],
  [Press the call button once during a call], [Hang up],
  [Press the call button twice while it rings], [Reject],
  [Press the call button once while idle], [Open Microsoft Teams (Teams variant)],
  [Hold the call button 2 s while idle], [Cortana (needs Microsoft support)],
  [Mute button], [Mute or unmute the microphone],
  [Turn the volume ring], [Volume up or down],
)

#tip[*Yealink USB Connect* (PC) and the *Yealink Connect* app manage the headset and
install firmware. Yealink's release notes don't list a setting for choosing between
devices, but if one is added later, it will be in these apps.
#link("https://www.yealink.com/product/yuc")[yealink.com/product/yuc]]
