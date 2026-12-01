---
layout: single
title: "BMA360, Part 7: What's Actually on the Eight Dante Channels"
header:
  og_image: bma/og/bma360-part-7.png
excerpt: "The tile emits eight audio channels. For an acoustic camera the whole question is whether they are eight raw microphones or eight already-formed beams. The firmware says both, in two files. Here is what the packets show."
tags:
  - Hardware
  - Dante
  - Reverse Engineering
  - BMA360
---

The array gives up register access, level meters, loadable DSPs, my own code in an ISR, and a frame of real microphone audio copied out of DSP4's ring. Its Dante output carries eight channels. The packet captures show the stock output on that wire.

Eight channels
======

A conference-phone ceiling tile combines microphones into voice pickups. Its Dante output has eight channels, not 121 microphone streams, and the input matrix determines what those channels carry.

![The Brooklyn-3 card that puts the eight channels on the wire](/images/BMA360_Dante_card.jpg)

The November 3 stock-configuration captures contain eight channels of ambient audio. Their correlation and delay patterns alone do not identify the channels as individual microphones or formed beams. The Windows bridge repackages the samples into a host format called BMAA; it does not change their source.

What the packets look like
======

I went back to three short Dante captures of one tile from November 3, stock firmware and stock configuration. The audio sits in UDP packets to port 4321, 393 bytes each:

```
0x02 | seconds (u32 BE) | frame (u32 BE) | 16 frames x 8 ch x s24 BE
  1          4                  4                  384
```

The frame counter steps by 16 per packet. The card sends two transmit flows (in capture C they sit six frames apart; the offset differs between captures), and on every overlapping sample they carry the same eight channels bit for bit. Decoded, de-duplicated and ordered, that gives 0.07 s, 0.62 s and 0.24 s of ambient room sound, no controlled source:

![Left: RMS level of each of the eight Dante channels in three captures; channel 0 is loudest by 1 to 2 dB and the rest sit within about 1 dB. Right: power spectrum of each channel in capture B; the eight curves coincide below about 200 Hz and spread by up to about 9 dB above 400 Hz.](/images/bma/p07-channel-levels-light.svg){: .only-light}
![Left: RMS level of each of the eight Dante channels in three captures; channel 0 is loudest by 1 to 2 dB and the rest sit within about 1 dB. Right: power spectrum of each channel in capture B; the eight curves coincide below about 200 Hz and spread by up to about 9 dB above 400 Hz.](/images/bma/p07-channel-levels-dark.svg){: .only-dark}

![Left: 8 by 8 correlation matrix of capture B, 0.93 to 0.99 between neighbouring channels and down to 0.65 between the farthest. Right: lag of the cross-correlation peak against channel 0 for each channel, drifting from about -2 to +8 samples across the channel index.](/images/bma/p07-channel-correlation-light.svg){: .only-light}
![Left: 8 by 8 correlation matrix of capture B, 0.93 to 0.99 between neighbouring channels and down to 0.65 between the farthest. Right: lag of the cross-correlation peak against channel 0 for each channel, drifting from about -2 to +8 samples across the channel index.](/images/bma/p07-channel-correlation-dark.svg){: .only-dark}

All eight channels carry nonzero audio during these windows. Correlation falls off smoothly with channel distance and the peak lag drifts by a few samples across the index. Both a ring of microphones and overlapping beams can produce that pattern.

The November 3 capture establishes the eight-channel Dante format and its ambient signal measurements. It does not identify those channels as raw microphones or formed beams.
