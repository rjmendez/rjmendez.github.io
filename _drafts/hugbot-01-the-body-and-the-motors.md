---
layout: single
title: "Hugbot5000, Part 1: The Body and the Motors"
permalink: /posts/2026/12/hugbot5000-part-1/
header:
  og_image: hugbot/og/hugbot5000-part-1.png
excerpt: "A 70 kg skid-steer rover: a 34 by 21 inch frame, four motors, two RoboClaw 2x60A controllers and a Pixhawk 6X. The wheels have no encoders wired, the controllers rewrote their own voltage limit at every power-up, and one register never answers."
tags:
  - Hardware
  - Robotics
  - Hugbot5000
---

Hugbot5000 is a cargo and follow robot. It weighs about 70 kg, steers by driving its left and right wheels at different speeds, and carries a flight controller, two computers and an RTK receiver. This series goes through it one system at a time: what each part is, what it's used for, and what I found when I used it.

This part is the frame and the drive.

The frame
======

I measured it with a tape. The frame is 34 in long and 21 in wide. The top deck sits 20 in above the ground and the motors 12 in. Two GNSS antennas stand on opposite corners, front-right and back-left, 24.5 in above the ground and 36.5 in apart. Each is 3 in from its corner.

![Plan view and side view of the robot at 10 pixels per inch. Plan: a 34 by 21 inch frame with the front to the right, a front-right antenna and a back-left antenna each 3 inches from its corner, and a line between them marked 36.5 inches, 0.927 m. The position fix refers to the front-right antenna. Side: ground, motors at 12 inches, top deck at 20 inches, both antennas at 24.5 inches.](/images/hugbot/p01-frame-geometry-light.svg){: .only-light}
![Plan view and side view of the robot at 10 pixels per inch. Plan: a 34 by 21 inch frame with the front to the right, a front-right antenna and a back-left antenna each 3 inches from its corner, and a line between them marked 36.5 inches, 0.927 m. The position fix refers to the front-right antenna. Side: ground, motors at 12 inches, top deck at 20 inches, both antennas at 24.5 inches.](/images/hugbot/p01-frame-geometry-dark.svg){: .only-dark}

I didn't record which way each 3 in offset runs. The drawing puts each antenna at the one spot inside the frame where 3 in from the corner and 36.5 in apart both hold: 3.0 in in from the side rail and 0.4 in from the end rail.

The drive chain
======

Four wheelchair-type motors drive the four wheels. Two Basicmicro RoboClaw 2x60A controllers power them, two motors each. A Pixhawk 6X running ArduPilot Rover commands the controllers with RC pulses.

![Drive chain: the Pixhawk 6X sends RC pulses, trim 1500 microseconds, from SERVO2 and SERVO4 as ThrottleLeft and SERVO1 and SERVO3 as ThrottleRight to two RoboClaw 2x60A controllers, roboclaw_a and roboclaw_b, firmware v4.4.8, main voltage limits 20.0 to 32.8 V. Each controller drives one left and one right motor; M2 is reversed on a and M1 on b; which controller is front is not established. Both controllers send telemetry over USB serial to the Raspberry Pi 5. The motor encoders are not wired. Footer: 8S LiFePO4 pack, 29.2 V full, no logic battery, no E-stop pin, 120 A max current per channel, PWM-mode register does not reply.](/images/hugbot/p01-drive-chain-light.svg){: .only-light}
![Drive chain: the Pixhawk 6X sends RC pulses, trim 1500 microseconds, from SERVO2 and SERVO4 as ThrottleLeft and SERVO1 and SERVO3 as ThrottleRight to two RoboClaw 2x60A controllers, roboclaw_a and roboclaw_b, firmware v4.4.8, main voltage limits 20.0 to 32.8 V. Each controller drives one left and one right motor; M2 is reversed on a and M1 on b; which controller is front is not established. Both controllers send telemetry over USB serial to the Raspberry Pi 5. The motor encoders are not wired. Footer: 8S LiFePO4 pack, 29.2 V full, no logic battery, no E-stop pin, 120 A max current per channel, PWM-mode register does not reply.](/images/hugbot/p01-drive-chain-dark.svg){: .only-dark}

Each controller drives one left motor and one right motor. Channel M1 is left and M2 is right on both. Which controller sits at the front is not established: the trace that answered it was done on the previous controllers, a pair of 2x45A units, and doesn't carry over.

The two RoboClaws are the same USB device and expose no serial number, so the Pi can't tell them apart by identity. A udev rule pins each one to its physical USB port and names them `roboclaw_a` and `roboclaw_b`. Any re-cabling means regenerating the rule.

The voltage limit that rewrote itself
======

The pack is 8S LiFePO4, 29.2 V at full charge. When I first read the new controllers they reported 27.9 V and 27.7 V on the main input against a configured maximum of 26.4 V, and the status word `0x03040000` carried the main-voltage-high warning.

I wrote a new range of 20.0 to 32.9 V and saved it. After a restart the maximum read back as 30.8 V on one unit and 30.5 V on the other. The fifth byte of that setting is an automatic offset, 2.0 V from the factory. With it set, the controller replaces the saved maximum at every power-up with the pack voltage at boot plus the offset. Booted on a pack at 26.5 V, the maximum came back as 28.5 V, which is below a full charge.

With the offset at 0 the saved value survives a restart. The values are quantised: with the offset at 0, writing 32.9 V reads back 32.8 V, so the profile files say 32.8.

Direction, and a save with no answer
======

Bit 5 of the encoder-mode byte reverses a motor. I set it with the wheels off the ground, one channel at a time, until all four turned the same way: M2 on `roboclaw_a`, M1 on `roboclaw_b`.

Saving to flash is command 94. Over USB the controller never acknowledges it. The unit restarts at once, the serial port comes back under the same name within 3 seconds, and the status word reads `0x23073000` for about 20 seconds before settling at `0x03000000`. I don't know what the extra bits mean.

Command 149, the PWM mode, gets no reply on this firmware. I tried both units ten times each with the port held exclusively. Commands 116 and 118 are silent too. Every other setting register answers.

No encoders
======

The encoders are not wired to these controllers. ArduPilot sends a pulse width and nothing measures what the wheels did with it. The Pi reads each controller's motor currents, pack voltage and status word 20 times a second and logs them, and that is all the drive reports. The logger says so in its own startup line:

```
[telem] shard rows: row_schema 2, encoders=none, enc_dead='acm1:m1'
```

Software written for the old wiring still runs. On the Jetson, a bridge that turns wheel ticks into odometry for the mapping stack has been waiting more than two days:

```
[WARN] [odom_bridge]: ODOM_SOURCE=encoder but NO /wheel_ticks in 181058s
```

So there is no wheel odometry and no dead reckoning from the wheels. The robot's position comes from GNSS and inertial sensors only, and when GNSS degrades nothing on the ground side covers for it.

The controllers have no logic battery and their E-stop input is unused. The current limit is 120 A per channel.

Next: [Part 2, where it is and which way it faces](/posts/2026/12/hugbot5000-part-2/).
