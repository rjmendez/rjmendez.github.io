---
layout: single
title: "BMA360, Part 13: Walking Round the Arrays"
header:
  og_image: bma/og/bma360-part-13.png
excerpt: "On December 13 I walked round the two arrays to give them one source in a known place. With no GPS track of me the truth is weak, but the walk showed four things the hub was getting wrong, and I changed each one."
tags:
  - Hardware
  - Audio
  - BMA360
---

Part 12 ended without one sound that both arrays heard clearly from a known place. On December 13 I made one: I walked round them.

This part comes from one walk of under three minutes, the hub's records of it, and simulations of the same layout. I didn't carry a GPS, so where I was at each second is the path I described afterwards, not a measurement. Anything that compares the arrays with my position leans on that.

The walk
======

Just before the walk, at 19:52 UTC, I measured both tiles again with a phone. Both boards stand close to vertical, their faces point about 130 and 140 degrees, and they're about 4.1 m apart. Then, from 19:54:00 to 19:56:50 UTC, on dry leaves so my footsteps were the sound:

- **Side to side.** For about 80 seconds I walked back and forth across the front of both arrays.
- **A circle.** For about 90 seconds I walked round both of them, 4 to 10 m from either.

The hub kept each array's card tracks for the whole walk. The direction maps it kept are from later that evening, so they hold the background, not me.

Everything landed in front
======

For each second of the walk, this takes the direction each array's moving tracks pointed most often and turns it into a compass bearing. Directions that were busy in the quiet minutes before and after the walk are left out, so a steady noise doesn't stand in for me:

![Two strips over the 170-second walk, one per array, compass bearing against time. Dots mark the most common moving-track direction each second; a dashed line is the path I described, which goes behind both faces between about 100 and 150 seconds; the half of the compass behind each face is shaded. Most dots stay in front of the faces throughout: 13% of bma1's moving-track samples and 10% of bma2's fall behind.](/images/bma/p13-walk-bearings-light.svg){: .only-light}
![Two strips over the 170-second walk, one per array, compass bearing against time. Dots mark the most common moving-track direction each second; a dashed line is the path I described, which goes behind both faces between about 100 and 150 seconds; the half of the compass behind each face is shaded. Most dots stay in front of the faces throughout: 13% of bma1's moving-track samples and 10% of bma2's fall behind.](/images/bma/p13-walk-bearings-dark.svg){: .only-dark}

What the plot shows:

- **Side to side.** The dots sit in the same broad sector as the path, but they scatter by tens of degrees from second to second. With no GPS track, I can't put a number on the error.
- **The circle.** Between about 100 and 150 seconds the described path puts me behind the boards, and the dots stayed in front anyway. Over the whole walk, only 13% of bma1's moving-track samples and 10% of bma2's landed behind the faces.

That second point isn't the arrays failing to hear me. A flat array can't tell a sound in front of it from its mirror image behind it (Part 11), and the hub resolved that by always taking the front. So a walker behind the boards could only ever appear in front of them, and nothing in the hub's feed said the other side was just as likely.

Four things the walk showed
======

The walk was too rough to score the arrays, but it was clear enough to show where the hub was misreading them. I changed each of these on December 13:

- **Front or back.** The feed now says, for each card track, whether the hub placed it in front, behind or can't tell, and it gives both mirror bearings. The tracker can keep both candidates and let the other array decide which is real. That's off by default, for the reason in the next section.
- **Ghosts far out.** A track fed by one array tended to drift out to the far end of the tracker's search grid, about 237 m away. New tracks started with the same speed uncertainty at every distance, so near candidates predicted much wider bearings than far ones and lost every update. The uncertainty now scales with distance, as a turning rate of 0.5 radians a second, the best of six values I tried in simulation.
- **Between grid cells.** The direction map works in cells 10 degrees by 15. In the quiet ten minutes from 20:07 to 20:17 UTC, a steady source flipped bma1's peak between the 60 and 70 degree cells. The map now gives each peak a refined direction between cells, and that source sits at 67.3 degrees, with the middle 80% of readings between 65.7 and 68.7.
- **Footsteps.** A footstep gave a new track nothing to start from. Each map now carries a broadband transient score against the median of the last 128 maps. In those same quiet minutes it passed 8 about 0.2 times a minute on bma1 and 0.31 on bma2, and the two largest events landed on both arrays in the same minute.

I also tried holding a lone array's range fixed between updates. On two replays of the real walk none of the variants did better, so that stays off.

Those changes reached the hub on December 14. The mirror candidates and the range hold are in the code but switched off, and so far only bma1 has run with any of it, because bma2 has been off since the evening of December 13.

Both sides, in simulation
======

To see what keeping both sides would do, I put 24 simulated sources round the two arrays in the surveyed layout, at eight bearings and 7, 12 and 20 m, and counted the ones the tracker placed within 3 m with both arrays agreeing:

![Two plan views of the arrays with 24 simulated sources on rings at 7, 12 and 20 m. Folded to the front, the tracker places 7 of 24, all to the east and south. Keeping both sides with a mirror prior of 0.6, it places 12 of 24, adding sources to the north and north-west behind the boards, but loses the source 20 m out to the south.](/images/bma/p13-walk-sweep-light.svg){: .only-light}
![Two plan views of the arrays with 24 simulated sources on rings at 7, 12 and 20 m. Folded to the front, the tracker places 7 of 24, all to the east and south. Keeping both sides with a mirror prior of 0.6, it places 12 of 24, adding sources to the north and north-west behind the boards, but loses the source 20 m out to the south.](/images/bma/p13-walk-sweep-dark.svg){: .only-dark}

What the plot shows:

- **Folded, the default.** 7 of 24, all in front of the boards. Nothing behind them can be placed at all.
- **Both sides kept.** 12 of 24, including every source behind both boards to the north and north-west.
- **The cost.** It loses the source 20 m out to the south, in front of both boards. The mirrored rays of the two boards meet far away, and the far candidate wins, 161 m off.

The mixed result is why the default stays folded. The 0.6 is an assumption too: the board shades its back above about 700 Hz, but I haven't measured how much quieter a sound behind it is.

A simulator that doesn't pass yet
======

What would make the walk scorable is a known truth, so I built a simulator of it: real footstep recordings, placed along the described path, rendered into each card's direction maps. It doesn't pass its own realism check yet:

- **Maps.** Classifiers tell simulated maps from real ones with an AUC of up to 0.68. For background alone, with no simulated walker, they score 0.51 to 0.53, close to a coin toss.
- **Behaviour.** It doesn't reproduce the real walk on either array. The simulated walker almost never lands behind the faces, where the real tracks did 10 to 13% of the time.
- **Level.** The kept maps hold only background, not the walker, so the footstep level in the simulator is a guess.

So the simulator can't score the arrays yet either.

The walk gave the arrays one source in a roughly known place, and it showed four ways the hub was misreading them. What it couldn't give me is a scored bearing. For that I need a GPS track of the walker, or a loud fixed source in a measured spot, with maps recorded while it plays.

Part 14 goes back to FlyBrain and trains the first two models to sit beside ant 0.
