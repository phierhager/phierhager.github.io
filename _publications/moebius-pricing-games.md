---
title: Learning in Möbius pricing games
description: Global last-iterate convergence of symmetric gradient play in Bayesian bidding and pricing games, with sharp rates and Lean 4 verification.
project: moebius-pricing-games
theme_order: 1
---

## The problem

When players repeatedly improve their bids or prices, will their strategies converge? This project studies **Möbius pricing games**, a class spanning first-price auctions, unit-demand pay-as-bid auctions, rank-based generalized first-price auctions, and homogeneous-good price competition with inelastic demand.

The class shares two structural properties: a direct payoff effect that is independent of the action, and a payoff difference at the allocation threshold that is affine in the action. The resulting payoff gradient depends on the strategy slope through a fractional-linear, or Möbius, expression.

The analysis concerns **symmetric self-play**: all players use a common strategy and apply the same payoff-gradient update at each type. Initial strategies may include pooling, where different types choose the same action.

{% include publications/moebius-pricing-games-figure.liquid %}

## What this work shows

- **Global convergence, including pooling.** Under the paper's assumptions, symmetric gradient play converges uniformly to the unique stationary strategy from every continuous, weakly increasing initial strategy.
- **Sharp rates beyond Minty conditions.** Comparison and barrier arguments make the sup-norm strategy error a strict Lyapunov functional, giving explicit rates that are sharp in order even though the $$L^p$$-Minty condition fails.
- **Equilibrium guarantees.** In affine-surplus rank-order allocation games, the stationary strategy is the unique symmetric Bayes–Nash equilibrium under the stated tie-breaking conditions.
- **Approximation and populations.** The analysis provides a structure-preserving grid approximation and a population interpretation. A finite random-matching model has geometrically convergent learning dynamics.

Last-iterate convergence concerns the current strategy itself. The convergence result concerns symmetric play, where all players use the same strategy.

All mathematical results are formally verified in Lean 4. The [paper's proof code](https://github.com/phierhager/moebius-pricing-games) and the [OptimizationDynamics library](https://github.com/phierhager/OptimizationDynamics) are publicly available.

## Presentations

- Poster, [_Optimization in AI_ workshop](https://www.ricam.oeaw.ac.at/specsem/specsem2026/workshop4/), RICAM, Linz, Austria, November 23–27, 2026.
