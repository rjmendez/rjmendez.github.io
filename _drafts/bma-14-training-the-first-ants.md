---
layout: single
title: "BMA360, Part 14: Training the First Ants"
permalink: /posts/2026/12/bma360-part-14/
header:
  og_image: bma/og/bma360-part-14.png
excerpt: "On December 14 and 15 I trained the first two models to sit beside ant 0: a small integer scorer for the Zynq and a full-size mushroom body built for the hub. On a held-out day neither one clearly beats the untrained score, and a new gate stops a model like that from being built for the card."
tags:
  - Hardware
  - Audio
  - BMA360
---

After the walk in [Part 13](/posts/2026/12/bma360-part-13/), this part goes back to FlyBrain. Part 10 ended with it on the array as one untrained score, ant 0. On December 14 and 15 I trained the first two models to sit beside it. On a day they never saw, neither one clearly beats it.

This part rests on the hub's training records from both arrays, December 9 to 15, and on labels that are weak. The vehicle, bird and "other" classes come from the hub's own BirdNET detections joined onto the tracks, not from me listening. My own labels, as of a November count, are 87 clips, all birds, picked out by a bird model in the first place, so they can't be used to test anything here. Every test result below is one held-out day: bma1 on December 15.

The first trained ant
======

The first model is called map_logit_v1. It's a logistic scorer over the last 5 seconds of a direction-map track, and it reads only what the card already sends every 100 ms: the ant 0 entry for that track and its bearing. From those it builds 12 numbers, like the mean and peak ant 0 score, how often the track was novel and how far its bearing moved.

Everything about it is integer. Training uses a seeded integer gradient descent and a fixed sigmoid table, so it gives the same weights on any machine, and the Zynq code computes the same scores as the Python, bit for bit. It has three outputs, vehicle, other and bird, and the card would send the vehicle one as a new ant beside ant 0. In the egress daemon it sits behind a flag that's off by default.

A gate before anything ships
======

Before turning it on, I wrote the test it has to pass, and made the tool that builds the card's copy of a model refuse unless the test passed:

- **Held out by track and day.** Records are split by unit, UTC day and track. A track or a unit-day on both sides of the split is an error, not a warning.
- **Intervals over tracks.** The score is AUC against unlabelled windows. Windows from one track are correlated (up to 264 of them per track on December 15), so the 95% intervals come from resampling whole tracks, not windows.
- **Beat ant 0, clearly.** The trained model and ant 0 are scored on the same resamples. It passes only if the low end of the interval of the difference is above zero, with at least 7 positive tracks.

On the vehicle output, with 783 vehicle windows on 58 tracks against 43,768 unlabelled windows on 1,088 tracks:

- **map_logit_v1.** AUC 0.512, interval 0.451 to 0.587.
- **ant 0.** AUC 0.531, interval 0.485 to 0.572.
- **The difference.** −0.019, interval −0.073 to +0.040.

So the gate refused it. A retrain that also fed in each track's 3×3 neighbourhood of map cells scored 0.522 against 0.513 for v1 and 0.532 for ant 0, on 791 vehicle windows, with a standard error of about 0.018. That's inside the noise, and its input was only a stand-in: the records hold the neighbourhood only at the last step of each 5-second record. So v1 stays as it is. The copy already built into the daemon predates the gate and stays off behind its flag, and a new one can't be built until a model passes.

The mushroom body at full size
======

Part 10's mushroom body was 256 Kenyon cells on an iCE40. The hub has no such limit, so the second model is the same idea at full size, built to run on the hub over stored records instead of live audio. So far I've trained and tested it on a PC over a copy of those records, and nothing runs it on the hub yet:

- **Cells.** 8,000 Kenyon cells, each wired to six random input bits, with the 160 strongest kept.
- **Learning.** The readout learns by a three-factor rule: a "dopamine" signal, the target minus the readout's own score, gates each weight change.
- **Inputs.** The same 12 numbers as map_logit_v1, each coded as 7 thermometer bits, 84 bits in all. A second version adds the signs of the hub's 768-number audio embedding for the records that have one.
- **Size.** The trained state is one file of 157 KB, or 167 KB with the embedding, and the scoring code needs only Python's standard library.

It trained on bma2 and on bma1 up to December 14, and was tested on bma1's 53,550 records from December 15. This is all three scores on that day:

![Three groups, vehicle, other and bird, each with three rows: ant 0 untrained, map_logit_v1 trained, and the mushroom body trained. Each row is an AUC with a 95% interval from resampling tracks, on an axis from 0.40 to 0.62 with a dashed line at 0.5. Vehicle: 0.531, 0.508 and 0.525. Other: 0.492, 0.505 and 0.500. Bird: 0.482, 0.500 and 0.488. Every interval crosses 0.5.](/images/bma/p14-ants-heldout-light.svg){: .only-light}
![Three groups, vehicle, other and bird, each with three rows: ant 0 untrained, map_logit_v1 trained, and the mushroom body trained. Each row is an AUC with a 95% interval from resampling tracks, on an axis from 0.40 to 0.62 with a dashed line at 0.5. Vehicle: 0.531, 0.508 and 0.525. Other: 0.492, 0.505 and 0.500. Bird: 0.482, 0.500 and 0.488. Every interval crosses 0.5.](/images/bma/p14-ants-heldout-dark.svg){: .only-dark}

What the plot shows:

- **Vehicle.** The mushroom body scores 0.525 against ant 0's 0.531. The paired difference is −0.006, with an interval of −0.041 to +0.029.
- **Other.** All three sit between 0.492 and 0.505, a coin toss, on 5,319 windows.
- **Bird.** Only 206 windows on 27 tracks, so the intervals are the widest, and nothing scores above 0.500.

The gate ran on a different copy of the records and dropped six tracks that started the day before, so its numbers differ a little: 783 against 855 vehicle windows, and 0.512 against 0.508 for map_logit_v1.

The embedding didn't help either. The hub keeps an embedding for about 10% of records, which leaves 1,503 unlabelled test windows that have one. On those, the mushroom body with embedding bits scored 0.440 on vehicle, 0.500 on other and 0.494 on bird. A plain linear readout on the same embedding did better on other, 0.559 with an interval of 0.514 to 0.604, though only 0.437 on vehicle.

That subset holds the one paired win over ant 0: the mushroom body without the embedding, on other, by 0.032 with an interval of 0.004 to 0.063. map_logit_v1 (+0.042) and the linear readout (+0.071) did better on the same rows, and it's one head on a tenth of one day.

On other and bird, the mushroom body scored below the plain linear readout. That isn't new: Part 10 found the same on synthetic audio.

Why nothing passes yet
======

The held-out day isn't like the training days. In a tuning run that held back bma1's December 13 and 14, the embedding version reached 0.63 on vehicle and other. The test day has far fewer bird windows than those two days, and the hub's labels shifted toward "other" on it. So part of what the models learned may be how the hub labelled those days, not the sounds.

That's the real limit here. The only labels at scale are another model's guesses, and there's one array-day to test on. I also tried a novelty detector with a decaying memory of what each array has heard. It flags sounds it hasn't heard before, which is what it's for, but that doesn't line up with any of the classes.

So on the array, as of December 15, FlyBrain is still one untrained activity score. Two trained models exist, and neither one is turned on. What would change that is labels that come from something other than a model.

Part 15 tries the other route, a simulator where the truth is known, and checks it against real beam audio.
