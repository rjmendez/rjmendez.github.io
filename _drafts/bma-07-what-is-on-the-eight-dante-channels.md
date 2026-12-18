---
layout: single
title: "BMA360, Part 7: What's Actually on the Eight Dante Channels"
header:
  og_image: bma/og/bma360-part-7.png
excerpt: "The tile emits eight audio channels. Three Dante captures establish their packet format and ambient signal patterns, and the board's routing record says they are most likely eight of the vendor's formed beams, not raw microphones."
tags:
  - Hardware
  - Dante
  - Reverse Engineering
  - BMA360
---

[Part 6](/posts/2026/11/bma360-part-6/) got a frame of real microphone audio out of DSP4's ring, on top of register access, level meters, loadable DSPs and my own code in an ISR. The tile's Dante output carries eight channels, and this part covers what the packet captures show on that wire.

The measurements here come from three short captures of one tile's Dante output on November 3: ambient room sound, with no controlled source. What feeds those channels comes from my routing notes of October 9 to 11, not from the captures, and I mark it as inference below.

Eight channels
======

A conference-phone ceiling tile combines microphones into voice pickups. Its Dante output has eight channels, not 121 microphone streams, and the input matrix determines what those channels carry.

![The Brooklyn-3 card that puts the eight channels on the wire](/images/BMA360_Dante_card.jpg)

The November 3 captures contain eight channels of ambient audio. Their correlation and delay patterns alone don't identify the channels as individual microphones or formed beams. The Windows bridge repackages the samples into a host format called BMAA; it doesn't change their source.

What the packets look like
======

I went back to those three captures. The Dante card ran its stock firmware; what the main board fed it comes after the plots. The audio sits in UDP packets to port 4321, 393 bytes each:

```
0x02 | seconds (u32 BE) | frame (u32 BE) | 16 frames x 8 ch x s24 BE
  1          4                  4                  384
```

The frame counter steps by 16 per packet. The card sends two transmit flows, and on every overlapping sample they carry the same eight channels bit for bit:

![Two rows of 16-frame packets, flow 1 starting at frame 0 and flow 2 six frames later, merged into one stream ordered by frame index with overlapping samples kept once. Where the flows overlap, all eight channels match bit for bit; the offset differs between captures.](/images/bma/p07-two-flows-light.svg){: .only-light}
![Two rows of 16-frame packets, flow 1 starting at frame 0 and flow 2 six frames later, merged into one stream ordered by frame index with overlapping samples kept once. Where the flows overlap, all eight channels match bit for bit; the offset differs between captures.](/images/bma/p07-two-flows-dark.svg){: .only-dark}

Decoded, de-duplicated and ordered, the three captures give 0.07 s, 0.62 s and 0.24 s of ambient room sound:

![Left: RMS level of each of the eight Dante channels in three captures; channel 0 is loudest by about 1.2 to 3.2 dB and the rest sit within about 1.5 dB. Right: power spectrum of each channel in capture B; the eight curves coincide below about 200 Hz and spread by up to 15 dB above 400 Hz.](/images/bma/p07-channel-levels-light.svg){: .only-light}
![Left: RMS level of each of the eight Dante channels in three captures; channel 0 is loudest by about 1.2 to 3.2 dB and the rest sit within about 1.5 dB. Right: power spectrum of each channel in capture B; the eight curves coincide below about 200 Hz and spread by up to 15 dB above 400 Hz.](/images/bma/p07-channel-levels-dark.svg){: .only-dark}

![Left: 8 by 8 correlation matrix of capture B, 0.93 to 0.98 between neighbouring channels and down to 0.65 between the farthest. Right: lag of the cross-correlation peak against channel 0 for each channel, drifting from about -2 to +8 samples across the channel index.](/images/bma/p07-channel-correlation-light.svg){: .only-light}
![Left: 8 by 8 correlation matrix of capture B, 0.93 to 0.98 between neighbouring channels and down to 0.65 between the farthest. Right: lag of the cross-correlation peak against channel 0 for each channel, drifting from about -2 to +8 samples across the channel index.](/images/bma/p07-channel-correlation-dark.svg){: .only-dark}

What the plots show:

- **Levels.** Channel 0 is loudest in every capture, by 1.2 to 2.6 dB in capture B and up to 3.2 dB in capture A. The other seven sit within about 1.5 dB of each other.
- **Spectra.** The eight curves coincide below about 200 Hz. Above 400 Hz they spread by about 3 dB typically and up to 15 dB, at around 590 Hz.
- **Correlation.** It falls off smoothly with channel distance, from 0.93 to 0.98 between neighbours to 0.65 between the farthest pair.
- **Lag.** The cross-correlation peak drifts by a few samples across the channel index.
- **Activity.** All eight channels carry nonzero audio during these windows.

Both a ring of microphones and overlapping beams can produce that pattern.

What feeds the eight outputs
======

The captures can't say what's upstream of the Dante card, but the board's routing can. My notes from October 9 to 11 record three things:

- **The stock path was silent.** With the vendor's own boot application, the Dante flow carried nothing on October 9 and 10: 0 of 47,703 packets held a nonzero sample, and the live routing matrix was empty.
- **My route filled it.** A small replacement boot application, a shell script that sets the FPGA's routing matrix, sends matrix inputs 1 to 8 to the eight Dante outputs. The vendor's table names those inputs Beam 2 to Beam 9. Input 0, Beam 1, reads exact zero, and the raw microphones sit on other inputs.
- **The beams were left at their defaults.** The stock boot never sends the DSPs a beam configuration, and my route only sets the matrix and the safety mute, so the DSPs run their built-in eight-beam ring. On October 11 that ring measured 0.92 to 0.96 between neighbours and 0.73 between beams 1 and 8.

My notes from the morning of November 3 show that route, inputs 1 to 8 on the eight Dante outputs. The same day I briefly routed the pre-echo-cancel beam stages instead, then put it back, and I don't have the capture times. So the eight channels are most likely eight of the vendor's formed beams, not microphones, but I can't say which of the two beam stages each capture caught. Their correlations look like the October 11 ring's, which fits either way.

The November 3 captures establish the eight-channel Dante format and its ambient signal measurements. The routing notes make it most likely that those channels carry vendor beams 2 to 9.

Part 8 covers a bearing estimator, a one-wire path out of the Cyclone that doesn't use Dante, and the control path that steers the DSPs.
