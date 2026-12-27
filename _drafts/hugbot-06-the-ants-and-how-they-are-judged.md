---
layout: single
title: "Hugbot5000, Part 6: The Ants and How They Are Judged"
permalink: /posts/2026/12/hugbot5000-part-6/
header:
  og_image: hugbot/og/hugbot5000-part-6.png
excerpt: "Eight small models are registered on the robot and none of them is live. The first judge passed a flag that was always on and a constant 18 V prediction under a 26 V pack. The first run against real drive truth failed the gate, and the phone's own accuracy number beat both models."
tags:
  - Machine Learning
  - Robotics
  - Hugbot5000
---

[Part 5](/posts/2026/12/hugbot5000-part-5/) ended with sensors whose output is advisory. This part is about the smallest software on the robot that could change what it does: a set of models I call ants. Each one estimates a single number that a hand-written rule currently supplies.

Eight are registered: `pose-sigma`, `command-response`, `system-throttle`, `odom-velocity-sigma`, `gps-heading-sigma`, `power-sag`, `membrane` and `nociception`. The sigma ants estimate how wrong a measurement is right now, so the filter and the hold gates can weigh it. `power-sag` predicts how far the pack voltage will drop under a load. `nociception` predicts damage before the drive reports a fault.

None of them is live. The rest of this part is the reason.

![The judging loop for an ant, in six steps. One, the registry: inputs and label named by source and time, and the label must be another sensor or a later epoch. Two, shadow: the model's value goes to a shadow topic while the live path keeps the rule's value, with a live_refused field such as registry_disabled. Three, truth: rover rows at RTK fixed only, a lever arm from antenna to phone, and a phone fix within 350 ms. Four, the judge: the metric from the registry, 200 records, 20 covered hours, and the model must beat the rule it replaces and the best constant. Five, a verdict file: passed or a list of blockers, valid for these weights and this registry entry only. Six, the live gate: enabled in the registry, environment flag set, valid verdict, healthy variance, fresh features. No ant has passed. Footer: first run on real drive truth for phone position sigma, mean negative log-likelihood shipped 4.79, candidate 2.95, constant 3.08, gate fail.](/images/hugbot/p06-ant-judging-light.svg){: .only-light}
![The judging loop for an ant, in six steps. One, the registry: inputs and label named by source and time, and the label must be another sensor or a later epoch. Two, shadow: the model's value goes to a shadow topic while the live path keeps the rule's value, with a live_refused field such as registry_disabled. Three, truth: rover rows at RTK fixed only, a lever arm from antenna to phone, and a phone fix within 350 ms. Four, the judge: the metric from the registry, 200 records, 20 covered hours, and the model must beat the rule it replaces and the best constant. Five, a verdict file: passed or a list of blockers, valid for these weights and this registry entry only. Six, the live gate: enabled in the registry, environment flag set, valid verdict, healthy variance, fresh features. No ant has passed. Footer: first run on real drive truth for phone position sigma, mean negative log-likelihood shipped 4.79, candidate 2.95, constant 3.08, gate fail.](/images/hugbot/p06-ant-judging-dark.svg){: .only-dark}

The registry
======

Each ant has one entry in a registry file. The entry lists its input features and its label features by name, and every name carries a source and a time: `<source>.<name>@<time>`. A check compares the two sets. The label has to come from a different sensor than the inputs, or from a later moment. The registry exists because of an earlier project, DAMA, with 35 ants and no registry. Half of those had a label that was the same signal as an input.

Every entry has `enabled=False`. The entry also names the metric the ant will be judged on and the number it has to reach.

Shadow
======

An ant that runs publishes to a shadow topic. The payload is marked as shadow and no control code subscribes to it. The live path keeps using the rule's value. Each shadow message carries the rule's value for the same instant, a hash of the model weights, and a `live_refused` field naming why the model is not in control.

Five things have to hold before that field goes away. The registry entry is enabled. An environment variable for that one ant is set. A verdict file from the judge exists for these weights and this registry entry. The features are fresh. A variance monitor has not caught the model emitting a constant.

Two ants have a sixth. `system-throttle` and `power-sag` act on the thing they predict: derating lifts the pack voltage the model was forecasting. Once such an ant is live, a sag that didn't happen can't be told from one it prevented, unless some windows run without it. Those windows have not been built, so those two cannot go live whatever they score.

The first judge
======

The first judge I wrote passed three things it should have failed.

It passed a flag that was always on. An alarm that never turns off precedes every event, so its recall for leading an event was 1.0.

It passed a model that predicted 18.0 V as the lowest safe pack voltage, every time, under a pack that sat at 26 V. The prediction was never violated, so its safe coverage was 1.0.

It accepted 249 records logged in four minutes, plus one record 21 hours later, as 21 hours of field time.

The second judge
======

The current judge refuses each of those by name. A verdict that doesn't pass lists its blockers:

- `few_epochs`: fewer than 200 judged records.
- `covered_hours`: the hours are counted from records that are close together, with gaps over 10 seconds left out, and 20 are required.
- `stale_features`: in one stream 99% of records were computed from inputs that had stopped updating.
- `monitor_degenerate`: the output doesn't vary.
- `untrained`: every value equals the rule's value recomputed off the robot.

Coverage metrics now have a ceiling as well as a floor, so a bound that is never violated because it's uselessly wide fails. Quantile predictions are scored with pinball loss against the best constant. And the model's score is compared with the rule's score on the same records, with the rule recomputed from archived rows off the robot, because the process hosting the model can't be the one that vouches for it.

Truth for the phone ant
======

`pose-sigma` runs on a phone and estimates how wrong the phone's own GNSS position is. Its label needs a better position for the same phone at the same moment.

A phone rides on the robot. The robot's UM982 antenna at RTK fixed, plus the measured offset from antenna to phone, says where the phone was. The difference from what the phone reported is the label. Ten gates drop rows before any are kept. The nearest truth row has to be within 350 ms of the phone's fix. The truth's own uncertainty has to be 0.5 m or less. Rows during a spin in place are dropped, because a phone mounted off the spin centre moves in a circle the antenna's speed doesn't show. A session where the phone's position had been fed into the flight controller is quarantined whole, since the truth would contain the thing it's judging.

The first real run
======

On December 27 that pipeline ran on drive data for the first time. The phone I carried gave 538 labelled rows, and 628 more from the day before. The phone on the robot gave 2. Its logger received no phone messages for 36 minutes of the drive, and the flight controller's clock was a week ahead during it.

On 472 windows, mean negative log-likelihood, lower is better:

```
shipped model     4.79
candidate model   2.95
best constant     3.08
phone's accuracy  1.46
```

The candidate beat the model that ships and edged past a constant. The accuracy figure the phone attaches to its own fixes beat all three. The gate failed and nothing was published.

Where they would run
======

I measured one building block, a sparse random expansion layer taken from the fly's olfactory circuit, on the Pi's AX8850 as 66 compiled models, and on the Jetson's GPU across 1,065 configurations from 4,000 to 1,000,000 units. The phone lane returned no on-device results.

Next: [Part 7, other bodies](/posts/2026/12/hugbot5000-part-7/).
