---
title: Language model agents in algorithmic pricing
description: How language model pricing agents behave in repeated price competition, and whether firms would adopt them.
project: language-model-price-competition
theme_order: 2
---

## The problem

What happens when competing sellers delegate their prices to language model agents? In the homogeneous-goods Bertrand benchmark, sellers offer the same good and repeatedly adjust prices. The competitive benchmark has prices near marginal cost, but the behavior of learning agents depends on how they are deployed.

This line of work studies how the information agents receive, the actions they produce, and the frequency of their decisions shape the resulting price dynamics, and asks game-theoretic questions about the agents as strategic choices of firms.

{% include publications/price-competition-figure.liquid %}

## Deployment and price dynamics

_How language model agents reshape price competition_:

- Agents choosing a single price each period from raw histories that include rival prices can sustain prices above the competitive benchmark in self-play.
- Agents periodically choosing price distributions from summaries of their own profits tend toward competitive prices in self-play.
- Mixing deployment interfaces can produce dynamic regimes with high-price anchors and repeated undercutting.

## Adoption, punishment, and finite horizons

_Would Firms Adopt LLM Pricing Agents?_ studies specific deployments, each defined by a model, an objective prompt, and a market-history format, in repeated Bertrand duopolies:

- **Adoption.** In an estimated game in which firms choose among twelve pricing algorithms, mutual adoption of one deployment (Gemini reading period-by-period histories) is the unique equilibrium, and its availability raises the equilibrium price elevation.
- **Punishment.** Forced price cuts from identical logged states reveal a one-period matching response that deters a cut only for discount factors of at least 0.9.
- **Finite horizons.** With an announced end, agents first undercut the monopoly price one or two periods before the end in almost all runs, although backward induction prescribes marginal-cost pricing.

The common message is that deployment choices matter when evaluating competition between language model agents.
