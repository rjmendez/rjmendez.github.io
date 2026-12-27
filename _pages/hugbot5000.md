---
layout: single
title: "Hugbot5000"
permalink: /hugbot5000/
author_profile: true
published: false
---

{% include base_path %}

A 70 kg skid-steer rover with a flight controller, two computers, an RTK receiver, cameras, microphones and a few small models that have to earn their place. One part per system. Read in order; each part starts where the last one stopped.

{% assign series = site.tags.Hugbot5000 | sort: "date" %}
<div class="bma-index">
{% for p in series %}
  <a class="bma-index__item" href="{{ base_path }}{{ p.url }}">
    {% if p.header.og_image %}<img src="{{ base_path }}/images/{{ p.header.og_image }}" alt="" loading="lazy">{% endif %}
    <span class="bma-index__title">{{ p.title | remove_first: "Hugbot5000, " }}</span>
    <span class="bma-index__excerpt">{{ p.excerpt | strip_html | truncate: 200 }}</span>
  </a>
{% endfor %}
</div>
