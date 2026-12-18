---
layout: single
title: "BMA360, Part 15: Real Beam Audio Against the Simulator"
permalink: /posts/2026/12/bma360-part-15/
header:
  og_image: bma/og/bma360-part-15.png
excerpt: "On December 15 I recorded 35 minutes of real beam audio from bma1 and checked the simulator's footsteps against it, with a test I committed before the first simulated number. It fails for all three audio ants, and on the bird ant's features a classifier tells real from simulated almost perfectly."
tags:
  - Hardware
  - Audio
  - BMA360
---

[Part 14](/posts/2026/12/bma360-part-14/) ended looking for labels that don't come from another model. A simulator gives those, if it's realistic, and Part 13 ended with one that couldn't pass its own realism check on direction maps. The three feature ants from Part 10 don't read maps, though: they read beam audio. So on December 15 I recorded real beam audio from bma1 to check that side too. It fails there as well, and for the bird ant it fails by a wide margin.

This part rests on one 35-minute recording of beam 1 on bma1, from 01:12 to 01:47 UTC on December 15 (the evening of the 14th my time), and on a test I committed and pushed before the first simulated number it scores was computed. Every run prints the test's checksum first, so a changed threshold would show. The raw audio never left the hub, and it was deleted at 02:19 UTC, about 67 minutes after the recording started. Before anything was scored, an audio tagger checked 421 windows for speech and one was dropped.

The card itself only sends ant 0, so the three beam-audio ants, activity, bird and mechanical, ran afterwards on a host, built from the same C code as Part 10's front ends.

The test
======

The recording is cut into 30-second blocks in a repeating pattern: simulated, gap, real, gap. The gap blocks are left out, so no sound spans two sides. Into each simulated block I added footsteps: 8 footstep clips from a public sound-effects set, 40 events in all. Each one is rendered at the array's microphones and formed into beam 1 the way the card does it, steered at the footsteps' true direction.

The test builds four groups from those blocks:

- **Simulated.** Real audio plus the footsteps.
- **Null.** The same blocks with the real audio alone.
- **Real.** The real blocks, the other quarter of the recording.
- **Floor.** The real blocks split in two by turn, real against real.

Classifiers try to tell simulated blocks from real ones. An ant passes only if they can't do that any better than they tell null blocks from real ones, or one real half from the other: each AUC has to sit at or below the upper end of the null or floor interval, whichever is higher. There are three classifiers: boosted trees on one record's features at a time, and a logistic regression and a small neural net on the last five records. All three have to pass.

Nine out of nine fail
======

![Nine rows, three per ant: boosted trees, logistic regression and a small neural net. Each row has a green band up to its pass line and a dot for the simulated blocks' AUC. Activity: 0.62, 0.49 and 0.67, against pass lines of 0.46, 0.47 and 0.48. Bird: 0.93, 0.98 and 0.97, against 0.52, 0.61 and 0.60. Mechanical: 0.68, 0.77 and 0.70, against 0.64, 0.74 and 0.66. Every dot is right of its band.](/images/bma/p15-gate3-auc-light.svg){: .only-light}
![Nine rows, three per ant: boosted trees, logistic regression and a small neural net. Each row has a green band up to its pass line and a dot for the simulated blocks' AUC. Activity: 0.62, 0.49 and 0.67, against pass lines of 0.46, 0.47 and 0.48. Bird: 0.93, 0.98 and 0.97, against 0.52, 0.61 and 0.60. Mechanical: 0.68, 0.77 and 0.70, against 0.64, 0.74 and 0.66. Every dot is right of its band.](/images/bma/p15-gate3-auc-dark.svg){: .only-dark}

What the plot shows:

- **Activity.** The trees and the net reach 0.62 and 0.67, where 0.46 and 0.48 would pass. The logistic regression's 0.49 is close but still over its 0.47 line. Three of the ant's five features fall outside the real-to-real spread. The two upper band ratios run higher with the footsteps in: medians of 125 against 113, and 106 against 94.
- **Bird.** All three classifiers score 0.93 to 0.98, near perfect, and none of its three features matches. The 2 to 10 kHz band sits higher above its tracked floor with the footsteps in: a median of 370.5 against 85, in steps of 1/256 octave, so about 3.4 dB more.
- **Mechanical.** The nearest miss: 0.68, 0.77 and 0.70 against lines of 0.64, 0.74 and 0.66. Four of its five features are within the real spread, and only the harmonic comb differs. Its lines are high because, with fewer than 500 records a side, the real-against-real intervals are wide.

Quiet, and still easy to spot
======

How loud are the footsteps next to the night they were added to? This is beam 1's level in each block, real background against the footsteps alone:

![A strip plot of beam 1 RMS per block. Real night background, 33 blocks on bma1, sits between about 12,900 and 19,700 with a median of 13,794. Simulated footsteps alone, 17 blocks, sit between about 3,700 and 4,400 with a median of 4,010.](/images/bma/p15-gate3-levels-light.svg){: .only-light}
![A strip plot of beam 1 RMS per block. Real night background, 33 blocks on bma1, sits between about 12,900 and 19,700 with a median of 13,794. Simulated footsteps alone, 17 blocks, sit between about 3,700 and 4,400 with a median of 4,010.](/images/bma/p15-gate3-levels-dark.svg){: .only-dark}

What the plot shows:

- **Real background.** A median RMS of 13,794 across 33 blocks.
- **Footsteps alone.** A median of 4,010 across 17 blocks, about a third of the background.

So the footsteps are well under the night's background overall, yet classifiers on the bird ant's features pick them out with an AUC near 1. My guess is that the clips carry energy between 2 and 10 kHz that this night's background on beam 1 mostly doesn't, and a quiet sound in an empty band is easy to spot. They're other people's recordings, from a public set, not footsteps on this ground.

The level itself is a guess too. The simulator assumes footsteps at about 60 dB SPL at 1 m, a rough figure for steps on dry leaves, varied by up to 3 dB per event, and an overload point of 120 dB SPL for the microphones. I haven't measured either one on this hardware.

What would fix it
======

What the simulator needs is real footsteps, mine, on this ground, recorded by these arrays at known spots. That's the calibration session: I make my own noise in front of the arrays, claps, a struck board and footsteps, at spots my phone's GPS logs, while the hub keeps the maps and beam audio for no more than a day. The runbook was written on December 13, and it hasn't been run yet.

Until it has, the simulator can't score the ants, on maps or on beam audio. Its numbers test the pipeline, not the arrays.
