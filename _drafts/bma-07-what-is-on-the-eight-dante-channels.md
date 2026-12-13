---
layout: single
title: "BMA360, Part 7: What's Actually on the Eight Dante Channels"
header:
  og_image: bma/og/bma360-part-7.png
excerpt: "The tile emits eight audio channels. Three stock Dante captures establish their packet format and ambient signal patterns, but not whether they are raw microphones or already-formed beams."
tags:
  - Hardware
  - Dante
  - Reverse Engineering
  - BMA360
---

[Part 6](/posts/2026/11/bma360-part-6/) got a frame of real microphone audio out of DSP4's ring, on top of register access, level meters, loadable DSPs and my own code in an ISR. The tile's Dante output carries eight channels, and this part covers what the packet captures show on that wire.

Everything here comes from three short captures of one tile's stock Dante output on November 3: ambient room sound, with no controlled source.

Eight channels
======

A conference-phone ceiling tile combines microphones into voice pickups. Its Dante output has eight channels, not 121 microphone streams, and the input matrix determines what those channels carry.

![The Brooklyn-3 card that puts the eight channels on the wire](/images/BMA360_Dante_card.jpg)

The November 3 stock-configuration captures contain eight channels of ambient audio. Their correlation and delay patterns alone don't identify the channels as individual microphones or formed beams. The Windows bridge repackages the samples into a host format called BMAA; it doesn't change their source.

What the packets look like
======

I went back to those three captures, taken on stock firmware with the stock configuration. The audio sits in UDP packets to port 4321, 393 bytes each:

```
0x02 | seconds (u32 BE) | frame (u32 BE) | 16 frames x 8 ch x s24 BE
  1          4                  4                  384
```

The frame counter steps by 16 per packet. The card sends two transmit flows, and on every overlapping sample they carry the same eight channels bit for bit:

![Two rows of 16-frame packets, flow 1 starting at frame 0 and flow 2 six frames later, merged into one stream ordered by frame index with overlapping samples kept once. Where the flows overlap, all eight channels match bit for bit; the offset differs between captures.](/images/bma/p07-two-flows-light.svg){: .only-light}
![Two rows of 16-frame packets, flow 1 starting at frame 0 and flow 2 six frames later, merged into one stream ordered by frame index with overlapping samples kept once. Where the flows overlap, all eight channels match bit for bit; the offset differs between captures.](/images/bma/p07-two-flows-dark.svg){: .only-dark}

Decoded, de-duplicated and ordered, the three captures give 0.07 s, 0.62 s and 0.24 s of ambient room sound:

![Left: RMS level of each of the eight Dante channels in three captures; channel 0 is loudest by 1 to 2 dB and the rest sit within about 1 dB. Right: power spectrum of each channel in capture B; the eight curves coincide below about 200 Hz and spread by up to about 9 dB above 400 Hz.](/images/bma/p07-channel-levels-light.svg){: .only-light}
![Left: RMS level of each of the eight Dante channels in three captures; channel 0 is loudest by 1 to 2 dB and the rest sit within about 1 dB. Right: power spectrum of each channel in capture B; the eight curves coincide below about 200 Hz and spread by up to about 9 dB above 400 Hz.](/images/bma/p07-channel-levels-dark.svg){: .only-dark}

![Left: 8 by 8 correlation matrix of capture B, 0.93 to 0.99 between neighbouring channels and down to 0.65 between the farthest. Right: lag of the cross-correlation peak against channel 0 for each channel, drifting from about -2 to +8 samples across the channel index.](/images/bma/p07-channel-correlation-light.svg){: .only-light}
![Left: 8 by 8 correlation matrix of capture B, 0.93 to 0.99 between neighbouring channels and down to 0.65 between the farthest. Right: lag of the cross-correlation peak against channel 0 for each channel, drifting from about -2 to +8 samples across the channel index.](/images/bma/p07-channel-correlation-dark.svg){: .only-dark}

What the plots show:

- **Levels.** Channel 0 is loudest by 1 to 2 dB, and the rest sit within about 1 dB of each other.
- **Spectra.** The eight curves coincide below about 200 Hz and spread by up to about 9 dB above 400 Hz.
- **Correlation.** It falls off smoothly with channel distance, from 0.93 to 0.99 between neighbours to 0.65 between the farthest pair.
- **Lag.** The cross-correlation peak drifts by a few samples across the channel index.
- **Activity.** All eight channels carry nonzero audio during these windows.

Both a ring of microphones and overlapping beams can produce that pattern.

The November 3 captures establish the eight-channel Dante format and its ambient signal measurements. They don't identify those channels as raw microphones or formed beams.

Part 8 covers a bearing estimator, a one-wire path out of the Cyclone that doesn't use Dante, and the control path that steers the DSPs.
