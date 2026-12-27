---
layout: single
title: "Hugbot5000, Part 5: Eyes, Ears and the Map"
permalink: /posts/2026/12/hugbot5000-part-5/
header:
  og_image: hugbot/og/hugbot5000-part-5.png
excerpt: "A Kinect and two time-of-flight sensors can stop the robot. A stereo camera fills a 5 cm voxel map. Microphone boards and a sound classifier listen. Only the first of those reaches the wheels, and the first map came out 257 m tall."
tags:
  - Hardware
  - Perception
  - Audio
  - Hugbot5000
---

[Part 4](/posts/2026/12/hugbot5000-part-4/) laid out the two computers. This part is the sensors plugged into them, sorted by what their output is allowed to do.

Three lanes
======

![Three sensor lanes. Brake: Kinect v2 depth on the Pi at 5 Hz plus two time-of-flight whiskers, to the perception service's hazards and cost map on the local MQTT broker at port 1884, to the obstacle bridge sending OBSTACLE_DISTANCE and braking on stale input, to the Pixhawk 6X proximity input, the only lane that reaches the wheels. Map: the stereo camera on the Jetson at 2560 by 720 and 30 frames per second, to a recorder keeping 3 frames per second while armed, 25,975 frames and 9.32 GB, to a 5 cm voxel map rebuilt every 30 minutes using receiver height only, to a trail graph built from recorded drives with taught routes for replay. Sound: ESP32 microphone boards near 48 kHz and four Kinect microphones at 16 kHz, to shared-memory rings captured on the Pi and mirrored to the Jetson over Ethernet, to bearings and YAMNet tags above 25 dB contrast, to advisory MQTT topics; nothing drives on sound and audio is deleted by 24 hours.](/images/hugbot/p05-three-lanes-light.svg){: .only-light}
![Three sensor lanes. Brake: Kinect v2 depth on the Pi at 5 Hz plus two time-of-flight whiskers, to the perception service's hazards and cost map on the local MQTT broker at port 1884, to the obstacle bridge sending OBSTACLE_DISTANCE and braking on stale input, to the Pixhawk 6X proximity input, the only lane that reaches the wheels. Map: the stereo camera on the Jetson at 2560 by 720 and 30 frames per second, to a recorder keeping 3 frames per second while armed, 25,975 frames and 9.32 GB, to a 5 cm voxel map rebuilt every 30 minutes using receiver height only, to a trail graph built from recorded drives with taught routes for replay. Sound: ESP32 microphone boards near 48 kHz and four Kinect microphones at 16 kHz, to shared-memory rings captured on the Pi and mirrored to the Jetson over Ethernet, to bearings and YAMNet tags above 25 dB contrast, to advisory MQTT topics; nothing drives on sound and audio is deleted by 24 hours.](/images/hugbot/p05-three-lanes-dark.svg){: .only-dark}

The brake lane
======

The Kinect v2 is on the Pi. The perception service takes its depth image at 5 Hz and publishes a hazard verdict and a cost map. Two MaixSense A010 time-of-flight sensors cover the sides. The obstacle bridge merges both into the `OBSTACLE_DISTANCE` message ArduPilot's proximity avoidance reads.

This is the only sensor lane that changes what the wheels do. The Kinect's depth stream loses packets on the Pi's USB, a few to a few dozen at a time by its own log, and when the bridge's input goes stale it brakes. On a parked robot the health log shows the brake engaging and clearing in turn.

The map lane
======

The stereo camera is on the Jetson. While the robot is armed, a recorder keeps three frame pairs a second. The count stood at 25,975 pairs and 9.32 GB.

Every 30 minutes a job folds new recordings into a voxel map with 5 cm cells, then releases the frames it has accounted for. A second job builds a graph of the trails the robot has driven.

The first voxel map is still on disk with a note beside it saying it's superseded. It took its heights from the flight controller's filtered altitude, the one that leans on the barometer. Over 78,309 frames it spans 257.3 m of height on ground with about 10 m of relief. It was frozen on August 14.

The map that replaced it takes height from the RTK receiver alone. It spans 14.1 m. When the robot comes back over the same cell the heights agree within 0.25 m in the typical case, and within 3.54 m for nine revisits in ten.

I tested the map as a predictor of obstacles: stay away from cells the map says are occupied. I checked it against 80,051 positions the robot had driven through with an RTK fix. The map marks 73.8% of them as obstacle, and 83.2% of the ones it covers. The robot was standing in every one of those cells. On its own track the lowest voxel of a column sits 3.62 m below the antenna at the 75th percentile, which lifts real ground into the collision band. The prior stays a shadow input.

The sound lane
======

ESP32 boards carry microphones, and the Kinect has four microphones of its own at 16 kHz. The Pi captures all of them into rings in shared memory. The Jetson mirrors the rings over Ethernet and does the listening.

The ESP boards run on their own clocks. The capture service measures each board's true sample rate against the Pi's clock and prints it:

```
esp_tap: board 0 sample rate 47912.36 Hz (-1825.9 ppm, 41 blocks, resid 3.788 ms)
esp_tap: board 1 sample rate 47977.74 Hz (-463.8 ppm, 41 blocks, resid 0.946 ms)
```

Board 0 is 1826 parts per million slow. Over one second that is 88 samples. A bearing between two boards depends on arrival times a fraction of a sample apart, so the bearing service withholds its answer until a board's rate has been measured:

```
esp_doa_stream: board hw:5 usb=1-2.5.5:1.0 sample rate unverified (warming up / gap) -- withholding bearing
```

Bearings come from microphone pairs 38 mm apart, between 300 Hz and 4 kHz. The same service on the Kinect's four microphones had accepted 3,766 bearings and rejected 296,609.

YAMNet, a general sound classifier, runs on the Jetson GPU. It publishes a tag only when the sound stands at least 25 dB above the background. Its counters read 670 published and 300,818 suppressed. This is one window it held back, at 18.5 dB of contrast:

```
"dbfs": -66.0, "gain_db": 46.0, "contrast_db": 18.5,
"tags": [{"n": "Vehicle horn, car horn, honking", "s": -1.423}, {"n": "Buzzer", "s": -1.64}, ...
```

A detector on the Pi listens for three kinds of signal the other devices in the fleet can play: chirps between 500 and 2100 Hz, tone bursts between 1800 and 5000 Hz, and ranging chirps between 6 and 20 kHz.

One more node compares the direction of a steady sound with the gyro. If the sound appears to rotate while the robot is still, the heading is drifting, and it raises an alert at 0.05 degrees a second.

Nothing in the sound lane commands motion. A timer deletes recorded audio at 24 hours.

Where the camera has been
======

A third use of the cameras is place recognition: a DINOv3 embedding of each frame, stored with the position it was taken at, so a new frame can be matched to a place. That belongs with the memory in Part 8.

Next: [Part 6, the ants and how they're judged](/posts/2026/12/hugbot5000-part-6/).
