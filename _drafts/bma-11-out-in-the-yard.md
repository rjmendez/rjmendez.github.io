---
layout: single
title: "BMA360, Part 11: Out in the Yard"
header:
  og_image: bma/og/bma360-part-11.png
excerpt: "Two tiles stood on edge against buckets in a leafy yard, with solar panels and PoE switches beside them, and a hub map that draws bearing evidence over the terrain. Then a banner saying neither tile had sent audio for six days, which was watching the wrong feed."
tags:
  - Hardware
  - Audio
  - BMA360
---

Parts 7 to 10 were about wires, packets and models. This part is about where the tiles actually sat, what kept them running, and what the hub showed afterward.

Everything here comes from photos of the setup and one screenshot of the hub. Nothing in this part measures a bird, a bearing or a position from field audio. The screenshot also carries a banner saying the hub had heard nothing from either tile for six days, and that turned out to be wrong.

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
- **Switches.** Two 8-port PoE switches, stacked. The tiles take their power over Ethernet, through the PoE input on the main board shown in Part 8.
- **Runs.** Long blue Ethernet cables go out across the leaves to the tiles.

The photos don't show the power budget: how much the two tiles draw, how much the panels make under bare autumn trees, or how long the kit keeps going after dark.

The map
======

The hub's dashboard has a map now. It places the arrays on aerial imagery, with terrain from USGS elevation data and the relief exaggerated 1.5 times. Bearing evidence stacks over the terrain as columns of coloured blocks, with a half-life setting that was 30 seconds in the screenshot. A track is drawn as a line, ending in a point with an uncertainty ellipse around it. A second tab is labelled "Array face".

I'm not showing the screenshot itself, because its aerial imagery shows where the tiles are.

Six days of silence, or not
======

Across the top of that screenshot is a banner:

> No audio from bma1 for 6 d 0 h · No audio from bma2 for 6 d 0 h

Read at face value, the hub had received no audio from either tile for six days, while the map still drew a track and its evidence near bma1. When I first wrote this up I took both banners reading the same 6 d 0 h as a sign of something the tiles share, like the power or the network.

The banner was watching the wrong feed. It counted only the cards' raw microphone stream, and by early December the cards no longer sent raw microphones: their audio was coming in as beams instead. On December 13 the same banner said "No audio from bma1 for 1 h 48 min" while beam audio from both arrays was fresh. I changed it that day, so it now says a unit is silent only when none of its audio feeds has delivered for 45 seconds.

The screenshot has no timestamp of its own, so its date is a reconstruction. For a feed that has never delivered a packet, the banner counted from when that feed's bridge started, and my notes put the bridges' start at about 14:00 UTC on December 7. Six days on puts the screenshot at about 14:00 to 15:00 UTC on December 13. The 1 h 48 min fits the same rule: the hub restarted at 18:26 UTC that day, after the kit was powered off and on, so its counters started again. It also fits the rest of the picture: a track with fresh evidence near bma1 needs audio from somewhere, and the beams were the somewhere.

The outage that did happen
======

There was a real outage, just not the one in the banner:

- **December 4.** The hub was last reachable around 17:16 UTC. From another machine on the same network, neither the hub nor either array's boards answered. That doesn't prove the power was off, and my notes don't record a cause.
- **Getting it back.** The hub isn't on a plug I can switch remotely, so recovery meant going out to the kit by hand. Both cards had booted again by early on December 5, and by December 6 the hub was hearing both arrays, 121 microphones.
- **December 13.** After a later power-up, both arrays brought themselves back with no hand step: card B (bma1) was fully up 421 seconds after power, and card C (bma2) after 344 seconds.

So far the yard has given me a layout, one real outage and one misleading banner. It hasn't given me a bearing from field audio yet.

Part 12 checks whether the two arrays agree with each other about where sounds come from.
