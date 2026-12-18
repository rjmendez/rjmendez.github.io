---
layout: single
title: "BMA360, Part 12: Do the Two Arrays Agree?"
header:
  og_image: bma/og/bma360-part-12.png
excerpt: "A 105-minute check of whether two arrays a few metres apart point at the same sounds. The answer was that nothing loud enough reached both at once. Three later checks, a new survey of the tiles, and what they draw from the wall."
tags:
  - Hardware
  - Audio
  - BMA360
---

Part 11 showed the two tiles standing a few metres apart in the yard. Two arrays that close should hear the same aircraft, the same truck and the same crow, and should point at it from slightly different angles. On December 7 I let both run for 105 minutes and checked whether they did.

The short answer is that the test couldn't say. In the whole run there was not one moment when both arrays heard something loud, so there was nothing they could have agreed or disagreed about. Everything below is from one run, and none of it shows that either array's direction is right or wrong.

The test
======

The check never touched the arrays or the hub's services. A small script polled the hub every half second, from 09:53 to 11:38 UTC, and wrote down what each array reported:

- **Tracks.** The sources each array was following, with an azimuth, an elevation and a confidence.
- **The direction map.** The single loudest direction on each array's map, and how loud it was.

That came to 12,580 polls with no gaps and no poll errors. No audio was saved. The polls and the poses used are kept with the analysis tool, which reproduces every number here from them.

The plan was to wait for something loud, like a plane passing over, then turn each array's direction into a compass bearing using where the tile stands and which way it faces, and see whether the two bearings point at the same thing.

Nothing loud reached both
======

I called a direction-map peak "loud" when it was at least 6 dB above that array's own median for the run:

![Two strips over 105 minutes on December 7, one per array, each showing the direction-map peak level above that array's own median, highest per 10 seconds, with a dashed line at +6 dB. bma1 stays within a few dB of its median and touches the line once. bma2 crosses it in 296 polls, with spikes up to about +20 dB. Polls where both were loud at once: 0 of 12,580.](/images/bma/p12-levels-light.svg){: .only-light}
![Two strips over 105 minutes on December 7, one per array, each showing the direction-map peak level above that array's own median, highest per 10 seconds, with a dashed line at +6 dB. bma1 stays within a few dB of its median and touches the line once. bma2 crosses it in 296 polls, with spikes up to about +20 dB. Polls where both were loud at once: 0 of 12,580.](/images/bma/p12-levels-dark.svg){: .only-dark}

What the strips show:

- **bma1.** Its loudest moment was exactly 6.0 dB over its median, so it counts as loud in one poll.
- **bma2.** It crossed the line in 296 polls, with spikes up to about 20 dB over its median.
- **Both at once.** Zero. The analysis wants at least ten such polls before it will judge direction.

So the result is "not enough common events". The quiet bma1 is a puzzle in its own right: the two arrays stood a few metres apart, and one heard spikes the other barely registered. One run can't say whether that's the sounds, the arrays or how they were set up.

Why the bearings sit 90 degrees apart
======

With nothing loud, I still compared the two arrays' direction-map peaks in every poll. The difference between their bearings piles up near 90 degrees. That looks like a finding, but it isn't one:

![Two histograms of compass bearing, 0 to 360 degrees. bma1's direction-map peaks fall between about 80 and 280 degrees, bma2's between about 170 and 20 degrees, wrapping through north. The only range where both have peaks, roughly 170 to 280 degrees, is shaded.](/images/bma/p12-bearings-light.svg){: .only-light}
![Two histograms of compass bearing, 0 to 360 degrees. bma1's direction-map peaks fall between about 80 and 280 degrees, bma2's between about 170 and 20 degrees, wrapping through north. The only range where both have peaks, roughly 170 to 280 degrees, is shaded.](/images/bma/p12-bearings-dark.svg){: .only-dark}

Each array's map only covers directions in front of its own face, so each one fills about half the compass. In the recorded poses the two tiles face different ways, and their halves overlap only to the south-west. Any two peaks, one from each half, tend to differ by about 90 degrees whatever the sounds are doing. That explanation depends on the poses, which turned out to be out of date (below).

That's also why the 90 degrees says nothing about the poses. A flat array can't tell a sound in front of it from its mirror image behind it (Part 11), so the analysis tried all four combinations of flipping each array. The spread around 90 degrees came out the same in all four.

The tracks didn't agree either
======

The tracks give a second, weaker test, and it doesn't come out in the arrays' favour:

- **Same direction.** Of 313 bma1 tracks that overlapped a bma2 track by at least 5 seconds, 40 had a partner within 30 degrees, a rate of 0.128. Shifting bma2's times by 10 to 30 minutes, so the two can't be hearing the same thing, gives 0.155 to 0.239. Matching in time did worse than not matching.
- **Turning together.** Where both tracks turned by at least 10 degrees, they turned the same way 193 times out of 419, which is 0.46. A coin gives 0.5.
- **Crossing.** The two arrays are 3.61 m apart and report direction in 10-degree steps, so where two bearings cross tells you nothing about how far away the sound is.

The tool's track-only rule reads that as inconsistent. I'm not calling it that, and neither does the run's write-up. Everything in it came from quiet daytime background sound, which may hold no source both arrays could hear.

Two caveats sit under all of these numbers:

- **The poses are old.** Both were recorded between November 20 and 23 and not measured again before this run. bma1 was taken indoors for a microphone sweep on November 30, so its pose is the last one recorded outdoors, and I can't confirm where it stood on December 7. Every bearing above leans on those poses.
- **Straight out from the face.** Peaks bunch at the one cell pointing straight out from each tile's face: 8.9% of bma1's track samples and 4.4% of bma2's, where an even spread would give 0.46%. In that cell every microphone hears a sound at the same instant, which is also what noise common to all the microphones looks like. That's my working idea, not a finding: a real source straight out from the face lands there too. The hub now labels tracks in that cell instead of dropping them.

What the tiles draw
======

Part 11 couldn't say how much power the tiles need. A hub power budget from November 15 has plug readings:

- **One array.** Array A's plug reads 16.4 W.
- **Two arrays and a switch.** The plug feeding the switch for B and C reads 33.6 to 33.9 W.

Those are bench plug readings from November 15. That's roughly 13 to 16 W per array, read at the plugs, not at the solar kit. The same budget sizes a hub at 12 to 18 W for five arrays, but that hub figure is an estimate, not a measurement. It doesn't say how long the solar setup in Part 11 can keep going, and I have no reading from the field kit itself.

What came after December 7
======

Four things happened since this run, and none of them settles the question either:

- **A new survey.** On December 13 I measured both tiles again with a phone. Both boards stand close to vertical, their faces point about 130 and 140 degrees, roughly 10 degrees apart, and they're about 4.1 m apart. The poses this part used had the faces about 90 degrees apart and 3.61 m apart. I don't know whether the tiles moved between December 7 and December 13 or the old poses were simply wrong. That same day I also found the hub had the wrong microphone arm marked as up on both boards, which would make the old poses wrong on its own, though which way is really up isn't settled yet. Every number above still uses the old poses.
- **Aircraft.** Later on December 7, from 12:41 to 13:26 UTC, I compared both arrays with where 39 aircraft actually were, from public ADS-B positions. Neither array's level rose as an aircraft came closer, and the nearest was 5.5 km away, so the maps held no aircraft at all. The verdict is "direction untested", not right and not wrong. Card C, bma2, went dark at 13:17:55, partway through.
- **Three more days.** From December 10 to 12 I compared the arrays over seconds when both were loud for their own day. Those seconds came 1.9 to 2.5 times as often as chance would give, so the arrays do hear some sounds in common. With the recorded orientations, their directions agreed no better than chance. A single fixed rotation or mirror explained part of the agreement on December 10 and 12, 0.26 to 0.27 against 0.06 to 0.09 with the pairs shifted apart, but it didn't hold on December 11. So it doesn't give me a new heading.
- **Fused positions.** A replay of 15 minutes of December 12 published a fused position in 58 of 898 feeds. With bma2 shifted by 10 minutes, so the arrays can't share a sound, it published one in 103. On this data, a fused position on the map isn't evidence of a source there.

What would settle it
======

The arrays need one loud sound that both can hear clearly, above about 1 kHz, from a direction I know, with poses measured on the day. Until then, I have a tool that can check two arrays against each other, and several tries in which it found nothing it could confirm.

Part 13 is the closest I've come to that: me, walking around the arrays on December 13.
