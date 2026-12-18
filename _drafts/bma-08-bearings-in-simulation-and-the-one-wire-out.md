---
layout: single
title: "BMA360, Part 8: Bearings in Simulation, and the One Wire Out"
header:
  og_image: bma/og/bma360-part-8.png
excerpt: "A bearing estimator on generated signals, a one-wire Cyclone-to-Zynq link, and a real steering request with separate DSP acknowledgement and verification."
tags:
  - Hardware
  - FPGA
  - DSP
  - Reverse Engineering
  - BMA360
---

By this point the hub was already getting live audio from both tiles over Dante, which is the subject of Part 9. This part covers a bearing estimator, a one-wire path from the Cyclone to the Zynq card without Dante, and the control path that asks the DSPs to change direction.

None of the bearings here comes from a real sound at a known position: the estimator ran on generated signals, on live streams with no known source, and on a replayed capture. The link and steering results are runs on real boards.

![The main board's SMSC LAN9500A Ethernet PHY beside the Power-over-Ethernet input section](/images/BMA360_LAN9500_ethernet.jpg)

Bearings
======

I started with the estimator, because it's the part I can check without a microphone. A direction-of-arrival estimator fed generated signals has a known right answer, so I built the whole chain around it, from generated signal through the estimator and the hub display to bearings on a map, and made it prove itself on inputs where I already knew the angle:

![Top-down sketch of three tiles, each turning a sound into one bearing; the bearings cross at the source and successive fixes form a track. Labeled simulated, generated signals.](/images/bma/bearing-crossing-light.svg){: .only-light}
![Top-down sketch of three tiles, each turning a sound into one bearing; the bearings cross at the source and successive fixes form a track. Labeled simulated, generated signals.](/images/bma/bearing-crossing-dark.svg){: .only-dark}

Everything in that picture is simulated. The bearings cross where the generated source sits, and successive fixes form a track, which shows the geometry and the bookkeeping work. It says nothing about real sound.

I also pointed a host-side "virtual edge" at the live vendor-path streams. In that exploratory run, it produced noise-level tracks with a median length of about two seconds, rather than a validated bearing.

An egress daemon of my own
======

On the stock image the Zynq's PL packetizes the audio somewhere the processor can't read. So I wrote my own egress daemon, `bma_egressd`, with pluggable sources:

- **`synthetic`.** For framing and transport tests.
- **`zynq-pl`.** Reads the PL ring that the Cyclone link below fills.

I started the synthetic source of `bma_egressd` from RAM on board A's card, under the vendor kernel, broadcasting eight synthetic streams to a receiver on my PC. The receiver saw the array announce itself with eight streams and logged 0.00% loss in that run. This exercised framing and transport on hardware with generated data.

The one wire out
======

To fill that custom source I needed a path from the Cyclone to the Zynq. The only Cyclone-to-Zynq net anyone has measured is the Cyclone's R9 pin landing on the Zynq's W13, so whatever I built had to fit on a single wire. Here's the whole path, with what has run at each stage:

![The one-wire path: the Cyclone V's LINK1W transmitter drives one wire from R9 to W13 into the Zynq PL's LINK1W receiver, then a DDR ring on the card, a UDP sender on the card, and a host PC capture. In Icarus the transmitter's output matches the reference vector; the receiver passes RTL and open-flow checks; one board B run put 8,509,310 records into the ring with no gaps, duplicates or CRC violations, and a separate board B run captured 4,416,265 records on the host with no sequence or frame-counter gaps. Each record carries eight 24-bit lanes.](/images/bma/p08-one-wire-path-light.svg){: .only-light}
![The one-wire path: the Cyclone V's LINK1W transmitter drives one wire from R9 to W13 into the Zynq PL's LINK1W receiver, then a DDR ring on the card, a UDP sender on the card, and a host PC capture. In Icarus the transmitter's output matches the reference vector; the receiver passes RTL and open-flow checks; one board B run put 8,509,310 records into the ring with no gaps, duplicates or CRC violations, and a separate board B run captured 4,416,265 records on the host with no sequence or frame-counter gaps. Each record carries eight 24-bit lanes.](/images/bma/p08-one-wire-path-dark.svg){: .only-dark}

I called it LINK1W. Version 1 is Manchester, one cell per 24.576 MHz clock, one frame per 48 kHz tick, each frame carrying eight 24-bit words:

![LINK1W v1 tick drawn to scale: a 17-cell lead-in, then 512 cells per tick made of a 6-cell preamble, 16-cell header, eight 48-cell words, a 16-cell CRC-8 and 90 idle cells](/images/bma/p08-link1w-frame-light.svg){: .only-light}
![LINK1W v1 tick drawn to scale: a 17-cell lead-in, then 512 cells per tick made of a 6-cell preamble, 16-cell header, eight 48-cell words, a 16-cell CRC-8 and 90 idle cells](/images/bma/p08-link1w-frame-dark.svg){: .only-dark}

The frame starts with a preamble of three cells high and three low. No Manchester data can hold a level for three cells, so the receiver can never mistake data for a frame start. The header carries the version and the word count, and a CRC-8 (polynomial 0x07) covers header and words. The receiver takes its cell period from the idle run before each frame, which is why every frame has to open with a lead-in.

I ran the transmitter RTL in Icarus, feeding it a `ramp8` fixture of eight words chosen to hit the edges of the 24-bit range: 1, -1, 0x7FFFFF, -0x800000, 0x123456, 0, 2, -2.

![Simulated R9 waveform: 40 disabled cells, then the 17-cell lead-in, preamble, header 0x18 and the eight words; the zoom shows the header bits 00011000 and the first word 0x000001 as Manchester cells](/images/bma/p08-link1w-wave-light.svg){: .only-light}
![Simulated R9 waveform: 40 disabled cells, then the 17-cell lead-in, preamble, header 0x18 and the eight words; the zoom shows the header bits 00011000 and the first word 0x000001 as Manchester cells](/images/bma/p08-link1w-wave-dark.svg){: .only-dark}

The simulated transmitter output matches the reference model's checked-in vector. The Zynq receiver and image top pass RTL and open-flow checks. The Cyclone transmitter and the SHARC return block pass their Icarus simulations on synthetic fixtures.

On hardware, the Zynq receiver writes records into a DDR ring. One board B run captured 8,509,310 records with no gaps, duplicates or CRC violations. In a separate board B run, a program on the card sent ring records as UDP to a host, which captured 4,416,265 records with no packet sequence or frame-counter gaps. These exploratory captures exercised the link and host transport; the records contain eight lanes and travel without Dante.

In an exploratory replay of a capture through the hub's estimator, 91.7% of windows failed the coherence gate and 5.6% produced a bearing. The replay measured the estimator's response to that capture, not a direction measurement.

Steering gets a two-stage answer
======

The data wire gets samples out. Steering needs a control path in the other direction: a `BMST` request to the main board's receiver, followed by `BMSA` replies naming the same beam, direction and request sequence.

The receiver stages a new delay row in an unused bank on each DSP and checks it before committing. The seven DSPs are updated in turn. That makes "the commands were acknowledged" and "the result passed verification" two separate events, so the receiver sends two replies: `ack`, then `verified` or `degraded`.

On December 3 I sent one test request to board C for beam slot 0, direction cell 72: azimuth 0 degrees, elevation 30 degrees. The request left at 22:53:45.989 UTC:

- **`ack`.** Arrived **940.128 ms** later.
- **`verified`.** Arrived at **1,664.575 ms**.
- **Both replies.** They matched the request and reported status 0 with mask `0x7f`, all seven DSPs.

Those are measured control-response times, not audio latency. The track field in that request was a test identifier, not a detected sound source. The transaction established that this receiver could complete the two-stage DSP control exchange; the fixed-beam delivery check in Part 9 measures a different part of the path.

GNU Radio
======

I wrote a GNU Radio 3.10 module, `gr-bma360`, in Python with no C++ build. Its file source decodes saved ring captures and hub metadata and estimates pairwise lane delays with GCC-PHAT. It also exports a capture to SigMF and back byte for byte, and bridges lanes and metadata over ZeroMQ.

The bridge also fans out per-lane packets, so the module decodes those too. Here's what I've checked:

- **Host tests.** 148 of them (kernels, ZeroMQ loopback, fake-API wrappers, flowgraph YAML checks and a package check), with real loopback sockets for the ZeroMQ bridge.
- **Replay.** One capture of 27,432 packets and 960,120 records gave no lost packets, frame-counter gaps or header mismatches. The SigMF exports validate with the official package.
- **Real GNU Radio.** Under a GNU Radio 3.10.12 install, `grcc` compiles all three example flowgraphs, and the file-replay flowgraph runs to completion on a capture.
- **The live stream.** In an exploratory host capture, I read 150 seconds of it with a standalone numpy script: 1,646,068 packets, 7.2 million samples per lane, no lost packets and no frame-counter gaps. The module replayed that saved capture through its file source into the delay estimator in 34 seconds.

The exploratory delay analysis shows how the lane pairs behaved in these captures. Across six captures the median correlation peak is 0.08 to 0.09, and at most 4 of the 28 lane pairs keep 80% of their windows within one sample of their median. The lane 0 to 1 lag swings from +3.3 to -7.6 samples between captures. In the module's replay of the saved live capture, 2 of 28 pairs are steady over 1,500 windows. These are relative, uncalibrated lane delays, rather than bearings.

Part 9 follows the Dante audio that already leaves the tiles, through the hub and into the web dashboard, and then a fixed beam through the custom path to the analyzer.
