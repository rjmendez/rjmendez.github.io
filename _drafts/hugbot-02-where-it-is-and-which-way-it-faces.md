---
layout: single
title: "Hugbot5000, Part 2: Where It Is and Which Way It Faces"
permalink: /posts/2026/12/hugbot5000-part-2/
header:
  og_image: hugbot/og/hugbot5000-part-2.png
excerpt: "One UM982 receiver with two antennas gives the robot its position and its heading. The offset between the antennas was written down for the wrong reason and turned out right. The compass beside the motors lost its vote after the filter pointed 150 degrees off the direction of travel."
tags:
  - Hardware
  - GNSS
  - Robotics
  - Hugbot5000
---

[Part 1](/posts/2026/12/hugbot5000-part-1/) ended with a robot that can't count its own wheel turns. Everything it knows about where it is comes from one receiver: a Unicore UM982 with two antennas, wired to the Pixhawk 6X as its first GPS.

Position
======

The UM982 reports the position of one antenna, the primary. For months my notes said the primary was the back-left one. A drive settled it. When the robot turns, an antenna away from the turn centre swings sideways, and the size of the swing against the yaw rate gives the distance. The fit put the reported position 0.28 m ahead of the turn centre, between 0.275 and 0.294 m. The antenna ahead of the turn centre is the front-right one.

Heading
======

A dual-antenna receiver measures the vector from one antenna to the other and reports its compass bearing. My antennas sit on a diagonal, so that bearing is not the direction the robot faces:

![Plan view of the frame with a gold arrow from the back-left antenna to the front-right antenna and a dashed line for vehicle forward; the angle between them is 24.3 degrees. Panels: the December tape gives 36.5 inches, 0.927 m, between antennas; the flight controller's GPS1_MB_OFS is X +0.813 m, Y +0.394 m, Z 0, which is 0.903 m at 25.9 degrees, from a July measurement of 32 by 15.5 inches; the two differ by 2.4 cm in length and 1.5 degrees in angle.](/images/hugbot/p02-antenna-baseline-light.svg){: .only-light}
![Plan view of the frame with a gold arrow from the back-left antenna to the front-right antenna and a dashed line for vehicle forward; the angle between them is 24.3 degrees. Panels: the December tape gives 36.5 inches, 0.927 m, between antennas; the flight controller's GPS1_MB_OFS is X +0.813 m, Y +0.394 m, Z 0, which is 0.903 m at 25.9 degrees, from a July measurement of 32 by 15.5 inches; the two differ by 2.4 cm in length and 1.5 degrees in angle.](/images/hugbot/p02-antenna-baseline-dark.svg){: .only-dark}

ArduPilot handles this on the flight controller. With `GPS1_MB_TYPE` set to 1 it takes a body-frame offset between the antennas, `GPS1_MB_OFS`, and subtracts that vector's angle from the reported bearing. It also checks that the length of the offset is close to the baseline length the receiver reports, and rejects the heading if they differ by more than about 20%.

The first offset I worked out assumed the antennas stood on the deck corners and gave a baseline of 1.274 m. They're mounted inboard. That number was 41% over the real baseline and would have failed the length check. The value on the controller now is +0.813 m forward and +0.394 m right, from a tape measurement of 32 in by 15.5 in. My newer tape number, 36.5 in between antennas, is 2.4 cm longer.

The sign has a history. I wrote the offset as the position of the secondary antenna seen from the primary, with the primary at the back-left. ArduPilot's parameter text defines it the other way round: the primary seen from the secondary. Both of my assumptions were wrong, and they cancel. The primary is the front-right antenna, so the primary seen from the secondary is forward and right, and both components are positive. On the drive that found the primary, GPS yaw matched the direction of travel.

The compass
======

The flight controller also has a magnetometer in the GPS module. It shares a frame with four motors and two 60 A controllers.

![Yaw sources for the EKF on the Pixhawk 6X. The UM982 with two antennas supplies GPS yaw, needs both antennas and open sky, and gives no yaw at all without a baseline solution. The compass in the GPS module was the fallback and has been removed: EK3_SRC1_YAW went from 3 to 2 and COMPASS_USE2 and COMPASS_USE3 from 1 to 0. An AK8963 on the Pi's I2C bus answers with its ID byte only and never reached the flight controller. Note: on one drive the filter's yaw differed from GPS yaw by more than 40 degrees in about 10% of rows, and for ten seconds sat about 150 degrees off the direction of travel while GPS yaw matched it.](/images/hugbot/p02-yaw-sources-light.svg){: .only-light}
![Yaw sources for the EKF on the Pixhawk 6X. The UM982 with two antennas supplies GPS yaw, needs both antennas and open sky, and gives no yaw at all without a baseline solution. The compass in the GPS module was the fallback and has been removed: EK3_SRC1_YAW went from 3 to 2 and COMPASS_USE2 and COMPASS_USE3 from 1 to 0. An AK8963 on the Pi's I2C bus answers with its ID byte only and never reached the flight controller. Note: on one drive the filter's yaw differed from GPS yaw by more than 40 degrees in about 10% of rows, and for ten seconds sat about 150 degrees off the direction of travel while GPS yaw matched it.](/images/hugbot/p02-yaw-sources-dark.svg){: .only-dark}

Until December 27 the filter took yaw from the GPS and fell back to the compass. On a drive that morning the filter's yaw differed from GPS yaw by more than 40 degrees in about 10% of the logged rows. For one ten-second stretch it sat about 150 degrees off the direction the robot was moving, while GPS yaw agreed with the motion.

I took the compass out. `EK3_SRC1_YAW` went from 3 to 2, which is GPS yaw only, and the two remaining compasses were switched off. The cost showed up straight after the restart: the receiver had fix type 4 and no baseline solution, so the robot had no heading at all. With one yaw source, the robot faces a known direction when both antennas see enough sky and at no other time.

There's a second magnetometer, an AK8963 on the Pi's I2C bus next to an MPU-class inertial sensor. Both answer with their identity bytes and nothing else: no field, no acceleration, no rate. A read succeeds 0 times in 40 after 0, 3 or 10 bus transactions and 39 times in 40 after 40 of them, which is what a board with a starved supply does. A service on the Pi still polls the inertial sensor ten times a second.

Height
======

The flight controller reports two altitudes. One comes from the receiver. The other is the filter's, which leans on the barometer and is re-referenced every time the controller boots. On a stationary robot the two disagreed by 116 m. Anything that builds a map uses the receiver's height, and Part 5 shows what the other one did to a map.

What a status line says
======

The teach-and-repeat service on the Pi prints the state it sees every 30 seconds. This is the robot parked indoors:

```
mode=HOLD armed=False rc_live=False fix=3 sigma=6.28 recording=False points=0
```

Fix 3 is a plain 3D fix, 4 is RTK float and 5 is RTK fixed in that service's numbering. Sigma is the position uncertainty in metres. To get from 6.28 m to centimetres the receiver needs corrections from a base station.

Next: [Part 3, corrections and the base](/posts/2026/12/hugbot5000-part-3/).
