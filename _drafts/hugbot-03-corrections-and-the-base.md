---
layout: single
title: "Hugbot5000, Part 3: Corrections and the Base"
permalink: /posts/2026/12/hugbot5000-part-3/
header:
  og_image: hugbot/og/hugbot5000-part-3.png
excerpt: "The UM982 needs a base station's RTCM stream to reach centimetres. It gets one over an mLRS radio at 57600 baud, about 770 bytes a second. The Pi's own log shows 26 hours of it, and the minute it stopped."
tags:
  - Hardware
  - GNSS
  - Radio
  - Hugbot5000
---

[Part 2](/posts/2026/12/hugbot5000-part-2/) ended on a status line with a position uncertainty of 6.28 m. The receiver gets from there to centimetres by comparing its own satellite measurements with those of a second receiver at a known, fixed spot. That second receiver is the base, and its measurements travel to the robot as RTCM messages.

The numbers here come from the relay's own log on the robot and from the notes I wrote into the repository when the link was set up.

The base
======

The base is a Unicore UM980 on a fixed antenna, run by RTKBase. Its full output, with MSM7 observations for every constellation, is 1659 bytes a second. The raw receiver mix before that is 2384.

Two paths, one of them a radio
======

![Corrections path. The base station, a UM980 receiver on a fixed antenna running RTKBase, sends RTCM3 two ways. By radio: an MSM4 message set over an mLRS radio pair with a serial port at 57600 baud, 570 to 890 bytes per second, to the Raspberry Pi 5, which reassembles RTCM frames and sends them as GPS_RTCM_DATA through mavp2p to the Pixhawk 6X and its UM982. By network: RTCM over Wi-Fi at about 20 kbit/s to the Jetson Orin Nano, which feeds a NEO-M8P receiver on its own UART at 230400 baud. A third path, an MQTT relay from the network to the UM982, stopped when Wi-Fi dropped. The UM982 held RTK fixed for about 599 seconds unfed.](/images/hugbot/p03-corrections-path-light.svg){: .only-light}
![Corrections path. The base station, a UM980 receiver on a fixed antenna running RTKBase, sends RTCM3 two ways. By radio: an MSM4 message set over an mLRS radio pair with a serial port at 57600 baud, 570 to 890 bytes per second, to the Raspberry Pi 5, which reassembles RTCM frames and sends them as GPS_RTCM_DATA through mavp2p to the Pixhawk 6X and its UM982. By network: RTCM over Wi-Fi at about 20 kbit/s to the Jetson Orin Nano, which feeds a NEO-M8P receiver on its own UART at 230400 baud. A third path, an MQTT relay from the network to the UM982, stopped when Wi-Fi dropped. The UM982 held RTK fixed for about 599 seconds unfed.](/images/hugbot/p03-corrections-path-dark.svg){: .only-dark}

The first path I built used Wi-Fi. The base published RTCM to an MQTT broker, the Pi subscribed, and a relay wrapped each message in MAVLink `GPS_RTCM_DATA` for the flight controller, which hands it to the UM982. On December 26 the Pi's Wi-Fi dropped and the corrections stopped with it. The UM982 held its RTK fix for about 599 seconds on the last corrections it had, then lost it.

The path in use now is a radio. An mLRS transmitter at the base and a receiver on the robot carry a serial stream. The receiver module shows up on the Pi as a USB serial port at 57600 baud. A script reads it, reassembles the RTCM frames from the byte stream, and sends them to the flight controller the same way the old relay did.

The radio has a budget. In its 19 Hz mode the mLRS serial link carries 1207 bytes a second, in 31 Hz mode 2000, in 50 Hz mode 3200. The full MSM7 stream fits only the faster modes. So the base sends a second, smaller set for the radio: MSM4 messages, a more compact encoding of the observations. The rule I wrote down is MSM4 over mLRS, MSM7 over Wi-Fi.

What the relay logged
======

The relay prints one line every 30 seconds:

```
rtcm_mavlink_relay: mlrs: 0 B/s, 0 frames, 0 sent to FC, 0 B discarded
```

That one is from the end. I took the 3,449 lines from December 26 at 12:28 to December 27 at 17:16 and averaged them by hour:

![Bar chart of the hourly mean RTCM byte rate read from the mLRS radio, from December 26 at 12:00 to December 27 at 17:00 local time. The rate starts at 890 bytes per second, stays between 720 and 840 through the night, falls to between 570 and 730 on the morning and early afternoon of December 27, and is zero from 15:00 onward. Two shaded bands mark when the robot was armed: late morning on December 27, and 15:00 to 16:30.](/images/hugbot/p03-mlrs-rate-light.svg){: .only-light}
![Bar chart of the hourly mean RTCM byte rate read from the mLRS radio, from December 26 at 12:00 to December 27 at 17:00 local time. The rate starts at 890 bytes per second, stays between 720 and 840 through the night, falls to between 570 and 730 on the morning and early afternoon of December 27, and is zero from 15:00 onward. Two shaded bands mark when the robot was armed: late morning on December 27, and 15:00 to 16:30.](/images/hugbot/p03-mlrs-rate-dark.svg){: .only-dark}

For 26 hours the link delivered between 571 and 890 bytes a second, every 30-second window with complete frames but one.

At 15:00 on December 27 it went to zero. One window in that hour had a frame. None in the next two hours did. The robot was armed from 14:59 to 16:29, so the corrections stopped within a minute of the start of that afternoon's drive and stayed off for all of it. I have the log lines and not the cause. Part 7 covers what the robot did with no corrections.

A healthy link is not a fix
======

Corrections are necessary and they aren't enough. On December 26, thirteen minutes after the radio path came up, the UM982 lost its fix again with corrections arriving normally. The count of satellites it was using fell from 18 to 6 in about three seconds. That is the sky being blocked. No radio repairs it.

The second receiver
======

The Jetson has a receiver of its own, a u-blox NEO-M8P on a UART at 230400 baud, fed from the base over the network:

```
[rtcm] 1602 reads, 20.2 kbit/s, rover_rx 0 B
```

The feed is 20 kbit/s going in and zero bytes coming back. Its pulse-per-second line is meant to discipline the Jetson's clock, and the service watching that line prints `no pulse for 5s` every five seconds.

The Pi's clock check reports the result. The Jetson is at stratum 2, taking time from the network, and the check marks it degraded. The same check measures the base's clock 11.5 ms away from the Pi's, over its 10 ms warning line. The Pi's own time comes from a GPS receiver's serial messages, good to tens of milliseconds, because its pulse input shows no pulses either:

```
#- GPS      0   4   377    23    +18ms[  +18ms] +/-  200ms
#? PPS      0   4     0     -     +0ns[   +0ns] +/-    0ns
```

Next: [Part 4, the two computers](/posts/2026/12/hugbot5000-part-4/).
