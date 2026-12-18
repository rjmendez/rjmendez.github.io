---
layout: single
title: "BMA360, Part 10: FlyBrain and the Array"
header:
  og_image: bma/og/bma360-part-10.png
excerpt: "FlyBrain's host-side audio experiments, synthetic results, and integer RTL for compact sound features."
tags:
  - Hardware
  - FPGA
  - Machine Learning
  - BMA360
---

FlyBrain is my project for learning small-model design from insect brains: a host training pipeline, a Rust simulator, a Python reference, and integer RTL for FPGAs. The BMA360's array-audio problem gives the work an application target. This article covers completed host experiments, synthetic-data results, RTL simulation, and standalone FPGA prototype results.

## Why FlyBrain, and why ants

FlyBrain is how I learn small-model design from biology: read how an insect circuit is wired, rebuild the idea in code, and compare the resulting controller with matched controls. The data tools work across fly connectome datasets; the simulation tools build controllers from connectome wiring and evaluate them on tasks such as steering toward a source. The audio work here applies that small-model approach to compact sound features.

## The audio feature code

The completed audio work centers on AntFeatureEncoder v2 and a small classification head. It maps 1,024 samples of one beam (21.3 ms at 48 kHz) to a 64-bit code, then to a class and three scores.

![One ant: a beam goes through a one-pole split at about 477 Hz, per-window sums of the low band, the rest, and zero crossings, a log2 in 1.5 dB steps, and slow noise floors; that gives a 64-bit code with four fields and 8 to 12 hot bits, a head (MB or linear) with int8 weights, and a result register. Below, one code from a 3 kHz tone: band ratio 10 steps, low band 9 steps above its floor, high band capped at 20, 128 zero crossings.](/images/bma/p10-ant-pipeline-light.svg){: .only-light}
![One ant: a beam goes through a one-pole split at about 477 Hz, per-window sums of the low band, the rest, and zero crossings, a log2 in 1.5 dB steps, and slow noise floors; that gives a 64-bit code with four fields and 8 to 12 hot bits, a head (MB or linear) with int8 weights, and a result register. Below, one code from a 3 kHz tone: band ratio 10 steps, low band 9 steps above its floor, high band capped at 20, 128 zero crossings.](/images/bma/p10-ant-pipeline-dark.svg){: .only-dark}

Each step is cheap in fabric:

- **Split.** A one-pole low-pass at about 477 Hz and the residual.
- **Window sums.** The sum of absolute values of each half, and how often the residual changes sign.
- **Log.** The position of the leading one times four, plus the next two bits: about 1.5 dB per step, with no multiplier or divider.
- **Floors.** A noise floor per band that drops to a new minimum immediately and climbs one step every 64 windows (1.37 s).
- **Fields.** The low/high ratio, each band's height above its floor, and the crossing rate. Each field is coded as a "bump" of adjacent hot bits, so nearby values share bits and no bit is stuck on or off. The mushroom-body head reads six random input bits per cell.

The ratio and crossing fields stay stable as the whole signal gets louder. The above-floor fields carry level.

## Synthetic reference output

This is the Python reference encoder's output for a synthetic stream: a quiet coloured-noise background, a 3 kHz tone at two levels 12 dB apart, a 2–7 kHz chirp, and a stack of 150 Hz harmonics representing a drone.

![Three panels against time in 21.3 ms windows. Top: spectrogram of the synthetic test stream. Middle: the 64-bit code for every window, coloured by field. Bottom: the decoded fields. The two tones give the same zero-crossing count of 128 and a band ratio of 10 then 11, while the low band rises from 9 to 16 steps above its floor. The chirp's ratio and crossings climb with its frequency. The drone has a negative ratio with both bands about 20 steps above their floors.](/images/bma/p10-ant-stream-light.svg){: .only-light}
![Three panels against time in 21.3 ms windows. Top: spectrogram of the synthetic test stream. Middle: the 64-bit code for every window, coloured by field. Bottom: the decoded fields. The two tones give the same zero-crossing count of 128 and a band ratio of 10 then 11, while the low band rises from 9 to 16 steps above its floor. The chirp's ratio and crossings climb with its frequency. The drone has a negative ratio with both bands about 20 steps above their floors.](/images/bma/p10-ant-stream-dark.svg){: .only-dark}

What the plot shows:

- **Level.** The tones are 12 dB apart. Their crossings match at 128 per window and the ratio moves one step, from 10 to 11. The low-band height changes from 9 to 16 steps above its floor.
- **Chirp.** The sweep appears as a ramp in both the ratio and the crossing count.
- **Drone.** More energy falls below 477 Hz than above it, so its ratio goes negative.

When the sound stops, every field drops back to background within a window or two.

The RTL matches the Python reference bit for bit in simulation, on every output and on the cycle each code appears. Test benches cover random full-scale input, DC at the most negative value, alternating full scale, tiny signals and a sine, with random gaps between samples. Four deliberate breakages in the encoder, slot and evaluation made the tests fail. Yosys reports 1,312 cells for the encoder and 2,033 cells plus four M10K blocks for the encoder with the mushroom-body core. These are RTL synthesis results.

## Offline analysis of array-audio clips

For a host-side check, I ran the Python feature reference over three processed array-audio clips from Part 9. The single-channel clips are high-passed, boosted, lossy recordings with BirdNET labels; the plot shows the resulting feature values.

![Three clips side by side, each with a spectrogram, the band ratio from three Python feature references that split the signal at about 1.9 kHz, 955 Hz and 477 Hz, and the high band above its floor. In the Carolina Wren the high-band trace rises with the song between 1.7 and 3 seconds; in the Hairy Woodpecker and White-throated Sparrow it peaks once per call. The three traces agree on the high band and differ in the ratio by a fixed offset.](/images/bma/p10-ant-real-light.svg){: .only-light}
![Three clips side by side, each with a spectrogram, the band ratio from three Python feature references that split the signal at about 1.9 kHz, 955 Hz and 477 Hz, and the high band above its floor. In the Carolina Wren the high-band trace rises with the song between 1.7 and 3 seconds; in the Hairy Woodpecker and White-throated Sparrow it peaks once per call. The three traces agree on the high band and differ in the ratio by a fixed offset.](/images/bma/p10-ant-real-dark.svg){: .only-dark}

- **High band above floor.** The three traces rise and fall with each call.
- **Band ratio.** It sits at a different level for each split and stays flat between calls. The sparrow's calls move it a few steps; the woodpecker's move it less.

## The mushroom-body head

The first classification head I tried copies the insect mushroom body (MB). Each code fans out to a few hundred Kenyon cells, each wired to six random input bits. A k-winners-take-all stage keeps the 16 strongest cells, and an int8 readout scores three classes.

![Mushroom-body core: 64 input bits feed 256 Kenyon cells with fan-in 6, a k-winners-take-all keeps 16, an int8 readout gives 3 class scores, and argmax picks one.](/images/bma/p10-mb-model-light.svg){: .only-light}
![Mushroom-body core: 64 input bits feed 256 Kenyon cells with fan-in 6, a k-winners-take-all keeps 16, an int8 readout gives 3 class scores, and argmax picks one.](/images/bma/p10-mb-model-dark.svg){: .only-dark}

One inference takes 1,803 clocks, whatever the input. Training runs on the host. Exported weights, a SHA-256 sidecar, and golden vectors feed the Python tests and RTL testbench.

![Host training data feeds a trainer and reference; exported weights and golden vectors feed the Python tests and FPGA testbench.](/images/bma/p10-flow-light.svg){: .only-light}
![Host training data feeds a trainer and reference; exported weights and golden vectors feed the Python tests and FPGA testbench.](/images/bma/p10-flow-dark.svg){: .only-dark}

## Standalone FPGA prototypes

The BMA is the target application; these two tests used separate FPGA prototypes. On the iCE40 HX1K, RTL simulation matched 2,762 of 2,762 vectors. Hardware-in-the-loop matched 3,386 of 3,387, with one timeout and no wrong answers.

![iCE40 HX1K results: RTL simulation matches 2,762 of 2,762 vectors; hardware in the loop matches 3,386 of 3,387 with one timeout and no wrong answers.](/images/bma/p10-hil-match-light.svg){: .only-light}
![iCE40 HX1K results: RTL simulation matches 2,762 of 2,762 vectors; hardware in the loop matches 3,386 of 3,387 with one timeout and no wrong answers.](/images/bma/p10-hil-match-dark.svg){: .only-dark}

A newer FlyBrain core on a VU47P ran 722 inferences per second; training on it was at most about 1.2 times faster than on the host.

## Synthetic classifier comparison

The host evaluation compared three classes on synthetic audio: noise, bird-like tones and chirps, and drone-like harmonics. At every tested SNR, the mushroom-body head scored below a linear readout on the same 64-bit features. A 5-nearest-neighbor classifier using only the band ratio and crossing count scored highest.

These results describe host experiments, RTL simulation, and measurements from the iCE40 HX1K and VU47P prototypes.

## What runs on card B now

Everything above happened on a host or on separate FPGA boards. On December 8 I took a read-only look at what was actually running on the two arrays' cards, between 01:26 and 01:33 UTC:

- **The chain on card B.** The Zynq on card B (bma1) was running my egress daemon with the tracker, the direction map, steering and beam audio, and sending all of it to the hub. Card C was stalled at that moment, after one of its DSPs failed five steers in a row.
- **One ant on the wire.** The only FlyBrain piece the hub received from card B was "ant 0", a map-activity score for each direction-map track, computed on the Zynq. Its baseline was ready, but it has never been trained.
- **The other ants don't fit yet.** I timed the three feature front ends on card B's Zynq, one ARM core at 295 MHz: activity took 65 ms of CPU per second of audio per beam, bird 243 ms and mechanical 118 ms. Beside the rest of the chain, only activity fits live.
- **No brain on the array yet.** A Cyclone design with a slot for the classifier fits the FPGA, using 11,894 of 113,560 logic blocks, but it has never been loaded on hardware. The mushroom-body core from this part runs on the iCE40 prototype and isn't in any BMA image. The decoder that would carry Cyclone results to the Zynq is built and passes simulation, and isn't loaded either.

So on the array, as of December 8, FlyBrain is one untrained activity score. The rest is still the host and prototype work this part describes.

Part 11 stands two of the tiles up in the yard.
