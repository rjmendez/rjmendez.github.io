---
layout: single
title: "Hugbot5000, Part 8: The Memory It Keeps"
permalink: /posts/2026/12/hugbot5000-part-8/
header:
  og_image: hugbot/og/hugbot5000-part-8.png
excerpt: "The Jetson carries a vector database, an embedding model, a reranker and a memory store. It holds 2,737 places and 4,822 memories. The last place was indexed on August 18 and the last memory was written on October 24."
tags:
  - Hardware
  - Machine Learning
  - Robotics
  - Hugbot5000
---

[Part 7](/posts/2026/12/hugbot5000-part-7/) was about the devices around the robot. The last system is inside it. The Jetson carries a memory: places the robot has seen, notes written by software, and its own documentation, all searchable by meaning.

I opened the databases read-only on the Jetson and counted rows.

What is installed
======

![The memory stack on the Jetson. Top row, the three stores: a place index with 2,737 points in hugbot_places and 83 in hugbot_places_ir, 384-number DINOv3 embeddings, July 22 to August 18; a memory database, SQLite, 4,822 memories, first row July 21, last row October 24, of which 4,686 are broadcasts from peers; and documents, 348 chunks of the robot's own docs with 768-number embeddings. Bottom row, what serves them: Qdrant, a vector store in one container with six collections, one empty; a peer server and bridge in one container at version 0.2.4, whose bridge timer finds 0 memories to send; and models, nomic-embed-text in Ollama and bge-reranker-v2-m3 on the GPU, stopped while the robot is armed. Footer: place enrichment and the context bridge still run on timers, and the place-map page and the map viewer are still served.](/images/hugbot/p08-memory-stack-light.svg){: .only-light}
![The memory stack on the Jetson. Top row, the three stores: a place index with 2,737 points in hugbot_places and 83 in hugbot_places_ir, 384-number DINOv3 embeddings, July 22 to August 18; a memory database, SQLite, 4,822 memories, first row July 21, last row October 24, of which 4,686 are broadcasts from peers; and documents, 348 chunks of the robot's own docs with 768-number embeddings. Bottom row, what serves them: Qdrant, a vector store in one container with six collections, one empty; a peer server and bridge in one container at version 0.2.4, whose bridge timer finds 0 memories to send; and models, nomic-embed-text in Ollama and bge-reranker-v2-m3 on the GPU, stopped while the robot is armed. Footer: place enrichment and the context bridge still run on timers, and the place-map page and the map viewer are still served.](/images/hugbot/p08-memory-stack-dark.svg){: .only-dark}

Three containers run on the Jetson: Qdrant, a vector database; Ollama, holding one model, `nomic-embed-text`, for turning text into vectors; and a server that lets other machines exchange memories with this one. Beside them a llama.cpp server runs `bge-reranker-v2-m3` on the GPU to reorder search results. A gate stops the reranker while the robot is armed and starts it again after.

Places
======

The place index is what the cameras from Part 5 feed. A frame goes through DINOv3 ViT-S/16 and comes out as 384 numbers. The numbers are stored with the time the frame was taken. Given a new frame, the nearest stored vectors say which places look like this one. It never commands motion. It answers one question, have I been here, and the answer is a list.

The collection holds 2,737 places. A second, for the Kinect's infrared image, holds 83, all from July 24. A small web page on the Jetson draws the places on a map.

The first place was stored on July 22 and the last on August 18. An enrichment job still runs on a timer and finishes in six seconds of CPU time.

Memories
======

The memory store is a SQLite file with 4,822 rows. I grouped them by who wrote them. Two sources account for 4,686: they are broadcasts from peer machines, relayed in. A place-recognition prototype wrote 100. Nothing else wrote more than 11.

So 97% of what the robot remembers was told to it by another computer.

![Grouped bar chart of rows written per month in 2026. Memory rows: 144 in July, 850 in August, 1,492 in September, 2,336 in October, 0 in November, 0 in December. Places indexed: 1,460 in July, 1,277 in August, 0 from September through December.](/images/hugbot/p08-memory-months-light.svg){: .only-light}
![Grouped bar chart of rows written per month in 2026. Memory rows: 144 in July, 850 in August, 1,492 in September, 2,336 in October, 0 in November, 0 in December. Places indexed: 1,460 in July, 1,277 in August, 0 from September through December.](/images/hugbot/p08-memory-months-dark.svg){: .only-dark}

The store grew every month until it stopped. The last row is dated October 24, and the file's modification time is the same day. A timer still runs the bridge that pushes local memories to peers. Its log on December 27:

```
[bridge] INFO Found 0 memories to bridge (imp>=0.5)
[bridge] INFO Nothing to bridge.
```

The vector side stopped earlier. The Qdrant collection that mirrors the memories has 137 points, all from July. A collection for sessions has none.

Documents
======

The third store is the robot's documentation: 348 chunks, embedded at 768 numbers each. The chunks come from the documents in the robot's repository, the same ones this series is drawn from.

The index of the series is [here](/hugbot5000/).
