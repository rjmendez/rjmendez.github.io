---
layout: single
title: "Hugbot5000, Part 7: Other Bodies"
permalink: /posts/2026/12/hugbot5000-part-7/
header:
  og_image: hugbot/og/hugbot5000-part-7.png
excerpt: "A phone on the robot, a phone in my pocket, two RTK receivers in my hand and two microphone arrays. Each one is measured against the robot's antenna, and the robot is measured against them. Sent toward the carried rover, the robot spent 351 of 597 seconds in GUIDED holding still and 13 seconds following."
tags:
  - Hardware
  - GNSS
  - Acoustics
  - Hugbot5000
---

[Part 6](/posts/2026/12/hugbot5000-part-6/) used a phone bolted to the robot as a test subject. The robot shares its message bus with several devices like that. I think of them as other bodies: each has its own idea of where it is, and the robot's RTK antenna is what they get compared against.

![The robot and the other bodies. In the centre, the robot: its UM982 antenna at RTK fixed is the one position the others are measured against, and it is also a moving sound source. The base station sends it RTCM by radio. A phone on the robot, with its own GNSS and fused pose and a known lever arm to the antenna, gets truth from the antenna position plus the lever arm. A carried phone, with its own GNSS and fused pose, is the beacon the follow chain tracks: its fused_pose arrives over fleet MQTT and becomes tagged_target. A carried RTK rover, a GeoPulse with a Quectel LC29H-DR receiver, was the target on December 27: its position went through the pool server to a script on the Pi, which sent GUIDED targets. Two BMA360 arrays hear the robot's motor and wheel noise, produce direction maps of the drive, and have their headings refitted to the RTK track.](/images/hugbot/p07-other-bodies-light.svg){: .only-light}
![The robot and the other bodies. In the centre, the robot: its UM982 antenna at RTK fixed is the one position the others are measured against, and it is also a moving sound source. The base station sends it RTCM by radio. A phone on the robot, with its own GNSS and fused pose and a known lever arm to the antenna, gets truth from the antenna position plus the lever arm. A carried phone, with its own GNSS and fused pose, is the beacon the follow chain tracks: its fused_pose arrives over fleet MQTT and becomes tagged_target. A carried RTK rover, a GeoPulse with a Quectel LC29H-DR receiver, was the target on December 27: its position went through the pool server to a script on the Pi, which sent GUIDED targets. Two BMA360 arrays hear the robot's motor and wheel noise, produce direction maps of the drive, and have their headings refitted to the RTK track.](/images/hugbot/p07-other-bodies-dark.svg){: .only-dark}

Two phones
======

Each phone publishes a fused position to the fleet's MQTT broker as `fused_pose`, with a position uncertainty attached. It also publishes raw GNSS features and a magnetometer stream.

One phone is mounted on the robot. A logger on the Pi subscribes to its topics and writes them to disk. It only listens, and it only records while the robot is armed:

```
phone_logger: counts: {"mag": 147, "fused": 6182, "gnssfeat": 3184} (arm-gated skips: 359841)
```

The second phone goes in my pocket. A recorder for its GNSS features runs on the base station's computer.

The beacon
======

The follow chain starts with that second phone. A service on the Pi subscribes to `fused_pose` from every device, picks out the one phone it is configured to follow, and republishes that position four times a second as the robot's `tagged_target`. Its startup line names its mode:

```
tagged_human_fusion service (BEACON-ONLY, no camera): beacon=dama/+/fused_pose ... -> dama/hugbot5000/tagged_target
```

The design has four states. A camera detection that agrees with the beacon in bearing and appearance gives a fused target. One that agrees in bearing alone is followed on the beacon's authority. With no detection the target is the beacon's position. With a stale beacon the state is lost and the robot does not follow. The object detector is off, so the service lives in the beacon-only state. The rule that survives is the important one: the phone is the identity, and the robot never follows a person the phone doesn't vouch for.

The beacon's uncertainty travels with it. A missing uncertainty stays missing all the way through; it is never replaced with zero, because zero would read as a perfect fix.

The receivers in my hand
======

Two more receivers get carried. One is a handheld RTK surveyor. It marks things: a survey point, a point of interest, a waypoint. Marks travel to the robot over Wi-Fi or over the mLRS link. The contract for it has one hard line. The handheld sends marks and never sends motion, and the person holding the RC transmitter is the supervisor.

The other is a GeoPulse, a consumer RTK rover built on a Quectel LC29H-DR with an internal antenna. Its errors are correlated with the robot's, so it can flag a gross fault and can't serve as truth. It reports its position to a pool server. On December 27 it was the thing the robot was sent toward.

The afternoon of December 27
======

The test was to drive the robot toward the GeoPulse while I carried it. A script on the Pi read the GeoPulse's position from the pool server and sent it to the flight controller as GUIDED position targets. The service built for following, follow-me, is installed and disabled, and took no part.

The robot was armed from 14:59 to 16:29. Part 3 showed what the radio did at 15:00: no corrections reached the robot, and its fix stayed at 3, plain 3D. The target was mostly RTK float, and it reached the script a median 12 seconds late. The numbers below come from the flight controller's dataflash log.

Two programs sent targets
------

The teach-and-repeat service was running in dry run. Dry run suppressed its goto and nothing else. Whenever GUIDED was selected it still sent a position target with zero velocity, 4 to 5 times a second. On this rover a zero-velocity target becomes heading 0, speed 0. A skid-steer given heading 0 pivots to face north.

Those holds overwrote the script's targets between every one of its own. Seconds in GUIDED, by who was commanding:

```
holds only           351 s   median speed 0.00 m/s
script and holds     233 s   median speed 0.18 m/s
script alone          13 s   median speed 0.87 m/s
```

The robot spent 13 seconds of the afternoon doing what the test asked.

The estimator believed the wheels
------

Part 1 said the encoders are not wired. The flight controller's estimator was still fusing wheel-encoder velocity. At one moment GPS speed was 2.17 m/s and the estimator's speed was 0.08 m/s.

Asked for 0.7 m/s, the speed controller reached 100% throttle and the robot ran at about 2.3 m/s. The estimated position drifted up to about 26 m from the GPS position.

The speed-limit command was refused five times, so the position targets ran under the 2.0 m/s default.

What stopped it
------

Proximity avoidance from Part 5 braked it. With something less than 2 m in front, the median commanded speed was 0.00.

The mode changed about 40 times from the transmitter switch, 3 times from the script, and once from a radio failsafe at the end.

A wrong first answer
------

My first analysis of the pivots blamed motor deadband. It had read the gyro bias column as yaw rate. Redone with the right signal, opposite-side outputs of 100 to 124 microseconds turned the robot in 99% of windows.

The robot as a sound source
======

I have two BMA360 microphone arrays set up, the kind from [the other series](/bma360/). Each needs to know its own position and which way it faces before its direction maps mean anything on the ground. The robot is loud, and its position is known to centimetres. Driving it past the arrays gives each array a moving source with an answer key.

The first run produced about 2,870 direction maps per array. Fitting each array's heading to the robot's track moved one by 11.5 degrees and the other by 16.0. I applied both.

The second run was the morning of December 27: twelve minutes, 9,247 maps, RTK fixed for all of it, more than 500 seconds of that moving. A fresh fit came out 1.15 degrees and 0.36 degrees from the applied values. That is the first run's correction holding up on new data.

The same work corrected the arrays' heights. The values I had came from a phone survey and were 4.5 m and 3.7 m too high. One array's position moved 0.70 m east and 2.10 m north, and its heading from 288.9 to 297.0 degrees, after I parked the robot nose-on to it. A ground mark averaged from 15 RTK-fixed readings had a standard deviation of 4 mm.

The array hub's tracker put out 2,310 ghost tracks an hour. Of the samples it published, 0.6% were at the robot.

Next: [Part 8, the memory it keeps](/posts/2026/12/hugbot5000-part-8/).
