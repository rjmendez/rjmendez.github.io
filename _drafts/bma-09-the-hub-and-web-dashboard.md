---
layout: single
title: "BMA360, Part 9: From Dante Packets to the Web Dashboard"
header:
  og_image: bma/og/bma360-part-9.png
excerpt: "From Dante packets to a web dashboard, then a fixed beam delivered to the analyzer through the custom path. Packet decoding, gap handling, model opinions, and steering labels that survive the publisher."
tags:
  - Hardware
  - Audio
  - BMA360
---

On November 19 both tiles were sending eight channels at 3,000 packets per second with no gaps. Early on November 20 a snapshot of the hub's fleet feed showed **two arrays, two bearing rays, and zero fused tracks**. This part is about how the audio gets from the tiles to that feed, and what the dashboard makes of it.

The November pipeline and dashboard captures below use the Brooklyn-3 cards' Dante output, not the wire from Part 8. By then the eight channels were most likely eight raw microphones from one ring, matrix inputs 14 to 21, not the vendor's formed beams from Part 7: once my own boot no longer loaded the DSPs, the beam inputs went silent, and my notes from November 13 to 25 show both cards routed to the raw microphones instead. A later section follows a fixed-beam delivery check through the custom path.

The pipeline
======

![Pipeline: two tiles feed per-tile Windows bridges, which fan out to BirdNET, a multichannel classifier, and a per-array direction estimator feeding the fleet hub; a Python web service serves the dashboard, and a listening engine sends live audio to the browser.](/images/bma/p09-pipeline-light.svg){: .only-light}
![Pipeline: two tiles feed per-tile Windows bridges, which fan out to BirdNET, a multichannel classifier, and a per-array direction estimator feeding the fleet hub; a Python web service serves the dashboard, and a listening engine sends live audio to the browser.](/images/bma/p09-pipeline-dark.svg){: .only-dark}

It starts with the packets. A media packet in the flow I captured is a 9-byte header followed by 16 frames of interleaved big-endian 24-bit PCM:

![Byte map of a 393-byte Dante media packet: marker 0x02, 4-byte seconds, 4-byte frame-in-second, then 16 frames of 8 channels at 3 bytes per sample.](/images/bma/p09-packet-light.svg){: .only-light}
![Byte map of a 393-byte Dante media packet: marker 0x02, 4-byte seconds, 4-byte frame-in-second, then 16 frames of 8 channels at 3 bytes per sample.](/images/bma/p09-packet-dark.svg){: .only-dark}

To turn a sample into a signed number you sign-extend it, subtracting `2**24` when bit 23 is set. Each packet's first index should equal the previous one plus 16, and rollover and restarts get handled separately.

A bridge per tile repacks the channels I select into 256-sample blocks, about 5.33 ms each, on the card's sample clock. When a packet goes missing, the bridge flushes what it has as a short block and marks the next block `gap_before`, so everything downstream knows the stream was interrupted:

![Timeline: a full 256-sample block, then a 240-sample block flushed short at index 1240 when a 16-sample packet is lost, then the next block starting at 1256 with gap_before set.](/images/bma/p09-reblock-light.svg){: .only-light}
![Timeline: a full 256-sample block, then a 240-sample block flushed short at index 1240 when a 16-sample packet is lost, then the next block starting at 1256 with gap_before set.](/images/bma/p09-reblock-dark.svg){: .only-dark}

A supervisor runs one bridge per tile and restarts any that die. It reports packet arrival, nonzero audio and level as three separate things, because a stream can arrive perfectly and still be silent. On November 19 it reported zero packet loss.

That was the November setup. On December 4 I removed the Windows Dante bridges and the rest of the Dante tooling; the hub now takes the tiles' audio only over non-Dante paths, including the custom one from Part 8.

On the WSL side the audio splits three ways:

- **Mono.** One channel feeds BirdNET.
- **Analysis.** Levels, spectra and multichannel classification, gating on activity and logging each detection along with where it came from.
- **Direction.** With direction estimation on and a mic map configured, each tile's worker sends angle estimates to the fleet hub, and the hub decides whether reports from different tiles fuse into a position.

![Estimator windows of 4,800 samples every 2,400: the two windows covering a missing sample are masked, and a sample-index jump starts a new epoch.](/images/bma/p09-doa-windows-light.svg){: .only-light}
![Estimator windows of 4,800 samples every 2,400: the two windows covering a missing sample are masked, and a sample-index jump starts a new epoch.](/images/bma/p09-doa-windows-dark.svg){: .only-dark}

Every record carries a sample index, an epoch, the registry's clock domain and quality flags. The stock stream has no PTP timestamp, so `t_ns` and `epoch_ns` are null, and a host wall time rides along only for class hints.

In the snapshot, both units were `clock_local` and zero tracks fused:

![Fleet feed at 2026-11-20 03:20:47 UTC: 2 rays, 2 per-array bearing tracks, 0 fused tracks, not_fused_reason=clock_local on both units, hub log clock_rebooted=2.](/images/bma/p09-fleet-snapshot-light.svg){: .only-light}
![Fleet feed at 2026-11-20 03:20:47 UTC: 2 rays, 2 per-array bearing tracks, 0 fused tracks, not_fused_reason=clock_local on both units, hub log clock_rebooted=2.](/images/bma/p09-fleet-snapshot-dark.svg){: .only-dark}

The dashboard
======

To see all this I wrote a Python web service that tails the analysis logs and the fleet feed, copes with log rotation, and keeps hourly summaries so a restart doesn't blank the charts. These screenshots are from the live hub on 2026-11-20, with MAC addresses masked.

![Live view: 60-second waterfall, spectrum with peak hold, per-beam level rose and beam list, and latest detections.](/images/bma/p09-live-light.png){: .only-light}
![Live view: 60-second waterfall, spectrum with peak hold, per-beam level rose and beam list, and latest detections.](/images/bma/p09-live-dark.png){: .only-dark}

The live view shows the last 60 seconds as a waterfall, with one small waterfall per beam underneath. BirdNET scores are uncalibrated ranking scores.

<video class="bma-av" controls muted loop playsinline preload="none" poster="/images/bma/p09-waterfall-poster.png">
  <source src="/files/bma/p09-waterfall.webm" type="video/webm">
  <source src="/files/bma/p09-waterfall.mp4" type="video/mp4">
</video>

Here are fifteen seconds of that waterfall for array 1, the mean of its eight Dante channels, on the evening of November 20. Dots appear near 4 kHz and vertical streaks below 8 kHz. The band near 16 kHz is there all the time.

![Detections list: 24-hour histogram by class, filter chips, and rows of BirdNET detections with beam and score.](/images/bma/p09-det-light.png){: .only-light}
![Detections list: 24-hour histogram by class, filter chips, and rows of BirdNET detections with beam and score.](/images/bma/p09-det-dark.png){: .only-dark}

BirdNET labelled most detections that morning Red-bellied Woodpecker.

Positions come only from the hub. The targets panel reads the fleet feed and shows loading, unavailable, live, stale and "live, no tracks" as five distinct states, because "nothing is tracked" and "I have lost the feed" should never look the same. The spectrum goes stale after 3 seconds and the fleet feed after 5.

![Targets panel: two arrays, no fused tracks; bma1 not fused because the hub clock is local, bma2 listening with nothing heard.](/images/bma/p09-targets-light.png){: .only-light}
![Targets panel: two arrays, no fused tracks; bma1 not fused because the hub clock is local, bma2 listening with nothing heard.](/images/bma/p09-targets-dark.png){: .only-dark}

![Fleet panel: plan view in ENU metres with both arrays, per-array cards with 3000 pps and 0.00% loss, and a cross-array timing table showing cross ok: no.](/images/bma/p09-fleet-light.png){: .only-light}
![Fleet panel: plan view in ENU metres with both arrays, per-array cards with 3000 pps and 0.00% loss, and a cross-array timing table showing cross ok: no.](/images/bma/p09-fleet-dark.png){: .only-dark}

The fleet panel draws the registered tile poses, bearing rays with their angular uncertainty, and any positions the hub reports. The poses started life as my own estimates, whatever the registry's `surveyed` label says. Relative calibration shipped in the November 15 deployment, but its opt-in was not set in the 03:20 snapshot.

![System view: 18 producers with status (stream ok, board unreachable, 2 stale sources) and a 24-hour loss chart.](/images/bma/p09-sys-light.png){: .only-light}
![System view: 18 producers with status (stream ok, board unreachable, 2 stale sources) and a 24-hour loss chart.](/images/bma/p09-sys-dark.png){: .only-dark}

The system view lists every producer. Three of the eighteen needed attention, including a board that didn't answer its poll, while both bridges kept forwarding 3,000 packets a second.

Listening
======

The dashboard can also play what the array hears. The listening engine steers a beam at a target and plays one array or, when the two lock together, both:

![Listening flow: a target, either one array's bearing or the fused target (auto-follow picks it from the hub's fused-target state), goes into a 20 ms delay-and-sum beam with fractional delays, then arrays are aligned by cross-correlation. If they lock it plays both arrays; if not, one.](/images/bma/p09-listening-light.svg){: .only-light}
![Listening flow: a target, either one array's bearing or the fused target (auto-follow picks it from the hub's fused-target state), goes into a 20 ms delay-and-sum beam with fractional delays, then arrays are aligned by cross-correlation. If they lock it plays both arrays; if not, one.](/images/bma/p09-listening-dark.svg){: .only-dark}

What it hears
======

These are detection clips the hub saved from array 1, one Dante channel each, through the vendor's Dante path. Clip audio was on, and the speech guard (below) cleared every one. I high-passed them at 1 kHz and turned them up a lot, by 33 to 52 dB, so they're audible on a laptop. I didn't beamform them, and with the routing above each channel is most likely a single raw microphone, not one of the vendor's beams. The species names are BirdNET's labels, not mine.

<figure class="bma-av">
  <audio controls preload="none">
    <source src="/files/bma/p09-clip-carolina-wren.opus" type="audio/ogg; codecs=opus">
    <source src="/files/bma/p09-clip-carolina-wren.mp3" type="audio/mpeg">
  </audio>
  <img class="only-light" src="/images/bma/p09-clip-carolina-wren-spec-light.png" alt="Spectrogram of the clip BirdNET labelled Carolina Wren: three repeated phrases between 2 and 5 kHz.">
  <img class="only-dark" src="/images/bma/p09-clip-carolina-wren-spec-dark.png" alt="Spectrogram of the clip BirdNET labelled Carolina Wren: three repeated phrases between 2 and 5 kHz.">
  <figcaption>BirdNET label: Carolina Wren, November 20, 14:25 UTC, channel 7. Three phrases between 2 and 5 kHz.</figcaption>
</figure>

<figure class="bma-av">
  <audio controls preload="none">
    <source src="/files/bma/p09-clip-hairy-woodpecker.opus" type="audio/ogg; codecs=opus">
    <source src="/files/bma/p09-clip-hairy-woodpecker.mp3" type="audio/mpeg">
  </audio>
  <img class="only-light" src="/images/bma/p09-clip-hairy-woodpecker-spec-light.png" alt="Spectrogram of the clip BirdNET labelled Hairy Woodpecker: short broadband calls near 5-6 kHz.">
  <img class="only-dark" src="/images/bma/p09-clip-hairy-woodpecker-spec-dark.png" alt="Spectrogram of the clip BirdNET labelled Hairy Woodpecker: short broadband calls near 5-6 kHz.">
  <figcaption>BirdNET label: Hairy Woodpecker, November 20, 15:53 UTC, channel 6. Sharp single calls near 5 to 6 kHz. This one was quiet, so the noise floor is loud.</figcaption>
</figure>

<figure class="bma-av">
  <audio controls preload="none">
    <source src="/files/bma/p09-clip-white-throated-sparrow.opus" type="audio/ogg; codecs=opus">
    <source src="/files/bma/p09-clip-white-throated-sparrow.mp3" type="audio/mpeg">
  </audio>
  <img class="only-light" src="/images/bma/p09-clip-white-throated-sparrow-spec-light.png" alt="Spectrogram of the clip BirdNET labelled White-throated Sparrow: short sharp calls, no whistled song.">
  <img class="only-dark" src="/images/bma/p09-clip-white-throated-sparrow-spec-dark.png" alt="Spectrogram of the clip BirdNET labelled White-throated Sparrow: short sharp calls, no whistled song.">
  <figcaption>BirdNET called this a White-throated Sparrow at 0.99, November 19, 22:00 UTC, channel 7. The spectrogram shows sharp single calls like the clip above and none of the sparrow's whistles, so I don't believe the label. Uncalibrated scores do this.</figcaption>
</figure>

Reviewing a detection
======

A score is only a guess, so the dashboard has a review view for going through detections one at a time. This is a 15-second screen recording of one: a detection BirdNET labelled Northern Flicker and scored 0.82, uncalibrated, on the channel the dashboard calls beam 8, on November 21.

<video class="bma-av" controls muted loop playsinline preload="none" poster="/images/bma/p09-review-poster.png">
  <source src="/files/bma/p09-review.webm" type="video/webm">
  <source src="/files/bma/p09-review.mp4" type="video/mp4">
</video>

The clip appears as a spectrogram with a level trace and a flux trace under it. I drag a box around the call to select it and loop just that part. Noise reduction toggles between off and strong, and playback can be slowed. The saved clips are single-channel, so the buttons for the other beams are greyed out and the A/B flip does nothing on them.

Then I give a verdict:

| Verdict | Notes |
|---|---|
| correct | |
| wrong | needs a reason: another species, a non-bird sound, machinery, an insect or amphibian, or nothing visible |
| unsure | |
| artifact | |
| human voice | API and command line only; the page has no button for it |

Each verdict also records its basis: the field, the clip's spectrogram, or the metadata alone. The page doesn't let me name the right species.

I'm collecting these verdicts because the scores can't be calibrated until enough detections carry one. Until then the score on screen is what BirdNET said, and the label is its opinion.

What the hub keeps, and what it doesn't
======

This is the part of the design that decides what gets stored.

Clip audio is an option, and even with it on a speech guard has to clear each clip before it is kept:

| Situation | What the hub does |
|---|---|
| default | keeps the spectrogram, the signature and the index record; no audio |
| clip-audio on, guard finds speech or a human-voice label within the clip's span plus 5 s either side | drops the clip |
| clip-audio on, recorded before it could be checked | holds it out of every listing, checks the whole recording afterwards, deletes it on speech and keeps it otherwise; unchecked audio is deleted 23 hours after capture |
| clip-audio on, guard clears it | keeps it for 24 hours after capture, then deletes it |
| a human-voice verdict, entered through the API or command line | deletes the clip immediately, along with any unchecked recording that starts up to 60 s before it |

The unchecked row is from December 1. Before that, a clip whose check hadn't come back in time was dropped; now the check runs afterwards and has until the audio would expire anyway. Nothing transcribes the audio at any point.

The verdict stays in every case, so a label can outlive the audio it describes. And I listen to every clip myself before it goes into a post like this one.

A fixed beam reaches the analyzer
======

The custom path from Part 8 also reached the hub's analysis input. In a 30-second service check on December 2, from 20:33:32 to 20:34:02 UTC, the hub received **1,460,714 additional frames from board B**, with no increase in its lost-frame or gap counters during that interval. The sender boot ID stayed the same.

At both ends of the check, the hub reported beam 1 as `live`, with 121 microphones and a fixed direction of azimuth 0 degrees, elevation 30 degrees. Its track ID was null: this was a held beam, not a beam following a detected source. The hub forwarded the samples to the spectrum service and analyzer; the analyzer completed ten more BirdNET windows, six Perch windows and six sound-tagging windows.

That check established fixed-beam delivery and analyzer execution, not acoustic or species accuracy. The classifier records carry `model_opinion` and identify beam slot 1. They don't establish a tracked source or a historical direction for each classification window.

Keeping the steering label with the status
======

The two-stage steering reply from Part 8 creates another bookkeeping problem. After an `ack`, the sender can mark a beam's steering label `provisional`; successful verification makes it `confirmed`. A later degraded result needs a correction tied to the same boot and steering sequence, rather than silently leaving the earlier label in place.

These are steering labels, not classifier confidence. `confirmed` describes the control exchange; BirdNET's species label remains a model opinion.

I carried `steer_seq`, `label_state` and the correction records through the publisher. Corrections are sent when they change even if the audio-status rows haven't changed. Clearing the correction list is also an update, and reconnecting republishes the current state instead of relying on what the previous connection sent.

The host tests exercise those cases with generated records, including expiry, clearing and reconnect without fresh audio. On December 4 I installed the publisher update, checked its deployed file hashes and observed a two-minute log window after the restart. That receipt had an empty beam list and zero forwarded samples: it documents the publisher installation, separately from December 2's measured fixed-beam delivery.

The labels changed twice more after that, both in the format and code with generated test records:

- **December 5: audio is always live.** A beam now sends its real samples whatever its steering knows, and uncertainty goes into the metadata instead of silence. Two label states were added, `unconfirmed` for a commanded direction that hasn't been verified and `unknown_direction` for a beam with no direction, along with quality flags for moving, partial, stale, a bad steering feed and a steering error.
- **December 8: best available, not all seven.** A beam is `confirmed` once at least one of the seven DSPs reports the steer applied, a threshold I can raise, where before it took all seven. Lanes whose DSP didn't apply it carry the partial flag.

A decoder test you can run without a tile
======

If you want to check your own decoder against these packets, here is a test on synthetic values. It catches the usual byte-order and sign-extension mistakes:

```python
import struct

header = bytes.fromhex("020000007b000001c8")  # marker, second=123, frame=456
frame = bytes.fromhex(
    "800000ffffff0000000000017fffff00002affffd6000011"
)
packet = header + frame * 16
assert len(packet) == 393

def signed24(b):
    value = int.from_bytes(b, "big")
    return value - (1 << 24) if value & (1 << 23) else value

first_frame = [
    signed24(packet[9 + 3*c : 12 + 3*c])
    for c in range(8)
]
sample_index = 123 * 48000 + 456
assert sample_index == 5904456
assert first_frame == [-8388608, -1, 0, 1, 8388607, 42, -42, 17]
```

Part 10 is about FlyBrain, my project for learning small-model design from insect brains, and the compact sound features it computes for audio like this.
