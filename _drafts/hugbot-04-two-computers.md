---
layout: single
title: "Hugbot5000, Part 4: Two Computers"
permalink: /posts/2026/12/hugbot5000-part-4/
header:
  og_image: hugbot/og/hugbot5000-part-4.png
excerpt: "A Raspberry Pi 5 sits next to the flight controller and owns everything that can stop the robot. A Jetson Orin Nano owns the camera, the maps and the GPU. They run two separate message brokers on purpose."
tags:
  - Hardware
  - Linux
  - Robotics
  - Hugbot5000
---

[Part 3](/posts/2026/12/hugbot5000-part-3/) followed the corrections from the base to the receiver. They passed through a Raspberry Pi on the way. This part is that Pi and the Jetson beside it: what each one runs, and which of them is allowed to matter to the wheels.

I read all of it off the running machines: the unit list, each unit's command line, and a few lines of each journal.

Who talks to whom
======

![Block diagram of the robot's computers. The Pixhawk 6X runs ArduPilot Rover with EKF3, has the UM982 on a serial port, the RC receiver, and servo outputs to the RoboClaws. It connects by USB, carrying MAVLink both ways, to the Raspberry Pi 5, which runs mavp2p with one serial port and six UDP ports, a mosquitto broker on port 1884 as the brake bus, an AX8850 accelerator on PCIe, the Kinect v2, two time-of-flight whiskers, ESP32 microphone boards, both RoboClaws read-only, the mLRS receiver, an e-paper face, and 60-second telemetry shards. The Pi connects by Ethernet to the Jetson Orin Nano, which has the stereo camera at 2560 by 720, a telemetry-only mosquitto broker, YAMNet on the GPU, the voxel map and trail graph, a NEO-M8P receiver, Qdrant, Ollama and the memory stack, and ROS 2 bridges. Radio links come in from outside: the RC transmitter to the flight controller, mLRS and Wi-Fi to the Pi, and Wi-Fi to the Jetson.](/images/hugbot/p04-who-talks-light.svg){: .only-light}
![Block diagram of the robot's computers. The Pixhawk 6X runs ArduPilot Rover with EKF3, has the UM982 on a serial port, the RC receiver, and servo outputs to the RoboClaws. It connects by USB, carrying MAVLink both ways, to the Raspberry Pi 5, which runs mavp2p with one serial port and six UDP ports, a mosquitto broker on port 1884 as the brake bus, an AX8850 accelerator on PCIe, the Kinect v2, two time-of-flight whiskers, ESP32 microphone boards, both RoboClaws read-only, the mLRS receiver, an e-paper face, and 60-second telemetry shards. The Pi connects by Ethernet to the Jetson Orin Nano, which has the stereo camera at 2560 by 720, a telemetry-only mosquitto broker, YAMNet on the GPU, the voxel map and trail graph, a NEO-M8P receiver, Qdrant, Ollama and the memory stack, and ROS 2 bridges. Radio links come in from outside: the RC transmitter to the flight controller, mLRS and Wi-Fi to the Pi, and Wi-Fi to the Jetson.](/images/hugbot/p04-who-talks-dark.svg){: .only-dark}

The Pi
======

The Pi 5 is the computer next to the flight controller. The Pixhawk 6X plugs into it by USB, and one program, mavp2p, owns that serial port at 115200 baud. Everything else that wants MAVLink gets a UDP port from mavp2p, one client to a port: the pose bridge on one, the sound player on another, teach-and-repeat on a third. Six ports in all.

There's an Ethernet path between the flight controller and the Pi too. I wired it in July with the signal pairs only, after a ground loop through that cable browned the Pi out. The router that's running uses the USB port.

The Pi runs a mosquitto broker on port 1884. Its unit file calls it the authoritative hazard brake hop. These services put things on it or act on what's there:

- The pose bridge turns the flight controller's position into a `fused_pose` topic.
- The perception service reads the Kinect v2's depth image five times a second and publishes hazards and a cost map.
- The whisker service reads two MaixSense A010 time-of-flight sensors, one on each side.
- The obstacle bridge turns hazards and whisker ranges into `OBSTACLE_DISTANCE` messages for the flight controller.
- The telemetry logger samples the flight controller and both RoboClaws 20 times a second and writes a file every 60 seconds. A timer uploads the files.
- The energy daemon watches the pack voltage. Its startup line says `mode=WARN-ONLY (default, no actuation) pack_cutoff=20.5V`.
- The teach-and-repeat service records a route while I drive and replays it in GUIDED mode. It runs as a dry run unless started with `--engage`, and caps speed at 0.6 m/s.
- An e-paper face, 2.7 inches, shows nine feeds and has four keys. Its unit file says it has no arm, mode or motion authority.

The Pi also has an accelerator: an Axera AX8850 board on the PCIe port, which the kernel lists as `Axera Semiconductor Co., Ltd Device 0650`. A timer checks that it still answers and re-initialises it when it doesn't. It can run YOLO11, Depth-Anything-v2 and DINOv3. The perception service is started with `--no-detect`, so the object detector isn't running.

The Pi has no clock battery. A timer writes a time marker to disk for that reason.

The Jetson
======

The Jetson is an Orin Nano developer kit. It has the stereo camera, a GPU, and most of the disk: 233 GB, 76% used.

One process owns the camera and puts 2560 by 720 frames into a ring in shared memory at 29.9 frames a second. Everything else reads the ring: three RTSP streams, a recorder, a web console with a calibration panel. Its log line reads `897 frames, 29.9 fps, 0 drops`.

The Jetson runs its own mosquitto broker. Its description is `Telemetry-plane MQTT broker (NOT the robot brake bus)`.

Why two brokers
======

A brake has to work when everything else is busy. The Pi's broker carries hazards, and the obstacle bridge on the same machine delivers them over a USB cable. No Wi-Fi, no Ethernet and no second computer is in that path. The Jetson's services subscribe to the Pi's broker for the robot's state. The brake path has no need of them.

The obstacle bridge treats silence as a hazard. When its inputs go stale it sends the flight controller an obstacle of its own making:

```
[obstacle_fc_bridge] SYNTH BRAKE engaged: stale
```

Arming changes what runs
======

Several services watch the flight controller's armed flag. The recorder on the Jetson records only while armed. The phone logger on the Pi skips messages while disarmed. A reranker model on the Jetson's GPU is stopped while armed.

One gate starts a ROS 2 container on the Pi when the robot arms and stops it 30 seconds after it disarms. The container's command is `sleep infinity`. The ROS 2 nodes that do run are on the Jetson: a wheel-tick bridge and the odometry bridge from Part 1, which is still waiting for ticks.

What's switched off
======

On the Pi the follow-me service, the wheel-encoder reader, the wheel-distance feed to the flight controller and a GPS bridge are installed and disabled. On the Jetson the deploy check fails because one inertial-sensor service is stuck in `activating`, and its automatic stereo calibration reports the same line each run:

```
[autocal] pairs=577880 drift=None -> solve=False (no-live-calibration)
```

Next: [Part 5, eyes, ears and the map](/posts/2026/12/hugbot5000-part-5/).
