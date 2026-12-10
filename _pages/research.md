---
layout: page
permalink: /research/
title: Research
description: Research themes of Philip Hierhager, each with an overview and the related papers.
nav: true
nav_order: 3
---

{% comment %}
Generated from the \_publications/ collection (one page per durable research theme).
Add or edit theme pages there; this index needs no manual changes. See AGENTS.md.
{% endcomment %}

{% assign themes = site.publications | sort: 'theme_order' %}
{% for theme in themes %}

<section class="research-theme">
  <h2><a href="{{ theme.url | relative_url }}">{{ theme.title }}</a></h2>
  <p>{{ theme.description }}</p>
</section>
{% endfor %}

A complete list of papers is on the [publications page]({{ '/publications/' | relative_url }}).
