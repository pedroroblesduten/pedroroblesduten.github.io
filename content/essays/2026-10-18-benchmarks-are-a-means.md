---
# EXEMPLO: apague este arquivo ou substitua pelo seu ensaio.
title: "Benchmarks are a means, not an end"
summary: On leaderboard chasing, and what we lose when the number becomes the goal.
---

Benchmarks are one of the best things that happened to machine learning. They gave the
field a shared language and made progress measurable. But a measure that becomes a target
slowly stops measuring what it was designed for.

When a paper's main contribution is a small gain on a well-known leaderboard, I find myself
asking a few questions:

- Would the gain survive a different random seed, or a slightly different dataset?
- How much tuning went into the proposed method compared to the baselines?
- What did we learn that is useful beyond this particular number?

None of this means we should abandon benchmarks. It means we should treat them as
instruments for understanding, and be as interested in *why* a method works as in *how
much* it improves the score.
