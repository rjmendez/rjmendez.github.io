---
layout: single
title: "BMA360, Part 11: Out in the Yard"
header:
  og_image: bma/og/bma360-part-11.png
excerpt: "Two tiles stood on edge against buckets in a leafy yard, with solar panels and PoE switches beside them, and a hub map that draws bearing evidence over the terrain. Then a banner: no audio from either tile for six days."
tags:
  - Hardware
  - Audio
  - BMA360
---

Parts 7 to 10 were about wires, packets and models. This part is about where the tiles actually sat, what kept them running, and what the hub showed afterward.

Everything here comes from photos of the setup and one screenshot of the hub. Nothing in this part measures a bird, a bearing or a position from field audio. At the time of that screenshot, the hub had heard nothing from either tile for six days.

Two tiles on buckets
======

![Two BMA360 tiles standing on edge in a leaf-covered yard, a few metres apart. One leans against a red bucket; the other stands behind a yellow bucket stacked on a red one. A blue Ethernet cable runs back from each across the leaves, with woods behind them.](/images/BMA360_field_yard.jpg)

A ceiling tile is meant to lie flat and listen down. Out here each one stands on edge against a bucket, so the plane of its 121 microphones is vertical instead of horizontal.

That matters for direction. A flat array can't tell from arrival delays alone whether a sound came from in front of it or from behind it, because the delays are the same on both sides of its plane. On a ceiling, the room settles that: nothing calls from above the ceiling. Standing in a yard, only the tile's own body separates front from back, and nothing in this part measures how well it does.

Power and network
======

The tiles run off the ground. Two folding solar panels lean on their kickstands in the leaves, and the rest of the kit sits beside them on an upturned bucket and an orange case:

![Two folding solar panels propped on kickstands in the leaves. Beside them, on an upturned black bucket and an orange case, sits the power and network kit, with blue Ethernet cables heading off across the yard.](/images/BMA360_field_solar.jpg)

![Close-up of the kit on the orange case: an Eco-Worthy charge controller, two stacked 8-port PoE switches with their port lights on, and a bundle of blue Ethernet runs heading out to the yard. The tiles take power over Ethernet.](/images/bma/p11-field-power-callouts-light.jpg){: .only-light}
![Close-up of the kit on the orange case: an Eco-Worthy charge controller, two stacked 8-port PoE switches with their port lights on, and a bundle of blue Ethernet runs heading out to the yard. The tiles take power over Ethernet.](/images/bma/p11-field-power-callouts-dark.jpg){: .only-dark}

- **Charge controller.** An Eco-Worthy solar charge controller sits on the orange case, with red and black power leads running from it.
- **Switches.** Two 8-port PoE switches, stacked. The tiles take their power over Ethernet, through the PoE input on the main board from Part 1.
- **Runs.** Long blue Ethernet cables go out across the leaves to the tiles.

The photos don't show the power budget: how much the two tiles draw, how much the panels make under bare autumn trees, or how long the kit keeps going after dark.

The map
======

The hub's dashboard has a map now. It places the arrays on aerial imagery, with terrain from USGS elevation data and the relief exaggerated 1.5 times. Bearing evidence stacks over the terrain as columns of coloured blocks, with a half-life setting that was 30 seconds in the screenshot. A track is drawn as a line, ending in a point with an uncertainty ellipse around it. A second tab is labelled "Array face".

I'm not showing the screenshot itself, because its aerial imagery shows where the tiles are.

Six days of silence
======

Across the top of that screenshot is a banner:

> No audio from bma1 for 6 d 0 h · No audio from bma2 for 6 d 0 h

At that moment the hub had received no audio from either tile for six days, while the map still drew a track and its evidence near bma1. The banner is the dashboard doing what Part 9 asked of it: "nothing is tracked" and "I have lost the feed" should never look the same.

The screenshot doesn't say why both tiles went quiet, or whether the track and the evidence come from before the audio stopped:

- **Both at once.** Both banners read the same 6 d 0 h. That points to something the tiles share, such as the power or the network, more than to either tile alone. It's a guess until there's a log.
- **The track.** Without audio for six days, the track on the map is either old or not drawn from tile audio. The screenshot can't tell which.

So far the yard has given me a layout and one clear failure. It hasn't given me a bearing from field audio yet.

Part 12 checks whether the two arrays agree with each other about where sounds come from.
